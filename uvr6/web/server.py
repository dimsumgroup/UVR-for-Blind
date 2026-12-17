"""Pure-Python local HTTP server for the UVR for Blind Accessible Web UI.

Security model:
- Binds strictly to 127.0.0.1 (never exposed to the LAN).
- Validates the Host header against localhost / 127.0.0.1.
- Protects all /api/* routes (except /api/health) with a per-session random token
  passed once via the initial browser URL (/?token=...) and stored in an HttpOnly,
  SameSite=Strict cookie (or sent in X-UVR-Token).
"""
from __future__ import annotations

import argparse
import http.cookies
import json
import logging
import mimetypes
import os
import queue
import secrets
import signal
import socket
import sys
import threading
import urllib.parse
import urllib.request
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from uvr6.paths import AppPaths, PROCESS_ALIVE, process_state
from uvr6.platform import open_path
from uvr6.version import VERSION
from uvr6.web import picker
from uvr6.web.state import AppState

log = logging.getLogger(__name__)

DEFAULT_PORT = 17860
STATE_FILENAME = "web_server.json"
MAX_JSON_BYTES = 2 * 1024 * 1024
MAX_UPLOAD_BYTES = 2 * 1024 * 1024 * 1024  # 2 GB audio upload cap


def _static_dir() -> Path:
    return Path(__file__).resolve().parent / "static"


def _allowed_host(host_header: str) -> bool:
    if not host_header:
        return True
    host = host_header.split(":", 1)[0].strip().lower()
    return host in ("127.0.0.1", "localhost", "[::1]")


def _bind_server(host: str, preferred_port: int, handler_cls) -> ThreadingHTTPServer:
    if preferred_port > 0:
        try:
            return ThreadingHTTPServer((host, preferred_port), handler_cls)
        except OSError:
            pass
    return ThreadingHTTPServer((host, 0), handler_cls)


class UVRWebServer:
    """Lifecycle wrapper around ThreadingHTTPServer + AppState."""

    def __init__(
        self,
        paths: AppPaths,
        *,
        host: str = "127.0.0.1",
        port: int = DEFAULT_PORT,
        probe_device: bool = True,
    ) -> None:
        self.paths = paths
        self.host = host
        self.token = secrets.token_urlsafe(24)
        self.state = AppState(paths, probe_device=probe_device)
        self._shutdown_requested = threading.Event()
        self.httpd = _bind_server(host, port, self._make_handler())
        self.httpd.daemon_threads = True
        self.port = int(self.httpd.server_address[1])
        self._state_file = paths.user_data_dir / STATE_FILENAME

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}"

    @property
    def auth_url(self) -> str:
        return f"{self.base_url}/?token={self.token}"

    def _write_state_file(self) -> None:
        try:
            self._state_file.write_text(
                json.dumps({"pid": os.getpid(), "port": self.port, "url": self.auth_url}, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass

    def _remove_state_file(self) -> None:
        try:
            if self._state_file.is_file():
                data = json.loads(self._state_file.read_text(encoding="utf-8"))
                if data.get("pid") == os.getpid():
                    self._state_file.unlink()
        except Exception:  # noqa: BLE001
            pass

    def request_shutdown(self) -> None:
        if self._shutdown_requested.is_set():
            return
        self._shutdown_requested.set()
        self.state.stop_job()
        self.state.stop_download()
        threading.Thread(target=self.httpd.shutdown, daemon=True).start()

    def serve_forever(self) -> None:
        self._write_state_file()
        try:
            self.httpd.serve_forever(poll_interval=0.25)
        finally:
            self._remove_state_file()
            self.httpd.server_close()

    def _make_handler(self):
        app_server = self
        static_root = _static_dir()

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, fmt: str, *args) -> None:  # noqa: A002
                log.debug("HTTP %s - " + fmt, self.address_string(), *args)

            # --- helpers ------------------------------------------------------
            def _is_authorized(self, query: dict[str, list[str]]) -> bool:
                if not _allowed_host(self.headers.get("Host", "")):
                    return False
                header_tok = (self.headers.get("X-UVR-Token") or "").strip()
                if header_tok and secrets.compare_digest(header_tok, app_server.token):
                    return True
                q_tok = (query.get("token") or [""])[0].strip()
                if q_tok and secrets.compare_digest(q_tok, app_server.token):
                    return True
                raw_cookie = self.headers.get("Cookie", "")
                if raw_cookie:
                    jar = http.cookies.SimpleCookie()
                    try:
                        jar.load(raw_cookie)
                    except http.cookies.CookieError:
                        return False
                    morsel = jar.get("uvr_token")
                    if morsel is not None and secrets.compare_digest(morsel.value, app_server.token):
                        return True
                return False

            def _send_json(self, data: Any, status: int = HTTPStatus.OK) -> None:
                raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(raw)

            def _send_bytes(self, data: bytes, content_type: str, status: int = HTTPStatus.OK,
                            extra_headers: dict[str, str] | None = None) -> None:
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                if extra_headers:
                    for k, v in extra_headers.items():
                        self.send_header(k, v)
                self.end_headers()
                self.wfile.write(data)

            def _read_json(self) -> tuple[dict[str, Any] | None, str]:
                try:
                    length = int(self.headers.get("Content-Length", "0") or "0")
                except ValueError:
                    return None, "Invalid Content-Length."
                if length <= 0:
                    return {}, ""
                if length > MAX_JSON_BYTES:
                    return None, "Request body too large."
                raw = self.rfile.read(length)
                try:
                    parsed = json.loads(raw.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    return None, "Invalid JSON body."
                if not isinstance(parsed, dict):
                    return None, "JSON body must be an object."
                return parsed, ""

            # --- HEAD ---------------------------------------------------------
            def do_HEAD(self) -> None:  # noqa: N802
                if not _allowed_host(self.headers.get("Host", "")):
                    self.send_response(HTTPStatus.FORBIDDEN)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                parsed = urllib.parse.urlsplit(self.path)
                path = parsed.path
                query = urllib.parse.parse_qs(parsed.query)
                if path == "/api/audio":
                    if not self._is_authorized(query):
                        self.send_response(HTTPStatus.FORBIDDEN)
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                        return
                    audio_path = (query.get("path") or [""])[0]
                    self._serve_audio_file(audio_path, head_only=True)
                    return
                if path == "/api/health":
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                self.send_response(HTTPStatus.OK if path == "/" else HTTPStatus.NOT_FOUND)
                self.send_header("Content-Length", "0")
                self.end_headers()

            # --- GET ----------------------------------------------------------
            def do_GET(self) -> None:  # noqa: N802
                if not _allowed_host(self.headers.get("Host", "")):
                    self._send_json({"error": "Forbidden host."}, HTTPStatus.FORBIDDEN)
                    return
                parsed = urllib.parse.urlsplit(self.path)
                path = parsed.path
                query = urllib.parse.parse_qs(parsed.query)

                if path == "/api/health":
                    self._send_json({"ok": True, "version": VERSION, "pid": os.getpid()})
                    return

                if path == "/":
                    q_tok = (query.get("token") or [""])[0].strip()
                    if q_tok and secrets.compare_digest(q_tok, app_server.token):
                        self.send_response(HTTPStatus.FOUND)
                        self.send_header("Set-Cookie", f"uvr_token={app_server.token}; HttpOnly; SameSite=Strict; Path=/")
                        self.send_header("Location", "/")
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                        return
                    index_file = static_root / "index.html"
                    if not index_file.is_file():
                        self._send_json({"error": "Frontend index.html missing."}, HTTPStatus.INTERNAL_SERVER_ERROR)
                        return
                    self._send_bytes(index_file.read_bytes(), "text/html; charset=utf-8")
                    return

                if path.startswith("/static/"):
                    rel = path[len("/static/"):].lstrip("/")
                    candidate = (static_root / rel).resolve()
                    try:
                        candidate.relative_to(static_root.resolve())
                    except ValueError:
                        self._send_json({"error": "Forbidden."}, HTTPStatus.FORBIDDEN)
                        return
                    if not candidate.is_file():
                        self._send_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)
                        return
                    ctype, _ = mimetypes.guess_type(str(candidate))
                    if ctype and (ctype.startswith("text/") or ctype == "application/javascript"):
                        ctype = f"{ctype}; charset=utf-8"
                    self._send_bytes(candidate.read_bytes(), ctype or "application/octet-stream")
                    return

                if not self._is_authorized(query):
                    self._send_json({"error": "Unauthorized. Open UVR for Blind from the launcher URL."}, HTTPStatus.FORBIDDEN)
                    return

                if path == "/api/state":
                    self._send_json(app_server.state.snapshot())
                    return

                if path == "/api/models":
                    refresh = (query.get("refresh") or ["0"])[0] in ("1", "true", "yes")
                    self._send_json(app_server.state.installed_models(refresh=refresh))
                    return

                if path == "/api/catalog":
                    refresh = (query.get("refresh") or ["0"])[0] in ("1", "true", "yes")
                    try:
                        self._send_json(app_server.state.get_catalog(refresh=refresh))
                    except Exception as exc:  # noqa: BLE001
                        self._send_json({"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)
                    return

                if path == "/api/results":
                    self._send_json({"results": app_server.state.snapshot()["results"]})
                    return

                if path == "/api/audio":
                    audio_path = (query.get("path") or [""])[0]
                    self._serve_audio_file(audio_path)
                    return

                if path == "/api/events":
                    self._serve_sse()
                    return

                self._send_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)

            # --- POST ---------------------------------------------------------
            def do_POST(self) -> None:  # noqa: N802
                if not _allowed_host(self.headers.get("Host", "")):
                    self._send_json({"error": "Forbidden host."}, HTTPStatus.FORBIDDEN)
                    return
                parsed = urllib.parse.urlsplit(self.path)
                path = parsed.path
                query = urllib.parse.parse_qs(parsed.query)

                if not self._is_authorized(query):
                    self._send_json({"error": "Unauthorized."}, HTTPStatus.FORBIDDEN)
                    return

                if path == "/api/upload":
                    self._handle_upload(query)
                    return

                body, err = self._read_json()
                if err:
                    self._send_json({"error": err}, HTTPStatus.BAD_REQUEST)
                    return
                assert body is not None

                if path == "/api/pick-files":
                    paths_picked, perr = picker.pick_audio_files()
                    if perr:
                        self._send_json({"ok": False, "error": perr, "inputs": app_server.state.snapshot()["inputs"]})
                        return
                    inputs = app_server.state.add_inputs(paths_picked) if paths_picked else app_server.state.snapshot()["inputs"]
                    self._send_json({"ok": True, "added": paths_picked, "inputs": inputs})
                    return

                if path == "/api/pick-file":
                    picked, perr = picker.pick_single_audio_file()
                    if perr:
                        self._send_json({"ok": False, "error": perr, "path": ""})
                        return
                    self._send_json({"ok": True, "path": picked})
                    return

                if path == "/api/pick-folder":
                    folder, perr = picker.pick_folder()
                    if perr:
                        self._send_json({"ok": False, "error": perr})
                        return
                    if folder:
                        folder = app_server.state.set_export_path(folder)
                    self._send_json({"ok": True, "export_path": folder or app_server.state.settings.export_path})
                    return

                if path == "/api/inputs":
                    action = str(body.get("action") or "add")
                    if action == "add":
                        raw_list = body.get("paths") or []
                        if isinstance(raw_list, str):
                            raw_list = [raw_list]
                        inputs = app_server.state.add_inputs([str(p) for p in raw_list])
                        self._send_json({"ok": True, "inputs": inputs})
                    elif action == "remove":
                        inputs = app_server.state.remove_input(str(body.get("path") or ""))
                        self._send_json({"ok": True, "inputs": inputs})
                    elif action == "clear":
                        inputs = app_server.state.clear_inputs()
                        self._send_json({"ok": True, "inputs": inputs})
                    else:
                        self._send_json({"error": f"Unknown inputs action: {action}"}, HTTPStatus.BAD_REQUEST)
                    return

                if path == "/api/open-folder":
                    kind = str(body.get("kind") or "export")
                    folder = {
                        "export": app_server.state.settings.export_path,
                        "models": str(app_server.paths.models_dir),
                        "user_data": str(app_server.paths.user_data_dir),
                    }.get(kind, str(body.get("path") or app_server.state.settings.export_path))
                    if folder and os.path.isdir(folder):
                        open_path(folder)
                        self._send_json({"ok": True, "path": folder})
                    else:
                        self._send_json({"ok": False, "error": f"Folder not found: {folder}"}, HTTPStatus.BAD_REQUEST)
                    return

                if path == "/api/settings":
                    patch = dict(body)
                    if "export_path" in patch and patch["export_path"]:
                        try:
                            app_server.state.set_export_path(str(patch.pop("export_path")))
                        except OSError as exc:
                            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
                            return
                    updated = app_server.state.update_settings(patch)
                    self._send_json({"ok": True, "updated": updated, "settings": app_server.state.snapshot()["settings"]})
                    return

                if path == "/api/settings/reset":
                    settings = app_server.state.reset_settings()
                    self._send_json({"ok": True, "settings": settings})
                    return

                if path == "/api/separate":
                    ok, msg = app_server.state.start_separation(body)
                    status = HTTPStatus.ACCEPTED if ok else HTTPStatus.BAD_REQUEST
                    self._send_json({"ok": ok, "error": msg}, status)
                    return

                if path == "/api/tools/run":
                    ok, msg = app_server.state.start_audio_tool(body)
                    status = HTTPStatus.ACCEPTED if ok else HTTPStatus.BAD_REQUEST
                    self._send_json({"ok": ok, "error": msg}, status)
                    return

                if path == "/api/stop":
                    stopped = app_server.state.stop_job()
                    self._send_json({"ok": True, "stopped": stopped})
                    return

                if path == "/api/download":
                    raw_keys = body.get("keys")
                    if isinstance(raw_keys, list):
                        ok, msg = app_server.state.start_downloads([str(k) for k in raw_keys])
                    else:
                        ok, msg = app_server.state.start_download(str(body.get("key") or ""))
                    status = HTTPStatus.ACCEPTED if ok else HTTPStatus.BAD_REQUEST
                    self._send_json({"ok": ok, "error": msg}, status)
                    return

                if path == "/api/download/stop":
                    stopped = app_server.state.stop_download()
                    self._send_json({"ok": True, "stopped": stopped})
                    return

                if path == "/api/shutdown":
                    self._send_json({"ok": True, "message": "Shutting down UVR for Blind."})
                    app_server.request_shutdown()
                    return

                self._send_json({"error": "Not found."}, HTTPStatus.NOT_FOUND)

            # --- streaming helpers --------------------------------------------
            def _handle_upload(self, query: dict[str, list[str]]) -> None:
                try:
                    length = int(self.headers.get("Content-Length", "0") or "0")
                except ValueError:
                    self._send_json({"error": "Invalid Content-Length."}, HTTPStatus.BAD_REQUEST)
                    return
                if length <= 0 or length > MAX_UPLOAD_BYTES:
                    self._send_json({"error": "Invalid upload size."}, HTTPStatus.BAD_REQUEST)
                    return
                raw_name = self.headers.get("X-Filename") or (query.get("filename") or ["audio.wav"])[0]
                filename = urllib.parse.unquote(raw_name)
                add_flag = (query.get("add") or ["1"])[0] not in ("0", "false", "no")
                data = self.rfile.read(length)
                saved = app_server.state.save_uploaded_file(filename, data, add_to_inputs=add_flag)
                self._send_json({"ok": True, "path": saved, "inputs": app_server.state.snapshot()["inputs"]})

            def _serve_audio_file(self, audio_path: str, *, head_only: bool = False) -> None:
                if not app_server.state.is_allowed_audio_path(audio_path):
                    if head_only:
                        self.send_response(HTTPStatus.FORBIDDEN)
                        self.send_header("Content-Length", "0")
                        self.end_headers()
                    else:
                        self._send_json({"error": "Audio file not permitted or not found."}, HTTPStatus.FORBIDDEN)
                    return
                real = os.path.realpath(audio_path)
                total = os.path.getsize(real)
                ctype, _ = mimetypes.guess_type(real)
                ctype = ctype or "application/octet-stream"
                range_header = (self.headers.get("Range") or "").strip()

                start, end = 0, total - 1
                status = HTTPStatus.OK
                if range_header.startswith("bytes="):
                    spec = range_header[len("bytes="):].split(",", 1)[0].strip()
                    if "-" in spec:
                        s_part, e_part = spec.split("-", 1)
                        try:
                            if s_part:
                                start = int(s_part)
                                end = int(e_part) if e_part else total - 1
                            elif e_part:
                                suffix = int(e_part)
                                start = max(0, total - suffix)
                                end = total - 1
                        except ValueError:
                            start, end = 0, total - 1
                        if start < 0 or start >= total or end < start:
                            self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                            self.send_header("Content-Range", f"bytes */{total}")
                            self.send_header("Content-Length", "0")
                            self.end_headers()
                            return
                        end = min(end, total - 1)
                        status = HTTPStatus.PARTIAL_CONTENT

                length = end - start + 1
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Length", str(length))
                if status == HTTPStatus.PARTIAL_CONTENT:
                    self.send_header("Content-Range", f"bytes {start}-{end}/{total}")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                if head_only:
                    return

                with open(real, "rb") as fh:
                    fh.seek(start)
                    remaining = length
                    while remaining > 0:
                        chunk = fh.read(min(65536, remaining))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        remaining -= len(chunk)

            def _serve_sse(self) -> None:
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "keep-alive")
                self.end_headers()

                sub = app_server.state.events.subscribe()
                try:
                    self.wfile.write(b"event: connected\ndata: {\"ok\": true}\n\n")
                    self.wfile.flush()
                    while not app_server._shutdown_requested.is_set():
                        try:
                            item = sub.get(timeout=15.0)
                            frame = f"event: {item['type']}\ndata: {json.dumps(item['data'], ensure_ascii=False)}\n\n"
                            self.wfile.write(frame.encode("utf-8"))
                            self.wfile.flush()
                        except queue.Empty:
                            self.wfile.write(b": keepalive\n\n")
                            self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError, OSError):
                    pass
                finally:
                    app_server.state.events.unsubscribe(sub)

        return Handler


def _try_reuse_running_instance(paths: AppPaths, open_browser: bool) -> bool:
    state_file = paths.user_data_dir / STATE_FILENAME
    if not state_file.is_file():
        return False
    try:
        info = json.loads(state_file.read_text(encoding="utf-8"))
        pid = int(info.get("pid", 0))
        port = int(info.get("port", 0))
        url = str(info.get("url", ""))
    except Exception:  # noqa: BLE001
        return False
    if pid <= 0 or port <= 0 or not url or process_state(pid) != PROCESS_ALIVE:
        return False
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=1.5) as resp:
            if resp.status == 200:
                if open_browser:
                    webbrowser.open(url)
                return True
    except Exception:  # noqa: BLE001
        return False
    return False


def start_server(
    paths: AppPaths,
    *,
    host: str = "127.0.0.1",
    port: int = DEFAULT_PORT,
    open_browser: bool = True,
    probe_device: bool = True,
) -> UVRWebServer:
    server = UVRWebServer(paths, host=host, port=port, probe_device=probe_device)
    if open_browser:
        threading.Timer(0.25, lambda: webbrowser.open(server.auth_url)).start()
    return server


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    # macOS LaunchServices may pass -psn_0_xxxxx when launching a .app bundle.
    filtered = [a for a in raw_argv if not a.startswith("-psn_")]
    parser = argparse.ArgumentParser(prog="uvr-for-blind", description=f"UVR for Blind Accessible Web UI ({VERSION})")
    parser.add_argument("--models-dir", help="models folder (default: ~/Library/Application Support/UVR/models in macOS app)")
    parser.add_argument("--user-data-dir", help="settings, logs and presets folder")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"local port (default: {DEFAULT_PORT}, 0 for auto)")
    parser.add_argument("--no-browser", action="store_true", help="start local server without automatically opening a browser")
    parser.add_argument("--no-tray", action="store_true", help="disable the macOS Status Bar menu extra")
    parser.add_argument("--debug", action="store_true", help="verbose logging")
    parser.add_argument("inputs", nargs="*", help="optional audio files or folders to preload")
    return parser.parse_args(filtered)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    kwargs: dict[str, Any] = {}
    if args.models_dir:
        kwargs["models_dir"] = Path(args.models_dir)
    if args.user_data_dir:
        kwargs["user_data_dir"] = Path(args.user_data_dir)
    paths = AppPaths(**kwargs)
    paths.ensure_dirs()

    handlers: list[logging.Handler] = [logging.StreamHandler()]
    try:
        handlers.append(logging.FileHandler(paths.logs_dir / "web_ui.log", encoding="utf-8"))
    except OSError:
        pass
    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=handlers,
        force=True,
    )

    if not args.inputs and _try_reuse_running_instance(paths, open_browser=not args.no_browser):
        log.info("UVR for Blind is already running; opened existing browser session.")
        return 0

    server = start_server(paths, port=args.port, open_browser=not args.no_browser)
    if args.inputs:
        server.state.add_inputs(list(args.inputs))

    def _on_signal(_signum, _frame) -> None:
        server.request_shutdown()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, _on_signal)
        except (ValueError, OSError):
            pass

    log.info("UVR for Blind Web UI listening on %s", server.base_url)
    try:
        print(f"UVR for Blind Web UI: {server.auth_url}", flush=True)
    except OSError:
        pass

    if not args.no_tray:
        from uvr6.web import tray_macos

        if tray_macos.is_available():
            log.info("Starting native macOS Status Bar menu (VO+M+M).")
            return tray_macos.run_with_macos_tray(server)

    server.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
