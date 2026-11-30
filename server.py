"""Aarogya Voice - HTTP server (Python standard library only, no secrets)."""
import datetime
import json
import os
import sqlite3
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import engine

HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DB_PATH", os.path.join(HERE, "aarogya.db"))
PORT = int(os.environ.get("PORT", "8001"))
ALL_SLOTS = ["10:00 AM", "11:30 AM", "4:00 PM", "5:00 PM"]

SESSIONS = {}
LOCK = threading.Lock()


def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    os.makedirs(os.path.dirname(os.path.abspath(DB_PATH)), exist_ok=True)
    with db() as con:
        con.execute(
            """CREATE TABLE IF NOT EXISTS appointments (
                id TEXT PRIMARY KEY, date TEXT NOT NULL, slot TEXT NOT NULL,
                name TEXT, lang TEXT, symptoms TEXT, level TEXT, created TEXT,
                UNIQUE(date, slot))"""
        )


def tomorrow():
    return (datetime.date.today() + datetime.timedelta(days=1)).isoformat()


def free_slots():
    with db() as con:
        taken = {r["slot"] for r in con.execute(
            "SELECT slot FROM appointments WHERE date=?", (tomorrow(),))}
    return [s for s in ALL_SLOTS if s not in taken]


def save_booking(b):
    try:
        with db() as con:
            con.execute(
                "INSERT INTO appointments VALUES (?,?,?,?,?,?,?,?)",
                (b["id"], tomorrow(), b["slot"], b["name"], b["lang"],
                 b["symptoms"], b["level"], datetime.datetime.now().isoformat()),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def handle_turn(body):
    sid = body.get("session_id")
    lang = body.get("lang", "en")
    text = body.get("text", "")
    with LOCK:
        if body.get("start") or sid not in SESSIONS:
            sid = uuid.uuid4().hex
            SESSIONS[sid] = engine.new_session(lang)
            s = SESSIONS[sid]
            s["lang"] = lang if lang in engine.LANGS else "en"
            return {"session_id": sid, "reply": engine.greeting(s), "lang": s["lang"],
                    "stage": s["stage"], "level": None, "booking_id": None}
        s = SESSIONS[sid]
        if lang in engine.LANGS and not text.strip():
            s["lang"] = lang
        prev_stage = s["stage"]
        reply, action = engine.step(s, text, free_slots())
        if action:
            if not save_booking(action["book"]):
                # slot taken by someone else: go back to slot choice
                fresh = free_slots()
                s["stage"] = "slot"
                s.pop("booking_id", None)
                if not fresh:
                    s["stage"] = "ended"
                    reply = engine.msg("noslots", s["lang"])
                else:
                    s["slots"] = fresh[:3]
                    reply = engine.msg("taken", s["lang"]) + " " + engine.msg(
                        "slots", s["lang"], slots=", ".join(s["slots"]))
        if len(SESSIONS) > 5000:
            SESSIONS.clear()
        return {"session_id": sid, "reply": reply, "lang": s["lang"], "stage": s["stage"],
                "level": s.get("level"), "booking_id": s.get("booking_id"),
                "prev_stage": prev_stage}


STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload, ctype="application/json"):
        data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in STATIC:
            fn, ctype = STATIC[path]
            with open(os.path.join(HERE, "static", fn), "rb") as f:
                return self._send(200, f.read(), ctype)
        if path == "/healthz":
            return self._send(200, {"ok": True})
        if path == "/api/appointments":
            # demo clinic view: no names or symptoms exposed
            with db() as con:
                rows = [dict(r) for r in con.execute(
                    "SELECT id, date, slot, level FROM appointments ORDER BY date, slot")]
            return self._send(200, {"appointments": rows})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/turn":
            return self._send(404, {"error": "not found"})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if n > 10_000:
                return self._send(413, {"error": "too large"})
            body = json.loads(self.rfile.read(n) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._send(400, {"error": "bad json"})
        self._send(200, handle_turn(body))

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    init_db()
    print(f"Aarogya Voice running on http://0.0.0.0:{PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
