"""
Chess Factory runner.

Receives jobs from n8n over HTTP, runs the coding agent in the background
and reports status. n8n polls GET /jobs/<issue> for the result.

Step B1: the agent is FAKE (waits 10 seconds and reports done).
"""
import os
import threading
import time

from flask import Flask, jsonify, request

PORT = 8765
TOKEN = os.environ.get("RUNNER_TOKEN", "")  # shared secret with n8n

app = Flask(__name__)
jobs = {}                 # issue number -> job info
lock = threading.Lock()   # protects `jobs` across threads


def authorized():
    """Only accept requests that carry the shared secret."""
    return TOKEN and request.headers.get("X-Runner-Token") == TOKEN


def is_busy():
    """One task at a time: is any job still running?"""
    return any(job["status"] == "running" for job in jobs.values())


def run_job(issue):
    """Runs in a background thread. FAKE agent for now."""
    time.sleep(10)
    with lock:
        jobs[issue]["status"] = "done"
        jobs[issue]["message"] = "Fake agent finished"
        jobs[issue]["finished"] = time.time()


@app.route("/health", methods=["GET"])
def health():
    return jsonify(ok=True)


@app.route("/jobs", methods=["POST"])
def start_job():
    if not authorized():
        return jsonify(error="unauthorized"), 401
    data = request.get_json(force=True)
    issue = int(data["issue"])
    with lock:
        if is_busy():
            return jsonify(error="busy"), 409
        jobs[issue] = {"issue": issue, "status": "running", "started": time.time()}
    threading.Thread(target=run_job, args=(issue,), daemon=True).start()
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
    app.run(host="127.0.0.1", port=PORT)
