"""Run every validation case. Usage (from the project root):

    .venv/Scripts/python validation/run_all.py

Each case script writes docs/figures/<case>.png and validation/results/<case>.json and prints its table.
Research tool. Nothing here is fit for clinical dosing decisions.
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = ["creep_calibration", "creep_validation_6h", "drop_volume", "revb_coupling", "viscosity_ko2022",
         "flush_doesburg2020", "set_volume_bolla2020", "pump_manuals"]


def main() -> int:
    failed, skipped = [], []
    for name in CASES:
        t0 = time.time()
        print(f"\n===== {name} =====", flush=True)
        rc = subprocess.run([sys.executable, str(HERE / f"{name}.py")], cwd=str(HERE)).returncode
        print(f"[{name}: exit {rc}, {time.time() - t0:.0f} s]", flush=True)
        if rc == 3:                     # a data file is not in this copy of the repository (common.DataFileMissing)
            skipped.append(name)
        elif rc != 0:
            failed.append(name)
    print("\nfailed scripts:", failed if failed else "none")
    if skipped:
        print("skipped, because a data file is not in this copy of the repository:", skipped)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
