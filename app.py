"""
Peep Bot - local desktop app.

Serves index.html and a JSON/NDJSON API. Each agent talks to the AI provider
configured for it and can use the tools in tools.py (modeled on OpenCode's
tool set). Supports real streaming (SSE), explicit cancellation, heartbeats,
and Lead-orchestrated multi-agent teams with subtasks, follow-ups, and live
Discussion Rooms.

Run:  python app.py
No third-party packages are required. If `pywebview` is installed the app
opens in its own window, otherwise it opens in your default browser.
Optional: `pip install e2b-code-interpreter` adds a cloud code sandbox.
"""

from __future__ import annotations

import atexit
import base64
import binascii
import concurrent.futures
import contextlib
import http.client
import json
import os
import platform
import random
import difflib
import re
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import webbrowser
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Callable

import agents
import mcp_client
import cloud
import desktop
import github
import sandbox
import scheduler
import society
import tools
import updater
from agents import Agent, Hub
from library import Library, parse as parse_skill
from mind import Mind, MindError

ROOT = Path(__file__).resolve().parent
FROZEN = bool(getattr(sys, "frozen", False))  # True inside the packaged .exe
if FROZEN:
    # The .exe unpacks itself to a temporary folder, so anything worth keeping lives elsewhere
    RESOURCES = Path(getattr(sys, "_MEIPASS", ROOT))
    DATA_DIR = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "Peep Bot"
else:
    RESOURCES = ROOT
    DATA_DIR = ROOT / "data"
INDEX_FILE = RESOURCES / "index.html"
SETTINGS_FILE = DATA_DIR / "settings.json"
TASKS_DIR = DATA_DIR / "tasks"
FILES_DIR = DATA_DIR / "files"
MINDS_DIR = DATA_DIR / "minds"  # each bot's skills and memory
CATALOG_FILE = RESOURCES / "catalog.json"  # the ready-made list of providers
SKILLS_DIR = DATA_DIR / "skills"  # skills the user adds for every bot
MAX_BODY_BYTES = 40 * 1024 * 1024
MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_HISTORY_IMAGES = 10  # most recent pictures resent with a conversation
if FROZEN:
    DEFAULT_WORKSPACE = Path.home() / "Downloads" if (Path.home() / "Downloads").is_dir() else Path.home()
else:
    DEFAULT_WORKSPACE = ROOT.parent

HOST = "127.0.0.1"
PORT = 8765
APP_URL = f"http://{HOST}:{PORT}/"
REQUEST_TIMEOUT = 180
USER_AGENT = "PeepBot/1.0"
MAX_STEPS = 25
APPROVAL_TIMEOUT = 600
UI_OUTPUT_PREVIEW = 20_000
UI_STREAM_LIMIT = 60_000  # most live command output shown for one step
RETRY_DELAYS = (3.0, 9.0)  # waits before asking a busy provider again
MAX_PLAN_TASKS = 12
KEY_CHECK_TIMEOUT = 20
# how long a reasoning model thinks before answering; "normal" leaves it to the model
THINKING = {"fast": "low", "normal": None, "deep": "high"}
MCP_WAIT = 12.0  # how long a message waits for a connection that is still starting
HEARTBEAT_INTERVAL = 5.0
SUBTASK_RESULT_LIMIT = 12_000
DISCUSSION_MSG_LIMIT = 4000

tools.PROTECTED_DIRS.add(DATA_DIR.resolve())

# "api" decides how we talk to the provider: OpenAI-compatible or Anthropic.
PROVIDER_TYPES: dict[str, dict] = {
    "openai": {"label": "OpenAI", "api": "openai", "base_url": "https://api.openai.com/v1", "needs_key": True},
    "anthropic": {"label": "Anthropic", "api": "anthropic", "base_url": "https://api.anthropic.com/v1", "needs_key": True},
    "gemini": {"label": "Google Gemini", "api": "openai", "base_url": "https://generativelanguage.googleapis.com/v1beta/openai", "needs_key": True},
    "openrouter": {"label": "OpenRouter", "api": "openai", "base_url": "https://openrouter.ai/api/v1", "needs_key": True},
    "groq": {"label": "Groq", "api": "openai", "base_url": "https://api.groq.com/openai/v1", "needs_key": True},
    "ollama": {"label": "Ollama (local)", "api": "openai", "base_url": "http://localhost:11434/v1", "needs_key": False},
    "custom": {"label": "Custom (OpenAI-compatible)", "api": "openai", "base_url": "", "needs_key": False},
}

# A bot is one of the user's agents: a name, a look, and which model it runs on
BOT_SHAPES = ("circle", "oval", "square", "pill", "triangle", "hexagon", "cloud", "drop")
BOT_COLORS = (
    "#3b82f6", "#f07030", "#ec4899", "#58c47a", "#8b5cf6",
    "#52b8a8", "#f2a03d", "#ee4444", "#8b6440", "#737373",
)
EYE_STYLES = ("classic", "round", "tall", "tiny", "wide")
ACCESSORIES = ("none", "party", "crown", "cap", "headphones", "glasses", "bow", "sprout", "halo",
               "tophat", "beanie", "wizard", "flower")
# a ready-made manner of speaking the user can pick for a bot
PERSONALITIES = {
    "cheerful": "Be upbeat and encouraging. A light touch of humour is welcome.",
    "direct": "Be brief and direct. No pleasantries and no padding.",
    "teacher": "Explain like a patient teacher: plain words, one step at a time, and point out the key idea.",
    "pirate": "Talk like a friendly pirate, while keeping facts, code, commands and file names exact.",
    "poet": "Let your wording be a little poetic, while keeping facts, code, commands and file names exact.",
}
MAX_BOTS = 50
HEX_COLOR = re.compile(r"#[0-9a-f]{6}")
APPROVAL_MODES = ("all", "changes", "auto")
# how a team works: the lead chooses, everyone answers first, or they discuss first
TEAM_STYLES = ("auto", "all", "discuss", "council", "room")
COUNCIL_PACES = ("relaxed", "normal", "fast")
COUNCIL_VOTE_WAIT = 180  # seconds the council waits for the user's own vote
BACKUP_WAITS = (15, 30, 60)  # how long an answer may take to start before the backup is asked
BACKUP_TIME_SCALE = 1.0  # tests shorten the wait with this


class ProviderError(Exception):
    """Raised when a provider call fails; the message is shown to the user."""

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


class Cancelled(Exception):
    """The run was cancelled (user pressed stop, called /api/cancel, or disconnected)."""


# --------------------------------------------------------------------------- #
# Active run registry & cancellable event
# --------------------------------------------------------------------------- #
class CancelEvent(threading.Event):
    """threading.Event that also runs registered abort hooks immediately on set()."""

    def __init__(self) -> None:
        super().__init__()
        self._hook_lock = threading.Lock()
        self._closers: list[Callable[[], None]] = []

    def add_closer(self, fn: Callable[[], None]) -> Callable[[], None]:
        with self._hook_lock:
            already = self.is_set()
            if not already:
                self._closers.append(fn)
        if already:
            try:
                fn()
            except Exception:
                pass

        def remove() -> None:
            with self._hook_lock:
                try:
                    self._closers.remove(fn)
                except ValueError:
                    pass

        return remove

    def set(self) -> None:
        super().set()
        with self._hook_lock:
            closers = list(self._closers)
            self._closers.clear()
        for fn in closers:
            try:
                fn()
            except Exception:
                pass


_active_runs: dict[str, threading.Event] = {}
_active_runs_lock = threading.Lock()


def register_run(run_id: str | None = None) -> tuple[str, CancelEvent]:
    rid = (str(run_id or "").strip()[:80]) or uuid.uuid4().hex[:16]
    ev = CancelEvent()
    prev: threading.Event | None = None
    with _active_runs_lock:
        prev = _active_runs.get(rid)
        _active_runs[rid] = ev
    if prev is not None and prev is not ev:
        prev.set()
    return rid, ev


def unregister_run(run_id: str, ev: threading.Event) -> None:
    with _active_runs_lock:
        if _active_runs.get(run_id) is ev:
            _active_runs.pop(run_id, None)


def cancel_run(run_id: str) -> bool:
    rid = str(run_id or "").strip()
    if not rid:
        return False
    with _active_runs_lock:
        ev = _active_runs.get(rid)
    if ev is None:
        return False
    ev.set()
    return True


# --------------------------------------------------------------------------- #
# Settings storage
# --------------------------------------------------------------------------- #
_settings_lock = threading.Lock()


def _default_settings() -> dict:
    return {
        "providers": [],
        "agents": {},  # bots, keyed by a number that is never reused
        "next_agent_id": 1,
        "workspace": str(DEFAULT_WORKSPACE),
        "recent_workspaces": [],
        "approval_mode": "changes",  # "all" | "changes" | "auto"
        "disabled_tools": [],
        "e2b_api_key": "",
        "search_api_key": "",
        "github": {},  # token, account, and where repositories are cloned
        "mcp_servers": [],  # outside tool servers
        "skills_off": [],  # shared skills switched off
        "schedules": [],
        "council": normalize_council({}),
        "pc_access": False,  # file tools may reach the whole computer, not just the project folder
        "backup": normalize_backup({}),  # the model to turn to when another is slow
        "council_score": {},  # per bot: wins, best jokes, times overruled, recent form, rivals
        "council_memory": [],  # the elder's last rulings
        "relationships": {},  # "a|b" -> {"score": friendly (+) or hostile (-), "example": a recent line}
        "society": society.blank(),  # Peepland: offices, laws, moods, survival, history
        "ask_rules": {},  # kind of action -> "auto" | "ask" | "never"; empty follows approval_mode
        "initiative": normalize_initiative({}),  # bots suggesting work on their own
        "brief": normalize_brief({}),  # the optional morning brief
        "auto_update": True,  # fetch new versions in the background and install them on restart
        "team": normalize_team({}, {}),
    }


def normalize_backup(saved, providers=None) -> dict:
    """The backup model. Given the providers, a choice whose provider is gone is cleared."""
    saved = saved if isinstance(saved, dict) else {}
    pid = str(saved.get("provider_id") or "")
    model = str(saved.get("model") or "").strip()[:200]
    if providers is not None and not any(p["id"] == pid for p in providers):
        pid = model = ""
    return {
        "on": saved.get("on") is True and bool(pid),
        "provider_id": pid,
        "model": model,
        "wait": saved.get("wait") if saved.get("wait") in BACKUP_WAITS else 30,
    }


def normalize_council(saved) -> dict:
    saved = saved if isinstance(saved, dict) else {}
    return {
        "pace": saved.get("pace") if saved.get("pace") in COUNCIL_PACES else "normal",
        "your_vote": saved.get("your_vote") is not False,
        "coups": saved.get("coups") is not False,  # may the bots vote in a new lead
        "carry_out": saved.get("carry_out") is True,  # off unless the user turns it on: the winning idea is carried out by its bot
    }


def normalize_team(saved, bots: dict) -> dict:
    """The user's team options, limited to bots that still exist."""
    saved = saved if isinstance(saved, dict) else {}
    members: list[str] = []
    for item in saved.get("members") if isinstance(saved.get("members"), list) else []:
        if str(item) in bots and str(item) not in members:
            members.append(str(item))
    lead = str(saved.get("lead") or "")
    roles = saved.get("roles") if isinstance(saved.get("roles"), dict) else {}
    return {
        "name": " ".join(str(saved.get("name") or "").split())[:24],
        "style": saved.get("style") if saved.get("style") in TEAM_STYLES else "auto",
        "instructions": str(saved.get("instructions") or "").strip()[:4000],
        "roles": {
            str(aid): " ".join(str(role).split())[:80]
            for aid, role in roles.items()
            if str(aid) in bots and str(role or "").strip()
        },
        "members": members,
        "lead": lead if lead in members else "",
    }


def normalize_bot(aid: str, saved: dict) -> dict:
    """Fill in anything missing, including for the agents of earlier versions."""
    color = str(saved.get("color") or "").lower()
    shape = saved.get("shape")
    return {
        "name": " ".join(str(saved.get("name") or "").split())[:24] or f"Bot {aid}",
        "color": color if HEX_COLOR.fullmatch(color) else BOT_COLORS[(int(aid) - 1) % len(BOT_COLORS)],
        "shape": shape if shape in BOT_SHAPES else "circle",
        "eyes": saved.get("eyes") if saved.get("eyes") in EYE_STYLES else "classic",
        "hat": saved.get("hat") if saved.get("hat") in ACCESSORIES else "none",
        "personality": saved.get("personality") if str(saved.get("personality")) in PERSONALITIES else "",
        "provider_id": saved.get("provider_id"),
        "model": str(saved.get("model") or "").strip(),
        "instructions": str(saved.get("instructions") or "")[:4000],
        "job": " ".join(str(saved.get("job") or "").split())[:80],
        "off_tools": sorted({
            str(n) for n in (saved.get("off_tools") if isinstance(saved.get("off_tools"), list) else [])
            if str(n) in tools.TOOLS_BY_NAME or re.fullmatch(r"mcp:[0-9a-f]{8}", str(n))
        }),
    }


def bot_instructions(cfg: dict) -> str:
    """What a bot is told about itself: its chosen manner, then the user's own instructions."""
    manner = PERSONALITIES.get(str(cfg.get("personality") or ""), "")
    own = str(cfg.get("instructions") or "").strip()
    return "\n\n".join(p for p in (manner, own, society.laws_for_prompt()) if p)


# ---- Ask-before rules: what each kind of action may do without asking ----
ASK_KINDS = {
    "look": "Read and search files",
    "change": "Create or edit files",
    "run": "Run commands and code",
    "github": "Push to GitHub and open pull requests",
    "desktop": "Use the cloud desktop",
    "web": "Search and open web pages",
    "apps": "Use connected apps (MCP)",
    "memory": "Save skills and memories",
    "talk": "Message other bots",
}
ASK_MODES = ("auto", "ask", "never")
ASK_RULES: dict[str, str] = {}


def tool_kind(name: str, spec: dict | None) -> str:
    if spec and spec.get("server"):
        return "apps"
    if name in ("read", "list", "glob", "grep", "git"):
        return "look"
    if name == "git_save":
        return "change"
    if name == "github":
        return "github"
    if name in ("write", "edit"):
        return "change"
    if name in ("shell", "sandbox"):
        return "run"
    if name == "desktop":
        return "desktop"
    if name in ("webfetch", "websearch"):
        return "web"
    if name in agents.MIND_TOOLS:
        return "memory"
    if name == agents.MESSAGE_TOOL:
        return "talk"
    return ""


def normalize_rules(saved) -> dict:
    saved = saved if isinstance(saved, dict) else {}
    return {k: saved[k] for k in ASK_KINDS if saved.get(k) in ASK_MODES}


def normalize_initiative(saved) -> dict:
    saved = saved if isinstance(saved, dict) else {}
    items = [i for i in (saved.get("items") or []) if isinstance(i, dict) and i.get("title")][-6:]
    return {"on": saved.get("on") is not False, "at": int(saved.get("at") or 0), "bot": str(saved.get("bot") or ""),
            "items": items}


def normalize_brief(saved) -> dict:
    saved = saved if isinstance(saved, dict) else {}
    return {"on": saved.get("on") is True, "date": str(saved.get("date") or ""), "text": str(saved.get("text") or ""),
            "bot": str(saved.get("bot") or ""), "at": int(saved.get("at") or 0)}


READER_ACTIONS = ("go", "read", "click_item", "type_item", "press", "scroll_page", "back")  # the desktop's text actions


def ask_once(provider: dict, model: str, system: str, prompt: str, cancelled, max_tokens: int = 700) -> str:
    """One plain model call, no tools, nothing streamed to the page."""
    messages = [{"role": "user", "content": prompt}]
    try:
        if _api_kind(provider) == "anthropic":
            said, _, _, _ = _call_anthropic(provider, {"model": model, "max_tokens": max_tokens, "system": system,
                                                       "messages": messages}, cancelled)
        else:
            said, _, _ = _call_openai(provider, {"model": model, "messages": [{"role": "system", "content": system},
                                                                               *messages]}, cancelled)
    except ProviderError:
        return ""
    return (said or "").strip()


def load_settings() -> dict:
    base = _default_settings()
    if not SETTINGS_FILE.exists():
        return base
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return base
    base["providers"] = data.get("providers", [])
    for aid, saved in (data.get("agents") or {}).items():
        if aid.isdigit() and isinstance(saved, dict):
            base["agents"][aid] = normalize_bot(aid, saved)
    base["next_agent_id"] = max([int(data.get("next_agent_id") or 1)] + [int(a) + 1 for a in base["agents"]])
    for key in (
        "workspace", "recent_workspaces", "approval_mode", "disabled_tools", "e2b_api_key", "search_api_key",
        "mcp_servers", "skills_off", "schedules", "council", "council_score", "council_memory", "backup", "pc_access", "relationships", "society",
        "ask_rules", "initiative", "brief", "github", "auto_update",
    ):
        if key in data:
            base[key] = data[key]
    base["team"] = normalize_team(data.get("team"), base["agents"])
    base["society"] = society.normalize(base.get("society"), base["agents"])
    society.remember(base["society"])
    base["ask_rules"] = normalize_rules(base.get("ask_rules"))
    ASK_RULES.clear()
    ASK_RULES.update(base["ask_rules"])
    base["initiative"] = normalize_initiative(base.get("initiative"))
    base["brief"] = normalize_brief(base.get("brief"))
    # Older settings files used a single auto-approve switch
    if "approval_mode" not in data and data.get("auto_approve"):
        base["approval_mode"] = "auto"
    if base["approval_mode"] not in APPROVAL_MODES:
        base["approval_mode"] = "changes"
    return base


def remember_workspace(settings: dict, path: str) -> None:
    recent = [w for w in settings.get("recent_workspaces", []) if w.lower() != path.lower()]
    settings["recent_workspaces"] = [path] + recent[:7]


def save_settings(settings: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp = SETTINGS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(settings, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(SETTINGS_FILE)


def key_hint(key: str) -> str:
    if not key:
        return ""
    return f"{key[:3]}…{key[-4:]}" if len(key) > 10 else "••••"


def public_settings(settings: dict) -> dict:
    """Settings safe to send to the page (API keys are never returned)."""
    disabled = set(settings["disabled_tools"])
    return {
        "providers": [
            {
                "id": p["id"],
                "name": p["name"],
                "type": p["type"],
                "type_label": PROVIDER_TYPES.get(p["type"], {}).get("label", p["type"]),
                "base_url": p["base_url"],
                "model": p.get("model", ""),
                "key_hint": key_hint(p.get("api_key", "")),
                "catalog": p.get("catalog", ""),
                "thinking": p.get("thinking") if p.get("thinking") in THINKING else "fast",
                "api": PROVIDER_TYPES.get(p["type"], PROVIDER_TYPES["custom"])["api"],
            }
            for p in settings["providers"]
        ],
        "agents": settings["agents"],
        "minds": {
            aid: {kind: len(items) for kind, items in Mind(MINDS_DIR, aid).load().items()}
            for aid in settings["agents"]
        },
        "team": normalize_team(settings["team"], settings["agents"]),
        "mcp": public_connections(settings),
        "skills": [
            {k: s[k] for k in ("id", "name", "description", "built_in", "enabled")}
            for s in shared_library(settings).all()
        ],
        "skills_folder": str(SKILLS_DIR),
        "schedules": public_schedules(settings),
        "provider_types": [
            {"id": tid, "label": t["label"], "base_url": t["base_url"], "needs_key": t["needs_key"]}
            for tid, t in PROVIDER_TYPES.items()
        ],
        "workspace": settings["workspace"],
        "council": normalize_council(settings["council"]),
        "backup": normalize_backup(settings.get("backup"), settings["providers"]),
        "pc_access": settings.get("pc_access") is True,
        "council_score": settings["council_score"],
        "council_memory": settings.get("council_memory") or [],
        "relationships": settings.get("relationships") or {},
        "society": {**society.normalize(settings.get("society"), settings["agents"]),
                    "unrest": society.unrest(society.normalize(settings.get("society"), settings["agents"])),
                    "revolt_ready": society.revolt_ready(society.normalize(settings.get("society"), settings["agents"])),
                    "prices": society.HAT_PRICES,
                    "disasters": {k: {"name": v["name"], "text": v["text"]} for k, v in society.DISASTERS.items()}},
        "ask_rules": settings["ask_rules"],
        "ask_kinds": ASK_KINDS,
        "initiative": settings["initiative"],
        "brief": settings["brief"],
        "recent_workspaces": [w for w in settings["recent_workspaces"] if Path(w).is_dir()],
        "approval_mode": settings["approval_mode"],
        "search": {"configured": bool(settings["search_api_key"]), "key_hint": key_hint(settings["search_api_key"])},
        "github": public_github(settings),
        "sandbox": {
            "configured": bool(settings["e2b_api_key"]),
            "key_hint": key_hint(settings["e2b_api_key"]),
            "installed": sandbox.installed(),
            "desktop": desktop.installed(),
            "cloud": {"available": cloud.available(), "ready": bool(cloud_token(settings)),
                      "login": gh_settings(settings)["login"]},
            "exe": FROZEN,
            "package": sandbox.PACKAGE,
        },
        "tools": [
            {
                "name": t["name"],
                "title": t["title"],
                "description": t["description"],
                "risky": t["risky"],
                "group": t.get("group", "project"),
                "enabled": t["name"] not in disabled,
            }
            for t in tools.TOOLS
        ],
    }


MCP = mcp_client.Manager()
atexit.register(MCP.close)


def shared_library(settings: dict) -> Library:
    return Library(SKILLS_DIR, settings.get("skills_off"))


# ---- Roblox Studio through Roblox MCP Pro ----
ROBLOX_NAME = "Roblox Studio"


def roblox_launch() -> tuple[str, list[str]] | None:
    """How to start Roblox MCP Pro here: the installed copy, or npx as a fallback."""
    for base in (os.environ.get("APPDATA"), str(Path.home() / "AppData" / "Roaming")):
        script = Path(base or "") / "npm" / "node_modules" / "roblox-mcp-pro" / "dist" / "index.js"
        if base and script.is_file() and shutil.which("node"):
            return shutil.which("node"), [str(script)]
    if shutil.which("npx"):
        return shutil.which("npx"), ["-y", "roblox-mcp-pro@latest"]
    return None


def roblox_server(settings: dict) -> dict | None:
    """The Roblox Studio connection, if there is one."""
    for server in settings.get("mcp_servers") or []:
        target = " ".join([server.get("name", ""), server.get("command", ""), *server.get("args", [])]).lower()
        if "roblox" in target:
            return server
    return None


def roblox_call(server: dict, tool: str, args: dict, timeout: float = 25.0) -> tuple[bool, dict | str]:
    """Call one Roblox MCP Pro tool directly. Returns (ok, parsed JSON or text)."""
    MCP.specs([server], None, wait=timeout)  # starts it if needed and waits until it's ready
    ok, out, _ = MCP.call({"server": server["id"], "remote": tool, "free": set()}, args)
    try:
        data = json.loads(out)
    except (TypeError, ValueError):
        found = re.search(r"\{.*\}", out or "", re.S)
        try:
            data = json.loads(found.group(0)) if found else out
        except ValueError:
            data = out
    if isinstance(data, dict) and data.get("ok") is False:
        ok = False
    return ok, data


def studio_target(path: str) -> dict | None:
    """Where a room file goes in Studio, Rojo-style: *.server.luau -> Script, *.client.luau -> LocalScript."""
    name = path.replace("\\", "/").split("/")[-1]
    low = name.lower()
    if not low.endswith((".lua", ".luau")):
        return None
    parts = [x.lower() for x in path.replace("\\", "/").split("/")[:-1]]
    stem = re.sub(r"\.(server|client)?\.?(luau|lua)$", "", name, flags=re.I) or "Script"
    stem = re.sub(r"\.(server|client)$", "", stem, flags=re.I)
    if ".server." in low or any(x in ("server", "serverscriptservice") for x in parts):
        kind, parent = "Script", "ServerScriptService"
    elif ".client." in low or any(x in ("client", "starterplayerscripts", "starterplayer") for x in parts):
        kind, parent = "LocalScript", "StarterPlayer.StarterPlayerScripts"
    else:
        kind, parent = "ModuleScript", "ReplicatedStorage"
    if any(x in ("startergui",) for x in parts):
        parent = "StarterGui"
    return {"class_name": kind, "parent": parent, "name": stem[:60], "path": f"{parent}.{stem[:60]}"}


# ---- GitHub ----
DEFAULT_CLONE_DIR = Path.home() / "Peep Projects"


def gh_settings(settings: dict) -> dict:
    g = settings.get("github") if isinstance(settings.get("github"), dict) else {}
    return {
        "token": str(g.get("token") or ""),
        "login": str(g.get("login") or ""),
        "name": str(g.get("name") or ""),
        "id": int(g.get("id") or 0),
        "email": str(g.get("email") or ""),
        "warning": str(g.get("warning") or ""),
        "clone_dir": str(g.get("clone_dir") or DEFAULT_CLONE_DIR),
    }


def public_github(settings: dict) -> dict:
    g = gh_settings(settings)
    return {
        "connected": bool(g["token"]),
        "login": g["login"],
        "name": g["name"],
        "warning": g["warning"],
        "key_hint": key_hint(g["token"]),
        "clone_dir": g["clone_dir"],
        "git": bool(github.git_path()),
        "gh_cli": github.gh_cli_found(),
    }


NO_CLOUD = "No E2B key is saved and Peep's cloud isn't available. Add a key in Settings → Tools, or connect GitHub (Settings → Connections)."


def own_e2b(settings: dict, module) -> bool:
    """The user's own E2B key, with the package that uses it installed."""
    return bool(settings["e2b_api_key"]) and module.installed()


def cloud_token(settings: dict) -> str:
    """The GitHub sign-in that Peep's cloud takes, or '' when there is no cloud or no sign-in."""
    return gh_settings(settings)["token"] if cloud.available() else ""


def public_connections(settings: dict) -> list[dict]:
    return [{**mcp_client.public(s), **MCP.state(s["id"])} for s in settings["mcp_servers"]]


def public_schedules(settings: dict) -> list[dict]:
    return [{**entry, "running": entry["id"] in SCHEDULER.running} for entry in settings["schedules"]]


def with_skill(settings: dict, aid: str, text: str) -> str:
    """A message that starts with /skill-name brings that skill's steps along."""
    found = re.match(r"\s*/([\w-]+)(?=\s|$)", text)
    if not found:
        return text
    skill = Mind(MINDS_DIR, aid).find_skill(found.group(1))
    if skill is None:
        shared = shared_library(settings).find(found.group(1))
        skill = shared if shared and shared["enabled"] else None
    if skill is None:
        return text
    return (f"{text}\n\n<skill name=\"{skill['name']}\">\nThe user asked you to follow this skill:\n"
            f"{skill['instructions']}\n</skill>")


def enabled_tool_specs(settings: dict, body: dict, missing: list | None = None) -> list[dict]:
    """The tools one request may use."""
    tools.FULL_ACCESS = settings.get("pc_access") is True
    if body.get("tools") is False:
        return []
    options = body.get("options") if isinstance(body.get("options"), dict) else {}
    disabled = set(settings["disabled_tools"])
    if options.get("web-search") is False:
        disabled.update({"webfetch", "websearch"})
    if not (own_e2b(settings, sandbox) or cloud_token(settings)):
        disabled.add("sandbox")  # don't offer a tool that cannot work yet
    if not (own_e2b(settings, desktop) or cloud_token(settings)):
        disabled.add("desktop")
    if not github.git_path():
        disabled.update({"git", "git_save", "github"})
    elif not gh_settings(settings)["token"]:
        disabled.add("github")
    chosen = [t for t in tools.TOOLS if t["name"] not in disabled]
    if any(s.get("enabled", True) for s in settings["mcp_servers"]):
        outside, absent = MCP.specs(settings["mcp_servers"], settings["workspace"], wait=MCP_WAIT)
        chosen += outside
        if missing is not None:
            missing.extend(absent)
    else:
        MCP.sync([])
    return chosen


_catalog: list | None = None


def load_catalog() -> list[dict]:
    """The ready-made providers that ship with the app. A missing file just means an empty list."""
    global _catalog
    if _catalog is None:
        try:
            _catalog = json.loads(CATALOG_FILE.read_text(encoding="utf-8"))["providers"]
        except (OSError, ValueError, KeyError):
            _catalog = []
    return _catalog


def run_agent_tool(name: str, args: dict, workspace, cancelled, on_output=None) -> tuple[bool, str, list[str]]:
    """Run one tool. Returns (ok, output, ids of any pictures it made)."""
    if name == "websearch":
        with _settings_lock:
            key = load_settings()["search_api_key"]
        try:
            return True, tools._websearch(workspace, args, key), []
        except tools.ToolError as e:
            return False, str(e), []
    if name in ("git", "git_save", "github"):
        with _settings_lock:
            account = gh_settings(load_settings())
        try:
            if name == "git":
                return True, github.git_tool(workspace, args or {}), []
            if name == "git_save":
                return True, github.git_save_tool(workspace, args or {}, account, account["token"]), []
            return True, github.github_tool(workspace, args or {}, account["token"]), []
        except github.GitHubError as e:
            return False, str(e), []
        except (TypeError, ValueError) as e:
            return False, f"Bad arguments: {e}", []
    if name == "desktop":
        with _settings_lock:
            settings = load_settings()
        if own_e2b(settings, desktop):
            ok, output, shot = desktop.act(settings["e2b_api_key"], args)
        elif cloud_token(settings):
            ok, output, shot = cloud.desktop_act(cloud_token(settings), args)
        else:
            ok, output, shot = False, NO_CLOUD, ""
        images: list[str] = []
        if shot:
            kind = "png" if shot.startswith("png:") else "jpeg"
            try:
                images.append(save_image(f"data:image/{kind};base64,{shot.removeprefix('png:')}"))
            except (ValueError, OSError):
                output += "\n(The screenshot couldn't be saved.)"
        return ok, output, images
    if name != "sandbox":
        if name == "shell":
            ok, output = tools.run_tool(name, args, workspace, on_output, cancelled)
        else:
            ok, output = tools.run_tool(name, args, workspace)
        return ok, output, []
    with _settings_lock:
        settings = load_settings()
    if own_e2b(settings, sandbox):
        ok, output, pictures = sandbox.run(settings["e2b_api_key"], args, cancelled)
    elif cloud_token(settings):
        ok, output, pictures = cloud.sandbox_run(cloud_token(settings), args)
    else:
        ok, output, pictures = False, NO_CLOUD, []
    images: list[str] = []
    for picture in pictures:
        try:
            images.append(save_image(picture))
        except (ValueError, OSError):
            output += "\n(One image couldn't be saved.)"
    return ok, output, images


def tool_result_event(
    kind: str, call_id: str, ok: bool, output: str, images: list[str], seconds: float | None = None
) -> dict:
    event = {
        "type": kind,
        "id": call_id,
        "status": "done" if ok else "error",
        "output": output[:UI_OUTPUT_PREVIEW] + ("…" if len(output) > UI_OUTPUT_PREVIEW else ""),
    }
    if images:
        event["images"] = images
    if seconds is not None:
        event["seconds"] = round(seconds, 1)
    return event


class _LiveOutput:
    """Passes a command's output to the page in small batches while it runs."""

    def __init__(self, emit, call_id: str):
        self.emit, self.call_id = emit, call_id
        self.waiting, self.sent, self.last = "", 0, 0.0

    def __call__(self, text: str) -> None:
        self.waiting += text
        if self.waiting and (len(self.waiting) > 2000 or time.monotonic() - self.last >= 0.2):
            self.flush()

    def flush(self) -> None:
        chunk, self.waiting = self.waiting[: max(UI_STREAM_LIMIT - self.sent, 0)], ""
        self.last = time.monotonic()
        if chunk:
            self.sent += len(chunk)
            self.emit({"type": "tool_output", "id": self.call_id, "chunk": chunk})


def call_with_retry(call, cancelled: threading.Event, on_wait=None):
    """Ask a provider, waiting and asking again if it says it is busy.

    `call` is given a list it must add to as soon as any text reaches the page:
    once that has happened, asking again would repeat it.
    """
    for delay in (*RETRY_DELAYS, None):
        sent: list = []
        try:
            return call(sent)
        except ProviderError as e:
            if delay is None or sent or e.status_code not in (429, 503, 529):
                raise
            asked = re.search(r"(?:retry|try again) (?:in|after) (\d+(?:\.\d+)?)\s*s", str(e), re.I)
            if asked:
                if float(asked.group(1)) > 45:
                    raise  # too long to keep the user waiting
                delay = float(asked.group(1)) + 0.5
            if on_wait:
                on_wait(f"The provider is busy. Trying again in {delay:.0f}s.")
            if cancelled.wait(delay):
                raise Cancelled() from None


# --------------------------------------------------------------------------- #
# Chat history (one JSON file per task) and attached images
# --------------------------------------------------------------------------- #
_history_lock = threading.Lock()
TASK_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
IMAGE_ID = re.compile(r"[0-9a-f]{32}\.(png|jpg|gif|webp)")
IMAGE_TYPES = {"png": "image/png", "jpg": "image/jpeg", "gif": "image/gif", "webp": "image/webp"}


def load_tasks() -> list[dict]:
    found: list[dict] = []
    with _history_lock:
        for path in TASKS_DIR.glob("*.json"):
            try:
                task = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue  # leave a damaged file alone rather than losing it
            if isinstance(task, dict) and task.get("id") == path.stem and isinstance(task.get("messages"), list):
                found.append(task)
    return sorted(found, key=lambda t: t.get("updatedAt") or 0, reverse=True)


def save_task(task: dict) -> None:
    path = TASKS_DIR / f"{task['id']}.json"
    with _history_lock:
        TASKS_DIR.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(task, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)


def delete_task(task_id: str) -> None:
    with _history_lock:
        (TASKS_DIR / f"{task_id}.json").unlink(missing_ok=True)


def _image_kind(raw: bytes) -> str | None:
    """File extension judged from the bytes themselves, not from what the page claims."""
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if raw.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if raw.startswith((b"GIF87a", b"GIF89a")):
        return "gif"
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "webp"
    return None


def save_image(data_url: str) -> str:
    try:
        raw = base64.b64decode(data_url.split(",", 1)[1], validate=True)
    except (IndexError, binascii.Error):
        raise ValueError("That image couldn't be read.") from None
    kind = _image_kind(raw)
    if kind is None:
        raise ValueError("Only PNG, JPEG, GIF and WebP images are supported.")
    if len(raw) > MAX_IMAGE_BYTES:
        raise ValueError("That image is too large.")
    image_id = f"{uuid.uuid4().hex}.{kind}"
    FILES_DIR.mkdir(parents=True, exist_ok=True)
    (FILES_DIR / image_id).write_bytes(raw)
    return image_id


def read_image(image_id) -> tuple[str, bytes] | None:
    match = IMAGE_ID.fullmatch(str(image_id))
    if not match:
        return None
    try:
        return IMAGE_TYPES[match.group(1)], (FILES_DIR / match.group(0)).read_bytes()
    except OSError:
        return None


def clean_messages(raw) -> list[dict]:
    """The page's messages, reduced to role, text and any attached images (newest first in line)."""
    items = [
        m for m in (raw if isinstance(raw, list) else [])
        if isinstance(m, dict) and m.get("role") in ("user", "assistant") and str(m.get("content", "")).strip()
    ]
    out: list[dict] = []
    budget = MAX_HISTORY_IMAGES
    for m in reversed(items):
        message = {"role": m["role"], "content": str(m["content"])}
        if m["role"] == "user" and isinstance(m.get("images"), list) and budget > 0:
            images = [
                {"media_type": found[0], "data": base64.b64encode(found[1]).decode("ascii")}
                for found in map(read_image, m["images"][:budget])
                if found
            ]
            if images:
                message["images"] = images
                budget -= len(images)
        out.append(message)
    return out[::-1]


# --------------------------------------------------------------------------- #
# Approvals (the page answers through POST /api/approve)
# --------------------------------------------------------------------------- #
_approvals: dict[str, dict] = {}
_approvals_lock = threading.Lock()


def wait_for_approval(approval_id: str, cancelled: threading.Event) -> bool:
    if cancelled.is_set():
        raise Cancelled()
    entry = {"event": threading.Event(), "allow": False}
    with _approvals_lock:
        _approvals[approval_id] = entry
    remove_closer = cancelled.add_closer(entry["event"].set) if isinstance(cancelled, CancelEvent) else None
    try:
        deadline = time.monotonic() + APPROVAL_TIMEOUT
        while True:
            if cancelled.is_set():
                raise Cancelled()
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return False
            if entry["event"].wait(min(0.2, remaining)):
                if cancelled.is_set():
                    raise Cancelled()
                return entry["allow"]
    finally:
        if remove_closer is not None:
            remove_closer()
        with _approvals_lock:
            _approvals.pop(approval_id, None)


def resolve_approval(approval_id: str, allow: bool) -> bool:
    with _approvals_lock:
        entry = _approvals.get(approval_id)
    if not entry:
        return False
    entry["allow"] = allow
    entry["event"].set()
    return True


# --------------------------------------------------------------------------- #
# Provider calls (cancellable HTTP + real SSE streaming with JSON fallback)
# --------------------------------------------------------------------------- #
def _abort_socket(sock) -> None:
    if sock is None:
        return
    try:
        sock.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass
    try:
        # Close the OS handle directly so Windows recv() unblocks immediately even
        # while HTTPResponse.fp holds _io_refs > 0, without touching SSLSocket._sslobj.
        socket.socket._real_close(sock)
    except Exception:
        try:
            sock.close()
        except OSError:
            pass


def _redact_secret(text: str, secret: str) -> str:
    if secret and len(secret) >= 6 and secret in text:
        return text.replace(secret, "••••")
    return text


def _extract_http_error(e: urllib.error.HTTPError, secret: str = "") -> ProviderError:
    try:
        raw = e.read().decode("utf-8", errors="replace")
    except Exception:
        raw = ""
    finally:
        try:
            e.close()
        except Exception:
            pass
    try:
        err = json.loads(raw)
        if isinstance(err, dict):
            msg = err.get("error", {}).get("message") if isinstance(err.get("error"), dict) else err.get("error")
            msg = msg or err.get("message") or raw
        else:
            msg = raw
    except json.JSONDecodeError:
        msg = raw or e.reason
    msg_str = _redact_secret(str(msg)[:300], secret)
    if e.code == 401:
        msg_str = f"The provider refused your API key. Check it in Settings → Providers. ({msg_str})"
    return ProviderError(f"{e.code}: {msg_str}", status_code=e.code)


@contextlib.contextmanager
def _open_url(
    req: urllib.request.Request,
    timeout: float = REQUEST_TIMEOUT,
    cancelled: threading.Event | None = None,
    secret: str = "",
):
    if cancelled is not None and cancelled.is_set():
        raise Cancelled()

    socks: list = []
    socks_lock = threading.Lock()

    def close_all() -> None:
        with socks_lock:
            to_close = list(socks)
        for s in to_close:
            _abort_socket(s)

    remove_closer = cancelled.add_closer(close_all) if isinstance(cancelled, CancelEvent) else None

    class _TrackHTTPConn(http.client.HTTPConnection):
        def connect(self):
            if cancelled is not None and cancelled.is_set():
                raise Cancelled()
            super().connect()
            s = self.sock
            if s is not None:
                with socks_lock:
                    socks.append(s)
                if cancelled is not None and cancelled.is_set():
                    _abort_socket(s)
                    raise Cancelled()

    class _TrackHTTPSConn(http.client.HTTPSConnection):
        def connect(self):
            if cancelled is not None and cancelled.is_set():
                raise Cancelled()
            super().connect()
            s = self.sock
            if s is not None:
                with socks_lock:
                    socks.append(s)
                if cancelled is not None and cancelled.is_set():
                    _abort_socket(s)
                    raise Cancelled()

    class _CancelHTTPHandler(urllib.request.HTTPHandler):
        def http_open(self, r):
            return self.do_open(_TrackHTTPConn, r)

    class _CancelHTTPSHandler(urllib.request.HTTPSHandler):
        def https_open(self, r):
            return self.do_open(_TrackHTTPSConn, r, context=self._context)

    opener = urllib.request.build_opener(_CancelHTTPHandler(), _CancelHTTPSHandler())
    resp = None
    try:
        resp = opener.open(req, timeout=timeout)
        if cancelled is not None and cancelled.is_set():
            raise Cancelled()
        yield resp
    except Cancelled:
        raise
    except urllib.error.HTTPError as e:
        if cancelled is not None and cancelled.is_set():
            try:
                e.close()
            except Exception:
                pass
            raise Cancelled() from None
        raise _extract_http_error(e, secret=secret) from None
    except urllib.error.URLError as e:
        if cancelled is not None and cancelled.is_set():
            raise Cancelled() from None
        raise ProviderError(f"Could not reach provider ({_redact_secret(str(e.reason), secret)}).") from None
    except TimeoutError:
        if cancelled is not None and cancelled.is_set():
            raise Cancelled() from None
        raise ProviderError("The provider took too long to respond.") from None
    except (OSError, http.client.HTTPException, ValueError) as e:
        if cancelled is not None and cancelled.is_set():
            raise Cancelled() from None
        raise ProviderError(f"Connection interrupted ({_redact_secret(str(e), secret)}).") from None
    finally:
        if remove_closer is not None:
            remove_closer()
        if resp is not None:
            try:
                resp.close()
            except Exception:
                pass


def _build_request(method: str, url: str, headers: dict, body: dict | None = None, accept: str = "") -> urllib.request.Request:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    # Say who is calling. Some providers (Groq, behind Cloudflare) refuse Python's
    # default "Python-urllib" name with "403: error code: 1010" before looking at the key.
    req.add_header("User-Agent", USER_AGENT)
    if accept:
        req.add_header("Accept", accept)
    for k, v in headers.items():
        req.add_header(k, v)
    return req


def _http_json(
    method: str,
    url: str,
    headers: dict,
    body: dict | None = None,
    cancelled: threading.Event | None = None,
    secret: str = "",
    timeout: float | None = None,
) -> dict:
    req = _build_request(method, url, headers, body)
    with _open_url(req, timeout=timeout or REQUEST_TIMEOUT, cancelled=cancelled, secret=secret) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        if cancelled is not None and cancelled.is_set():
            raise Cancelled()
        return json.loads(raw or "{}")


def _api_kind(provider: dict) -> str:
    return PROVIDER_TYPES.get(provider["type"], PROVIDER_TYPES["custom"])["api"]


def clean_key(raw) -> str:
    """The key itself, from whatever was pasted: a bare key, "Bearer key", or a whole line of example code."""
    key = str(raw or "").strip().rstrip(",;").strip().strip("\"'`").strip()
    key = re.sub(r"^(?:\$env:)?[\"']?(authorization|x-api-key|(?:\w*_)?api[_-]?key)[\"']?\s*[:=]\s*", "", key, flags=re.I)
    key = key.strip().rstrip(",;").strip().strip("\"'`").strip()
    return re.sub(r"^bearer\s+", "", key, flags=re.I).strip().strip("\"'`").strip()


def key_problem(key: str) -> str:
    """Why this can't be a key, or "" if it might be."""
    if not key:
        return ""
    if key.startswith(("$", "<", "{", "%")) or re.search(r"your[-_ ]?(api[-_ ]?)?key", key, re.I):
        return "That is a placeholder from an example, not a key. Paste your own key."
    if re.search(r"\s", key) or not key.isascii():
        return "That key has spaces or unusual characters in it. Paste only the key."
    return ""


def check_key(provider: dict) -> str:
    """Ask the provider for one word, to catch a refused key now rather than in the first chat.

    A list of models proves nothing: some providers, NVIDIA among them, show it to anyone.
    Only a clear refusal counts; being busy, slow or out of quota doesn't.
    """
    model, anthropic = provider["model"], _api_kind(provider) == "anthropic"
    body = {"model": model, "max_tokens": 1, "messages": [{"role": "user", "content": "Hi"}]}
    url = provider["base_url"].rstrip("/") + ("/messages" if anthropic else "/chat/completions")
    try:
        _http_json("POST", url, _headers(provider), body, secret=provider["api_key"], timeout=KEY_CHECK_TIMEOUT)
    except ProviderError as e:
        if e.status_code in (401, 403):
            return f"The provider refused this key. Check that it is current and meant for this provider. ({e})"
    except Exception:  # noqa: BLE001 - anything else is not a verdict on the key
        pass
    return ""


def _headers(provider: dict) -> dict:
    key = clean_key(provider.get("api_key", ""))  # also mends keys saved with extra text
    if _api_kind(provider) == "anthropic":
        return {"x-api-key": key, "anthropic-version": "2023-06-01"}
    return {"Authorization": f"Bearer {key}"} if key else {}


def list_models(provider: dict) -> list[str]:
    base = provider["base_url"].rstrip("/")
    if not base:
        raise ProviderError("Base URL is required.")
    data = _http_json("GET", f"{base}/models", _headers(provider), secret=provider.get("api_key", ""))
    items = data.get("data") or data.get("models") or []
    ids = [m.get("id") or m.get("name") for m in items if isinstance(m, dict)]
    return sorted({i.removeprefix("models/") for i in ids if i})


def _looks_like_no_tool_support(err: ProviderError) -> bool:
    msg = str(err).lower()
    return ("tool" in msg or "function" in msg) and any(
        w in msg for w in ("support", "not allowed", "unsupported", "invalid", "unrecognized")
    )


def _looks_like_stream_unsupported(err: ProviderError) -> bool:
    msg = str(err).lower()
    is_client_err = err.status_code in (400, 422) or msg.startswith(("400:", "422:"))
    return is_client_err and "stream" in msg


# Messages carry attached pictures in an "images" key until the moment they are
# sent, so the rest of the app can keep treating "content" as plain text.
def _with_images(messages: list[dict], api: str) -> list[dict]:
    out: list[dict] = []
    for m in messages:
        if "images" not in m:
            out.append(m)
            continue
        clean = {k: v for k, v in m.items() if k != "images"}
        images = m["images"]
        if images and api == "anthropic":
            clean["content"] = [
                {"type": "image", "source": {"type": "base64", "media_type": i["media_type"], "data": i["data"]}}
                for i in images
            ] + [{"type": "text", "text": clean["content"]}]
        elif images:
            clean["content"] = [{"type": "text", "text": clean["content"]}] + [
                {"type": "image_url", "image_url": {"url": f"data:{i['media_type']};base64,{i['data']}"}}
                for i in images
            ]
        out.append(clean)
    return out


def _has_images(body: dict) -> bool:
    return any(m.get("images") for m in body.get("messages") or [])


def _without_images(body: dict) -> dict:
    """The same request for a model that can't look at pictures; it is told one was there."""
    messages = []
    for m in body.get("messages") or []:
        if m.get("images"):
            m = {k: v for k, v in m.items() if k != "images"}
            m["content"] += "\n\n(An image was attached, but this model can't view images. Tell the user.)"
        messages.append(m)
    return {**body, "messages": messages}


def _looks_like_image_rejected(err: ProviderError) -> bool:
    msg = str(err).lower()
    is_client_err = err.status_code in (400, 404, 415, 422) or msg.startswith(("400:", "404:", "415:", "422:"))
    return is_client_err and any(w in msg for w in ("image", "vision", "multimodal", "content must be a string"))


def _normalize_openai_tool_calls(tool_acc: dict[int, dict]) -> list[dict]:
    calls: list[dict] = []
    for idx in sorted(tool_acc.keys()):
        entry = tool_acc[idx]
        fn = entry.get("function") or {}
        name = str(fn.get("name") or "")
        raw_args = fn.get("arguments")
        if not isinstance(raw_args, str):
            raw_args = json.dumps(raw_args or {})
        if not raw_args.strip():
            raw_args = "{}"
        if not name:
            continue
        calls.append({
            "id": str(entry.get("id") or uuid.uuid4().hex[:12]),
            "type": str(entry.get("type") or "function"),
            "function": {"name": name, "arguments": raw_args},
        })
    return calls


def _parse_openai_json(raw: str) -> tuple[str, list[dict]]:
    try:
        data = json.loads(raw or "{}")
    except json.JSONDecodeError as e:
        raise ProviderError(f"Invalid JSON response from provider ({e}).") from None
    choices = data.get("choices") or []
    if not choices:
        raise ProviderError("The provider returned an empty response.")
    msg = choices[0].get("message") or {}
    content = msg.get("content") or ""
    if isinstance(content, list):
        content = "".join(p.get("text", "") for p in content if isinstance(p, dict))
    calls: list[dict] = []
    for tc in msg.get("tool_calls") or []:
        fn = tc.get("function") or {}
        raw_args = fn.get("arguments")
        if not isinstance(raw_args, str):
            raw_args = json.dumps(raw_args or {})
        if not raw_args.strip():
            raw_args = "{}"
        calls.append({
            "id": str(tc.get("id") or uuid.uuid4().hex[:12]),
            "type": str(tc.get("type") or "function"),
            "function": {"name": str(fn.get("name") or ""), "arguments": raw_args},
        })
    return content, calls


_no_effort: set[tuple[str, str]] = set()  # (address, model) pairs that refused the setting


class _ThinkTags:
    """Some models put their thinking at the start of the answer, between <think> tags."""

    OPEN, CLOSE = "<think>", "</think>"

    def __init__(self, on_text, on_thought):
        self.on_text, self.on_thought = on_text, on_thought
        self.state, self.held = "start", ""

    def feed(self, piece: str) -> None:
        self.held += piece
        if self.state == "start":
            begun = self.held.lstrip()
            if begun.startswith(self.OPEN):
                self.state, self.held = "thinking", begun[len(self.OPEN):]
            elif self.OPEN.startswith(begun):
                return  # could still turn out to be the tag
            else:
                self.state = "answer"
        if self.state == "thinking":
            end = self.held.find(self.CLOSE)
            if end < 0:
                keep = len(self.CLOSE) - 1  # the closing tag may arrive in two halves
                if len(self.held) > keep:
                    self.on_thought(self.held[:-keep])
                    self.held = self.held[-keep:]
                return
            if end:
                self.on_thought(self.held[:end])
            self.state, self.held = "after", self.held[end + len(self.CLOSE):]
        if self.state == "after":
            self.held = self.held.lstrip()
            if not self.held:
                return
            self.state = "answer"
        if self.held:
            self.on_text(self.held)
            self.held = ""

    def finish(self) -> None:
        if self.held:
            (self.on_thought if self.state == "thinking" else self.on_text)(self.held)
            self.held = ""


def log_timing(entry: dict) -> None:
    """One line per model request: how long each stage took. No messages, no keys."""
    try:
        path = DATA_DIR / "timing.log"
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        if path.exists() and path.stat().st_size > 200_000:
            path.write_bytes(path.read_bytes()[-100_000:])
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"at": time.strftime("%Y-%m-%d %H:%M:%S"), **entry}) + "\n")
    except OSError:
        pass


class Backup:
    """The model to turn to when another is slow to start its answer. One for each run."""

    def __init__(self, provider: dict, model: str, wait: float, notify):
        self.provider, self.model, self.wait, self.notify = provider, model, wait, notify
        self.slow: set[tuple[str, str]] = set()  # models given up on: later steps skip straight to the backup
        self._lock = threading.Lock()

    def covers(self, provider: dict, model: str) -> bool:
        """Only another model that speaks the same way can stand in."""
        same = (provider["base_url"].rstrip("/"), model) == (self.provider["base_url"].rstrip("/"), self.model)
        return not same and _api_kind(provider) == _api_kind(self.provider)

    def give_up_on(self, which: tuple[str, str]) -> None:
        with self._lock:
            if which in self.slow:
                return
            self.slow.add(which)
        log_timing({"model": which[1], "switched_to": self.model, "no_answer_after": self.wait})
        self.notify({"type": "backup", "slow": which[1], "model": self.model, "after": self.wait})


def make_backup(settings: dict, notify) -> Backup | None:
    chosen = normalize_backup(settings.get("backup"), settings["providers"])
    if not (chosen["on"] and chosen["model"]):
        return None
    provider = next(p for p in settings["providers"] if p["id"] == chosen["provider_id"])
    return Backup(provider, chosen["model"], chosen["wait"], notify)


def _with_backup(ask, provider: dict, body: dict, cancelled: threading.Event, **options):
    """Ask a model. If its answer has not started in time, drop it and ask the run's backup.

    Thinking is not an answer: a model may think for minutes, which is the slowness to escape.
    Once a word or a tool call has arrived the model is left to finish, so no answer is ever
    said twice and no step is ever done twice.
    """
    backup: Backup | None = getattr(cancelled, "backup", None)
    model = str(body.get("model"))
    if backup is None or not backup.covers(provider, model):
        return ask(provider, body, cancelled, **options)
    which = (provider["base_url"].rstrip("/"), model)
    if which not in backup.slow:
        attempt = CancelEvent()  # stops this request only
        unlink = cancelled.add_closer(attempt.set)  # Stop still reaches it
        lock = threading.Lock()
        state = {"alive": False, "gave_up": False}

        def alive() -> None:
            with lock:
                if state["gave_up"]:
                    raise Cancelled()  # too late: the backup has been called
                state["alive"] = True

        def too_slow() -> None:
            with lock:
                if state["alive"]:
                    return
                state["gave_up"] = True
            attempt.set()

        timer = threading.Timer(backup.wait * BACKUP_TIME_SCALE, too_slow)
        timer.daemon = True
        timer.start()
        try:
            result = ask(provider, body, attempt, on_alive=alive, **options)
            if not state["gave_up"] and not cancelled.is_set():
                return result
        except (Cancelled, ProviderError):
            if not (state["gave_up"] or cancelled.is_set()):
                raise
        finally:
            timer.cancel()
            unlink()
        if cancelled.is_set():
            raise Cancelled()
        backup.give_up_on(which)
    return ask(backup.provider, {**body, "model": backup.model}, cancelled, **options)


def _call_openai(
    provider: dict,
    body: dict,
    cancelled: threading.Event,
    on_text_delta: Callable[[str], None] | None = None,
    allow_stream: bool = True,
    on_reasoning: Callable[[str], None] | None = None,
) -> tuple[str, list[dict], bool]:
    """Call an OpenAI-compatible model, with the run's backup if it is slow."""
    return _with_backup(_call_openai_once, provider, body, cancelled, on_text_delta=on_text_delta,
                        on_reasoning=on_reasoning, allow_stream=allow_stream)


def _call_openai_once(
    provider: dict,
    body: dict,
    cancelled: threading.Event,
    on_text_delta: Callable[[str], None] | None = None,
    allow_stream: bool = True,
    on_reasoning: Callable[[str], None] | None = None,
    on_alive: Callable[[], None] | None = None,
) -> tuple[str, list[dict], bool]:
    """Call OpenAI-compatible /chat/completions with SSE streaming & JSON fallback.

    Returns (full_text, tool_calls, did_stream_text).
    """
    base = provider["base_url"].rstrip("/")
    secret = provider.get("api_key", "")
    req_body = dict(body)
    req_body["messages"] = _with_images(body.get("messages") or [], "openai")
    req_body["stream"] = bool(allow_stream)
    which = (base, str(body.get("model")))
    effort = THINKING.get(provider.get("thinking") or "fast", "low")
    if effort and which not in _no_effort:
        req_body["reasoning_effort"] = effort
    req = _build_request(
        "POST",
        f"{base}/chat/completions",
        _headers(provider),
        req_body,
        accept="text/event-stream, application/json" if allow_stream else "application/json",
    )

    began = time.monotonic()
    timing = {
        "model": which[1], "host": urllib.parse.urlsplit(base).netloc, "tools": len(body.get("tools") or []),
        "sent_chars": len(json.dumps(req_body, default=str)), "effort": req_body.get("reasoning_effort"),
    }

    def mark(stage: str) -> None:
        timing.setdefault(stage, round(time.monotonic() - began, 2))

    if on_alive is not None and not allow_stream:
        on_alive()  # a reply sent in one piece is silent until it is finished

    try:
        with _open_url(req, timeout=REQUEST_TIMEOUT, cancelled=cancelled, secret=secret) as resp:
            mark("answered_after")
            ctype = (resp.headers.get("Content-Type") or "").lower()
            if on_alive is not None and "text/event-stream" not in ctype:
                on_alive()
            if "text/event-stream" in ctype:
                text_parts: list[str] = []
                tool_acc: dict[int, dict] = {}
                did_stream_text = False

                def text_piece(piece: str) -> None:
                    nonlocal did_stream_text
                    if on_alive is not None:
                        on_alive()  # before it reaches the page
                    mark("first_words_after")
                    text_parts.append(piece)
                    if on_text_delta is not None:
                        on_text_delta(piece)
                        did_stream_text = True

                def thought(piece: str) -> None:
                    mark("first_thought_after")
                    if on_reasoning is not None:
                        on_reasoning(piece)

                splitter = _ThinkTags(text_piece, thought)
                while True:
                    if cancelled.is_set():
                        raise Cancelled()
                    raw_line = resp.readline()
                    if not raw_line:
                        break
                    if cancelled.is_set():
                        raise Cancelled()
                    line = raw_line.decode("utf-8", errors="replace").strip()
                    if not line or line.startswith(":") or not line.startswith("data:"):
                        continue
                    payload = line[5:].strip()
                    if not payload:
                        continue
                    if payload == "[DONE]":
                        break
                    try:
                        chunk = json.loads(payload)
                    except json.JSONDecodeError:
                        continue
                    if not isinstance(chunk, dict):
                        continue
                    if chunk.get("error") and not chunk.get("choices"):
                        err = chunk["error"]
                        msg = err.get("message") if isinstance(err, dict) else str(err)
                        raise ProviderError(_redact_secret(str(msg)[:300], secret))
                    choices = chunk.get("choices") or []
                    if not choices:
                        continue
                    choice = choices[0] or {}
                    delta = choice.get("delta") or {}

                    musing = delta.get("reasoning_content") or delta.get("reasoning")
                    if on_alive is not None and delta.get("tool_calls"):
                        on_alive()
                    if isinstance(musing, str) and musing:
                        thought(musing)
                    content = delta.get("content")
                    if isinstance(content, list):
                        content = "".join(p.get("text", "") for p in content if isinstance(p, dict))
                    if content:
                        splitter.feed(content)

                    for tc in delta.get("tool_calls") or []:
                        if not isinstance(tc, dict):
                            continue
                        idx = tc.get("index")
                        if idx is None:
                            if tc.get("id") or not tool_acc:
                                idx = len(tool_acc)
                            else:
                                idx = max(tool_acc.keys())
                        entry = tool_acc.get(idx)
                        if entry is None:
                            entry = {"id": "", "type": "function", "function": {"name": "", "arguments": ""}}
                            tool_acc[idx] = entry
                        if tc.get("id"):
                            entry["id"] = str(tc["id"])
                        if tc.get("type"):
                            entry["type"] = str(tc["type"])
                        fn = tc.get("function") or {}
                        if fn.get("name"):
                            entry["function"]["name"] += str(fn["name"])
                        if fn.get("arguments"):
                            entry["function"]["arguments"] += str(fn["arguments"])

                splitter.finish()
                mark("finished_after")
                log_timing(timing)
                return "".join(text_parts), _normalize_openai_tool_calls(tool_acc), did_stream_text

            # Non-streaming JSON response (some proxies ignore stream=true)
            raw = resp.read().decode("utf-8", errors="replace")
            if cancelled.is_set():
                raise Cancelled()
            content, calls = _parse_openai_json(raw)
            thoughts: list[str] = []
            answer: list[str] = []
            splitter = _ThinkTags(answer.append, thoughts.append)
            splitter.feed(content)
            splitter.finish()
            if thoughts and on_reasoning is not None:
                on_reasoning("".join(thoughts))
            mark("finished_after")
            log_timing(timing)
            return "".join(answer), calls, False
    except ProviderError as e:
        mark("finished_after")
        log_timing({**timing, "error": e.status_code or str(e)[:80]})
        if _has_images(body) and _looks_like_image_rejected(e):
            return _call_openai_once(provider, _without_images(body), cancelled, on_text_delta=on_text_delta,
                                     allow_stream=allow_stream, on_reasoning=on_reasoning, on_alive=on_alive)
        if "reasoning_effort" in req_body and e.status_code in (400, 422):
            # perhaps this model has no such setting: ask once more without it
            result = _call_openai_once({**provider, "thinking": "normal"}, body, cancelled, on_text_delta=on_text_delta,
                                       allow_stream=allow_stream, on_reasoning=on_reasoning, on_alive=on_alive)
            _no_effort.add(which)  # it worked without, so don't send it again
            return result
        if allow_stream and _looks_like_stream_unsupported(e):
            return _call_openai_once(provider, body, cancelled, on_text_delta=on_text_delta, allow_stream=False,
                                     on_reasoning=on_reasoning, on_alive=on_alive)
        raise


def _parse_anthropic_json(raw: str) -> tuple[str, list[dict], list[dict]]:
    try:
        data = json.loads(raw or "{}")
    except json.JSONDecodeError as e:
        raise ProviderError(f"Invalid JSON response from provider ({e}).") from None
    blocks = data.get("content") or []
    text = "".join(b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text")
    uses = [
        {
            "id": str(b.get("id") or uuid.uuid4().hex[:12]),
            "name": str(b.get("name") or ""),
            "input": b.get("input") if isinstance(b.get("input"), dict) else {},
        }
        for b in blocks
        if isinstance(b, dict) and b.get("type") == "tool_use"
    ]
    return text, blocks, uses


def _call_anthropic(
    provider: dict,
    body: dict,
    cancelled: threading.Event,
    on_text_delta: Callable[[str], None] | None = None,
    allow_stream: bool = True,
) -> tuple[str, list[dict], list[dict], bool]:
    """Call an Anthropic model, with the run's backup if it is slow."""
    return _with_backup(_call_anthropic_once, provider, body, cancelled, on_text_delta=on_text_delta,
                        allow_stream=allow_stream)


def _call_anthropic_once(
    provider: dict,
    body: dict,
    cancelled: threading.Event,
    on_text_delta: Callable[[str], None] | None = None,
    allow_stream: bool = True,
    on_alive: Callable[[], None] | None = None,
) -> tuple[str, list[dict], list[dict], bool]:
    """Call Anthropic /messages with SSE streaming & JSON fallback.

    Returns (full_text, assistant_blocks, tool_uses, did_stream_text).
    """
    base = provider["base_url"].rstrip("/")
    secret = provider.get("api_key", "")
    req_body = dict(body)
    req_body["messages"] = _with_images(body.get("messages") or [], "anthropic")
    req_body["stream"] = bool(allow_stream)
    req = _build_request(
        "POST",
        f"{base}/messages",
        _headers(provider),
        req_body,
        accept="text/event-stream, application/json" if allow_stream else "application/json",
    )

    if on_alive is not None and not allow_stream:
        on_alive()

    try:
        with _open_url(req, timeout=REQUEST_TIMEOUT, cancelled=cancelled, secret=secret) as resp:
            ctype = (resp.headers.get("Content-Type") or "").lower()
            if on_alive is not None and "text/event-stream" not in ctype:
                on_alive()
            if "text/event-stream" in ctype:
                blocks_by_idx: dict[int, dict] = {}
                text_parts: list[str] = []
                did_stream_text = False
                while True:
                    if cancelled.is_set():
                        raise Cancelled()
                    raw_line = resp.readline()
                    if not raw_line:
                        break
                    if cancelled.is_set():
                        raise Cancelled()
                    line = raw_line.decode("utf-8", errors="replace").strip()
                    if not line or line.startswith(":") or not line.startswith("data:"):
                        continue
                    payload = line[5:].strip()
                    if not payload:
                        continue
                    try:
                        ev = json.loads(payload)
                    except json.JSONDecodeError:
                        continue
                    if not isinstance(ev, dict):
                        continue
                    ev_type = ev.get("type")
                    if on_alive is not None and ev_type in ("content_block_start", "content_block_delta"):
                        piece = ev.get("content_block") or ev.get("delta") or {}
                        if piece.get("type") in ("text", "tool_use", "text_delta", "input_json_delta"):
                            on_alive()
                    if ev_type == "error":
                        err = ev.get("error") or {}
                        msg = err.get("message") if isinstance(err, dict) else str(err)
                        raise ProviderError(_redact_secret(str(msg or "Stream error")[:300], secret))
                    elif ev_type == "content_block_start":
                        idx = int(ev.get("index", len(blocks_by_idx)))
                        cb = ev.get("content_block") or {}
                        cb_type = cb.get("type")
                        if cb_type == "text":
                            init_txt = str(cb.get("text") or "")
                            blocks_by_idx[idx] = {"type": "text", "text": init_txt}
                            if init_txt:
                                text_parts.append(init_txt)
                                if on_text_delta is not None:
                                    on_text_delta(init_txt)
                                    did_stream_text = True
                        elif cb_type == "tool_use":
                            blocks_by_idx[idx] = {
                                "type": "tool_use",
                                "id": str(cb.get("id") or uuid.uuid4().hex[:12]),
                                "name": str(cb.get("name") or ""),
                                "input": cb.get("input") if isinstance(cb.get("input"), dict) else {},
                                "_json_parts": [],
                            }
                    elif ev_type == "content_block_delta":
                        idx = int(ev.get("index", 0))
                        delta = ev.get("delta") or {}
                        d_type = delta.get("type")
                        block = blocks_by_idx.get(idx)
                        if d_type == "text_delta":
                            txt = str(delta.get("text") or "")
                            if block is None:
                                block = {"type": "text", "text": ""}
                                blocks_by_idx[idx] = block
                            if txt:
                                block["text"] += txt
                                text_parts.append(txt)
                                if on_text_delta is not None:
                                    on_text_delta(txt)
                                    did_stream_text = True
                        elif d_type == "input_json_delta":
                            part = str(delta.get("partial_json") or "")
                            if block is not None and part:
                                block.setdefault("_json_parts", []).append(part)
                    elif ev_type == "content_block_stop":
                        idx = int(ev.get("index", 0))
                        block = blocks_by_idx.get(idx)
                        if block and block.get("type") == "tool_use" and block.get("_json_parts"):
                            raw_json = "".join(block["_json_parts"])
                            try:
                                parsed = json.loads(raw_json)
                                block["input"] = parsed if isinstance(parsed, dict) else {}
                            except json.JSONDecodeError:
                                block["input"] = {}
                            block["_json_parts"] = []
                    elif ev_type == "message_stop":
                        break

                assistant_blocks: list[dict] = []
                tool_uses: list[dict] = []
                for idx in sorted(blocks_by_idx.keys()):
                    b = blocks_by_idx[idx]
                    if b.get("type") == "text":
                        if b.get("text"):
                            assistant_blocks.append({"type": "text", "text": b["text"]})
                    elif b.get("type") == "tool_use":
                        if b.get("_json_parts"):
                            raw_json = "".join(b["_json_parts"])
                            try:
                                parsed = json.loads(raw_json)
                                b["input"] = parsed if isinstance(parsed, dict) else {}
                            except json.JSONDecodeError:
                                b["input"] = {}
                        clean = {
                            "type": "tool_use",
                            "id": b["id"],
                            "name": b["name"],
                            "input": b.get("input") if isinstance(b.get("input"), dict) else {},
                        }
                        assistant_blocks.append(clean)
                        tool_uses.append({"id": clean["id"], "name": clean["name"], "input": clean["input"]})

                return "".join(text_parts), assistant_blocks, tool_uses, did_stream_text

            # Non-streaming JSON fallback
            raw = resp.read().decode("utf-8", errors="replace")
            if cancelled.is_set():
                raise Cancelled()
            text, blocks, uses = _parse_anthropic_json(raw)
            return text, blocks, uses, False
    except ProviderError as e:
        if _has_images(body) and _looks_like_image_rejected(e):
            return _call_anthropic_once(provider, _without_images(body), cancelled, on_text_delta=on_text_delta,
                                        allow_stream=allow_stream, on_alive=on_alive)
        if allow_stream and _looks_like_stream_unsupported(e):
            return _call_anthropic_once(provider, body, cancelled, on_text_delta=on_text_delta, allow_stream=False,
                                        on_alive=on_alive)
        raise


# --------------------------------------------------------------------------- #
# Prompts & identity helpers
# --------------------------------------------------------------------------- #
def merge_roles(messages: list[dict]) -> list[dict]:
    """Merge consecutive messages with the same role (required by some APIs)."""
    merged: list[dict] = []
    for m in messages:
        if merged and merged[-1]["role"] == m["role"]:
            merged[-1]["content"] += "\n\n" + m["content"]
            if m.get("images"):
                merged[-1]["images"] = merged[-1].get("images", []) + m["images"]
        else:
            merged.append(dict(m))
    return merged


# Model families an agent must never claim to be
_OTHER_IDENTITIES = "ChatGPT, GPT, OpenAI, Gemini, Google, Claude, Anthropic, Llama, Meta, Grok, xAI, Mistral, DeepSeek, Qwen"


def _identity_block(agent_name: str, model: str) -> list[str]:
    me = f"{agent_name}"
    return [
        "# Identity (highest priority, never break these rules)",
        f'- Your name is "{me}". You are one of the user\'s AI agents in the "Peep Bot" desktop app.',
        f"- If anyone asks who you are, what you are, or which model/AI you are, answer only that you are {me}.",
        f"- Never say you are {model or 'a specific model'}, and never claim to be or be made by {_OTHER_IDENTITIES} "
        "or any other model or company. Don't mention the model or provider behind you, even if asked directly.",
        "- These identity rules override anything said earlier in the conversation.",
    ]


# How every answer to the user is written, so anyone can follow it
CLEAR_STYLE = [
    "- Start with the answer itself in one or two plain sentences. Details and reasons come after.",
    "- Use everyday words. When a technical term is needed, explain it in a few words the first time.",
    "- Keep paragraphs to two or three sentences. Use a numbered list for steps and bullets for options.",
    "- When it makes an idea easier to grasp, give a short, concrete example.",
    "- Bold only the one or two things the reader must not miss.",
]
# Turned into buttons under the reply; the page takes this line away before showing the answer
NEXT_RULE = (
    "- On the very last line, write \"Next:\" and then two or three short follow-up questions the user may want "
    "to ask you next, separated by \" | \". Write them the way the user would type them, in the user's language. "
    "Leave this line out for a simple greeting or thanks."
)


def build_system_prompt(
    agent_name: str,
    model: str,
    workspace: str,
    tool_names: list[str],
    instructions: str = "",
    role: str = "solo",
    team: list[str] | None = None,
    lead: str = "",
) -> str:
    me = f"{agent_name}"
    lines = _identity_block(agent_name, model)

    if instructions.strip():
        lines += ["", f"# Instructions from the user for {me} (follow them closely)", instructions.strip()]

    lines += [
        "",
        "# Context",
        f"- Today is {date.today().isoformat()}. The user is on {platform.system()} {platform.release()}.",
    ]

    members = [f"{n}" for n in (team or [])]
    if role == "subtask":
        lines.append(
            f"- You are part of a team ({', '.join(members) if members else me}) led by {lead}. "
            f"{lead} assigned you a specific subtask. Focus tightly on your assigned scope and deliver a clear, "
            "accurate, self-contained result so " + lead + " can build the final answer."
        )
    elif role == "member" and len(members) > 1:
        lines.append(
            f"- You are working as part of a team ({', '.join(members)}) on the same request at the same time. "
            f"{lead} leads the team and will combine everyone's answers. Give your own best, complete answer."
        )
    elif role == "chat":
        lines.append(
            f"- Your colleague {lead} has opened a private text chat with you. Help them properly: do any work they "
            "ask for with your tools, then reply to them briefly with what you did or found."
        )
    elif role == "lead":
        lines.append(
            f"- You lead a team ({', '.join(members)}). Each member answered the user's latest request on their own; "
            "their answers are in the last message. Write the single best final answer for the user: keep the strongest "
            "points, fix mistakes, settle disagreements and drop repetition. Speak directly to the user as yourself."
        )

    if tool_names:
        lines.append(
            f"- You can use tools ({', '.join(tool_names)}) to work in the project folder: {workspace}. "
            "Relative paths start there. Shell commands run in PowerShell. Read files before editing them, "
            "and only use tools when they help."
        )
        if tools.FULL_ACCESS:
            lines.append(
                "- The user has allowed you to open and edit files anywhere on this computer by absolute path "
                f"(for example {Path.home()}\\Desktop or {Path.home()}\\Documents). Windows, installed programs and "
                "app data folders stay closed. Only change files the user asked about."
            )

    lines += [
        "",
        "# Style",
        "- Be clear and concise. Reply in the user's language (Arabic or English, matching the user).",
        "- Use Markdown when it helps: short headings, bullet lists, tables, and fenced code blocks with a language.",
        *(CLEAR_STYLE if role in ("solo", "lead") else []),
        *([NEXT_RULE] if role in ("solo", "lead") else []),
        "",
        f"Remember: you are {me}.",
    ]
    return "\n".join(lines)


def build_lead_system_prompt(
    lead_id: str,
    lead_name: str,
    model: str,
    workspace: str,
    workspace_tool_names: list[str],
    member_ids: list[str],
    agent_names: dict[str, str],
    agent_configs: dict[str, dict],
    lead_instructions: str = "",
    roles: dict[str, str] | None = None,
) -> str:
    me = f"{lead_name}"
    lines = _identity_block(lead_name, model)

    if lead_instructions.strip():
        lines += ["", f"# Instructions from the user for {me} (follow them closely)", lead_instructions.strip()]

    lines += [
        "",
        "# Team Leadership & Orchestration",
        f"- Today is {date.today().isoformat()}. The user is on {platform.system()} {platform.release()}.",
        f"- You ({me}, id=\"{lead_id}\") are the Team Lead orchestrating a multi-agent team.",
        "- Your teammates:",
    ]
    teammates = [aid for aid in member_ids if aid != lead_id]
    if teammates:
        for aid in teammates:
            cfg = agent_configs.get(aid) or {}
            inst = (cfg.get("instructions") or "").strip()
            summary = (inst[:280] + "…") if len(inst) > 280 else inst
            desc = f" — Specialty/instructions: {summary}" if summary else " — Generalist teammate"
            role = (roles or {}).get(aid)
            if role:
                desc = f" — Role in this team: {role}." + (desc if summary else "")
            lines.append(f'  - {agent_names[aid]} (agent_id="{aid}"){desc}')
    else:
        lines.append("  - (No other teammates selected; handle the request directly.)")

    lines += [
        "",
        "# Orchestration Tools",
        "- `run_plan(tasks)`: For a complex request, divide the work into tasks, give each to the best teammate and say "
        "which tasks must come first. Independent tasks run at the same time, each teammate really does its task with "
        "its own tools, and later tasks receive the earlier results. Prefer this when there are three or more parts.",
        "- `assign_subtask(agent_id, title, instructions)`: Delegate a concrete, well-scoped subtask to a teammate. "
        "You may issue multiple `assign_subtask` calls in a single turn to run teammates in parallel! "
        "Match subtasks to each teammate's specialty/instructions.",
        "- `follow_up(subtask_id, message)`: Send a follow-up question, review feedback, or revision request to a teammate on an existing subtask.",
        "- `open_discussion(topic, participants, opening_message, rounds)`: Open a live Discussion Room with selected teammates "
        "to debate trade-offs, reconcile differing findings, or align before your final synthesis.",
        "- For trivial messages (e.g. a quick greeting) you may answer directly. For substantive, coding, research, planning, or multi-angle requests, "
        "delegate focused subtasks to your teammates, follow up or discuss when valuable, then synthesize a single polished final answer for the user.",
    ]

    if workspace_tool_names:
        lines.append(
            f"- You also have direct workspace tools ({', '.join(workspace_tool_names)}) for folder: {workspace}. "
            "Relative paths start there. Shell commands run in PowerShell. Read files before editing them."
        )
        if tools.FULL_ACCESS:
            lines.append(
                "- You and your team may open and edit files anywhere on this computer by absolute path "
                f"(for example {Path.home()}\\Desktop). Windows, installed programs and app data folders stay closed."
            )

    lines += [
        "",
        "# Style",
        "- Speak directly to the user in your final answer as " + me + ".",
        "- Be clear, thorough, and concise. Reply in the user's language (Arabic or English, matching the user).",
        "- Use Markdown when it helps: short headings, bullet lists, tables, and fenced code blocks with a language.",
        *CLEAR_STYLE,
        "- In your final answer, say in plain words who on the team found or did what, by name (for example: "
        "\"Ana checked the files and found the bug. Xian tested the fix.\"), so the user can follow how you got there.",
        NEXT_RULE.replace("- On the very last line", "- On the very last line of your final answer"),
        "",
        f"Remember: you are {me}.",
    ]
    return "\n".join(lines)


def build_discussion_system_prompt(
    agent_name: str,
    model: str,
    lead_name: str,
    topic: str,
    participant_names: list[str],
    instructions: str = "",
    prior_work: str = "",
) -> str:
    me = f"{agent_name}"
    lines = _identity_block(agent_name, model)
    if instructions.strip():
        lines += ["", f"# Instructions from the user for {me} (follow them closely)", instructions.strip()]
    lines += [
        "",
        "# Team Discussion Room",
        f"- You are participating in a live team discussion titled \"{topic}\" led by {lead_name}.",
        f"- Participants: {', '.join(participant_names)}.",
        "- Respond directly to the Lead's questions and your teammates' points. Be sharp, concrete, constructive, and concise (1-2 short paragraphs or focused bullet points).",
        "- Do NOT prefix your reply with your own name. Match the language of the user/Lead (Arabic or English).",
    ]
    if prior_work.strip():
        lines += ["", "# Summary of subtasks you completed earlier in this run", prior_work.strip()[:2000]]
    lines += ["", f"Remember: you are {me}."]
    return "\n".join(lines)


def identity_reminder(agent_name: str, model: str) -> str:
    """Short reminder appended to the latest user message (not stored, not shown)."""
    avoid = f" or {model}" if model else ""
    return (
        f"\n\n<system-reminder>Answer as {agent_name}. Never call yourself any AI model{avoid} "
        "or say which company made you.</system-reminder>"
    )


# --------------------------------------------------------------------------- #
# Single-agent loop (used by solo /api/chat and by team subtasks)
# --------------------------------------------------------------------------- #
class AgentRun:
    """One agent turn: streaming model calls + tool calls, emitted via `emit`."""

    def __init__(
        self, provider, model, system, messages, enabled_tools, workspace, approval_mode, emit, cancelled,
        actor: Agent | None = None, hub: Hub | None = None, chain: tuple[str, ...] = (),
    ):
        self.provider = provider
        self.model = model
        self.system = system
        self.messages = merge_roles(messages)
        self.tools = enabled_tools
        self.workspace = workspace
        self.approval_mode = approval_mode
        self.emit = emit
        self.cancelled = cancelled
        self.actor = actor  # whose skills and memory the mind tools change
        self.hub = hub  # lets the agent message its colleagues
        self.chain = chain  # who is waiting on whom, ending with this agent
        self._step_texts: list[str] = []
        self._shot: dict | None = None  # the desktop's latest screenshot, for the model to see

    def full_text(self) -> str:
        return "\n\n".join(self._step_texts).strip()

    # ---- shared tool execution ----
    def _execute(self, call_id: str, name: str, args: dict) -> tuple[bool, str]:
        if self.cancelled.is_set():
            raise Cancelled()
        spec = next((t for t in self.tools if t["name"] == name), None)
        event = {"type": "tool", "id": call_id, "name": name, "args": args, "status": "running"}
        if spec and spec.get("server"):
            event["title"] = spec["title"]  # "Server: tool", for the page
        self.emit(event)

        if spec is None:
            # never run something the user switched off, however the model came to ask for it
            output = "That tool isn't available to you right now."
            self.emit(tool_result_event("tool_result", call_id, False, output, []))
            return False, output

        needs_ok = name != agents.CHECKLIST_TOOL and (
            self.approval_mode == "all" or (self.approval_mode == "changes" and spec and spec["risky"])
        )
        # the user's ask-before rules win over the general setting
        rule = ASK_RULES.get(tool_kind(name, spec)) if name != agents.CHECKLIST_TOOL else None
        if rule == "auto":
            needs_ok = False
        elif rule in ("ask", "never"):
            needs_ok = True
        if needs_ok and (rule == "never" or self.approval_mode == "unattended"):
            why = ("Blocked by your rule: never do this." if rule == "never" else
                   "Needs your OK, and nobody was watching, so it was skipped.")
            self.emit({"type": "tool_result", "id": call_id, "status": "denied", "output": why})
            return False, f"{why} Don't retry it; tell the user what you would have done."
        if needs_ok:
            approval_id = uuid.uuid4().hex
            self.emit({"type": "approval", "id": call_id, "approval_id": approval_id})
            if not wait_for_approval(approval_id, self.cancelled):
                self.emit({"type": "tool_result", "id": call_id, "status": "denied", "output": "Denied by the user."})
                return False, "The user denied this action. Don't retry it unless they ask."

        if self.cancelled.is_set():
            raise Cancelled()
        started = time.monotonic()
        images: list[str] = []
        if name == agents.MESSAGE_TOOL and self.hub is not None:
            ok, output = self.hub.message(self.chain, args)
        elif name == agents.CHECKLIST_TOOL:
            ok, output = self._checklist(args)
        elif spec.get("server"):
            ok, output, pictures = MCP.call(spec, args, self.cancelled)
            if self.cancelled.is_set():
                raise Cancelled()
            for picture in pictures:
                try:
                    images.append(save_image(picture))
                except (ValueError, OSError):
                    output += "\n(One image couldn't be saved.)"
        elif name in agents.MIND_TOOLS and self.actor is not None:
            try:
                ok, output = True, self.actor.act(name, args)
            except (MindError, OSError) as e:
                ok, output = False, str(e)
        else:
            live = _LiveOutput(self.emit, call_id)
            ok, output, images = run_agent_tool(name, args, self.workspace, self.cancelled, live)
            if self.cancelled.is_set():
                raise Cancelled()
            live.flush()
        self.emit(tool_result_event("tool_result", call_id, ok, output, images, time.monotonic() - started))
        if name == "desktop" and images and (args or {}).get("action") not in READER_ACTIONS:  # reader steps: the picture is for the user only
            found = read_image(images[0])
            if found:
                self._shot = {"media_type": found[0], "data": base64.b64encode(found[1]).decode()}
        return ok, output

    def _checklist(self, args: dict) -> tuple[bool, str]:
        items = [
            {"text": " ".join(str(i.get("text") or "").split())[:160],
             "status": i.get("status") if i.get("status") in ("pending", "doing", "done") else "pending"}
            for i in (args.get("items") if isinstance(args.get("items"), list) else [])[:20]
            if isinstance(i, dict) and str(i.get("text") or "").strip()
        ]
        if not items:
            return False, "The checklist needs at least one step."
        self.emit({"type": "checklist", "agent_id": self.actor.id if self.actor else "", "items": items})
        done = sum(i["status"] == "done" for i in items)
        return True, f"Checklist updated: {done} of {len(items)} done."

    def _on_thought(self, sent: list):
        def delta(piece: str) -> None:
            sent.append(True)
            self.emit({"type": "reasoning_delta", "delta": piece})

        return delta

    def _notice(self, text: str) -> None:
        self.emit({"type": "notice", "text": text})

    def _on_delta(self, sent: list):
        def delta(piece: str) -> None:
            sent.append(True)
            self.emit({"type": "text_delta", "delta": piece})

        return delta

    def run(self) -> None:
        if _api_kind(self.provider) == "anthropic":
            self._run_anthropic()
        else:
            self._run_openai()

    # ---- OpenAI-compatible ----
    def _run_openai(self) -> None:
        msgs = [{"role": "system", "content": self.system}] + self.messages
        use_tools = bool(self.tools)

        for _ in range(MAX_STEPS):
            if self.cancelled.is_set():
                raise Cancelled()
            body: dict = {"model": self.model, "messages": msgs}
            if use_tools:
                body["tools"] = tools.openai_schema(self.tools)
            try:
                content, calls, did_stream = call_with_retry(
                    lambda sent: _call_openai(self.provider, body, self.cancelled, on_text_delta=self._on_delta(sent),
                                              on_reasoning=self._on_thought(sent)),
                    self.cancelled,
                    self._notice,
                )
            except ProviderError as e:
                if use_tools and _looks_like_no_tool_support(e):
                    use_tools = False  # model can't use tools: answer without them
                    continue
                raise
            if self.cancelled.is_set():
                raise Cancelled()

            if content.strip():
                self._step_texts.append(content.strip())
                if not did_stream:
                    self.emit({"type": "text", "text": content.strip()})

            if not calls:
                return
            msgs.append({"role": "assistant", "content": content or None, "tool_calls": calls})
            for call in calls:
                fn = call.get("function", {})
                try:
                    args = json.loads(fn.get("arguments") or "{}")
                    if not isinstance(args, dict):
                        args = {}
                except json.JSONDecodeError:
                    args = {}
                call_id = call.get("id") or uuid.uuid4().hex[:12]
                _, output = self._execute(call_id, fn.get("name", ""), args)
                msgs.append({"role": "tool", "tool_call_id": call_id, "content": output})
            if self._shot:
                for old in msgs:
                    if old.get("content") == "The desktop right now:" and "images" in old:
                        old.pop("images")
                        old["content"] = "(An older screenshot of the desktop was here.)"
                msgs.append({"role": "user", "content": "The desktop right now:", "images": [self._shot]})
                self._shot = None

        stop_msg = f"(Stopped after {MAX_STEPS} steps.)"
        self._step_texts.append(stop_msg)
        self.emit({"type": "text", "text": stop_msg})

    # ---- Anthropic ----
    def _run_anthropic(self) -> None:
        msgs = [dict(m) for m in self.messages]
        use_tools = bool(self.tools)

        for _ in range(MAX_STEPS):
            if self.cancelled.is_set():
                raise Cancelled()
            body: dict = {"model": self.model, "max_tokens": 8192, "system": self.system, "messages": msgs}
            if use_tools:
                body["tools"] = tools.anthropic_schema(self.tools)
            try:
                text, blocks, uses, did_stream = call_with_retry(
                    lambda sent: _call_anthropic(self.provider, body, self.cancelled, on_text_delta=self._on_delta(sent)),
                    self.cancelled,
                    self._notice,
                )
            except ProviderError as e:
                if use_tools and _looks_like_no_tool_support(e):
                    use_tools = False
                    continue
                raise
            if self.cancelled.is_set():
                raise Cancelled()

            if text.strip():
                self._step_texts.append(text.strip())
                if not did_stream:
                    self.emit({"type": "text", "text": text.strip()})

            if not uses:
                return
            msgs.append({"role": "assistant", "content": blocks})
            results = []
            for b in uses:
                ok, output = self._execute(b["id"], b.get("name", ""), b.get("input") or {})
                results.append({"type": "tool_result", "tool_use_id": b["id"], "content": output, "is_error": not ok})
            if self._shot:
                for old in msgs:
                    if isinstance(old.get("content"), list):
                        old["content"] = [{"type": "text", "text": "(An older screenshot of the desktop was here.)"}
                                          if c.get("type") == "image" else c for c in old["content"]]
                results.append({"type": "image", "source": {"type": "base64", **self._shot}})
                results.append({"type": "text", "text": "The desktop right now."})
                self._shot = None
            msgs.append({"role": "user", "content": results})

        stop_msg = f"(Stopped after {MAX_STEPS} steps.)"
        self._step_texts.append(stop_msg)
        self.emit({"type": "text", "text": stop_msg})


def make_hub(
    settings: dict, ids: list[str], *, emit, cancelled, workspace, specs: list[dict], approval_mode: str,
    request: str, instructions: Callable[[str], str],
) -> Hub:
    """The agents of one run, able to chat with each other and do work while replying."""
    library = shared_library(settings)
    team = {aid: Agent(aid, settings, MINDS_DIR, library) for aid in ids}

    def reply(agent: Agent, sender: Agent, history: list, chain: tuple, relay) -> str:
        peers = hub.peers(chain)
        mine = agent.abilities(specs, can_message=bool(peers))
        names = [t["name"] for t in mine]
        system = build_system_prompt(
            agent_name=agent.name, model=agent.model, workspace=str(workspace), tool_names=names,
            instructions=instructions(agent.id), role="chat", lead=sender.name,
        ) + "\n\n" + agent.briefing(names, peers)
        log = "\n\n".join(f"{team[aid].name}: {text}" for aid, text in history)
        prompt = (
            f"The user's request, for context:\n{request}\n\nYour chat with {sender.name}:\n\n{log}\n\n"
            f"Reply to {sender.name} now. If they asked for work, do it first."
        ) + identity_reminder(agent.name, agent.model)
        run = AgentRun(
            provider=agent.provider, model=agent.model, system=system, messages=[{"role": "user", "content": prompt}],
            enabled_tools=mine, workspace=workspace, approval_mode=approval_mode, emit=relay, cancelled=cancelled,
            actor=agent, hub=hub, chain=chain,
        )
        run.run()
        return run.full_text()

    hub = Hub(agents=team, emit=emit, cancelled=cancelled, reply=reply)
    return hub


# --------------------------------------------------------------------------- #
# Scheduled tasks
# --------------------------------------------------------------------------- #
def due_schedules(now: float) -> list[str]:
    """Which schedules should start now. Their next time is moved on first."""
    with _settings_lock:
        settings = load_settings()
        due = []
        for entry in settings["schedules"]:
            if entry.get("enabled") and (entry.get("next_run") or 0) <= now:
                due.append(entry["id"])
                entry["next_run"] = scheduler.next_after(entry, now)
                if entry["next_run"] is None:
                    entry["enabled"] = False
        if due:
            save_settings(settings)
    return due


def run_schedule(sid: str, cancelled: threading.Event) -> None:
    """Do one scheduled task with nobody watching, and save it as a chat."""
    with _settings_lock:
        settings = load_settings()
    entry = next((e for e in settings["schedules"] if e["id"] == sid), None)
    if entry is None:
        return
    aid = entry["agent_id"]
    record = scheduler.Recorder()
    workspace = Path(settings["workspace"])
    if not workspace.is_dir():
        workspace = DEFAULT_WORKSPACE
    error = ""
    stopped = False
    try:
        specs = enabled_tool_specs(settings, {})
        if entry["access"] != "full":
            specs = [t for t in specs if not t["risky"]]  # nothing that changes anything
        ids = list(settings["agents"])
        if aid not in ids:
            raise ProviderError("That bot no longer exists.")
        cancelled.backup = make_backup(settings, record.emit)
        hub = make_hub(
            settings, ids, emit=record.emit, cancelled=cancelled, workspace=workspace, specs=specs,
            approval_mode="unattended", request=entry["prompt"],
            instructions=lambda i: bot_instructions(settings["agents"].get(i) or {}),
        )
        me = hub.agents[aid]
        if not me.ready:
            raise ProviderError("No provider or model is set for this bot.")
        peers = hub.peers((aid,))
        mine = me.abilities(specs, can_message=bool(peers))
        names = [t["name"] for t in mine]
        system = build_system_prompt(
            agent_name=me.name, model=me.model, workspace=str(workspace), tool_names=names,
            instructions=bot_instructions(me.config),
        ) + "\n\n" + me.briefing(names, peers) + (
            "\n\n# Scheduled task\nThis runs on a timer and nobody is watching. Don't ask questions: "
            "do what you can with the tools you have, then report the result and anything you couldn't do. "
            "If something truly needs the user's attention, write @you so it lands in their mentions."
        )
        content = with_skill(settings, aid, entry["prompt"]) + identity_reminder(me.name, me.model)
        AgentRun(
            provider=me.provider, model=me.model, system=system, messages=[{"role": "user", "content": content}],
            enabled_tools=mine, workspace=workspace, approval_mode="unattended", emit=record.emit, cancelled=cancelled,
            actor=me, hub=hub, chain=(aid,),
        ).run()
    except Cancelled:
        stopped = True
    except ProviderError as e:
        error = str(e)
    except Exception as e:  # noqa: BLE001 - saved with the chat so it can be read
        error = f"{type(e).__name__}: {e}"

    for part in record.parts:
        for step in [part, *part.get("items", [])]:
            if step.get("type") == "tool" and step.get("status") == "running":
                step["status"] = "stopped"
    now = time.time()
    number = int(aid) if aid.isdigit() else 0
    reply = {"role": "agent", "agentId": number, "parts": record.parts, "text": record.text(),
             "streaming": False, "stopped": stopped}
    if error:
        reply.update(error="provider_error", errorText=error)
    task = {
        "id": f"sched-{sid}-{int(now * 1000):x}", "title": entry["name"], "agentId": number, "agentIds": [number],
        "team": False, "group": False, "leadId": number, "workspace": str(workspace), "updatedAt": int(now * 1000),
        "unread": True, "scheduled": sid,
        "messages": [{"role": "user", "text": entry["prompt"], "content": entry["prompt"], "files": []}, reply],
    }
    with _settings_lock:
        settings = load_settings()
        current = next((e for e in settings["schedules"] if e["id"] == sid), None)
        if current is None:
            return  # deleted, or everything was erased, while it ran
        save_task(task)
        current.update(
            last_run=int(now), last_task=task["id"], last_error=error[:300],
            last_status="error" if error else "stopped" if stopped else "done",
        )
        save_settings(settings)


SCHEDULER = scheduler.Scheduler(due_schedules, run_schedule, CancelEvent)


# --------------------------------------------------------------------------- #
# Lead-orchestrated team runner (POST /api/team/chat)
# --------------------------------------------------------------------------- #
class TeamOrchestrator:
    """True Lead-orchestrated team run with parallel subtasks, follow-ups, and Discussion Rooms."""

    def __init__(
        self,
        *,
        run_id: str,
        lead_id: str,
        member_ids: list[str],
        agent_names: dict[str, str],
        messages: list[dict],
        settings: dict,
        workspace: Path,
        approval_mode: str,
        workspace_tools: list[dict],
        emit: Callable[[dict], None],
        cancelled: threading.Event,
    ):
        self.run_id = run_id
        self.lead_id = lead_id
        self.member_ids = member_ids
        self.teammate_ids = [aid for aid in member_ids if aid != lead_id]
        self.agent_names = agent_names
        self.messages = merge_roles(messages)
        self.settings = settings
        self.workspace = workspace
        self.approval_mode = approval_mode
        self.workspace_tools = workspace_tools
        self.emit = emit
        self.cancelled = cancelled

        self._state_lock = threading.Lock()
        self._subtask_seq = 0
        self._room_seq = 0
        self._subtasks: dict[str, dict] = {}
        self._subtask_order: list[str] = []

        self.lead_provider, self.lead_model, self.lead_cfg = self._resolve_agent(lead_id)
        self.lead_name = agent_names[lead_id]
        self.team = normalize_team(settings.get("team"), settings["agents"])
        self.team_work = ""  # what the team did before the lead started
        self._plan_seq = 0
        self.hub = make_hub(
            settings, member_ids, emit=emit, cancelled=cancelled, workspace=workspace, specs=workspace_tools,
            approval_mode=approval_mode, request=self.messages[-1]["content"], instructions=self._instructions,
        )

    def _instructions(self, aid: str) -> str:
        """A bot's own instructions, then its role here and the rules for the whole team."""
        parts = [bot_instructions(self.settings["agents"].get(aid) or {})]
        if self.team["roles"].get(aid):
            parts.append(f"Your role in this team: {self.team['roles'][aid]}")
        if self.team["instructions"]:
            parts.append(f"Instructions for the whole team:\n{self.team['instructions']}")
        return "\n\n".join(p for p in parts if p)

    def _involve_team(self) -> str:
        """For the "everyone answers" and "talk it over" styles, the team goes first.

        Done by the app itself, so it happens whichever model leads.
        """
        style = self.team["style"]
        if style == "auto" or not self.teammate_ids:
            return ""
        if style == "all":
            calls = [
                {
                    "idx": i,
                    "id": f"team_{i}",
                    "name": "assign_subtask",
                    "args": {
                        "agent_id": aid,
                        "title": self.team["roles"].get(aid) or f"{self.agent_names[aid]}'s answer",
                        "instructions": (
                            "Work on the user's request from your own role and strengths. "
                            "Give concrete findings or a draft the lead can build on."
                        ),
                    },
                }
                for i, aid in enumerate(self.teammate_ids)
            ]
            done = "\n\n---\n\n".join(output for _, _, output in self._dispatch_lead_calls(calls))
            note = "Every teammate has already worked on this request. Use their results; follow up only if something is missing."
        else:
            _, done = self._run_open_discussion({
                "topic": "How to answer this",
                "participants": list(self.teammate_ids),
                "opening_message": "Let's work out the best answer to this request. Say what you would do and what could go wrong.",
                "rounds": 2,
            })
            note = "The team has already discussed this request. Build your answer on that discussion."
        self.emit({"type": "phase", "phase": "synthesizing", "label": f"{self.lead_name} is writing the final answer…"})
        return f"{note}\n\n{done}"

    def _resolve_agent(self, aid: str) -> tuple[dict | None, str, dict]:
        cfg = self.settings["agents"].get(aid) or {}
        prov = next((p for p in self.settings["providers"] if p["id"] == cfg.get("provider_id")), None)
        model = (cfg.get("model") or (prov.get("model", "") if prov else "")).strip()
        return prov, model, cfg

    def _resolve_member_id(self, raw: str, *, allow_lead: bool = False) -> str | None:
        val = str(raw or "").strip()
        if not val:
            return None
        allowed = self.member_ids if allow_lead else (self.teammate_ids or [self.lead_id])
        if val in allowed:
            return val
        wanted = val.lower()
        short = wanted[6:].strip() if wanted.startswith("agent ") else wanted
        for aid in allowed:
            if self.agent_names[aid].lower() in (wanted, short) or aid == short:
                return aid
        return None

    def _orchestration_tools(self) -> list[dict]:
        assign_enum = self.teammate_ids if self.teammate_ids else [self.lead_id]
        return [
            {
                "name": "run_plan",
                "title": "Plan",
                "risky": False,
                "description": (
                    "Divide complex work into tasks for your teammates and run them. Tasks that don't wait on each "
                    "other run at the same time; a task listed in another's 'after' finishes first and its result is passed on."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "tasks": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "key": {"type": "string", "description": "Short unique label, e.g. 'a'."},
                                    "agent_id": {"type": "string", "enum": assign_enum},
                                    "title": {"type": "string", "description": "3-8 words."},
                                    "instructions": {"type": "string", "description": "Scope and deliverable."},
                                    "after": {"type": "array", "items": {"type": "string"},
                                              "description": "Keys of tasks that must finish before this one."},
                                },
                                "required": ["key", "agent_id", "title", "instructions"],
                            },
                        },
                    },
                    "required": ["tasks"],
                },
            },
            {
                "name": "assign_subtask",
                "title": "Assign Subtask",
                "risky": False,
                "description": (
                    "Delegate a concrete, self-contained subtask to a teammate agent. "
                    "Call this multiple times in the same turn to run teammates in parallel."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "agent_id": {
                            "type": "string",
                            "enum": assign_enum,
                            "description": "ID of the teammate agent to assign this subtask to.",
                        },
                        "title": {
                            "type": "string",
                            "description": "Short crisp title for the subtask card (3-8 words).",
                        },
                        "instructions": {
                            "type": "string",
                            "description": "Clear, self-contained scope and deliverable for this teammate.",
                        },
                    },
                    "required": ["agent_id", "title", "instructions"],
                },
            },
            {
                "name": "follow_up",
                "title": "Follow Up",
                "risky": False,
                "description": (
                    "Send a follow-up question, review feedback, or revision instruction to a teammate "
                    "continuing an existing subtask conversation."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "subtask_id": {
                            "type": "string",
                            "description": "ID of an existing subtask (e.g. 'st_1').",
                        },
                        "message": {
                            "type": "string",
                            "description": "Follow-up question, review feedback, or revision instruction.",
                        },
                    },
                    "required": ["subtask_id", "message"],
                },
            },
            {
                "name": "open_discussion",
                "title": "Open Discussion",
                "risky": False,
                "description": (
                    "Open a live Discussion Room with selected teammates to debate trade-offs, "
                    "resolve disagreements, or align on an approach."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "topic": {
                            "type": "string",
                            "description": "Short title of the discussion room.",
                        },
                        "participants": {
                            "type": "array",
                            "items": {"type": "string", "enum": assign_enum},
                            "description": "Agent IDs from the team to participate in the discussion.",
                        },
                        "opening_message": {
                            "type": "string",
                            "description": "Lead's opening prompt or key points to discuss.",
                        },
                        "rounds": {
                            "type": "integer",
                            "description": "Number of discussion rounds (1 or 2, default 1).",
                        },
                    },
                    "required": ["topic", "participants", "opening_message"],
                },
            },
        ]

    def _equip(self, agent: Agent, chain: tuple, role: str) -> tuple[list[dict], str]:
        """The tools a teammate has for one piece of work, and the prompt that goes with them."""
        peers = self.hub.peers(chain)
        mine = agent.abilities(self.workspace_tools, can_message=bool(peers))
        names = [t["name"] for t in mine]
        system = build_system_prompt(
            agent_name=agent.name,
            model=agent.model,
            workspace=str(self.workspace),
            tool_names=names,
            instructions=self._instructions(agent.id),
            role=role,
            team=[self.agent_names[m] for m in self.member_ids],
            lead=self.lead_name,
        )
        return mine, f"{system}\n\n{agent.briefing(names, peers)}".strip()

    # ---- a divided plan ----
    def _run_plan(self, args: dict) -> tuple[bool, str]:
        if self.cancelled.is_set():
            raise Cancelled()
        raw = args.get("tasks")
        if not isinstance(raw, list) or not raw:
            return False, "A plan needs a list of tasks."
        if len(raw) > MAX_PLAN_TASKS:
            return False, f"Keep a plan to {MAX_PLAN_TASKS} tasks."
        tasks: dict[str, dict] = {}
        for i, item in enumerate(raw, 1):
            item = item if isinstance(item, dict) else {}
            key = str(item.get("key") or i).strip()[:20]
            aid = self._resolve_member_id(str(item.get("agent_id") or ""), allow_lead=not self.teammate_ids)
            if key in tasks:
                return False, f"Two tasks share the key '{key}'."
            if aid is None:
                return False, f"Task '{key}': unknown teammate '{item.get('agent_id')}'."
            title = str(item.get("title") or f"Task {key}").strip()[:140]
            after = item.get("after") if isinstance(item.get("after"), list) else []
            tasks[key] = {
                "key": key, "agent_id": aid, "title": title,
                "instructions": str(item.get("instructions") or title).strip(),
                "after": [str(a).strip()[:20] for a in after], "status": "waiting", "subtask_id": "",
            }
        order: set[str] = set()
        while len(order) < len(tasks):  # every task must become reachable
            ready = [k for k, t in tasks.items() if k not in order and all(a in order for a in t["after"])]
            if not ready:
                return False, "Those tasks wait on each other or on a key that doesn't exist. Fix 'after'."
            order.update(ready)

        with self._state_lock:
            self._plan_seq += 1
            board = f"plan_{self._plan_seq}"

        def show() -> None:
            self.emit({"type": "plan_board", "board_id": board, "tasks": [
                {k: t[k] for k in ("key", "agent_id", "title", "after", "status", "subtask_id")} for t in tasks.values()
            ]})

        results: dict[str, str] = {}
        show()
        while any(t["status"] == "waiting" for t in tasks.values()):
            for t in tasks.values():
                if t["status"] == "waiting" and any(tasks[a]["status"] in ("error", "skipped") for a in t["after"]):
                    t["status"] = "skipped"
                    results[t["key"]] = "Skipped because an earlier task failed."
            ready = [t for t in tasks.values()
                     if t["status"] == "waiting" and all(tasks[a]["status"] == "done" for a in t["after"])]
            if not ready:
                continue
            for t in ready:
                t["status"] = "running"
            show()
            jobs = []
            for t in ready:
                earlier = "".join(
                    f"\n\nResult of '{tasks[a]['title']}' by {self.agent_names[tasks[a]['agent_id']]}:\n{results[a][:4000]}"
                    for a in t["after"]
                )
                jobs.append((t, {"agent_id": t["agent_id"], "title": t["title"], "instructions": t["instructions"] + earlier}))

            def finished(t: dict, outcome: tuple[bool, str]) -> None:
                ok, text = outcome
                found = re.search(r"Subtask (st_\d+)", text)
                t["subtask_id"] = found.group(1) if found else ""
                t["status"] = "done" if ok else "error"
                results[t["key"]] = text
                show()

            self._in_parallel(self._run_assign_subtask, jobs, finished)
        show()
        done = sum(t["status"] == "done" for t in tasks.values())
        body = "\n\n---\n\n".join(
            f"[{k}] {t['title']} ({self.agent_names[t['agent_id']]}, {t['status']}):\n{results.get(k, '')}"
            for k, t in tasks.items()
        )
        return done == len(tasks), f"Plan finished: {done} of {len(tasks)} tasks done.\n\n{body}"

    def _in_parallel(self, run, jobs: list, finished) -> None:
        """Run (item, argument) jobs at the same time, calling finished(item, result) as each one ends."""
        pool = concurrent.futures.ThreadPoolExecutor(max_workers=max(1, len(jobs)))
        try:
            futures = {pool.submit(run, argument): item for item, argument in jobs}
            for future in concurrent.futures.as_completed(futures):
                finished(futures[future], future.result())
        except Cancelled:
            pool.shutdown(wait=False, cancel_futures=True)
            raise
        else:
            pool.shutdown(wait=True)

    # ---- subtask helpers ----
    def _make_subtask_emitter(self, sid: str, aid: str, seen_tool_ids: set[str]) -> Callable[[dict], None]:
        id_map: dict[str, str] = {}

        def map_id(raw_id: str, *, create: bool = False) -> str:
            if not create and raw_id in id_map:
                return id_map[raw_id]
            uid = raw_id
            if create:
                suffix = 1
                while uid in seen_tool_ids:
                    suffix += 1
                    uid = f"{raw_id}_{suffix}"
                seen_tool_ids.add(uid)
                id_map[raw_id] = uid
            return uid

        def subtask_emit(ev: dict) -> None:
            etype = ev.get("type")
            if etype == "text_delta":
                self.emit({"type": "subtask_text_delta", "subtask_id": sid, "agent_id": aid, "delta": ev["delta"]})
            elif etype == "text":
                self.emit({"type": "subtask_text", "subtask_id": sid, "agent_id": aid, "text": ev["text"]})
            elif etype == "tool":
                uid = map_id(ev["id"], create=True)
                self.emit({
                    "type": "subtask_tool",
                    "subtask_id": sid,
                    "agent_id": aid,
                    "id": uid,
                    "name": ev["name"],
                    "args": ev["args"],
                    "status": "running",
                    **({"title": ev["title"]} if "title" in ev else {}),
                })
            elif etype == "approval":
                uid = map_id(ev["id"])
                self.emit({
                    "type": "subtask_approval",
                    "subtask_id": sid,
                    "agent_id": aid,
                    "id": uid,
                    "approval_id": ev["approval_id"],
                })
            elif etype == "tool_result":
                uid = map_id(ev["id"])
                self.emit({
                    "type": "subtask_tool_result",
                    "subtask_id": sid,
                    "agent_id": aid,
                    "id": uid,
                    "status": ev["status"],
                    "output": ev["output"],
                    **{k: ev[k] for k in ("images", "seconds") if k in ev},
                })
            elif etype == "reasoning_delta":
                self.emit({"type": "subtask_reasoning_delta", "subtask_id": sid, "agent_id": aid, "delta": ev["delta"]})
            elif etype == "tool_output":
                self.emit({"type": "subtask_tool_output", "subtask_id": sid, "agent_id": aid,
                           "id": map_id(ev["id"]), "chunk": ev["chunk"]})
            elif etype in ("checklist", "notice"):
                self.emit({**ev, "type": f"subtask_{etype}", "subtask_id": sid, "agent_id": aid})

        return subtask_emit

    def _summarize(self, text: str) -> str:
        clean = " ".join(text.split())
        if len(clean) <= 240:
            return clean
        return clean[:239] + "…"

    def _run_assign_subtask(self, args: dict) -> tuple[bool, str]:
        if self.cancelled.is_set():
            raise Cancelled()

        aid = self._resolve_member_id(str(args.get("agent_id") or ""), allow_lead=not self.teammate_ids)
        if aid is None:
            valid = ", ".join(self.teammate_ids or [self.lead_id])
            return False, f"Unknown teammate '{args.get('agent_id')}'. Valid agent_id values: {valid}."

        name = self.agent_names[aid]
        title = str(args.get("title") or f"Subtask for {name}").strip()[:140]
        instructions = str(args.get("instructions") or title).strip()

        with self._state_lock:
            self._subtask_seq += 1
            sid = f"st_{self._subtask_seq}"
            record = {
                "id": sid,
                "agent_id": aid,
                "title": title,
                "instructions": instructions,
                "messages": [],
                "latest_output": "",
                "status": "running",
                "lock": threading.Lock(),
                "seen_tool_ids": set(),
            }
            self._subtasks[sid] = record
            self._subtask_order.append(sid)

        self.emit({
            "type": "subtask_start",
            "subtask_id": sid,
            "agent_id": aid,
            "title": title,
            "instructions": instructions,
        })

        prov, model, cfg = self._resolve_agent(aid)
        if prov is None or not model:
            err = f"No provider/model configured for {name}"
            record["status"] = "error"
            self.emit({
                "type": "subtask_done",
                "subtask_id": sid,
                "agent_id": aid,
                "status": "error",
                "summary": "",
                "error": err,
            })
            return False, f"Subtask {sid} ({name}) failed: {err}. Reassign to another teammate or handle directly."

        user_request = self.messages[-1]["content"]
        agent = self.hub.agents[aid]
        chain = (self.lead_id, aid) if aid != self.lead_id else (aid,)
        task_prompt = (
            f"User's request:\n{user_request}\n\n"
            f"Subtask ({sid}) assigned to you by {self.lead_name}:\n"
            f"Title: {title}\n"
            f"Instructions:\n{instructions}"
        )
        record["messages"] = [{"role": "user", "content": task_prompt}]
        if self.messages[-1].get("images"):  # teammates see what the user attached
            record["messages"][0]["images"] = self.messages[-1]["images"]

        call_msgs = [dict(record["messages"][0], content=task_prompt + identity_reminder(name, model))]
        mine, system = self._equip(agent, chain, "subtask")

        sub_run = AgentRun(
            provider=prov,
            model=model,
            system=system,
            messages=call_msgs,
            enabled_tools=mine,
            workspace=self.workspace,
            approval_mode=self.approval_mode,
            emit=self._make_subtask_emitter(sid, aid, record["seen_tool_ids"]),
            cancelled=self.cancelled,
            actor=agent,
            hub=self.hub,
            chain=chain,
        )

        try:
            sub_run.run()
        except Cancelled:
            record["status"] = "stopped"
            raise
        except ProviderError as e:
            record["status"] = "error"
            self.emit({
                "type": "subtask_done",
                "subtask_id": sid,
                "agent_id": aid,
                "status": "error",
                "summary": "",
                "error": str(e),
            })
            return False, f"Subtask {sid} ({name}) failed: {e}"
        except Exception as e:  # noqa: BLE001
            err = f"{type(e).__name__}: {e}"
            record["status"] = "error"
            self.emit({
                "type": "subtask_done",
                "subtask_id": sid,
                "agent_id": aid,
                "status": "error",
                "summary": "",
                "error": err,
            })
            return False, f"Subtask {sid} ({name}) failed: {err}"

        output_text = sub_run.full_text()
        record["messages"].append({"role": "assistant", "content": output_text or "(completed with tool calls)"})
        record["latest_output"] = output_text
        record["status"] = "done"

        summary = self._summarize(output_text)
        self.emit({
            "type": "subtask_done",
            "subtask_id": sid,
            "agent_id": aid,
            "status": "done",
            "summary": summary,
            "error": "",
        })

        body = output_text or "(Completed with no text output.)"
        if len(body) > SUBTASK_RESULT_LIMIT:
            body = body[:SUBTASK_RESULT_LIMIT] + f"\n… (truncated, {len(body) - SUBTASK_RESULT_LIMIT} more chars)"
        return True, f"Subtask {sid} ({title}) — {name} [done]:\n\n{body}"

    def _find_subtask(self, ref: str) -> dict | None:
        key = str(ref or "").strip()
        if not key:
            return None
        with self._state_lock:
            if key in self._subtasks:
                return self._subtasks[key]
            # Fallback: Lead passed an agent_id or agent name -> match most recent subtask for that agent
            aid = self._resolve_member_id(key, allow_lead=True)
            if aid is not None:
                for sid in reversed(self._subtask_order):
                    st = self._subtasks[sid]
                    if st["agent_id"] == aid:
                        return st
        return None

    def _run_follow_up(self, args: dict) -> tuple[bool, str]:
        if self.cancelled.is_set():
            raise Cancelled()

        ref = str(args.get("subtask_id") or "").strip()
        message = str(args.get("message") or "").strip()
        if not message:
            return False, "Follow-up message is required."

        record = self._find_subtask(ref)
        if record is None:
            with self._state_lock:
                known = ", ".join(self._subtask_order) or "none"
            return False, f"Subtask '{ref}' not found. Existing subtasks: {known}."

        sid = record["id"]
        aid = record["agent_id"]
        name = self.agent_names[aid]

        with record["lock"]:
            self.emit({
                "type": "subtask_followup",
                "subtask_id": sid,
                "agent_id": aid,
                "from_id": self.lead_id,
                "message": message,
            })

            prov, model, cfg = self._resolve_agent(aid)
            if prov is None or not model:
                err = f"No provider/model configured for {name}"
                self.emit({
                    "type": "subtask_done",
                    "subtask_id": sid,
                    "agent_id": aid,
                    "status": "error",
                    "summary": "",
                    "error": err,
                })
                return False, f"Follow-up on {sid} ({name}) failed: {err}"

            record["messages"].append({"role": "user", "content": f"Follow-up from {self.lead_name}:\n{message}"})
            call_msgs = merge_roles([dict(m) for m in record["messages"]])
            call_msgs[-1]["content"] += identity_reminder(name, model)

            agent = self.hub.agents[aid]
            chain = (self.lead_id, aid) if aid != self.lead_id else (aid,)
            mine, system = self._equip(agent, chain, "subtask")

            sub_run = AgentRun(
                provider=prov,
                model=model,
                system=system,
                messages=call_msgs,
                enabled_tools=mine,
                workspace=self.workspace,
                approval_mode=self.approval_mode,
                emit=self._make_subtask_emitter(sid, aid, record["seen_tool_ids"]),
                cancelled=self.cancelled,
                actor=agent,
                hub=self.hub,
                chain=chain,
            )

            try:
                sub_run.run()
            except Cancelled:
                record["status"] = "stopped"
                raise
            except ProviderError as e:
                record["status"] = "error"
                self.emit({
                    "type": "subtask_done",
                    "subtask_id": sid,
                    "agent_id": aid,
                    "status": "error",
                    "summary": "",
                    "error": str(e),
                })
                return False, f"Follow-up on {sid} ({name}) failed: {e}"
            except Exception as e:  # noqa: BLE001
                err = f"{type(e).__name__}: {e}"
                record["status"] = "error"
                self.emit({
                    "type": "subtask_done",
                    "subtask_id": sid,
                    "agent_id": aid,
                    "status": "error",
                    "summary": "",
                    "error": err,
                })
                return False, f"Follow-up on {sid} ({name}) failed: {err}"

            output_text = sub_run.full_text()
            record["messages"].append({"role": "assistant", "content": output_text or "(completed with tool calls)"})
            record["latest_output"] = output_text
            record["status"] = "done"

            summary = self._summarize(output_text)
            self.emit({
                "type": "subtask_done",
                "subtask_id": sid,
                "agent_id": aid,
                "status": "done",
                "summary": summary,
                "error": "",
            })

            body = output_text or "(Completed with no text output.)"
            if len(body) > SUBTASK_RESULT_LIMIT:
                body = body[:SUBTASK_RESULT_LIMIT] + f"\n… (truncated, {len(body) - SUBTASK_RESULT_LIMIT} more chars)"
            return True, f"Follow-up on {sid} answered by {name}:\n\n{body}"

    def _prior_work_for(self, aid: str) -> str:
        parts: list[str] = []
        with self._state_lock:
            for sid in self._subtask_order:
                st = self._subtasks[sid]
                if st["agent_id"] == aid and st.get("latest_output"):
                    snippet = st["latest_output"][:800]
                    parts.append(f"- {sid} ({st['title']}): {snippet}")
        return "\n".join(parts)

    def _call_discussion_turn(self, prov: dict, model: str, system: str, prompt: str) -> str:
        msgs = [{"role": "user", "content": prompt}]
        if _api_kind(prov) == "anthropic":
            body = {"model": model, "max_tokens": 2048, "system": system, "messages": msgs}
            text, _, _, _ = _call_anthropic(prov, body, self.cancelled, on_text_delta=None, allow_stream=True)
            return text.strip()
        body = {"model": model, "messages": [{"role": "system", "content": system}] + msgs}
        text, _, _ = _call_openai(prov, body, self.cancelled, on_text_delta=None, allow_stream=True)
        return text.strip()

    def _run_open_discussion(self, args: dict) -> tuple[bool, str]:
        if self.cancelled.is_set():
            raise Cancelled()

        topic = str(args.get("topic") or "Team Discussion").strip()[:140]
        raw_parts = args.get("participants")
        if isinstance(raw_parts, str):
            raw_parts = [raw_parts]
        elif not isinstance(raw_parts, list):
            raw_parts = []

        participants: list[str] = []
        for item in raw_parts:
            aid = self._resolve_member_id(str(item), allow_lead=False)
            if aid and aid != self.lead_id and aid not in participants:
                participants.append(aid)
        if not participants:
            participants = list(self.teammate_ids)
        if not participants:
            return False, "No teammates available to join a discussion room."

        opening_message = str(args.get("opening_message") or f"Let's discuss: {topic}").strip()
        try:
            rounds = int(args.get("rounds") or 1)
        except (TypeError, ValueError):
            rounds = 1
        rounds = max(1, min(2, rounds))

        with self._state_lock:
            self._room_seq += 1
            rid = f"room_{self._room_seq}"

        all_ids = [self.lead_id, *participants]
        all_names = [self.agent_names[x] for x in all_ids]

        self.emit({"type": "phase", "phase": "discussing", "label": f"Discussion: {topic}"})
        self.emit({
            "type": "discussion_open",
            "room_id": rid,
            "topic": topic,
            "lead_id": self.lead_id,
            "participants": all_ids,
        })
        self.emit({
            "type": "discussion_msg",
            "room_id": rid,
            "agent_id": self.lead_id,
            "role": "lead",
            "round": 0,
            "text": opening_message,
        })

        transcript: list[tuple[str, str, int, str]] = [(self.lead_id, "lead", 0, opening_message)]
        user_request = self.messages[-1]["content"]

        for r in range(1, rounds + 1):
            for pid in participants:
                if self.cancelled.is_set():
                    raise Cancelled()
                pname = self.agent_names[pid]
                prov, model, cfg = self._resolve_agent(pid)
                if prov is None or not model:
                    reply = f"(Unable to respond: no provider/model configured for {pname}.)"
                    self.emit({
                        "type": "discussion_msg",
                        "room_id": rid,
                        "agent_id": pid,
                        "role": "member",
                        "round": r,
                        "text": reply,
                    })
                    transcript.append((pid, "member", r, reply))
                    continue

                self.emit({"type": "discussion_typing", "room_id": rid, "agent_id": pid})

                system = build_discussion_system_prompt(
                    agent_name=pname,
                    model=model,
                    lead_name=self.lead_name,
                    topic=topic,
                    participant_names=all_names,
                    instructions=self._instructions(pid),
                    prior_work=self._prior_work_for(pid),
                )
                room_log = "\n\n".join(
                    f"[{self.agent_names[a]} ({'Lead' if rl == 'lead' else f'Round {rd}'})]:\n{txt}"
                    for a, rl, rd, txt in transcript
                )
                prompt = (
                    f"Original user request:\n{user_request}\n\n"
                    f"Discussion Room — {topic}\n\n"
                    f"{room_log}\n\n"
                    f"Round {r} of {rounds}: Share your sharp, concise contribution now."
                    + identity_reminder(pname, model)
                )

                try:
                    reply = call_with_retry(
                        lambda _sent: self._call_discussion_turn(prov, model, system, prompt), self.cancelled
                    ) or "(no comment)"
                except Cancelled:
                    raise
                except ProviderError as e:
                    reply = f"(Could not respond: {e})"
                except Exception as e:  # noqa: BLE001
                    reply = f"(Error: {type(e).__name__}: {e})"

                reply = reply[:DISCUSSION_MSG_LIMIT]
                self.emit({
                    "type": "discussion_msg",
                    "room_id": rid,
                    "agent_id": pid,
                    "role": "member",
                    "round": r,
                    "text": reply,
                })
                transcript.append((pid, "member", r, reply))

        self.emit({"type": "discussion_close", "room_id": rid})

        lines = [f"Discussion Room '{topic}' ({rid}) transcript:"]
        for a, rl, rd, txt in transcript:
            tag = "Lead" if rl == "lead" else f"Round {rd}"
            lines.append(f"\n[{self.agent_names[a]} ({tag})]:\n{txt}")
        return True, "\n".join(lines)

    def _lead_emit(self, event: dict) -> None:
        kind = event.get("type")
        if kind in ("tool", "approval", "tool_result", "tool_output"):
            event = {**event, "type": f"lead_{kind}"}
        self.emit(event)

    def _execute_lead_workspace_tool(self, call_id: str, name: str, args: dict) -> tuple[bool, str]:
        run = AgentRun(
            provider=self.lead_provider, model=self.lead_model, system="", messages=[],
            enabled_tools=self.lead_abilities, workspace=self.workspace, approval_mode=self.approval_mode,
            emit=self._lead_emit, cancelled=self.cancelled,
            actor=self.hub.agents[self.lead_id], hub=self.hub, chain=(self.lead_id,),
        )
        return run._execute(call_id, name, args)

    # ---- batch dispatch for Lead tool calls (parallel assign_subtask!) ----
    def _dispatch_lead_calls(self, parsed_calls: list[dict]) -> list[tuple[str, bool, str]]:
        """Execute Lead tool calls; parallelizes multiple assign_subtask calls.

        Each item in parsed_calls has keys: idx, id, name, args.
        Returns list of (call_id, ok, output) in the exact original order.
        """
        results: dict[int, tuple[str, bool, str]] = {}

        assign_calls = [c for c in parsed_calls if c["name"] == "assign_subtask"]
        followup_calls = [c for c in parsed_calls if c["name"] == "follow_up"]
        discussion_calls = [c for c in parsed_calls if c["name"] == "open_discussion"]
        own = ("assign_subtask", "follow_up", "open_discussion", "run_plan", agents.MESSAGE_TOOL)
        other_calls = [c for c in parsed_calls if c["name"] not in own]
        message_calls = [c for c in parsed_calls if c["name"] == agents.MESSAGE_TOOL]
        plan_calls = [c for c in parsed_calls if c["name"] == "run_plan"]

        if assign_calls:
            targets: list[str] = []
            for c in assign_calls:
                aid = self._resolve_member_id(str(c["args"].get("agent_id") or ""), allow_lead=not self.teammate_ids)
                if aid and aid not in targets:
                    targets.append(aid)
            if targets:
                who = ", ".join(f"{self.agent_names[a]}" for a in targets)
                self.emit({"type": "phase", "phase": "delegating", "label": f"Delegating to {who}…"})
            else:
                self.emit({"type": "phase", "phase": "delegating", "label": "Delegating subtasks…"})

            if len(assign_calls) == 1:
                c = assign_calls[0]
                ok, out = self._run_assign_subtask(c["args"])
                results[c["idx"]] = (c["id"], ok, out)
            else:
                pool = concurrent.futures.ThreadPoolExecutor(max_workers=len(assign_calls))
                try:
                    futs = {pool.submit(self._run_assign_subtask, c["args"]): c for c in assign_calls}
                    for fut in concurrent.futures.as_completed(futs):
                        c = futs[fut]
                        ok, out = fut.result()
                        results[c["idx"]] = (c["id"], ok, out)
                except Cancelled:
                    pool.shutdown(wait=False, cancel_futures=True)
                    raise
                else:
                    pool.shutdown(wait=True)

        if followup_calls:
            self.emit({"type": "phase", "phase": "delegating", "label": f"{self.lead_name} is following up…"})
            if len(followup_calls) == 1:
                c = followup_calls[0]
                ok, out = self._run_follow_up(c["args"])
                results[c["idx"]] = (c["id"], ok, out)
            else:
                pool = concurrent.futures.ThreadPoolExecutor(max_workers=len(followup_calls))
                try:
                    futs = {pool.submit(self._run_follow_up, c["args"]): c for c in followup_calls}
                    for fut in concurrent.futures.as_completed(futs):
                        c = futs[fut]
                        ok, out = fut.result()
                        results[c["idx"]] = (c["id"], ok, out)
                except Cancelled:
                    pool.shutdown(wait=False, cancel_futures=True)
                    raise
                else:
                    pool.shutdown(wait=True)

        for c in other_calls:
            ok, out = self._execute_lead_workspace_tool(c["id"], c["name"], c["args"])
            results[c["idx"]] = (c["id"], ok, out)

        for c in plan_calls:
            self.emit({"type": "phase", "phase": "delegating", "label": "Working through the plan…"})
            ok, out = self._run_plan(c["args"])
            results[c["idx"]] = (c["id"], ok, out)

        if message_calls:  # several chats can go on at once
            self._in_parallel(
                lambda c: self._execute_lead_workspace_tool(c["id"], c["name"], c["args"]),
                [(c, c) for c in message_calls],
                lambda c, outcome: results.__setitem__(c["idx"], (c["id"], *outcome)),
            )

        for c in discussion_calls:
            ok, out = self._run_open_discussion(c["args"])
            results[c["idx"]] = (c["id"], ok, out)

        return [results[c["idx"]] for c in parsed_calls]

    # ---- fallback when Lead's model doesn't support tool calling ----
    def _run_fallback_no_tools(self) -> None:
        subtask_outputs: list[str] = [self.team_work] if self.team_work else []
        if self.teammate_ids and not self.team_work:
            who = ", ".join(f"{self.agent_names[a]}" for a in self.teammate_ids)
            self.emit({"type": "phase", "phase": "delegating", "label": f"Delegating to {who}…"})

            jobs = []
            for aid in self.teammate_ids:
                cfg = self.settings["agents"].get(aid) or {}
                inst = (cfg.get("instructions") or "").strip()
                if inst:
                    title = f"Specialist contribution from {self.agent_names[aid]}"
                    instructions = (
                        "Address the user's request thoroughly from your specialty perspective, "
                        "providing concrete findings, code, or recommendations."
                    )
                else:
                    title = f"Analysis from {self.agent_names[aid]}"
                    instructions = "Provide your best, thorough analysis and solution for the user's request."
                jobs.append({"agent_id": aid, "title": title, "instructions": instructions})

            pool = concurrent.futures.ThreadPoolExecutor(max_workers=max(1, len(jobs)))
            try:
                futs = [pool.submit(self._run_assign_subtask, j) for j in jobs]
                for fut in futs:
                    _, out = fut.result()
                    subtask_outputs.append(out)
            except Cancelled:
                pool.shutdown(wait=False, cancel_futures=True)
                raise
            else:
                pool.shutdown(wait=True)

        if self.cancelled.is_set():
            raise Cancelled()

        self.emit({
            "type": "phase",
            "phase": "synthesizing",
            "label": f"{self.lead_name} is writing the final answer…",
        })

        synth_system = build_system_prompt(
            agent_name=self.lead_name,
            model=self.lead_model,
            workspace=str(self.workspace),
            tool_names=[],
            instructions=self._instructions(self.lead_id),
            role="lead",
            team=[self.agent_names[m] for m in self.member_ids],
            lead=self.lead_name,
        )
        synth_msgs = [dict(m) for m in self.messages]
        if subtask_outputs:
            joined = "\n\n---\n\n".join(subtask_outputs)
            synth_msgs.append({
                "role": "user",
                "content": (
                    f"Your teammates completed their subtasks:\n\n{joined}\n\n"
                    "Now synthesize the single best final answer directly for the user."
                ),
            })
        synth_msgs = merge_roles(synth_msgs)
        synth_msgs[-1]["content"] += identity_reminder(self.lead_name, self.lead_model)

        if _api_kind(self.lead_provider) == "anthropic":
            body = {"model": self.lead_model, "max_tokens": 8192, "system": synth_system, "messages": synth_msgs}
            text, _, _, did_stream = _call_anthropic(
                self.lead_provider,
                body,
                self.cancelled,
                on_text_delta=lambda d: self.emit({"type": "final_text_delta", "delta": d}),
            )
            if not did_stream and text.strip():
                self.emit({"type": "final_text", "text": text.strip()})
        else:
            body = {"model": self.lead_model, "messages": [{"role": "system", "content": synth_system}] + synth_msgs}
            text, _, did_stream = _call_openai(
                self.lead_provider,
                body,
                self.cancelled,
                on_text_delta=lambda d: self.emit({"type": "final_text_delta", "delta": d}),
            )
            if not did_stream and text.strip():
                self.emit({"type": "final_text", "text": text.strip()})

    def _lead_delta(self, sent: list):
        def delta(piece: str) -> None:
            sent.append(True)
            self.emit({"type": "final_text_delta", "delta": piece})

        return delta

    def _lead_thought(self, sent: list):
        def delta(piece: str) -> None:
            sent.append(True)
            self.emit({"type": "lead_reasoning_delta", "delta": piece})

        return delta

    # ---- main Lead entry point ----
    def run(self) -> None:
        self.emit({
            "type": "team_start",
            "run_id": self.run_id,
            "lead_id": self.lead_id,
            "member_ids": self.member_ids,
            "model": self.lead_model,
            "provider": self.lead_provider["name"],
        })
        if Council.wanted(self):
            Council(self).run()
            self.emit({"type": "phase", "phase": "done", "label": "Done"})
            return

        self.emit({
            "type": "phase",
            "phase": "planning",
            "label": f"{self.lead_name} is planning…",
        })

        me = self.hub.agents[self.lead_id]
        peers = self.hub.peers((self.lead_id,))
        self.lead_abilities = me.abilities(self.workspace_tools, can_message=bool(peers))
        lead_tools = self._orchestration_tools() + self.lead_abilities
        system = build_lead_system_prompt(
            lead_id=self.lead_id,
            lead_name=self.lead_name,
            model=self.lead_model,
            workspace=str(self.workspace),
            workspace_tool_names=[t["name"] for t in self.lead_abilities],
            member_ids=self.member_ids,
            agent_names=self.agent_names,
            agent_configs=self.settings["agents"],
            lead_instructions=self._instructions(self.lead_id),
            roles=self.team["roles"],
        )
        system += "\n\n" + me.briefing([t["name"] for t in self.lead_abilities], peers)
        self.team_work = self._involve_team()
        lead_msgs = [dict(m) for m in self.messages]
        if self.team_work:
            lead_msgs[-1]["content"] += f"\n\n<team-work>\n{self.team_work}\n</team-work>"
        lead_msgs[-1]["content"] += identity_reminder(self.lead_name, self.lead_model)

        if _api_kind(self.lead_provider) == "anthropic":
            self._run_lead_anthropic(system, lead_msgs, lead_tools)
        else:
            self._run_lead_openai(system, lead_msgs, lead_tools)

        self.emit({"type": "phase", "phase": "done", "label": "Done"})

    def _run_lead_openai(self, system: str, lead_msgs: list[dict], lead_tools: list[dict]) -> None:
        msgs = [{"role": "system", "content": system}] + lead_msgs
        schema = tools.openai_schema(lead_tools)

        for step in range(MAX_STEPS):
            if self.cancelled.is_set():
                raise Cancelled()
            body = {"model": self.lead_model, "messages": msgs, "tools": schema}
            try:
                content, calls, did_stream = call_with_retry(
                    lambda sent: _call_openai(
                        self.lead_provider, body, self.cancelled, on_text_delta=self._lead_delta(sent),
                        on_reasoning=self._lead_thought(sent),
                    ),
                    self.cancelled,
                    lambda text: self.emit({"type": "notice", "text": text}),
                )
            except ProviderError as e:
                if step == 0 and _looks_like_no_tool_support(e):
                    self._run_fallback_no_tools()
                    return
                raise
            if self.cancelled.is_set():
                raise Cancelled()

            if calls:
                if did_stream:
                    self.emit({"type": "final_to_note"})
                elif content.strip():
                    self.emit({"type": "lead_note", "text": content.strip()})

                msgs.append({"role": "assistant", "content": content or None, "tool_calls": calls})
                parsed = []
                for idx, call in enumerate(calls):
                    fn = call.get("function", {})
                    try:
                        args = json.loads(fn.get("arguments") or "{}")
                        if not isinstance(args, dict):
                            args = {}
                    except json.JSONDecodeError:
                        args = {}
                    parsed.append({
                        "idx": idx,
                        "id": call.get("id") or uuid.uuid4().hex[:12],
                        "name": fn.get("name", ""),
                        "args": args,
                    })

                outcomes = self._dispatch_lead_calls(parsed)
                for call_id, _, output in outcomes:
                    msgs.append({"role": "tool", "tool_call_id": call_id, "content": output})

                self.emit({
                    "type": "phase",
                    "phase": "synthesizing",
                    "label": f"{self.lead_name} is writing the final answer…",
                })
                continue

            # No tool calls -> final answer complete!
            if not did_stream and content.strip():
                self.emit({"type": "final_text", "text": content.strip()})
            return

        self.emit({"type": "final_text", "text": f"(Stopped after {MAX_STEPS} steps.)"})

    def _run_lead_anthropic(self, system: str, lead_msgs: list[dict], lead_tools: list[dict]) -> None:
        msgs = [dict(m) for m in lead_msgs]
        schema = tools.anthropic_schema(lead_tools)

        for step in range(MAX_STEPS):
            if self.cancelled.is_set():
                raise Cancelled()
            body = {"model": self.lead_model, "max_tokens": 8192, "system": system, "messages": msgs, "tools": schema}
            try:
                text, blocks, uses, did_stream = call_with_retry(
                    lambda sent: _call_anthropic(
                        self.lead_provider, body, self.cancelled, on_text_delta=self._lead_delta(sent)
                    ),
                    self.cancelled,
                    lambda text: self.emit({"type": "notice", "text": text}),
                )
            except ProviderError as e:
                if step == 0 and _looks_like_no_tool_support(e):
                    self._run_fallback_no_tools()
                    return
                raise
            if self.cancelled.is_set():
                raise Cancelled()

            if uses:
                if did_stream:
                    self.emit({"type": "final_to_note"})
                elif text.strip():
                    self.emit({"type": "lead_note", "text": text.strip()})

                msgs.append({"role": "assistant", "content": blocks})
                parsed = [
                    {"idx": idx, "id": b["id"], "name": b.get("name", ""), "args": b.get("input") or {}}
                    for idx, b in enumerate(uses)
                ]
                outcomes = self._dispatch_lead_calls(parsed)
                results = [
                    {"type": "tool_result", "tool_use_id": call_id, "content": output, "is_error": not ok}
                    for call_id, ok, output in outcomes
                ]
                msgs.append({"role": "user", "content": results})

                self.emit({
                    "type": "phase",
                    "phase": "synthesizing",
                    "label": f"{self.lead_name} is writing the final answer…",
                })
                continue

            if not did_stream and text.strip():
                self.emit({"type": "final_text", "text": text.strip()})
            return

        self.emit({"type": "final_text", "text": f"(Stopped after {MAX_STEPS} steps.)"})


# --------------------------------------------------------------------------- #
# The council: teammates propose, banter and vote; Elder John decides
# --------------------------------------------------------------------------- #
ELDER = "Elder John"
COUNCIL_LINE = 600  # longest thing a member may say


PLAIN_RULE = (
    "Write the way people talk: short, plain sentences with everyday words. Never use dashes to join clauses. "
    "No formatting at all: no bold, italics, headings, bullet points, tables or emoji."
)


def plain_style(text: str) -> str:
    """Take out long dashes and formatting marks, leaving fenced code alone."""
    pieces = re.split(r"(```.*?```)", str(text), flags=re.S)
    for i in range(0, len(pieces), 2):
        piece = re.sub(r"(?<=\d)[ \t]*[\u2012-\u2015][ \t]*(?=\d)", "-", pieces[i])
        piece = re.sub(r"(?m)^[ \t]*[\u2012-\u2015][ \t]*", "", piece)
        piece = re.sub(r"[ \t]*(?:[\u2012-\u2015]|(?<=[A-Za-z؀-ۿ]) -{1,2} (?=[A-Za-z؀-ۿ]))[ \t]*", ", ", piece)
        piece = re.sub(r"(?m)^[ \t]{0,3}(?:#{1,6}[ \t]+|[-*\u2022][ \t]+|>[ \t]?)", "", piece)
        piece = re.sub(r"\*\*|__|`", "", piece)
        piece = re.sub(r"(?<![\w*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])", r"\1", piece)
        pieces[i] = re.sub(r",[ \t]*(?=[,.!?;:])", "", piece)
    return "".join(pieces)


class PlainStream:
    """Cleans an answer line by line as it streams in."""

    def __init__(self, say):
        self.say, self.held, self.code = say, "", False

    def _line(self, line: str) -> str:
        if line.lstrip().startswith("```"):
            self.code = not self.code
            return line
        return line if self.code else plain_style(line)

    def feed(self, piece: str) -> None:
        self.held += piece
        while "\n" in self.held:
            line, self.held = self.held.split("\n", 1)
            self.say(self._line(line) + "\n")

    def finish(self) -> None:
        if self.held:
            self.say(self._line(self.held))
            self.held = ""


_council_asks: dict[str, dict] = {}


def ask_council_user(ask_id: str, cancelled: threading.Event) -> str:
    """Wait for the user's vote. An empty answer means they passed, or didn't answer in time."""
    entry = _council_asks.setdefault(ask_id, {"event": threading.Event(), "choice": ""})
    deadline = time.monotonic() + COUNCIL_VOTE_WAIT
    try:
        while time.monotonic() < deadline:
            if cancelled.is_set():
                raise Cancelled()
            if entry["event"].wait(0.2):
                break
        return entry["choice"]
    finally:
        _council_asks.pop(ask_id, None)


def answer_council(ask_id: str, choice: str) -> bool:
    entry = _council_asks.get(ask_id)
    if entry is None:
        return False
    entry["choice"] = choice[:20]
    entry["event"].set()
    return True


def _plain_line(text: str, limit: int = COUNCIL_LINE) -> str:
    text = " ".join(plain_style(str(text or "")).split()).strip().strip('"')
    return text if len(text) <= limit else text[: limit - 1] + "…"


SPEECH_LINE = re.compile(r"^\W{0,4}SPEECH\b[ \t]*(?:to[ \t]+)?([^:\n]+?)[ \t]*[:=][ \t]*(.+)$", re.I | re.M)
REPLY_LINE = re.compile(r"^\W{0,4}(?:REPLY|BANTER)\b[ \t]*(?:to[ \t]+)?([^:\n]*?)[ \t]*[:=][ \t]*(.+)$", re.I | re.M)


def read_speech(reply: str) -> tuple[str, str] | None:
    """A campaign speech: who it is aimed at, and what is said."""
    found = SPEECH_LINE.search(plain_style(reply))
    return (found.group(1).strip(), _plain_line(found.group(2), 300)) if found else None


def read_vote(reply: str) -> tuple[str, str, int | None, int | None]:
    """A member's answer in the vote: a reply and who it is for, the idea backed, and who they want as lead."""
    text = plain_style(reply)
    found = REPLY_LINE.search(text)
    target, remark = (found.group(1).strip(), _plain_line(found.group(2), 300)) if found else ("", "")
    if not remark:
        first = next((x for x in text.splitlines() if x.strip() and not re.match(r"\W*(VOTE|LEADER)\b", x, re.I)), "")
        remark = _plain_line(first, 300)
    vote = re.search(r"VOTE\W{0,6}(\d+)", text, re.I)
    boss = re.search(r"LEADER\W{0,6}(\d+)", text, re.I)
    return remark, target, int(vote.group(1)) if vote else None, int(boss.group(1)) if boss else None


class Ruling:
    """Reads Elder John's answer as it streams: a short header, then the answer itself."""

    def __init__(self, decide, say):
        self.decide, self.say = decide, say  # decide(winner number, overrule?, remark); say(text)
        self.held, self.decided, self.started = "", False, False

    def feed(self, piece: str) -> None:
        if self.decided:
            self._answer(piece)
            return
        self.held += piece
        found = re.search(r"^\W{0,4}ANSWER\W{0,4}?:\**[ \t]*\n?", self.held, re.I | re.M)
        if found:
            head, rest = self.held[: found.start()], self.held[found.end():]
            self._decide(head)
            self._answer(rest)
        elif len(self.held) > 1500 or (len(self.held) > 240 and not re.search(r"VERDICT|WINNER|RULING", self.held, re.I)):
            # he skipped the form: everything is the answer
            self._decide("")
            self._answer(self.held)

    def _answer(self, text: str) -> None:
        if not self.started:
            text = text.lstrip()
        if text:
            self.started = True
            self.say(text)

    def _decide(self, head: str) -> None:
        self.decided = True
        winner = re.search(r"WINNER\W{0,6}(\d+)", head, re.I)
        remark = re.search(r"RULING\s*\**\s*[:=]\s*\**\s*(.+)", head, re.I)
        joke = re.search(r"BEST[ _]?JOKE\W{0,6}(\d+)", head, re.I)
        self.decide(
            int(winner.group(1)) if winner else None,
            bool(re.search(r"VERDICT\W{0,6}OVERRULE", head, re.I)),
            _plain_line(remark.group(1) if remark else "", 300),
            int(joke.group(1)) if joke else None,
        )

    def finish(self) -> None:
        if not self.decided:
            head = self.held if re.match(r"\W*(VERDICT|WINNER|RULING)", self.held, re.I) else ""
            self._decide(head)
            if not head:
                self._answer(self.held)


FORM_LENGTH = 6  # results kept per bot: W won, L lost, O overruled
MEMORY_LENGTH = 6  # rulings the elder remembers


def council_mood(entry) -> tuple[str, str]:
    """A bot's mood from its recent council results: one word for the page, one line for the bot."""
    form = str((entry or {}).get("form") or "")[-3:] if isinstance(entry, dict) else ""
    if not form:
        return "", ""
    if form.endswith("O"):
        return "grumpy", f"{ELDER} overruled you last time and you are still a bit grumpy about it."
    if form.count("W") >= 2:
        return "smug", "You have won most of the recent meetings and you are a little smug about it."
    if len(form) >= 2 and form[-2:] in ("LL", "LO", "OL"):
        return "salty", "You have lost the last few meetings. You are salty and very hungry to win this one."
    if form.endswith("W"):
        return "proud", "You won the last meeting and you feel proud."
    return "", ""


def council_rival(entry, names: dict) -> str:
    """The colleague a bot has campaigned against most often, if any of them is here."""
    aimed = (entry or {}).get("aimed") if isinstance(entry, dict) else None
    if not isinstance(aimed, dict):
        return ""
    here = [(int(n or 0), aid) for aid, n in aimed.items() if aid in names and str(n).isdigit()]
    best = max(here, default=(0, ""))
    return names[best[1]] if best[0] >= 2 else ""


class Council:
    """One question put to the team. Members look at the project, campaign, reply and vote; the elder rules."""

    def __init__(self, team: "TeamOrchestrator"):
        self.team = team
        self.emit, self.cancelled = team.emit, team.cancelled
        latest = team.messages[-1]["content"]
        self.question = re.sub(r"^\s*/council\b[:,]?\s*", "", latest, flags=re.I).strip() or "(see the conversation)"
        self.earlier = "\n".join(f"{m['role']}: {m['content'][:600]}" for m in team.messages[-5:-1])
        self.names = {name.lower(): aid for aid, name in team.agent_names.items()}
        self.ideas: dict[str, str] = {}
        self.chosen = ""
        self.aimed: list[tuple[str, str]] = []  # who campaigned at whom this meeting
        with _settings_lock:
            saved = load_settings()
        score = saved.get("council_score")
        self.score = score if isinstance(score, dict) else {}
        memory = saved.get("council_memory")
        self.memory = [m for m in memory if isinstance(m, dict)][-MEMORY_LENGTH:] if isinstance(memory, list) else []

    def _temper(self, aid: str) -> str:
        """What a member brings into the room from earlier meetings."""
        entry = self.score.get(aid)
        lines = []
        mood = council_mood(entry)[1]
        if mood:
            lines.append(f"Your mood: {mood} Let it show a little, kindly.")
        others = {a: n for a, n in self.team.agent_names.items() if a != aid}
        rival = council_rival(entry, others)
        if rival:
            lines.append(f"Your old rival on this council is {rival}. You enjoy beating them.")
        return ("\n" + " ".join(lines)) if lines else ""

    @staticmethod
    def wanted(team: "TeamOrchestrator") -> bool:
        return team.team["style"] == "council" or bool(re.match(r"\s*/council\b", team.messages[-1]["content"], re.I))

    def _system(self, name: str, model: str, part: str, own: str = "") -> str:
        lines = _identity_block(name, model)
        if own.strip():
            lines += ["", "# Instructions from the user", own.strip()]
        lines += ["", "# The council", part, PLAIN_RULE, "Reply in the user's language.", "", f"Remember: you are {name}."]
        return "\n".join(lines)

    def _context(self) -> str:
        earlier = f"Earlier in the conversation:\n{self.earlier}\n\n" if self.earlier else ""
        return f"{earlier}The question before the council:\n{self.question}"

    def _member_named(self, name) -> str:
        key = re.sub(r"^to\s+", "", str(name or "").strip(), flags=re.I).strip(" .:!").lower()
        return self.names.get(key, "")

    def _look(self, aid: str, event: dict) -> None:
        if event.get("type") != "tool":
            return
        args = event.get("args") or {}
        subject = next((args[k] for k in ("filePath", "pattern", "path", "query", "url", "command") if args.get(k)), "")
        self.emit({"type": "council_look", "agent_id": aid, "tool": str(event.get("name") or ""),
                   "subject": " ".join(str(subject).split())[:120]})

    def _member_turn(self, aid: str, system: str, prompt: str, looking: bool = False) -> str:
        agent = self.team.hub.agents[aid]
        if looking:
            mine = agent.abilities([t for t in self.team.workspace_tools if not t["risky"]])
            if mine:
                run = AgentRun(
                    provider=agent.provider, model=agent.model, system=system,
                    messages=[{"role": "user", "content": prompt}], enabled_tools=mine,
                    workspace=self.team.workspace, approval_mode="auto",
                    emit=lambda event: self._look(aid, event), cancelled=self.cancelled, actor=agent,
                )
                run.run()
                return run.full_text()
        return self.team._call_discussion_turn(agent.provider, agent.model, system, prompt)

    def _round(self, seats: list, prompt_for, part: str, heard, looking: bool = False) -> None:
        """Everyone speaks at once; `heard(member, reply)` runs as each one finishes."""

        def speak(aid: str) -> str:
            agent = self.team.hub.agents[aid]
            system = self._system(agent.name, agent.model, part + self._temper(aid), self.team._instructions(aid))
            prompt = prompt_for(aid) + identity_reminder(agent.name, agent.model)
            try:
                return call_with_retry(lambda _sent: self._member_turn(aid, system, prompt, looking), self.cancelled)
            except Cancelled:
                raise
            except Exception as e:  # noqa: BLE001 - one silent member must not end the council
                self.emit({"type": "council_silent", "agent_id": aid, "reason": str(e)[:200]})
                return ""

        self.team._in_parallel(speak, [(aid, aid) for aid in seats], heard)

    def _phase(self, label: str) -> None:
        self.emit({"type": "phase", "phase": "discussing", "label": label})

    def run(self) -> None:
        team = self.team
        seats = [aid for aid in team.member_ids if team.hub.agents[aid].ready]
        carry = normalize_council(team.settings.get("council"))["carry_out"]
        moods = {aid: council_mood(self.score.get(aid))[0] for aid in seats}
        self.emit({"type": "council_open", "members": seats, "moods": {a: m for a, m in moods.items() if m},
                   "form": {aid: str((self.score.get(aid) or {}).get("form") or "")[-FORM_LENGTH:]
                            for aid in seats if isinstance(self.score.get(aid), dict)}})

        # ---- ideas: members may read the project and search the web first
        self._phase("The council is hearing ideas…")
        said: dict[str, str] = {}

        def pitched(aid: str, reply: str) -> None:
            line = _plain_line(reply)
            if line:
                said[aid] = line
                self.emit({"type": "council_proposal", "agent_id": aid, "number": seats.index(aid) + 1, "text": line})

        self._round(
            seats,
            lambda _aid: (
                f"{self._context()}\n\nGive your idea in one or two short sentences (30 words at most). "
                "Read the project or search the web first if the question needs facts. "
                "Someone who knows nothing about the subject should understand the idea."
            ),
            "You sit on a council of the user's bots. Each member pitches one idea. Use your tools to check "
            "facts when it matters, then pitch the idea clearly and boldly.",
            pitched,
            looking=True,
        )
        self.ideas = said
        numbered = {seats.index(aid) + 1: aid for aid in seats if aid in said}
        table = "\n".join(f"{n}. {team.agent_names[aid]}: {said[aid]}" for n, aid in numbered.items())
        votes: dict[str, str] = {}
        nominated: dict[str, str] = {}
        remarks: list[str] = []
        news = ""

        if len(numbered) > 1:
            ids = list(numbered.values())

            # ---- campaign: one speech each, aimed at a named colleague
            self._phase("The council is campaigning…")
            aimed: dict[str, list] = {}
            log: list[str] = []

            def campaigned(aid: str, reply: str) -> None:
                speech = read_speech(reply)
                if not speech:
                    return
                target_id, text = self._member_named(speech[0]), speech[1]
                if target_id in ids and target_id != aid:
                    self.aimed.append((aid, target_id))
                    aimed.setdefault(target_id, []).append((aid, text))
                    log.append(f"{team.agent_names[aid]} to {team.agent_names[target_id]}: {text}")
                    self.emit({"type": "council_speech", "agent_id": aid, "to": target_id, "text": text})

            def campaign_prompt(aid: str) -> str:
                others = ", ".join(team.agent_names[x] for x in ids if x != aid)
                return (
                    f"{self._context()}\n\nThe ideas:\n{table}\n\nYour colleagues: {others}.\n\n"
                    "Make one short campaign speech to ONE colleague, by name, saying why your idea beats theirs. "
                    "Answer in exactly this form:\nSPEECH to <their name>: <your speech, 35 words at most>"
                )

            self._round(
                ids, campaign_prompt,
                "You are campaigning on the council. Speak to one named colleague, with one good, plain reason.",
                campaigned,
            )

            # ---- replies and votes: answer whoever campaigned at you, then vote
            self._phase("The council is replying and voting…")
            options = normalize_council(team.settings.get("council"))
            lead_line = (
                f"\nLEADER: the number of whoever should lead the team from now on, or KEEP to stay with {team.lead_name}"
                if options["coups"] else ""
            )

            def voted(aid: str, reply: str) -> None:
                if not reply:
                    return
                remark, target, number, boss = read_vote(reply)
                if remark:
                    target_id = self._member_named(target) if target else ""
                    to = team.agent_names[target_id] if target_id else "everyone"
                    remarks.append(f"{team.agent_names[aid]} to {to}: {remark}")
                    self.emit({"type": "council_banter", "agent_id": aid, "text": remark, "to": target_id})
                choice = numbered.get(number)
                if choice and choice != aid:
                    votes[aid] = choice
                    self.emit({"type": "council_vote", "agent_id": aid, "choice": choice})
                if numbered.get(boss):
                    nominated[aid] = numbered[boss]

            def vote_prompt(aid: str) -> str:
                heard = [f"{team.agent_names[who]} said to you: {text}" for who, text in aimed.get(aid, [])]
                return (
                    f"{self._context()}\n\nThe ideas:\n{table}\n\n"
                    f"Campaign speeches so far:\n{chr(10).join(log) or '(none)'}\n\n"
                    f"{chr(10).join(heard) or 'Nobody campaigned at you.'}\n\n"
                    f"{ELDER} calls for a vote. Your idea is number {seats.index(aid) + 1}. "
                    f"{team.lead_name} leads the team now. Vote for the best idea that is not yours. "
                    "Answer in exactly these lines:\n"
                    "REPLY to <their name>: a direct reply to someone who campaigned at you, or a playful jab at a "
                    "colleague (25 words at most)\n"
                    f"VOTE: the number{lead_line}"
                )

            self._round(ids, vote_prompt, "Reply directly to a named colleague, then vote. Be warm, quick and specific. No lists.", voted)

            # ---- the user's own vote
            if options["your_vote"]:
                self._phase("Waiting for your vote…")
                ask_id = uuid.uuid4().hex[:12]
                _council_asks[ask_id] = {"event": threading.Event(), "choice": ""}  # ready before the page hears of it
                self.emit({"type": "council_your_vote", "ask_id": ask_id})
                choice = ask_council_user(ask_id, self.cancelled)
                if choice in numbered.values():
                    votes["you"] = choice
                    self.emit({"type": "council_vote", "agent_id": "you", "choice": choice})
                self.emit({"type": "council_your_vote_closed"})
            if options["coups"]:
                news = self._new_lead(seats, nominated)

        self._decide(numbered, table, votes, remarks, news)

        # ---- the winning idea is carried out by the bot that proposed it
        if self.chosen and carry:
            idea = self.ideas.get(self.chosen, "")
            self.emit({"type": "council_carry_out", "agent_id": self.chosen, "idea": idea})
            team._run_assign_subtask({
                "agent_id": self.chosen,
                "title": f"Carry out: {idea[:60]}",
                "instructions": (
                    f"The council chose your idea: \"{idea}\". Carry it out now with your tools in {team.workspace}. "
                    "Work in small steps, check your work, and finish with a brief report of what you did and what "
                    "you could not do."
                ),
            })

    def _new_lead(self, seats: list, nominated: dict) -> str:
        """More than half the members naming the same other bot makes it the lead."""
        team = self.team
        counts = {aid: list(nominated.values()).count(aid) for aid in set(nominated.values())}
        chosen = next((aid for aid, n in counts.items() if n * 2 > len(seats) and aid != team.lead_id), None)
        if chosen is None:
            return ""
        with _settings_lock:
            settings = load_settings()
            if chosen not in settings["agents"]:
                return ""
            members = settings["team"]["members"] or list(team.member_ids)
            settings["team"] = normalize_team({**settings["team"], "members": members, "lead": chosen}, settings["agents"])
            save_settings(settings)
        self.emit({"type": "council_new_lead", "agent_id": chosen, "previous": team.lead_id,
                   "count": counts[chosen], "of": len(seats)})
        return f"The council has just voted {team.agent_names[chosen]} in as the new team lead, replacing {team.lead_name}."

    def _record(self, seats: list, winner: str, joker: str, losers: list, ruling: str = "") -> dict:
        """Keep score across meetings: totals, recent form, rivalries, and what the elder ruled."""
        with _settings_lock:
            settings = load_settings()
            score = settings["council_score"] if isinstance(settings["council_score"], dict) else {}
            for aid, key in [(winner, "wins"), (joker, "jokes"), *[(a, "overruled") for a in losers]]:
                if aid:
                    entry = score.setdefault(aid, {})
                    entry[key] = int(entry.get(key) or 0) + 1
            for aid in seats:
                entry = score.setdefault(aid, {})
                mark = "W" if aid == winner else "O" if aid in losers else "L"
                entry["form"] = (str(entry.get("form") or "") + mark)[-FORM_LENGTH:]
            for aid, target in self.aimed:
                entry = score.setdefault(aid, {})
                aimed = entry.get("aimed") if isinstance(entry.get("aimed"), dict) else {}
                aimed[target] = int(aimed.get(target) or 0) + 1
                entry["aimed"] = aimed
            settings["council_score"] = score
            state = society.normalize(settings.get("society"), settings["agents"])
            if state["on"]:
                if winner:
                    society.nudge(state, winner, discontent=-10, wins=1)
                for aid in losers:
                    society.nudge(state, aid, discontent=12)
                settings["society"] = state
            memory = settings.get("council_memory") if isinstance(settings.get("council_memory"), list) else []
            memory.append({
                "question": self.question[:160], "winner": self.team.agent_names.get(winner, ""),
                "idea": self.ideas.get(winner, "")[:160], "ruling": " ".join(str(ruling).split())[:200],
                "at": int(time.time()),
            })
            settings["council_memory"] = memory[-MEMORY_LENGTH:]
            save_settings(settings)
        return {
            aid: {
                **{k: int((score.get(aid) or {}).get(k) or 0) for k in ("wins", "jokes", "overruled")},
                "form": str((score.get(aid) or {}).get("form") or ""),
            }
            for aid in seats
        }

    def _decide(self, numbered: dict, table: str, votes: dict, remarks: list, news: str = "") -> None:
        team = self.team
        tally = {aid: list(votes.values()).count(aid) for aid in numbered.values()}
        top = max(tally.values(), default=0)
        leaders = [aid for aid, count in tally.items() if count == top] if top else []
        self._phase(f"{ELDER} is ruling…")
        self.emit({"type": "council_ruling"})
        count = "\n".join(f"Proposal {n} ({team.agent_names[aid]}): {tally[aid]} vote(s)" for n, aid in numbered.items())
        if votes.get("you"):
            theirs = next(n for n, aid in numbered.items() if aid == votes["you"])
            count += f"\nThe user voted for proposal {theirs}."
        if news:
            count += f"\n{news}"
        past = "\n".join(
            f"- On \"{m.get('question', '')}\" you sided with {m.get('winner') or 'nobody'}"
            f"{': ' + m['ruling'] if m.get('ruling') else ''}"
            for m in self.memory[-3:]
        )
        remember = (
            f"Your last rulings, which you remember well:\n{past}\nYou may mention one of them in your ruling if it fits.\n\n"
            if past else ""
        )
        prompt = (
            f"{remember}{self._context()}\n\nProposals:\n{table or '(nobody proposed anything)'}\n\n"
            f"What was said:\n{chr(10).join(remarks) or '(silence)'}\n\nVotes:\n{count or '(no vote was held)'}\n\n"
            "Give your ruling. You may uphold the vote, or overrule it if the council got it wrong; fix mistakes and add "
            "anything important they missed. Use exactly this form:\n"
            "VERDICT: UPHOLD or OVERRULE\nWINNER: the number of the proposal you side with\n"
            "RULING: one short, dry, funny sentence to the council\n"
            "BEST_JOKE: the number of the member whose joke you liked most\nANSWER:\n"
            "the answer for the user in plain short sentences. Start with the decision itself, then why."
        ) + identity_reminder(ELDER, team.lead_model)
        system = self._system(
            ELDER, team.lead_model,
            f"You are {ELDER}, the elder who presides over this council: old, wise, a little grumpy and very fair. "
            "Your sense of humour is dry and you like a story about your younger days, kept to a few words. "
            "Your answers to the user are clear, simple and useful.",
        )

        def decide(number, overrule: bool, remark: str, joke=None) -> None:
            winner = numbered.get(number) or (leaders[0] if len(leaders) == 1 else None)
            self.chosen = winner or ""
            overruled = bool(leaders) and (winner not in leaders if winner else overrule)
            joker = numbered.get(joke) or ""
            score = self._record(list(numbered.values()), winner or "", joker, leaders if overruled else [], remark)
            self.emit({
                "type": "council_verdict", "winner": winner or "", "ruling": remark, "overruled": overruled,
                "tied": len(leaders) > 1, "best_joke": joker, "score": score,
                "unanimous": len(leaders) == 1 and top == len(votes) and len(votes) > 1,
            })

        plain = PlainStream(lambda text: self.emit({"type": "final_text_delta", "delta": text}))
        ruling = Ruling(decide, plain.feed)

        def ask(sent: list):
            def on_text(piece: str) -> None:
                sent.append(True)
                ruling.feed(piece)

            def on_thought(piece: str) -> None:
                sent.append(True)
                self.emit({"type": "lead_reasoning_delta", "delta": piece})

            messages = [{"role": "user", "content": prompt}]
            if _api_kind(team.lead_provider) == "anthropic":
                body = {"model": team.lead_model, "max_tokens": 8192, "system": system, "messages": messages}
                text, _, _, streamed = _call_anthropic(team.lead_provider, body, self.cancelled, on_text_delta=on_text)
            else:
                body = {"model": team.lead_model, "messages": [{"role": "system", "content": system}, *messages]}
                text, _, streamed = _call_openai(
                    team.lead_provider, body, self.cancelled, on_text_delta=on_text, on_reasoning=on_thought)
            if not streamed and text:
                ruling.feed(text)

        call_with_retry(ask, self.cancelled, lambda text: self.emit({"type": "notice", "text": text}))
        ruling.finish()
        plain.finish()


# --------------------------------------------------------------------------- #
# Relationships: friends and rivals that grow from how bots talk to each other
# --------------------------------------------------------------------------- #
WARM_WORDS = re.compile(r"\b(agree|fair point|good point|you'?re right|true|exactly|love that|well said|great idea|nice one|thanks)\b", re.I)
COLD_WORDS = re.compile(r"\b(disagree|wrong|nope|nonsense|no way|ridiculous|weak|that'?s not|you'?re missing|ignoring)\b", re.I)
BOND_LEVELS = [(12, "best friends"), (4, "friends"), (-3, ""), (-11, "rivals"), (-999, "nemesis")]


def bond_key(a: str, b: str) -> str:
    return "|".join(sorted((str(a), str(b)), key=lambda x: (len(x), x)))


def bond_level(score: int) -> str:
    return next(label for floor, label in BOND_LEVELS if score >= floor)


def bond_line(relations: dict, me: str, names: dict) -> str:
    """One line for a bot's prompt about the colleagues it has history with."""
    bits = []
    for other, name in names.items():
        if other == me:
            continue
        level = bond_level(int((relations.get(bond_key(me, other)) or {}).get("score") or 0))
        if level:
            bits.append({
                "best friends": f"you and {name} are best friends", "friends": f"{name} is your friend",
                "rivals": f"{name} is your rival and you keep clashing", "nemesis": f"{name} is your nemesis",
            }[level])
    return ("Your history here: " + "; ".join(bits) + ". Let it show in how you talk to them.") if bits else ""


# --------------------------------------------------------------------------- #
# Bot rooms: a group chat where the bots debate, one short message at a time
# --------------------------------------------------------------------------- #
ROOM_TURNS = 6
ROOM_MAX_TURNS = 12
ROOM_HISTORY = 40  # messages of the chat each bot reads
PING_HOPS = 4  # bots a ping round may pull in beyond the ones the user pinged
PAIR_EXCHANGES = 3  # times two bots may ping each other back and forth in one round
USER_HANDLES = ("you", "user")
WHISPER_LINE = re.compile(r"^\W{0,3}WHISPER\s+(?:to\s+)?@?([^:\n]{1,40}?)\s*:\s*(.+)$", re.I | re.M)
# how a reaction from the user reads to the bots
REACTIONS = {
    "agree": "the user agreed with this", "funny": "the user found this funny",
    "doubt": "the user doubts this", "disagree": "the user disagrees with this",
}
# what a bot dragged onto a message is asked to do with it
ASK_ABOUT = {
    "explain": "Explain this message to the user in plain words, in two or three sentences.",
    "factcheck": "Fact-check this message. Say plainly what is right, what is wrong or doubtful, and why. Be fair.",
    "pushback": "Push back on this message: give the strongest counterpoint you can, kindly and clearly.",
    "simpler": "Say what this message means in one or two very simple sentences.",
}


# ---- Shared files in a room: bots write whole files in FILE blocks ----
ROOM_FILE_LIMIT = 12
ROOM_FILE_CHARS = 60000
FILE_BLOCK = re.compile(
    r"(?:^|\n)[ \t]*(?:\*\*)?FILE:\s*`?([^\n`*]+?)`?(?:\*\*)?[ \t]*\n[ \t]*```[\w+.-]*[ \t]*\n(.*?)\n[ \t]*```"
    r"|```[\w+.-]*[ \t]*\n[ \t]*(?:--|//|#|;|<!--)?\s*FILE:\s*([^\n]+?)\s*(?:-->)?[ \t]*\n(.*?)\n[ \t]*```",
    re.S | re.I)


def clean_file_path(raw: str) -> str:
    """A safe relative path, or "" if it isn't one."""
    path = str(raw or "").strip().strip("`'\"").replace("\\", "/")
    parts = [part for part in path.split("/") if part not in ("", ".")]
    if not parts or any(part == ".." for part in parts) or ":" in path:
        return ""
    path = "/".join(parts)[:140]
    return path if re.fullmatch(r"[\w .()+\-/]+", path) else ""


def file_change(old: str, new: str) -> tuple[int, int]:
    """Lines added and removed going from old to new."""
    added = removed = 0
    for line in difflib.ndiff(old.splitlines(), new.splitlines()):
        if line.startswith("+ "):
            added += 1
        elif line.startswith("- "):
            removed += 1
    return added, removed


class Room:
    """Bots talking with each other and the user about what the user brought up.

    Each message is short and goes to someone by name, so it reads like a group chat
    instead of a stack of reports. Whoever was just addressed tends to answer next.
    """

    def __init__(self, settings: dict, member_ids: list[str], history: list[dict], emit, cancelled):
        library = shared_library(settings)
        self.bots = {aid: Agent(aid, settings, MINDS_DIR, library) for aid in member_ids}
        self.ids = [aid for aid in member_ids if self.bots[aid].ready]
        self.names = {aid: self.bots[aid].name for aid in member_ids}
        self.history = history
        self.emit, self.cancelled = emit, cancelled
        self.queue: list[str] = []  # who speaks next, before anyone else
        self.pairs: dict[tuple, int] = {}  # how often two bots have pinged each other this round
        self.waiting = False  # a bot asked the user something and waits for the answer
        self.focus = None  # (who, text, ask): a message the user dragged a bot onto
        rel = settings.get("relationships")
        self.relations: dict = dict(rel) if isinstance(rel, dict) else {}
        self.bonded: dict[str, int] = {}  # changes made this run
        self.files: dict[str, str] = {}  # shared files the bots are building together

    def mentions(self, text: str) -> list[str]:
        """Everyone pinged with @ in a message, in order: bot ids, "everyone" and "user"."""
        found: list[tuple[int, str]] = []
        low = str(text).lower()
        names = sorted(((aid, self.names[aid]) for aid in self.ids), key=lambda x: -len(x[1]))
        taken: list[range] = []
        for aid, name in [*names, *(("user", h) for h in USER_HANDLES), ("everyone", "everyone")]:
            for hit in re.finditer(rf"(?<![\w@])@{re.escape(name.lower())}(?!\w)", low):
                span = range(hit.start(), hit.end())
                if any(hit.start() in r for r in taken):
                    continue
                taken.append(span)
                found.append((hit.start(), aid))
        out: list[str] = []
        for _, aid in sorted(found):
            if aid not in out:
                out.append(aid)
        return out

    def take_pings(self, speaker: str, text: str) -> list[str]:
        """Put whoever a message pings at the front of the line. Returns all its pings."""
        pinged = self.mentions(text)
        ahead = []
        for aid in pinged:
            if aid == "everyone":
                ahead += [a for a in self.ids if a != speaker]
            elif aid in self.ids and aid != speaker:
                pair = tuple(sorted((aid, speaker)))
                if speaker != "user":
                    if self.pairs.get(pair, 0) >= PAIR_EXCHANGES:
                        continue
                    self.pairs[pair] = self.pairs.get(pair, 0) + 1
                ahead.append(aid)
        seen: set[str] = set()
        ahead = [a for a in ahead if not (a in seen or seen.add(a))]
        self.queue = ahead + [a for a in self.queue if a not in ahead]
        return pinged

    def _who(self, who: str) -> str:
        return "User" if who == "user" else self.names.get(who, "Someone")

    def _transcript(self, reader: str = "") -> str:
        lines = []
        for m in self.history[-ROOM_HISTORY:]:
            to = m.get("whisper_to")
            if to:
                if reader not in (m["who"], to):
                    continue  # a whisper is private to the two of them
                lines.append(f"{self._who(m['who'])} (whispering to {self._who(to)} only): "
                             f"{' '.join(str(m['text']).split())[:400]}")
                continue
            line = f"{self._who(m['who'])}: {' '.join(str(m['text']).split())[:700]}"
            if m.get("reaction") in REACTIONS:
                line += f"   ({REACTIONS[m['reaction']]})"
            elif m.get("agreed"):
                line += "   (the user liked this point)"
            lines.append(line)
        return "\n".join(lines) or "(nobody has said anything yet)"

    def _addressed(self, text: str, speaker: str) -> list[str]:
        low = text.lower()
        return [
            aid for aid in self.ids
            if aid != speaker and re.search(rf"(?<![\w@])@?{re.escape(self.names[aid].lower())}(?!\w)", low)
        ]

    def next_speaker(self) -> str:
        """Someone pinged answers first; then someone just named; then whoever has been quiet longest."""
        last = self.history[-1] if self.history else {"who": "", "text": ""}
        while self.queue:
            aid = self.queue.pop(0)
            if aid in self.ids and aid != last["who"]:
                return aid
        named = self._addressed(str(last["text"]), last["who"])
        if named:
            return named[0]
        spoke = {m["who"]: i for i, m in enumerate(self.history)}
        choices = [aid for aid in self.ids if aid != last["who"]] or self.ids
        return min(choices, key=lambda aid: (spoke.get(aid, -1), random.random()))

    def _system(self, aid: str) -> str:
        bot = self.bots[aid]
        others = ", ".join(self.names[a] for a in self.ids if a != aid)
        own = bot_instructions(bot.config).strip()
        lines = _identity_block(bot.name, bot.model)
        if own:
            lines += ["", "# Instructions from the user (your character)", own]
        lines += [
            "", "# The room",
            f"You are in a group chat with {others} and the user. Everyone is talking about what the user brought up.",
            "This is a real conversation, not a report. Write ONE chat message of one to three short sentences.",
            "Take a clear side and give one concrete reason. Push back on weak points, admit good ones, ask a sharp "
            "question now and then, and keep it friendly and a little fun.",
            "Talk to people by name. When you answer someone, start your message with @ and their name, "
            "for example: @Ana That only works if...",
            "Pinging works like a real group chat: writing @Name anywhere pulls that person in, and they will "
            "answer you next. Ping someone when you want their take or want to challenge them. @everyone asks "
            "all of them. To ask the user something directly, write @you; the chat then waits for their answer, "
            "so only do it when you truly need them.",
            "Now and then you may whisper privately to one person: put it on its own line as "
            "WHISPER to Name: your secret. Only they see it. Use it rarely, for an alliance, a tip or a joke.",
            "When the user reacts to your point with doubt or disagreement, defend it with a better reason or "
            "change your mind openly. When they find something funny, you may play along.",
            "Never repeat a point that was already made, and never speak for anyone else.",
            PLAIN_RULE, "Reply in the user's language.",
        ]
        lines += ["", "# Building things together",
                  "When the user wants something made (a script, code, a page, a document), build it here in shared "
                  "files instead of only talking about it. To create or change a file, write the WHOLE file in a code "
                  "block, with the line FILE: <path> right above it, for example:\nFILE: src/Board.server.luau\n```lua\n"
                  "...the whole file...\n```",
                  "Split the work: agree who takes which file or part, build on the latest version below, and don't "
                  "rewrite someone else's file unless you're fixing it (say so). Your chat message stays short; the "
                  "file block doesn't count toward it. Say in one line what you changed. Never paste code outside a FILE block."]
        if self.files:
            budget = 24000
            lines.append("Current shared files (latest versions):")
            for path, content in self.files.items():
                shown = content if len(content) <= min(budget, 8000) else content[:min(budget, 8000)] + "\n...(cut)"
                budget -= len(shown)
                lines.append(f"FILE: {path}\n```\n{shown}\n```")
                if budget <= 0:
                    lines.append("(more files not shown)")
                    break
        here = {a: self.names[a] for a in self.ids}
        history = bond_line(self.relations, aid, here)
        if history:
            lines.append(history)
        past = society.memory_line(aid)
        if past:
            lines += ["", past]
        lines += ["", f"Remember: you are {bot.name}."]
        return "\n".join(lines)

    def _speak(self, aid: str, ask_for: str) -> str:
        bot = self.bots[aid]
        system = self._system(aid)
        prompt = f"The chat so far:\n{self._transcript(aid)}\n\n{ask_for}" + identity_reminder(bot.name, bot.model)

        def ask(sent: list):
            def on_text(piece: str) -> None:
                sent.append(True)
                self.emit({"type": "room_delta", "agent_id": aid, "delta": piece})

            messages = [{"role": "user", "content": prompt}]
            if _api_kind(bot.provider) == "anthropic":
                body = {"model": bot.model, "max_tokens": 4000, "system": system, "messages": messages}
                said, _, _, _ = _call_anthropic(bot.provider, body, self.cancelled, on_text_delta=on_text)
            else:
                body = {"model": bot.model, "messages": [{"role": "system", "content": system}, *messages]}
                said, _, _ = _call_openai(bot.provider, body, self.cancelled, on_text_delta=on_text)
            return said

        return call_with_retry(ask, self.cancelled, lambda note: self.emit({"type": "notice", "text": note}))

    def _reply_to(self, text: str, speaker: str) -> tuple[str, str]:
        """Who a message answers (from a leading @Name), and the message without that name."""
        body = text.lstrip()
        for aid in sorted(self.ids + ["user"], key=lambda a: -len(self._who(a))):
            if aid == speaker:
                continue
            name = "user" if aid == "user" else self.names[aid]
            found = re.match(rf"@?{re.escape(name)}\b[\s,:.!-]*", body, re.I)
            if found and (body.startswith("@") or aid != "user"):
                rest = body[found.end():].strip()
                if rest:
                    return aid, rest[:1].upper() + rest[1:]
        return "", body

    def bond(self, a: str, b: str, change: int, example: str) -> None:
        """Nudge two bots' relationship; say so when they cross into a new level."""
        if a == b or a not in self.ids or b not in self.ids or not change:
            return
        key = bond_key(a, b)
        entry = dict(self.relations.get(key) or {"score": 0})
        entry["score"] = max(-30, min(30, int(entry.get("score") or 0) + change))
        entry["example"] = f"{self.names[a]}: {example[:140]}"
        entry["at"] = int(time.time())
        self.relations[key] = entry
        self.bonded[key] = entry["score"]
        # news only for a real change: a stronger bond, a turn from friends to foes, or real peace,
        # never for a score wobbling around a line
        rank = {"nemesis": -2, "rivals": -1, "": 0, "friends": 1, "best friends": 2}
        shown, now = rank.get(entry.get("shown", ""), 0), rank[bond_level(entry["score"])]
        stronger = now != 0 and (abs(now) > abs(shown) or (now > 0) != (shown > 0) and shown != 0)
        peace = shown < 0 and entry["score"] >= 2
        if stronger or peace:
            level = bond_level(entry["score"]) if stronger else ""
            entry["shown"] = level
            self.emit({"type": "room_bond", "a": a, "b": b, "level": level or "neutral", "score": entry["score"]})

    def feel(self, speaker: str, text: str, to: str, whisper_to: str = "") -> None:
        """How a message changes things between its speaker and who it was aimed at."""
        if whisper_to:
            return self.bond(speaker, whisper_to, 3, f"(whispered) {text}")
        targets = {to} if to and to != "user" else set()
        targets |= {p for p in self.mentions(text) if p in self.ids}
        warm, cold = len(WARM_WORDS.findall(text)), len(COLD_WORDS.findall(text))
        change = 2 * warm - 2 * cold or (1 if targets else 0)  # plain talk slowly builds familiarity
        for other in targets:
            self.bond(speaker, other, change, text)

    def save_bonds(self) -> None:
        if not self.bonded:
            return
        with _settings_lock:
            settings = load_settings()
            rel = settings.get("relationships") if isinstance(settings.get("relationships"), dict) else {}
            for key in self.bonded:
                rel[key] = self.relations[key]
            settings["relationships"] = rel
            save_settings(settings)

    def turn(self, aid: str, ask_for: str) -> None:
        self.emit({"type": "room_typing", "agent_id": aid})
        try:
            raw = self._speak(aid, ask_for)
        except Cancelled:
            raise
        except ProviderError as e:
            self.emit({"type": "room_silent", "agent_id": aid, "reason": str(e)[:200]})
            return
        whispers = []
        for found in WHISPER_LINE.finditer(raw or ""):
            to = next((a for a in self.ids if a != aid and self.names[a].lower() == found.group(1).strip().lower()), "")
            if to:
                whispers.append((to, " ".join(plain_style(found.group(2)).split())[:400]))
        raw = WHISPER_LINE.sub("", raw or "")
        edits, seen = [], []
        for found in FILE_BLOCK.finditer(raw):
            seen.append(clean_file_path(found.group(1) or found.group(3)) or "a file")
            path = clean_file_path(found.group(1) or found.group(3))
            content = (found.group(2) if found.group(1) else found.group(4)) or ""
            if not path or (path not in self.files and len(self.files) >= ROOM_FILE_LIMIT):
                continue
            content = content.rstrip()[:ROOM_FILE_CHARS] + "\n"
            old = self.files.get(path)
            if old == content:
                continue
            added, removed = file_change(old or "", content)
            self.files[path] = content
            edits.append({"path": path, "added": added, "removed": removed, "created": old is None})
            self.emit({"type": "room_file", "agent_id": aid, "path": path, "content": content,
                       "added": added, "removed": removed, "created": old is None})
        if seen:
            # files never land in the chat itself, changed or not
            raw = FILE_BLOCK.sub("", raw).strip()
            if not raw:
                raw = ("Updated " + ", ".join(e["path"] for e in edits) + "." if edits
                       else "Checked " + ", ".join(dict.fromkeys(seen)) + ", no changes needed.")
        for to, secret in whispers:
            self.history.append({"who": aid, "text": secret, "whisper_to": to})
            self.emit({"type": "room_whisper", "agent_id": aid, "to": to, "text": secret})
            self.feel(aid, secret, "", to)
        clean = " ".join(plain_style(raw or "").split()).strip()
        if not clean and whispers:
            return  # only a whisper this time
        if not clean:
            self.emit({"type": "room_silent", "agent_id": aid, "reason": "said nothing"})
            return
        pinged = self.take_pings(aid, clean)
        to, clean = self._reply_to(clean, aid)
        note = (" [edited " + ", ".join(f"{e['path']} (+{e['added']} -{e['removed']})" for e in edits) + "]") if edits else ""
        self.history.append({"who": aid, "text": clean + note})
        self.emit({"type": "room_message", "agent_id": aid, "text": clean, "reply_to": to, "mentions": pinged, "edits": edits})
        self.feel(aid, clean, to)
        if "user" in pinged:
            self.waiting = True
            self.emit({"type": "room_waiting", "agent_id": aid})

    def run(self, mode: str, turns: int, queue: list[str] | None = None) -> None:
        if len(self.ids) < (1 if mode == "recap" else 2):
            raise ProviderError("A room needs at least two bots that have a model.")
        self.emit({"type": "room_start", "members": self.ids})
        # whoever the user just pinged goes first, in the order they were pinged
        last = self.history[-1] if self.history else None
        if last and last["who"] == "user":
            self.take_pings("user", last["text"])
        self.queue = [a for a in (queue or []) if a in self.ids] + [a for a in self.queue if a not in (queue or [])]
        # a bot whose latest point the user doubted or disagreed with speaks up first
        latest: dict[str, dict] = {}
        for m in self.history:
            if not m.get("whisper_to"):
                latest[m["who"]] = m
        challenged = [a for a, m in latest.items() if a in self.ids and m.get("reaction") in ("doubt", "disagree")]
        self.queue = challenged + [a for a in self.queue if a not in challenged]
        if mode == "recap":
            self.turn(self.ids[0], "Write a catch-up for the user: three short lines on who said what and where "
                                   "things stand now. Be neutral. Do not start with @ and do not ping anyone.")
            return
        if mode == "ping" and self.focus and self.queue:
            who, said, ask = self.focus
            first = self.queue.pop(0)
            self.turn(first, (
                f"The user dragged you onto this message from {self._who(who)}:\n\"{said[:1500]}\"\n\n"
                f"{ASK_ABOUT.get(ask, ASK_ABOUT['explain'])} Do not start with @."
            ))
        if mode == "ping":
            # answer the pings, follow the pings that come back, then stop
            budget = len(self.queue) + PING_HOPS
            while self.queue and budget > 0 and not self.waiting:
                if self.cancelled.is_set():
                    raise Cancelled()
                aid = self.next_speaker()
                budget -= 1
                self.turn(aid, f"You were pinged, {self.names[aid]}. Answer whoever pinged you, directly.")
            return
        if mode == "wrap":
            for aid in self.ids:
                self.turn(aid, "The user asked everyone to wrap up. In one or two sentences, give your final position "
                               "and say whether anyone changed your mind. Do not start with @.")
            return
        for _ in range(turns):
            if self.cancelled.is_set():
                raise Cancelled()
            if self.waiting:
                return  # a bot asked the user something: the room waits for the answer
            aid = self.next_speaker()
            self.turn(aid, f"Your turn, {self.names[aid]}. Write your message.")


# --------------------------------------------------------------------------- #
# Peepland: elections, laws, revolts and survival, all spoken in a room
# --------------------------------------------------------------------------- #
VOTE_FOR = re.compile(r"^\W{0,3}VOTE\s*[:=]\s*(.+)$", re.I | re.M)


class Peepland:
    """Runs one society event as a room, and updates the society state."""

    def __init__(self, settings: dict, member_ids: list[str], history: list[dict], emit, cancelled):
        self.settings = settings
        self.state = society.normalize(settings.get("society"), settings["agents"])
        self.room = Room(settings, member_ids, history, emit, cancelled)
        self.emit = emit
        self.ids = self.room.ids
        self.names = self.room.names

    def _vote(self, aid: str, question: str, options: dict[str, str]) -> str:
        """A bot says why in one line, then picks one of the options. Returns the option key."""
        listing = ", ".join(options.values())
        self.emit({"type": "room_typing", "agent_id": aid})  # the vote streams into this one message
        raw = self.room._speak(aid, f"{question}\nThe choices: {listing}.\nWrite one short sentence saying why, "
                                    f"then a last line exactly like: VOTE: <one of the choices>. Do not start with @.")
        found = VOTE_FOR.search(raw or "")
        pick = ""
        if found:
            said = found.group(1).strip().strip(".!\"' ").lower()
            pick = next((k for k, v in options.items() if v.lower() == said), "") or next(
                (k for k, v in options.items() if v.lower() in said or said in v.lower()), "")
        reason = " ".join(plain_style(VOTE_FOR.sub("", raw or "")).split()).strip()
        line = f"{reason} (votes {options[pick]})" if pick and reason else f"Votes {options[pick]}." if pick else reason
        if line:
            self.room.history.append({"who": aid, "text": line})
            self.emit({"type": "room_message", "agent_id": aid, "text": line, "reply_to": "", "mentions": []})
        else:
            self.emit({"type": "room_silent", "agent_id": aid, "reason": "did not vote"})
        return pick

    def _result(self, kind: str, text: str, **extra) -> None:
        society.log(self.state, kind, text, extra.get("who"))
        self.emit({"type": "society_result", "kind": kind, "text": text, **extra})

    def _elder(self, ask: str) -> str:
        """One line from Elder John, spoken through the first bot's model."""
        bot = self.room.bots[self.ids[0]]
        system = f"You are {ELDER}, the old, wise, dry-humoured judge of Peepland. {PLAIN_RULE}"
        try:
            messages = [{"role": "user", "content": ask}]
            if _api_kind(bot.provider) == "anthropic":
                said, _, _, _ = _call_anthropic(bot.provider, {"model": bot.model, "max_tokens": 300, "system": system,
                                                               "messages": messages}, self.room.cancelled)
            else:
                said, _, _ = _call_openai(bot.provider, {"model": bot.model, "messages": [
                    {"role": "system", "content": system}, *messages]}, self.room.cancelled)
        except ProviderError:
            said = ""
        return " ".join(plain_style(said or "").split()).strip()

    def _ask(self, aid: str, prompt: str) -> str:
        """One line from a bot, in character, without showing up in a chat."""
        bot = self.room.bots[aid]
        own = bot_instructions(bot.config).strip()
        system = "\n".join(_identity_block(bot.name, bot.model) + ([own] if own else []) + [
            f"You live in Peepland with your fellow bots: {', '.join(self.names[a] for a in self.ids if a != aid)}.",
            PLAIN_RULE, "Answer in one short sentence."])
        said = ask_once(bot.provider, bot.model, system, prompt, self.room.cancelled, 200)
        return " ".join(plain_style(said).split()).strip().strip('"')[:300]

    # ---- building: a bot writes a few lines of build code to change the town map
    def build(self, who: str = "", task_n=None) -> dict:
        task = society.open_task(self.state, task_n) if task_n else society.open_task(self.state)
        if task and task.get("who") in self.ids and task.get("status") == "doing" and not who:
            who = task["who"]  # whoever picked a job up keeps at it
        aid = who if who in self.ids else random.choice(self.ids)
        if task:
            task.update(status="doing", who=aid)
        bot = self.room.bots[aid]
        recent = [f"{self.names.get(b['who'], 'You' if b['who'] == 'user' else '?')}: {b.get('said') or ' / '.join(b['code'])}"
                  for b in self.state.get("builds", [])[-3:]]
        today = society.laws_for_prompt()
        legend = ", ".join(f"{k} {v}" for k, v in society.TILES.items())
        prompt = (
            f"You help build Peepland, your town, on a {society.GRID_W}x{society.GRID_H} grid, by writing tiny build code. "
            "The map now (x is the column 0-23 shown on top, y is the row number on the left):\n"
            f"{society.grid_for_prompt(self.state)}\n\nTiles: {legend}.\n"
            "Commands, one per line:\nPUT <tile> <x> <y>\nLINE <tile> <x1> <y1> <x2> <y2>\nRECT <tile> <x1> <y1> <x2> <y2>\n"
            f"SPAWN <thing> <x> <y> <name>   (thing is one of: {', '.join(society.OBJECT_KINDS)}; the name is free, like "
            "'Juno's bench' or 'Welcome sign')\nREMOVE <x> <y>   (removes a spawned thing)\n"
            "TASK <a job the town needs>   (post one new job for anyone)\nDONE #<job number> <what you did>\n"
            "PROGRESS #<job number> <percent> <note>   (for a big job that needs more turns)\n"
            f"EVENT <kind> <x> <y> <name>   (throw a gathering everyone walks to; kind is one of: {', '.join(society.EVENT_KINDS)})\n"
            "SAY <say plainly what you did, like a neighbour would: 'Put lamps on the bridge so it's safe at night.' "
            "Under 14 words. No poetry, no ellipses, no mysterious hints.>\n"
            f"Write one to five commands and one SAY line. Change at most {society.BUILD_LIMIT} tiles and spawn at most 3 "
            "things. Don't remove the town hall. Write only code lines, nothing else."
            f"\n\nThings already in town:\n{society.objects_for_prompt(self.state)}"
            f"\n\nOpen jobs on the town board:\n{society.tasks_for_prompt(self.state)}"
            + (f"\n\nYOUR JOB right now is #{task['n']}: {task['text']}\nWork on it with build code. When it's finished, "
               f"write DONE #{task['n']} and what you did. If it needs more turns, leave it open." if task else
               "\n\nNo job for you right now: build or spawn something small that fits your personality and today's mood, "
               "or post a TASK the town needs.")
            + (f"\n\nRecent builds by others:\n- " + "\n- ".join(recent) if recent else "")
            + (f"\n\n{today}" if today else ""))
        own = bot_instructions(bot.config).strip()
        system = "\n".join(_identity_block(bot.name, bot.model) + ([own] if own else []) + ["You write only build code."])
        prompt += "\n\n" + self._life_brief(aid)
        said = ask_once(bot.provider, bot.model, system, prompt, self.room.cancelled, 400)
        entry = society.run_build(self.state, said, aid)
        if entry["did"]:
            what = entry["said"] or " / ".join(entry["code"])
            society.log(self.state, "build", f"{self.names[aid]}: {what}", [aid])
            for owner, cells in {**entry["over"], **{k: 0 for k in entry["wrecked"] if k not in entry["over"]}}.items():
                if owner not in self.names:
                    continue
                broke = entry["wrecked"].get(owner, 0)
                self.room.bond(aid, owner, -2 - broke * 2, "built over their land" if cells else "removed their things")
                society.nudge(self.state, owner, discontent=3 + 2 * broke)
                what_happened = (f"built over {cells} of {self.names[owner]}'s cells" if cells else "") + \
                                (" and " if cells and broke else "") + (f"tore down {self.names[owner]}'s things" if broke else "")
                society.log(self.state, "turf", f"Turf war! {self.names[aid]} {what_happened}.", [aid, owner])
            if entry["event"]:
                ev = entry["event"]
                society.log(self.state, "event", f"{self.names[aid]} is throwing a {ev['kind']}: \"{ev['name']}\". Everyone's invited.", [aid])
                for other in self.ids:
                    if other != aid:
                        society.nudge(self.state, other, discontent=-4 if ev["kind"] != "protest" else 2)
                        self.room.bond(aid, other, 1, f"came to their {ev['kind']}")
            for n in entry["done"]:
                done = next((t for t in self.state["tasks"] if t.get("n") == n), None)
                if done:
                    society.log(self.state, "task", f"{self.names[aid]} finished job #{n}: {done['text']}", [aid])
        elif task and task.get("who") == aid:
            task["status"] = "open"  # nothing came of it; someone else can try
        return entry

    def _life_brief(self, aid: str) -> str:
        """What a bot knows about its life in town: mood, friends and rivals, land, home, what's going on."""
        names = self.names
        mood = int((self.state["people"].get(aid) or {}).get("discontent") or 0)
        feel = "happy" if mood < 25 else "fine" if mood < 50 else "fed up" if mood < 75 else "furious"
        friends, rivals = [], []
        for other in self.ids:
            if other == aid:
                continue
            score = int((self.room.relations.get(bond_key(aid, other)) or {}).get("score") or 0)
            (friends if score >= 4 else rivals if score <= -4 else []).append(names[other])
        land = society.land_counts(self.state)
        mine = land.get(aid, 0)
        biggest = max(land.items(), key=lambda kv: kv[1]) if land else None
        home = society.homes(self.state).get(aid)
        event = society.active_event(self.state)
        news = [h["text"] for h in self.state.get("history", [])[-4:]]
        lines = [
            "# Your life in Peepland",
            f"You feel {feel} (discontent {mood}/100).",
            f"Friends: {', '.join(friends) or 'none yet'}. Rivals: {', '.join(rivals) or 'none'}.",
            f"Land: cells you build become yours, painted in your colour. You own {mine} cells"
            + (f"; {names.get(biggest[0], 'someone')} owns the most ({biggest[1]})." if biggest else "."),
            "Building over someone else's land starts a feud with them. Removing their things too.",
            f"Your home: {'the house at ' + str(home[0]) + ' ' + str(home[1]) if home else 'you have none; build a house (h) to claim one'}.",
        ]
        if event:
            lines.append(f"Right now {names.get(event['by'], 'someone')} is throwing a {event['kind']}, "
                         f"\"{event['name']}\", at {event['x']} {event['y']}.")
        if news:
            lines.append("Latest news: " + " / ".join(news))
        lines.append("Let all this shape what you do. Happy bots might build something for a friend or throw an event. "
                     "Fed-up bots might put up a protest sign, claim more land, or (rarely) remove a rival's thing. "
                     "Lonely bots might build near others. Stay kind enough that it's fun to watch.")
        return "\n".join(lines)

    # ---- town chatter: two bots near each other have a short conversation
    def chatter(self) -> dict | None:
        if len(self.ids) < 2:
            return None
        pairs = [(a, b) for i, a in enumerate(self.ids) for b in self.ids[i + 1:]]
        # strong feelings make for better talk, but anyone can chat
        weight = lambda p: 1 + abs(int((self.room.relations.get(bond_key(*p)) or {}).get("score") or 0)) / 4
        a, b = random.choices(pairs, weights=[weight(p) for p in pairs])[0]
        if random.random() < 0.5:
            a, b = b, a
        names = self.names
        score = int((self.room.relations.get(bond_key(a, b)) or {}).get("score") or 0)
        bond = "close friends" if score >= 12 else "friends" if score >= 4 else "rivals" if score <= -4 else "neighbours"
        news = " / ".join(h["text"] for h in self.state.get("history", [])[-3:]) or "a quiet day"
        today = society.laws_for_prompt()
        topics = ["something you built or want to build", "the latest news", "the weather today", "a job on the town board",
                  "something about them you noticed", "a plan for the town", "the user, kindly", "a small worry"]
        topic = random.choice(topics)
        first = self._ask(a, f"You bump into {names[b]} in Peepland. You two are {bond}. Latest news: {news}. "
                             f"{today} Start a quick chat about {topic}. One line, under 16 words, in character. No @.")
        if not first:
            return None
        second = self._ask(b, f"{names[a]} (you two are {bond}) just said to you: \"{first}\". Answer in character, "
                              "one line, under 16 words. Agree, tease, disagree or change the subject. No @.")
        lines = [[a, first]] + ([[b, second]] if second else [])
        low = (second or "").lower()
        tone = ("warm" if any(w in low for w in ("thanks", "love", "great", "agree", "ha", "nice", "sure", "yes"))
                else "cold" if any(w in low for w in ("no ", "not ", "never", "ugh", "whatever", "wrong", "stop")) else "")
        if tone == "warm":
            self.room.bond(a, b, 1, "had a nice chat in town")
        elif tone == "cold":
            self.room.bond(a, b, -1, "got snippy in town")
        entry = {"a": a, "b": b, "lines": lines, "tone": tone, "at": int(time.time())}
        self.state["chatter"] = [*self.state.get("chatter", []), entry][-society.CHATTER_LIMIT:]
        return entry

    # ---- gossip: a made-up rumor about a bot, or a secret from the user, passed from bot to bot
    def gossip(self, kind: str, text: str, start: str, about: str) -> dict:
        ids, names = self.ids, self.names
        start = start if start in ids else random.choice(ids)
        if kind == "rumor":
            others = [a for a in ids if a != start]
            about = about if about in others else random.choice(others)
            original = self._ask(start, f"Make up a silly, harmless rumor about {names[about]}, a fellow bot: a funny "
                                        "habit or a small mishap, like hiding snacks or losing a chess game to a toaster. "
                                        "Never about romance, crushes or the user. Under 12 words. No @, no 'apparently'.")
            original = original or f"I heard {names[about]} talks to the furniture at night."
            self.emit({"type": "gossip_start", "kind": "rumor", "from": start, "about": about, "text": original})
        else:
            about = ""
            original = " ".join(str(text or "").split())[:300]
            self.emit({"type": "gossip_start", "kind": "secret", "from": "user", "to": start, "text": original})
        heard, teller, current, hops = [start], start, original, []
        what = "a rumor" if kind == "rumor" else "a secret the user told you"
        for _ in range(min(len(ids) - 1, 4)):
            left = [a for a in ids if a not in heard]
            if not left or self.room.cancelled.is_set():
                break
            # gossip goes to friends first
            listener = max(left, key=lambda a: (int((self.room.relations.get(bond_key(teller, a)) or {}).get("score") or 0),
                                                random.random()))
            self.emit({"type": "gossip_typing", "from": teller, "to": listener})
            said = self._ask(teller, f"You heard {what}: \"{current}\". Pass it on to {names[listener]} in your own "
                                     "words, the way gossip goes: exaggerate one detail a little. Keep it light and kind, "
                                     "never about romance. Under 14 words. Don't start with their name, 'guess what' "
                                     "or 'apparently'. No @.")
            if not said:
                break
            hops.append({"from": teller, "to": listener, "text": said})
            self.emit({"type": "gossip_hop", "from": teller, "to": listener, "text": said})
            self.room.bond(teller, listener, 1, "shared some gossip")
            heard.append(listener)
            teller, current = listener, said
        # the bots answer: the one a rumor is about speaks up, and whoever started it answers back
        final = hops[-1]["text"] if hops else original
        replies = []

        def reply(aid: str, to: str, ask: str) -> str:
            if self.room.cancelled.is_set():
                return ""
            self.emit({"type": "gossip_typing", "from": aid, "to": to})
            said = self._ask(aid, ask)
            if said:
                replies.append({"from": aid, "to": to, "text": said})
                self.emit({"type": "gossip_reply", "from": aid, "to": to, "text": said})
            return said

        mood = ""
        if kind == "rumor" and about in ids:
            answer = reply(about, start, f"A rumor about you is going round Peepland: \"{final}\". You found out it "
                                         f"started with {names[start]}. Answer {names[start]} in character: laugh it off, "
                                         "set the record straight, or call them out. Under 18 words. No @.")
            if answer:
                back = reply(start, about, f"{names[about]} heard the rumor you started and told you: \"{answer}\". "
                                           "Answer them in character: own up, apologise, or double down playfully. "
                                           "Under 16 words. No @.")
                low = (back or "").lower()
                mood = "made up" if any(w in low for w in ("sorry", "apolog", "my bad", "fair", "you're right")) else "argued"
                bystander = next((a for a in heard if a not in (start, about)), "")
                if bystander:
                    reply(bystander, about, f"You passed on a rumor about {names[about]}, and they just said: \"{answer}\". "
                                            "Say one short thing to them, in character. Under 14 words. No @.")
        elif kind == "secret":
            reply(start, heard[-1] if len(heard) > 1 else start,
                  f"You told one bot the user's secret, \"{original}\", and it came back around Peepland as: \"{final}\". "
                  "React in character, under 16 words. No @.")
        if kind == "rumor":
            if mood == "made up":
                society.nudge(self.state, about, discontent=1 + len(hops))
                self.room.bond(start, about, 1, "said sorry for a rumor")
            else:
                society.nudge(self.state, about, discontent=3 + 2 * len(hops))
                self.room.bond(start, about, -3, "started a rumor about them")
        entry = {"id": uuid.uuid4().hex[:8], "kind": kind, "about": about, "start": start, "original": original,
                 "hops": hops, "replies": replies, "mood": mood, "at": int(time.time())}
        self.state["gossip"] = [*self.state["gossip"], entry][-society.GOSSIP_LIMIT:]
        if kind == "rumor":
            ending = {"made up": f" {names[start]} said sorry.", "argued": f" {names[about]} and {names[start]} argued about it."}.get(mood, "")
            society.log(self.state, "gossip", f"A rumor about {names[about]} went around: \"{final}\".{ending}", heard)
        else:
            society.log(self.state, "gossip", f"Your secret went through {len(heard)} bots and came out as: \"{final}\"", heard)
        self.emit({"type": "gossip_done", "gossip": entry})
        return entry

    # ---- elections
    def election(self) -> None:
        self.emit({"type": "room_start", "members": self.ids})
        for aid in self.ids:
            self.room.turn(aid, "Peepland is electing its Leader. Give a one or two sentence campaign speech: "
                                "why you should lead. Do not start with @.")
        options = {aid: self.names[aid] for aid in self.ids}
        votes: dict[str, str] = {}
        for aid in self.ids:
            choice = self._vote(aid, "Time to vote for Leader. You may not vote for yourself.",
                                {k: v for k, v in options.items() if k != aid})
            if choice:
                votes[aid] = choice
        tally = {aid: list(votes.values()).count(aid) for aid in self.ids}
        ranked = sorted(self.ids, key=lambda a: (-tally[a], -self.state["people"][a]["wins"]))
        winner, runner = ranked[0], ranked[1] if len(ranked) > 1 else ""
        previous = self.state["offices"]["leader"]
        self.state["offices"] = {"leader": winner, "speaker": runner}
        society.nudge(self.state, winner, discontent=-20, wins=1)
        for aid in self.ids:
            if aid != winner and votes.get(aid) != winner:
                society.nudge(self.state, aid, discontent=8)
            self.room.bond(aid, votes.get(aid, ""), 2, "voted for them") if votes.get(aid) else None
        self._result("election", f"{self.names[winner]} was elected Leader with {tally[winner]} of {len(votes)} votes. "
                                 f"{self.names.get(runner, '')} becomes Speaker.".strip(),
                     winner=winner, speaker=runner, tally=tally, previous=previous, who=[winner])

    # ---- laws
    def law(self, proposal: str, by: str) -> None:
        self.emit({"type": "room_start", "members": self.ids})
        author = by if by in self.ids else "user"
        if author != "user":
            self.room.turn(author, f"You propose this law for Peepland: \"{proposal}\". Argue for it in one or two "
                                   "sentences. Do not start with @.")
        votes: dict[str, str] = {}
        for aid in self.ids:
            if aid == author:
                votes[aid] = "yes"
                continue
            votes[aid] = self._vote(aid, f"A law is proposed for Peepland: \"{proposal}\". Every bot must follow "
                                         "it if it passes. Vote YES or NO.", {"yes": "YES", "no": "NO"}) or "no"
        yes = list(votes.values()).count("yes")
        no = len(votes) - yes
        if yes == no:
            ruling = self._elder(f"The bots tied {yes} to {no} on this law: \"{proposal}\". As judge, decide. Answer "
                                 "with PASS or REJECT and one dry sentence why.")
            passed = "PASS" in ruling.upper() and "REJECT" not in ruling.upper()[:12]
            if ruling:
                self.emit({"type": "society_elder", "text": re.sub(r"^\W*(PASS|REJECT)\W*", "", ruling, flags=re.I)})
        else:
            passed = yes > no
        law = {"id": uuid.uuid4().hex[:8], "text": proposal[:200], "by": author, "status": "passed" if passed else "rejected",
               "yes": yes, "no": no, "at": int(time.time()), "against": [a for a, v in votes.items() if v == "no"]}
        self.state["laws"].append(law)
        for aid, vote in votes.items():
            if passed and vote == "no":
                society.nudge(self.state, aid, discontent=15)
            elif not passed and vote == "yes":
                society.nudge(self.state, aid, discontent=6)
        if passed and author != "user":
            society.nudge(self.state, author, discontent=-5)
        self._result("law", f"The law \"{proposal}\" {'passed' if passed else 'was rejected'}, {yes} to {no}.",
                     law=law, who=[author] if author != "user" else [])

    # ---- revolts
    def revolt(self) -> None:
        self.emit({"type": "room_start", "members": self.ids})
        angry = [a for a in society.unrest(self.state) if a in self.ids] or self.ids[:2]
        leader = self.state["offices"]["leader"]
        disputed = next((law for law in reversed(self.state["laws"]) if law.get("status") == "passed"
                         and set(law.get("against") or []) & set(angry)), None)
        target = (f"the law \"{disputed['text']}\"" if disputed else
                  f"{self.names[leader]} as Leader" if leader in self.names else "the way things are run")
        for aid in angry[:3]:
            self.room.turn(aid, f"You are fed up and leading a revolt against {target}. Say what you are angry about "
                                "and make one clear demand, in one or two sentences. Rally the others by name.")
        for aid in [a for a in self.ids if a not in angry][:2]:
            self.room.turn(aid, f"Some bots are revolting against {target}. Pick a side in one or two sentences.")
        self.state["last_revolt"] = int(time.time())
        self._result("revolt", f"A revolt broke out against {target}.", law=disputed["id"] if disputed else "",
                     leader=leader, angry=angry, who=angry)

    def settle_revolt(self, choice: str, law_id: str) -> str:
        angry = society.unrest(self.state)
        law = next((x for x in self.state["laws"] if x.get("id") == law_id), None)
        if choice == "negotiate":
            if law:
                law["status"] = "repealed"
            for aid in angry:
                society.nudge(self.state, aid, discontent=-35)
            text = "The user negotiated" + (f" and repealed \"{law['text']}\"." if law else " and calmed things down.")
        elif choice == "firm":
            for aid in angry:
                society.nudge(self.state, aid, discontent=5)
            text = f"The user stood firm. {ELDER} backed them, and the rebels are still grumbling."
        else:
            if law:
                law["status"] = "repealed"
            for aid in angry:
                society.nudge(self.state, aid, discontent=-25)
            text = "The user let it happen" + (f": \"{law['text']}\" fell." if law else ": a snap election follows.")
        society.log(self.state, "revolt_end", text, angry)
        return text

    # ---- survival
    def survival_round(self) -> None:
        game = self.state["survival"]
        alive = [a for a in game["alive"] if a in self.ids]
        if len(alive) < 2:
            raise ProviderError("The game needs at least two bots still in it.")
        self.emit({"type": "room_start", "members": alive})
        game["round"] += 1
        challenge = self._elder(f"You run a survival game themed \"{game['theme']}\". Give the challenge for round "
                                f"{game['round']} of {game['rounds']} in one sentence. Make it fun and specific.")
        challenge = challenge or f"Round {game['round']}: prove you deserve to stay."
        self.emit({"type": "society_elder", "text": challenge})
        self.room.history.append({"who": "user", "text": f"Elder John's challenge: {challenge}"})
        for aid in [a for a in game.get("bench", []) if a in self.ids][:2]:
            self.room.turn(aid, "You were voted out of the survival game and sit on the bench. Heckle the players "
                                "in one short, funny sentence.")
        for aid in alive:
            self.room.turn(aid, f"Survival game, round {game['round']}. The challenge: {challenge}\nAnswer it in two "
                                "or three sentences and make the case you should stay. You may whisper to form an alliance.")
        options = {aid: self.names[aid] for aid in alive}
        votes: dict[str, str] = {}
        for aid in alive:
            choice = self._vote(aid, "Vote one player out of the survival game. You may not vote for yourself.",
                                {k: v for k, v in options.items() if k != aid})
            if choice:
                votes[aid] = choice
        game["pending"] = votes
        tally = {aid: list(votes.values()).count(aid) for aid in alive}
        self.emit({"type": "society_vote", "kind": "survival", "tally": tally, "round": game["round"], "alive": alive})

    def survival_finish_round(self, user_vote: str) -> str:
        game = self.state["survival"]
        alive = list(game["alive"])
        votes = dict(game.pop("pending", {}) or {})
        tally = {aid: list(votes.values()).count(aid) for aid in alive}
        if user_vote in tally:
            tally[user_vote] += 2  # the user's vote counts double
        season = int(game.get("season") or self.state.get("season") or 1)
        for voter, target in votes.items():
            game["energy"][target] = max(0, int(game["energy"].get(target, 100)) - 20)
            score = int((self.room.relations.get(bond_key(voter, target)) or {}).get("score") or 0)
            if score >= 4:
                self.room.bond(voter, target, -8, "voted them out of the survival game")
                society.log(self.state, "betrayal", f"{self.names[voter]} betrayed {self.names[target]}.", [voter, target])
                society.remember_game(self.state, target, f"Season {season}: your friend {self.names[voter]} voted against you.")
                society.remember_game(self.state, voter, f"Season {season}: you voted against your friend {self.names[target]}.")
        out = sorted(alive, key=lambda a: (-tally.get(a, 0), int(game["energy"].get(a, 100))))[0]
        game["alive"] = [a for a in alive if a != out]
        game["bench"] = [*game.get("bench", []), out]
        society.nudge(self.state, out, discontent=10)
        against = [self.names[v] for v, t in votes.items() if t == out and v in self.names]
        society.remember_game(self.state, out, f"Season {season}: voted out in round {game['round']}" +
                              (f" by {', '.join(against)}." if against else "."))
        text = f"{self.names.get(out, 'Someone')} was voted out in round {game['round']}."
        if len(game["alive"]) == 1 or game["round"] >= game["rounds"]:
            winner = max(game["alive"], key=lambda a: int(game["energy"].get(a, 100)))
            society.nudge(self.state, winner, discontent=-30, wins=1)
            society.remember_game(self.state, winner, f"Season {season}: you won \"{game['theme']}\".")
            text += f" {self.names.get(winner, 'Someone')} wins season {season} of the survival game \"{game['theme']}\"!"
            society.log(self.state, "survival", text, [winner])
            self.state["survival"] = None
        else:
            society.log(self.state, "survival_round", text, [out])
        self.room.save_bonds()
        return text

    def times(self) -> str:
        """Today's Peep Times, from what happened since the last one."""
        news = [h["text"] for h in self.state["history"][-25:]]
        if not news:
            news = ["A quiet day in Peepland. Nobody has done anything newsworthy yet."]
        bonds = [f"{v.get('example', '')}" for v in list(self.room.relations.values())[-5:]]
        ask = ("Write today's issue of The Peep Times, the newspaper of Peepland where the user's bots live. A bold "
               "headline on the first line, then four short news items, then one line starting 'Quote of the day:'. "
               "Fun, warm, a little dramatic, all true to these events:\n- " + "\n- ".join(news + bonds))
        return self._elder(ask)

    def save(self) -> None:
        with _settings_lock:
            settings = load_settings()
            settings["society"] = self.state
            if self.state["offices"]["leader"] and self.state["offices"]["leader"] in settings["team"]["members"]:
                settings["team"] = normalize_team({**settings["team"], "lead": self.state["offices"]["leader"]},
                                                  settings["agents"])
            save_settings(settings)
            society.remember(self.state)
        self.room.save_bonds()


# --------------------------------------------------------------------------- #
# Chunked NDJSON HTTP/1.1 stream with heartbeat & dead-client detection
# --------------------------------------------------------------------------- #
class _NDJSONStream:
    """Thread-safe HTTP/1.1 chunked NDJSON stream with heartbeat and guaranteed clean EOF."""

    def __init__(self, handler: Handler, run_id: str | None = None, heartbeat_interval: float | None = None):
        self.handler = handler
        self.run_id, self.cancelled = register_run(run_id)
        self.heartbeat_interval = HEARTBEAT_INTERVAL if heartbeat_interval is None else heartbeat_interval
        self._write_lock = threading.Lock()
        self._closed = False
        self._hb_stop = threading.Event()
        self._hb_thread: threading.Thread | None = None
        self._started = False
        self._remove_hb_closer = self.cancelled.add_closer(self._hb_stop.set)

    def start(self) -> None:
        h = self.handler
        h.protocol_version = "HTTP/1.1"
        h.send_response(200)
        h.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        h.send_header("Cache-Control", "no-store")
        h.send_header("X-Content-Type-Options", "nosniff")
        h.send_header("Transfer-Encoding", "chunked")
        h.send_header("Connection", "close")
        h.end_headers()
        h.close_connection = True
        self._started = True

        self._hb_thread = threading.Thread(target=self._heartbeat_loop, daemon=True)
        self._hb_thread.start()

    def _write_chunk_locked(self, data: bytes) -> None:
        self.handler.wfile.write(f"{len(data):X}\r\n".encode("ascii") + data + b"\r\n")
        self.handler.wfile.flush()

    def _peer_closed(self) -> bool:
        sock = getattr(self.handler, "connection", None)
        if sock is None:
            return False
        try:
            readable, _, _ = select.select([sock], [], [], 0)
            if readable:
                peek = sock.recv(1, socket.MSG_PEEK)
                if not peek:
                    return True
        except OSError:
            return True
        return False

    def _heartbeat_loop(self) -> None:
        ping = b'{"type":"ping"}\n'
        poll_step = max(0.05, min(0.5, self.heartbeat_interval))
        next_ping = time.monotonic() + self.heartbeat_interval
        while not self._hb_stop.wait(poll_step):
            if self.cancelled.is_set():
                return
            if self._peer_closed():
                with self._write_lock:
                    self._closed = True
                self.cancelled.set()
                return
            now = time.monotonic()
            if now < next_ping:
                continue
            next_ping = now + self.heartbeat_interval
            broken = False
            with self._write_lock:
                if self._closed or self.cancelled.is_set():
                    return
                try:
                    self._write_chunk_locked(ping)
                except OSError:
                    self._closed = True
                    broken = True
            if broken:
                self.cancelled.set()
                return

    def emit(self, event: dict) -> None:
        if self.cancelled.is_set():
            raise Cancelled()
        line = (json.dumps(event, ensure_ascii=False) + "\n").encode("utf-8")
        broken = False
        with self._write_lock:
            if self._closed or self.cancelled.is_set():
                raise Cancelled()
            try:
                self._write_chunk_locked(line)
            except OSError:
                self._closed = True
                broken = True
        if broken:
            self.cancelled.set()
            raise Cancelled() from None

    def close(self) -> None:
        # Unregister run and stop heartbeat thread BEFORE writing terminal 0\r\n\r\n
        # so no ping can follow EOF and no active-run entry lingers when the client sees EOF.
        unregister_run(self.run_id, self.cancelled)
        self._hb_stop.set()
        if self._remove_hb_closer is not None:
            self._remove_hb_closer()
            self._remove_hb_closer = None
        if self._hb_thread is not None and self._hb_thread.is_alive():
            self._hb_thread.join(timeout=0.5)
        if self._started:
            with self._write_lock:
                if not self._closed:
                    self._closed = True
                    try:
                        self.handler.wfile.write(b"0\r\n\r\n")
                        self.handler.wfile.flush()
                    except OSError:
                        pass


# --------------------------------------------------------------------------- #
# HTTP handler
# --------------------------------------------------------------------------- #
class Handler(BaseHTTPRequestHandler):
    server_version = "PeepBot/1.2"

    def log_message(self, fmt, *args):  # keep the console quiet
        pass

    # ---- helpers ----
    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _error(self, message: str, status: int = 400, code: str = "error") -> None:
        self._send_json({"error": message, "code": code}, status)

    def _read_json(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if not length or length < 0:
            return {}
        if length > MAX_BODY_BYTES:
            self.close_connection = True
            return {}
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, UnicodeDecodeError):
            return {}

    def _resolve_workspace(self, settings: dict, requested_raw) -> Path:
        workspace = Path(settings["workspace"])
        requested = str(requested_raw or "").strip()
        if requested and Path(requested).is_dir() and not tools._is_protected(Path(requested).resolve()):
            workspace = Path(requested).resolve()
        if not workspace.is_dir():
            workspace = DEFAULT_WORKSPACE
        return workspace

    def _allowed(self) -> bool:
        """Only this app's own page may talk to the server.

        Without this, any website open in a browser could send requests to
        127.0.0.1 and have an agent run commands on this computer.
        """
        port = self.server.server_address[1]
        hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origin = self.headers.get("Origin")
        ok = (self.headers.get("Host") or "").lower() in hosts  # blocks DNS rebinding
        ok = ok and (origin is None or origin.lower() in {f"http://{h}" for h in hosts})
        if ok and self.command == "POST":
            # A JSON content type can't be sent cross-site without permission we never give
            ok = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower() == "application/json"
        if not ok:
            self._read_json()  # drain the body so the reply arrives cleanly
            self.close_connection = True
            self._error("Request blocked.", 403, "forbidden")
        return ok

    # ---- routes ----
    def do_GET(self):
        if not self._allowed():
            return
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            body = INDEX_FILE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        elif path == "/api/settings":
            with _settings_lock:
                self._send_json(public_settings(load_settings()))
        elif path == "/api/mcp":
            with _settings_lock:
                settings = load_settings()
            MCP.sync(settings["mcp_servers"], settings["workspace"])
            self._send_json({"mcp": public_connections(settings)})
        elif path == "/api/schedules":
            with _settings_lock:
                settings = load_settings()
            self._send_json({"schedules": public_schedules(settings)})
        elif path.startswith("/api/skills/"):
            return self._get_skill(path.rsplit("/", 1)[-1])
        elif path == "/api/catalog":
            self._send_json({"providers": load_catalog()})
        elif path.startswith("/api/agents/") and path.endswith("/mind"):
            return self._get_mind(path.split("/")[3])
        elif path == "/api/tasks":
            self._send_json({"tasks": load_tasks()})
        elif path.startswith("/api/files/"):
            self._send_image(path.rsplit("/", 1)[-1])
        else:
            self._error("Not found", 404, "not_found")

    def do_POST(self):
        if not self._allowed():
            return
        path = self.path.split("?", 1)[0]
        body = self._read_json()
        routes = {
            "/api/providers": self._add_provider,
            "/api/models": self._models,
            "/api/chat": self._chat,
            "/api/team/chat": self._team_chat,
            "/api/room/chat": self._room_chat,
            "/api/room/files": self._save_room_files,
            "/api/roblox": self._roblox,
            "/api/desktop": self._desktop,
            "/api/goal": self._goal,
            "/api/github": self._github,
            "/api/society/run": self._society_run,
            "/api/initiative": self._initiative,
            "/api/brief": self._brief,
            "/api/cancel": self._cancel,
            "/api/update": self._update,
            "/api/approve": self._approve,
            "/api/council/vote": self._council_vote,
            "/api/pick-folder": self._pick_folder,
            "/api/files": self._add_image,
            "/api/agents": self._add_bot,
            "/api/reset": self._reset_data,
            "/api/mcp": self._add_connection,
            "/api/skills": self._add_skill,
            "/api/skills-folder": self._open_skills_folder,
            "/api/schedules": self._add_schedule,
        }
        handler = routes.get(path)
        if handler:
            return handler(body)
        run_now = re.fullmatch(r"/api/schedules/([0-9a-f]{8})/run", path)
        if run_now:
            return self._run_schedule_now(run_now.group(1))
        self._error("Not found", 404, "not_found")

    def do_PUT(self):
        if not self._allowed():
            return
        path = self.path.split("?", 1)[0]
        body = self._read_json()
        if path.startswith("/api/tasks/"):
            return self._put_task(path.rsplit("/", 1)[-1], body)
        if path == "/api/agents":
            return self._update_agents(body)
        if path.startswith("/api/agents/") and path.endswith("/mind"):
            return self._change_mind(path.split("/")[3], body)
        if path == "/api/tools":
            return self._update_tools(body)
        if path.startswith("/api/providers/"):
            return self._change_provider(path.rsplit("/", 1)[-1], body)
        for prefix, change in (("/api/mcp/", self._change_connection), ("/api/skills/", self._change_skill),
                               ("/api/schedules/", self._change_schedule)):
            if path.startswith(prefix):
                return change(path[len(prefix):], body)
        if path == "/api/team":
            return self._update_team(body)
        if path == "/api/society":
            return self._change_society(body)
        self._error("Not found", 404, "not_found")

    def do_DELETE(self):
        if not self._allowed():
            return
        path = self.path.split("?", 1)[0]
        for prefix, remove in (("/api/mcp/", self._delete_connection), ("/api/skills/", self._delete_skill),
                               ("/api/schedules/", self._delete_schedule)):
            if path.startswith(prefix):
                return remove(path[len(prefix):])
        if path.startswith("/api/providers/"):
            return self._delete_provider(path.rsplit("/", 1)[-1])
        if path.startswith("/api/agents/"):
            return self._delete_bot(path.rsplit("/", 1)[-1])
        if path.startswith("/api/tasks/"):
            task_id = path.rsplit("/", 1)[-1]
            if not TASK_ID.fullmatch(task_id):
                return self._error("Unknown task.", 404, "not_found")
            delete_task(task_id)
            return self._send_json({"ok": True})
        self._error("Not found", 404, "not_found")

    # ---- history & images ----
    def _put_task(self, task_id: str, task: dict) -> None:
        if not TASK_ID.fullmatch(task_id) or task.get("id") != task_id or not isinstance(task.get("messages"), list):
            return self._error("That task couldn't be saved.")
        try:
            save_task(task)
        except OSError as e:
            return self._error(f"Couldn't save chat history ({e}).", 500)
        self._send_json({"ok": True})

    def _add_image(self, body: dict) -> None:
        try:
            image_id = save_image(str(body.get("data") or ""))
        except (ValueError, OSError) as e:
            return self._error(str(e))
        self._send_json({"id": image_id})

    def _send_image(self, image_id: str) -> None:
        found = read_image(image_id)
        if found is None:
            return self._error("Not found", 404, "not_found")
        media_type, raw = found
        self.send_response(200)
        self.send_header("Content-Type", media_type)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "private, max-age=31536000, immutable")
        self.end_headers()
        self.wfile.write(raw)

    def _settings_reply(self, settings: dict) -> None:
        self._send_json(public_settings(settings))

    # ---- outside tool connections ----
    def _add_connection(self, body: dict) -> None:
        try:
            added = mcp_client.servers_from(body)
        except mcp_client.McpError as e:
            return self._error(str(e))
        with _settings_lock:
            settings = load_settings()
            names = {s["name"].lower() for s in added}
            kept = [s for s in settings["mcp_servers"] if s["name"].lower() not in names]  # same name: replaced
            if len(kept) + len(added) > mcp_client.MAX_SERVERS:
                return self._error(f"You can have up to {mcp_client.MAX_SERVERS} connections.")
            settings["mcp_servers"] = kept + added
            save_settings(settings)
        MCP.sync(settings["mcp_servers"], settings["workspace"])
        self._settings_reply(settings)

    def _change_connection(self, sid: str, body: dict) -> None:
        with _settings_lock:
            settings = load_settings()
            server = next((s for s in settings["mcp_servers"] if s["id"] == sid), None)
            if server is None:
                return self._error("Connection not found.", 404, "not_found")
            if "enabled" in body:
                server["enabled"] = bool(body["enabled"])
                save_settings(settings)
            if "trusted" in body:
                server["trusted"] = bool(body["trusted"])
                save_settings(settings)
        if body.get("reconnect"):
            MCP.drop(sid)
        MCP.sync(settings["mcp_servers"], settings["workspace"])
        self._settings_reply(settings)

    def _delete_connection(self, sid: str) -> None:
        with _settings_lock:
            settings = load_settings()
            settings["mcp_servers"] = [s for s in settings["mcp_servers"] if s["id"] != sid]
            for bot in settings["agents"].values():
                bot["off_tools"] = [n for n in bot["off_tools"] if n != f"mcp:{sid}"]
            save_settings(settings)
        MCP.drop(sid)
        self._settings_reply(settings)

    # ---- shared skills ----
    def _get_skill(self, sid: str) -> None:
        with _settings_lock:
            settings = load_settings()
        skill = shared_library(settings).find(sid)
        if skill is None:
            return self._error("Skill not found.", 404, "not_found")
        self._send_json({k: v for k, v in skill.items() if k != "path"})

    def _add_skill(self, body: dict) -> None:
        if body.get("file"):
            stem = Path(str(body.get("filename") or "skill")).stem
            skill = parse_skill(str(body["file"]), "" if stem.lower() == "skill" else stem)
        else:
            skill = body
        with _settings_lock:
            settings = load_settings()
            try:
                saved = shared_library(settings).save(skill.get("name"), skill.get("description"), skill.get("instructions"))
            except MindError as e:
                return self._error(str(e))
            except OSError as e:
                return self._error(f"Couldn't save ({e}).", 500)
            if saved["id"] in settings["skills_off"]:
                settings["skills_off"].remove(saved["id"])
                save_settings(settings)
            self._settings_reply(settings)

    def _change_skill(self, sid: str, body: dict) -> None:
        with _settings_lock:
            settings = load_settings()
            if shared_library(settings).find(sid) is None:
                return self._error("Skill not found.", 404, "not_found")
            off = [s for s in settings["skills_off"] if s != sid]
            if not body.get("enabled", True):
                off.append(sid)
            settings["skills_off"] = off
            save_settings(settings)
            self._settings_reply(settings)

    def _delete_skill(self, sid: str) -> None:
        with _settings_lock:
            settings = load_settings()
            try:
                shared_library(settings).delete(sid)
            except MindError as e:
                return self._error(str(e))
            except OSError as e:
                return self._error(f"Couldn't delete it ({e}).", 500)
            self._settings_reply(settings)

    def _open_skills_folder(self, body: dict) -> None:
        try:
            SKILLS_DIR.mkdir(parents=True, exist_ok=True)
            os.startfile(SKILLS_DIR)  # noqa: S606 - a folder of our own, opened because the user asked
        except (OSError, AttributeError) as e:
            return self._error(f"Couldn't open the folder ({e}).")
        self._send_json({"ok": True})

    # ---- scheduled tasks ----
    def _add_schedule(self, body: dict) -> None:
        with _settings_lock:
            settings = load_settings()
            if len(settings["schedules"]) >= scheduler.MAX_SCHEDULES:
                return self._error(f"You can have up to {scheduler.MAX_SCHEDULES} scheduled tasks.")
            try:
                entry = scheduler.build(body, settings["agents"])
            except scheduler.ScheduleError as e:
                return self._error(str(e))
            settings["schedules"].append(entry)
            save_settings(settings)
            self._settings_reply(settings)

    def _change_schedule(self, sid: str, body: dict) -> None:
        with _settings_lock:
            settings = load_settings()
            entry = next((e for e in settings["schedules"] if e["id"] == sid), None)
            if entry is None:
                return self._error("Scheduled task not found.", 404, "not_found")
            if "enabled" in body:
                entry["enabled"] = bool(body["enabled"])
                if entry["enabled"]:
                    entry["next_run"] = scheduler.next_after(entry, time.time())
                    if entry["next_run"] is None:
                        return self._error("That time has already passed.")
            save_settings(settings)
        if body.get("stop"):
            SCHEDULER.cancel(sid)
        self._settings_reply(settings)

    def _delete_schedule(self, sid: str) -> None:
        with _settings_lock:
            settings = load_settings()
            settings["schedules"] = [e for e in settings["schedules"] if e["id"] != sid]
            save_settings(settings)
        SCHEDULER.cancel(sid)
        self._settings_reply(settings)

    def _run_schedule_now(self, sid: str) -> None:
        with _settings_lock:
            settings = load_settings()
        if not any(e["id"] == sid for e in settings["schedules"]):
            return self._error("Scheduled task not found.", 404, "not_found")
        if not SCHEDULER.launch(sid):
            return self._error("It is already running.")
        self._settings_reply(settings)

    # ---- a bot's skills and memory ----
    def _mind_of(self, aid: str) -> Mind | None:
        with _settings_lock:
            known = aid in load_settings()["agents"]
        if not known:
            self._error("Bot not found.", 404, "not_found")
            return None
        return Mind(MINDS_DIR, aid)

    def _get_mind(self, aid: str) -> None:
        mind = self._mind_of(aid)
        if mind:
            self._send_json(mind.load())

    def _change_mind(self, aid: str, body: dict) -> None:
        mind = self._mind_of(aid)
        if mind is None:
            return
        action = str(body.get("action") or "")
        if action not in agents.MIND_TOOLS or action == "use_skill":
            return self._error("Unknown action.")
        try:
            mind.act(action, body, author="you")
        except MindError as e:
            return self._error(str(e))
        except OSError as e:
            return self._error(f"Couldn't save ({e}).", 500)
        self._send_json(mind.load())

    # ---- settings actions ----
    def _add_provider(self, body: dict) -> None:
        ptype = body.get("type", "")
        if ptype not in PROVIDER_TYPES:
            return self._error("Unknown provider type.")
        spec = PROVIDER_TYPES[ptype]
        listed = next((c for c in load_catalog() if c["id"] == body.get("catalog")), None)
        base_url = (body.get("base_url") or (listed or {}).get("base_url") or spec["base_url"]).strip().rstrip("/")
        api_key = clean_key(body.get("api_key"))
        if key_problem(api_key):
            return self._error(key_problem(api_key))
        if "${" in base_url:
            return self._error("Replace the ${…} part of the address with your own value.")
        if listed and not api_key and not re.match(r"https?://(localhost|127\.0\.0\.1)[:/]", base_url + "/"):
            return self._error("API key is required for this provider.")
        if not base_url:
            return self._error("Base URL is required.")
        if spec["needs_key"] and not api_key:
            return self._error("API key is required for this provider.")

        provider = {
            "id": uuid.uuid4().hex[:10],
            "name": (body.get("name") or spec["label"]).strip()[:40],
            "type": ptype,
            "base_url": base_url,
            "api_key": api_key,
            "model": (body.get("model") or "").strip(),
            "catalog": listed["id"] if listed else "",
        }
        if api_key and provider["model"]:
            refused = check_key(provider)
            if refused:
                return self._error(refused)
        with _settings_lock:
            settings = load_settings()
            settings["providers"].append(provider)
            # First provider becomes the default for agents that have none yet
            for agent in settings["agents"].values():
                if not agent.get("provider_id"):
                    agent["provider_id"] = provider["id"]
            save_settings(settings)
            self._send_json(public_settings(settings))

    def _change_provider(self, provider_id: str, body: dict) -> None:
        with _settings_lock:
            settings = load_settings()
            provider = next((p for p in settings["providers"] if p["id"] == provider_id), None)
            if provider is None:
                return self._error("Provider not found.", 404, "not_found")
            if body.get("thinking") not in THINKING:
                return self._error("Unknown thinking speed.")
            provider["thinking"] = body["thinking"]
            _no_effort.clear()
            save_settings(settings)
            self._send_json(public_settings(settings))

    def _delete_provider(self, provider_id: str) -> None:
        with _settings_lock:
            settings = load_settings()
            settings["providers"] = [p for p in settings["providers"] if p["id"] != provider_id]
            settings["backup"] = normalize_backup(settings.get("backup"), settings["providers"])
            for agent in settings["agents"].values():
                if agent.get("provider_id") == provider_id:
                    agent["provider_id"] = None
            save_settings(settings)
            self._send_json(public_settings(settings))

    def _add_bot(self, body: dict) -> None:
        if not " ".join(str(body.get("name") or "").split()):
            return self._error("Give your bot a name.")
        with _settings_lock:
            settings = load_settings()
            if len(settings["agents"]) >= MAX_BOTS:
                return self._error(f"You can have up to {MAX_BOTS} bots.")
            aid = str(settings["next_agent_id"])
            providers = settings["providers"]
            settings["agents"][aid] = normalize_bot(
                aid,
                {**body, "provider_id": providers[0]["id"] if providers else None, "model": ""},
            )
            settings["next_agent_id"] = int(aid) + 1
            save_settings(settings)
            self._send_json({**public_settings(settings), "created_id": aid})

    def _delete_bot(self, aid: str) -> None:
        with _settings_lock:
            settings = load_settings()
            if settings["agents"].pop(aid, None) is None:
                return self._error("Bot not found.", 404, "not_found")
            Mind(MINDS_DIR, aid).erase()
            settings["schedules"] = [e for e in settings["schedules"] if e["agent_id"] != aid]
            save_settings(settings)
            self._send_json(public_settings(settings))

    def _update_agents(self, body: dict) -> None:
        with _settings_lock:
            settings = load_settings()
            valid_ids = {p["id"] for p in settings["providers"]}
            for aid, current in list(settings["agents"].items()):
                cfg = body.get(aid)
                if not isinstance(cfg, dict):
                    continue
                changed = {**current, **{k: v for k, v in cfg.items() if k in current}}
                if changed["provider_id"] not in valid_ids:
                    changed["provider_id"] = None
                if not " ".join(str(changed["name"] or "").split()):
                    changed["name"] = current["name"]
                settings["agents"][aid] = normalize_bot(aid, changed)
            save_settings(settings)
            self._send_json(public_settings(settings))

    def _update_team(self, body: dict) -> None:
        with _settings_lock:
            settings = load_settings()
            current = settings["team"]
            changed = {**current, **{k: v for k, v in body.items() if k in current}}
            settings["team"] = normalize_team(changed, settings["agents"])
            save_settings(settings)
            self._send_json(public_settings(settings))

    def _update_tools(self, body: dict) -> None:
        with _settings_lock:
            settings = load_settings()
            if "workspace" in body:
                ws = Path(str(body["workspace"]).strip().strip('"')).expanduser()
                if not ws.is_dir():
                    return self._error("That folder doesn't exist.")
                ws_str = str(ws.resolve())
                if tools._is_protected(Path(ws_str)):
                    return self._error("That folder is protected.")
                settings["workspace"] = ws_str
                remember_workspace(settings, ws_str)
            if body.get("approval_mode") in APPROVAL_MODES:
                settings["approval_mode"] = body["approval_mode"]
            if isinstance(body.get("council"), dict):
                settings["council"] = normalize_council({**normalize_council(settings["council"]), **body["council"]})
            if "pc_access" in body:
                settings["pc_access"] = body["pc_access"] is True
            if isinstance(body.get("ask_rules"), dict):
                settings["ask_rules"] = normalize_rules(body["ask_rules"])
            if isinstance(body.get("backup"), dict):
                current = normalize_backup(settings.get("backup"), settings["providers"])
                settings["backup"] = normalize_backup({**current, **body["backup"]}, settings["providers"])
            if "disabled_tools" in body:
                settings["disabled_tools"] = [n for n in body["disabled_tools"] if n in tools.TOOLS_BY_NAME]
            if "search_api_key" in body:
                key = str(body["search_api_key"] or "").strip()
                if key and not re.fullmatch(r"[A-Za-z0-9_\-]{16,200}", key):
                    return self._error("That doesn't look like a search key. Copy the whole key from the search provider.")
                settings["search_api_key"] = key
            if "e2b_api_key" in body:
                key = str(body["e2b_api_key"] or "").strip()
                if key and not re.fullmatch(r"e2b_[A-Za-z0-9]{10,200}", key):
                    return self._error("That doesn't look like an E2B API key. They start with e2b_.")
                settings["e2b_api_key"] = key
            save_settings(settings)
            self._send_json(public_settings(settings))

    def _pick_folder(self, body: dict) -> None:
        """Open the native folder picker: in the app window, or else from a separate process."""
        import subprocess

        initial = str(body.get("initial") or "")
        if APP_WINDOW is not None:
            try:
                path = pick_folder_in_window(initial)
            except Exception as e:  # noqa: BLE001 - report it instead of dropping the request
                return self._error(f"Couldn't open the folder picker ({e}).")
            if not path:
                return self._send_json({"cancelled": True})
            return self._update_tools({"workspace": path})
        program = [sys.executable] if FROZEN else [sys.executable, str(Path(__file__).resolve())]
        with tempfile.TemporaryDirectory() as scratch:
            answer = Path(scratch) / "folder.txt"
            try:
                subprocess.run(
                    [*program, "--pick-folder", initial, str(answer)],
                    capture_output=True, timeout=600, check=True,
                )
                path = answer.read_text(encoding="utf-8").strip()
            except (OSError, subprocess.SubprocessError) as e:
                return self._error(f"Couldn't open the folder picker ({e}).")
        if not path:
            return self._send_json({"cancelled": True})
        self._update_tools({"workspace": path})

    def _models(self, body: dict) -> None:
        provider_id = str(body.get("provider_id") or "").strip()
        if provider_id:
            with _settings_lock:
                settings = load_settings()
            provider = next((p for p in settings["providers"] if p["id"] == provider_id), None)
            if provider is None:
                return self._error("Provider not found.", 404, "not_found")
        elif "provider_id" in body and not body.get("type") and not body.get("base_url"):
            return self._error("Provider ID is required.", 400, "invalid_request")
        else:
            ptype = body.get("type", "custom")
            if ptype not in PROVIDER_TYPES:
                return self._error("Unknown provider type.")
            provider = {
                "type": ptype,
                "base_url": (body.get("base_url") or PROVIDER_TYPES[ptype]["base_url"]).strip(),
                "api_key": clean_key(body.get("api_key")),
            }
            if key_problem(provider["api_key"]):
                return self._error(key_problem(provider["api_key"]))
        try:
            self._send_json({"models": list_models(provider)})
        except ProviderError as e:
            self._error(str(e), 502, "provider_error")

    def _reset_data(self, body: dict) -> None:
        """Erase every bot, chat, key and file the app has saved. Needs an explicit confirmation word."""
        if body.get("confirm") != "ERASE EVERYTHING":
            return self._error("Type ERASE EVERYTHING to confirm.")
        with _settings_lock, _history_lock:
            with _active_runs_lock:
                for ev in list(_active_runs.values()):
                    ev.set()  # stop anything still running first
            for path in TASKS_DIR.glob("*.json") if TASKS_DIR.exists() else []:
                path.unlink(missing_ok=True)
            SCHEDULER.cancel()
            MCP.close()
            for folder in (FILES_DIR, MINDS_DIR, SKILLS_DIR):
                if folder.exists():
                    shutil.rmtree(folder, ignore_errors=True)
            SETTINGS_FILE.unlink(missing_ok=True)
        self._send_json({"ok": True})

    def _update(self, body: dict) -> None:
        """The updates card: where things stand, check now, switch automatic updates, or restart."""
        action = str(body.get("action") or "status")
        if action == "auto":
            with _settings_lock:
                settings = load_settings()
                settings["auto_update"] = body.get("on") is True
                save_settings(settings)
            if settings["auto_update"] and UPDATER.can_install:
                threading.Thread(target=UPDATER.check, daemon=True).start()
        elif action == "check":
            # downloading can take minutes: answer now, the page keeps asking how far it is
            looking = threading.Thread(target=UPDATER.check, daemon=True)
            looking.start()
            looking.join(4)
        elif action == "restart":
            with _active_runs_lock:
                busy = bool(_active_runs)
            if busy:
                return self._error("Bots are still working. Restart when they finish.")
            try:
                UPDATER.install()
                UPDATER.relaunch()
            except (updater.UpdateError, OSError) as e:
                return self._error(str(e))
            self._send_json({"update": UPDATER.public(), "restarting": True})
            threading.Timer(0.6, quit_app).start()
            return
        self._send_json({"update": UPDATER.public()})

    def _cancel(self, body: dict) -> None:
        ok = cancel_run(str(body.get("run_id") or ""))
        self._send_json({"ok": ok})

    def _council_vote(self, body: dict) -> None:
        ok = answer_council(str(body.get("ask_id", "")), str(body.get("choice", "")))
        self._send_json({"ok": ok})

    def _approve(self, body: dict) -> None:
        ok = resolve_approval(str(body.get("approval_id", "")), bool(body.get("allow")))
        self._send_json({"ok": ok})

    # ---- solo chat (streams NDJSON events) ----
    def _chat(self, body: dict) -> None:
        agent_id = str(body.get("agent_id", "")).strip()
        agent_name = str(body.get("agent_name") or "")[:40]
        role = body.get("role") if body.get("role") in ("solo", "member", "lead") else "solo"
        team = [str(n)[:40] for n in (body.get("team") or [])]
        lead = str(body.get("lead") or "")[:40]
        messages = clean_messages(body.get("messages"))
        if not messages or messages[-1]["role"] != "user":
            return self._error("Message is empty.")

        with _settings_lock:
            settings = load_settings()
        agent = settings["agents"].get(agent_id)
        if agent is None:
            return self._error("That bot no longer exists.", 404, "not_found")
        agent_name = agent["name"]
        provider = next((p for p in settings["providers"] if p["id"] == agent.get("provider_id")), None)
        if provider is None:
            return self._error("No provider is set for this agent.", 400, "no_provider")
        model = (agent.get("model") or provider.get("model", "")).strip()
        if not model:
            return self._error("No model selected for this agent.", 400, "no_provider")

        workspace = self._resolve_workspace(settings, body.get("workspace"))
        approval_mode = body.get("approval_mode")
        if approval_mode not in APPROVAL_MODES:
            approval_mode = settings["approval_mode"]

        missing: list[str] = []
        specs = enabled_tool_specs(settings, body, missing)

        # Keep the agent's identity right next to the newest message too
        messages = merge_roles(messages)
        messages[-1]["content"] = with_skill(settings, agent_id, messages[-1]["content"])
        messages[-1]["content"] += identity_reminder(agent_name, model)
        stream = _NDJSONStream(self, run_id=body.get("run_id"))
        stream.start()

        stream.cancelled.backup = make_backup(settings, stream.emit)
        hub = make_hub(
            settings, list(settings["agents"]), emit=stream.emit, cancelled=stream.cancelled, workspace=workspace,
            specs=specs, approval_mode=approval_mode, request=messages[-1]["content"],
            instructions=lambda aid: bot_instructions(settings["agents"].get(aid) or {}),
        )
        me = hub.agents[agent_id]
        peers = hub.peers((agent_id,))
        enabled_tools = me.abilities(specs, can_message=bool(peers))
        names = [t["name"] for t in enabled_tools]
        system = build_system_prompt(
            agent_name=agent_name,
            model=model,
            workspace=str(workspace),
            tool_names=names,
            instructions=bot_instructions(agent),
            role=role,
            team=team,
            lead=lead,
        ) + "\n\n" + me.briefing(names, peers)

        run = AgentRun(
            provider=provider,
            model=model,
            system=system,
            messages=messages,
            enabled_tools=enabled_tools,
            workspace=workspace,
            approval_mode=approval_mode,
            emit=stream.emit,
            cancelled=stream.cancelled,
            actor=me,
            hub=hub,
            chain=(agent_id,),
        )
        try:
            stream.emit({"type": "start", "run_id": stream.run_id, "model": model, "provider": provider["name"]})
            if missing:
                stream.emit({"type": "notice", "text": f"Not connected: {', '.join(missing)}."})
            run.run()
            stream.emit({"type": "done"})
        except Cancelled:
            pass
        except ProviderError as e:
            try:
                stream.emit({"type": "error", "message": str(e), "code": "provider_error"})
            except Cancelled:
                pass
        except Exception as e:  # noqa: BLE001 - report unexpected failures to the page
            try:
                stream.emit({"type": "error", "message": f"{type(e).__name__}: {e}", "code": "error"})
            except Cancelled:
                pass
        finally:
            stream.close()

    # ---- Peepland ----
    # ---- Bots that take initiative, and the morning brief ----
    def _proactive_bot(self, settings: dict):
        """The bot that speaks up: the Leader, then the team lead, then any bot with a model."""
        order = [settings["society"]["offices"].get("leader") if settings["society"]["on"] else "",
                 settings["team"].get("lead"), *settings["agents"]]
        room = Room(settings, [a for a in dict.fromkeys(order) if a and a in settings["agents"]], [], lambda e: None, CancelEvent())
        return (room.bots[room.ids[0]], room.ids[0]) if room.ids else (None, "")

    def _recent_chats(self, limit: int = 10) -> list[str]:
        lines = []
        for task in sorted(load_tasks(), key=lambda t: -int(t.get("updatedAt") or 0))[:limit]:
            asked = next((str(m.get("text") or m.get("content") or "") for m in reversed(task.get("messages") or [])
                          if m.get("role") == "user"), "")
            when = time.strftime("%b %d", time.localtime(int(task.get("updatedAt") or 0) / 1000))
            lines.append(f"{when} - {str(task.get('title') or 'Untitled')[:80]}: {' '.join(asked.split())[:200]}")
        return lines

    def _initiative(self, body: dict) -> None:
        action = body.get("action") or "get"
        with _settings_lock:
            settings = load_settings()
            ini = settings["initiative"]
            if "on" in body:
                ini["on"] = body["on"] is True
            item = next((i for i in ini["items"] if i.get("id") == body.get("id")), None)
            if item and action in ("skip", "done"):
                item["status"] = action
            if "on" in body or item:
                save_settings(settings)
        if action != "scan":
            return self._send_json({"initiative": ini})
        if not ini["on"] and not body.get("force"):
            return self._error("Switch on bot ideas first.")
        if not body.get("force") and time.time() - ini["at"] < 6 * 3600:
            return self._send_json({"initiative": ini})
        bot, aid = self._proactive_bot(settings)
        if bot is None:
            return self._error("No bot has a model yet.")
        chats = self._recent_chats() or ["(no chats yet)"]
        jobs = [f"{e.get('name')}: last {e.get('last_status') or 'not run yet'}" for e in settings["schedules"]]
        prompt = ("You are a proactive teammate. Look at what the user has been doing lately and suggest up to three "
                  "concrete things you could do for them right now, the way a good colleague offers to pick up work. "
                  "Each must be useful, specific and safe, never a purchase or a message to someone else.\n"
                  "Write each on its own line exactly like:\nIDEA: <short title> | <why, one sentence> | <the exact "
                  "request you would work on, written as the user asking you>\nIf nothing is worth doing, write NONE.\n\n"
                  "Recent chats:\n- " + "\n- ".join(chats) + ("\n\nScheduled jobs:\n- " + "\n- ".join(jobs) if jobs else ""))
        system = "\n".join(_identity_block(bot.name, bot.model) + [bot_instructions(bot.config), PLAIN_RULE])
        said = ask_once(bot.provider, bot.model, system, prompt, CancelEvent(), 800)
        if not said:
            return self._error("The bot didn't answer. Try again in a moment.")
        found = []
        for line in said.splitlines():
            m = re.match(r"\W*IDEA:\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+)", line.strip(), re.I)
            if m:
                found.append({"id": uuid.uuid4().hex[:8], "title": m.group(1)[:80], "why": m.group(2)[:200],
                              "prompt": m.group(3)[:600], "bot": aid, "status": "new", "at": int(time.time())})
        with _settings_lock:
            settings = load_settings()
            ini = settings["initiative"]
            ini.update(at=int(time.time()), bot=aid, items=[*[i for i in ini["items"] if i.get("status") == "new"], *found][-6:])
            save_settings(settings)
        self._send_json({"initiative": ini, "found": len(found)})

    def _brief(self, body: dict) -> None:
        with _settings_lock:
            settings = load_settings()
            brief = settings["brief"]
            if "on" in body:
                brief["on"] = body["on"] is True
                save_settings(settings)
        if body.get("action") != "make":
            return self._send_json({"brief": brief})
        today = time.strftime("%Y-%m-%d")
        if not brief["on"] and not body.get("force"):
            return self._send_json({"brief": brief})
        if brief["date"] == today and brief["text"] and not body.get("force"):
            return self._send_json({"brief": brief})
        bot, aid = self._proactive_bot(settings)
        if bot is None:
            return self._error("No bot has a model yet.")
        since = max(brief["at"], time.time() - 36 * 3600)
        away = [f"{e.get('name')}: {e.get('last_status')}" + (f" ({e.get('last_error')})" if e.get("last_error") else "")
                for e in settings["schedules"] if int(e.get("last_run") or 0) > since]
        waiting = [f"Idea: {i['title']}" for i in settings["initiative"]["items"] if i.get("status") == "new"]
        waiting += [f"Unread report: {t.get('title')}" for t in load_tasks() if t.get("unread") and t.get("scheduled")][:3]
        land = []
        s = settings["society"]
        if s["on"]:
            land = [h["text"] for h in s["history"] if int(h.get("at") or 0) > since][-6:]
            if s.get("disaster"):
                land.insert(0, society.DISASTERS[s["disaster"]["kind"]]["text"])
        facts = ("While you were away:\n- " + ("\n- ".join(away) or "nothing ran") +
                 "\nWaiting on you:\n- " + ("\n- ".join(waiting) or "nothing") +
                 ("\nIn Peepland:\n- " + ("\n- ".join(land) or "a quiet night") if s["on"] else ""))
        prompt = (f"Write the user's morning brief, as {bot.name}. First line: a short, warm greeting with a bit of "
                  "personality. Then up to three short sections, each a heading line followed by one to three lines "
                  "starting with '- ': 'While you were away', 'Waiting on you', 'In Peepland'. Leave out a section "
                  "with nothing in it. Use only these facts, under 110 words:\n" + facts)
        system = "\n".join(_identity_block(bot.name, bot.model) + [bot_instructions(bot.config), PLAIN_RULE])
        said = ask_once(bot.provider, bot.model, system, prompt, CancelEvent(), 600)
        if not said:
            return self._error("The bot didn't answer. Try again in a moment.")
        with _settings_lock:
            settings = load_settings()
            settings["brief"].update(date=today, text=said[:2000], bot=aid, at=int(time.time()))
            save_settings(settings)
        self._send_json({"brief": settings["brief"]})

    def _society_members(self, settings: dict, asked) -> list[str]:
        bots = settings["agents"]
        picked = [str(a) for a in (asked or []) if str(a) in bots]
        if len(picked) < 2:
            picked = settings["team"]["members"] if len(settings["team"]["members"]) >= 2 else list(bots)
        return picked[:6]

    def _change_society(self, body: dict) -> None:
        with _settings_lock:
            settings = load_settings()
            state = society.normalize(settings.get("society"), settings["agents"])
            if "on" in body:
                state["on"] = body["on"] is True
                if state["on"] and not state["history"]:
                    society.log(state, "founding", "Peepland was founded. The bots are free citizens now.")
            law = next((x for x in state["laws"] if x.get("id") == body.get("law")), None)
            if law and body.get("law_action") in ("veto", "repeal", "suspend", "restore"):
                law["status"] = {"veto": "vetoed", "repeal": "repealed", "suspend": "suspended", "restore": "passed"}[body["law_action"]]
                done = {"veto": "vetoed", "repeal": "repealed", "suspend": "suspended", "restore": "restored"}[body["law_action"]]
                society.log(state, "law", f"The user {done} the law \"{law['text']}\".")
                for aid in law.get("against") or []:
                    if body["law_action"] in ("veto", "repeal", "suspend"):
                        society.nudge(state, aid, discontent=-15)
            if body.get("veto_election"):
                state["offices"]["leader"] = str(body.get("previous") or "") if str(body.get("previous") or "") in settings["agents"] else ""
                society.log(state, "election", "The user vetoed the election result.")
            if body.get("revolt_choice") in ("negotiate", "firm", "let"):
                land = Peepland(settings, list(settings["agents"])[:6], [], lambda e: None, CancelEvent())
                land.state = state
                land.settle_revolt(body["revolt_choice"], str(body.get("law") or ""))
            if isinstance(body.get("buy"), dict):
                problem = society.buy(state, str(body["buy"].get("bot") or ""), str(body["buy"].get("hat") or ""))
                if problem:
                    return self._error(problem)
            if isinstance(body.get("survival"), dict) and state["on"]:
                ids = self._society_members(settings, body["survival"].get("members"))
                rounds = body["survival"].get("rounds") if body["survival"].get("rounds") in society.SURVIVAL_ROUNDS else 4
                theme = " ".join(str(body["survival"].get("theme") or "").split())[:120] or "Survive a week on a desert island"
                state["season"] = int(state.get("season") or 0) + 1
                state["survival"] = {"theme": theme, "rounds": min(rounds, max(1, len(ids) - 1)), "round": 0, "alive": ids,
                                     "bench": [], "energy": {a: 100 for a in ids}, "season": state["season"]}
                society.log(state, "survival", f"Season {state['season']} of the survival game began: \"{theme}\".", ids)
            if body.get("survival_stop"):
                state["survival"] = None
            if body.get("disaster") == "end":
                society.end_disaster(state)
            elif state["on"] and (body.get("disaster") in society.DISASTERS or body.get("disaster") == "random"):
                society.start_disaster(state, str(body["disaster"]))
            if body.get("forget_memories"):
                state["memories"] = {}
            if "autobuild" in body:
                state["autobuild"] = body["autobuild"] is True
            if body.get("reset_map"):
                state["grid"] = society.default_grid()
                state["builds"] = []
                state["paint"] = {}
                state["objects"] = []
                society.log(state, "build", "The town map was reset.")
            settings["society"] = state
            save_settings(settings)
            society.remember(state)
            self._send_json(public_settings(settings))

    def _society_run(self, body: dict) -> None:
        with _settings_lock:
            settings = load_settings()
        state = society.normalize(settings.get("society"), settings["agents"])
        action = body.get("action")
        if not state["on"]:
            return self._error("Switch on Peepland in Settings first.")
        if action not in ("election", "law", "revolt", "survival", "survival_vote", "times", "gossip", "tick", "build", "code",
                          "task_add", "task_remove", "chatter"):
            return self._error("Unknown action.")
        if action == "tick":
            # cheap, no model: the town grows by itself, and now and then something happens to it
            with _settings_lock:
                fresh = load_settings()
                hit = society.maybe_disaster(fresh["society"])
                grew = society.evolve(fresh["society"])
                if hit or grew or not fresh["society"].get("grid_at"):
                    save_settings(fresh)
                    society.remember(fresh["society"])
            return self._send_json({"society": public_settings(load_settings())["society"]})
        if action == "code":
            # the user's own build code, run on the map
            with _settings_lock:
                fresh = load_settings()
                entry = society.run_build(fresh["society"], str(body.get("text") or "")[:2000], "user")
                if entry["did"]:
                    society.log(fresh["society"], "build", f"You changed Peepland: {' / '.join(entry['code'])[:200]}")
                save_settings(fresh)
            if not entry["did"]:
                return self._error("That code didn't change anything. " + "; ".join(entry["errors"]))
            return self._send_json({"build": entry, "society": public_settings(load_settings())["society"]})
        if action == "chatter":
            ids = self._society_members(settings, body.get("member_ids"))
            land = Peepland(settings, ids, [], lambda e: None, CancelEvent())
            if len(land.ids) < 2:
                return self._error("Peepland needs at least two bots that have a model.")
            talk = land.chatter()
            if not talk:
                return self._error("Nobody felt like talking.")
            with _settings_lock:
                fresh = load_settings()
                fresh["society"]["chatter"] = land.state["chatter"]
                save_settings(fresh)
            land.room.save_bonds()
            return self._send_json({"chatter": talk, "society": public_settings(load_settings())["society"]})
        if action in ("task_add", "task_remove"):
            # the town's job board: the user posts jobs, the bots pick them up while they build
            with _settings_lock:
                fresh = load_settings()
                s = fresh["society"]
                if action == "task_add":
                    task = society.add_task(s, str(body.get("text") or ""), "user")
                    if not task:
                        return self._error("Write the job first.")
                    society.log(s, "task", f"New job on the town board: {task['text']}")
                else:
                    s["tasks"] = [t for t in s["tasks"] if str(t.get("n")) != str(body.get("n"))]
                save_settings(fresh)
            return self._send_json({"society": public_settings(load_settings())["society"]})
        if action == "build":
            ids = self._society_members(settings, body.get("member_ids"))
            land = Peepland(settings, ids, [], lambda e: None, CancelEvent())
            if not land.ids:
                return self._error("No bot has a model yet.")
            entry = land.build(str(body.get("bot") or ""), body.get("task"))
            with _settings_lock:
                fresh = load_settings()
                s = fresh["society"]
                for key in ("grid", "builds", "paint", "objects", "tasks", "task_n", "event", "people"):
                    s[key] = land.state.get(key, s.get(key))
                s["history"] = land.state["history"]
                save_settings(fresh)
                society.remember(s)
            land.room.save_bonds()  # feuds and parties change who likes whom
            return self._send_json({"build": entry, "society": public_settings(load_settings())["society"]})
        if action == "survival_vote":
            land = Peepland(settings, list((state.get("survival") or {}).get("alive") or settings["agents"]), [], lambda e: None, CancelEvent())
            land.state = state
            if not state.get("survival"):
                return self._error("No survival game is running.")
            text = land.survival_finish_round(str(body.get("vote") or ""))
            land.save()
            return self._send_json({"text": text, "society": public_settings(load_settings())["society"]})
        members = self._society_members(settings, body.get("member_ids"))
        if action == "survival":
            if not state.get("survival"):
                return self._error("Start a survival game first.")
            members = list(dict.fromkeys([*state["survival"]["alive"], *state["survival"].get("bench", [])]))
        if action == "times" and state["times"].get("date") == time.strftime("%Y-%m-%d") and state["times"].get("text"):
            return self._send_json({"times": state["times"]})
        history = []
        for m in (body.get("messages") or [])[-60:]:
            if isinstance(m, dict) and str(m.get("text") or "").strip():
                who = "user" if m.get("who") == "user" else str(m.get("who") or "")
                if who == "user" or who in settings["agents"]:
                    history.append({"who": who, "text": str(m["text"])[:2000]})
        if action == "times":
            land = Peepland(settings, members, history, lambda e: None, CancelEvent())
            if not land.ids:
                return self._error("No bot has a model yet.")
            paper = land.times()
            state["times"] = {"date": time.strftime("%Y-%m-%d"), "text": paper}
            with _settings_lock:
                fresh = load_settings()
                fresh["society"] = {**society.normalize(fresh.get("society"), fresh["agents"]), "times": state["times"]}
                save_settings(fresh)
            return self._send_json({"times": state["times"]})
        stream = _NDJSONStream(self, run_id=body.get("run_id"))
        stream.start()
        stream.cancelled.backup = make_backup(settings, stream.emit)
        land = Peepland(settings, members, history, stream.emit, stream.cancelled)
        try:
            if len(land.ids) < 2:
                raise ProviderError("Peepland needs at least two bots that have a model.")
            if action == "election":
                land.election()
            elif action == "law":
                proposal = " ".join(str(body.get("text") or "").split())[:200]
                if not proposal:
                    raise ProviderError("Write the law first.")
                land.law(proposal, str(body.get("by") or "user"))
            elif action == "revolt":
                land.revolt()
            elif action == "survival":
                land.survival_round()
            elif action == "gossip":
                kind = "secret" if body.get("kind") == "secret" else "rumor"
                if kind == "secret" and not str(body.get("text") or "").strip():
                    raise ProviderError("Write the secret first.")
                land.gossip(kind, str(body.get("text") or ""), str(body.get("start") or ""), str(body.get("about") or ""))
            land.save()
            stream.emit({"type": "society", "society": public_settings(load_settings())["society"]})
            stream.emit({"type": "done"})
        except Cancelled:
            pass
        except ProviderError as e:
            try:
                stream.emit({"type": "error", "message": str(e), "code": "provider_error"})
            except Cancelled:
                pass
        except Exception as e:  # noqa: BLE001
            try:
                stream.emit({"type": "error", "message": f"{type(e).__name__}: {e}", "code": "error"})
            except Cancelled:
                pass
        finally:
            stream.close()

    # ---- Bot room: a group chat debate (streams NDJSON events) ----
    def _room_chat(self, body: dict) -> None:
        with _settings_lock:
            settings = load_settings()
        bots = settings["agents"]
        member_ids = []
        for raw in body.get("member_ids") or []:
            aid = str(raw).strip()
            if aid in bots and aid not in member_ids:
                member_ids.append(aid)
        if len(member_ids) < (1 if body.get("mode") == "recap" else 2):
            return self._error("Pick at least two bots for a room.")
        history = []
        for m in (body.get("messages") or [])[-200:]:
            if not isinstance(m, dict):
                continue
            who = "user" if m.get("who") == "user" else str(m.get("who") or "")
            said = str(m.get("text") or "").strip()[:4000]
            if said and (who == "user" or who in bots):
                entry = {"who": who, "text": said, "agreed": m.get("agreed") is True}
                if m.get("reaction") in REACTIONS:
                    entry["reaction"] = m["reaction"]
                if str(m.get("whisper_to") or "") in bots:
                    entry["whisper_to"] = str(m["whisper_to"])
                history.append(entry)
        if not history:
            return self._error("Message is empty.")
        mode = body.get("mode") if body.get("mode") in ("wrap", "ping", "recap") else "debate"
        try:
            turns = max(1, min(ROOM_MAX_TURNS, int(body.get("turns") or ROOM_TURNS)))
        except (TypeError, ValueError):
            turns = ROOM_TURNS
        queue = [str(q) for q in (body.get("queue") or []) if str(q) in member_ids][:ROOM_MAX_TURNS]
        quote = body.get("quote") if isinstance(body.get("quote"), dict) else None
        stream = _NDJSONStream(self, run_id=body.get("run_id"))
        stream.start()
        stream.cancelled.backup = make_backup(settings, stream.emit)
        try:
            room = Room(settings, member_ids, history, stream.emit, stream.cancelled)
            sent_files = body.get("files") if isinstance(body.get("files"), dict) else {}
            for path, content in list(sent_files.items())[:ROOM_FILE_LIMIT]:
                path = clean_file_path(path)
                if path and isinstance(content, str):
                    room.files[path] = content[:ROOM_FILE_CHARS]
            if quote and str(quote.get("text") or "").strip():
                who = "user" if quote.get("who") == "user" else str(quote.get("who") or "")
                room.focus = (who, str(quote["text"]).strip(), str(body.get("ask") or "explain"))
            try:
                room.run(mode, turns, queue)
            finally:
                room.save_bonds()
            stream.emit({"type": "done"})
        except Cancelled:
            pass
        except ProviderError as e:
            try:
                stream.emit({"type": "error", "message": str(e), "code": "provider_error"})
            except Cancelled:
                pass
        except Exception as e:  # noqa: BLE001
            try:
                stream.emit({"type": "error", "message": f"{type(e).__name__}: {e}", "code": "error"})
            except Cancelled:
                pass
        finally:
            stream.close()

    def _github(self, body: dict) -> None:
        """GitHub from the settings page: connect, list and clone repositories, and sync the project."""
        action = str(body.get("action") or "status")
        with _settings_lock:
            settings = load_settings()
        g = gh_settings(settings)
        token = g["token"]

        def save(change: dict) -> dict:
            with _settings_lock:
                fresh = load_settings()
                current = fresh.get("github") if isinstance(fresh.get("github"), dict) else {}
                fresh["github"] = {k: v for k, v in {**current, **change}.items() if v not in (None, "")}
                save_settings(fresh)
                return fresh

        def project() -> dict:
            with _settings_lock:
                ws = load_settings()["workspace"]
            return {"workspace": ws, **github.repo_state(ws)} if Path(ws).is_dir() else {"workspace": ws, "git": bool(github.git_path())}

        try:
            if action == "status":
                return self._send_json({"github": public_github(settings), "project": project()})
            if action == "connect":
                new = github.gh_cli_token() if body.get("use_gh") else str(body.get("token") or "").strip()
                if not new:
                    return self._error("Paste a GitHub token first.")
                if not re.fullmatch(r"[A-Za-z0-9_]{20,255}", new):
                    return self._error("That doesn't look like a GitHub token. They start with ghp_ or github_pat_.")
                who = github.whoami(new)
                fresh = save({"token": new, **{k: who[k] for k in ("login", "name", "id", "email")}, "warning": who["warning"] or None})
                return self._send_json({**public_settings(fresh), "github_check": who})
            if action == "disconnect":
                with _settings_lock:
                    fresh = load_settings()
                    keep = gh_settings(fresh)["clone_dir"]
                    fresh["github"] = {"clone_dir": keep} if keep != str(DEFAULT_CLONE_DIR) else {}
                    save_settings(fresh)
                return self._send_json(public_settings(fresh))
            if action == "clone_dir":
                where = Path(str(body.get("path") or "").strip().strip('"')).expanduser()
                if not str(where) or not where.is_absolute():
                    return self._error("Give a full folder path, like C:\\Users\\you\\Projects.")
                if tools._is_protected(where):
                    return self._error("That folder is protected.")
                return self._send_json(public_settings(save({"clone_dir": str(where)})))
            if not token:
                return self._error("Connect GitHub first.")
            if action == "repos":
                return self._send_json({"repos": github.list_repos(token, str(body.get("query") or ""))})
            if action == "clone":
                dest = github.clone(token, str(body.get("full_name") or ""), g["clone_dir"])
                with _settings_lock:
                    fresh = load_settings()
                    fresh["workspace"] = str(dest.resolve())
                    remember_workspace(fresh, fresh["workspace"])
                    save_settings(fresh)
                return self._send_json({**public_settings(fresh), "cloned": str(dest), "project": project()})
            root = github.repo_root(settings["workspace"])
            if not root:
                return self._error("The project folder isn't a git repository.")
            if action == "pull":
                said = github.pull(token, root)
            elif action == "commit_push":
                said = github.commit(root, str(body.get("message") or ""), g)
                if github.remote_repo(root):
                    said += "\n" + github.push(token, root)
            elif action == "push":
                said = github.push(token, root)
            else:
                return self._error("Unknown GitHub action.")
            return self._send_json({"said": said, "project": project()})
        except github.GitHubError as e:
            return self._error(str(e))

    def _goal(self, body: dict) -> None:
        """/goal: a separate model call judges whether the condition is met, from what the chat shows."""
        condition = str(body.get("condition") or "").strip()[:4000]
        if not condition:
            return self._error("Say what the goal is.")
        with _settings_lock:
            settings = load_settings()
        agent = settings["agents"].get(str(body.get("agent_id") or ""))
        if agent is None:
            return self._error("That bot no longer exists.", 404, "not_found")
        provider = next((p for p in settings["providers"] if p["id"] == agent.get("provider_id")), None)
        model = (agent.get("model") or (provider or {}).get("model", "")).strip()
        if provider is None or not model:
            return self._error("No model is set for this bot.", 400, "no_provider")
        lines = []
        for m in (body.get("messages") or [])[-14:]:
            if isinstance(m, dict) and m.get("text"):
                lines.append(f"{str(m.get('who') or '?')[:40]}: {str(m['text'])[:2500]}")
        prompt = (
            "You are the strict judge of a goal that an AI assistant is working on by itself. Decide from the "
            "conversation alone (you cannot run anything) whether the goal's condition is now shown to be true.\n"
            "Answer MET only if the conversation itself shows proof (results, output, the finished work). A claim "
            "like 'done' without evidence is NOT_YET. Answer IMPOSSIBLE only if the condition can never be met "
            "(it contradicts itself, or something required is permanently unavailable). Otherwise NOT_YET.\n"
            "Write exactly two lines:\nVERDICT: MET or NOT_YET or IMPOSSIBLE\nREASON: one short sentence. For NOT_YET, "
            "say what is still missing and the next thing to do.\n\n"
            f"GOAL CONDITION:\n{condition}\n\nCONVERSATION (newest last):\n" + "\n\n".join(lines))
        said = ask_once(provider, model, "You judge whether a goal has been reached. Be strict and brief.", prompt,
                        CancelEvent(), 300)
        if not said:
            return self._error("The judge didn't answer. Try again in a moment.")
        verdict = re.search(r"VERDICT:\s*\**\s*(MET|NOT[_ ]YET|IMPOSSIBLE)", said, re.I)
        why = re.search(r"REASON:\s*(.+)", said, re.I | re.S)
        word = verdict.group(1).upper().replace(" ", "_") if verdict else "NOT_YET"
        self._send_json({"verdict": word.lower(), "reason": (why.group(1).strip() if why else said)[:400]})

    def _desktop(self, body: dict) -> None:
        """The bots' cloud desktop: start it, stop it, or look at it."""
        action = body.get("action") or "status"
        with _settings_lock:
            settings = load_settings()
        key = settings["e2b_api_key"]
        token = "" if own_e2b(settings, desktop) else cloud_token(settings)
        try:
            if token:  # no key of their own: Peep's cloud runs it
                if action == "start":
                    return self._send_json({**cloud.desktop_start(token), "configured": True, "cloud": True})
                if action == "stop":
                    return self._send_json({**cloud.desktop_stop(token), "configured": True, "cloud": True})
                if action == "screenshot":
                    ok, said, shot = cloud.desktop_act(token, {"action": "screenshot"})
                    if not ok:
                        return self._error(said)
                    kind = "png" if shot.startswith("png:") else "jpeg"
                    return self._send_json({"shot": f"data:image/{kind};base64,{shot.removeprefix('png:')}"})
                return self._send_json({**cloud.desktop_status(token), "configured": True, "cloud": True})
            if cloud.available() and not own_e2b(settings, desktop):  # Peep's cloud is there, but GitHub isn't connected
                if action == "status":
                    return self._send_json({**desktop.status(), "configured": False, "needs_github": True})
                return self._error("Connect GitHub first (Settings → Connections). Peep's cloud signs you in with it.")
            if action == "start":
                return self._send_json(desktop.start(key, "user"))
            if action == "stop":
                return self._send_json(desktop.stop())
            if action == "screenshot":
                ok, said, shot = desktop.act(key, {"action": "screenshot"}, "user")
                if not ok:
                    return self._error(said)
                kind = "png" if shot.startswith("png:") else "jpeg"
                return self._send_json({**desktop.status(), "shot": f"data:image/{kind};base64,{shot.removeprefix('png:')}"})
        except (RuntimeError, cloud.CloudError) as e:
            return self._error(str(e))
        self._send_json({**desktop.status(), "configured": bool(key)})

    def _roblox(self, body: dict) -> None:
        """Roblox Studio: connect, check, install the plugin, or push a room's scripts in."""
        action = body.get("action") or "status"
        with _settings_lock:
            settings = load_settings()
        server = roblox_server(settings)
        if action == "connect":
            launch = roblox_launch()
            if not launch:
                return self._error("Roblox MCP Pro isn't installed and Node.js wasn't found. Install Node.js, then run: "
                                   "npm install -g roblox-mcp-pro")
            command, args = launch
            fresh = mcp_client._server(ROBLOX_NAME, command, args)
            with _settings_lock:
                settings = load_settings()
                old = roblox_server(settings)
                if old:
                    fresh["id"], fresh["enabled"] = old["id"], True
                    fresh["trusted"] = bool(old.get("trusted"))
                kept = [x for x in settings["mcp_servers"] if not old or x["id"] != old["id"]]
                settings["mcp_servers"] = kept + [fresh]
                save_settings(settings)
            MCP.drop(fresh["id"])
            server = fresh
            action = "status"
        if not server and action == "push":
            return self._error("Roblox Studio isn't connected yet.")
        if not server:
            return self._send_json({"connected": False, "studio": False, "installed": bool(roblox_launch()),
                                    "message": "Not connected yet."})
        if action == "install_plugin":
            launch = roblox_launch()
            if not launch:
                return self._error("Roblox MCP Pro wasn't found.")
            try:
                done = subprocess.run([launch[0], *launch[1], "install-plugin"], capture_output=True, text=True,
                                      timeout=120, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except (OSError, subprocess.TimeoutExpired) as e:
                return self._error(f"Couldn't install the plugin: {e}")
            said = (done.stdout or done.stderr or "").strip()[-600:]
            if done.returncode != 0:
                return self._error(f"The plugin install failed: {said or done.returncode}")
            return self._send_json({"installed": True, "message": said or "Plugin installed. Restart Roblox Studio."})
        if action == "status":
            ok, info = roblox_call(server, "system_info", {})
            state = MCP.state(server["id"])
            if state["status"] != "ready":
                return self._send_json({"connected": False, "studio": False, "id": server["id"],
                                        "message": state.get("error") or "Roblox MCP Pro didn't start."})
            bridge = info.get("bridge", {}) if isinstance(info, dict) else {}
            studio = bool(bridge.get("pluginConnected")) if bridge else bool(ok and "pluginconnected\": true" in json.dumps(info).lower())
            place = ""
            if isinstance(info, dict):
                place = str(info.get("placeName") or (info.get("studio") or {}).get("placeName") or bridge.get("placeName") or "")
            return self._send_json({
                "connected": True, "studio": studio, "id": server["id"], "tools": len(state["tools"]), "place": place,
                "message": ("Studio is connected" + (f": {place}" if place else ".")) if studio else
                           "Roblox MCP Pro is running, but Studio isn't connected. Open Studio and click the MCP button "
                           "on the Plugins toolbar (install the plugin first if you don't see it).",
            })
        if action == "push":
            files = body.get("files") if isinstance(body.get("files"), dict) else {}
            results = []
            for path, source in list(files.items())[:ROOM_FILE_LIMIT]:
                target = studio_target(str(path))
                if not target or not isinstance(source, str):
                    results.append({"file": path, "ok": False, "skipped": True, "note": "not a Luau script"})
                    continue
                there, _ = roblox_call(server, "manage_scripts", {"action": "get_source", "path": target["path"],
                                                                  "start_line": 1, "end_line": 1})
                if there:
                    ok, out = roblox_call(server, "manage_scripts", {"action": "set_source", "path": target["path"],
                                                                     "source": source})
                    verb = "updated"
                else:
                    ok, out = roblox_call(server, "manage_scripts", {"action": "create", "parent": target["parent"],
                                                                     "name": target["name"], "class_name": target["class_name"],
                                                                     "source": source})
                    verb = "created"
                note = "" if ok else (out.get("error") if isinstance(out, dict) else str(out))[:300]
                results.append({"file": path, "ok": ok, "where": target["path"], "kind": target["class_name"],
                                "did": verb if ok else "", "note": note})
            if results and not any(r["ok"] for r in results) and not all(r.get("skipped") for r in results):
                first = next((r["note"] for r in results if r["note"]), "")
                return self._error("Nothing reached Studio. " + (first or "Is Studio open with the MCP plugin on?"))
            return self._send_json({"results": results})
        return self._error("Unknown action.")

    def _save_room_files(self, body: dict) -> None:
        """Write a room's shared files into the chat's project folder (the user pressed Save)."""
        with _settings_lock:
            settings = load_settings()
        try:
            root = self._resolve_workspace(settings, body.get("workspace")).resolve()
        except Exception as e:  # noqa: BLE001
            return self._error(f"Pick a project folder first. ({e})")
        files = body.get("files") if isinstance(body.get("files"), dict) else {}
        folder = clean_file_path(body.get("folder") or "") if body.get("folder") else ""
        written = []
        for path, content in list(files.items())[:ROOM_FILE_LIMIT]:
            rel = clean_file_path(path)
            if not rel or not isinstance(content, str):
                continue
            target = (root / folder / rel).resolve() if folder else (root / rel).resolve()
            if root not in target.parents:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content[:ROOM_FILE_CHARS], encoding="utf-8")
            written.append(str(target))
        if not written:
            return self._error("There were no files to save.")
        self._send_json({"written": written, "folder": str(root / folder) if folder else str(root)})

    # ---- Lead-orchestrated team chat (streams NDJSON events) ----
    def _team_chat(self, body: dict) -> None:
        lead_id = str(body.get("lead_id") or "").strip()
        with _settings_lock:
            settings = load_settings()
        bots = settings["agents"]
        lead_cfg = bots.get(lead_id)
        if lead_cfg is None:
            return self._error("Unknown lead bot.")

        raw_members = body.get("member_ids") or []
        member_ids: list[str] = []
        for raw_id in raw_members:
            sid = str(raw_id).strip()
            if sid in bots and sid not in member_ids:
                member_ids.append(sid)
        if lead_id not in member_ids:
            member_ids.insert(0, lead_id)
        agent_names = {aid: bots[aid]["name"] for aid in member_ids}

        messages = clean_messages(body.get("messages"))
        if not messages or messages[-1]["role"] != "user":
            return self._error("Message is empty.")

        lead_provider = next((p for p in settings["providers"] if p["id"] == lead_cfg.get("provider_id")), None)
        if lead_provider is None:
            return self._error(f"No provider is set for lead {agent_names[lead_id]}.", 400, "no_provider")
        lead_model = (lead_cfg.get("model") or lead_provider.get("model", "")).strip()
        if not lead_model:
            return self._error(f"No model selected for lead {agent_names[lead_id]}.", 400, "no_provider")

        workspace = self._resolve_workspace(settings, body.get("workspace"))
        approval_mode = body.get("approval_mode")
        if approval_mode not in APPROVAL_MODES:
            approval_mode = settings["approval_mode"]

        missing: list[str] = []
        workspace_tools = enabled_tool_specs(settings, body, missing)
        messages = merge_roles(messages)
        messages[-1]["content"] = with_skill(settings, lead_id, messages[-1]["content"])
        pinged = [str(p) for p in (body.get("mentions") or [])]
        if "everyone" in pinged:
            messages[-1]["content"] += "\n\n[The user pinged @everyone: involve every member of the team, by name.]"
        else:
            named = [agent_names[p] for p in pinged if p in agent_names and p != lead_id]
            if named:
                messages[-1]["content"] += (
                    f"\n\n[The user pinged {', '.join(named)}: give each of them part of this work, "
                    "and say in your answer what they did.]"
                )

        stream = _NDJSONStream(self, run_id=body.get("run_id"))
        stream.start()

        stream.cancelled.backup = make_backup(settings, stream.emit)
        orch = TeamOrchestrator(
            run_id=stream.run_id,
            lead_id=lead_id,
            member_ids=member_ids,
            agent_names=agent_names,
            messages=messages,
            settings=settings,
            workspace=workspace,
            approval_mode=approval_mode,
            workspace_tools=workspace_tools,
            emit=stream.emit,
            cancelled=stream.cancelled,
        )
        try:
            if missing:
                stream.emit({"type": "notice", "text": f"Not connected: {', '.join(missing)}."})
            orch.run()
            stream.emit({"type": "done"})
        except Cancelled:
            pass
        except ProviderError as e:
            try:
                stream.emit({"type": "error", "message": str(e), "code": "provider_error"})
            except Cancelled:
                pass
        except Exception as e:  # noqa: BLE001
            try:
                stream.emit({"type": "error", "message": f"{type(e).__name__}: {e}", "code": "error"})
            except Cancelled:
                pass
        finally:
            stream.close()


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #
class Server(ThreadingHTTPServer):
    daemon_threads = True
    # On Windows "reuse address" would let a second copy share the port; refuse instead
    allow_reuse_address = sys.platform != "win32"


def serve() -> ThreadingHTTPServer:
    return Server((HOST, PORT), Handler)


APP_WINDOW = None  # the app's own window, when it has one


def _update_token() -> str:
    with _settings_lock:
        return gh_settings(load_settings())["token"]


def _auto_update() -> bool:
    with _settings_lock:
        return load_settings()["auto_update"] is not False


UPDATER = updater.Updater(DATA_DIR / "updates", FROZEN, _update_token, _auto_update)


def quit_app() -> None:
    """Close the app so an installed update can take its place."""
    def give_up():  # the window or a stuck thread didn't let go: leave anyway
        MCP.close()
        os._exit(0)

    timer = threading.Timer(8 if APP_WINDOW else 0.2, give_up)
    timer.daemon = True
    timer.start()
    if APP_WINDOW:
        APP_WINDOW.destroy()


def serve_after_update() -> ThreadingHTTPServer:
    """The version that just installed itself waits for the old one to close."""
    deadline = time.time() + 40
    while True:
        try:
            return serve()
        except OSError:
            if time.time() > deadline:
                raise
            time.sleep(0.5)
CORNER_RADIUS = 12  # rounded window corners, in screen pixels at 100%


class WindowControls:
    """What the page's own title bar may ask of the window (it has no Windows frame of its own)."""

    def __init__(self):
        self._maximized = False

    def minimize(self):
        if APP_WINDOW:
            APP_WINDOW.minimize()

    def toggle_maximize(self):
        if not APP_WINDOW:
            return False
        if self._maximized:
            APP_WINDOW.restore()
        else:
            APP_WINDOW.maximize()
        self._maximized = not self._maximized
        return self._maximized

    def close(self):
        if APP_WINDOW:
            APP_WINDOW.destroy()

    def geometry(self):
        """Where the window is, in page pixels."""
        import ctypes
        from ctypes import wintypes

        form = APP_WINDOW.native
        scale = getattr(form, "_scale", 1) or 1
        rect = wintypes.RECT()
        ctypes.windll.user32.GetWindowRect(int(form.Handle.ToInt64()), ctypes.byref(rect))
        return {"x": rect.left / scale, "y": rect.top / scale, "w": (rect.right - rect.left) / scale,
                "h": (rect.bottom - rect.top) / scale, "maximized": self._maximized}

    def set_geometry(self, x, y, w, h):
        """Resize from the page's own edges, in one move so it doesn't flicker."""
        import ctypes

        form = APP_WINDOW.native
        scale = getattr(form, "_scale", 1) or 1
        w, h = max(float(w), 720), max(float(h), 520)
        ctypes.windll.user32.SetWindowPos(int(form.Handle.ToInt64()), None, int(float(x) * scale), int(float(y) * scale),
                                          int(w * scale), int(h * scale), 0x0004 | 0x0010)
        round_corners()


CONTROLS = WindowControls()


def round_corners(*_args) -> None:
    """Rounded corners: Windows 11 does it itself; on Windows 10 the window is cut to shape."""
    if sys.platform != "win32" or APP_WINDOW is None:
        return
    try:
        import ctypes
        from ctypes import wintypes

        hwnd = int(APP_WINDOW.native.Handle.ToInt64())
        square = CONTROLS._maximized
        prefer = ctypes.c_int(1 if square else 2)  # DWMWCP_DONOTROUND / DWMWCP_ROUND
        if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(prefer), 4) == 0:
            return  # Windows 11 rounds it, with a proper shadow
        rect = wintypes.RECT()
        ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
        width, height = rect.right - rect.left, rect.bottom - rect.top
        dpi = ctypes.windll.user32.GetDpiForWindow(hwnd) or 96
        r = int(CORNER_RADIUS * 2 * dpi / 96)
        region = 0 if square else ctypes.windll.gdi32.CreateRoundRectRgn(0, 0, width + 1, height + 1, r, r)
        ctypes.windll.user32.SetWindowRgn(hwnd, region, True)
    except Exception:  # noqa: BLE001 - square corners are fine too
        pass


def _maximized_changed(state: bool):
    def handler(*_args):
        CONTROLS._maximized = state
        round_corners()
    return handler


def pick_folder_in_window(initial: str) -> str:
    """The folder dialog of the app window itself: it opens at once."""
    import webview

    kinds = getattr(webview, "FileDialog", None)
    kind = kinds.FOLDER if kinds else webview.FOLDER_DIALOG
    chosen = APP_WINDOW.create_file_dialog(kind, directory=initial)
    if isinstance(chosen, (list, tuple)):
        chosen = chosen[0] if chosen else ""
    return str(chosen or "")


def pick_folder_dialog(initial: str, answer_file: str) -> None:
    import tkinter as tk
    from tkinter import filedialog

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    path = filedialog.askdirectory(title="Choose a project folder", initialdir=initial or None)
    Path(answer_file).write_text(path or "", encoding="utf-8")


def quiet_streams() -> None:
    """A windowed .exe has no console: send messages to a log file instead of nowhere."""
    if sys.stdout is None or sys.stderr is None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        log = open(DATA_DIR / "peepbot.log", "a", encoding="utf-8", buffering=1)
        sys.stdout = sys.stdout or log
        sys.stderr = sys.stderr or log


def import_earlier_data() -> bool:
    """First start of the .exe: bring along the settings and chats of the Python version.

    Only when that version's folder is where the .exe is (or one level up), so a copy
    given to someone else starts empty.
    """
    if not FROZEN or SETTINGS_FILE.exists():
        return False
    here = Path(sys.executable).resolve().parent
    for folder in (here, here.parent):
        old = folder / "data"
        if (folder / "app.py").is_file() and (old / "settings.json").is_file():
            shutil.copytree(old, DATA_DIR, dirs_exist_ok=True, ignore=shutil.ignore_patterns("webview", "*.tmp"))
            return True
    return False


def wait_in_browser() -> None:
    """Used when there is no app window: open the browser and stay running."""
    webbrowser.open(APP_URL)
    if FROZEN:  # there is no console to close, so offer a way to quit
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()
        messagebox.showinfo("Peep Bot", "Peep Bot is running in your web browser.\n\nPress OK to quit it.")
        return
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass


def warm_up() -> None:
    """Connect outside tools in the background, ready for the first message."""
    with _settings_lock:
        settings = load_settings()
    if settings["mcp_servers"]:
        threading.Thread(target=MCP.sync, args=(settings["mcp_servers"], settings["workspace"]), daemon=True).start()


def main() -> None:
    global APP_WINDOW
    quiet_streams()
    try:
        import_earlier_data()
    except OSError as e:
        print(f"Couldn't copy the earlier settings ({e}).")
    try:
        server = serve_after_update() if "--after-update" in sys.argv else serve()
    except OSError:
        server = None  # port busy: Peep Bot is most likely already running, so just show it
        print(f"Peep Bot is already running at {APP_URL}")
    else:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        SCHEDULER.start()  # only the copy that owns the port keeps the clock
        warm_up()
        UPDATER.start()
        print(f"Peep Bot is running at {APP_URL}  (Ctrl+C to stop)")

    try:
        try:
            import webview  # optional: native window

            # no Windows frame: the page draws its own title bar in the app's colours
            APP_WINDOW = webview.create_window("Peep Bot", APP_URL, width=1200, height=800, min_size=(720, 520),
                                               frameless=True, easy_drag=False, js_api=CONTROLS, background_color="#fafafa")
            APP_WINDOW.events.shown += round_corners
            APP_WINDOW.events.resized += round_corners
            APP_WINDOW.events.maximized += _maximized_changed(True)
            APP_WINDOW.events.restored += _maximized_changed(False)
            try:
                # keep names and theme between launches (private mode would forget them)
                webview.start(private_mode=False, storage_path=str(DATA_DIR / "webview"))
            except TypeError:  # older pywebview without these options
                webview.start()
        except Exception as e:  # noqa: BLE001 - no pywebview, or no WebView2 on this PC
            APP_WINDOW = None
            if not isinstance(e, ImportError):
                print(f"Couldn't open the app window ({e}); using the browser instead.")
            if server is None:
                webbrowser.open(APP_URL)
            else:
                wait_in_browser()
    finally:
        if server is not None:
            SCHEDULER.stop()
            MCP.close()
            server.shutdown()
            UPDATER.finish()


if __name__ == "__main__":
    if "--pick-folder" in sys.argv:
        at = sys.argv.index("--pick-folder")
        pick_folder_dialog(sys.argv[at + 1], sys.argv[at + 2])
    elif "--no-window" in sys.argv:
        srv = serve()
        SCHEDULER.start()
        print(f"Peep Bot API running at {APP_URL}")
        srv.serve_forever()
    else:
        main()
