#!/usr/bin/env python3
"""Launch UVR for Blind (Accessible Web UI).

    python run_uvr6.py [--models-dir DIR] [--user-data-dir DIR] [--port PORT] [--no-browser] [--debug] [files...]
"""
from __future__ import annotations

import multiprocessing
import sys


def main() -> int:
    multiprocessing.freeze_support()
    if len(sys.argv) > 1 and sys.argv[1] == "--uvr6-child-job":
        from uvr6.inference.child_job import child_main

        return child_main()

    from uvr6.web.server import main as web_main

    return web_main()


if __name__ == "__main__":
    sys.exit(main())
