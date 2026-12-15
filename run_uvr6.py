#!/usr/bin/env python3
"""Launch Ultimate Vocal Remover 6 / UVR for Blind.

    python run_uvr6.py [--models-dir DIR] [--user-data-dir DIR] [--debug] [files...]
"""
import multiprocessing
import sys


def _dispatch_frozen_helper() -> int | None:
    if not getattr(sys, "frozen", False) or len(sys.argv) < 2:
        return None
    flag = sys.argv[1]
    if flag == "--uvr6-child-job":
        from uvr6.inference.child_job import child_main

        return int(child_main() or 0)
    if flag == "--uvr6-splash":
        from uvr6.ui.splash_window import main_from_args

        return int(main_from_args(sys.argv[2:]) or 0)
    return None


if __name__ == "__main__":
    multiprocessing.freeze_support()
    helper_code = _dispatch_frozen_helper()
    if helper_code is not None:
        sys.exit(helper_code)
    from uvr6.app import main

    sys.exit(main())
