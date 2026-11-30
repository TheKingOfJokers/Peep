"""
What each agent keeps for itself between chats: skills it can follow again, and
short notes it chose to remember. One JSON file per agent, inside the app's data
folder (which the file tools can never touch).
"""

from __future__ import annotations

import json
import re
import threading
import time
import uuid
from pathlib import Path

MAX_SKILLS = 40
MAX_NOTES = 80
NAME_LIMIT = 48
ABOUT_LIMIT = 160
STEPS_LIMIT = 6000
NOTE_LIMIT = 400

_lock = threading.RLock()


class MindError(Exception):
    """Something couldn't be saved or found; the message says why."""


def slug(name: str) -> str:
    """Skill names are matched loosely: "Release Notes" and "release-notes" are the same."""
    return re.sub(r"[^\w]+", "-", str(name or "").strip().lower(), flags=re.UNICODE).strip("-")[:NAME_LIMIT]


def _line(value, limit: int) -> str:
    return " ".join(str(value or "").split())[:limit]


class Mind:
    """One agent's skills and memory."""

    def __init__(self, folder: Path, aid: str):
        if not re.fullmatch(r"\d{1,9}", str(aid)):
            raise MindError("Unknown bot.")
        self.path = Path(folder) / f"{aid}.json"

    # ---- storage ----
    def load(self) -> dict:
        with _lock:
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                data = {}
        data = data if isinstance(data, dict) else {}
        return {
            "skills": [s for s in data.get("skills") or [] if isinstance(s, dict) and s.get("id") and s.get("instructions")],
            "memory": [n for n in data.get("memory") or [] if isinstance(n, dict) and n.get("id") and n.get("text")],
        }

    def _save(self, data: dict) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)

    def erase(self) -> None:
        with _lock:
            self.path.unlink(missing_ok=True)

    # ---- skills ----
    def find_skill(self, name: str) -> dict | None:
        wanted = slug(name)
        return next((s for s in self.load()["skills"] if s["id"] == wanted), None)

    def save_skill(self, name, description, instructions, author: str = "bot") -> str:
        sid = slug(name)
        steps = str(instructions or "").strip()
        if not sid:
            raise MindError("A skill needs a name.")
        if not steps:
            raise MindError("A skill needs instructions.")
        if len(steps) > STEPS_LIMIT:
            raise MindError(f"Keep the instructions under {STEPS_LIMIT} characters.")
        with _lock:
            data = self.load()
            old = next((s for s in data["skills"] if s["id"] == sid), None)
            if old is None and len(data["skills"]) >= MAX_SKILLS:
                raise MindError(f"There is room for {MAX_SKILLS} skills. Delete one first.")
            skill = {
                "id": sid,
                "name": _line(name, NAME_LIMIT),
                "description": _line(description, ABOUT_LIMIT),
                "instructions": steps,
                "author": old.get("author", author) if old else author,
                "updated": int(time.time()),
                "uses": old.get("uses", 0) if old else 0,
            }
            data["skills"] = [s for s in data["skills"] if s["id"] != sid] + [skill]
            self._save(data)
        return f"{'Updated' if old else 'Saved'} the skill \"{skill['name']}\"."

    def use_skill(self, name: str) -> str:
        with _lock:
            data = self.load()
            skill = next((s for s in data["skills"] if s["id"] == slug(name)), None)
            if skill is None:
                known = ", ".join(s["name"] for s in data["skills"]) or "none"
                raise MindError(f"No skill called \"{name}\". Your skills: {known}.")
            skill["uses"] = skill.get("uses", 0) + 1
            self._save(data)
        return f"Skill \"{skill['name']}\". Follow these steps:\n\n{skill['instructions']}"

    def delete_skill(self, name: str) -> str:
        with _lock:
            data = self.load()
            kept = [s for s in data["skills"] if s["id"] != slug(name)]
            if len(kept) == len(data["skills"]):
                raise MindError(f"No skill called \"{name}\".")
            data["skills"] = kept
            self._save(data)
        return f"Deleted the skill \"{name}\"."

    # ---- memory ----
    def remember(self, text) -> str:
        note = _line(text, NOTE_LIMIT)
        if not note:
            raise MindError("There is nothing to remember.")
        with _lock:
            data = self.load()
            if any(n["text"].lower() == note.lower() for n in data["memory"]):
                return "Already remembered."
            data["memory"].append({"id": uuid.uuid4().hex[:6], "text": note, "at": int(time.time())})
            data["memory"] = data["memory"][-MAX_NOTES:]  # the oldest notes make room
            self._save(data)
        return f"Remembered: {note}"

    def forget(self, note_id) -> str:
        with _lock:
            data = self.load()
            kept = [n for n in data["memory"] if n["id"] != str(note_id or "").strip()]
            if len(kept) == len(data["memory"]):
                raise MindError("No note has that id.")
            data["memory"] = kept
            self._save(data)
        return "Forgotten."

    def act(self, name: str, args: dict, author: str = "bot") -> str:
        """Run one of the mind tools."""
        if name == "save_skill":
            return self.save_skill(args.get("name"), args.get("description"), args.get("instructions"), author)
        if name == "use_skill":
            return self.use_skill(args.get("name"))
        if name == "delete_skill":
            return self.delete_skill(args.get("name"))
        if name == "remember":
            return self.remember(args.get("note"))
        if name == "forget":
            return self.forget(args.get("id"))
        raise MindError(f"Unknown action: {name}")
