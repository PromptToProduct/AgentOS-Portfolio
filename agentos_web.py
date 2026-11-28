"""Serve the local AgentOS browser demo."""
from contextlib import closing
from hmac import compare_digest
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from secrets import token_hex
import sqlite3
from urllib.parse import parse_qs, urlencode, urlsplit
from uuid import uuid4

import agentos

HOST = "127.0.0.1"
BIND_HOST = os.environ.get("AGENTOS_BIND_HOST", HOST)
PORT = 8765
TOKEN = token_hex(32)
STYLE = """
* { box-sizing:border-box }
body { margin:0; background:#eef2f4; color:#142830; font:16px/1.55 system-ui,sans-serif }
main { max-width:920px; margin:auto; padding:40px 20px }
header { margin-bottom:24px; border-bottom:2px solid #17695e; padding-bottom:12px }
h1,h2,h3,p { margin:0 0 12px }
.grid { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:18px }
section { background:white; border:1px solid #cad5da; border-radius:12px; padding:22px }
label { display:block; font-weight:600; margin:12px 0 4px }
input,textarea,select { width:100%; font:inherit; padding:8px; border:1px solid #748a93; border-radius:6px; color:inherit }
textarea { min-height:100px; resize:vertical }
button { background:#17695e; color:white; border:0; border-radius:6px; font:inherit; font-weight:650; padding:8px 14px; margin:12px 0; cursor:pointer }
:focus-visible { outline:3px solid #2356b4; outline-offset:2px }
.ticket { white-space:pre-wrap; overflow-wrap:anywhere }
.error { background:#ffe9e4; border-radius:6px; padding:10px }
.muted { color:#45616d }
@media (max-width:700px) { .grid { grid-template-columns:1fr } }
"""


def hidden(name, value):
    return f'<input type="hidden" name="{name}" value="{escape(value, quote=True)}">'


def action_form(action, run_id, content):
    return (f'<form method="post">{hidden("token", TOKEN)}'
            f'{hidden("action", action)}{hidden("id", run_id)}{content}</form>')


def menu(name, choices, selected):
    options = "".join(
        f'<option{" selected" if value == selected else ""}>{value}</option>'
        for value in choices
    )
    return f'<label for="{name}">{name.title()}</label><select id="{name}" name="{name}">{options}</select>'


def recommendation(title, stored):
    value = json.loads(stored)
    return (f'<h3>{title}</h3><p>{escape(value["category"])} · '
            f'{escape(value["priority"])} priority</p>'
            f'<p class="ticket">{escape(value["rationale"])}</p>')


def run_details(row):
    if row is None:
        return '<p class="muted">Submit a ticket or open a saved run.</p>'
    run_id = row["id"]
    details = f'<h3>{escape(run_id)}</h3><p class="ticket">{escape(row["ticket"])}</p>'
    if row["error"]:
        return (details + f'<p class="error" role="alert">{escape(row["error"])}</p>'
                + action_form("retry", run_id, '<button>Retry recommendation</button>'))
    details += recommendation("Draft recommendation", row["draft"])
    if row["decision"]:
        return details + recommendation("Saved decision", row["decision"])
    value = json.loads(row["draft"])
    return (details + action_form("accept", run_id, '<button>Accept draft</button>')
            + action_form("correct", run_id,
                menu("category", agentos.CATEGORIES, value["category"])
                + menu("priority", agentos.PRIORITIES, value["priority"])
                + '<label for="rationale">Rationale</label>'
                + f'<textarea id="rationale" name="rationale" required maxlength="500">{escape(value["rationale"])}</textarea>'
                + '<button>Save correction</button>'))


def page(row=None, error=""):
    alert = f'<p class="error" role="alert">{escape(error)}</p>' if error else ""
    new_form = action_form("submit", uuid4().hex,
        '<label for="ticket">Synthetic ticket</label>'
        '<textarea id="ticket" name="ticket" required maxlength="2000"></textarea>'
        '<p class="muted">Ollama may take up to two minutes to respond.</p>'
        '<button>Get recommendation</button>')
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>AgentOS | Help-desk triage</title><style>{STYLE}</style>
<main><header><h1>AgentOS</h1><p>Help-desk triage</p></header>{alert}
<div class="grid"><section><h2>New ticket</h2>{new_form}
<form method="get"><label for="run-id">Open saved run</label>
<input id="run-id" name="id" required maxlength="64" placeholder="smoke-1">
<button>Open run</button></form></section>
<section><h2>Run review</h2>{run_details(row)}</section></div></main></html>"""


def lookup(db, run_id):
    return db.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()


class DemoHandler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def send_page(self, status, row=None, error=""):
        body = page(row, error).encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)

    def handle_demo(self, post):
        expected_host = f"{HOST}:{self.server.server_port}"
        if self.headers.get("Host") != expected_host:
            self.send_error(403)
            return
        path = urlsplit(self.path)
        if path.path != "/":
            self.send_error(404)
            return
        try:
            with closing(sqlite3.connect(agentos.DATABASE, timeout=agentos.DATABASE_TIMEOUT_SECONDS)) as db, db:
                db.row_factory = sqlite3.Row
                db.execute(agentos.SCHEMA)
                if post:
                    run_id = self.apply_form(db)
                else:
                    run_id = parse_qs(path.query).get("id", [""])[0]
                row = lookup(db, run_id) if run_id else None
                if run_id and row is None:
                    raise ValueError("Run ID not found")
            if post:
                self.send_response(303)
                self.send_header("Location", "/?" + urlencode({"id": run_id}))
                self.send_header("Content-Length", "0")
                self.end_headers()
            else:
                self.send_page(200, row)
        except PermissionError:
            self.send_error(403)
        except ValueError as error:
            self.send_page(400, error=str(error))
        except sqlite3.Error:
            self.send_page(503, error="The local database is unavailable. Try again shortly.")

    def apply_form(self, db):
        length = int(self.headers.get("Content-Length", "0"))
        if self.headers.get_content_type() != "application/x-www-form-urlencoded" or not 1 <= length <= 30000:
            raise ValueError("Invalid form submission")
        fields = parse_qs(self.rfile.read(length).decode(), max_num_fields=8)
        token = fields.get("token", [""])[0]
        if not token.isascii() or not compare_digest(token, TOKEN):
            raise PermissionError

        def get(field):
            return fields.get(field, [""])[0]

        run_id = agentos.validate_run_id(get("id"))
        action = get("action")
        if action == "submit":
            agentos.submit(db, run_id, get("ticket"), retry=False)
        elif action == "retry":
            existing = lookup(db, run_id)
            if not existing:
                raise ValueError("Run ID not found")
            agentos.submit(db, run_id, existing["ticket"], retry=True)
        elif action == "accept":
            agentos.review(db, run_id, None)
        elif action == "correct":
            correction = agentos.validate(get("category"), get("priority"), get("rationale"))
            agentos.review(db, run_id, correction)
        else:
            raise ValueError("Unknown action")
        return run_id

    def do_GET(self):
        self.handle_demo(post=False)

    def do_POST(self):
        self.connection.settimeout(10)
        self.handle_demo(post=True)


if __name__ == "__main__":
    with ThreadingHTTPServer((BIND_HOST, PORT), DemoHandler) as server:
        print(f"Open http://{HOST}:{PORT} in your browser. Press Ctrl+C to stop.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
