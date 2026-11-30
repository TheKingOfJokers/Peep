"""
Skills every bot can use: a few that come with the app, plus the ones you add.

A skill you add is a folder holding a SKILL.md file (the same layout Claude's
skills use), so adding one is as easy as dropping it into the skills folder:

    ---
    name: Release notes
    description: when preparing a release
    ---
    1. Read what changed...
"""

from __future__ import annotations

import re
import shutil
import threading
from pathlib import Path

from mind import ABOUT_LIMIT, NAME_LIMIT, MindError, slug

MAX_SHARED = 100
FILE_LIMIT = 12_000  # characters of instructions in one shared skill

_lock = threading.RLock()


def _built_in(name: str, description: str, *steps: str) -> dict:
    return {
        "id": slug(name), "name": name, "description": description, "built_in": True,
        "instructions": "\n".join(f"{i}. {step}" for i, step in enumerate(steps, 1)),
    }


BUILT_IN = [
    _built_in(
        "Build in Roblox Studio", "when building or changing a Roblox game in Studio",
        "Call system_info first. If the plugin is not connected, stop and ask the user to open Studio and click Connect in the roblox-mcp-pro plugin.",
        "Call workspace_state to see what is already in the place.",
        "Make related changes together with batch_execute, so they undo as one step.",
        "Check each result. If the top-level ok is false, read firstError and fix that operation.",
        "Before placing things, use spatial_query check_placement. After building, use capture_studio to look at the result.",
        "For scripts, search for and edit only the lines needed, then run analyze before any playtest.",
    ),
    _built_in(
        "Code review", "when asked to review code or a change",
        "Read the files involved, and the code that calls them, before judging anything.",
        "Look for real bugs first: wrong results, crashes, lost data, security holes, missed edge cases.",
        "For each finding give the file and line, what goes wrong, and an input that shows it.",
        "Then list smaller improvements separately. Say clearly if you found no bugs.",
        "Do not edit files unless asked.",
    ),
    _built_in(
        "Fix a bug", "when something is broken or an error appears",
        "Reproduce the problem, or find the exact line that causes it, before changing anything.",
        "State the cause in one sentence.",
        "Make the smallest change that fixes the cause, not only the symptom.",
        "Run the code or its tests to show it works now.",
        "Mention anything similar elsewhere that has the same fault.",
    ),
    _built_in(
        "Write tests", "when asked to add or improve tests",
        "Find how the project already tests things and follow that style.",
        "Cover the normal case, the edges (empty, very large, wrong type) and the failures.",
        "Keep each test about one behaviour, with a name that says which.",
        "Run the tests and fix any that fail for the wrong reason.",
    ),
    _built_in(
        "Explain a project", "when asked what a project or folder does",
        "List the folder and read the README and the entry points.",
        "Say in two sentences what it is for.",
        "Describe the main parts and how data moves between them.",
        "Finish with how to run it and where to start reading.",
    ),
    _built_in(
        "Research a topic", "when current or outside information is needed",
        "Search the web with two or three different wordings.",
        "Open the most reliable pages, preferring original sources and recent dates.",
        "Report what the sources agree on, where they differ, and what stays unknown.",
        "Give the address of every source you relied on. Never invent one.",
    ),
    _built_in(
        "Release notes", "when preparing a release or summing up changes",
        "Find what changed from the history or the files themselves.",
        "Group the changes into new, improved and fixed.",
        "Describe each in plain words a user understands, not in code names.",
        "Point out anything the user must do after updating.",
    ),
    _built_in(
        "Translate to Arabic", "when asked to translate text or interface wording into Arabic",
        "Translate the meaning in clear Modern Standard Arabic unless a dialect is asked for.",
        "Keep names, code, commands, file names and placeholders exactly as they are.",
        "Keep interface text short, and use the same word for the same thing throughout.",
        "List any phrase that has no good equivalent and what you chose instead.",
    ),
    _built_in(
        "Plan a task", "when a request is large or unclear",
        "Restate the goal in one sentence and note what is not yet known.",
        "Break the work into small steps in order, and say which can be done at the same time.",
        "Name the risks and how to check each step worked.",
        "Keep the plan on your checklist and update it as you go.",
    ),
]


def parse(text: str, fallback_name: str = "") -> dict:
    """Read a SKILL.md file: optional front matter with name and description, then the steps."""
    text = str(text or "").lstrip("﻿").replace("\r\n", "\n").strip()
    meta: dict[str, str] = {}
    found = re.match(r"^---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", text, re.S)
    if found:
        key = None
        for line in found.group(1).split("\n"):
            pair = re.match(r"^([A-Za-z_-]+)[ \t]*:[ \t]*(.*)$", line)
            if pair:
                key = pair.group(1).lower()
                value = pair.group(2).strip()
                meta[key] = "" if value in ("|", ">", "|-", ">-") else value.strip("\"'")
            elif key and line.startswith((" ", "\t")):
                meta[key] = f"{meta[key]} {line.strip()}".strip()
        text = text[found.end():].strip()
    heading = re.match(r"^#+[ \t]+(.+)", text)
    name = meta.get("name") or (heading.group(1).strip() if heading else "") or fallback_name
    return {
        "name": " ".join(name.split())[:NAME_LIMIT],
        "description": " ".join(meta.get("description", "").split())[:ABOUT_LIMIT],
        "instructions": text,
    }


class Library:
    """The shared skills. `off` holds the ids the user has switched off."""

    def __init__(self, folder: Path, off=()):
        self.folder = Path(folder)
        self.off = set(off or ())

    def _added(self) -> list[dict]:
        found = []
        if not self.folder.is_dir():
            return found
        for path in sorted(self.folder.iterdir()):
            file = path / "SKILL.md" if path.is_dir() else path
            if file.suffix.lower() != ".md" or not file.is_file():
                continue
            try:
                if file.stat().st_size > FILE_LIMIT * 8:
                    continue
                skill = parse(file.read_text(encoding="utf-8", errors="replace"), path.stem)
            except OSError:
                continue
            sid = slug(skill["name"])
            if sid and skill["instructions"]:
                skill["instructions"] = skill["instructions"][:FILE_LIMIT]
                found.append({**skill, "id": sid, "built_in": False, "path": path})
        return found[:MAX_SHARED]

    def all(self) -> list[dict]:
        """Every shared skill. One you add replaces a built-in one with the same name."""
        merged = {s["id"]: s for s in BUILT_IN}
        with _lock:
            merged.update({s["id"]: s for s in self._added()})
        return [{**s, "enabled": s["id"] not in self.off} for s in merged.values()]

    def enabled(self) -> list[dict]:
        return [s for s in self.all() if s["enabled"]]

    def find(self, name: str) -> dict | None:
        wanted = slug(name)
        return next((s for s in self.all() if s["id"] == wanted), None)

    def save(self, name, description, instructions) -> dict:
        name = " ".join(str(name or "").split())[:NAME_LIMIT]
        about = " ".join(str(description or "").split())[:ABOUT_LIMIT]
        steps = str(instructions or "").replace("\r\n", "\n").strip()
        sid = slug(name)
        if not sid:
            raise MindError("A skill needs a name.")
        if not steps:
            raise MindError("A skill needs instructions.")
        if len(steps) > FILE_LIMIT:
            raise MindError(f"Keep the instructions under {FILE_LIMIT} characters.")
        with _lock:
            added = self._added()
            old = next((s for s in added if s["id"] == sid), None)
            if old is None and len(added) >= MAX_SHARED:
                raise MindError(f"There is room for {MAX_SHARED} skills. Delete one first.")
            target = old["path"] if old else self.folder / sid
            file = target if target.suffix.lower() == ".md" and not target.is_dir() else target / "SKILL.md"
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(f"---\nname: {name}\ndescription: {about}\n---\n\n{steps}\n", encoding="utf-8")
        return self.find(name)

    def delete(self, name: str) -> None:
        wanted = slug(name)
        with _lock:
            skill = next((s for s in self._added() if s["id"] == wanted), None)
            if skill is None:
                raise MindError("Only skills you added can be deleted. Switch this one off instead.")
            path = skill["path"]
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink()
