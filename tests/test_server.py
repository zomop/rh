"""Unit tests for the HTTP status dashboard server."""

from __future__ import annotations

import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import urlopen

from src.git_utils import run_git
from src.models import WorkEntry
from src.server import create_server
from src.storage import append_entry


class TestServer(unittest.TestCase):
    def test_dashboard_and_json_endpoints(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            run_git("init", "-b", "main", cwd=repo)
            run_git("config", "user.name", "Tester", cwd=repo)
            run_git("config", "user.email", "tester@example.com", cwd=repo)
            run_git("remote", "add", "origin", "https://github.com/example/demo.git", cwd=repo)

            log_file = repo / "activity" / "worklog.jsonl"
            append_entry(WorkEntry.create("Implemented live status dashboard", "coding"), log_file)

            server = create_server(host="127.0.0.1", port=0, log_file=log_file, cwd=repo)
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                with urlopen(f"http://127.0.0.1:{port}/") as resp:
                    self.assertEqual(resp.status, 200)
                    html_body = resp.read().decode("utf-8")
                    self.assertIn("RH Activity Tracker", html_body)
                    self.assertIn("Implemented live status dashboard", html_body)

                with urlopen(f"http://127.0.0.1:{port}/api/health") as resp:
                    health = json.loads(resp.read().decode("utf-8"))
                    self.assertTrue(health["healthy"])

                with urlopen(f"http://127.0.0.1:{port}/api/stats") as resp:
                    stats = json.loads(resp.read().decode("utf-8"))
                    self.assertEqual(stats["stats"]["total_entries"], 1)
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
