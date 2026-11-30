"""
Scheduled tasks: a bot does a job at a set time while the app is open, and the
result appears in the chat list.
"""

from __future__ import annotations

import re
import threading
import time
import uuid
from datetime import datetime, timedelta

REPEATS = ("once", "interval", "daily", "weekly")
ACCESS = ("read", "full")  # look only, or use every tool without asking
MIN_MINUTES = 15
MAX_MINUTES = 7 * 24 * 60
MAX_SCHEDULES = 20
RUN_LIMIT = 15 * 60  # seconds before a run is stopped
TICK = 10


class ScheduleError(Exception):
    """The schedule can't be saved; the message says why."""


def next_after(entry: dict, now: float) -> float | None:
    """The next time this should run after `now` (local time), or None if never."""
    repeat = entry["repeat"]
    if repeat == "once":
        at = datetime.fromisoformat(entry["at"]).timestamp()
        return at if at > now else None
    if repeat == "interval":
        return now + entry["minutes"] * 60
    hour, minute = map(int, entry["time"].split(":"))
    moment = datetime.fromtimestamp(now).replace(hour=hour, minute=minute, second=0, microsecond=0)
    if repeat == "daily":
        while moment.timestamp() <= now:
            moment += timedelta(days=1)
    else:  # weekly; 0 is Monday
        moment += timedelta(days=(entry["weekday"] - moment.weekday()) % 7)
        while moment.timestamp() <= now:
            moment += timedelta(days=7)
    return moment.timestamp()


def build(body: dict, bots: dict, now: float | None = None) -> dict:
    """Check what the page sent and turn it into a schedule."""
    now = time.time() if now is None else now
    name = " ".join(str(body.get("name") or "").split())[:60]
    prompt = str(body.get("prompt") or "").strip()[:4000]
    aid = str(body.get("agent_id") or "")
    repeat = body.get("repeat")
    if not name:
        raise ScheduleError("Give the task a name.")
    if not prompt:
        raise ScheduleError("Say what the bot should do.")
    if aid not in bots:
        raise ScheduleError("Choose a bot.")
    if repeat not in REPEATS:
        raise ScheduleError("Choose how often it runs.")
    entry = {
        "id": uuid.uuid4().hex[:8], "name": name, "prompt": prompt, "agent_id": aid, "repeat": repeat,
        "access": body.get("access") if body.get("access") in ACCESS else "read",
        "enabled": True, "last_run": 0, "last_status": "", "last_error": "", "last_task": "",
    }
    if repeat == "once":
        try:
            entry["at"] = datetime.fromisoformat(str(body.get("at") or "")).strftime("%Y-%m-%dT%H:%M")
        except ValueError:
            raise ScheduleError("Choose a date and time.") from None
    elif repeat == "interval":
        try:
            entry["minutes"] = int(body.get("minutes"))
        except (TypeError, ValueError):
            raise ScheduleError("Say how many minutes apart.") from None
        if not MIN_MINUTES <= entry["minutes"] <= MAX_MINUTES:
            raise ScheduleError(f"Choose between {MIN_MINUTES} minutes and one week.")
    else:
        entry["time"] = str(body.get("time") or "")
        if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", entry["time"]):
            raise ScheduleError("Choose a time of day.")
        if repeat == "weekly":
            try:
                entry["weekday"] = int(body.get("weekday")) % 7
            except (TypeError, ValueError):
                raise ScheduleError("Choose a day.") from None
    entry["next_run"] = next_after(entry, now)
    if entry["next_run"] is None:
        raise ScheduleError("That time has already passed.")
    return entry


class Recorder:
    """Collects a run's events into the parts of a saved chat reply."""

    def __init__(self):
        self.parts: list[dict] = []

    def _tool(self, parts: list, call_id: str) -> dict | None:
        return next((p for p in parts if p.get("type") == "tool" and p.get("id") == call_id), None)

    def emit(self, event: dict) -> None:
        kind = str(event.get("type") or "")
        parts = self.parts
        if kind.startswith("chat_"):
            if kind == "chat_open":
                parts.append({"type": "chat", "id": event["thread_id"], "members": [int(m) for m in event["members"]],
                              "items": [], "typing": None})
                return
            chat = next((p for p in parts if p.get("type") == "chat" and p["id"] == event.get("thread_id")), None)
            if chat is None:
                return
            if kind == "chat_msg":
                chat["items"].append({"type": "msg", "agentId": int(event["agent_id"]), "text": event.get("text", ""),
                                      "failed": bool(event.get("failed"))})
                return
            parts, kind = chat["items"], kind[5:]
        if kind == "text_delta":
            if parts and parts[-1].get("type") == "text":
                parts[-1]["text"] += event["delta"]
            else:
                parts.append({"type": "text", "text": event["delta"]})
        elif kind == "text" and event.get("text"):
            parts.append({"type": "text", "text": event["text"]})
        elif kind == "tool":
            part = {"type": "tool", "id": event["id"], "name": event["name"], "args": event.get("args") or {},
                    "status": "running"}
            if event.get("title"):
                part["title"] = event["title"]
            if event.get("agent_id") is not None:
                part["agentId"] = int(event["agent_id"])
            parts.append(part)
        elif kind == "tool_result":
            part = self._tool(parts, event["id"])
            if part:
                part.update({k: event[k] for k in ("status", "output", "images", "seconds") if k in event})
        elif kind == "checklist":
            mine = next((p for p in parts if p.get("type") == "checklist" and p.get("agentId") == event["agent_id"]), None)
            if mine:
                mine["items"] = event["items"]
            else:
                parts.append({"type": "checklist", "agentId": event["agent_id"], "items": event["items"]})

    def text(self) -> str:
        return "\n\n".join(p["text"] for p in self.parts if p.get("type") == "text")


class Scheduler:
    """Watches the clock and starts what is due, one run per schedule at a time."""

    def __init__(self, due, run, event=threading.Event):
        self._event = event  # the kind of "stop" signal a run is given
        self._due = due  # due(now) -> ids that should start, and moves their next time on
        self._run = run  # run(id, cancelled)
        self.running: dict[str, threading.Event] = {}
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        if self._thread is None:
            self._stop.clear()
            self._thread = threading.Thread(target=self._loop, daemon=True)
            self._thread.start()

    def _loop(self) -> None:
        while not self._stop.wait(TICK):
            try:
                for sid in self._due(time.time()):
                    self.launch(sid)
            except Exception as e:  # noqa: BLE001 - one bad entry must not stop the clock
                print(f"Scheduled tasks: {e}")

    def launch(self, sid: str) -> bool:
        """Start one now. False if it is already running."""
        cancelled = self._event()
        with self._lock:
            if sid in self.running:
                return False
            self.running[sid] = cancelled

        def work() -> None:
            timer = threading.Timer(RUN_LIMIT, cancelled.set)
            timer.daemon = True
            timer.start()
            try:
                self._run(sid, cancelled)
            finally:
                timer.cancel()
                with self._lock:
                    if self.running.get(sid) is cancelled:
                        del self.running[sid]

        threading.Thread(target=work, daemon=True).start()
        return True

    def cancel(self, sid: str | None = None) -> None:
        with self._lock:
            events = list(self.running.values()) if sid is None else [e for k, e in self.running.items() if k == sid]
        for event in events:
            event.set()

    def stop(self) -> None:
        self._stop.set()
        self.cancel()
        self._thread = None
