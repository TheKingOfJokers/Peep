"""Codespace bridge: lets your own website run tasks inside this workspace over HTTP.

Every request needs "Authorization: Bearer <AGENT_SECRET_KEY>". Whoever holds
that key can run any command here, so treat it like a password.
"""

from __future__ import annotations

import asyncio
import hmac
import logging
import os
import shutil
import signal
import subprocess
from pathlib import Path
from typing import Literal

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

BRIDGE_DIR = Path(__file__).resolve().parent
load_dotenv(BRIDGE_DIR / ".env")

SECRET = os.getenv("AGENT_SECRET_KEY", "").strip()
ORIGINS = [o.strip().rstrip("/") for o in os.getenv("ALLOWED_ORIGIN", "").split(",") if o.strip()] or ["*"]
WORKSPACE = Path(os.getenv("WORKSPACE_DIR", "").strip() or BRIDGE_DIR.parent).expanduser().resolve()

MIN_SECRET_LENGTH = 24
MAX_TIMEOUT = 600
MAX_OUTPUT_BYTES = 1_000_000  # per stream
MAX_FILE_BYTES = 2_000_000
MAX_REQUEST_BYTES = 5_000_000
MAX_LIST_ENTRIES = 2000
MAX_PARALLEL_COMMANDS = 4

if len(SECRET) < MIN_SECRET_LENGTH:
    raise SystemExit(
        f"AGENT_SECRET_KEY is missing or shorter than {MIN_SECRET_LENGTH} characters.\n"
        'Create one with:  python -c "import secrets; print(secrets.token_urlsafe(32))"\n'
        "and put it in the .env file next to server.py."
    )
if not WORKSPACE.is_dir():
    raise SystemExit(f"WORKSPACE_DIR is not a folder: {WORKSPACE}")

log = logging.getLogger("bridge")
command_slots = asyncio.Semaphore(MAX_PARALLEL_COMMANDS)
app = FastAPI(title="Codespace bridge", docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def require_key(request: Request, call_next):
    scheme, _, token = request.headers.get("authorization", "").partition(" ")
    # compare_digest takes the same time however much of the key is right
    if scheme.lower() != "bearer" or not hmac.compare_digest(token.strip().encode(), SECRET.encode()):
        return JSONResponse({"detail": "Unauthorized"}, status_code=401, headers={"WWW-Authenticate": "Bearer"})
    length = request.headers.get("content-length")
    if request.method == "POST" and (length is None or not length.isdigit() or int(length) > MAX_REQUEST_BYTES):
        return JSONResponse({"detail": "Request body is missing a length or is too large"}, status_code=413)
    return await call_next(request)


# Added after the key check so it wraps it: browser preflight requests (which can't
# carry the key) are answered here, and 401 replies still get CORS headers.
app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


class CommandRequest(BaseModel):
    command: str = Field(min_length=1, max_length=20_000)
    timeout: float = Field(default=30, ge=1, le=MAX_TIMEOUT)


class FileRequest(BaseModel):
    action: Literal["read", "write", "list"]
    path: str = Field(default=".", max_length=4096)
    content: str | None = None


@app.get("/health")
async def health():
    return {"status": "ok"}


# --------------------------------------------------------------------------- commands
def _command_env() -> dict[str, str]:
    env = os.environ.copy()
    env.pop("AGENT_SECRET_KEY", None)  # commands never need to see the key
    return env


def _kill_tree(process: asyncio.subprocess.Process) -> None:
    """Kill the shell and everything it started."""
    try:
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGKILL)
        else:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True, check=False)
    except (ProcessLookupError, PermissionError):
        pass


async def _collect(stream: asyncio.StreamReader, buffer: bytearray) -> None:
    # Keep reading even when full, so a chatty command can't block on a full pipe
    while chunk := await stream.read(65536):
        buffer += chunk[: max(0, MAX_OUTPUT_BYTES + 1 - len(buffer))]


def _text(buffer: bytearray) -> str:
    text = bytes(buffer[:MAX_OUTPUT_BYTES]).decode("utf-8", errors="replace")
    return text + "\n[output truncated]" if len(buffer) > MAX_OUTPUT_BYTES else text


async def _start(command: str) -> asyncio.subprocess.Process:
    options: dict = {
        "cwd": WORKSPACE,
        "env": _command_env(),
        "stdin": asyncio.subprocess.DEVNULL,
        "stdout": asyncio.subprocess.PIPE,
        "stderr": asyncio.subprocess.PIPE,
    }
    bash = shutil.which("bash") if os.name == "posix" else None
    if os.name == "posix":
        options["start_new_session"] = True  # its own process group, so it can be killed whole
    if bash:
        return await asyncio.create_subprocess_exec(bash, "-c", command, **options)
    return await asyncio.create_subprocess_shell(command, **options)


@app.post("/run-command")
async def run_command(body: CommandRequest):
    if command_slots.locked():
        raise HTTPException(429, "Too many commands are already running")
    async with command_slots:
        log.info("run: %s", body.command)
        try:
            process = await _start(body.command)
        except (OSError, ValueError) as error:
            raise HTTPException(400, f"Couldn't start the command: {error}") from None

        out, err = bytearray(), bytearray()
        tasks = [
            asyncio.create_task(_collect(process.stdout, out)),
            asyncio.create_task(_collect(process.stderr, err)),
            asyncio.create_task(process.wait()),
        ]
        timed_out = False
        try:
            _, unfinished = await asyncio.wait(tasks, timeout=body.timeout)
            if unfinished:
                timed_out = True
                _kill_tree(process)
                await asyncio.wait(unfinished, timeout=5)
        finally:
            # also covers a client that disconnects or the server shutting down
            if process.returncode is None:
                _kill_tree(process)
            for task in tasks:
                task.cancel()

        stderr = _text(err)
        if timed_out:
            stderr += f"\n[killed: still running after {body.timeout:g}s]"
        return {
            "stdout": _text(out),
            "stderr": stderr,
            "exit_code": 124 if timed_out else process.returncode,  # 124 = timed out, as in coreutils
            "timed_out": timed_out,
        }


# --------------------------------------------------------------------------- files
def _resolve(raw: str) -> Path:
    """Turn a requested path into a real one that is guaranteed to be inside the workspace."""
    try:
        # resolve() follows "..", absolute paths and symlinks before we check
        target = (WORKSPACE / raw).resolve()
    except (OSError, ValueError, RuntimeError):
        raise HTTPException(400, "Invalid path") from None
    if not target.is_relative_to(WORKSPACE):
        raise HTTPException(403, "That path is outside the workspace")
    # the bridge's own code and .env stay off limits to the file endpoint
    if BRIDGE_DIR != WORKSPACE and target.is_relative_to(BRIDGE_DIR):
        raise HTTPException(403, "The bridge's own folder is protected")
    if target.name.lower() == ".env" and target.parent == BRIDGE_DIR:
        raise HTTPException(403, "The bridge's settings file is protected")
    return target


def _relative(path: Path) -> str:
    return path.relative_to(WORKSPACE).as_posix()


@app.post("/file")
def file_action(body: FileRequest):
    target = _resolve(body.path)
    try:
        if body.action == "list":
            if not target.is_dir():
                raise HTTPException(404, "Folder not found")
            entries = []
            for child in sorted(target.iterdir(), key=lambda p: p.name.lower())[:MAX_LIST_ENTRIES]:
                kind = "symlink" if child.is_symlink() else "directory" if child.is_dir() else "file"
                size = child.stat().st_size if kind == "file" else None
                entries.append({"name": child.name, "type": kind, "size": size})
            return {"path": _relative(target), "entries": entries}

        if body.action == "read":
            if not target.is_file():
                raise HTTPException(404, "File not found")
            if target.stat().st_size > MAX_FILE_BYTES:
                raise HTTPException(413, "File is too large to read")
            try:
                content = target.read_bytes().decode("utf-8")
            except UnicodeDecodeError:
                raise HTTPException(415, "Only UTF-8 text files can be read") from None
            return {"path": _relative(target), "content": content}

        if body.content is None:
            raise HTTPException(422, '"content" is required to write a file')
        data = body.content.encode("utf-8")
        if len(data) > MAX_FILE_BYTES:
            raise HTTPException(413, "Content is too large")
        if target.is_dir():
            raise HTTPException(400, "That path is a folder")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        log.info("write: %s (%d bytes)", _relative(target), len(data))
        return {"path": _relative(target), "bytes_written": len(data)}
    except OSError as error:
        raise HTTPException(400, f"File operation failed: {error.strerror or error}") from None


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    log.info("workspace: %s", WORKSPACE)
    if "*" in ORIGINS:
        log.warning("ALLOWED_ORIGIN is '*': fine for local testing, set your website's address before going public.")
    uvicorn.run(app, host=host, port=port)
