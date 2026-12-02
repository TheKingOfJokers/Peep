#!/usr/bin/env python3
"""The page reader. It runs INSIDE the bot's cloud desktop (the proxy uploads it there), never on Vercel.

It drives the Chrome that is open on the desktop through Chrome's debugging port, and answers with a short
text view of the page: the clickable things as a numbered list, plus the visible text. A bot says "click 7"
instead of looking at a picture, which is much faster and cheaper.

Usage:  peepweb.py <base64 of a JSON object>      {"action": "go", "url": "..."}  ->  prints one JSON line.
Actions: go, read, click_item, type_item, press, scroll_page, back
"""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.request

PORT = 9222
PROFILE = "/tmp/peep-chrome"
MAX_ITEMS = 80
MAX_TEXT = 2500

SNAPSHOT_JS = r"""
(() => {
  document.querySelectorAll('[data-peep]').forEach((e) => e.removeAttribute('data-peep'));
  const sel = 'a[href],button,input,textarea,select,summary,[role=button],[role=link],[role=tab],[role=menuitem],' +
              '[role=checkbox],[role=radio],[role=switch],[role=combobox],[role=option],[onclick],[contenteditable=""],' +
              '[contenteditable=true]';
  const vh = window.innerHeight, vw = window.innerWidth;
  const out = [];
  let hidden = 0;
  for (const el of document.querySelectorAll(sel)) {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    if (r.width < 2 || r.height < 2 || cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity === 0) continue;
    if (r.bottom < 0 || r.top > vh || r.right < 0 || r.left > vw) { hidden++; continue; }
    if (el.disabled) continue;
    const tag = el.tagName.toLowerCase();
    let label = el.getAttribute('aria-label') || el.innerText || el.value || el.placeholder || el.title || el.alt ||
                (el.querySelector('img') && el.querySelector('img').alt) || el.name || '';
    label = String(label).replace(/\s+/g, ' ').trim().slice(0, 70);
    let kind = tag === 'a' ? 'link' : tag === 'input' ? 'input(' + (el.type || 'text') + ')' :
               tag === 'textarea' ? 'textarea' : tag === 'select' ? 'select' : el.getAttribute('role') || tag;
    let extra = '';
    if (tag === 'a') { try { const u = new URL(el.href); extra = ' -> ' + (u.origin === location.origin ? u.pathname + u.search : u.host + u.pathname).slice(0, 60); } catch (e) {} }
    if ((tag === 'input' || tag === 'textarea') && el.value && el.type !== 'password') extra += ' = "' + String(el.value).slice(0, 40) + '"';
    if (el.type === 'checkbox' || el.type === 'radio') extra += el.checked ? ' [checked]' : ' [unchecked]';
    if (tag === 'select') extra += ' = "' + String((el.selectedOptions[0] || {}).text || '').slice(0, 40) + '"';
    if (!label && !extra) continue;
    const n = out.length + 1;
    el.setAttribute('data-peep', n);
    out.push('[' + n + '] ' + kind + (label ? ' "' + label + '"' : '') + extra);
    if (out.length >= MAX_ITEMS_PLACEHOLDER) break;
  }
  const root = document.querySelector('main,article,[role=main]') || document.body;
  let text = (root.innerText || '').replace(/\n{3,}/g, '\n\n').trim();
  const page = Math.max(1, document.documentElement.scrollHeight);
  return JSON.stringify({
    title: document.title, url: location.href, items: out, hidden: hidden,
    text: text.slice(0, MAX_TEXT_PLACEHOLDER), textCut: text.length > MAX_TEXT_PLACEHOLDER,
    scrollPct: Math.round(100 * window.scrollY / Math.max(1, page - vh)), screens: Math.round(10 * page / vh) / 10,
  });
})()
""".replace("MAX_ITEMS_PLACEHOLDER", str(MAX_ITEMS)).replace("MAX_TEXT_PLACEHOLDER", str(MAX_TEXT))

KEYS = {  # key name -> (key, code, windowsVirtualKeyCode, text)
    "enter": ("Enter", "Enter", 13, "\r"), "tab": ("Tab", "Tab", 9, ""), "escape": ("Escape", "Escape", 27, ""),
    "esc": ("Escape", "Escape", 27, ""), "backspace": ("Backspace", "Backspace", 8, ""),
    "arrowdown": ("ArrowDown", "ArrowDown", 40, ""), "down": ("ArrowDown", "ArrowDown", 40, ""),
    "arrowup": ("ArrowUp", "ArrowUp", 38, ""), "up": ("ArrowUp", "ArrowUp", 38, ""),
    "arrowleft": ("ArrowLeft", "ArrowLeft", 37, ""), "arrowright": ("ArrowRight", "ArrowRight", 39, ""),
    "pagedown": ("PageDown", "PageDown", 34, ""), "pageup": ("PageUp", "PageUp", 33, ""),
    "space": (" ", "Space", 32, " "),
}


class Fail(Exception):
    pass


def http_json(path: str, timeout: float = 2.0):
    with urllib.request.urlopen(f"http://127.0.0.1:{PORT}{path}", timeout=timeout) as res:
        return json.loads(res.read())


def ensure_chrome() -> None:
    try:
        http_json("/json/version")
        return
    except Exception:  # noqa: BLE001 - not running yet
        pass
    exe = next((p for p in ("/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium") if os.path.exists(p)), "")
    if not exe:
        raise Fail("The page reader isn't installed on this desktop (the desktop image has no Chrome). "
                   "Use the screenshot actions instead.")
    env = dict(os.environ, DISPLAY=":0")
    subprocess.Popen(
        [exe, f"--remote-debugging-port={PORT}", "--remote-allow-origins=*", f"--user-data-dir={PROFILE}",
         "--no-first-run", "--no-default-browser-check", "--disable-dev-shm-usage", "--no-sandbox",
         "--window-position=0,0", "--window-size=1024,768", "about:blank"],
        env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    for _ in range(60):
        try:
            http_json("/json/version")
            return
        except Exception:  # noqa: BLE001
            time.sleep(0.25)
    raise Fail("Chrome didn't start on the desktop. Use the screenshot actions instead.")


class Page:
    def __init__(self):
        import websocket  # python3-websocket, installed in the desktop image

        targets = [t for t in http_json("/json/list") if t.get("type") == "page"]
        if not targets:
            http_json("/json/new?about:blank")
            targets = [t for t in http_json("/json/list") if t.get("type") == "page"]
        self.ws = websocket.create_connection(targets[0]["webSocketDebuggerUrl"], timeout=30, suppress_origin=True)
        self.n = 0

    def call(self, method: str, **params):
        self.n += 1
        mid = self.n
        self.ws.send(json.dumps({"id": mid, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == mid:
                if "error" in msg:
                    raise Fail(msg["error"].get("message", "Chrome refused that."))
                return msg.get("result", {})

    def eval(self, js: str):
        r = self.call("Runtime.evaluate", expression=js, returnByValue=True, awaitPromise=True)
        if r.get("exceptionDetails"):
            raise Fail("The page blocked that.")
        return r.get("result", {}).get("value")

    def settle(self, limit: float = 8.0) -> None:
        """Wait for the page to finish loading, then a beat for scripts."""
        end = time.time() + limit
        time.sleep(0.25)
        while time.time() < end:
            try:
                if self.eval("document.readyState") == "complete":
                    break
            except Exception:  # noqa: BLE001 - mid-navigation
                pass
            time.sleep(0.2)
        time.sleep(0.4)

    def key(self, name: str) -> None:
        spec = KEYS.get(name.lower())
        if not spec:
            raise Fail(f"Unknown key '{name}'. Use enter, tab, escape, backspace, arrowdown, arrowup, pagedown, pageup or space.")
        key, code, vk, text = spec
        base = dict(key=key, code=code, windowsVirtualKeyCode=vk, nativeVirtualKeyCode=vk)
        self.call("Input.dispatchKeyEvent", type="keyDown", **base, **({"text": text} if text else {}))
        self.call("Input.dispatchKeyEvent", type="keyUp", **base)


def snapshot(page: Page) -> str:
    data = json.loads(page.eval(SNAPSHOT_JS))
    lines = [f"Page: {data['title'] or '(untitled)'}", f"URL: {data['url']}",
             f"Scroll: {data['scrollPct']}% down, the page is {data['screens']} screens tall"]
    if data["items"]:
        lines.append("Things you can use (say click_item or type_item with the number):")
        lines += data["items"]
        if data["hidden"]:
            lines.append(f"({data['hidden']} more off screen: scroll_page to see them)")
    else:
        lines.append("Nothing clickable is on screen right now.")
    if data["text"]:
        lines += ["", "Text on the page:", data["text"] + (" ..." if data["textCut"] else "")]
    return "\n".join(lines)


def element_center(page: Page, n: int):
    r = page.eval(
        "(() => { const el = document.querySelector('[data-peep=\"%d\"]'); if (!el) return null;"
        "el.scrollIntoView({block:'center',inline:'center'}); const r = el.getBoundingClientRect();"
        "return {x: r.left + r.width / 2, y: r.top + r.height / 2, tag: el.tagName.toLowerCase()}; })()" % n)
    if not r:
        raise Fail(f"There's no item {n} on this page now. Use read to get a fresh list.")
    return r


def run(args: dict) -> str:
    action = str(args.get("action") or "read")
    ensure_chrome()
    page = Page()
    try:
        if action == "go":
            url = str(args.get("url") or args.get("target") or "").strip()
            if not url:
                raise Fail("go needs a url.")
            if "://" not in url:
                url = "https://" + url
            if not url.startswith(("http://", "https://")):
                raise Fail("Only http and https pages can be opened.")
            page.call("Page.navigate", url=url)
            page.settle()
        elif action == "back":
            page.eval("history.back()")
            page.settle()
        elif action == "click_item":
            n = int(args.get("id"))
            c = element_center(page, n)
            for kind in ("mouseMoved", "mousePressed", "mouseReleased"):
                page.call("Input.dispatchMouseEvent", type=kind, x=c["x"], y=c["y"], button="left", clickCount=1)
            page.settle(5.0)
        elif action == "type_item":
            n = int(args.get("id"))
            text = str(args.get("text") or "")
            element_center(page, n)
            page.eval("(() => { const el = document.querySelector('[data-peep=\"%d\"]'); el.focus();"
                      "if (el.select) el.select(); })()" % n)
            if text:
                page.call("Input.insertText", text=text)
            else:  # empty text clears the field
                page.key("backspace")
            if args.get("submit"):
                page.key("enter")
                page.settle(6.0)
            else:
                time.sleep(0.3)
        elif action == "press":
            page.key(str(args.get("keys") or args.get("text") or ""))
            page.settle(4.0)
        elif action == "scroll_page":
            amount = max(1, min(10, int(args.get("amount") or 1)))
            sign = -1 if str(args.get("direction") or "down").lower().startswith("u") else 1
            page.eval(f"window.scrollBy(0, {sign} * Math.round(window.innerHeight * 0.85) * {amount})")
            time.sleep(0.5)
        elif action != "read":
            raise Fail(f"Unknown reader action '{action}'.")
        text = snapshot(page)
        shot = ""
        try:  # a small picture for the person watching; the bot is not sent it
            shot = page.call("Page.captureScreenshot", format="jpeg", quality=45).get("data", "")
        except Exception:  # noqa: BLE001
            pass
        return text, shot
    finally:
        try:
            page.ws.close()
        except Exception:  # noqa: BLE001
            pass


def main() -> None:
    try:
        args = json.loads(base64.b64decode(sys.argv[1]).decode()) if len(sys.argv) > 1 else {}
        text, shot = run(args)
        print(json.dumps({"ok": True, "text": text, "shot": shot}))
    except Fail as e:
        print(json.dumps({"ok": False, "text": str(e)}))
    except (ValueError, TypeError) as e:
        print(json.dumps({"ok": False, "text": f"That didn't make sense: {e}"}))
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"ok": False, "text": f"The reader hit a problem: {type(e).__name__}: {e}"[:400]}))


if __name__ == "__main__":
    main()
