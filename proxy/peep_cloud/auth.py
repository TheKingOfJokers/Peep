"""Who is asking: the app sends the GitHub token the user already connected in Peep Bot.
GitHub tells us whose it is, and that account is who the limits apply to."""
from __future__ import annotations

import hashlib
import json
import re
import time
import urllib.error
import urllib.request

from .config import env


class Denied(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


_seen: dict[str, tuple[dict, float]] = {}  # token hash -> (account, valid until); kept only while the instance lives


def _ask_github(token: str) -> dict:
    req = urllib.request.Request("https://api.github.com/user", headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
        "User-Agent": "PeepCloud", "X-GitHub-Api-Version": "2022-11-28",
    })
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            data = json.loads(res.read())
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise Denied(401, "GitHub didn't accept your sign-in. Reconnect GitHub in Peep Bot (Settings → Connections).") from None
        raise Denied(502, "Couldn't check your GitHub sign-in. Try again.") from None
    except (urllib.error.URLError, TimeoutError, ValueError):
        raise Denied(502, "Couldn't reach GitHub to check your sign-in. Try again.") from None
    if not data.get("id") or not data.get("login"):
        raise Denied(401, "GitHub didn't say who you are.")
    return {"id": str(data["id"]), "login": str(data["login"])}


def authenticate(header: str | None) -> dict:
    if env("PEEP_PAUSED") == "1":
        raise Denied(503, "Peep's cloud is paused for now. Try again later, or add your own E2B key in Settings → Tools.")
    token = (header or "").removeprefix("Bearer ").strip()
    if not re.fullmatch(r"[A-Za-z0-9_\-]{20,255}", token):
        raise Denied(401, "Connect GitHub in Peep Bot first (Settings → Connections).")
    digest = hashlib.sha256(token.encode()).hexdigest()
    hit = _seen.get(digest)
    if hit and hit[1] > time.time():
        account = hit[0]
    else:
        account = _ask_github(token)
        if len(_seen) > 500:
            _seen.clear()
        _seen[digest] = (account, time.time() + 120)
    allowed = {x.lower() for x in re.split(r"[,\s]+", env("ALLOWED_GITHUB_LOGINS")) if x}
    if env("OPEN_TO_ALL") != "1" and account["login"].lower() not in allowed:
        raise Denied(403, f"{account['login']} isn't on the list for Peep's cloud yet. "
                          "Ask its owner to add you, or add your own E2B key in Settings → Tools.")
    return account
