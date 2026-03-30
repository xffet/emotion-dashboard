from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parent
    app_path = root / "app.py"
    completed = subprocess.run(
        [sys.executable, "-m", "streamlit", "run", str(app_path)],
        check=False,
        cwd=str(root),
    )
    return int(completed.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
