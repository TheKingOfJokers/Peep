"""
Peepland: the bots' little society. Offices, laws, moods, survival games and a history.

This module only keeps the state; the talking (speeches, votes, revolts, challenges) happens in
app.py's Room, so every bit of it shows up in the chat as ordinary messages.
"""

from __future__ import annotations

import random
import re
import time

HISTORY_LIMIT = 150
LAW_LIMIT = 20
HAT_PRICES: dict = {}  # every outfit is free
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
    "blight": {"name": "Crop blight", "text": "A blight hit the fields. The harvest is ruined and everyone is gloomy.",
               "rule": "The harvest failed after the blight. You're a little gloomy and worried about the town."},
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
        "grid": default_grid(),  # the town map, one string per row
        "grid_at": 0,  # when the map last changed on its own
        "builds": [],  # code the bots (or the user) ran on the map
        "autobuild": True,  # bots build on their own while the town is open
        "paint": {},  # "x,y" -> who last built that cell (a bot id or "user")
        "objects": [],  # things spawned on the map: {"id", "kind", "name", "x", "y", "by", "at"}
        "tasks": [],  # the town's job board: {"n", "text", "by", "status", "who", "note", "at", "done_at"}
        "task_n": 0,
        "event": None,  # a gathering a bot is throwing: {"kind", "name", "x", "y", "by", "at", "until"}
        "chatter": [],  # short conversations bots had around town: {"a", "b", "lines": [[who, text]], "tone", "at"}
    }


EVENT_KINDS = ("party", "market", "protest", "concert", "picnic", "meeting", "parade")
EVENT_MINUTES = 10
CHATTER_LIMIT = 16


def active_event(state: dict):
    e = state.get("event")
    if isinstance(e, dict) and e.get("kind") in EVENT_KINDS and int(e.get("until") or 0) > time.time():
        return e
    return None


def land_counts(state: dict) -> dict:
    """How many cells each bot owns (what it built and nobody has built over)."""
    counts: dict[str, int] = {}
    for owner in (state.get("paint") or {}).values():
        if owner != "user":
            counts[owner] = counts.get(owner, 0) + 1
    return counts


def homes(state: dict) -> dict:
    """Each bot's home: the first house cell it owns."""
    grid = normalize_grid(state.get("grid"))
    found: dict[str, list] = {}
    for key, owner in (state.get("paint") or {}).items():
        try:
            x, y = (int(v) for v in key.split(","))
        except ValueError:
            continue
        if owner != "user" and owner not in found and grid[y][x] == "h":
            found[owner] = [x, y]
    return found


OBJECT_KINDS = ("bench", "sign", "statue", "fountain", "flag", "campfire", "pet", "tent", "well", "tower", "cake", "box")
OBJECT_LIMIT = 40
TASK_LIMIT = 20


def add_task(state: dict, text: str, by: str) -> dict | None:
    text = " ".join(str(text or "").split())[:140]
    if not text:
        return None
    state["task_n"] = int(state.get("task_n") or 0) + 1
    task = {"n": state["task_n"], "text": text, "by": str(by), "status": "open", "who": "", "note": "",
            "at": int(time.time()), "done_at": 0}
    open_tasks = [t for t in state.get("tasks", []) if t.get("status") != "done"]
    done = [t for t in state.get("tasks", []) if t.get("status") == "done"][-6:]
    state["tasks"] = (done + open_tasks + [task])[-TASK_LIMIT:]
    return task


def open_task(state: dict, n=None) -> dict | None:
    tasks = [t for t in state.get("tasks", []) if t.get("status") != "done"]
    if n is not None:
        return next((t for t in tasks if str(t.get("n")) == str(n)), None)
    return tasks[0] if tasks else None


def objects_for_prompt(state: dict) -> str:
    objs = state.get("objects") or []
    return "\n".join(f"- {o['name']} ({o['kind']}) at {o['x']} {o['y']}" for o in objs[-15:]) or "- nothing yet"


def tasks_for_prompt(state: dict) -> str:
    tasks = [t for t in state.get("tasks", []) if t.get("status") != "done"]
    return "\n".join(f"- #{t['n']}: {t['text']}" for t in tasks[:8]) or "- none"


# ---- The town map: a grid the bots reshape by writing tiny build code ----
GRID_W, GRID_H = 24, 10
TILES = {
    ".": "grass", "~": "water", "=": "road", "s": "sand", "T": "tree", "f": "flowers", "h": "house",
    "H": "town hall", "g": "farm", "r": "rock", "b": "bridge", "m": "market stall", "l": "lamp",
}
BUILD_LIMIT = 12  # cells one build may change
_START = [
    "TT...f......r....~~~~..T",
    "T..h...h.....f....~~~...",
    "...................b~...",
    "==========H========b====",
    ".....m.....l.....f..~~..",
    "..gggg........h.....~~.T",
    "..gggg...T........h..~..",
    "f.......f....T........ss",
    "...h.......ll.......f.ss",
    "T.....T........T......sT",
]


def default_grid() -> list[str]:
    return [(row + "." * GRID_W)[:GRID_W] for row in _START]


def normalize_grid(saved) -> list[str]:
    if not isinstance(saved, list) or len(saved) != GRID_H:
        return default_grid()
    rows = []
    for row in saved:
        row = str(row)[:GRID_W].ljust(GRID_W, ".")
        rows.append("".join(c if c in TILES else "." for c in row))
    if not any("H" in r for r in rows):
        rows[3] = rows[3][:10] + "H" + rows[3][11:]
    return rows


def _near(grid: list[str], x: int, y: int, tiles: str) -> bool:
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < GRID_W and 0 <= ny < GRID_H and grid[ny][nx] in tiles:
            return True
    return False


def evolve(state: dict, now: float | None = None) -> int:
    """The town changes a little by itself: flowers spread, trees seed, weather floods or dries things.
    One step for every 20 seconds since the last change, at most twelve. Returns cells changed."""
    now = now or time.time()
    last = int(state.get("grid_at") or 0)
    steps = 2 if not last else min(12, int((now - last) // 20))
    if steps <= 0:
        return 0
    grid = [list(r) for r in normalize_grid(state.get("grid"))]
    kind = (active_disaster(state) or {}).get("kind", "")
    changed = 0
    for _ in range(steps * 3):
        x, y = random.randrange(GRID_W), random.randrange(GRID_H)
        here = grid[y][x]
        rows = ["".join(r) for r in grid]
        new = here
        if kind == "storm" and here in ".fs" and _near(rows, x, y, "~") and random.random() < 0.5:
            new = "~"
        elif kind == "heatwave" and here == "~" and _near(rows, x, y, ".s") and random.random() < 0.5:
            new = "s"
        elif kind == "heatwave" and here == "f":
            new = "."
        elif kind == "blight" and here in "gTf" and random.random() < 0.35:
            new = "."
        elif kind == "festival" and here == "." and _near(rows, x, y, "=Hhm") and random.random() < 0.5:
            new = random.choice("fl")
        elif here == "." and _near(rows, x, y, "f") and random.random() < 0.3:
            new = "f"
        elif here == "." and _near(rows, x, y, "T") and random.random() < 0.08:
            new = "T"
        elif here == "f" and random.random() < 0.06:
            new = "."
        elif here == "s" and not kind and _near(rows, x, y, "~") and random.random() < 0.1:
            new = "."
        if new != here:
            grid[y][x] = new
            changed += 1
            state.setdefault("paint", {}).pop(f"{x},{y}", None)  # nature took it back
    state["grid"] = normalize_grid(["".join(r) for r in grid])
    state["grid_at"] = int(now)
    return changed


_CMD = re.compile(r"^\s*(PUT|LINE|RECT|SAY|SPAWN|REMOVE|TASK|DONE|EVENT|PROGRESS)\b\s*(.*)$", re.I)


def run_build(state: dict, code: str, who: str) -> dict:
    """Run a few lines of build code on the map. Returns the build entry (changed may be empty)."""
    grid = [list(r) for r in normalize_grid(state.get("grid"))]
    changed: dict[tuple, str] = {}
    lines, said, errors = [], "", []
    spawned, removed, new_tasks, finished = [], [], [], []
    over: dict[str, int] = {}  # whose land this build took: owner -> cells
    wrecked: dict[str, int] = {}  # whose things it removed: owner -> count
    progressed, event = [], None
    paint_now = state.get("paint") or {}

    def put(tile: str, x: int, y: int) -> None:
        if 0 <= x < GRID_W and 0 <= y < GRID_H and len(changed) < BUILD_LIMIT and grid[y][x] != tile:
            owner = paint_now.get(f"{x},{y}")
            if owner and owner not in (str(who), "user"):
                over[owner] = over.get(owner, 0) + 1
            grid[y][x] = tile
            changed[(x, y)] = tile

    for raw in str(code or "").splitlines()[:20]:
        m = _CMD.match(raw.strip().strip("`"))
        if not m:
            continue
        cmd, rest = m.group(1).upper(), m.group(2).strip()
        if cmd == "SAY":
            # plain words: no trailing dots, no "..." drama
            said = re.sub(r"\s*(\.\.\.|…)\s*", ", ", rest).strip(" ,.\"'")[:160]
            said = said[:1].upper() + said[1:] + ("." if said and said[-1] not in ".!?" else "")
            continue
        parts = rest.split()
        if cmd == "SPAWN":
            # SPAWN <kind> <x> <y> <name...>
            try:
                kind, x, y = parts[0].lower(), int(parts[1]), int(parts[2])
            except (IndexError, ValueError):
                errors.append(f"SPAWN needs a kind, x and y: {raw.strip()[:60]}")
                continue
            if kind not in OBJECT_KINDS:
                kind = "box"
            if not (0 <= x < GRID_W and 0 <= y < GRID_H) or len(spawned) >= 3:
                continue
            name = " ".join(parts[3:])[:40] or kind
            objs = [o for o in state.get("objects", []) if (o.get("x"), o.get("y")) != (x, y)]
            obj = {"id": f"o{int(time.time() * 1000) % 10**9:x}{len(spawned)}", "kind": kind, "name": name, "x": x, "y": y,
                   "by": str(who), "at": int(time.time())}
            state["objects"] = (objs + [obj])[-OBJECT_LIMIT:]
            spawned.append(obj)
            lines.append(f"SPAWN {kind} {x} {y} {name}".strip())
            continue
        if cmd == "REMOVE":
            try:
                x, y = int(parts[0]), int(parts[1])
            except (IndexError, ValueError):
                continue
            gone = [o for o in state.get("objects", []) if (o.get("x"), o.get("y")) == (x, y)]
            for o in gone:
                if o.get("by") and o.get("by") not in (str(who), "user"):
                    wrecked[o["by"]] = wrecked.get(o["by"], 0) + 1
            state["objects"] = [o for o in state.get("objects", []) if (o.get("x"), o.get("y")) != (x, y)]
            if gone:
                removed.append([x, y])
                lines.append(f"REMOVE {x} {y}")
            continue
        if cmd == "TASK":
            if not new_tasks and rest:
                task = add_task(state, rest, who)
                if task:
                    new_tasks.append(task)
                    lines.append(f"TASK {task['text']}")
            continue
        if cmd == "EVENT":
            # EVENT <kind> <x> <y> <name>: everyone gathers there for a while
            try:
                kind, x, y = parts[0].lower(), int(parts[1]), int(parts[2])
            except (IndexError, ValueError):
                continue
            if event or active_event(state) or not (0 <= x < GRID_W and 0 <= y < GRID_H):
                continue
            kind = kind if kind in EVENT_KINDS else "party"
            now = int(time.time())
            event = {"kind": kind, "name": " ".join(parts[3:])[:50] or kind.title(), "x": x, "y": y, "by": str(who),
                     "at": now, "until": now + EVENT_MINUTES * 60}
            state["event"] = event
            lines.append(f"EVENT {kind} {x} {y} {event['name']}")
            continue
        if cmd == "PROGRESS":
            # PROGRESS #n <percent> <note>: a job that takes more than one turn
            num = (parts[0] if parts else "").lstrip("#")
            task = open_task(state, num)
            try:
                pct = max(0, min(99, int(str(parts[1]).rstrip("%"))))
            except (IndexError, ValueError):
                continue
            if task:
                task.update(status="doing", who=str(who), progress=max(int(task.get("progress") or 0), pct),
                            note=" ".join(parts[2:])[:160] or task.get("note", ""))
                progressed.append(task["n"])
                lines.append(f"PROGRESS #{task['n']} {pct}% {task['note']}".strip())
            continue
        if cmd == "DONE":
            num = (parts[0] if parts else "").lstrip("#")
            task = open_task(state, num)
            if task and str(who) != "user":
                task.update(status="done", who=str(who), note=" ".join(parts[1:])[:160], done_at=int(time.time()), progress=100)
                finished.append(task)
                lines.append(f"DONE #{task['n']} {task['note']}".strip())
            continue
        if not parts or parts[0] not in TILES:
            errors.append(f"unknown tile in: {raw.strip()[:60]}")
            continue
        try:
            nums = [int(p) for p in parts[1:5]]
        except ValueError:
            errors.append(f"bad numbers in: {raw.strip()[:60]}")
            continue
        tile = parts[0]
        if cmd == "PUT" and len(nums) >= 2:
            put(tile, nums[0], nums[1])
        elif cmd in ("LINE", "RECT") and len(nums) >= 4:
            x1, y1, x2, y2 = nums[:4]
            if cmd == "RECT":
                for yy in range(min(y1, y2), max(y1, y2) + 1):
                    for xx in range(min(x1, x2), max(x1, x2) + 1):
                        put(tile, xx, yy)
            else:
                n = max(abs(x2 - x1), abs(y2 - y1), 1)
                for i in range(n + 1):
                    put(tile, round(x1 + (x2 - x1) * i / n), round(y1 + (y2 - y1) * i / n))
        else:
            errors.append(f"not enough numbers in: {raw.strip()[:60]}")
            continue
        lines.append(f"{cmd} {' '.join(parts[:5])}")
    state["grid"] = normalize_grid(["".join(r) for r in grid])
    paint = state.setdefault("paint", {})
    for (x, y), t in changed.items():
        if t == ".":
            paint.pop(f"{x},{y}", None)
        else:
            paint[f"{x},{y}"] = str(who)
    entry = {"id": f"{int(time.time() * 1000):x}", "who": str(who), "code": lines, "said": said,
             "changed": [[x, y, t] for (x, y), t in changed.items()], "errors": errors[:3], "at": int(time.time()),
             "spawned": spawned, "removed": removed, "tasks": [t["n"] for t in new_tasks],
             "done": [t["n"] for t in finished], "over": over, "wrecked": wrecked, "progress": progressed, "event": event}
    entry["did"] = bool(changed or spawned or removed or new_tasks or finished or progressed or event)
    if entry["did"]:
        state["builds"] = [*state.get("builds", []), entry][-12:]
    return entry


def grid_for_prompt(state: dict) -> str:
    rows = normalize_grid(state.get("grid"))
    head = "   " + "".join(str(x % 10) for x in range(GRID_W))
    return "\n".join([head] + [f"{y:>2} {row}" for y, row in enumerate(rows)])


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
    state["grid"] = normalize_grid(state.get("grid"))
    state["grid_at"] = int(state.get("grid_at") or 0)
    state["builds"] = [b for b in state.get("builds") or [] if isinstance(b, dict)][-12:] if isinstance(state.get("builds"), list) else []
    state["autobuild"] = state.get("autobuild") is not False
    objs = state.get("objects") if isinstance(state.get("objects"), list) else []
    state["objects"] = [o for o in objs if isinstance(o, dict) and o.get("kind") in OBJECT_KINDS
                        and 0 <= int(o.get("x", -1)) < GRID_W and 0 <= int(o.get("y", -1)) < GRID_H][-OBJECT_LIMIT:]
    tasks = state.get("tasks") if isinstance(state.get("tasks"), list) else []
    state["tasks"] = [t for t in tasks if isinstance(t, dict) and t.get("text")][-TASK_LIMIT:]
    state["task_n"] = max([int(state.get("task_n") or 0)] + [int(t.get("n") or 0) for t in state["tasks"]])
    state["event"] = active_event(state)
    chat = state.get("chatter") if isinstance(state.get("chatter"), list) else []
    state["chatter"] = [c for c in chat if isinstance(c, dict) and c.get("lines")][-CHATTER_LIMIT:]
    paint = state.get("paint") if isinstance(state.get("paint"), dict) else {}
    state["paint"] = {k: str(v) for k, v in paint.items()
                      if isinstance(k, str) and (str(v) in bots or v == "user")}
    return state


def person_defaults(saved) -> dict:
    saved = saved if isinstance(saved, dict) else {}
    owned = saved.get("owned") if isinstance(saved.get("owned"), list) else []
    return {
        "discontent": max(0, min(100, int(saved.get("discontent") or 0))),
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
            nudge(state, aid, discontent=5)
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


def nudge(state: dict, aid: str, discontent: int = 0, wins: int = 0) -> None:
    p = state["people"].setdefault(str(aid), person_defaults({}))
    p["discontent"] = max(0, min(100, p["discontent"] + discontent))
    p["wins"] = max(0, p["wins"] + wins)


def unrest(state: dict) -> list[str]:
    """Bots angry enough to revolt, angriest first."""
    angry = [(p["discontent"], aid) for aid, p in state["people"].items() if p["discontent"] >= REVOLT_LEVEL]
    return [aid for _, aid in sorted(angry, reverse=True)]


def revolt_ready(state: dict) -> bool:
    """Two angry bots, and no revolt in the last day."""
    return state["on"] and len(unrest(state)) >= 2 and time.time() - int(state.get("last_revolt") or 0) > 86400


def buy(state: dict, aid: str, hat: str) -> str:
    """Outfits used to cost coins; they're all free now. Kept so old requests get a clear answer."""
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
