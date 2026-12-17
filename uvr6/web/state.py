"""Thread-safe application state, SSE event bus, and background workers for the Web UI."""
from __future__ import annotations

import logging
import os
import queue
import sys
import threading
import time
from collections import deque
from pathlib import Path
from typing import Any

from uvr6 import constants as c
from uvr6.inference.context import EnsembleSelection
from uvr6.inference.job import INPUT_EXT, SeparationJob, expand_input_paths, validate_job
from uvr6.inference.model_cache import ModelCache
from uvr6.inference.outputs import ResultBundle
from uvr6.inference.progress import CancelToken, ProgressReporter
from uvr6.models.catalog import (
    BundledCatalogSource,
    CachedCatalogSource,
    Catalog,
    bundled_catalog_file,
    catalog_cache_file,
    default_catalog_sources,
    load_catalog,
)
from uvr6.models.download import DownloadCancelled, DownloadError, DownloadProgress, ModelDownloader
from uvr6.models.metadata import MetadataTables
from uvr6.models.registry import ModelRegistry
from uvr6.paths import AppPaths
from uvr6.settings import Settings, SettingsStore
from uvr6.settings.schema import DEFAULT_DATA
from uvr6.tools import ALL_AUDIO_TOOLS, DUAL_TOOLS

log = logging.getLogger(__name__)

SEPARATION_METHODS = (
    c.MDX_ARCH_TYPE,
    c.VR_ARCH_PM,
    c.DEMUCS_ARCH_TYPE,
    c.ENSEMBLE_MODE,
)

MODEL_ARCH_GROUPS = (
    c.MDX_ARCH_TYPE,
    c.VR_ARCH_TYPE,
    c.DEMUCS_ARCH_TYPE,
    c.APOLLO_TYPE,
    c.MEDLEYVOX_TYPE,
    c.UNIVERSR_TYPE,
    c.HISTORICAL_DENOISER_TYPE,
    c.AUDIOSR_TYPE,
    c.MIDI_TYPE,
)


class EventBus:
    """Thread-safe pub-sub queue hub feeding Server-Sent Events (SSE) clients."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._subscribers: set[queue.Queue] = set()

    def subscribe(self) -> queue.Queue:
        q: queue.Queue = queue.Queue(maxsize=256)
        with self._lock:
            self._subscribers.add(q)
        return q

    def unsubscribe(self, q: queue.Queue) -> None:
        with self._lock:
            self._subscribers.discard(q)

    def publish(self, event_type: str, data: dict[str, Any]) -> None:
        payload = {"type": event_type, "data": data, "ts": time.time()}
        with self._lock:
            subs = list(self._subscribers)
        for q in subs:
            try:
                q.put_nowait(payload)
            except queue.Full:
                try:
                    q.get_nowait()
                    q.put_nowait(payload)
                except queue.Empty:
                    pass


class WebProgressReporter(ProgressReporter):
    """ProgressReporter bridge pushing console lines, progress, and milestones to SSE."""

    def __init__(self, state: "AppState") -> None:
        super().__init__()
        self._state = state
        self._announced_milestones: set[int] = set()

    def on_console(self, text: str) -> None:
        self._state.append_console(text)

    def on_progress(self, value: float) -> None:
        pct = max(0.0, min(100.0, float(value)))
        milestone = None
        for mark in (25, 50, 75):
            if pct >= mark and mark not in self._announced_milestones:
                self._announced_milestones.add(mark)
                milestone = mark
        self._state.update_job_progress(pct, milestone=milestone)


def _serialize_bundle(bundle: ResultBundle, written_files: list[str], job_label: str) -> dict[str, Any]:
    existing = bundle.existing()
    if not existing.outputs and written_files:
        existing = ResultBundle.from_files([f for f in written_files if os.path.isfile(f)])
    tracks = []
    for source in existing.sources():
        stems = []
        for item in existing.for_source(source):
            if not os.path.isfile(item.path):
                continue
            try:
                size = os.path.getsize(item.path)
            except OSError:
                size = 0
            stems.append({
                "stem": item.stem or Path(item.path).stem,
                "path": os.path.abspath(item.path),
                "filename": os.path.basename(item.path),
                "size": size,
                "group": item.group,
                "model_name": item.model_name,
                "detail": item.detail,
            })
        if stems:
            tracks.append({
                "source_name": os.path.basename(source) if source else job_label,
                "source_path": os.path.abspath(source) if source and os.path.exists(source) else "",
                "stems": stems,
            })
    return {
        "id": f"res-{int(time.time() * 1000)}",
        "label": job_label,
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "tracks": tracks,
        "written_count": len(written_files),
    }


class AppState:
    """Central coordinator backing all HTTP routes of UVR for Blind."""

    def __init__(self, paths: AppPaths, *, probe_device: bool = True) -> None:
        self.paths = paths
        self.paths.ensure_dirs()
        try:
            from uvr6.packs import loader as packs

            packs.set_packs_dir(paths.packs_dir)
        except Exception:  # noqa: BLE001
            pass
        self.settings_store = SettingsStore(paths)
        self.settings: Settings = self.settings_store.load()
        if not self.settings.export_path:
            self.settings.export_path = str(paths.default_export_dir)
        try:
            Path(self.settings.export_path).mkdir(parents=True, exist_ok=True)
        except OSError:
            pass

        self.registry = ModelRegistry(paths)
        self.metadata = MetadataTables(paths)
        self.model_cache = ModelCache()
        self.events = EventBus()

        self._lock = threading.RLock()
        self._input_paths: list[str] = []
        self._console_lines: deque[str] = deque(maxlen=600)
        self._results: list[dict[str, Any]] = []
        self._allowed_audio_paths: set[str] = set()
        self._catalog: Catalog | None = None
        self._catalog_lock = threading.Lock()

        self._job_thread: threading.Thread | None = None
        self._job_reporter: WebProgressReporter | None = None
        self._job_status: dict[str, Any] = {
            "running": False,
            "kind": "",
            "progress": 0.0,
            "message": "",
            "error": "",
            "elapsed": 0.0,
        }

        self._dl_thread: threading.Thread | None = None
        self._dl_cancel: CancelToken | None = None
        self._dl_status: dict[str, Any] = {
            "running": False,
            "entry_key": "",
            "name": "",
            "file_name": "",
            "percent": 0.0,
            "speed_bps": 0.0,
            "eta_seconds": None,
            "error": "",
            "queue_index": 0,
            "queue_total": 0,
            "completed_keys": [],
            "failed_items": [],
        }

        self._device_info: dict[str, Any] = {
            "ready": False,
            "backend": "detecting",
            "label": "Detecting...",
            "has_gpu": False,
        }
        if probe_device:
            threading.Thread(target=self._probe_device_worker, daemon=True, name="uvr-device-probe").start()

    # --- device probe ---------------------------------------------------------
    def _probe_device_worker(self) -> None:
        try:
            from uvr6.inference import device as dev_mod

            choice = dev_mod.select_device(True, getattr(self.settings, "device_set", c.DEFAULT), False)
            has_gpu = choice.backend != "cpu"
            label = dev_mod.backend_label(choice.backend)
            info = {
                "ready": True,
                "backend": choice.backend,
                "device": str(choice.device),
                "label": label,
                "has_gpu": has_gpu,
            }
        except Exception as exc:  # noqa: BLE001
            log.debug("device probe failed: %s", exc)
            info = {"ready": True, "backend": "cpu", "device": "cpu", "label": "CPU", "has_gpu": False}
        with self._lock:
            self._device_info = info
        self.events.publish("device", info)

    # --- console & job progress ----------------------------------------------
    def append_console(self, text: str) -> None:
        if not text:
            return
        with self._lock:
            self._console_lines.append(text)
        self.events.publish("console", {"text": text})

    def update_job_progress(self, pct: float, *, milestone: int | None = None) -> None:
        with self._lock:
            self._job_status["progress"] = round(pct, 1)
            payload = dict(self._job_status)
        if milestone is not None:
            payload["milestone"] = milestone
        self.events.publish("job_progress", payload)

    # --- inputs & paths -------------------------------------------------------
    def add_inputs(self, raw_paths: list[str]) -> list[str]:
        expanded = expand_input_paths(raw_paths)
        with self._lock:
            existing_keys = {os.path.normcase(os.path.normpath(p)) for p in self._input_paths}
            for p in expanded:
                ap = os.path.abspath(p)
                key = os.path.normcase(os.path.normpath(ap))
                if key not in existing_keys:
                    existing_keys.add(key)
                    self._input_paths.append(ap)
                    self._allowed_audio_paths.add(os.path.realpath(ap))
            result = list(self._input_paths)
        self.events.publish("inputs", {"inputs": result})
        return result

    def remove_input(self, path: str) -> list[str]:
        target = os.path.normcase(os.path.normpath(path))
        with self._lock:
            self._input_paths = [p for p in self._input_paths if os.path.normcase(os.path.normpath(p)) != target]
            result = list(self._input_paths)
        self.events.publish("inputs", {"inputs": result})
        return result

    def clear_inputs(self) -> list[str]:
        with self._lock:
            self._input_paths = []
        self.events.publish("inputs", {"inputs": []})
        return []

    def save_uploaded_file(self, filename: str, data: bytes, *, add_to_inputs: bool = True) -> str:
        safe_name = Path(filename or "audio.wav").name
        safe_name = "".join(ch if ch not in '/\\:*?"<>|\x00' else "_" for ch in safe_name).strip(" .") or "audio.wav"
        uploads_dir = self.paths.temp_dir / "web_uploads"
        uploads_dir.mkdir(parents=True, exist_ok=True)
        dest = uploads_dir / safe_name
        if dest.exists():
            stem, suffix = dest.stem, dest.suffix
            dest = uploads_dir / f"{stem}_{int(time.time())}{suffix}"
        dest.write_bytes(data)
        with self._lock:
            self._allowed_audio_paths.add(os.path.realpath(str(dest)))
        if add_to_inputs:
            self.add_inputs([str(dest)])
        return str(dest)

    def set_export_path(self, folder: str) -> str:
        folder = os.path.abspath(os.path.expanduser(folder.strip()))
        Path(folder).mkdir(parents=True, exist_ok=True)
        with self._lock:
            self.settings.export_path = folder
            self.settings_store.save(self.settings)
        self.events.publish("settings", {"export_path": folder})
        return folder

    # --- settings -------------------------------------------------------------
    def update_settings(self, patch: dict[str, Any]) -> dict[str, Any]:
        updated: dict[str, Any] = {}
        with self._lock:
            for key, value in patch.items():
                if key not in DEFAULT_DATA:
                    continue
                default = DEFAULT_DATA[key]
                if isinstance(default, bool):
                    value = bool(value)
                elif isinstance(default, int) and not isinstance(default, bool):
                    try:
                        value = int(value)
                    except (TypeError, ValueError):
                        continue
                elif isinstance(default, float):
                    try:
                        value = float(value)
                    except (TypeError, ValueError):
                        continue
                elif isinstance(default, str):
                    value = str(value)
                self.settings[key] = value
                updated[key] = value
            self.settings_store.save(self.settings)
        if updated:
            self.events.publish("settings", updated)
        return updated

    def reset_settings(self) -> dict[str, Any]:
        with self._lock:
            keep_export = self.settings.export_path
            self.settings = Settings()
            if keep_export:
                self.settings.export_path = keep_export
            self.settings_store.save(self.settings)
            data = self._exposed_settings()
        self.events.publish("settings", data)
        return data

    def _exposed_settings(self) -> dict[str, Any]:
        s = self.settings
        return {
            "chosen_process_method": s.chosen_process_method,
            "mdx_net_model": s.mdx_net_model,
            "vr_model": s.vr_model,
            "demucs_model": s.demucs_model,
            "export_path": s.export_path,
            "save_format": s.save_format,
            "wav_type_set": s.wav_type_set,
            "mp3_bit_set": s.mp3_bit_set,
            "is_gpu_conversion": bool(s.is_gpu_conversion),
            "is_save_to_input_path": bool(s.is_save_to_input_path),
            "is_normalization": bool(s.is_normalization),
            "is_testing_audio": bool(s.is_testing_audio),
            "model_sample_mode": bool(s.model_sample_mode),
            "model_sample_mode_duration": int(s.model_sample_mode_duration),
            "is_tta": bool(s.is_tta),
            "is_primary_stem_only": bool(s.is_primary_stem_only),
            "is_secondary_stem_only": bool(s.is_secondary_stem_only),
            "mdx_segment_size": str(s.mdx_segment_size),
            "overlap_mdx": str(s.overlap_mdx),
            "overlap_mdx23": str(s.overlap_mdx23),
            "batch_size": str(s.batch_size),
            "window_size": str(s.window_size),
            "aggression_setting": str(s.aggression_setting),
            "segment": str(s.segment),
            "overlap": str(s.overlap),
            "shifts": str(s.shifts),
            "demucs_stems": str(s.demucs_stems),
            "is_screen_reader_announcements": bool(s.is_screen_reader_announcements),
            "is_high_contrast_outlines": bool(s.is_high_contrast_outlines),
            "is_reduce_motion": bool(s.is_reduce_motion),
            "time_stretch_rate": str(s.time_stretch_rate),
            "semitone_shift": str(s.semitone_shift),
            "apollo_model": str(s.apollo_model),
            "medleyvox_model": str(s.medleyvox_model),
            "universr_model": str(s.universr_model),
            "audiosr_model": str(s.audiosr_model),
            "historical_denoiser_model": str(s.historical_denoiser_model),
            "midi_model": str(s.midi_model),
            "choose_algorithm": str(s.choose_algorithm),
        }

    # --- models & catalog -----------------------------------------------------
    def installed_models(self, refresh: bool = False) -> dict[str, Any]:
        if refresh:
            self.registry.refresh()
        by_arch: dict[str, list[str]] = {}
        for arch in MODEL_ARCH_GROUPS:
            by_arch[arch] = self.registry.display_names(arch)
        return {
            "by_arch": by_arch,
            "ensemble_tags": self.registry.ensemble_tags(),
        }

    def get_catalog(self, refresh: bool = False) -> dict[str, Any]:
        with self._catalog_lock:
            if self._catalog is None or refresh:
                if refresh:
                    sources = default_catalog_sources(self.paths)
                    cat, _src = load_catalog(self.paths, sources=sources, prefer_cache_seconds=0)
                else:
                    sources = [
                        CachedCatalogSource(catalog_cache_file(self.paths)),
                        BundledCatalogSource(bundled_catalog_file(self.paths)),
                    ]
                    cat, _src = load_catalog(self.paths, sources=sources, prefer_cache_seconds=3600)
                self._catalog = cat
            cat = self._catalog

        entries = []
        for entry in cat.entries:
            entries.append({
                "key": entry.key,
                "name": entry.name,
                "arch": entry.arch,
                "family": entry.family,
                "model_type": entry.model_type,
                "network": entry.network_name or entry.family,
                "repository": entry.repository,
                "installed": entry.is_installed(self.paths),
                "file_count": len(entry.files),
            })
        return {
            "source": cat.source,
            "count": len(entries),
            "archs": cat.archs(),
            "entries": entries,
        }

    def start_download(self, entry_key: str) -> tuple[bool, str]:
        return self.start_downloads([entry_key] if entry_key else [])

    def start_downloads(self, entry_keys: list[str]) -> tuple[bool, str]:
        with self._lock:
            if self._dl_status["running"]:
                return False, "A model download is already in progress."
        if self._catalog is None:
            self.get_catalog(refresh=False)
        if self._catalog is None:
            return False, "Model catalog could not be loaded."

        entries = []
        seen: set[str] = set()
        for raw_key in entry_keys:
            key = str(raw_key or "").strip()
            if not key or key in seen:
                continue
            seen.add(key)
            entry = self._catalog.find(key)
            if entry is not None:
                entries.append(entry)

        if not entries:
            return False, "No valid catalog models were selected."

        cancel = CancelToken()
        first = entries[0]
        total = len(entries)
        with self._lock:
            self._dl_cancel = cancel
            self._dl_status = {
                "running": True,
                "entry_key": first.key,
                "name": first.name,
                "file_name": "",
                "percent": 0.0,
                "speed_bps": 0.0,
                "eta_seconds": None,
                "error": "",
                "queue_index": 1,
                "queue_total": total,
                "completed_keys": [],
                "failed_items": [],
            }
            start_payload = dict(self._dl_status)
        self.events.publish("download_start", start_payload)

        def worker() -> None:
            downloader = ModelDownloader()
            completed_keys: list[str] = []
            failed_items: list[dict[str, str]] = []

            for idx, entry in enumerate(entries, start=1):
                if cancel.is_cancelled:
                    break
                announced: set[int] = set()
                with self._lock:
                    self._dl_status.update({
                        "entry_key": entry.key,
                        "name": entry.name,
                        "file_name": "",
                        "percent": 0.0,
                        "speed_bps": 0.0,
                        "eta_seconds": None,
                        "error": "",
                        "queue_index": idx,
                        "queue_total": total,
                        "completed_keys": list(completed_keys),
                        "failed_items": list(failed_items),
                    })
                    item_start_payload = dict(self._dl_status)
                if idx > 1:
                    self.events.publish("download_start", item_start_payload)

                def on_prog(p: DownloadProgress, _announced: set[int] = announced) -> None:
                    pct = round(p.overall_fraction * 100.0, 1)
                    milestone = None
                    for mark in (25, 50, 75):
                        if pct >= mark and mark not in _announced:
                            _announced.add(mark)
                            milestone = mark
                    with self._lock:
                        self._dl_status.update({
                            "file_name": p.file_name,
                            "percent": pct,
                            "speed_bps": p.speed_bps,
                            "eta_seconds": p.eta_seconds,
                        })
                        payload = dict(self._dl_status)
                    if milestone is not None:
                        payload["milestone"] = milestone
                    self.events.publish("download_progress", payload)

                try:
                    downloader.download(entry, cancel=cancel, progress=on_prog)
                    completed_keys.append(entry.key)
                    self.registry.refresh()
                    with self._lock:
                        self._dl_status.update({
                            "percent": 100.0,
                            "completed_keys": list(completed_keys),
                            "failed_items": list(failed_items),
                        })
                        item_done = dict(self._dl_status)
                    self.events.publish("download_item_done", item_done)
                    self.events.publish("models_updated", self.installed_models(refresh=False))
                except DownloadCancelled:
                    with self._lock:
                        self._dl_status.update({
                            "running": False,
                            "error": "Download cancelled.",
                            "completed_keys": list(completed_keys),
                            "failed_items": list(failed_items),
                        })
                        payload = dict(self._dl_status)
                    self.events.publish("download_cancelled", payload)
                    return
                except (DownloadError, Exception) as exc:  # noqa: BLE001
                    log.exception("model download failed for %s", entry.key)
                    failed_items.append({"key": entry.key, "name": entry.name, "error": str(exc)})
                    with self._lock:
                        self._dl_status.update({
                            "error": str(exc),
                            "failed_items": list(failed_items),
                        })

            if cancel.is_cancelled:
                with self._lock:
                    self._dl_status.update({
                        "running": False,
                        "error": "Download cancelled.",
                        "completed_keys": list(completed_keys),
                        "failed_items": list(failed_items),
                    })
                    payload = dict(self._dl_status)
                self.events.publish("download_cancelled", payload)
                return

            if not completed_keys and failed_items:
                err_msg = failed_items[-1]["error"]
                with self._lock:
                    self._dl_status.update({
                        "running": False,
                        "error": err_msg,
                        "completed_keys": list(completed_keys),
                        "failed_items": list(failed_items),
                    })
                    payload = dict(self._dl_status)
                self.events.publish("download_error", payload)
                return

            with self._lock:
                self._dl_status.update({
                    "running": False,
                    "percent": 100.0,
                    "error": "",
                    "completed_keys": list(completed_keys),
                    "failed_items": list(failed_items),
                })
                done_payload = {
                    **self._dl_status,
                    "completed_count": len(completed_keys),
                    "failed_count": len(failed_items),
                }
            self.events.publish("download_done", done_payload)

        t = threading.Thread(target=worker, daemon=True, name="uvr-download")
        with self._lock:
            self._dl_thread = t
        t.start()
        return True, ""

    def stop_download(self) -> bool:
        with self._lock:
            cancel = self._dl_cancel
        if cancel is not None:
            cancel.cancel()
            return True
        return False

    # --- separation & audio tools --------------------------------------------
    def start_separation(self, payload: dict[str, Any]) -> tuple[bool, str]:
        with self._lock:
            if self._job_status["running"]:
                return False, "A processing job is already running."

        if isinstance(payload.get("settings"), dict):
            self.update_settings(payload["settings"])

        inputs = payload.get("input_paths")
        if inputs is None:
            with self._lock:
                inputs = list(self._input_paths)
        inputs = expand_input_paths([str(p) for p in inputs])

        method = str(payload.get("process_method") or self.settings.chosen_process_method)
        if method not in SEPARATION_METHODS:
            return False, f"Unsupported process method: {method}"

        ensemble = EnsembleSelection()
        if method == c.ENSEMBLE_MODE:
            ens_data = payload.get("ensemble") or {}
            ensemble = EnsembleSelection(
                main_stem=str(ens_data.get("main_stem") or c.VOCAL_PAIR),
                algorithm=str(ens_data.get("algorithm") or c.MAX_MIN),
                selected_models=[str(m) for m in (ens_data.get("selected_models") or [])],
            )

        with self._lock:
            settings_copy = Settings.from_dict(self.settings.to_dict())
            settings_copy.chosen_process_method = method

        job = SeparationJob(
            settings=settings_copy,
            input_paths=inputs,
            process_method=method,
            ensemble=ensemble,
        )
        problem = validate_job(job)
        if problem:
            return False, problem

        reporter = WebProgressReporter(self)
        with self._lock:
            self._console_lines.clear()
            self._job_reporter = reporter
            self._job_status = {
                "running": True,
                "kind": "separation",
                "progress": 0.0,
                "message": f"Starting {method} on {len(inputs)} file(s)...",
                "error": "",
                "elapsed": 0.0,
            }
            start_payload = dict(self._job_status)
        self.events.publish("job_start", start_payload)

        def worker() -> None:
            started = time.monotonic()
            try:
                from uvr6.inference.pipeline import run_separation

                res = run_separation(job, self.paths, self.registry, self.metadata, reporter, model_cache=self.model_cache)
                elapsed = round(time.monotonic() - started, 2)
                self._record_job_outcome("separation", method, res, elapsed)
            except Exception as exc:  # noqa: BLE001
                log.exception("separation job crashed")
                elapsed = round(time.monotonic() - started, 2)
                with self._lock:
                    self._job_status.update({"running": False, "error": str(exc), "elapsed": elapsed})
                    err_payload = dict(self._job_status)
                self.events.publish("job_error", err_payload)

        t = threading.Thread(target=worker, daemon=True, name="uvr-separation")
        with self._lock:
            self._job_thread = t
        t.start()
        return True, ""

    def start_audio_tool(self, payload: dict[str, Any]) -> tuple[bool, str]:
        with self._lock:
            if self._job_status["running"]:
                return False, "A processing job is already running."

        if isinstance(payload.get("settings"), dict):
            self.update_settings(payload["settings"])

        tool = str(payload.get("tool") or "")
        if tool not in ALL_AUDIO_TOOLS:
            return False, f"Unsupported audio tool: {tool}"

        from uvr6.tools.runner import AudioToolJob, run_audio_tool

        with self._lock:
            settings_copy = Settings.from_dict(self.settings.to_dict())

        input_paths: list[str] = []
        input_pairs: list[tuple[str, str]] = []
        if tool in DUAL_TOOLS:
            file_a = str(payload.get("file_a") or "").strip()
            file_b = str(payload.get("file_b") or "").strip()
            if not (os.path.isfile(file_a) and os.path.isfile(file_b)):
                return False, "Please select both Track A and Track B audio files."
            input_pairs = [(file_a, file_b)]
        else:
            raw = payload.get("input_paths")
            if raw is None:
                with self._lock:
                    raw = list(self._input_paths)
            input_paths = expand_input_paths([str(p) for p in raw])
            if not input_paths:
                return False, "No valid input audio files were selected."
            if tool == c.MANUAL_ENSEMBLE and len(input_paths) < 2:
                return False, "Manual Ensemble requires at least two input audio files."

        if not settings_copy.is_save_to_input_path and not os.path.isdir(settings_copy.export_path):
            try:
                Path(settings_copy.export_path).mkdir(parents=True, exist_ok=True)
            except OSError:
                return False, "The output folder does not exist or is not writable."

        job = AudioToolJob(
            settings=settings_copy,
            tool=tool,
            input_paths=input_paths,
            input_pairs=input_pairs,
        )
        reporter = WebProgressReporter(self)
        with self._lock:
            self._console_lines.clear()
            self._job_reporter = reporter
            self._job_status = {
                "running": True,
                "kind": "tool",
                "progress": 0.0,
                "message": f"Starting {tool}...",
                "error": "",
                "elapsed": 0.0,
            }
            start_payload = dict(self._job_status)
        self.events.publish("job_start", start_payload)

        def worker() -> None:
            started = time.monotonic()
            try:
                res = run_audio_tool(job, self.paths, self.registry, self.metadata, reporter, model_cache=self.model_cache)
                elapsed = round(time.monotonic() - started, 2)
                self._record_job_outcome("tool", tool, res, elapsed)
            except Exception as exc:  # noqa: BLE001
                log.exception("audio tool job crashed")
                elapsed = round(time.monotonic() - started, 2)
                with self._lock:
                    self._job_status.update({"running": False, "error": str(exc), "elapsed": elapsed})
                    err_payload = dict(self._job_status)
                self.events.publish("job_error", err_payload)

        t = threading.Thread(target=worker, daemon=True, name="uvr-audio-tool")
        with self._lock:
            self._job_thread = t
        t.start()
        return True, ""

    def _record_job_outcome(self, kind: str, label: str, res, elapsed: float) -> None:
        bundle_dict = _serialize_bundle(res.outputs, res.written_files, label)
        with self._lock:
            for track in bundle_dict["tracks"]:
                if track["source_path"]:
                    self._allowed_audio_paths.add(os.path.realpath(track["source_path"]))
                for stem in track["stems"]:
                    self._allowed_audio_paths.add(os.path.realpath(stem["path"]))
            if bundle_dict["tracks"]:
                self._results.insert(0, bundle_dict)
                self._results = self._results[:20]

            if res.cancelled:
                self._job_status.update({"running": False, "message": "Processing stopped.", "error": "", "elapsed": elapsed})
                payload = dict(self._job_status)
                event_name = "job_cancelled"
            elif res.ok:
                self._job_status.update({
                    "running": False,
                    "progress": 100.0,
                    "message": f"Finished: {len(res.written_files)} file(s) saved.",
                    "error": "",
                    "elapsed": elapsed,
                })
                payload = {**self._job_status, "result": bundle_dict, "written_count": len(res.written_files)}
                event_name = "job_done"
            else:
                err_msg = str(res.error) if res.error else ("; ".join(res.notes) or "Processing failed.")
                self._job_status.update({"running": False, "error": err_msg, "elapsed": elapsed})
                payload = dict(self._job_status)
                event_name = "job_error"
        self.events.publish(event_name, payload)

    def stop_job(self) -> bool:
        with self._lock:
            reporter = self._job_reporter
        if reporter is not None:
            reporter.cancel_token.cancel()
            return True
        return False

    # --- audio authorization & snapshot --------------------------------------
    def is_allowed_audio_path(self, path: str) -> bool:
        if not path:
            return False
        try:
            real = os.path.realpath(path)
        except OSError:
            return False
        if not os.path.isfile(real):
            return False
        if not real.lower().endswith(INPUT_EXT):
            return False
        with self._lock:
            if real in self._allowed_audio_paths:
                return True
            export_root = os.path.realpath(self.settings.export_path) if self.settings.export_path else ""
        if export_root and (real == export_root or real.startswith(export_root + os.sep)):
            return True
        return False

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "platform": sys.platform,
                "native_picker": sys.platform == "darwin",
                "device": dict(self._device_info),
                "settings": self._exposed_settings(),
                "inputs": list(self._input_paths),
                "models": self.installed_models(refresh=False),
                "job": dict(self._job_status),
                "download": dict(self._dl_status),
                "console": "".join(self._console_lines),
                "results": list(self._results),
                "paths": {
                    "models_dir": str(self.paths.models_dir),
                    "user_data_dir": str(self.paths.user_data_dir),
                    "export_path": str(self.settings.export_path),
                },
                "choices": {
                    "methods": list(SEPARATION_METHODS),
                    "formats": [c.WAV, c.FLAC, c.MP3],
                    "wav_types": list(c.WAV_TYPE),
                    "mp3_bitrates": list(c.MP3_BIT_RATES),
                    "ensemble_stems": [s for s in c.ENSEMBLE_MAIN_STEM if s != c.CHOOSE_STEM_PAIR],
                    "ensemble_algorithms": list(c.ENSEMBLE_TYPE_ALL),
                    "ensemble_4stem_algorithms": list(c.ENSEMBLE_TYPE_4_STEM_ALL),
                    "manual_ensemble_algorithms": list(c.MANUAL_ENSEMBLE_OPTIONS_ALL),
                    "audio_tools": [t for t in ALL_AUDIO_TOOLS if t != c.AUTOMASHUP],
                    "dual_tools": list(DUAL_TOOLS),
                    "mdx_segments": [str(x) for x in c.MDX_SEGMENTS],
                    "mdx_overlaps": [str(x) for x in c.MDX_OVERLAP],
                    "vr_windows": [str(w) for w in c.VR_WINDOW],
                    "demucs_stems": list(c.DEMUCS_6_STEM_OPTIONS),
                    "batch_sizes": [str(b) for b in c.BATCH_SIZE],
                },
            }
