"""The tiny HTTP layer: every endpoint is one function taking (account, body) and returning JSON."""
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler

from .auth import Denied, authenticate
from .config import scrub

MAX_BODY = 300_000


def make_handler(fn):
    class handler(BaseHTTPRequestHandler):
        def do_POST(self):
            self._run()

        def do_GET(self):
            self._run()

        def _send(self, status: int, data: dict) -> None:
            raw = json.dumps(data).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)

        def _run(self):
            try:
                length = int(self.headers.get("content-length") or 0)
                if length > MAX_BODY:
                    raise Denied(413, "That request is too big.")
                body = json.loads(self.rfile.read(length) or b"{}") if length else {}
                account = authenticate(self.headers.get("authorization"))
                self._send(200, fn(account, body if isinstance(body, dict) else {}))
            except Denied as d:
                self._send(d.status, {"error": d.message})
            except ValueError:
                self._send(400, {"error": "That request wasn't understood."})
            except Exception as e:  # noqa: BLE001
                print(scrub(f"{type(e).__name__}: {e}"), file=sys.stderr)  # goes to Vercel's logs, key removed
                self._send(500, {"error": "Something went wrong on Peep's cloud. Try again in a moment."})

        def log_message(self, *args):  # keep request details out of the logs
            pass

    return handler


def make_wsgi(routes: dict):
    """One WSGI app for every endpoint: routes maps a path to fn(account, body), or to None for the open health check."""

    def app(environ, start_response):
        def send(status: int, data: dict):
            raw = json.dumps(data).encode()
            start_response(f"{status} OK" if status == 200 else f"{status} Error", [
                ("Content-Type", "application/json"), ("Content-Length", str(len(raw))), ("Cache-Control", "no-store")])
            return [raw]

        path = (environ.get("PATH_INFO") or "").rstrip("/") or "/"
        if path not in routes:
            return send(404, {"error": "Not found."})
        fn = routes[path]
        if fn is None:
            return send(200, {"ok": True, "service": "peep-cloud"})
        try:
            length = int(environ.get("CONTENT_LENGTH") or 0)
            if length > MAX_BODY:
                raise Denied(413, "That request is too big.")
            body = json.loads(environ["wsgi.input"].read(length) or b"{}") if length else {}
            account = authenticate(environ.get("HTTP_AUTHORIZATION"))
            return send(200, fn(account, body if isinstance(body, dict) else {}))
        except Denied as d:
            return send(d.status, {"error": d.message})
        except ValueError:
            return send(400, {"error": "That request wasn't understood."})
        except Exception as e:  # noqa: BLE001
            print(scrub(f"{type(e).__name__}: {e}"), file=sys.stderr)
            return send(500, {"error": "Something went wrong on Peep's cloud. Try again in a moment."})

    return app
