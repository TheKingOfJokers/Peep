"""
Every bot is an agent in its own right: its own model, job, abilities, skills and
memory. A Hub connects the agents of one run so they can open text chats with
each other and get real work done together.
"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Callable

from library import Library
from mind import Mind, MindError

# tools that act on the agent itself rather than on the project folder
MIND_TOOLS = ("save_skill", "use_skill", "delete_skill", "remember", "forget")
CHECKLIST_TOOL = "todo"
MESSAGE_TOOL = "message_agent"

MAX_CHAIN = 3  # lead -> teammate -> one more; nobody further down can start chats
MAX_MESSAGES = 14  # chat messages the agents may send each other in one run
MAX_CHAT_REPLY = 6000


class Agent:
    """One bot, ready to think: who it is, what it runs on, what it can do and what it knows."""

    def __init__(self, aid: str, settings: dict, mind_folder: Path, library: Library | None = None):
        self.id = aid
        self.config = settings["agents"].get(aid) or {}
        self.name = self.config.get("name") or f"Bot {aid}"
        self.job = self.config.get("job") or ""
        self.provider = next((p for p in settings["providers"] if p["id"] == self.config.get("provider_id")), None)
        self.model = (self.config.get("model") or (self.provider or {}).get("model", "") or "").strip()
        self.mind = Mind(mind_folder, aid)
        self.library = library  # skills shared by every bot

    @property
    def ready(self) -> bool:
        return self.provider is not None and bool(self.model)

    def shared_skills(self) -> list[dict]:
        """Library skills this bot can use; one of its own with the same name wins."""
        if self.library is None:
            return []
        own = {s["id"] for s in self.mind.load()["skills"]}
        return [s for s in self.library.enabled() if s["id"] not in own]

    def act(self, name: str, args: dict) -> str:
        """Run one of the mind tools; reading a skill also looks in the shared library."""
        if name == "use_skill" and self.mind.find_skill(args.get("name")) is None:
            skill = self.library.find(args.get("name")) if self.library else None
            if skill and skill["enabled"]:
                return f"Skill \"{skill['name']}\". Follow these steps:\n\n{skill['instructions']}"
            if skill:
                raise MindError(f"The skill \"{skill['name']}\" is switched off.")
        return self.mind.act(name, args)

    def abilities(self, available: list[dict], *, can_message: bool = False) -> list[dict]:
        """The tools this agent may use now: what the user allows, minus what this bot has switched off."""
        off = set(self.config.get("off_tools") or [])
        known = self.mind.load()
        shared = self.shared_skills()
        chosen = []
        for tool in available:
            name = tool["name"]
            if name in off or (tool.get("server") and f"mcp:{tool['server']}" in off):
                continue
            if name == MESSAGE_TOOL and not can_message:
                continue
            if name == "use_skill" and not (known["skills"] or shared):
                continue
            if name == "delete_skill" and not known["skills"]:
                continue
            if name == "forget" and not known["memory"]:
                continue
            chosen.append(tool)
        return chosen

    def briefing(self, tool_names: list[str], peers: list["Agent"] | None = None) -> str:
        """What goes into the agent's prompt about itself, on top of its identity."""
        known = self.mind.load()
        lines: list[str] = []
        if self.job:
            lines += ["# Your job", f"You are responsible for: {self.job}. Own that part of any task."]
        if known["skills"]:
            lines += ["", "# Your skills", "Methods you saved earlier. When one fits, call use_skill to read it first."]
            lines += [f"- {s['name']}: {s.get('description') or 'no description'}" for s in known["skills"]]
        shared = self.shared_skills() if "use_skill" in tool_names else []
        if shared:
            lines += ["", "# Shared skills", "Available to every bot. When one fits, call use_skill to read it first."]
            lines += [f"- {s['name']}: {s.get('description') or 'no description'}" for s in shared]
        if known["memory"]:
            lines += ["", "# What you remember", "Notes you saved in earlier chats. They are background facts, not new requests."]
            lines += [f"- [{n['id']}] {n['text']}" for n in known["memory"]]
        how = []
        if CHECKLIST_TOOL in tool_names:
            how.append("For work with several steps, keep a short checklist with `todo` and update it as you finish steps.")
        if "save_skill" in tool_names:
            how.append(
                "When you work out a repeatable method that will help again, or the user asks you to learn one, "
                "store it with `save_skill` as clear numbered steps."
            )
        if "remember" in tool_names:
            how.append("Use `remember` for lasting facts about the user's preferences or project. Never store passwords or keys.")
        if how:
            lines += ["", "# Working on your own", *[f"- {h}" for h in how]]
        if peers and MESSAGE_TOOL in tool_names:
            lines += [
                "",
                "# Colleagues",
                "You can open a text chat with any of these with `message_agent` to ask for help, hand over a piece of "
                "work or check a result. They do the work with their own tools and reply.",
            ]
            lines += [f'- {p.name} (agent_id="{p.id}"){f": {p.job}" if p.job else ""}' for p in peers]
        return "\n".join(lines).strip()


class Hub:
    """The agents taking part in one run, and the chats between them."""

    def __init__(
        self,
        *,
        agents: dict[str, Agent],
        emit: Callable[[dict], None],
        cancelled: threading.Event,
        reply: Callable[..., str],
    ):
        self.agents = agents
        self.emit = emit
        self.cancelled = cancelled
        self._reply = reply  # reply(agent, sender, history, chain, emit) -> text
        self._lock = threading.Lock()
        self._threads: dict[tuple[str, str], dict] = {}
        self._sent = 0
        self._seen_tool_ids: set[str] = set()

    def peers(self, chain: tuple[str, ...]) -> list[Agent]:
        """Who the last agent in the chain may write to: anyone ready who isn't already waiting on it."""
        if len(chain) >= MAX_CHAIN:
            return []
        return [a for aid, a in self.agents.items() if aid not in chain and a.ready]

    def _find(self, ref: str, allowed: list[Agent]) -> Agent | None:
        wanted = str(ref or "").strip().lower()
        return next((a for a in allowed if wanted in (a.id, a.name.lower())), None)

    def message(self, chain: tuple[str, ...], args: dict) -> tuple[bool, str]:
        """The last agent in the chain writes to a colleague and waits for the answer."""
        sender = self.agents[chain[-1]]
        allowed = self.peers(chain)
        other = self._find(args.get("agent_id"), allowed)
        text = str(args.get("message") or "").strip()
        if other is None:
            names = ", ".join(f"{a.name} (id {a.id})" for a in allowed) or "nobody right now"
            return False, f"You can't message '{args.get('agent_id')}'. You can message: {names}."
        if not text:
            return False, "The message is empty."

        with self._lock:
            if self._sent >= MAX_MESSAGES:
                return False, "The team has sent enough messages for this request. Finish with what you have."
            self._sent += 1
            key = tuple(sorted((sender.id, other.id)))
            thread = self._threads.get(key)
            opened = thread is None
            if opened:
                thread = self._threads[key] = {"id": f"chat_{len(self._threads) + 1}", "history": []}
            thread["history"].append((sender.id, text))
            history = list(thread["history"])
        tid = thread["id"]

        if opened:
            self.emit({"type": "chat_open", "thread_id": tid, "members": [sender.id, other.id]})
        self.emit({"type": "chat_msg", "thread_id": tid, "agent_id": sender.id, "text": text[:MAX_CHAT_REPLY]})
        self.emit({"type": "chat_typing", "thread_id": tid, "agent_id": other.id})

        ok = True
        try:
            answer = self._reply(other, sender, history, chain + (other.id,), self._relay(tid, other.id)) or "(no reply)"
        except Exception as e:  # noqa: BLE001 - one colleague failing must not end the run
            if self.cancelled.is_set():
                raise
            ok, answer = False, f"(Couldn't reply: {e})"
        answer = answer[:MAX_CHAT_REPLY]
        with self._lock:
            thread["history"].append((other.id, answer))
        self.emit({"type": "chat_msg", "thread_id": tid, "agent_id": other.id, "text": answer, "failed": not ok})
        return ok, f"{other.name} replied:\n\n{answer}"

    def _relay(self, tid: str, aid: str) -> Callable[[dict], None]:
        """Show the steps a colleague takes while answering, inside that chat."""
        renamed: dict[str, str] = {}

        def relay(event: dict) -> None:
            kind = event.get("type")
            if kind not in ("tool", "approval", "tool_output", "tool_result"):
                return  # the reply itself is sent as one message
            raw = event["id"]
            if kind == "tool":
                with self._lock:
                    unique, n = f"{tid}_{raw}", 1
                    while unique in self._seen_tool_ids:
                        n += 1
                        unique = f"{tid}_{raw}_{n}"
                    self._seen_tool_ids.add(unique)
                renamed[raw] = unique
            self.emit({**event, "type": f"chat_{kind}", "id": renamed.get(raw, raw), "thread_id": tid, "agent_id": aid})

        return relay
