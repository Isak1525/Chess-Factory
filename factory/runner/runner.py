"""
Chess Factory runner.

Receives jobs from n8n over HTTP, runs the coding agent (Claude Code) in the
background and reports status. n8n polls GET /jobs/<issue> for the result.

Flow for one job:
  1. Prepare branch issue-N (new from main, or continue an existing one).
  2. Run `claude -p` headless with the spec. The agent may only read/edit files
     and run pytest. It may NOT run git or gh.
  3. Read the agent's final STATUS line: DONE, QUESTION or STUCK.
  4. On DONE the runner checks the work itself (code changed, tests pass),
     then commits, pushes and opens the pull request.
  5. On QUESTION/STUCK the work so far is saved on the branch.

Only the runner holds GitHub access (via the gh CLI). The agent never pushes.
"""
import json
import os
import subprocess
import threading
import time
from pathlib import Path
from typing import List, Optional

from flask import Flask, jsonify, request

PORT = 8765
TOKEN = os.environ.get("RUNNER_TOKEN", "")      # shared secret with n8n
REPO = Path(__file__).resolve().parents[2]      # repo root (factory/runner/ -> ../../)
TIMEOUT_SECONDS = 30 * 60                       # Stuck after 30 minutes
ALLOWED_DIR = "chess/"                          # the agent's only work area
PROTECTED = ("factory/", "docs/", ".github/", "CLAUDE.md")

# What the agent may do without asking. Everything else is denied (dontAsk mode).
ALLOWED_TOOLS = [
    "Read", "Edit", "Write", "Glob", "Grep",
    "Bash(.venv/bin/pytest *)",
    "Bash(.venv/bin/python *)",
    "Bash(ls *)",
]
DISALLOWED_TOOLS = ["Bash(git *)", "Bash(gh *)", "WebFetch", "WebSearch"]

app = Flask(__name__)
jobs = {}                 # issue number -> job info
lock = threading.Lock()   # protects `jobs` across threads


# ---------------------------------------------------------------- helpers

def sh(*args: str, check: bool = True, timeout: Optional[int] = None) -> subprocess.CompletedProcess:
    """Run a command in the repo and return the result."""
    result = subprocess.run(list(args), cwd=REPO, capture_output=True, text=True, timeout=timeout)
    if check and result.returncode != 0:
        raise RuntimeError(f"{' '.join(args)} failed: {result.stderr.strip() or result.stdout.strip()}")
    return result


def update(issue: int, **fields) -> None:
    with lock:
        jobs[issue].update(fields)


def changed_files() -> List[str]:
    """Files changed in the working tree (modified, added or untracked)."""
    out = sh("git", "status", "--porcelain").stdout
    return [line[3:].strip() for line in out.splitlines() if line.strip()]


def prepare_branch(issue: int) -> str:
    """Check out issue-N: continue it if it exists, otherwise create it from main."""
    branch = f"issue-{issue}"
    if changed_files():
        raise RuntimeError("Working tree is not clean. Commit or stash your own changes first.")
    sh("git", "checkout", "main")
    sh("git", "pull", "--ff-only")
    exists = sh("git", "rev-parse", "--verify", branch, check=False).returncode == 0
    if exists:
        sh("git", "checkout", branch)
    else:
        sh("git", "checkout", "-b", branch)
    return branch


def save_wip(issue: int, note: str) -> None:
    """Save unfinished work on the branch (locally) and go back to main."""
    if changed_files():
        sh("git", "add", "-A")
        sh("git", "commit", "-m", f"WIP issue #{issue}: {note}")
    sh("git", "checkout", "main")


def build_prompt(issue: int, title: str, body: str, answer: Optional[str],
                 question: Optional[str], resumed: bool) -> str:
    if answer and not resumed:
        # The runner was restarted and lost the conversation: give full context again.
        return (
            f"Continue GitHub issue #{issue}: {title}\n\n"
            f"SPECIFICATION:\n{body}\n\n"
            f"Earlier you asked: {question or '(question not available)'}\n"
            f"The human answered: {answer}\n\n"
            "Your earlier work is already on the branch. Follow CLAUDE.md. "
            "Do NOT run git or gh; the factory commits, pushes and opens the pull request. "
            "When you are done, write the pull request description described in CLAUDE.md "
            "and end with exactly one STATUS line."
        )
    if answer:
        return (
            f"The human answered your question about issue #{issue}:\n\n{answer}\n\n"
            "Continue the work. Follow CLAUDE.md. "
            "Do NOT run git or gh; the factory commits, pushes and opens the pull request. "
            "When you are done, write the pull request description described in CLAUDE.md "
            "and end with exactly one STATUS line."
        )
    return (
        f"Implement GitHub issue #{issue}: {title}\n\n"
        f"SPECIFICATION:\n{body}\n\n"
        "Follow CLAUDE.md. You are already on the branch issue-"
        f"{issue}. Do NOT run git or gh; the factory commits, pushes and opens the pull request. "
        "When you are done, write the pull request description described in CLAUDE.md "
        "and end with exactly one STATUS line."
    )


def run_agent(prompt: str, session_id: Optional[str]) -> dict:
    """Run Claude Code headless and return its JSON result."""
    cmd = [
        "claude", "-p", prompt,
        "--output-format", "json",
        "--permission-mode", "dontAsk",
        "--allowedTools", *ALLOWED_TOOLS,
        "--disallowedTools", *DISALLOWED_TOOLS,
    ]
    if session_id:
        cmd += ["--resume", session_id]   # continue the same conversation after an answer
    result = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=TIMEOUT_SECONDS)
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"Agent output was not JSON: {result.stderr.strip() or result.stdout[:300]}")


def parse_status(text: str):
    """Find the last STATUS line. Returns (kind, detail, text_without_status)."""
    lines = text.strip().splitlines()
    for i in range(len(lines) - 1, -1, -1):
        line = lines[i].strip().strip("`")
        if line.startswith("STATUS:"):
            rest = line[len("STATUS:"):].strip()
            description = "\n".join(lines[:i]).strip()
            if rest.startswith("DONE"):
                return "done", "", description
            if rest.startswith("QUESTION"):
                return "question", rest[len("QUESTION"):].lstrip(": ").strip(), description
            if rest.startswith("STUCK"):
                return "stuck", rest[len("STUCK"):].lstrip(": ").strip(), description
    return "stuck", "The agent did not end with a STATUS line.", text


def run_tests() -> subprocess.CompletedProcess:
    return sh(".venv/bin/pytest", "chess/tests", "-q", check=False, timeout=300)


def open_pull_request(issue: int, title: str, description: str, tests: str, flagged: List[str]) -> str:
    branch = f"issue-{issue}"
    if changed_files():
        sh("git", "add", "-A")
        sh("git", "commit", "-m", f"Issue #{issue}: {title}")
    sh("git", "push", "-u", "origin", branch)
    warning = ""
    if flagged:
        warning = ("\n\n> ⚠️ **Flagged:** the agent changed protected files: "
                   + ", ".join(f"`{f}`" for f in flagged))
    body = (f"{description}\n\n### Test results (run by the factory)\n```\n{tests}\n```"
            f"{warning}\n\nCloses #{issue}")
    pr = sh("gh", "pr", "create", "--base", "main", "--head", branch,
            "--title", f"Issue #{issue}: {title}", "--body", body)
    sh("git", "checkout", "main")
    return pr.stdout.strip().splitlines()[-1]


# ---------------------------------------------------------------- the job

def run_job(issue: int, title: str, body: str, answer: Optional[str], question: Optional[str],
            session_id: Optional[str]) -> None:
    """Runs in a background thread."""
    try:
        prepare_branch(issue)
        result = run_agent(build_prompt(issue, title, body, answer, question, bool(session_id)), session_id)
        update(issue, session_id=result.get("session_id"))

        if result.get("is_error"):
            save_wip(issue, "agent error")
            update(issue, status="stuck", reason=f"Agent error: {result.get('result', '')[:300]}")
            return

        kind, detail, description = parse_status(result.get("result", ""))

        if kind == "question":
            save_wip(issue, "waiting for answer")
            update(issue, status="question", question=detail)
            return
        if kind == "stuck":
            save_wip(issue, "stuck")
            update(issue, status="stuck", reason=detail)
            return

        # DONE: the runner checks the agent's work itself.
        files = changed_files()
        has_commits = sh("git", "rev-list", "--count", "main..HEAD").stdout.strip() != "0"
        if not files and not has_commits:
            sh("git", "checkout", "main")
            update(issue, status="stuck", reason="The agent said DONE but changed no files.")
            return
        flagged = [f for f in files if f.startswith(PROTECTED)]
        tests = run_tests()
        test_output = (tests.stdout + tests.stderr).strip()[-2000:]
        if tests.returncode != 0:
            save_wip(issue, "tests failing")
            update(issue, status="stuck", reason="Tests failed:\n" + test_output[-800:])
            return

        pr_url = open_pull_request(issue, title, description, test_output, flagged)
        update(issue, status="done", pr_url=pr_url, flagged=flagged,
               message=f"Tests passed. Changed files: {', '.join(files) or '(committed earlier)'}")

    except subprocess.TimeoutExpired:
        save_wip_safely(issue, "timeout")
        update(issue, status="stuck", reason="The agent ran for more than 30 minutes.")
    except Exception as exc:  # any other failure must end in Stuck, never silently
        save_wip_safely(issue, "runner error")
        update(issue, status="stuck", reason=f"Runner error: {exc}")
    finally:
        update(issue, finished=time.time())


def save_wip_safely(issue: int, note: str) -> None:
    try:
        save_wip(issue, note)
    except Exception:
        pass


# ---------------------------------------------------------------- HTTP API

def authorized() -> bool:
    """Only accept requests that carry the shared secret."""
    return bool(TOKEN) and request.headers.get("X-Runner-Token") == TOKEN


def is_busy() -> bool:
    """One task at a time: is any job still running?"""
    return any(job["status"] == "running" for job in jobs.values())


@app.route("/health", methods=["GET"])
def health():
    return jsonify(ok=True, busy=is_busy())


@app.route("/jobs", methods=["POST"])
def start_job():
    if not authorized():
        return jsonify(error="unauthorized"), 401
    data = request.get_json(force=True)
    issue = int(data["issue"])
    answer = data.get("answer") or None
    question = data.get("question") or None
    with lock:
        if is_busy():
            return jsonify(error="busy"), 409
        previous = jobs.get(issue, {})
        session_id = previous.get("session_id") if answer else None
        jobs[issue] = {"issue": issue, "status": "running", "started": time.time(),
                       "session_id": session_id}
    threading.Thread(
        target=run_job,
        args=(issue, data.get("title", ""), data.get("body", ""), answer, question, session_id),
        daemon=True,
    ).start()
    # Answer immediately; the work continues in the background.
    return jsonify(issue=issue, status="started"), 202


@app.route("/jobs/<int:issue>", methods=["GET"])
def get_job(issue):
    if not authorized():
        return jsonify(error="unauthorized"), 401
    job = jobs.get(issue)
    if job is None:
        return jsonify(error="not found"), 404
    return jsonify(job)


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("Set RUNNER_TOKEN before starting the runner.")
    print(f"Runner working in {REPO}")
    app.run(host="127.0.0.1", port=PORT)
