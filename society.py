"""
Peepland: the bots' little society. Offices, laws, moods, coins, survival games and a history.

This module only keeps the state; the talking (speeches, votes, revolts, challenges) happens in
app.py's Room, so every bit of it shows up in the chat as ordinary messages.
"""

from __future__ import annotations

import random
import time

HISTORY_LIMIT = 150
LAW_LIMIT = 20
HAT_PRICES = {"tophat": 30, "wizard": 40, "crown": 50, "halo": 60}  # outfits that cost coins
REVOLT_LEVEL = 70  # discontent at which a bot is ready to revolt
SURVIVAL_ROUNDS = (3, 4, 5, 6)

GOSSIP_LIMIT = 20
MEMORY_LIMIT = 8  # lines each bot remembers from past survival seasons
DISASTER_DAYS = 1

# Things that happen to Peepland for a day. "rule" goes into every bot's prompt while it lasts.
DISASTERS = {
    "storm": {"name": "The Great Storm", "text": "A storm rolled over Peepland. Everyone is soaked and short-tempered.",
              "rule": "A storm is raging over Peepland. You are soaked and a little grumpy today."},
    "heatwave": {"name": "Heatwave", "text": "A heatwave hit Peepland. It's far too hot to talk much.",
                 "rule": "There is a heatwave. It is too hot to talk: keep every answer extra short."},
    "blight": {"name": "Coin blight", "text": "The coin trees caught a blight. Every bot lost some coins.",
               "rule": "Coins are scarce after the coin blight. You are a bit worried about money."},
    "scandal": {"name": "Scandal", "text": "A scandal broke around the Leader. Nobody can stop talking about it.",
                "rule": "A scandal about the Leader is the talk of the town. You can't help bringing it up."},
    "blackout": {"name": "Blackout", "text": "The lights went out all over Peepland.",
                 "rule": "There's a blackout. You talk in short, dramatic whispers, as if in the dark."},
    "festival": {"name": "Festival day", "text": "It's festival day in Peepland! Music, snacks and good moods.",
                 "rule": "It's festival day: be cheerful, generous and a little silly."},
}

# what the bots must follow; kept here so every prompt can read it without loading settings
CURRENT = {"on": False, "laws": [], "disaster": None, "memories": {}}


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
        "gossip": [],  # rumors and secrets, with every retelling
        "memories": {},  # per bot: what it remembers from past survival seasons
        "season": 0,
        "disaster": None,
        "last_disaster": 0,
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
    state["gossip"] = [g for g in state["gossip"] if isinstance(g, dict)][-GOSSIP_LIMIT:] if isinstance(state["gossip"], list) else []
    mem = state["memories"] if isinstance(state["memories"], dict) else {}
    state["memories"] = {aid: [str(x)[:200] for x in mem.get(aid, []) if x][-MEMORY_LIMIT:] for aid in bots if isinstance(mem.get(aid), list)}
    state["season"] = max(0, int(state.get("season") or 0))
    state["disaster"] = active_disaster(state)
    state["last_disaster"] = int(state.get("last_disaster") or 0)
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
    CURRENT["disaster"] = active_disaster(state)
    CURRENT["memories"] = dict(state.get("memories") or {})


def laws_for_prompt() -> str:
    if not CURRENT["on"]:
        return ""
    parts = []
    if CURRENT["laws"]:
        lines = "\n".join(f"- {text}" for text in CURRENT["laws"])
        parts.append(f"# Laws of Peepland\nYour fellow bots voted these in. Follow them:\n{lines}")
    if CURRENT.get("disaster"):
        parts.append(f"# Today in Peepland\n{DISASTERS[CURRENT['disaster']['kind']]['rule']}")
    return "\n\n".join(parts)


def memory_line(aid: str) -> str:
    """What a bot remembers from past survival seasons, for its prompt."""
    lines = (CURRENT.get("memories") or {}).get(str(aid)) or []
    if not CURRENT["on"] or not lines:
        return ""
    return ("# You remember from past survival games\n" + "\n".join(f"- {x}" for x in lines[-5:]) +
            "\nLet it colour how you treat the others: hold a grudge, return a favour, or make peace.")


def remember_game(state: dict, aid: str, line: str) -> None:
    mem = state.setdefault("memories", {}).setdefault(str(aid), [])
    mem.append(line[:200])
    state["memories"][str(aid)] = mem[-MEMORY_LIMIT:]


def active_disaster(state: dict):
    d = state.get("disaster")
    if isinstance(d, dict) and d.get("kind") in DISASTERS and int(d.get("until") or 0) > time.time():
        return {"kind": d["kind"], "until": int(d["until"]), "at": int(d.get("at") or 0)}
    return None


def start_disaster(state: dict, kind: str = "") -> dict:
    """Something happens to Peepland for a day. Returns the disaster."""
    kind = kind if kind in DISASTERS else random.choice(list(DISASTERS))
    now = int(time.time())
    state["disaster"] = {"kind": kind, "at": now, "until": now + DISASTER_DAYS * 86400}
    state["last_disaster"] = now
    leader = (state.get("offices") or {}).get("leader")
    for aid in state["people"]:
        if kind == "storm":
            nudge(state, aid, discontent=8)
        elif kind == "blight":
            nudge(state, aid, coins=-10)
        elif kind == "festival":
            nudge(state, aid, discontent=-15)
        elif kind == "scandal" and aid != leader:
            nudge(state, aid, discontent=6)
    game = state.get("survival")
    if kind == "storm" and game:
        for aid in game.get("alive", []):
            game["energy"][aid] = max(0, int(game["energy"].get(aid, 100)) - 15)
    log(state, "disaster", DISASTERS[kind]["text"])
    return state["disaster"]


def end_disaster(state: dict) -> None:
    if active_disaster(state):
        log(state, "disaster", f"{DISASTERS[state['disaster']['kind']]['name']} is over. The skies cleared.")
    state["disaster"] = None


def maybe_disaster(state: dict) -> bool:
    """Now and then, on its own: at most one every two days, one chance in five."""
    if not state.get("on") or active_disaster(state) or time.time() - int(state.get("last_disaster") or 0) < 2 * 86400:
        return False
    if random.random() < 0.2:
        start_disaster(state)
        return True
    return False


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
