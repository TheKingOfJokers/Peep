"""
Agent tools, modeled on OpenCode's built-in tool set
(read, write, edit, list, glob, grep, bash -> shell, webfetch).

Every file tool is locked to the workspace folder. Tools that change
files or run commands are marked `risky` and need the user's approval
unless auto-approve is on.
"""

from __future__ import annotations

import fnmatch
import json
import os
import codecs
import queue
import re
import subprocess
import threading
import time
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode

IGNORED_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build",
    ".next", ".cache", ".idea", ".vscode",
}

# Folders tools may never touch (the app's own data folder holds API keys).
PROTECTED_DIRS: set[Path] = set()

# When the user allows it, file tools reach the whole computer, not just the project folder.
# Some places stay closed even then: Windows itself, installed programs, and the folders where
# browsers and other apps keep passwords, cookies and keys.
FULL_ACCESS = False


def _private_places() -> list[Path]:
    home = Path.home()
    env = os.environ
    places = [
        env.get("SystemRoot") or "C:\\Windows", env.get("ProgramFiles") or "C:\\Program Files",
        env.get("ProgramFiles(x86)") or "C:\\Program Files (x86)", env.get("ProgramData") or "C:\\ProgramData",
        env.get("APPDATA") or home / "AppData" / "Roaming", env.get("LOCALAPPDATA") or home / "AppData" / "Local",
        home / ".ssh", home / ".aws", home / ".gnupg", home / ".azure", home / ".kube", home / ".docker",
    ]
    out = []
    for p in places:
        try:
            out.append(Path(p).resolve())
        except OSError:
            pass
    return out


PRIVATE_PLACES = _private_places()
MAX_LIST = 100
MAX_READ_LINES = 2000
MAX_LINE_CHARS = 2000
MAX_OUTPUT_CHARS = 30_000
MAX_FETCH_BYTES = 5 * 1024 * 1024


class ToolError(Exception):
    """A tool failed; the message is returned to the model."""


# --------------------------------------------------------------------------- #
# Tool definitions (JSON schema shared by OpenAI and Anthropic formats)
# --------------------------------------------------------------------------- #
TOOLS: list[dict] = [
    {
        "name": "read",
        "title": "Read",
        "risky": False,
        "description": (
            "Read a text file from the workspace. Returns lines prefixed with line numbers. "
            "Use offset/limit for large files."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "filePath": {"type": "string", "description": "Path relative to the workspace, or an absolute path."},
                "offset": {"type": "integer", "description": "1-based line number to start from."},
                "limit": {"type": "integer", "description": "Number of lines to read (default 2000)."},
            },
            "required": ["filePath"],
        },
    },
    {
        "name": "list",
        "title": "List",
        "risky": False,
        "description": "List files and folders as a tree. Common build/vendor folders are skipped.",
        "parameters": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Folder to list (default: workspace root)."}},
        },
    },
    {
        "name": "glob",
        "title": "Glob",
        "risky": False,
        "description": "Find files by glob pattern, e.g. '**/*.py'. Newest files first.",
        "parameters": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Glob pattern."},
                "path": {"type": "string", "description": "Folder to search in (default: workspace root)."},
            },
            "required": ["pattern"],
        },
    },
    {
        "name": "grep",
        "title": "Search",
        "risky": False,
        "description": "Search file contents with a regular expression. Returns path:line: text.",
        "parameters": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Regular expression."},
                "path": {"type": "string", "description": "Folder to search in (default: workspace root)."},
                "include": {"type": "string", "description": "Only files matching this glob, e.g. '*.py'."},
            },
            "required": ["pattern"],
        },
    },
    {
        "name": "write",
        "title": "Write",
        "risky": True,
        "description": "Create or overwrite a file with the given content. Prefer `edit` for changing existing files.",
        "parameters": {
            "type": "object",
            "properties": {
                "filePath": {"type": "string", "description": "Path relative to the workspace, or an absolute path."},
                "content": {"type": "string", "description": "Full file content."},
            },
            "required": ["filePath", "content"],
        },
    },
    {
        "name": "edit",
        "title": "Edit",
        "risky": True,
        "description": (
            "Replace exact text in a file. `oldString` must match exactly once unless replaceAll is true. "
            "Read the file first so the match is exact."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "filePath": {"type": "string", "description": "Path relative to the workspace, or an absolute path."},
                "oldString": {"type": "string", "description": "Exact text to replace."},
                "newString": {"type": "string", "description": "Replacement text."},
                "replaceAll": {"type": "boolean", "description": "Replace every occurrence."},
            },
            "required": ["filePath", "oldString", "newString"],
        },
    },
    {
        "name": "shell",
        "title": "Run",
        "risky": True,
        "description": (
            "Run a PowerShell command in the workspace folder (Windows). Returns exit code and output. "
            "Avoid interactive or never-ending commands."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "command": {"type": "string", "description": "PowerShell command."},
                "timeout": {"type": "integer", "description": "Seconds before the command is stopped (default 120, max 600)."},
            },
            "required": ["command"],
        },
    },
    {
        "name": "sandbox",
        "title": "Run code",
        "risky": True,
        "description": (
            "Run code in a fresh, isolated E2B cloud sandbox and get its output. Use it for calculations, "
            "data work, charts and trying code out. The sandbox cannot see the workspace files, so put any "
            "data it needs in the code. Nothing is kept between calls. Charts are shown to the user."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "The code to run."},
                "language": {
                    "type": "string",
                    "enum": ["python", "javascript", "bash"],
                    "description": "Language of the code (default python).",
                },
            },
            "required": ["code"],
        },
    },
    {
        "name": "desktop",
        "title": "Use the desktop",
        "risky": True,
        "description": (
            "Use your own cloud computer: a Linux desktop (1024x768) with Firefox and other apps, that the user can "
            "watch live. FOR WEBSITES, PREFER THE PAGE READER (fast, no pictures): go (url) opens a page in Chrome and "
            "returns it as text with numbered items; read refreshes that view; click_item / type_item (id, text, "
            "submit=true presses enter) act on a number from the list and return the new page; press (keys), "
            "scroll_page (direction, amount) and back work the same way. Only use the picture actions when the reader "
            "can't see something (canvas, games, popups, other apps). The picture actions return a fresh screenshot, "
            "so look before you click. Actions: screenshot; "
            "click / double_click / right_click at x,y; move to x,y; drag from x,y to to_x,to_y; type text; key "
            "(like 'enter', 'tab', 'ctrl+l', 'ctrl+c'); scroll up/down (amount, optionally at x,y); open a URL or "
            "file (target); launch an app (target, like 'firefox' or 'code'); wait seconds. To browse, open the URL. "
            "Click the middle of what you want, then check the screenshot to see if it worked."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["go", "read", "click_item", "type_item", "press", "scroll_page", "back",
                                                      "screenshot", "click", "double_click", "right_click", "move", "drag",
                                                      "type", "key", "scroll", "open", "launch", "wait"]},
                "url": {"type": "string", "description": "For go: the page address."},
                "id": {"type": "integer", "description": "For click_item and type_item: the number from the page list."},
                "submit": {"type": "boolean", "description": "For type_item: press enter after typing."},
                "x": {"type": "integer", "description": "Pixels from the left (0-1023)."},
                "y": {"type": "integer", "description": "Pixels from the top (0-767)."},
                "to_x": {"type": "integer", "description": "For drag: where to drop, from the left."},
                "to_y": {"type": "integer", "description": "For drag: where to drop, from the top."},
                "text": {"type": "string", "description": "For type: the text to type."},
                "keys": {"type": "string", "description": "For key: a key or combo, like 'enter' or 'ctrl+l'."},
                "direction": {"type": "string", "enum": ["up", "down"], "description": "For scroll."},
                "amount": {"type": "integer", "description": "For scroll: how far (1-20, default 3)."},
                "target": {"type": "string", "description": "For open: a URL or file. For launch: the app's name."},
                "seconds": {"type": "number", "description": "For wait: how long (up to 10)."},
            },
            "required": ["action"],
        },
    },
    {
        "name": "git",
        "title": "Look at git",
        "risky": False,
        "description": (
            "Look at the project's git repository without changing it. Actions: status (changed files and branch); "
            "diff (what changed; staged=true for what's about to be committed; path to narrow it); log (recent commits, "
            "count); branches; show (one commit, ref). Check status and diff before you commit."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["status", "diff", "log", "branches", "show"]},
                "path": {"type": "string", "description": "For diff: one file or folder."},
                "staged": {"type": "boolean", "description": "For diff: only what is staged."},
                "count": {"type": "integer", "description": "For log: how many commits (default 15)."},
                "ref": {"type": "string", "description": "For show: a commit hash or branch."},
            },
            "required": ["action"],
        },
    },
    {
        "name": "git_save",
        "title": "Save with git",
        "risky": True,
        "description": (
            "Change the local git repository. Actions: commit (stages all changes, or just files, then commits with "
            "message: one short line saying what changed and why); new_branch (make and switch to branch); switch (to an "
            "existing branch); pull (get the latest from GitHub, fast-forward only). For anything bigger than a small fix, "
            "make a branch before committing."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["commit", "new_branch", "switch", "pull"]},
                "message": {"type": "string", "description": "For commit: the commit message."},
                "files": {"type": "array", "items": {"type": "string"}, "description": "For commit: only these paths (default: everything changed)."},
                "branch": {"type": "string", "description": "For new_branch and switch: the branch name, like fix/login-bug."},
            },
            "required": ["action"],
        },
    },
    {
        "name": "github",
        "title": "Push to GitHub",
        "risky": True,
        "description": (
            "Send work to GitHub using the user's connected account. Actions: push (the current branch to origin; never "
            "forced); pull_request (open one from the current branch: title, body, optional base, draft); "
            "list_pull_requests. Commit first. Give the user the pull request's link."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["push", "pull_request", "list_pull_requests"]},
                "title": {"type": "string", "description": "For pull_request: the title."},
                "body": {"type": "string", "description": "For pull_request: what changed and how it was checked."},
                "base": {"type": "string", "description": "For pull_request: the branch to merge into (default: the repo's default branch)."},
                "draft": {"type": "boolean", "description": "For pull_request: open it as a draft."},
            },
            "required": ["action"],
        },
    },
    {
        "name": "webfetch",
        "title": "Fetch",
        "risky": False,
        "description": "Fetch a web page and return its readable text.",
        "parameters": {
            "type": "object",
            "properties": {"url": {"type": "string", "description": "http(s) URL."}},
            "required": ["url"],
        },
    },
    {
        "name": "websearch",
        "title": "Search",
        "risky": False,
        "description": (
            "Search the web and return the top results as numbered titles, links and short descriptions. "
            "Use it to find current information, then fetch a result for the full page."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "What to search for."},
                "limit": {"type": "integer", "description": "How many results (1-10, default 5)."},
            },
            "required": ["query"],
        },
    },
]

def _spec(name, title, group, risky, description, properties, required):
    return {
        "name": name, "title": title, "group": group, "risky": risky, "description": description,
        "parameters": {"type": "object", "properties": properties, "required": required},
    }


def _text(description):
    return {"type": "string", "description": description}


# these don't touch the project folder: the app handles them itself (see agents.py)
TOOLS += [
    _spec("message_agent", "Message", "team", False,
          "Open a text chat with a colleague, or continue it: ask for help, hand over a piece of work, or get a result "
          "checked. They can use their own tools, and their reply is returned to you.",
          {"agent_id": _text("The colleague's agent_id or name."),
           "message": _text("What to say. Include everything they need to know.")},
          ["agent_id", "message"]),
    _spec("todo", "Checklist", "self", False,
          "Show and update your checklist for the current task. Send the whole list every time.",
          {"items": {"type": "array", "description": "The full list, in order.", "items": {
              "type": "object",
              "properties": {"text": _text("The step, in a few words."),
                             "status": {"type": "string", "enum": ["pending", "doing", "done"]}},
              "required": ["text", "status"]}}},
          ["items"]),
    _spec("use_skill", "Use skill", "self", False,
          "Read one of your saved skills before applying it.",
          {"name": _text("The skill's name.")}, ["name"]),
    _spec("save_skill", "Save skill", "self", True,
          "Create a skill, or rewrite one with the same name: a repeatable method you can follow in later chats.",
          {"name": _text("Short name."), "description": _text("One line saying when to use it."),
           "instructions": _text("Numbered steps, self-contained.")},
          ["name", "description", "instructions"]),
    _spec("delete_skill", "Delete skill", "self", True,
          "Delete one of your skills.", {"name": _text("The skill's name.")}, ["name"]),
    _spec("remember", "Remember", "self", True,
          "Keep a short note for later chats: a lasting preference or project fact. Never passwords or keys.",
          {"note": _text("One sentence.")}, ["note"]),
    _spec("forget", "Forget", "self", True,
          "Remove one of your remembered notes.", {"id": _text("The note's id, shown in brackets.")}, ["id"]),
]

TOOLS_BY_NAME = {t["name"]: t for t in TOOLS}


def openai_schema(enabled: list[dict]) -> list[dict]:
    return [
        {"type": "function", "function": {"name": t["name"], "description": t["description"], "parameters": t["parameters"]}}
        for t in enabled
    ]


def anthropic_schema(enabled: list[dict]) -> list[dict]:
    return [{"name": t["name"], "description": t["description"], "input_schema": t["parameters"]} for t in enabled]


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _resolve(workspace: Path, raw: str | None) -> Path:
    target = Path(os.path.expandvars(os.path.expanduser(str(raw or "."))))
    if not target.is_absolute():
        target = workspace / target
    target = target.resolve()
    inside = target == workspace or target.is_relative_to(workspace)
    if not inside and not FULL_ACCESS:
        raise ToolError(
            f"'{raw}' is outside the project folder ({workspace}). The user can allow the whole PC in "
            "Settings > Tools, or choose another project folder."
        )
    if _is_protected(target):
        raise ToolError(f"'{raw}' is protected and can't be accessed.")
    if not inside and any(target == p or target.is_relative_to(p) for p in PRIVATE_PLACES):
        raise ToolError(f"'{raw}' is in a private or system folder and stays closed to bots.")
    return target


def _is_protected(p: Path) -> bool:
    return any(p == d or p.is_relative_to(d) for d in PROTECTED_DIRS)


def _rel(workspace: Path, p: Path) -> str:
    try:
        return str(p.relative_to(workspace)) or "."
    except ValueError:
        return str(p)


def _truncate(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n… (truncated, {len(text) - limit} more characters)"


def _is_binary(path: Path) -> bool:
    try:
        with path.open("rb") as f:
            return b"\0" in f.read(4096)
    except OSError:
        return False


def _walk_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d for d in dirnames
            if d not in IGNORED_DIRS and not d.startswith(".") and not _is_protected(Path(dirpath, d).resolve())
        )
        for name in sorted(filenames):
            yield Path(dirpath) / name


# --------------------------------------------------------------------------- #
# Tool implementations
# --------------------------------------------------------------------------- #
def _read(ws: Path, a: dict) -> str:
    path = _resolve(ws, a.get("filePath"))
    if not path.is_file():
        raise ToolError(f"File not found: {_rel(ws, path)}")
    if _is_binary(path):
        raise ToolError(f"{_rel(ws, path)} is a binary file.")
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    offset = max(int(a.get("offset") or 1), 1)
    limit = min(max(int(a.get("limit") or MAX_READ_LINES), 1), MAX_READ_LINES)
    chunk = lines[offset - 1 : offset - 1 + limit]
    out = [f"{i:>5}\t{line[:MAX_LINE_CHARS]}" for i, line in enumerate(chunk, start=offset)]
    rest = len(lines) - (offset - 1 + len(chunk))
    if rest > 0:
        out.append(f"… {rest} more lines. Use offset={offset + len(chunk)} to continue.")
    return "\n".join(out) or "(empty file)"


def _list(ws: Path, a: dict) -> str:
    root = _resolve(ws, a.get("path"))
    if not root.is_dir():
        raise ToolError(f"Not a folder: {_rel(ws, root)}")
    out, count = [f"{_rel(ws, root)}/"], 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d for d in dirnames
            if d not in IGNORED_DIRS and not d.startswith(".") and not _is_protected(Path(dirpath, d).resolve())
        )
        depth = len(Path(dirpath).relative_to(root).parts)
        indent = "  " * (depth + 1)
        if depth:
            out.append("  " * depth + Path(dirpath).name + "/")
        for name in sorted(filenames):
            out.append(indent + name)
            count += 1
            if count >= MAX_LIST:
                out.append(f"… (stopped at {MAX_LIST} files)")
                return "\n".join(out)
    return "\n".join(out)


def _glob(ws: Path, a: dict) -> str:
    root = _resolve(ws, a.get("path"))
    pattern = a.get("pattern") or "*"
    matches = [
        p for p in root.glob(pattern)
        if p.is_file()
        and not any(part in IGNORED_DIRS for part in p.relative_to(root).parts)
        and not _is_protected(p.resolve())
    ]
    matches.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    if not matches:
        return "No files found."
    lines = [_rel(ws, p) for p in matches[:MAX_LIST]]
    if len(matches) > MAX_LIST:
        lines.append(f"… {len(matches) - MAX_LIST} more")
    return "\n".join(lines)


def _grep(ws: Path, a: dict) -> str:
    root = _resolve(ws, a.get("path"))
    try:
        rx = re.compile(a.get("pattern") or "")
    except re.error as e:
        raise ToolError(f"Invalid regex: {e}") from None
    include = a.get("include")
    results = []
    for f in _walk_files(root):
        if include and not fnmatch.fnmatch(f.name, include):
            continue
        try:
            if f.stat().st_size > 1_000_000 or _is_binary(f):
                continue
            for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if rx.search(line):
                    results.append(f"{_rel(ws, f)}:{n}: {line.strip()[:300]}")
                    if len(results) >= MAX_LIST:
                        results.append(f"… (stopped at {MAX_LIST} matches)")
                        return "\n".join(results)
        except OSError:
            continue
    return "\n".join(results) or "No matches."


def _write(ws: Path, a: dict) -> str:
    path = _resolve(ws, a.get("filePath"))
    content = a.get("content")
    if content is None:
        raise ToolError("content is required.")
    existed = path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return f"{'Updated' if existed else 'Created'} {_rel(ws, path)} ({len(content.splitlines())} lines)."


def _edit(ws: Path, a: dict) -> str:
    path = _resolve(ws, a.get("filePath"))
    if not path.is_file():
        raise ToolError(f"File not found: {_rel(ws, path)}")
    old, new = a.get("oldString"), a.get("newString")
    if not old:
        raise ToolError("oldString is required.")
    if new is None:
        raise ToolError("newString is required.")
    if old == new:
        raise ToolError("oldString and newString are identical.")

    raw = path.read_bytes().decode("utf-8", errors="replace")
    # Files may use CRLF while the model sends LF.
    if old not in raw and "\r\n" in raw:
        old, new = old.replace("\n", "\r\n"), new.replace("\n", "\r\n")
    count = raw.count(old)
    if count == 0:
        raise ToolError("oldString was not found. Read the file and copy the text exactly.")
    if count > 1 and not a.get("replaceAll"):
        raise ToolError(f"oldString matches {count} places. Add more context or set replaceAll.")
    path.write_bytes((raw.replace(old, new) if a.get("replaceAll") else raw.replace(old, new, 1)).encode("utf-8"))
    return f"Edited {_rel(ws, path)} ({count if a.get('replaceAll') else 1} replacement{'s' if count > 1 and a.get('replaceAll') else ''})."


ANSI = re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\)|[@-_])")
MAX_KEPT_OUTPUT = 400_000


def _stop_tree(proc: subprocess.Popen) -> None:
    """Stop a command and everything it started."""
    if proc.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if proc.poll() is None:
        proc.kill()


def _shell(ws: Path, a: dict, on_output=None, cancelled=None) -> str:
    """Run a command, handing its output to `on_output` as it appears."""
    command = (a.get("command") or "").strip()
    if not command:
        raise ToolError("command is required.")
    try:
        timeout = min(max(int(a.get("timeout") or 120), 1), 600)
    except (TypeError, ValueError):
        timeout = 120
    setup = "[Console]::OutputEncoding = [Text.Encoding]::UTF8; $ProgressPreference = 'SilentlyContinue'; "
    script = setup + command
    proc = subprocess.Popen(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
        cwd=ws,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        bufsize=0,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    chunks: queue.Queue = queue.Queue()

    def pump() -> None:
        try:
            while True:
                data = proc.stdout.read(4096)
                if not data:
                    break
                chunks.put(data)
        except (OSError, ValueError):
            pass
        finally:
            chunks.put(None)

    threading.Thread(target=pump, daemon=True).start()
    decoder = codecs.getincrementaldecoder("utf-8")("replace")
    kept, kept_size, dropped = [], 0, 0
    deadline = time.monotonic() + timeout
    ended_at = None
    try:
        while True:
            if cancelled is not None and cancelled.is_set():
                raise ToolError("Stopped.")
            now = time.monotonic()
            if now > deadline:
                partial = ANSI.sub("", "".join(kept)).strip()
                raise ToolError(f"Command timed out after {timeout}s." + (f"\n{_truncate(partial)}" if partial else ""))
            if proc.poll() is not None:
                ended_at = ended_at or now
                if now - ended_at > 1.5:
                    break  # something it started is still holding the output open
            try:
                data = chunks.get(timeout=0.1)
            except queue.Empty:
                if on_output:
                    on_output("")  # a chance to send what is waiting
                continue
            if data is None:
                break
            text = decoder.decode(data)
            if not text:
                continue
            if kept_size < MAX_KEPT_OUTPUT:
                kept.append(text)
                kept_size += len(text)
            else:
                dropped += len(text)
            if on_output:
                on_output(ANSI.sub("", text))
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass
    finally:
        _stop_tree(proc)
    out = ANSI.sub("", "".join(kept)).replace("\r\n", "\n").replace(setup, "").strip()
    if dropped:
        out += f"\n… ({dropped} more characters not kept)"
    code = proc.returncode if proc.returncode is not None else -1
    return _truncate(f"exit code {code}\n{out}")


class _TextExtractor(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "head"}
    BLOCK = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article", "pre"}

    def __init__(self):
        super().__init__()
        self.parts, self._skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self._skip += 1
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def _webfetch(ws: Path, a: dict) -> str:
    url = (a.get("url") or "").strip()
    if not url.startswith(("http://", "https://")):
        raise ToolError("URL must start with http:// or https://")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Peep Bot desktop app)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            ctype = resp.headers.get("Content-Type", "")
            body = resp.read(MAX_FETCH_BYTES).decode(resp.headers.get_content_charset() or "utf-8", errors="replace")
    except Exception as e:  # noqa: BLE001 - surface any network error to the model
        raise ToolError(f"Fetch failed: {e}") from None
    if "html" in ctype:
        parser = _TextExtractor()
        parser.feed(body)
        body = re.sub(r"\n\s*\n+", "\n\n", "".join(parser.parts))
        body = re.sub(r"[ \t]+", " ", body).strip()
    return _truncate(body, 50_000)


SEARCH_URL = "https://api.search.brave.com/res/v1/web/search"
SEARCH_KEY_HELP = "Web search needs a free Brave Search API key. Add it in Settings → Tools."
MAX_SEARCH_RESULTS = 10


def _websearch(ws: Path, a: dict, api_key: str = "") -> str:
    query = " ".join(str(a.get("query") or "").split())
    if not query:
        raise ToolError("query is required.")
    if not api_key:
        raise ToolError(SEARCH_KEY_HELP)
    try:
        limit = min(max(int(a.get("limit") or 5), 1), MAX_SEARCH_RESULTS)
    except (TypeError, ValueError):
        limit = 5
    req = urllib.request.Request(
        f"{SEARCH_URL}?{urlencode({'q': query, 'count': limit})}",
        headers={"Accept": "application/json", "X-Subscription-Token": api_key, "User-Agent": "PeepBot/1.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read(MAX_FETCH_BYTES).decode("utf-8", errors="replace") or "{}")
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise ToolError("The web search key was refused. Check it in Settings → Tools.") from None
        if e.code == 429:
            raise ToolError("The web search limit was reached for now. Try again in a minute.") from None
        raise ToolError(f"Search failed (HTTP {e.code}).") from None
    except Exception as e:  # noqa: BLE001 - surface any network error to the model
        raise ToolError(f"Search failed: {e}") from None
    found = [r for r in (data.get("web") or {}).get("results") or [] if r.get("url") and r.get("title")][:limit]
    if not found:
        return f"No results for '{query}'. Try different words."
    lines = []
    for i, r in enumerate(found, 1):
        title = re.sub(r"<[^>]+>", "", str(r["title"]))  # Brave wraps the matched words in tags
        lines.append(f"{i}. {' '.join(title.split())}")
        lines.append(f"   {r['url']}")
        text = " ".join(re.sub(r"<[^>]+>", "", str(r.get("description") or "")).split())
        if text:
            lines.append(f"   {text}")
    return "\n".join(lines)


IMPLEMENTATIONS = {
    "read": _read, "list": _list, "glob": _glob, "grep": _grep,
    "write": _write, "edit": _edit, "shell": _shell, "webfetch": _webfetch,
    "websearch": _websearch,
}


def run_tool(name: str, args: dict, workspace: Path, on_output=None, cancelled=None) -> tuple[bool, str]:
    """Run a tool. Returns (ok, output)."""
    fn = IMPLEMENTATIONS.get(name)
    if fn is None:
        return False, f"Unknown tool: {name}"
    try:
        if name == "shell":
            return True, _shell(workspace.resolve(), args or {}, on_output, cancelled)
        return True, fn(workspace.resolve(), args or {})
    except ToolError as e:
        return False, str(e)
    except Exception as e:  # noqa: BLE001
        return False, f"{type(e).__name__}: {e}"
