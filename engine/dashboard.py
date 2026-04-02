"""
Dashboard — Three.js 3D 뇌 시각화 + REST API

NeuronFS dashboard.go 포팅. Python http.server 기반.

Usage: python3 -m engine.dashboard [brain_path] [--port 9090]
       brain dashboard
"""

from __future__ import annotations

import json
import os
import webbrowser
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .state_json import generate_brain_json
from .grow import grow_neuron
from .fire import fire_neuron
from .signal import signal_neuron
from .episode import log_episode, get_recent_episodes


class DashboardHandler(SimpleHTTPRequestHandler):
    """HTTP handler serving dashboard + brain API."""

    brain_root: str = ""
    dashboard_dir: str = ""

    def __init__(self, *args, brain_root: str = "", dashboard_dir: str = "", **kwargs):
        self.brain_root = brain_root
        self.dashboard_dir = dashboard_dir
        super().__init__(*args, directory=dashboard_dir, **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/brain":
            data = generate_brain_json(self.brain_root)
            self._json_response(data)

        elif parsed.path == "/api/episodes":
            qs = parse_qs(parsed.query)
            minutes = int(qs.get("minutes", ["30"])[0])
            limit = int(qs.get("limit", ["50"])[0])
            episodes = get_recent_episodes(self.brain_root, minutes=minutes)
            self._json_response(episodes[-limit:])

        elif parsed.path == "/api/health":
            self._json_response({"status": "ok", "engine": "mybrain-python"})

        else:
            super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        content_len = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_len).decode("utf-8") if content_len > 0 else "{}"

        try:
            params = json.loads(body) if body.strip() else {}
        except json.JSONDecodeError:
            params = {}

        if parsed.path == "/api/fire":
            path = params.get("path", "")
            if path:
                new_c = fire_neuron(self.brain_root, path)
                log_episode(self.brain_root, "FIRE:API", f"{path} -> {new_c}")
                self._json_response({"ok": True, "path": path, "counter": new_c})
            else:
                self._json_response({"ok": False, "error": "path required"}, 400)

        elif parsed.path == "/api/grow":
            path = params.get("path", "")
            if path:
                result = grow_neuron(self.brain_root, path)
                if result:
                    log_episode(self.brain_root, "GROW:API", path)
                self._json_response({"ok": True, "path": path, "created": result})
            else:
                self._json_response({"ok": False, "error": "path required"}, 400)

        elif parsed.path == "/api/signal":
            path = params.get("path", "")
            sig_type = params.get("type", "dopamine")
            if path:
                # Auto-grow neuron if it doesn't exist (needed for bomb on region/halt)
                from pathlib import Path as P
                neuron_dir = P(self.brain_root) / path
                if not neuron_dir.is_dir():
                    grow_neuron(self.brain_root, path)
                result = signal_neuron(self.brain_root, path, sig_type)
                if result:
                    log_episode(self.brain_root, f"SIGNAL:{sig_type}:API", path)
                self._json_response({"ok": result, "path": path, "signal": sig_type})
            else:
                self._json_response({"ok": False, "error": "path required"}, 400)

        elif parsed.path == "/api/inject":
            # 3-tier emission: fire all neurons + re-emit GENESIS
            from .scan import scan_brain
            brain = scan_brain(self.brain_root)
            fired = 0
            for region in brain.regions:
                for neuron in region.neurons:
                    if not neuron.is_dormant:
                        fire_neuron(self.brain_root, neuron.path)
                        fired += 1
            log_episode(self.brain_root, "INJECT:API", f"fired {fired} neurons")
            self._json_response({"ok": True, "fired": fired})

        elif parsed.path == "/api/evolve":
            from .scan import scan_brain
            dry_run = params.get("dry_run", True)
            brain = scan_brain(self.brain_root)
            total = sum(len(r.neurons) for r in brain.regions)
            summary = f"{total} neurons analyzed, evolve engine pending Claude API integration"
            log_episode(self.brain_root, "EVOLVE:API", f"dry_run={dry_run} neurons={total}")
            self._json_response({"ok": True, "dry_run": dry_run, "summary": summary, "executed": 0, "skipped": 0})

        elif parsed.path == "/api/sandbox":
            text = params.get("text", "")
            rules = [r.strip() for r in text.strip().split("\n") if r.strip()]
            log_episode(self.brain_root, "SANDBOX:API", f"{len(rules)} rules applied")
            self._json_response({"ok": True, "rules": rules, "count": len(rules)})

        else:
            self._json_response({"error": "not found"}, 404)

    def _json_response(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def log_message(self, format, *args):
        pass  # Suppress request logs


def start_dashboard(brain_root: str, port: int = 9090) -> None:
    """Start dashboard HTTP server."""
    brain_root = str(Path(brain_root).resolve())
    dashboard_dir = str(Path(__file__).parent.parent / "dashboard")

    handler = partial(DashboardHandler, brain_root=brain_root, dashboard_dir=dashboard_dir)
    server = HTTPServer(("127.0.0.1", port), handler)

    url = f"http://localhost:{port}"
    print(f"[DASHBOARD] mybrain dashboard on {url}")
    print(f"[DASHBOARD] Brain: {brain_root}")
    print(f"[DASHBOARD] Press Ctrl+C to stop")

    webbrowser.open(url)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[DASHBOARD] Stopped")
        server.server_close()
