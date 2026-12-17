"""Automated VoiceOver/WCAG HTML accessibility and live Web Server tests for UVR for Blind."""
from __future__ import annotations

import http.client
import json
import re
import sys
import threading
import time
import urllib.parse
import wave
from html.parser import HTMLParser
from pathlib import Path

import pytest

from uvr6.paths import AppPaths
from uvr6.web.server import UVRWebServer, parse_args

STATIC_DIR = Path(__file__).resolve().parent.parent / "uvr6" / "web" / "static"
INDEX_HTML = STATIC_DIR / "index.html"
APP_JS = STATIC_DIR / "app.js"
STYLE_CSS = STATIC_DIR / "style.css"


class _A11yParser(HTMLParser):
    """Lightweight HTML5 parser auditing landmarks, headings, labels, and popup absence."""

    def __init__(self) -> None:
        super().__init__()
        self.html_lang: str | None = None
        self.tags: list[tuple[str, dict[str, str]]] = []
        self.label_fors: set[str] = set()
        self.ids: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k: (v or "") for k, v in attrs}
        self.tags.append((tag, attr_map))
        if tag == "html":
            self.html_lang = attr_map.get("lang")
        if tag == "label" and "for" in attr_map:
            self.label_fors.add(attr_map["for"])
        if "id" in attr_map and attr_map["id"]:
            self.ids.append(attr_map["id"])


def _make_dummy_wav(path: Path, frames: int = 800) -> Path:
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(b"\x00\x00" * frames)
    return path


# ------------------------------------------------------------------ HTML / WCAG / VoiceOver tests
def test_web_backend_imports_no_pyside6_or_qt() -> None:
    import uvr6.web.picker  # noqa: F401
    import uvr6.web.server  # noqa: F401
    import uvr6.web.state  # noqa: F401
    import uvr6.web.tray_macos  # noqa: F401

    forbidden = [m for m in sys.modules if m == "PySide6" or m.startswith("PySide6.") or m == "uvr6.ui" or m.startswith("uvr6.ui.")]
    assert forbidden == [], f"Web UI must not import Qt/PySide6 modules: {forbidden}"


def test_parse_args_ignores_macos_psn_flag() -> None:
    args = parse_args(["-psn_0_123456", "--port", "17890", "--no-browser", "--no-tray"])
    assert args.port == 17890
    assert args.no_browser is True
    assert args.no_tray is True
    assert args.inputs == []


def test_index_html_wcag_and_voiceover_structure() -> None:
    html = INDEX_HTML.read_text(encoding="utf-8")
    parser = _A11yParser()
    parser.feed(html)

    # Default language is Traditional Chinese
    assert parser.html_lang == "zh-Hant"

    # Unique IDs
    assert len(parser.ids) == len(set(parser.ids)), "Duplicate HTML element IDs found"

    # Quit button and confirm bar must NOT clutter the web header (handled via macOS VO+M+M Status Bar)
    assert "btn-quit" not in parser.ids
    assert "quit-confirm-bar" not in parser.ids

    # Batch model download controls must exist
    for required_id in ("btn-dl-select-all", "btn-dl-clear-selection", "btn-dl-start-selected"):
        assert required_id in parser.ids, f"Missing batch download button #{required_id}"

    # Required semantic landmarks & skip link
    tag_names = [t for t, _ in parser.tags]
    for required in ("header", "nav", "main", "footer", "h1", "h2", "progress"):
        assert required in tag_names, f"Missing semantic <{required}> element"

    skip_links = [a for t, a in parser.tags if t == "a" and a.get("href") == "#main-content"]
    assert skip_links, "Missing skip-to-main-content link"

    # Dedicated screen-reader live regions
    live_regions = {a.get("id"): a.get("aria-live") for t, a in parser.tags if a.get("aria-live")}
    assert live_regions.get("live-polite") == "polite"
    assert live_regions.get("live-assertive") == "assertive"

    # Zero phantom dialog / tooltip attributes that confuse macOS VoiceOver
    for tag, attrs in parser.tags:
        assert "title" not in attrs, f"Avoid title tooltips on <{tag}> (breaks VoiceOver clarity)"
        assert attrs.get("role") not in ("dialog", "alertdialog", "tooltip"), f"Unexpected popup role on <{tag}>"

    # Every visible form control (<input>, <select>) must have a <label for=...> or aria-label
    for tag, attrs in parser.tags:
        if tag in ("input", "select"):
            if attrs.get("type") == "file" and "hidden" in attrs:
                continue
            ctrl_id = attrs.get("id", "")
            assert ctrl_id in parser.label_fors or attrs.get("aria-label"), (
                f"Form control <{tag} id={ctrl_id!r}> is missing an associated <label> or aria-label"
            )

    # Bilingual dictionary present in app.js
    js_text = APP_JS.read_text(encoding="utf-8")
    assert '"zh-Hant"' in js_text and '"en"' in js_text
    assert STYLE_CSS.is_file()


# ------------------------------------------------------------------ Live HTTP Server tests
@pytest.fixture()
def live_server(tmp_path: Path):
    paths = AppPaths(base_dir=tmp_path / "base", user_data_dir=tmp_path / "user", models_dir=tmp_path / "models")
    srv = UVRWebServer(paths, port=0, probe_device=False)
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    yield srv
    srv.request_shutdown()
    thread.join(timeout=5.0)


def _req(
    srv: UVRWebServer,
    method: str,
    path: str,
    *,
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
) -> tuple[int, dict[str, str], bytes]:
    conn = http.client.HTTPConnection(srv.host, srv.port, timeout=5.0)
    try:
        conn.request(method, path, body=body, headers=headers or {})
        resp = conn.getresponse()
        data = resp.read()
        hdrs = {k.lower(): v for k, v in resp.getheaders()}
        return resp.status, hdrs, data
    finally:
        conn.close()


def test_server_auth_cookie_and_state_endpoints(live_server: UVRWebServer) -> None:
    # Health is public
    status, _, raw = _req(live_server, "GET", "/api/health")
    assert status == 200
    assert json.loads(raw)["ok"] is True

    # Unauthenticated API call is blocked
    status, _, _ = _req(live_server, "GET", "/api/state")
    assert status == 403

    # Opening auth URL sets HttpOnly SameSite=Strict cookie and redirects to /
    status, hdrs, _ = _req(live_server, "GET", f"/?token={live_server.token}")
    assert status == 302
    assert hdrs.get("location") == "/"
    cookie = hdrs.get("set-cookie", "")
    assert f"uvr_token={live_server.token}" in cookie
    assert "httponly" in cookie.lower()
    assert "samesite=strict" in cookie.lower()

    # Authenticated via Cookie
    auth_hdr = {"Cookie": f"uvr_token={live_server.token}"}
    status, _, raw = _req(live_server, "GET", "/api/state", headers=auth_hdr)
    assert status == 200
    snap = json.loads(raw)
    assert "settings" in snap and "choices" in snap and "models" in snap
    assert snap["settings"]["is_screen_reader_announcements"] is True
    from uvr6.settings.schema import DEFAULT_DATA
    unknown = set(snap["settings"].keys()) - set(DEFAULT_DATA.keys())
    assert unknown == set(), f"Exposed settings keys missing from DEFAULT_DATA: {unknown}"

    # Catalog loads offline from bundled snapshot without crashing
    status, _, raw = _req(live_server, "GET", "/api/catalog?refresh=0", headers=auth_hdr)
    assert status == 200
    cat = json.loads(raw)
    assert cat["count"] > 0
    assert isinstance(cat["entries"], list)


def test_server_settings_inputs_upload_validation_and_audio_range(live_server: UVRWebServer, tmp_path: Path) -> None:
    auth_hdr = {"X-UVR-Token": live_server.token, "Content-Type": "application/json"}

    # Update settings & persist
    status, _, raw = _req(
        live_server,
        "POST",
        "/api/settings",
        headers=auth_hdr,
        body=json.dumps({
            "save_format": "FLAC",
            "is_high_contrast_outlines": True,
            "is_screen_reader_announcements": False,
        }).encode("utf-8"),
    )
    assert status == 200
    s = json.loads(raw)["settings"]
    assert s["save_format"] == "FLAC"
    assert s["is_high_contrast_outlines"] is True
    assert s["is_screen_reader_announcements"] is False

    # Reset settings
    status, _, raw = _req(live_server, "POST", "/api/settings/reset", headers=auth_hdr, body=b"{}")
    assert status == 200
    assert json.loads(raw)["settings"]["is_screen_reader_announcements"] is True

    # Upload a small WAV file
    wav_file = _make_dummy_wav(tmp_path / "sample.wav")
    wav_bytes = wav_file.read_bytes()
    status, _, raw = _req(
        live_server,
        "POST",
        "/api/upload?filename=sample.wav",
        headers={"X-UVR-Token": live_server.token, "X-Filename": "sample.wav"},
        body=wav_bytes,
    )
    assert status == 200
    uploaded_path = json.loads(raw)["path"]
    assert Path(uploaded_path).is_file()
    assert uploaded_path in json.loads(raw)["inputs"]

    # Audio streaming supports HEAD and HTTP Range (206 Partial Content)
    encoded = urllib.parse.quote(uploaded_path)
    status, hdrs, body = _req(live_server, "HEAD", f"/api/audio?path={encoded}", headers={"X-UVR-Token": live_server.token})
    assert status == 200
    assert hdrs.get("accept-ranges") == "bytes"
    assert body == b""

    status, hdrs, body = _req(
        live_server,
        "GET",
        f"/api/audio?path={encoded}",
        headers={"X-UVR-Token": live_server.token, "Range": "bytes=0-99"},
    )
    assert status == 206
    assert len(body) == 100
    assert hdrs.get("content-range", "").startswith("bytes 0-99/")

    # Path traversal / unauthorized file outside export/inputs is blocked with 403
    secret_file = tmp_path / "not_allowed.txt"
    secret_file.write_text("secret", encoding="utf-8")
    status, _, _ = _req(
        live_server,
        "GET",
        f"/api/audio?path={urllib.parse.quote(str(secret_file))}",
        headers={"X-UVR-Token": live_server.token},
    )
    assert status == 403

    # Removing and clearing inputs
    status, _, raw = _req(
        live_server,
        "POST",
        "/api/inputs",
        headers=auth_hdr,
        body=json.dumps({"action": "remove", "path": uploaded_path}).encode("utf-8"),
    )
    assert status == 200
    assert json.loads(raw)["inputs"] == []

    # Separation with no inputs returns clean 400 validation error
    status, _, raw = _req(
        live_server,
        "POST",
        "/api/separate",
        headers=auth_hdr,
        body=json.dumps({"process_method": "MDX-Net"}).encode("utf-8"),
    )
    assert status == 400
    assert json.loads(raw)["ok"] is False
    assert json.loads(raw)["error"]


def test_server_sse_event_delivery(live_server: UVRWebServer) -> None:
    conn = http.client.HTTPConnection(live_server.host, live_server.port, timeout=5.0)
    try:
        conn.request("GET", "/api/events", headers={"X-UVR-Token": live_server.token})
        resp = conn.getresponse()
        assert resp.status == 200
        assert "text/event-stream" in resp.getheader("Content-Type", "")

        # First frame is connected event
        first_chunk = b""
        while b"\n\n" not in first_chunk:
            first_chunk += resp.read(1)
        assert b"event: connected" in first_chunk

        # Publish an event from another thread and verify SSE frame arrives
        threading.Timer(0.05, lambda: live_server.state.events.publish("console", {"text": "hello-voiceover\n"})).start()
        second_chunk = b""
        deadline = time.monotonic() + 3.0
        while b"\n\n" not in second_chunk and time.monotonic() < deadline:
            second_chunk += resp.read(1)
        assert b"event: console" in second_chunk
        assert b"hello-voiceover" in second_chunk
    finally:
        conn.close()


def test_server_batch_model_download_queue(live_server: UVRWebServer, monkeypatch) -> None:
    from uvr6.web import state as state_mod

    auth_hdr = {"X-UVR-Token": live_server.token, "Content-Type": "application/json"}
    status, _, raw = _req(live_server, "GET", "/api/catalog?refresh=0", headers=auth_hdr)
    assert status == 200
    entries = json.loads(raw)["entries"]
    assert len(entries) >= 2
    keys = [entries[0]["key"], entries[1]["key"]]

    downloaded_keys: list[str] = []

    def fake_download(self, entry, *, cancel=None, progress=None, skip_existing=True):
        downloaded_keys.append(entry.key)
        return []

    monkeypatch.setattr(state_mod.ModelDownloader, "download", fake_download)

    sub = live_server.state.events.subscribe()
    try:
        status, _, raw = _req(
            live_server,
            "POST",
            "/api/download",
            headers=auth_hdr,
            body=json.dumps({"keys": keys}).encode("utf-8"),
        )
        assert status == 202
        assert json.loads(raw)["ok"] is True

        done_event = None
        deadline = time.monotonic() + 5.0
        while time.monotonic() < deadline:
            try:
                ev = sub.get(timeout=0.2)
            except Exception:
                continue
            if ev["type"] == "download_done":
                done_event = ev["data"]
                break

        assert done_event is not None, "Expected download_done event for batch queue"
        assert downloaded_keys == keys
        assert done_event["queue_total"] == 2
        assert done_event["completed_count"] == 2
        assert done_event["failed_count"] == 0
        assert done_event["completed_keys"] == keys
    finally:
        live_server.state.events.unsubscribe(sub)

