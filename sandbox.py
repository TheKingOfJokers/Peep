"""
Run code in an E2B cloud sandbox (https://e2b.dev).

Optional: the app works without it. It needs
    pip install e2b-code-interpreter
and an E2B API key saved in Settings -> Tools. Each call gets a fresh sandbox,
which is shut down afterwards. The code never runs on this computer.
"""

from __future__ import annotations

import importlib
import importlib.util
import threading

PACKAGE = "e2b-code-interpreter"
MODULE = "e2b_code_interpreter"
# What the tool accepts -> what run_code() expects
LANGUAGES = {"python": "python", "javascript": "js", "bash": "bash"}

RUN_TIMEOUT = 120  # seconds the code may run
SANDBOX_LIFETIME = 180  # seconds before E2B shuts the sandbox down by itself
MAX_CODE_CHARS = 100_000
MAX_OUTPUT_CHARS = 30_000
MAX_PICTURES = 4


def installed() -> bool:
    importlib.invalidate_caches()  # so a fresh `pip install` is noticed
    return importlib.util.find_spec(MODULE) is not None


def _field(result, name: str):
    """A result's png/jpeg data, whether the SDK offers it as a value or a method."""
    value = getattr(result, name, None)
    if value is None:
        method = getattr(result, f"_repr_{name}_", None)
        value = method() if callable(method) else None
    return value


def _clip(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    half = limit // 2
    return f"{text[:half]}\n… {len(text) - limit} characters left out …\n{text[-half:]}"


def _report(execution) -> tuple[bool, str, list[str]]:
    """Turn an E2B Execution into (ok, text, pictures as data URLs)."""
    pictures: list[str] = []
    found = 0
    for result in execution.results or []:
        for kind in ("png", "jpeg"):
            data = _field(result, kind)
            if data:
                found += 1
                if len(pictures) < MAX_PICTURES:
                    pictures.append(f"data:image/{kind};base64,{''.join(str(data).split())}")
                break

    parts: list[str] = []
    stdout = "".join(execution.logs.stdout or []).rstrip()
    stderr = "".join(execution.logs.stderr or []).rstrip()
    if stdout:
        parts.append(stdout)
    if stderr:
        parts.append(f"stderr:\n{stderr}")
    value = getattr(execution, "text", None)  # the value of the last line, if any
    if value:
        parts.append(f"Result: {value}")
    error = execution.error
    if error is not None:
        parts.append(f"{error.name}: {error.value}\n{error.traceback}".rstrip())
    if found:
        shown = len(pictures)
        note = f"{found} image{'s' if found > 1 else ''} produced"
        parts.append(f"({note}; {'shown' if shown == found else f'first {shown} shown'} to the user.)")
    return error is None, _clip("\n\n".join(parts) or "(No output.)"), pictures


def run(api_key: str, args: dict, cancelled=None) -> tuple[bool, str, list[str]]:
    code = str(args.get("code") or "")
    language = str(args.get("language") or "python").strip().lower()
    if not code.strip():
        return False, "There is no code to run.", []
    if len(code) > MAX_CODE_CHARS:
        return False, "That code is too long to send to the sandbox.", []
    if language not in LANGUAGES:
        return False, f"Unsupported language '{language}'. Use one of: {', '.join(LANGUAGES)}.", []
    if not api_key:
        return False, "No E2B key is saved. The user can add one in Settings -> Tools.", []
    if not installed():
        return False, f"The E2B package isn't installed. The user needs to run: pip install {PACKAGE}", []

    try:
        sandbox_class = importlib.import_module(MODULE).Sandbox
        with sandbox_class.create(api_key=api_key, timeout=SANDBOX_LIFETIME) as sandbox:
            # Pressing Stop shuts the sandbox down instead of waiting for the code
            def stop() -> None:
                threading.Thread(target=sandbox.kill, daemon=True).start()

            add_closer = getattr(cancelled, "add_closer", None)
            remove = add_closer(stop) if add_closer else None
            try:
                execution = sandbox.run_code(code, language=LANGUAGES[language], timeout=RUN_TIMEOUT)
            finally:
                if remove:
                    remove()
        return _report(execution)
    except Exception as e:  # noqa: BLE001 - network, key and quota errors all end up here
        message = f"{type(e).__name__}: {e}".replace(api_key, "••••")
        return False, f"E2B couldn't run this. {_clip(message, 2000)}", []
