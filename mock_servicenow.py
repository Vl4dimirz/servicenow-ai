"""A tiny local mirror of ServiceNow's REST Table API - just enough to build and
demo the integration while the real Personal Developer Instance is on the
waitlist. sn_ai.py talks to this exactly like it would to a real instance; when a
PDI opens up, only SN_URL in .env changes. Sample incidents mimic ServiceNow's
demo data."""
import json
import re
from http.server import BaseHTTPRequestHandler, HTTPServer

INCIDENTS = [
    {"sys_id": "a1", "number": "INC0010001",
     "short_description": "Cannot connect to VPN from home",
     "description": "User reports the VPN client shows 'authentication failed' since this morning and cannot reach internal apps.",
     "category": "", "priority": "", "work_notes": ""},
    {"sys_id": "a2", "number": "INC0010002",
     "short_description": "Outlook keeps crashing on launch",
     "description": "Outlook 365 crashes right after the splash screen; started after the last Windows update.",
     "category": "", "priority": "", "work_notes": ""},
    {"sys_id": "a3", "number": "INC0010003",
     "short_description": "New laptop will not power on",
     "description": "Brand-new Dell laptop, no lights, no boot. Possibly dead on arrival.",
     "category": "", "priority": "", "work_notes": ""},
    {"sys_id": "a4", "number": "INC0010004",
     "short_description": "Reports dashboard queries timing out",
     "description": "The analytics dashboard times out for all users; a slow query on the reporting database is suspected.",
     "category": "", "priority": "", "work_notes": ""},
    {"sys_id": "a5", "number": "INC0010005",
     "short_description": "Request access to shared finance folder",
     "description": "New hire in finance needs read access to the Q3 budget folder on the shared drive.",
     "category": "", "priority": "", "work_notes": ""},
]
BY_ID = {i["sys_id"]: i for i in INCIDENTS}


class Handler(BaseHTTPRequestHandler):
    def _send(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/api/now/table/incident"):
            self._send({"result": INCIDENTS})
        else:
            self._send({"error": "not found"}, 404)

    def do_PATCH(self):
        m = re.match(r"/api/now/table/incident/([^?]+)", self.path)
        if not m or m.group(1) not in BY_ID:
            return self._send({"error": "not found"}, 404)
        n = int(self.headers.get("Content-Length", 0))
        patch = json.loads(self.rfile.read(n) or "{}")
        inc = BY_ID[m.group(1)]
        inc.update(patch)
        self._send({"result": inc})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("Mock ServiceNow Table API on http://127.0.0.1:8500")
    HTTPServer(("127.0.0.1", 8500), Handler).serve_forever()
