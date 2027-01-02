# /// script
# dependencies = ["xa11y==0.17.2"]
# ///
"""Run `uv run script/test-a11y.py` from the repo root in a desktop session.
Enable AT-SPI on Linux or grant Accessibility permission on macOS.
"""

import os
import subprocess
import sys
from pathlib import Path

import xa11y

build = ["cargo", "build", "--locked", "-p", "gpui", "--example", "a11y"]
if sys.platform == "linux":
    build += ["--features", "gpui_platform/x11,gpui_platform/wayland"]
subprocess.run(build, check=True)
examples = Path(os.getenv("CARGO_TARGET_DIR", "target")) / "debug" / "examples"

demo_path = examples / ("a11y.exe" if sys.platform == "win32" else "a11y")

with subprocess.Popen([demo_path]) as demo:
    try:
        app = xa11y.App.by_pid(demo.pid, backend="native", timeout=15)
        tasks = app.locator("list[name='Tasks']")
        tasks.wait_attached()
        app.locator("[name='Counter: 1']").wait_attached()

        app.locator("button[name='Reset counter']").press()
        app.locator("[name='Counter: 0']").wait_attached()

        # A redraw elsewhere must not drop the cached list from the OS tree (#200).
        tasks.wait_attached()
        print("Reset changed the counter from 1 to 0 and Tasks is still accessible.")
    finally:
        demo.terminate()
