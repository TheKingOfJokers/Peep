"""
A desktop of the bots' own: an E2B cloud computer (Linux, with a browser) they can see and use.

Optional: it needs
    pip install e2b-desktop
and an E2B API key saved in Settings -> Tools. There is one desktop for the whole app. It starts when the
user (or a bot) asks for it, shuts itself down after a while unused, and never touches this computer.
The user can watch it live, or take over with their own mouse, in the Desktop panel.
"""

from __future__ import annotations

import base64
import importlib
import importlib.util
import io
import threading
import time

PACKAGE = "e2b-desktop"
MODULE = "e2b_desktop"
SIZE = (1024, 768)  # small enough to send as a picture, big enough for real pages
LIFETIME = 30 * 60  # seconds without use before E2B shuts it down
SETTLE = 0.7  # seconds to let the screen catch up before a screenshot
MAX_TYPE = 4000

_lock = threading.Lock()
_box: dict = {"sandbox": None, "id": "", "url": "", "view_url": "", "started": 0, "used": 0, "error": "", "by": ""}

ACTIONS = ("screenshot", "click", "double_click", "right_click", "move", "drag", "type", "key", "scroll",
           "open", "launch", "wait")


def installed() -> bool:
    importlib.invalidate_caches()
    return importlib.util.find_spec(MODULE) is not None


def _alive() -> bool:
    sandbox = _box["sandbox"]
    if sandbox is None:
        return False
    try:
        return bool(sandbox.is_running())
    except Exception:  # noqa: BLE001 - gone or unreachable
        return False


def status() -> dict:
    running = _box["sandbox"] is not None
    return {
        "running": running, "id": _box["id"], "url": _box["url"] if running else "",
        "view_url": _box["view_url"] if running else "", "started": _box["started"], "used": _box["used"],
        "error": _box["error"], "by": _box["by"], "size": list(SIZE), "installed": installed(),
    }


def _clean(text: str, api_key: str) -> str:
    return text.replace(api_key, "••••") if api_key else text


def start(api_key: str, by: str = "") -> dict:
    """Start the desktop if it isn't running. Returns the status."""
    if not api_key:
        raise RuntimeError("No E2B key is saved. Add one in Settings -> Tools.")
    if not installed():
        raise RuntimeError(f"The E2B desktop package isn't installed. Run: pip install {PACKAGE}")
    with _lock:
        if _box["sandbox"] is not None and _alive():
            return status()
        _box.update(sandbox=None, url="", view_url="", error="")
        try:
            sandbox_class = importlib.import_module(MODULE).Sandbox
            sandbox = sandbox_class.create(api_key=api_key, resolution=SIZE, timeout=LIFETIME,
                                              network={"allow_public_traffic": True})  # the live view is protected by its own key
            sandbox.stream.start(require_auth=True)
            key = sandbox.stream.get_auth_key()
            url = sandbox.stream.get_url(auth_key=key)
            view = sandbox.stream.get_url(auth_key=key, view_only=True)
        except Exception as e:  # noqa: BLE001 - network, key and quota errors all land here
            _box["error"] = _clean(f"{type(e).__name__}: {e}", api_key)[:400]
            raise RuntimeError(f"E2B couldn't start a desktop. {_box['error']}") from e
        now = int(time.time())
        _box.update(sandbox=sandbox, id=str(getattr(sandbox, "sandbox_id", "")), url=url, view_url=view,
                    started=now, used=now, by=by)
        return status()


def stop() -> dict:
    with _lock:
        sandbox = _box["sandbox"]
        _box.update(sandbox=None, url="", view_url="", id="", by="")
    if sandbox is not None:
        threading.Thread(target=lambda: _quiet(sandbox.kill), daemon=True).start()
    return status()


def _quiet(fn) -> None:
    try:
        fn()
    except Exception:  # noqa: BLE001
        pass


def screenshot_jpeg(quality: int = 70) -> str:
    """The screen now, as base64 JPEG (small enough to show a model)."""
    sandbox = _box["sandbox"]
    raw = bytes(sandbox.screenshot())
    try:
        from PIL import Image  # bundled with e2b-desktop

        picture = Image.open(io.BytesIO(raw)).convert("RGB")
        out = io.BytesIO()
        picture.save(out, "JPEG", quality=quality)
        raw = out.getvalue()
    except Exception:  # noqa: BLE001 - fall back to the PNG as it came
        return "png:" + base64.b64encode(raw).decode()
    return base64.b64encode(raw).decode()


def _num(args: dict, key: str):
    value = args.get(key)
    try:
        return int(round(float(value))) if value is not None and str(value).strip() != "" else None
    except (TypeError, ValueError):
        return None


def act(api_key: str, args: dict, by: str = "") -> tuple[bool, str, str]:
    """Do one thing on the desktop. Returns (ok, what happened, screenshot as base64 or "")."""
    action = str(args.get("action") or "screenshot").strip().lower()
    if action in ("go", "read", "click_item", "type_item", "press", "scroll_page", "back"):
        return False, "The text page reader works through Peep's cloud only. Use the picture actions here (open, click, type).", ""
    if action not in ACTIONS:
        return False, f"Unknown action '{action}'. Use one of: {', '.join(ACTIONS)}.", ""
    try:
        start(api_key, by)
    except RuntimeError as e:
        return False, str(e), ""
    sandbox = _box["sandbox"]
    x, y = _num(args, "x"), _num(args, "y")
    w, h = SIZE
    if x is not None and y is not None and not (0 <= x < w and 0 <= y < h):
        return False, f"({x}, {y}) is off the screen. The screen is {w}x{h}.", ""
    said = ""
    try:
        if action == "click":
            sandbox.left_click(x, y)
            said = f"Clicked at ({x}, {y})."
        elif action == "double_click":
            sandbox.double_click(x, y)
            said = f"Double-clicked at ({x}, {y})."
        elif action == "right_click":
            sandbox.right_click(x, y)
            said = f"Right-clicked at ({x}, {y})."
        elif action == "move":
            if x is None or y is None:
                return False, "move needs x and y.", ""
            sandbox.move_mouse(x, y)
            said = f"Moved the mouse to ({x}, {y})."
        elif action == "drag":
            tx, ty = _num(args, "to_x"), _num(args, "to_y")
            if None in (x, y, tx, ty):
                return False, "drag needs x, y, to_x and to_y.", ""
            sandbox.drag((x, y), (tx, ty))
            said = f"Dragged from ({x}, {y}) to ({tx}, {ty})."
        elif action == "type":
            text = str(args.get("text") or "")[:MAX_TYPE]
            if not text:
                return False, "type needs text.", ""
            sandbox.write(text, chunk_size=40, delay_in_ms=20)
            said = f"Typed {len(text)} characters."
        elif action == "key":
            keys = str(args.get("keys") or args.get("text") or "").strip().lower()
            if not keys:
                return False, "key needs keys, like 'enter' or 'ctrl+l'.", ""
            combo = [k.strip() for k in keys.split("+") if k.strip()]
            sandbox.press(combo if len(combo) > 1 else combo[0])
            said = f"Pressed {keys}."
        elif action == "scroll":
            direction = "up" if str(args.get("direction") or "down").lower().startswith("u") else "down"
            amount = max(1, min(20, _num(args, "amount") or 3))
            if x is not None and y is not None:
                sandbox.move_mouse(x, y)
            sandbox.scroll(direction, amount)
            said = f"Scrolled {direction} {amount}."
        elif action == "open":
            target = str(args.get("target") or args.get("text") or "").strip()
            if not target:
                return False, "open needs a target URL or file.", ""
            sandbox.open(target)
            said = f"Opened {target}."
            time.sleep(1.5)
        elif action == "launch":
            app = str(args.get("target") or args.get("text") or "").strip()
            if not app:
                return False, "launch needs the app's name, like firefox.", ""
            sandbox.launch(app)
            said = f"Launched {app}."
            time.sleep(2)
        elif action == "wait":
            seconds = max(0.2, min(10.0, float(args.get("seconds") or 1)))
            time.sleep(seconds)
            said = f"Waited {seconds:g}s."
        else:
            said = "Here's the screen."
        if action != "screenshot":
            time.sleep(SETTLE)
        shot = screenshot_jpeg()
        _box["used"] = int(time.time())
        _box["by"] = by or _box["by"]
        # keep it alive while it's in use
        if time.time() - _box.get("extended", 0) > 300:
            _box["extended"] = time.time()
            _quiet(lambda: sandbox.set_timeout(LIFETIME))
        return True, f"{said} The screen is {w}x{h}; the screenshot is attached.", shot
    except Exception as e:  # noqa: BLE001
        message = _clean(f"{type(e).__name__}: {e}", api_key)[:600]
        if not _alive():
            stop()
            message += " (The desktop had shut down; it will start again on the next action.)"
        return False, f"The desktop couldn't do that. {message}", ""
