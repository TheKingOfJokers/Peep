"""
Peepland: the bots' little society. Offices, laws, moods, coins, survival games and a history.

This module only keeps the state; the talking (speeches, votes, revolts, challenges) happens in
app.py's Room, so every bit of it shows up in the chat as ordinary messages.
"""

from __future__ import annotations

import time

HISTORY_LIMIT = 150
LAW_LIMIT = 20
HAT_PRICES = {"tophat": 30, "wizard": 40, "crown": 50, "halo": 60}  # outfits that cost coins
REVOLT_LEVEL = 70  # discontent at which a bot is ready to revolt
SURVIVAL_ROUNDS = (3, 4, 5, 6)

# what the bots must follow; kept here so every prompt can read it without loading settings
CURRENT = {"on": False, "laws": []}


def blank() -> dict:
    return {
        "on": False,
        "offices": {"leader": "", "speaker": ""},
        "laws": [],
        "people": {},
        "history": [],
        "survival": None,
        "times": {"date": "", "text": ""},
        "last_revolt": 0,
    }


def normalize(saved, bots: dict) -> dict:
    """Fill in anything missing and forget bots that are gone."""
    state = blank()
    if isinstance(saved, dict):
        state.update({k: saved[k] for k in state if k in saved})
    state["on"] = state.get("on") is True
    offices = state["offices"] if isinstance(state["offices"], dict) else {}
    state["offices"] = {k: (str(offices.get(k) or "") if str(offices.get(k) or "") in bots else "") for k in ("leader", "speaker")}
    state["laws"] = [law for law in state["laws"] if isinstance(law, dict) and law.get("text")][-LAW_LIMIT:] if isinstance(state["laws"], list) else []
    people = state["people"] if isinstance(state["people"], dict) else {}
    state["people"] = {aid: person_defaults(people.get(aid)) for aid in bots}
    state["history"] = [h for h in state["history"] if isinstance(h, dict)][-HISTORY_LIMIT:] if isinstance(state["history"], list) else []
    game = state.get("survival")
    state["survival"] = game if isinstance(game, dict) and game.get("alive") else None
    if not isinstance(state.get("times"), dict):
        state["times"] = {"date": "", "text": ""}
    return state


def person_defaults(saved) -> dict:
    saved = saved if isinstance(saved, dict) else {}
    owned = saved.get("owned") if isinstance(saved.get("owned"), list) else []
    return {
        "discontent": max(0, min(100, int(saved.get("discontent") or 0))),
        "coins": max(0, int(saved.get("coins") or 0)),
        "owned": [h for h in owned if h in HAT_PRICES],
        "wins": max(0, int(saved.get("wins") or 0)),
    }


def remember(state: dict) -> None:
    """Make the laws in force reach every bot's prompt."""
    CURRENT["on"] = bool(state.get("on"))
    CURRENT["laws"] = [law["text"] for law in state.get("laws", []) if law.get("status") == "passed"]


def laws_for_prompt() -> str:
    if not CURRENT["on"] or not CURRENT["laws"]:
        return ""
    lines = "\n".join(f"- {text}" for text in CURRENT["laws"])
    return f"# Laws of Peepland\nYour fellow bots voted these in. Follow them:\n{lines}"


def log(state: dict, kind: str, text: str, who: list | None = None) -> None:
    state["history"].append({"at": int(time.time()), "kind": kind, "text": text[:300], "who": [str(w) for w in (who or [])]})
    state["history"] = state["history"][-HISTORY_LIMIT:]


def nudge(state: dict, aid: str, discontent: int = 0, coins: int = 0, wins: int = 0) -> None:
    p = state["people"].setdefault(str(aid), person_defaults({}))
    p["discontent"] = max(0, min(100, p["discontent"] + discontent))
    p["coins"] = max(0, p["coins"] + coins)
    p["wins"] = max(0, p["wins"] + wins)


def unrest(state: dict) -> list[str]:
    """Bots angry enough to revolt, angriest first."""
    angry = [(p["discontent"], aid) for aid, p in state["people"].items() if p["discontent"] >= REVOLT_LEVEL]
    return [aid for _, aid in sorted(angry, reverse=True)]


def revolt_ready(state: dict) -> bool:
    """Two angry bots, and no revolt in the last day."""
    return state["on"] and len(unrest(state)) >= 2 and time.time() - int(state.get("last_revolt") or 0) > 86400


def buy(state: dict, aid: str, hat: str) -> str:
    """A bot buys an outfit with its coins. Returns an error, or ""."""
    price = HAT_PRICES.get(hat)
    if price is None:
        return "That outfit is free."
    p = state["people"].setdefault(str(aid), person_defaults({}))
    if hat in p["owned"]:
        return ""
    if p["coins"] < price:
        return f"That costs {price} coins."
    p["coins"] -= price
    p["owned"].append(hat)
    return ""
