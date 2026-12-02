"""
Peep's cloud: the cloud desktop and the code sandbox, run through a small server (see proxy/) so the user
needs no E2B key of their own. The app signs in with the GitHub account the user already connected;
the server checks it, applies its limits and uses its own E2B key. Nothing here ever holds that key.

The server's address is DEFAULT_URL (set it when you deploy proxy/), or the PEEP_CLOUD_URL environment variable.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

DEFAULT_URL = "https://peep-cloud.vercel.app"
TIMEOUT = 75  # a desktop takes ~15 s to start; code can run for a minute or two (see CODE_TIMEOUT)
CODE_TIMEOUT = 160


class CloudError(Exception):
    """A problem worth showing to the user as it is."""


def base_url() -> str:
    return (os.environ.get("PEEP_CLOUD_URL") or DEFAULT_URL).strip().rstrip("/")


def available() -> bool:
    return bool(base_url())


def call(path: str, body: dict, token: str, timeout: int = TIMEOUT) -> dict:
    if not token:
        raise CloudError("Connect GitHub first (Settings → Connections). Peep's cloud signs you in with it.")
    base = base_url()
    if not base.startswith(("https://", "http://127.0.0.1", "http://localhost")):
        raise CloudError("Peep's cloud address must start with https://.")
    req = urllib.request.Request(
        f"{base}/api/{path}", data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": "PeepBot"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            return json.loads(res.read())
    except urllib.error.HTTPError as e:
        try:
            said = json.loads(e.read() or b"{}").get("error")
        except ValueError:
            said = None
        raise CloudError(said or f"Peep's cloud answered with an error ({e.code}).") from None
    except (urllib.error.URLError, TimeoutError) as e:
        raise CloudError(f"Couldn't reach Peep's cloud: {getattr(e, 'reason', e)}") from None
    except ValueError:
        raise CloudError("Peep's cloud sent something unexpected.") from None


def account(token: str) -> dict:
    """{'account': login, 'desktop': {...}, 'limits': {...}}"""
    return call("status", {}, token)


def desktop_status(token: str) -> dict:
    return account(token)["desktop"]


def desktop_start(token: str) -> dict:
    return call("desktop/start", {}, token)


def desktop_stop(token: str) -> dict:
    return call("desktop/stop", {}, token)


def desktop_act(token: str, args: dict) -> tuple[bool, str, str]:
    """Same answer as desktop.act(): (ok, what happened, screenshot as base64 or "")."""
    try:
        r = call("desktop/act", {"args": args}, token)
    except CloudError as e:
        return False, str(e), ""
    return bool(r.get("ok")), str(r.get("text") or ""), str(r.get("shot") or "")


def sandbox_run(token: str, args: dict) -> tuple[bool, str, list[str]]:
    """Same answer as sandbox.run(): (ok, text, pictures as data URLs)."""
    try:
        r = call("sandbox/run", {"code": args.get("code"), "language": args.get("language")}, token, CODE_TIMEOUT)
    except CloudError as e:
        return False, str(e), []
    return bool(r.get("ok")), str(r.get("text") or ""), [str(p) for p in r.get("pictures") or []]
