"""Compatibility entrypoint; all assertions live in the offline regression suite."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).with_name("test_offline.py")), run_name="__main__")
