"""Native macOS Menu Extras (Status Bar) item for UVR for Blind.

Appears in the macOS top-right Status Bar next to Clock and Battery — directly reachable
with macOS VoiceOver via VO+M twice (VO+M+M). Lets the user reopen the Web UI, open
output/models folders, or quit UVR for Blind without cluttering the web page header.
"""
from __future__ import annotations

import logging
import os
import sys
import threading
import webbrowser
from typing import TYPE_CHECKING

from uvr6.platform import open_path

if TYPE_CHECKING:
    from uvr6.web.server import UVRWebServer

log = logging.getLogger(__name__)


def is_available() -> bool:
    """Return True when running on macOS with PyObjC AppKit available."""
    if sys.platform != "darwin":
        return False
    try:
        import AppKit  # noqa: F401
        import Foundation  # noqa: F401
        return True
    except Exception:  # noqa: BLE001
        return False


def run_with_macos_tray(server: "UVRWebServer") -> int:
    """Run ``server`` on a background thread and host the native macOS Status Bar menu on main thread."""
    import AppKit
    import Foundation

    server_thread = threading.Thread(target=server.serve_forever, name="uvr-web-server", daemon=False)
    server_thread.start()

    class _UVRTrayDelegate(Foundation.NSObject):
        def initWithServer_(self, srv):
            self = self.init()
            if self is None:
                return None
            self._server = srv
            self._status_item = None
            self._menu = None
            self._timer = None
            return self

        def applicationDidFinishLaunching_(self, _notification):
            status_bar = AppKit.NSStatusBar.systemStatusBar()
            item = status_bar.statusItemWithLength_(AppKit.NSVariableStatusItemLength)
            self._status_item = item

            button = item.button()
            if button is not None:
                button.setTitle_("UVR")
                try:
                    button.setAccessibilityLabel_("UVR for Blind")
                    button.setAccessibilityTitle_("UVR for Blind")
                except Exception:  # noqa: BLE001
                    pass
                button.setToolTip_("UVR for Blind")

            menu = AppKit.NSMenu.alloc().initWithTitle_("UVR for Blind")
            self._menu = menu

            mi_open = AppKit.NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
                "打開 UVR for Blind 網頁 (Open Web UI)", "openWebUI:", ""
            )
            mi_open.setTarget_(self)
            menu.addItem_(mi_open)

            mi_export = AppKit.NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
                "開啟輸出資料夾 (Open Output Folder)", "openExportFolder:", ""
            )
            mi_export.setTarget_(self)
            menu.addItem_(mi_export)

            mi_models = AppKit.NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
                "開啟模型資料夾 (Open Models Folder)", "openModelsFolder:", ""
            )
            mi_models.setTarget_(self)
            menu.addItem_(mi_models)

            menu.addItem_(AppKit.NSMenuItem.separatorItem())

            mi_quit = AppKit.NSMenuItem.alloc().initWithTitle_action_keyEquivalent_(
                "結束 UVR for Blind (Quit)", "quitApp:", "q"
            )
            mi_quit.setTarget_(self)
            menu.addItem_(mi_quit)

            item.setMenu_(menu)

            # Periodically poll shutdown flag so SIGINT/SIGTERM or /api/shutdown exits Cocoa runloop cleanly.
            self._timer = Foundation.NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
                0.5, self, "checkShutdown:", None, True
            )

        def checkShutdown_(self, _timer):
            if self._server._shutdown_requested.is_set() or not server_thread.is_alive():
                AppKit.NSApp.terminate_(None)

        def openWebUI_(self, _sender):
            webbrowser.open(self._server.auth_url)

        def openExportFolder_(self, _sender):
            folder = self._server.state.settings.export_path
            if folder and os.path.isdir(folder):
                open_path(folder)

        def openModelsFolder_(self, _sender):
            folder = str(self._server.paths.models_dir)
            if folder and os.path.isdir(folder):
                open_path(folder)

        def quitApp_(self, _sender):
            self._server.request_shutdown()
            AppKit.NSApp.terminate_(None)

    app = AppKit.NSApplication.sharedApplication()
    # Accessory policy: lives in macOS Menu Extras (VO+M+M) without an empty Dock window.
    app.setActivationPolicy_(AppKit.NSApplicationActivationPolicyAccessory)
    delegate = _UVRTrayDelegate.alloc().initWithServer_(server)
    app.setDelegate_(delegate)

    try:
        app.run()
    finally:
        server.request_shutdown()
        server_thread.join(timeout=5.0)
    return 0
