"""End-to-end HTTP smoke test. Starts the server on a temp port and DB."""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PORT = "8765"


def post(body):
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/api/turn", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))


def main():
    env = dict(os.environ, PORT=PORT, DB_PATH=os.path.join(tempfile.mkdtemp(), "t.db"))
    p = subprocess.Popen([sys.executable, "server.py"], cwd=ROOT, env=env)
    try:
        for _ in range(30):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/healthz")
                break
            except Exception:
                time.sleep(0.2)
        r = post({"start": True, "lang": "en"})
        sid = r["session_id"]
        for text in ["fever for 3 days", "yes", "first", "Asha"]:
            r = post({"session_id": sid, "text": text})
            print("->", text, "|", r["reply"])
        assert r["stage"] == "done" and r["booking_id"], r
        rows = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/appointments"))["appointments"]
        assert len(rows) == 1 and rows[0]["slot"] == "10:00 AM", rows
        # same slot again must now be unavailable
        r = post({"start": True, "lang": "en"})
        sid = r["session_id"]
        r = post({"session_id": sid, "text": "cough"})
        r = post({"session_id": sid, "text": "yes"})
        assert "10:00 AM" not in r["reply"], r
        html = urllib.request.urlopen(f"http://127.0.0.1:{PORT}/").read()
        assert b"Aarogya Voice" in html
        print("SMOKE OK")
    finally:
        p.terminate()


if __name__ == "__main__":
    main()
