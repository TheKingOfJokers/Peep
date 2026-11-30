"""
A small client for MCP (Model Context Protocol) servers, which give bots extra
tools. Two ways of connecting are supported: a program started on this computer
(stdio) and a web address (streamable HTTP).
"""

from __future__ import annotations

import json
import os
import queue
import re
import shlex
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.request
import uuid

PROTOCOL = "2025-06-18"
CLIENT = {"name": "PeepBot", "version": "1.0"}
CONNECT_TIMEOUT = 90  # the first start of a server may have to download it
CALL_TIMEOUT = 120
RETRY_AFTER = 30  # seconds before a failed server is tried again on its own
MAX_SERVERS = 20
MAX_TOOLS_EACH = 40
MAX_TOOLS_ALL = 80
MAX_RESULT = 30_000
MAX_REPLY_BYTES = 8 * 1024 * 1024
NAME_LIMIT = 40


class McpError(Exception):
    """Something went wrong with a server; the message says what."""


# --------------------------------------------------------------------------- #
# Settings: what a server is and how to reach it
# --------------------------------------------------------------------------- #
def split_command(line: str) -> list[str]:
    """Split a command line, keeping Windows backslashes."""
    try:
        parts = shlex.split(str(line or ""), posix=False)
    except ValueError as e:
        raise McpError(f"That command line couldn't be read ({e}).") from None
    return [p[1:-1] if len(p) > 1 and p[0] == p[-1] and p[0] in "\"'" else p for p in parts]


def _pairs(text, separator: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for line in str(text or "").splitlines():
        if not line.strip():
            continue
        key, found_separator, value = line.partition(separator)
        if not found_separator or not key.strip():
            raise McpError(f"Write one NAME{separator}value on each line.")
        found[key.strip()] = value.strip()
    return found


def _server(name, command="", args=(), env=None, url="", headers=None, trusted=False) -> dict:
    name = " ".join(str(name or "").split())[:NAME_LIMIT]
    command, url = str(command or "").strip(), str(url or "").strip()
    if not name:
        raise McpError("Give the connection a name.")
    if bool(command) == bool(url):
        raise McpError("A connection needs either a command or a web address.")
    if url and not url.startswith(("https://", "http://")):
        raise McpError("The address must start with https:// or http://.")
    text = lambda d: {str(k): str(v) for k, v in (d or {}).items()} if isinstance(d, dict) else {}
    return {
        "id": uuid.uuid4().hex[:8], "name": name, "enabled": True,
        "transport": "http" if url else "stdio",
        "command": command, "args": [str(a) for a in (args or [])],
        "env": text(env), "url": url, "headers": text(headers), "trusted": bool(trusted),
    }


def servers_from(body: dict) -> list[dict]:
    """The server(s) described by the add form, or by a pasted {"mcpServers": ...} block."""
    pasted = str(body.get("config") or "").strip()
    if pasted:
        try:
            data = json.loads(pasted)
        except ValueError:
            raise McpError("That isn't valid JSON.") from None
        listed = data.get("mcpServers") or data.get("servers") if isinstance(data, dict) else None
        if not isinstance(listed, dict) or not listed:
            raise McpError('The JSON needs an "mcpServers" section.')
        return [
            _server(name, s.get("command"), s.get("args"), s.get("env"), s.get("url"), s.get("headers"), False)
            for name, s in listed.items() if isinstance(s, dict)
        ]
    command, args = "", []
    line = str(body.get("command") or "").strip()
    if line:
        parts = split_command(line)
        command, args = parts[0], parts[1:]
    return [_server(
        body.get("name"), command, args, _pairs(body.get("env"), "="), body.get("url"), _pairs(body.get("headers"), ":"),
        bool(body.get("trusted")),
    )]


def public(server: dict) -> dict:
    """A server as the page may see it: secrets are left out, only their names are shown."""
    shown, hide = [], False
    for arg in server.get("args", []):
        if hide:
            shown.append("••••")
        else:
            shown.append(re.sub(r"((?:key|token|secret|password)[\w-]*=).+", r"\1••••", arg, flags=re.I))
        hide = bool(re.fullmatch(r"--?[\w-]*(key|token|secret|password)[\w-]*", arg, re.I))
    address = re.sub(r"//[^/@]*@", "//", server.get("url", "")).split("?")[0]
    return {
        "id": server["id"], "name": server["name"], "enabled": bool(server.get("enabled", True)),
        "trusted": bool(server.get("trusted")),
        "transport": server["transport"],
        "target": address if server["transport"] == "http" else " ".join([server["command"], *shown]),
        "secrets": sorted([*server.get("env", {}), *server.get("headers", {})]),
    }


# --------------------------------------------------------------------------- #
# Input descriptions
# --------------------------------------------------------------------------- #
def _plain(node, defs: dict, path: tuple, free: set, depth: int = 0) -> dict:
    """One input, using only what every provider accepts (some reject the rest of JSON Schema).

    Objects with no fixed fields become text holding JSON; their places are noted in `free`
    so they can be turned back into objects before the server sees them.
    """
    node = node if isinstance(node, dict) else {}
    about = str(node.get("description") or "")
    ref = node.get("$ref")
    if isinstance(ref, str) and depth < 8:
        node = defs.get(ref.rsplit("/", 1)[-1]) or {}
    options = node.get("anyOf") or node.get("oneOf")
    if isinstance(options, list):
        real = [o for o in options if isinstance(o, dict) and o.get("type") != "null"]
        node = real[0] if len(real) == 1 or (real and len({o.get("type") for o in real}) == 1 and real[0].get("type")) else {}
    about = about or str(node.get("description") or "")
    kind = node.get("type")
    if isinstance(kind, list):
        kind = next((k for k in kind if k != "null"), None)
    fields = node.get("properties")
    if not kind:
        kind = "object" if fields else "array" if "items" in node else "string"
    out: dict = {}
    if depth >= 8:
        kind = "string"
    if kind == "object" and isinstance(fields, dict) and fields:
        out = {"type": "object", "properties": {
            str(k): _plain(v, defs, (*path, str(k)), free, depth + 1) for k, v in fields.items()}}
        needed = [k for k in node.get("required") or [] if k in out["properties"]]
        if needed:
            out["required"] = needed
    elif kind == "object":
        free.add(path)
        shape = json.dumps({k: v for k, v in node.items() if k not in ("description", "title")}, separators=(",", ":"))
        out = {"type": "string"}
        about = f"{about} Give this as a JSON object, written as text. Its schema: {shape[:1500]}".strip()
    elif kind == "array":
        out = {"type": "array", "items": _plain(node.get("items"), defs, (*path, "*"), free, depth + 1)}
    else:
        out = {"type": kind if kind in ("string", "number", "integer", "boolean") else "string"}
        values = node.get("enum") or ([node["const"]] if "const" in node else None)
        if out["type"] == "string" and isinstance(values, list) and all(isinstance(v, str) for v in values):
            out["enum"] = values
    if about:
        out["description"] = about[:2400]
    return out


def portable(schema) -> tuple[dict, set]:
    """A tool's whole input schema in the simple form, and where JSON text is expected."""
    schema = schema if isinstance(schema, dict) else {}
    defs = schema.get("$defs") or schema.get("definitions") or {}
    free: set = set()
    fields = schema.get("properties") if isinstance(schema.get("properties"), dict) else {}
    out: dict = {"type": "object", "properties": {
        str(k): _plain(v, defs, (str(k),), free, 1) for k, v in fields.items()}}
    needed = [k for k in schema.get("required") or [] if k in out["properties"]]
    if needed:
        out["required"] = needed
    return out, free


def unpack(value, free: set, path: tuple = ()):
    """Turn JSON text back into objects where the server expects objects."""
    if path in free and isinstance(value, str):
        try:
            return json.loads(value)
        except ValueError:
            return value  # the server will say what is wrong with it
    if isinstance(value, dict):
        return {k: unpack(v, free, (*path, k)) for k, v in value.items()}
    if isinstance(value, list):
        return [unpack(v, free, (*path, "*")) for v in value]
    return value


# --------------------------------------------------------------------------- #
# Transports
# --------------------------------------------------------------------------- #
class _Stdio:
    """A server run as a program; messages are one line of JSON each way."""

    def __init__(self, server: dict, cwd: str | None):
        program = shutil.which(server["command"]) or server["command"]
        try:
            self.proc = subprocess.Popen(
                [program, *server["args"]], cwd=cwd, env={**os.environ, **server.get("env", {})},
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except (OSError, ValueError) as e:
            raise McpError(f"Couldn't start '{server['command']}' ({e}).") from None
        self._waiting: dict[int, queue.Queue] = {}
        self._lock = threading.Lock()
        self._errors = ""
        threading.Thread(target=self._read, daemon=True).start()
        threading.Thread(target=self._drain, daemon=True).start()

    @property
    def alive(self) -> bool:
        return self.proc.poll() is None

    def _drain(self) -> None:
        try:
            for line in self.proc.stderr:
                self._errors = (self._errors + line.decode("utf-8", "replace"))[-600:]
        except (OSError, ValueError):
            pass

    def _read(self) -> None:
        try:
            for line in self.proc.stdout:
                try:
                    message = json.loads(line.decode("utf-8", "replace"))
                except ValueError:
                    continue  # some servers print notices on the same channel
                if not isinstance(message, dict):
                    continue
                if "method" in message:
                    if "id" in message:  # the server is asking us something: answer politely
                        answer = {"result": {}} if message["method"] == "ping" else {
                            "error": {"code": -32601, "message": "Not supported"}}
                        try:
                            self.send({"jsonrpc": "2.0", "id": message["id"], **answer})
                        except McpError:
                            pass
                    continue
                with self._lock:
                    waiter = self._waiting.get(message.get("id"))
                if waiter:
                    waiter.put(message)
        except (OSError, ValueError):
            pass
        finally:
            with self._lock:
                for waiter in self._waiting.values():
                    waiter.put(None)

    def send(self, message: dict) -> None:
        data = (json.dumps(message) + "\n").encode("utf-8")
        try:
            with self._lock:
                self.proc.stdin.write(data)
                self.proc.stdin.flush()
        except (OSError, ValueError):
            raise McpError(self._why("The server stopped.")) from None

    def _why(self, text: str) -> str:
        time.sleep(0.1)  # let the last error line arrive
        last = self._errors.strip().splitlines()
        return f"{text} {last[-1][:200]}" if last else text

    def request(self, message: dict, timeout: float, cancelled=None) -> dict:
        waiter: queue.Queue = queue.Queue()
        with self._lock:
            self._waiting[message["id"]] = waiter
        try:
            self.send(message)
            deadline = time.monotonic() + timeout
            while True:
                if cancelled is not None and cancelled.is_set():
                    raise McpError("Stopped.")
                if time.monotonic() > deadline:
                    raise McpError(f"The server didn't answer within {timeout:.0f} seconds.")
                if not self.alive and waiter.empty():
                    raise McpError(self._why("The server stopped."))
                try:
                    reply = waiter.get(timeout=0.1)
                except queue.Empty:
                    continue
                if reply is None:
                    raise McpError(self._why("The server stopped."))
                return reply
        finally:
            with self._lock:
                self._waiting.pop(message["id"], None)

    def close(self) -> None:
        if self.alive:
            if os.name == "nt":  # also stop whatever the program started (npx starts node)
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.proc.pid)], capture_output=True,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            if self.proc.poll() is None:
                self.proc.kill()
        for stream in (self.proc.stdin, self.proc.stdout, self.proc.stderr):
            try:
                stream.close()
            except (OSError, ValueError):
                pass


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # following one could hand the user's token to another site


class _Http:
    """A server reached at a web address."""

    def __init__(self, server: dict):
        self.url = server["url"]
        self.headers = dict(server.get("headers", {}))
        self.session = ""
        self.version = PROTOCOL
        self.alive = True
        self._opener = urllib.request.build_opener(_NoRedirect)

    def _post(self, message: dict, timeout: float):
        headers = {
            "Content-Type": "application/json", "Accept": "application/json, text/event-stream",
            "User-Agent": "PeepBot/1.0", **self.headers,
        }
        if message.get("method") != "initialize":
            headers["MCP-Protocol-Version"] = self.version
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        request = urllib.request.Request(self.url, data=json.dumps(message).encode("utf-8"), headers=headers)
        try:
            return self._opener.open(request, timeout=timeout)
        except urllib.error.HTTPError as e:
            if e.code == 404 and self.session:
                self.alive = False  # the session ended: connect again next time
            hint = " Check the token in its headers." if e.code in (401, 403) else ""
            raise McpError(f"The server answered {e.code}.{hint}") from None
        except (urllib.error.URLError, OSError, ValueError) as e:
            raise McpError(f"Couldn't reach the server ({getattr(e, 'reason', e)}).") from None

    def send(self, message: dict) -> None:
        self._post(message, 20).close()

    def _exchange(self, message: dict, timeout: float) -> dict:
        with self._post(message, timeout) as response:
            self.session = response.headers.get("Mcp-Session-Id") or self.session
            if "text/event-stream" in (response.headers.get("Content-Type") or ""):
                data, size = [], 0
                for raw in response:
                    size += len(raw)
                    if size > MAX_REPLY_BYTES:
                        break
                    line = raw.decode("utf-8", "replace").rstrip("\r\n")
                    if line.startswith("data:"):
                        data.append(line[5:].lstrip())
                    elif not line and data:
                        try:
                            reply = json.loads("\n".join(data))
                        except ValueError:
                            reply = None
                        data = []
                        if isinstance(reply, dict) and reply.get("id") == message["id"] and "method" not in reply:
                            return reply
                raise McpError("The server closed the connection without answering.")
            try:
                reply = json.loads(response.read(MAX_REPLY_BYTES).decode("utf-8", "replace"))
            except ValueError:
                raise McpError("The server's answer wasn't valid JSON.") from None
            if not isinstance(reply, dict):
                raise McpError("The server's answer wasn't understood.")
            return reply

    def request(self, message: dict, timeout: float, cancelled=None) -> dict:
        answer: queue.Queue = queue.Queue()

        def work() -> None:
            try:
                answer.put(self._exchange(message, timeout))
            except McpError as e:
                answer.put(e)
            except Exception as e:  # noqa: BLE001 - hand any network failure to the caller
                answer.put(McpError(f"Connection problem ({e})."))

        threading.Thread(target=work, daemon=True).start()
        deadline = time.monotonic() + timeout + 1
        while True:
            if cancelled is not None and cancelled.is_set():
                raise McpError("Stopped.")
            if time.monotonic() > deadline:
                raise McpError(f"The server didn't answer within {timeout:.0f} seconds.")
            try:
                reply = answer.get(timeout=0.1)
            except queue.Empty:
                continue
            if isinstance(reply, McpError):
                raise reply
            return reply

    def close(self) -> None:
        self.alive = False


# --------------------------------------------------------------------------- #
# One connection, and all of them together
# --------------------------------------------------------------------------- #
class Connection:
    def __init__(self, server: dict, cwd: str | None = None):
        self.server = server
        self.cwd = cwd
        self.status = "connecting"
        self.error = ""
        self.tools: list[dict] = []
        self.transport = None
        self.settled = threading.Event()
        self.failed_at = 0.0
        self._closed = False
        self._next = 0
        self._lock = threading.Lock()
        threading.Thread(target=self._connect, daemon=True).start()

    def _call(self, method: str, params: dict, timeout: float, cancelled=None) -> dict:
        with self._lock:
            self._next += 1
            number = self._next
        reply = self.transport.request(
            {"jsonrpc": "2.0", "id": number, "method": method, "params": params}, timeout, cancelled)
        if reply.get("error"):
            raise McpError(str((reply["error"] or {}).get("message") or "The server reported an error.")[:400])
        result = reply.get("result")
        return result if isinstance(result, dict) else {}

    def _connect(self) -> None:
        try:
            self.transport = _Http(self.server) if self.server["transport"] == "http" else _Stdio(self.server, self.cwd)
            if self._closed:
                raise McpError("Closed.")
            agreed = self._call(
                "initialize", {"protocolVersion": PROTOCOL, "capabilities": {}, "clientInfo": CLIENT}, CONNECT_TIMEOUT)
            if isinstance(self.transport, _Http):
                self.transport.version = str(agreed.get("protocolVersion") or PROTOCOL)
            self.transport.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
            tools, cursor = [], None
            for _ in range(10):
                page = self._call("tools/list", {"cursor": cursor} if cursor else {}, CONNECT_TIMEOUT)
                tools += [t for t in page.get("tools") or [] if isinstance(t, dict) and t.get("name")]
                cursor = page.get("nextCursor")
                if not cursor or len(tools) >= MAX_TOOLS_EACH:
                    break
            self.tools = tools[:MAX_TOOLS_EACH]
            self.status = "ready"
        except Exception as e:  # noqa: BLE001 - shown to the user in Settings
            self.status, self.error = "error", str(e)[:400]
            self.failed_at = time.monotonic()
            if self.transport:
                self.transport.close()
        finally:
            self.settled.set()
            if self._closed and self.transport:
                self.transport.close()

    @property
    def stale(self) -> bool:
        """Worth replacing: it died, or it failed a while ago."""
        if self.status == "ready":
            return not self.transport.alive
        return self.status == "error" and time.monotonic() - self.failed_at > RETRY_AFTER

    def call_tool(self, name: str, args: dict, cancelled=None) -> tuple[bool, str, list[str]]:
        result = self._call("tools/call", {"name": name, "arguments": args or {}}, CALL_TIMEOUT, cancelled)
        texts, images = [], []
        for item in result.get("content") or []:
            if not isinstance(item, dict):
                continue
            if item.get("type") == "text":
                texts.append(str(item.get("text") or ""))
            elif item.get("type") == "image" and item.get("data"):
                images.append(f"data:{item.get('mimeType') or 'image/png'};base64,{item['data']}")
            elif item.get("type") == "resource":
                resource = item.get("resource") or {}
                texts.append(str(resource.get("text") or resource.get("uri") or ""))
            elif item.get("type") == "resource_link":
                texts.append(str(item.get("uri") or ""))
        if not texts and result.get("structuredContent") is not None:
            texts.append(json.dumps(result["structuredContent"], ensure_ascii=False))
        text = "\n".join(t for t in texts if t).strip()
        if len(text) > MAX_RESULT:
            text = text[:MAX_RESULT] + f"\n… (truncated, {len(text) - MAX_RESULT} more characters)"
        return not result.get("isError"), text or "(no output)", images[:4]

    def close(self) -> None:
        self._closed = True
        if self.transport:
            self.transport.close()


class Manager:
    """Keeps one connection per enabled server."""

    def __init__(self):
        self._connections: dict[str, Connection] = {}
        self._lock = threading.Lock()

    def sync(self, servers: list[dict], cwd: str | None = None) -> list[Connection]:
        """Start what should be running and stop what shouldn't."""
        wanted = {s["id"]: s for s in servers if s.get("enabled", True)}
        with self._lock:
            for sid in [s for s in self._connections if s not in wanted]:
                self._connections.pop(sid).close()
            for sid, server in wanted.items():
                current = self._connections.get(sid)
                if current is None or current.server != server or current.stale:
                    if current:
                        current.close()
                    self._connections[sid] = Connection(server, cwd)
            return [self._connections[sid] for sid in wanted]

    def specs(self, servers: list[dict], cwd: str | None = None, wait: float = 20.0) -> tuple[list[dict], list[str]]:
        """The tools bots can use now, and the names of servers that couldn't offer theirs."""
        connections = self.sync(servers, cwd)
        deadline = time.monotonic() + wait
        found, missing, taken = [], [], set()
        for connection in connections:
            connection.settled.wait(max(deadline - time.monotonic(), 0))
            server = connection.server
            if connection.status != "ready":
                missing.append(server["name"])
                continue
            short = re.sub(r"[^A-Za-z0-9]+", "_", server["name"]).strip("_")[:16] or server["id"]
            for tool in connection.tools:
                if len(found) >= MAX_TOOLS_ALL:
                    break
                remote = str(tool["name"])
                base = re.sub(r"[^A-Za-z0-9_-]+", "_", f"mcp_{short}_{remote}")[:60]
                name, n = base, 1
                while name in taken:
                    n += 1
                    name = f"{base}_{n}"
                taken.add(name)
                schema, free = portable(tool.get("inputSchema"))
                found.append({
                    "name": name, "title": f"{server['name']}: {remote}", "group": "mcp",
                    # an outside tool counts as a change, unless the user trusts its whole connection
                    "risky": not bool(server.get("trusted")),
                    "description": str(tool.get("description") or remote)[:1024],
                    "parameters": schema, "server": server["id"], "remote": remote, "free": free,
                })
        return found, missing

    def call(self, spec: dict, args: dict, cancelled=None) -> tuple[bool, str, list[str]]:
        with self._lock:
            connection = self._connections.get(spec["server"])
        if connection is None or connection.status != "ready":
            return False, "That connection is no longer available.", []
        try:
            return connection.call_tool(spec["remote"], unpack(args or {}, spec.get("free") or set()), cancelled)
        except McpError as e:
            return False, str(e), []

    def state(self, sid: str) -> dict:
        with self._lock:
            connection = self._connections.get(sid)
        if connection is None:
            return {"status": "off", "error": "", "tools": []}
        return {"status": connection.status, "error": connection.error,
                "tools": [str(t["name"]) for t in connection.tools]}

    def drop(self, sid: str) -> None:
        with self._lock:
            connection = self._connections.pop(sid, None)
        if connection:
            connection.close()

    def close(self) -> None:
        with self._lock:
            connections = list(self._connections.values())
            self._connections.clear()
        for connection in connections:
            connection.close()
