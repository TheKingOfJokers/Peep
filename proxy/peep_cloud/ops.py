"""What the proxy does on E2B for a signed-in user. Everything is stateless: a user's sandbox is found
again by the tags it was created with, so any server instance can pick up where another left off."""
from __future__ import annotations

import base64
import io
import time

from . import quota
from .auth import Denied
from .config import env, num, scrub

SIZE = (1024, 768)
SETTLE = 0.7
MAX_TYPE = 4000
VNC_FILE = "/tmp/.peep-vnc"
WEB_ACTIONS = ("go", "read", "click_item", "type_item", "press", "scroll_page", "back")  # the page reader: text, no screenshot
ACTIONS = ("screenshot", "click", "double_click", "right_click", "move", "drag", "type", "key", "scroll",
           "open", "launch", "wait") + WEB_ACTIONS
READER_FILE = "/tmp/peepweb.py"
LANGUAGES = {"python": "python", "javascript": "js", "bash": "bash"}
MAX_CODE = 100_000
RUN_TIMEOUT = 100
MAX_OUT = 30_000
MAX_PICTURES = 4


def _key() -> str:
    key = env("E2B_API_KEY")
    if not key:
        raise Denied(503, "Peep's cloud isn't set up yet.")
    return key


def _idle() -> int:
    return max(2, num("DESKTOP_IDLE_MINUTES", 15)) * 60


def _list(account: dict | None = None, kind: str | None = None) -> list:
    from e2b import Sandbox, SandboxQuery, SandboxState

    meta = {"app": "peep"}
    if account:
        meta["owner"] = account["id"]
    if kind:
        meta["kind"] = kind
    page = Sandbox.list(query=SandboxQuery(metadata=meta, state=[SandboxState.RUNNING]), limit=100, api_key=_key())
    return list(page.next_items())


def _mine(account: dict):
    found = _list(account, "desktop")
    found.sort(key=lambda s: getattr(s, "started_at", 0) or 0)
    return found[-1] if found else None


def _attach(sandbox_id: str):
    """Reach a desktop that was started by an earlier request (the SDK needs two bits put back by hand)."""
    from e2b_desktop import Sandbox
    from e2b_desktop.main import _VNCServer

    box = Sandbox.connect(sandbox_id, api_key=_key())
    box._display = ":0"
    box._Sandbox__vnc_server = _VNCServer(box)
    return box


def _view(info, box=None) -> dict:
    box = box or _attach(info.sandbox_id)
    password = box.files.read(VNC_FILE).strip()
    born = int((info.metadata or {}).get("born") or time.time())
    return {
        "running": True, "id": info.sandbox_id, "started": born, "used": int(time.time()), "error": "", "by": "",
        "url": box.stream.get_url(auth_key=password),
        "view_url": box.stream.get_url(auth_key=password, view_only=True),
        "size": list(SIZE), "installed": True,
    }


def _reader_source() -> str:
    import os

    with open(os.path.join(os.path.dirname(__file__), "peepweb.py"), encoding="utf-8") as f:
        return f.read()


def _web(box, args: dict) -> tuple[bool, str, str]:
    """Run the page reader on the desktop. Text only: it answers with the page as a numbered list, no picture."""
    import json

    if not box.files.exists(READER_FILE):
        # first use on this desktop: E2B's desktop already has Chrome; the reader only needs a small websocket package
        try:
            box.commands.run('python3 -c "import websocket" 2>/dev/null || (apt-get update -qq && '
                             'apt-get install -y -qq python3-websocket)', user="root", timeout=150)
        except Exception as e:  # noqa: BLE001
            return False, scrub(f"Couldn't set up the page reader on this desktop. {type(e).__name__}: {e}")[:400], ""
        box.files.write(READER_FILE, _reader_source())
    payload = base64.b64encode(json.dumps(args).encode()).decode()
    try:
        done = box.commands.run(f"python3 {READER_FILE} {payload}", timeout=45)
    except Exception as e:  # noqa: BLE001 - a non-zero exit or a timeout
        return False, scrub(f"The page reader didn't answer. {type(e).__name__}: {e}")[:500], ""
    try:
        out = json.loads((done.stdout or "").strip().splitlines()[-1])
    except (ValueError, IndexError):
        return False, scrub((done.stderr or done.stdout or "The page reader sent nothing.")[-400:]), ""
    return bool(out.get("ok")), str(out.get("text") or "")[:12000], str(out.get("shot") or "")


def _off() -> dict:
    return {"running": False, "id": "", "url": "", "view_url": "", "started": 0, "used": 0, "error": "", "by": "",
            "size": list(SIZE), "installed": True}


def status(account: dict, body: dict) -> dict:
    info = _mine(account)
    return {
        "account": account["login"], "desktop": _view(info) if info else _off(),
        "limits": quota.limits(),
    }


def desktop_start(account: dict, body: dict) -> dict:
    info = _mine(account)
    if info:
        return _view(info)
    quota.take(account, "desktop", num("DESKTOP_STARTS_PER_DAY", 6), num("GLOBAL_STARTS_PER_DAY", 200))
    if len(_list()) >= num("GLOBAL_MAX_RUNNING", 20):
        raise Denied(503, "Peep's cloud is full right now. Try again in a few minutes.")
    from e2b_desktop import Sandbox

    born = int(time.time())
    box = Sandbox.create(api_key=_key(), resolution=SIZE, timeout=_idle(), network={"allow_public_traffic": True}, metadata={
        "app": "peep", "owner": account["id"], "login": account["login"], "kind": "desktop", "born": str(born)})
    try:
        box.stream.start(require_auth=True)
        box.files.write(VNC_FILE, box.stream.get_auth_key())
    except Exception:
        try:
            box.kill()
        except Exception:  # noqa: BLE001
            pass
        raise
    info = type("Info", (), {"sandbox_id": box.sandbox_id, "metadata": {"born": str(born)}})
    return _view(info, box)


def desktop_stop(account: dict, body: dict) -> dict:
    from e2b import Sandbox

    for info in _list(account, "desktop"):
        try:
            Sandbox.kill(info.sandbox_id, api_key=_key())
        except Exception:  # noqa: BLE001 - already gone
            pass
    return _off()


def _num(args: dict, key: str):
    value = args.get(key)
    try:
        return int(round(float(value))) if value is not None and str(value).strip() != "" else None
    except (TypeError, ValueError):
        return None


def _shot(box) -> str:
    raw = bytes(box.screenshot())
    try:
        from PIL import Image

        out = io.BytesIO()
        Image.open(io.BytesIO(raw)).convert("RGB").save(out, "JPEG", quality=70)
        raw = out.getvalue()
    except Exception:  # noqa: BLE001
        return "png:" + base64.b64encode(raw).decode()
    return base64.b64encode(raw).decode()


def _do(box, action: str, args: dict) -> tuple[bool, str]:
    x, y = _num(args, "x"), _num(args, "y")
    w, h = SIZE
    if x is not None and y is not None and not (0 <= x < w and 0 <= y < h):
        return False, f"({x}, {y}) is off the screen. The screen is {w}x{h}."
    if action in ("click", "double_click", "right_click") and (x is None or y is None):
        return False, f"{action} needs x and y."
    if action == "click":
        box.left_click(x, y)
        return True, f"Clicked at ({x}, {y})."
    if action == "double_click":
        box.double_click(x, y)
        return True, f"Double-clicked at ({x}, {y})."
    if action == "right_click":
        box.right_click(x, y)
        return True, f"Right-clicked at ({x}, {y})."
    if action == "move":
        if x is None or y is None:
            return False, "move needs x and y."
        box.move_mouse(x, y)
        return True, f"Moved the mouse to ({x}, {y})."
    if action == "drag":
        tx, ty = _num(args, "to_x"), _num(args, "to_y")
        if None in (x, y, tx, ty):
            return False, "drag needs x, y, to_x and to_y."
        box.drag((x, y), (tx, ty))
        return True, f"Dragged from ({x}, {y}) to ({tx}, {ty})."
    if action == "type":
        text = str(args.get("text") or "")[:MAX_TYPE]
        if not text:
            return False, "type needs text."
        box.write(text, chunk_size=40, delay_in_ms=20)
        return True, f"Typed {len(text)} characters."
    if action == "key":
        keys = str(args.get("keys") or args.get("text") or "").strip().lower()
        if not keys:
            return False, "key needs keys, like 'enter' or 'ctrl+l'."
        combo = [k.strip() for k in keys.split("+") if k.strip()]
        box.press(combo if len(combo) > 1 else combo[0])
        return True, f"Pressed {keys}."
    if action == "scroll":
        direction = "up" if str(args.get("direction") or "down").lower().startswith("u") else "down"
        amount = max(1, min(20, _num(args, "amount") or 3))
        if x is not None and y is not None:
            box.move_mouse(x, y)
        box.scroll(direction, amount)
        return True, f"Scrolled {direction} {amount}."
    if action == "open":
        target = str(args.get("target") or args.get("text") or "").strip()
        if not target:
            return False, "open needs a target URL or file."
        box.open(target)
        time.sleep(1.5)
        return True, f"Opened {target}."
    if action == "launch":
        app = str(args.get("target") or args.get("text") or "").strip()
        if not app:
            return False, "launch needs the app's name, like firefox."
        box.launch(app)
        time.sleep(2)
        return True, f"Launched {app}."
    if action == "wait":
        seconds = max(0.2, min(10.0, float(args.get("seconds") or 1)))
        time.sleep(seconds)
        return True, f"Waited {seconds:g}s."
    return True, "Here's the screen."


def desktop_act(account: dict, body: dict) -> dict:
    args = body.get("args") if isinstance(body.get("args"), dict) else {}
    action = str(args.get("action") or "screenshot").strip().lower()
    if action not in ACTIONS:
        return {"ok": False, "text": f"Unknown action '{action}'. Use one of: {', '.join(ACTIONS)}.", "shot": ""}
    info = _mine(account)
    if not info:
        desktop_start(account, {})
        info = _mine(account)
        if not info:
            raise Denied(503, "The desktop didn't start. Try again.")
    born = int((info.metadata or {}).get("born") or time.time())
    left = born + num("DESKTOP_MAX_MINUTES", 45) * 60 - int(time.time())
    if left <= 5:
        desktop_stop(account, {})
        raise Denied(429, "Your desktop reached its time limit and was shut down. Start a new one to continue.")
    box = _attach(info.sandbox_id)
    if action in WEB_ACTIONS:  # text in, text out: no screenshot, so no waiting for one
        ok, said, shot = _web(box, args)
        try:
            from e2b import Sandbox

            Sandbox.set_timeout(info.sandbox_id, min(_idle(), left), api_key=_key())
        except Exception:  # noqa: BLE001
            pass
        return {"ok": ok, "text": said, "shot": shot}
    try:
        ok, said = _do(box, action, args)
        if ok and action != "screenshot":
            time.sleep(SETTLE)
        shot = _shot(box) if ok else ""
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "text": scrub(f"The desktop couldn't do that. {type(e).__name__}: {e}")[:600], "shot": ""}
    try:
        from e2b import Sandbox

        Sandbox.set_timeout(info.sandbox_id, min(_idle(), left), api_key=_key())  # keep it alive while in use, up to the cap
    except Exception:  # noqa: BLE001
        pass
    w, h = SIZE
    text = f"{said} The screen is {w}x{h}; the screenshot is attached." if ok else said
    return {"ok": ok, "text": text, "shot": shot}


# ---- code sandbox ----
def _field(result, name: str):
    value = getattr(result, name, None)
    if value is None:
        method = getattr(result, f"_repr_{name}_", None)
        value = method() if callable(method) else None
    return value


def _clip(text: str, limit: int = MAX_OUT) -> str:
    if len(text) <= limit:
        return text
    half = limit // 2
    return f"{text[:half]}\n… {len(text) - limit} characters left out …\n{text[-half:]}"


def _report(execution) -> dict:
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
    value = getattr(execution, "text", None)
    if value:
        parts.append(f"Result: {value}")
    error = execution.error
    if error is not None:
        parts.append(f"{error.name}: {error.value}\n{error.traceback}".rstrip())
    if found:
        shown = len(pictures)
        parts.append(f"({found} image{'s' if found > 1 else ''} produced; "
                     f"{'shown' if shown == found else f'first {shown} shown'} to the user.)")
    return {"ok": error is None, "text": _clip("\n\n".join(parts) or "(No output.)"), "pictures": pictures}


def sandbox_run(account: dict, body: dict) -> dict:
    code = str(body.get("code") or "")
    language = str(body.get("language") or "python").strip().lower()
    if not code.strip():
        return {"ok": False, "text": "There is no code to run.", "pictures": []}
    if len(code) > MAX_CODE:
        return {"ok": False, "text": "That code is too long to send to the sandbox.", "pictures": []}
    if language not in LANGUAGES:
        return {"ok": False, "text": f"Unsupported language '{language}'. Use one of: {', '.join(LANGUAGES)}.", "pictures": []}
    quota.take(account, "run", num("SANDBOX_RUNS_PER_DAY", 100), num("GLOBAL_STARTS_PER_DAY", 200) * 5)
    from e2b_code_interpreter import Sandbox

    try:
        with Sandbox.create(api_key=_key(), timeout=180, metadata={
                "app": "peep", "owner": account["id"], "login": account["login"], "kind": "code"}) as box:
            execution = box.run_code(code, language=LANGUAGES[language], timeout=RUN_TIMEOUT)
        return _report(execution)
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "text": _clip(scrub(f"E2B couldn't run this. {type(e).__name__}: {e}"), 2000), "pictures": []}
