"""Local web application and its HTTP API."""
from __future__ import annotations

import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib import parse as urlparse

from .constants import APP, FORMATS, HTTP_TIMEOUT, MAX_WEB, VERSION, log
from .countries import COUNTRIES
from .exporters import build_file, build_meta
from .generator import generate_contacts
from .models import RequestOptions
from .themes import THEMES
from .utils import banner
from .validators import build_request, parse_count, validate_format

INDEX_HTML = (Path(__file__).with_name("static") / "index.html").read_text(
    encoding="utf-8").replace("__VER__", VERSION).encode("utf-8")


def web_meta() -> dict:
    return {
        "countries": [
            {"code": country.code, "name": country.name, "flag": country.flag,
             "cc": country.cc, "nsn_len": country.nsn_len, "mask": country.mask,
             "groups": [[key, group[0]] for key, group in country.groups.items()]}
            for country in COUNTRIES.values()],
        "themes": [{"key": key, "label": value["label"], "emoji": value["emoji"]}
                   for key, value in THEMES.items()],
        "formats": list(FORMATS),
        "max": MAX_WEB,
    }


def _options_from_payload(payload: dict) -> tuple[RequestOptions, str]:
    count = parse_count(payload.get("count", 50), MAX_WEB)
    options = build_request(
        str(payload.get("country", "ir")),
        count,
        theme=str(payload.get("theme", "real")),
        gender=str(payload.get("gender", "any")),
        operator=str(payload.get("operator", "all")),
        mode=str(payload.get("mode", "random")),
        start=payload.get("start"),
        end=payload.get("end"))
    fmt = validate_format(str(payload.get("format", "vcf")))
    return options, fmt


class WebHandler(BaseHTTPRequestHandler):
    server_version = f"{APP}/{VERSION}"
    timeout = HTTP_TIMEOUT

    def log_message(self, format, *args):
        log.debug("web: " + format, *args)

    def _send(self, code: int, body: bytes,
              ctype: str = "application/json; charset=utf-8",
              extra: dict[str, str] | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            log.debug("client disconnected before write finished")

    def _json(self, code: int, payload: dict) -> None:
        self._send(code, json.dumps(payload).encode())

    def _error(self, code: int, message: str) -> None:
        self._json(code, {"ok": False, "error": message})

    def _read_payload(self) -> tuple[dict | None, tuple[int, str] | None]:
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if length > 65536:
                return None, (413, "payload too large")
            payload = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            return None, (400, "invalid JSON")
        if not isinstance(payload, dict):
            return None, (400, "payload must be a JSON object")
        return payload, None

    def do_GET(self) -> None:
        path = urlparse.urlparse(self.path).path
        if path == "/":
            self._send(200, INDEX_HTML, "text/html; charset=utf-8")
        elif path == "/api/meta":
            self._json(200, web_meta())
        elif path == "/favicon.ico":
            self._send(204, b"", "text/plain")
        else:
            self._error(404, "not found")

    def do_POST(self) -> None:
        path = urlparse.urlparse(self.path).path
        if path not in ("/api/preview", "/api/generate"):
            return self._error(404, "not found")
        payload, error = self._read_payload()
        if error:
            return self._error(*error)
        try:
            options, fmt = _options_from_payload(payload)
            contacts = generate_contacts(options)
        except (ValueError, KeyError) as error:
            return self._error(400, str(error))
        if path == "/api/preview":
            return self._json(200, {"ok": True, "total": len(contacts),
                                    "sample": [x.line() for x in contacts[:20]]})
        meta = build_meta(contacts, {"theme": options.theme,
                                     "mode": options.mode})
        try:
            data, name, mime = build_file(contacts, meta, fmt)
        except ValueError as error:
            return self._error(400, str(error))
        self._send(200, data, mime,
                   {"Content-Disposition": f'attachment; filename="{name}"'})


def _open_browser(url: str) -> None:
    try:
        if sys.platform.startswith("win"):
            command = ["cmd", "/c", "start", "", url]
        elif sys.platform == "darwin":
            command = ["open", url]
        else:
            result = subprocess.run(
                ["xdg-open", url], check=False, timeout=5,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if result.returncode == 0:
                return
            command = ["termux-open-url", url]
        subprocess.run(command, check=False, timeout=5,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        log.debug("could not open browser for %s", url)


def run_web(host: str, port: int, open_browser: bool,
            stop: threading.Event | None = None) -> None:
    banner()
    url = f"http://{'127.0.0.1' if host == '0.0.0.0' else host}:{port}"
    print(f"Web app: {url}")
    if host == "0.0.0.0":
        print("! Listening on all interfaces - use only on a trusted network.")
    print("Press Ctrl+C to stop.")
    if open_browser:
        _open_browser(url)
    stop = stop or threading.Event()
    server = ThreadingHTTPServer((host, port), WebHandler)
    server.timeout = 0.2
    try:
        while not stop.is_set():
            server.handle_request()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        print("Server stopped.")
