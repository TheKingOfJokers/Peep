"""GitHub for Peep Bot: your account, your repositories, and git that can push.

The token is passed to git one command at a time (as an HTTP header), so it is never written
into a repository's .git/config, a remote URL, or any output a bot or the page can see.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.github.com"
TIMEOUT = 20
GIT_TIMEOUT = 300  # clones and pushes of big repos take a while
MAX_OUT = 24_000
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class GitHubError(Exception):
    """A problem worth showing to the user as it is."""


# --------------------------------------------------------------------------- #
# The REST API
# --------------------------------------------------------------------------- #
def request(token: str, method: str, path: str, body: dict | None = None) -> tuple[dict | list, dict]:
    """Call the GitHub API. Returns (json, headers)."""
    url = path if path.startswith("http") else API + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "PeepBot",
        **({"Content-Type": "application/json"} if data else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
            raw = res.read()
            return (json.loads(raw) if raw else {}), dict(res.headers)
    except urllib.error.HTTPError as e:
        try:
            said = json.loads(e.read() or b"{}")
        except ValueError:
            said = {}
        message = said.get("message") or e.reason
        errors = "; ".join(str(x.get("message") or x.get("code") or "") for x in said.get("errors") or [] if isinstance(x, dict))
        if e.code == 401:
            raise GitHubError("GitHub didn't accept that token. It may be wrong, expired or revoked.") from None
        if e.code == 403 and "rate limit" in str(message).lower():
            raise GitHubError("GitHub's rate limit was reached. Try again in a few minutes.") from None
        if e.code in (403, 404):
            raise GitHubError(f"GitHub said: {message}. The token may not have access to this repository.") from None
        raise GitHubError(f"GitHub said: {message}{f' ({errors})' if errors else ''}") from None
    except urllib.error.URLError as e:
        raise GitHubError(f"Couldn't reach GitHub: {e.reason}") from None


def whoami(token: str) -> dict:
    """The account a token belongs to, and what it may do."""
    user, headers = request(token, "GET", "/user")
    scopes = [s.strip() for s in (headers.get("X-OAuth-Scopes") or headers.get("x-oauth-scopes") or "").split(",") if s.strip()]
    classic = token.startswith("ghp_") or token.startswith("gho_") or bool(scopes)
    warning = ""
    if classic and "repo" not in scopes and "public_repo" not in scopes:
        warning = "This token can't change repositories. Give it the \"repo\" scope so bots can push."
    elif classic and "repo" not in scopes:
        warning = "This token only reaches public repositories. Add the \"repo\" scope for private ones."
    return {
        "login": user.get("login", ""),
        "name": user.get("name") or user.get("login", ""),
        "id": user.get("id") or 0,
        "email": user.get("email") or "",
        "scopes": scopes,
        "warning": warning,
    }


def list_repos(token: str, query: str = "") -> list[dict]:
    """Your repositories (owned, shared with you, and your organisations'), newest first."""
    repos: list[dict] = []
    url = "/user/repos?per_page=100&sort=pushed&affiliation=owner,collaborator,organization_member"
    for _ in range(5):  # up to 500
        page, headers = request(token, "GET", url)
        repos += page if isinstance(page, list) else []
        nxt = re.search(r'<([^>]+)>;\s*rel="next"', headers.get("Link") or headers.get("link") or "")
        if not nxt:
            break
        url = nxt.group(1)
    wanted = query.strip().lower()
    out = []
    for r in repos:
        if wanted and wanted not in f"{r.get('full_name', '')} {r.get('description') or ''}".lower():
            continue
        out.append({
            "full_name": r.get("full_name", ""),
            "name": r.get("name", ""),
            "private": bool(r.get("private")),
            "description": (r.get("description") or "")[:160],
            "default_branch": r.get("default_branch") or "main",
            "pushed_at": r.get("pushed_at") or "",
            "language": r.get("language") or "",
            "can_push": bool((r.get("permissions") or {}).get("push")),
            "fork": bool(r.get("fork")),
        })
    return out


def gh_cli_token() -> str:
    """The token the GitHub CLI is signed in with, if it is installed and signed in."""
    gh = shutil.which("gh") or next((p for p in (
        r"C:\Program Files\GitHub CLI\gh.exe", str(Path.home() / "AppData/Local/Programs/GitHub CLI/gh.exe")) if Path(p).is_file()), None)
    if not gh:
        raise GitHubError("The GitHub CLI isn't installed here. Paste a token instead.")
    try:
        done = subprocess.run([gh, "auth", "token", "-h", "github.com"], capture_output=True, text=True, timeout=15,
                              creationflags=NO_WINDOW)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise GitHubError(f"Couldn't ask the GitHub CLI: {e}") from None
    token = done.stdout.strip()
    if done.returncode or not token:
        raise GitHubError("The GitHub CLI isn't signed in. Run \"gh auth login\" first, or paste a token instead.")
    return token


def gh_cli_found() -> bool:
    return bool(shutil.which("gh")) or Path(r"C:\Program Files\GitHub CLI\gh.exe").is_file()


# --------------------------------------------------------------------------- #
# git
# --------------------------------------------------------------------------- #
def git_path() -> str | None:
    found = shutil.which("git")
    if found:
        return found
    for p in (r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files (x86)\Git\cmd\git.exe",
              str(Path.home() / "AppData/Local/Programs/Git/cmd/git.exe")):
        if Path(p).is_file():
            return p
    return None


def _auth_args(token: str) -> list[str]:
    if not token:
        return []
    basic = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    return ["-c", "credential.helper=", "-c", f"http.https://github.com/.extraheader=AUTHORIZATION: basic {basic}"]


def _scrub(text: str, token: str) -> str:
    if token:
        text = text.replace(token, "***")
        text = text.replace(base64.b64encode(f"x-access-token:{token}".encode()).decode(), "***")
    return re.sub(r"https://[^@\s/]+@github\.com", "https://github.com", text)


def run_git(args: list[str], cwd: str | Path | None, token: str = "", identity: dict | None = None,
            timeout: int = 60, check: bool = True) -> str:
    """Run git. Network commands get the token as a header for this run only."""
    git = git_path()
    if not git:
        raise GitHubError("Git isn't installed on this computer. Get it from https://git-scm.com/download/win, then try again.")
    pre = _auth_args(token)
    if identity and identity.get("name"):
        pre += ["-c", f"user.name={identity['name']}", "-c", f"user.email={identity['email']}"]
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never", "GIT_ASKPASS": "", "SSH_ASKPASS": ""}
    try:
        done = subprocess.run([git, *pre, *args], cwd=str(cwd) if cwd else None, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout, env=env, creationflags=NO_WINDOW)
    except subprocess.TimeoutExpired:
        raise GitHubError(f"git {args[0]} took too long and was stopped.") from None
    except OSError as e:
        raise GitHubError(f"Couldn't run git: {e}") from None
    out = _scrub((done.stdout or "") + (("\n" + done.stderr) if done.stderr.strip() else ""), token).strip()
    if check and done.returncode:
        raise GitHubError(out or f"git {args[0]} failed.")
    if len(out) > MAX_OUT:
        out = out[:MAX_OUT] + f"\n... ({len(out) - MAX_OUT} more characters cut)"
    return out


def repo_root(folder: str | Path) -> Path | None:
    try:
        return Path(run_git(["rev-parse", "--show-toplevel"], folder, check=True).splitlines()[-1])
    except (GitHubError, IndexError):
        return None


def remote_repo(root: str | Path) -> str:
    """owner/name of the GitHub remote called origin, or ''."""
    try:
        url = run_git(["remote", "get-url", "origin"], root)
    except GitHubError:
        return ""
    found = re.search(r"github\.com[:/]([^/\s]+)/([^/\s]+?)(?:\.git)?/?$", url.strip())
    return f"{found.group(1)}/{found.group(2)}" if found else ""


def current_branch(root: str | Path) -> str:
    return run_git(["rev-parse", "--abbrev-ref", "HEAD"], root).strip()


def identity_for(root: str | Path, account: dict) -> dict | None:
    """Commit as the GitHub account, unless git already has a name and email set up."""
    try:
        has = run_git(["config", "user.email"], root, check=False).strip()
    except GitHubError:
        has = ""
    if has or not account.get("login"):
        return None
    email = account.get("email") or f"{account.get('id') or 0}+{account['login']}@users.noreply.github.com"
    return {"name": account.get("name") or account["login"], "email": email}


def repo_state(folder: str | Path) -> dict:
    """What the page shows about the project folder's repository."""
    if not git_path():
        return {"git": False}
    root = repo_root(folder)
    if not root:
        return {"git": True, "repo": False}
    state = {"git": True, "repo": True, "root": str(root), "remote": remote_repo(root)}
    try:
        state["branch"] = current_branch(root)
        lines = run_git(["status", "--porcelain=v1", "--branch"], root).splitlines()
        head = lines[0] if lines and lines[0].startswith("##") else ""
        state["changed"] = len([x for x in lines if not x.startswith("##")])
        state["ahead"] = int((re.search(r"ahead (\d+)", head) or [0, 0])[1])
        state["behind"] = int((re.search(r"behind (\d+)", head) or [0, 0])[1])
        state["upstream"] = "..." in head
    except GitHubError as e:
        state["error"] = str(e)
    return state


def clone(token: str, full_name: str, base_dir: str | Path) -> Path:
    """Clone a repository into base_dir/<name>. An existing clone of it is reused."""
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", full_name or ""):
        raise GitHubError("That isn't a repository name like owner/name.")
    base = Path(base_dir).expanduser()
    base.mkdir(parents=True, exist_ok=True)
    dest = base / full_name.split("/")[1]
    if dest.exists():
        if (dest / ".git").exists() and remote_repo(dest).lower() == full_name.lower():
            return dest
        if any(dest.iterdir()):
            dest = base / full_name.replace("/", "-")
            if dest.exists() and any(dest.iterdir()):
                if (dest / ".git").exists() and remote_repo(dest).lower() == full_name.lower():
                    return dest
                raise GitHubError(f"{dest} already exists and holds something else.")
    run_git(["clone", f"https://github.com/{full_name}.git", str(dest)], base, token, timeout=GIT_TIMEOUT)
    return dest


def pull(token: str, root: str | Path) -> str:
    return run_git(["pull", "--ff-only"], root, token, timeout=GIT_TIMEOUT) or "Already up to date."


def commit(root: str | Path, message: str, account: dict, files: list[str] | None = None) -> str:
    message = (message or "").strip()
    if not message:
        raise GitHubError("A commit needs a message saying what changed.")
    if files:
        for f in files:
            if ".." in Path(f).parts:
                raise GitHubError(f"{f} is outside the repository.")
        run_git(["add", "--", *files], root)
    else:
        run_git(["add", "-A"], root)
    staged = run_git(["diff", "--cached", "--name-only"], root)
    if not staged.strip():
        return "Nothing to commit: there are no changes."
    out = run_git(["commit", "-m", message], root, identity=identity_for(root, account))
    count = len(staged.splitlines())
    return f"Committed {count} file{'s' if count != 1 else ''}.\n{out}"


def push(token: str, root: str | Path) -> str:
    branch = current_branch(root)
    if branch == "HEAD":
        raise GitHubError("You're not on a branch (detached HEAD). Switch to or create a branch first.")
    out = run_git(["push", "-u", "origin", branch], root, token, timeout=GIT_TIMEOUT)
    return f"Pushed {branch} to GitHub.\n{out}"


def open_pr(token: str, root: str | Path, title: str, body: str = "", base: str = "", draft: bool = False) -> dict:
    repo = remote_repo(root)
    if not repo:
        raise GitHubError("This folder's repository has no GitHub remote called origin.")
    branch = current_branch(root)
    if not base:
        info, _ = request(token, "GET", f"/repos/{repo}")
        base = info.get("default_branch") or "main"
    if branch == base:
        raise GitHubError(f"You're on {base}, the branch the pull request would go into. Make a new branch first.")
    pr, _ = request(token, "POST", f"/repos/{repo}/pulls",
                    {"title": title.strip() or branch, "head": branch, "base": base, "body": body or "", "draft": bool(draft)})
    return {"number": pr.get("number"), "url": pr.get("html_url"), "base": base, "head": branch}


def list_prs(token: str, root: str | Path) -> str:
    repo = remote_repo(root)
    if not repo:
        raise GitHubError("This folder's repository has no GitHub remote called origin.")
    prs, _ = request(token, "GET", f"/repos/{repo}/pulls?state=open&per_page=30")
    if not prs:
        return f"No open pull requests in {repo}."
    return "\n".join(f"#{p['number']} {p['title']} ({p['head']['ref']} -> {p['base']['ref']}) {p['html_url']}" for p in prs)


# --------------------------------------------------------------------------- #
# The bots' tools
# --------------------------------------------------------------------------- #
def _root_for(workspace) -> Path:
    root = repo_root(workspace)
    if not root:
        raise GitHubError("The project folder isn't a git repository. Clone one from Settings > Connections > GitHub, "
                          "or run git init with the shell tool.")
    return root


def git_tool(workspace, args: dict) -> str:
    """Look: status, diff, log, branches, show."""
    action = str(args.get("action") or "status")
    root = _root_for(workspace)
    if action == "status":
        state = run_git(["status", "--short", "--branch"], root)
        repo = remote_repo(root)
        return f"Repository: {root}{f' (github.com/{repo})' if repo else ''}\n{state or 'Clean.'}"
    if action == "diff":
        extra = ["--cached"] if args.get("staged") else []
        path = str(args.get("path") or "").strip()
        out = run_git(["diff", "--stat", *extra, *(["--", path] if path else [])], root)
        full = run_git(["diff", *extra, *(["--", path] if path else [])], root)
        new = "" if args.get("staged") else run_git(["ls-files", "--others", "--exclude-standard", *(["--", path] if path else [])], root)
        new = f"New files (not in git yet):\n{new}" if new.strip() else ""
        return "\n\n".join(x for x in (out, full, new) if x.strip()) or "No changes."
    if action == "log":
        n = max(1, min(int(args.get("count") or 15), 100))
        return run_git(["log", f"-{n}", "--date=short", "--pretty=format:%h %ad %an  %s"], root) or "No commits yet."
    if action == "branches":
        return run_git(["branch", "-a", "-vv"], root)
    if action == "show":
        ref = str(args.get("ref") or "HEAD")
        if not re.fullmatch(r"[\w./~^@-]+", ref):
            raise GitHubError("That isn't a commit or branch name.")
        return run_git(["show", "--stat", "--patch", ref], root)
    raise GitHubError(f"Unknown action {action}. Use status, diff, log, branches or show.")


def git_save_tool(workspace, args: dict, account: dict, token: str) -> str:
    """Change the local repository: commit, new branch, switch branch, pull."""
    action = str(args.get("action") or "")
    root = _root_for(workspace)
    if action == "commit":
        files = args.get("files") if isinstance(args.get("files"), list) else None
        return commit(root, str(args.get("message") or ""), account, [str(f) for f in files] if files else None)
    if action in ("new_branch", "switch"):
        name = str(args.get("branch") or "").strip()
        if not re.fullmatch(r"[\w./-]+", name) or ".." in name:
            raise GitHubError("Give a branch name like fix/login-bug.")
        if action == "new_branch":
            return run_git(["switch", "-c", name], root) or f"Made and switched to {name}."
        return run_git(["switch", name], root) or f"Switched to {name}."
    if action == "pull":
        return pull(token, root)
    raise GitHubError(f"Unknown action {action}. Use commit, new_branch, switch or pull.")


def github_tool(workspace, args: dict, token: str) -> str:
    """Reach GitHub: push, open a pull request, list pull requests."""
    if not token:
        raise GitHubError("GitHub isn't connected. The user can connect it in Settings > Connections > GitHub.")
    action = str(args.get("action") or "")
    root = _root_for(workspace)
    if action == "push":
        return push(token, root)
    if action == "pull_request":
        pr = open_pr(token, root, str(args.get("title") or ""), str(args.get("body") or ""),
                     str(args.get("base") or ""), bool(args.get("draft")))
        return f"Opened pull request #{pr['number']} ({pr['head']} -> {pr['base']}): {pr['url']}"
    if action == "list_pull_requests":
        return list_prs(token, root)
    raise GitHubError(f"Unknown action {action}. Use push, pull_request or list_pull_requests.")
