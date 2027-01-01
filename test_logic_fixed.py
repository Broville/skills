"""Historical offline regression entrypoint; delegates to the canonical suite."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parent / "skills/productivity/youtube-transcript/scripts/test_offline.py"), run_name="__main__")
