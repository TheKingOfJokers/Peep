"""Daily counters, kept in Redis (Upstash, from the Vercel Marketplace) so every server instance agrees."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

from .auth import Denied
from .config import env, num


def _store() -> tuple[str, str]:
    url = env("UPSTASH_REDIS_REST_URL") or env("KV_REST_API_URL")
    token = env("UPSTASH_REDIS_REST_TOKEN") or env("KV_REST_API_TOKEN")
    return url.rstrip("/"), token


def configured() -> bool:
    url, token = _store()
    return bool(url and token)


def _count(key: str, ttl: int = 172800) -> int:
    url, token = _store()
    req = urllib.request.Request(
        f"{url}/pipeline", data=json.dumps([["INCR", key], ["EXPIRE", key, ttl]]).encode(), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=8) as res:
            return int(json.loads(res.read())[0]["result"])
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, IndexError):
        raise Denied(503, "Peep's cloud couldn't check its limits just now. Try again in a moment.") from None


def take(account: dict, kind: str, per_user: int, per_day_everyone: int) -> None:
    """Use up one of today's allowances, or say no."""
    if not configured():
        if env("OPEN_TO_ALL") == "1":
            raise Denied(503, "Peep's cloud has no limits store yet, so it can't be open to everyone.")
        return  # a short allow-list of people you trust needs no counters
    day = time.strftime("%Y%m%d", time.gmtime())
    if _count(f"peep:{kind}:{account['id']}:{day}") > per_user:
        raise Denied(429, f"You've used today's {kind} allowance on Peep's cloud ({per_user} a day). "
                          "Try again tomorrow, or add your own E2B key in Settings → Tools.")
    if _count(f"peep:all:{kind}:{day}") > per_day_everyone:
        raise Denied(503, "Peep's cloud has reached its limit for today. Try again tomorrow, or add your own E2B key.")


def limits() -> dict:
    return {
        "desktop_starts_per_day": num("DESKTOP_STARTS_PER_DAY", 6),
        "sandbox_runs_per_day": num("SANDBOX_RUNS_PER_DAY", 100),
        "desktop_max_minutes": num("DESKTOP_MAX_MINUTES", 45),
        "counters": configured(),
    }
