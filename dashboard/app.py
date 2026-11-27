#!/usr/bin/env python3
import html
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SCORES_FILE = BASE_DIR / "logs" / "risk_scores.json"
ALERTS_FILE = BASE_DIR / "logs" / "alerts.log"
EVENTS_FILE = BASE_DIR / "logs" / "events.jsonl"

def load_json(path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default

def render_page():
    scores = load_json(SCORES_FILE, {})
    alerts = ALERTS_FILE.read_text(encoding="utf-8").splitlines()[-10:] if ALERTS_FILE.exists() else []
    events = []
    if EVENTS_FILE.exists():
        for line in EVENTS_FILE.read_text(encoding="utf-8").splitlines()[-15:]:
            if line.strip():
                events.append(json.loads(line))

    score_rows = ""
    for entity, info in sorted(scores.items(), key=lambda x: x[1]["risk_score"], reverse=True):
        badge = "#dc2626" if info["level"] == "CRITICAL" else ("#d97706" if info["level"] == "MEDIUM" else "#16a34a")
        score_rows += f"""
        <tr>
            <td><b>{html.escape(entity)}</b></td>
            <td><span style="background:{badge};color:#fff;padding:3px 8px;border-radius:4px;">{info['risk_score']}/100 ({info['level']})</span></td>
            <td>{html.escape(', '.join(info['event_types']))}</td>
            <td>{html.escape(info['action_taken'])}</td>
        </tr>"""

    alert_items = "".join(f"<li>{html.escape(a)}</li>" for a in reversed(alerts)) or "<li>No critical alerts yet.</li>"
    event_rows = "".join(
        f"<tr><td>{html.escape(e['timestamp'])}</td><td>{html.escape(e['source'])}</td><td>{html.escape(e['event_type'])}</td><td>{html.escape(e['entity'])}</td><td>{e['severity']}</td><td>{html.escape(e['details'])}</td></tr>"
        for e in reversed(events)
    )

    return f"""<!DOCTYPE html>
<html>
<head>
    <title>SecureBox Live Security Dashboard</title>
    <meta http-equiv="refresh" content="5">
    <style>
        body {{ font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; margin: 24px; }}
        h1 {{ color: #38bdf8; margin-bottom: 4px; }}
        .sub {{ color: #94a3b8; margin-bottom: 24px; }}
        .card {{ background: #1e293b; border-radius: 8px; padding: 16px; margin-bottom: 20px; }}
        table {{ width: 100%; border-collapse: collapse; }}
        th, td {{ text-align: left; padding: 10px; border-bottom: 1px solid #334155; }}
        th {{ color: #94a3b8; font-size: 13px; text-transform: uppercase; }}
    </style>
</head>
<body>
    <h1>SecureBox — Automated DevSecOps Monitor</h1>
    <div class="sub">Auto-refreshes every 5s | Linux • Network • DPDP Compliance • CI/CD</div>
    <div class="card">
        <h2>Entity Risk Scores & Automated Response</h2>
        <table><tr><th>Entity</th><th>Risk Score</th><th>Detected Behaviors</th><th>Action</th></tr>{score_rows}</table>
    </div>
    <div class="card">
        <h2>Critical Incident Alerts (Auto-Blocked)</h2>
        <ul>{alert_items}</ul>
    </div>
    <div class="card">
        <h2>Recent Telemetry Events (events.jsonl)</h2>
        <table><tr><th>Timestamp</th><th>Source</th><th>Type</th><th>Entity</th><th>Severity</th><th>Details</th></tr>{event_rows}</table>
    </div>
</body>
</html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = render_page().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass

if __name__ == "__main__":
    print("[+] SecureBox Dashboard running at http://127.0.0.1:5000 (Press Ctrl+C to stop)")
    HTTPServer(("0.0.0.0", 5000), Handler).serve_forever()
