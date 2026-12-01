"""Keeps the packaged app up to date from its GitHub releases.

A new version is downloaded in the background, checked against the size and SHA-256
that GitHub lists for it, and swapped in when the app restarts or closes. Windows
won't overwrite a running .exe but does let it be renamed, so the old one steps
aside and is deleted on the next start.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

VERSION = "1.2.0"  # raise this with every release: the release's tag is compared with it
REPO = "TheKingOfJokers/Peep"
LATEST_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
ASSET_PREFIX = f"https://api.github.com/repos/{REPO}/releases/assets/"
PAGE_URL = f"https://github.com/{REPO}/releases/latest"
ASSET_NAME = "PeepBot.exe"
MAX_SIZE = 500 * 1024 * 1024
TIMEOUT = 30
FIRST_CHECK_AFTER = 8  # seconds after the app starts
CHECK_EVERY = 6 * 3600


class UpdateError(Exception):
    pass


def version_tuple(text: str) -> tuple[int, int, int]:
    found = re.match(r"\s*v?(\d+)(?:\.(\d+))?(?:\.(\d+))?\s*$", str(text or ""))
    if not found:
        return (0, 0, 0)
    return tuple(int(n or 0) for n in found.groups())


def _open(url: str, token: str, accept: str):
    request = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "PeepBot-Updater"})
    if token:
        # never carried along to the download host GitHub redirects to
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    response = urllib.request.urlopen(request, timeout=TIMEOUT)
    if not response.geturl().startswith("https://"):
        response.close()
        raise UpdateError("The download left the secure connection, so it was stopped.")
    return response


def _digest(path: Path) -> str:
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            sha.update(block)
    return sha.hexdigest()


class Updater:
    """`token` returns the GitHub token the user connected (or ""); `enabled` says whether
    updates are automatic."""

    def __init__(self, folder: Path, frozen: bool, token, enabled):
        self.folder = Path(folder)
        self.can_install = frozen and sys.platform == "win32"
        self.token = token
        self.enabled = enabled
        self._lock = threading.Lock()  # one check or install at a time
        self._stop = threading.Event()
        self._file: Path | None = None  # the checked download, waiting to be installed
        self._sha = ""
        self._file_version = ""
        self._installed = False
        self.state = {"status": "idle", "version": VERSION, "new": "", "notes": "", "page": PAGE_URL,
                      "progress": 0, "error": "", "checked_at": 0, "can_install": self.can_install}

    def public(self) -> dict:
        return {**self.state, "auto": bool(self.enabled())}

    # ---- looking and downloading ----
    def _latest(self) -> tuple[dict, str]:
        token = self.token()
        for attempt in ([token, ""] if token else [""]):
            try:
                with _open(LATEST_URL, attempt, "application/vnd.github+json") as r:
                    return json.loads(r.read(2_000_000).decode("utf-8")), attempt
            except urllib.error.HTTPError as e:
                if e.code == 401 and attempt:
                    continue  # an expired token shouldn't block a public download
                if e.code == 404:
                    raise UpdateError("No release is visible. While the repository is private, connect GitHub in "
                                      "Settings, Connections with an account that can see it.") from None
                if e.code in (403, 429):
                    raise UpdateError("GitHub is limiting requests right now. Try again later.") from None
                raise UpdateError(f"GitHub answered with an error ({e.code}).") from None
            except (OSError, ValueError) as e:
                raise UpdateError(f"Couldn't reach GitHub ({e}).") from None
        raise UpdateError("GitHub didn't accept the saved sign-in.")

    def check(self, download: bool = True) -> dict:
        if not self._lock.acquire(blocking=False):
            return self.public()
        try:
            if self._installed:
                return self.public()
            before = dict(self.state)
            self.state.update(status="checking", error="")
            release, token = self._latest()
            tag = str(release.get("tag_name") or "")
            self.state["checked_at"] = int(time.time())
            if version_tuple(tag) <= version_tuple(VERSION):
                self.state.update(status="latest", new="", notes="")
                return self.public()
            self.state.update(new=tag.lstrip("v"), notes=str(release.get("body") or "")[:4000])
            asset = next((a for a in release.get("assets") or [] if a.get("name") == ASSET_NAME), None)
            sha = str((asset or {}).get("digest") or "")
            sound = (asset and sha.startswith("sha256:") and str(asset.get("url", "")).startswith(ASSET_PREFIX)
                     and 0 < int(asset.get("size") or 0) <= MAX_SIZE)
            if not (self.can_install and sound and download):
                if before["status"] == "ready" and before["new"] == self.state["new"]:
                    self.state["status"] = "ready"
                else:
                    self.state["status"] = "available"
                return self.public()
            self._download(asset, sha[7:].lower(), token)
            self.state.update(status="ready", progress=100)
        except UpdateError as e:
            self.state.update(status="error", error=str(e))
        except (OSError, ValueError) as e:
            self.state.update(status="error", error=f"The update didn't finish ({e}).")
        finally:
            if self.state["status"] == "error" and self._file and self._file.is_file():
                # an earlier download is still good
                self.state.update(status="ready", new=self._file_version, error="")
            self._lock.release()
        return self.public()

    def _download(self, asset: dict, sha: str, token: str) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        target = self.folder / f"PeepBot-{self.state['new']}.exe"
        size = int(asset["size"])
        if not (target.is_file() and target.stat().st_size == size and _digest(target) == sha):
            self.state.update(status="downloading", progress=0)
            part = target.with_suffix(".part")
            seen, hasher = 0, hashlib.sha256()
            try:
                with _open(str(asset["url"]), token, "application/octet-stream") as r, open(part, "wb") as f:
                    for block in iter(lambda: r.read(1 << 18), b""):
                        seen += len(block)
                        if seen > size or self._stop.is_set():
                            break
                        hasher.update(block)
                        f.write(block)
                        self.state["progress"] = seen * 100 // size
                if seen != size or hasher.hexdigest() != sha:
                    raise UpdateError("The download didn't match what GitHub listed, so it was thrown away.")
                os.replace(part, target)
            finally:
                part.unlink(missing_ok=True)
        for old in self.folder.glob("PeepBot-*.exe"):
            if old != target:
                old.unlink(missing_ok=True)
        self._file, self._sha, self._file_version = target, sha, self.state["new"]

    # ---- installing ----
    def install(self, wait: float = 10) -> None:
        """Put the downloaded version where the running app is. It takes over at the next start."""
        if not self._lock.acquire(timeout=wait):
            raise UpdateError("Still checking for updates. Try again in a moment.")
        try:
            if self._installed:
                return
            if not (self.can_install and self._file and self._file.is_file()):
                raise UpdateError("There is no downloaded update to install.")
            app = Path(sys.executable).resolve()
            staged = app.with_name(f"{app.stem}.new{app.suffix}")
            old = app.with_name(f"{app.stem}.old{app.suffix}")
            try:
                shutil.copyfile(self._file, staged)
                if _digest(staged) != self._sha:
                    raise UpdateError("The copied update was damaged, so nothing was changed.")
                if old.exists():
                    try:
                        old.unlink()
                    except OSError:
                        old = app.with_name(f"{app.stem}.old-{int(time.time())}{app.suffix}")
                os.replace(app, old)
                try:
                    os.replace(staged, app)
                except OSError:
                    os.replace(old, app)  # put the working version back
                    raise
            except OSError as e:
                raise UpdateError(f"Couldn't replace the app ({e}). Download the new version from GitHub instead.") from None
            finally:
                try:
                    staged.unlink(missing_ok=True)
                except OSError:
                    pass
            self._installed = True
        finally:
            self._lock.release()

    def relaunch(self) -> None:
        """Start the installed version. It waits for this copy to let go of the port."""
        env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")  # unpack afresh, not into our folder
        env.pop("_MEIPASS2", None)
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        subprocess.Popen([str(Path(sys.executable).resolve()), "--after-update"], env=env,
                         creationflags=flags, close_fds=True)

    def cleanup(self) -> None:
        """Delete what the last update left behind."""
        if not self.can_install:
            return
        app = Path(sys.executable).resolve()
        leftovers = [*app.parent.glob(f"{app.stem}.old*{app.suffix}"), app.with_name(f"{app.stem}.new{app.suffix}")]
        for f in self.folder.glob("PeepBot-*"):
            found = re.match(r"PeepBot-([\d.]+)\.(?:exe|part)$", f.name)
            if found and version_tuple(found.group(1)) <= version_tuple(VERSION):
                leftovers.append(f)
        for f in leftovers:
            try:
                f.unlink(missing_ok=True)
            except OSError:
                pass  # still in use: next time

    # ---- on its own ----
    def start(self) -> None:
        if not self.can_install:
            return  # running from source: update with git

        def loop():
            wait = FIRST_CHECK_AFTER
            while not self._stop.wait(wait):
                with self._lock:
                    self.cleanup()
                if self.enabled():
                    self.check()
                wait = CHECK_EVERY

        threading.Thread(target=loop, daemon=True).start()

    def finish(self) -> None:
        """As the app closes: install what is waiting, so the next start is the new version."""
        self._stop.set()
        if self._file and self.enabled() and not self._installed:
            try:
                self.install(wait=1)  # closing mustn't hang on a slow check
            except UpdateError as e:
                print(e)
