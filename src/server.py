"""Lightweight zero-dependency HTTP status and worklog dashboard server."""

from __future__ import annotations

import html
import json
from dataclasses import asdict
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from src import __version__
from src.constants import DEFAULT_LOG_FILE, ROOT
from src.doctor import run_doctor
from src.duration import format_duration
from src.stats import compute_stats
from src.storage import read_entries
from src.verify_log import verify_worklog


def build_status_payload(log_file: Path = DEFAULT_LOG_FILE, cwd: Path = ROOT) -> dict[str, Any]:
    """Assemble live health, verification, stats, and recent entries."""
    report = verify_worklog(log_file)
    entries = read_entries(log_file, strict=False)
    stats = compute_stats(entries)
    checks = run_doctor(cwd=cwd, log_file=log_file)
    return {
        "service": "rh-activity-tracker",
        "version": __version__,
        "healthy": report.ok and all(c.passed for c in checks),
        "verification": {
            "ok": report.ok,
            "valid_count": report.valid_count,
            "errors": list(report.errors),
        },
        "checks": [asdict(c) for c in checks],
        "stats": asdict(stats),
        "entries": [e.to_dict() for e in reversed(entries[-25:])],
    }


def render_dashboard_html(payload: dict[str, Any]) -> str:
    """Render a standalone responsive HTML dashboard."""
    stats = payload["stats"]
    status_badge = "HEALTHY" if payload["healthy"] else "ATTENTION NEEDED"
    badge_color = "#10b981" if payload["healthy"] else "#ef4444"

    check_rows = "".join(
        f"<li><span class='pill {'ok' if c['passed'] else 'fail'}'>"
        f"{'PASS' if c['passed'] else 'FAIL'}</span> "
        f"<strong>{html.escape(c['name'])}</strong>: {html.escape(c['detail'])}</li>"
        for c in payload["checks"]
    )

    entry_rows = "".join(
        f"<tr>"
        f"<td><code>{html.escape(e['timestamp_utc'])}</code></td>"
        f"<td><span class='cat'>{html.escape(e['category'])}</span></td>"
        f"<td>{html.escape(format_duration(e.get('duration_minutes')))}</td>"
        f"<td>{html.escape(e['description'])}</td>"
        f"</tr>"
        for e in payload["entries"]
    )
    if not entry_rows:
        entry_rows = "<tr><td colspan='4'>No worklog entries recorded yet.</td></tr>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>RH Activity Tracker — Live Status</title>
  <style>
    :root {{ color-scheme: dark; }}
    body {{
      margin: 0; font-family: system-ui, -apple-system, sans-serif;
      background: #0b0f19; color: #e5e7eb; line-height: 1.5;
    }}
    .wrap {{ max-width: 960px; margin: 0 auto; padding: 32px 20px; }}
    header {{
      display: flex; flex-wrap: wrap; align-items: center;
      justify-content: space-between; gap: 12px; margin-bottom: 24px;
    }}
    h1 {{ margin: 0; font-size: 1.5rem; }}
    .status {{
      padding: 6px 14px; border-radius: 999px; font-weight: 700; font-size: 0.8rem;
      background: {badge_color}22; color: {badge_color}; border: 1px solid {badge_color}66;
    }}
    .grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px; margin-bottom: 24px;
    }}
    .card {{
      background: #111827; border: 1px solid #1f2937; border-radius: 12px; padding: 16px;
    }}
    .card .label {{ color: #9ca3af; font-size: 0.8rem; text-transform: uppercase; }}
    .card .val {{ font-size: 1.6rem; font-weight: 700; margin-top: 4px; color: #f9fafb; }}
    h2 {{ font-size: 1.05rem; margin: 24px 0 12px; color: #cbd5e1; }}
    ul.checks {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }}
    ul.checks li {{
      background: #111827; border: 1px solid #1f2937; border-radius: 10px; padding: 10px 14px;
    }}
    .pill {{
      display: inline-block; padding: 2px 8px; border-radius: 6px;
      font-size: 0.72rem; font-weight: 700; margin-right: 6px;
    }}
    .pill.ok {{ background: #065f46; color: #a7f3d0; }}
    .pill.fail {{ background: #7f1d1d; color: #fecaca; }}
    table {{
      width: 100%; border-collapse: collapse; background: #111827;
      border: 1px solid #1f2937; border-radius: 12px; overflow: hidden;
    }}
    th, td {{ text-align: left; padding: 12px 14px; border-bottom: 1px solid #1f2937; font-size: 0.9rem; }}
    th {{ background: #1f2937; color: #d1d5db; font-size: 0.78rem; text-transform: uppercase; }}
    .cat {{
      background: #1e3a8a; color: #bfdbfe; padding: 2px 8px;
      border-radius: 6px; font-size: 0.78rem; font-weight: 600;
    }}
    footer {{ margin-top: 24px; color: #6b7280; font-size: 0.82rem; }}
    a {{ color: #60a5fa; text-decoration: none; }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <h1>RH Activity Tracker <small style="color:#6b7280;font-weight:400">v{html.escape(payload['version'])}</small></h1>
        <div style="color:#9ca3af;font-size:0.88rem">Live Repository Health &amp; Worklog Analytics</div>
      </div>
      <span class="status">{status_badge}</span>
    </header>

    <section class="grid">
      <div class="card"><div class="label">Total Entries</div><div class="val">{stats['total_entries']}</div></div>
      <div class="card"><div class="label">Active Days</div><div class="val">{stats['active_days']}</div></div>
      <div class="card"><div class="label">Longest Streak</div><div class="val">{stats['longest_streak_days']}d</div></div>
      <div class="card"><div class="label">Logged Time</div><div class="val">{html.escape(format_duration(stats['total_duration_minutes']))}</div></div>
    </section>

    <h2>Diagnostic Checks</h2>
    <ul class="checks">{check_rows}</ul>

    <h2>Recent Recorded Work</h2>
    <table>
      <thead><tr><th>Timestamp (UTC)</th><th>Category</th><th>Duration</th><th>Description</th></tr></thead>
      <tbody>{entry_rows}</tbody>
    </table>

    <footer>
      JSON endpoints: <a href="api/health">/api/health</a> &middot; <a href="api/stats">/api/stats</a>
    </footer>
  </div>
</body>
</html>
"""


def create_server(
    host: str = "0.0.0.0",
    port: int = 8000,
    log_file: Path = DEFAULT_LOG_FILE,
    cwd: Path = ROOT,
) -> ThreadingHTTPServer:
    """Create a configured ThreadingHTTPServer instance."""

    class DashboardHandler(BaseHTTPRequestHandler):
        def _send(self, status: int, body: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            path = urlparse(self.path).path.rstrip("/") or "/"
            payload = build_status_payload(log_file=log_file, cwd=cwd)

            if path == "/":
                page = render_dashboard_html(payload).encode("utf-8")
                self._send(HTTPStatus.OK, page, "text/html; charset=utf-8")
                return
            if path == "/api/health":
                health = {
                    "status": "ok" if payload["healthy"] else "degraded",
                    "version": payload["version"],
                    "healthy": payload["healthy"],
                    "verification": payload["verification"],
                    "checks": payload["checks"],
                }
                self._send(
                    HTTPStatus.OK,
                    json.dumps(health, indent=2).encode("utf-8"),
                    "application/json; charset=utf-8",
                )
                return
            if path == "/api/stats":
                self._send(
                    HTTPStatus.OK,
                    json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8"),
                    "application/json; charset=utf-8",
                )
                return

            self._send(
                HTTPStatus.NOT_FOUND,
                json.dumps({"error": "Not found"}).encode("utf-8"),
                "application/json; charset=utf-8",
            )

        def log_message(self, fmt: str, *args: Any) -> None:
            return

    return ThreadingHTTPServer((host, port), DashboardHandler)


def run_server(host: str = "0.0.0.0", port: int = 8000, log_file: Path = DEFAULT_LOG_FILE) -> None:
    """Start the HTTP status dashboard until interrupted."""
    server = create_server(host=host, port=port, log_file=log_file)
    bound_host, bound_port = server.server_address[:2]
    print(f"RH Activity Tracker dashboard listening on http://{bound_host}:{bound_port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()
