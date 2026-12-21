"""Check that the Monte Carlo tables in docs/results were produced by the present model code and parameter files.

    python tools/check_results_fresh.py

analysis/dripito_case.py writes a checksum of the model code and of the parameter files a configuration reads into
docs/results/<config>.md and docs/results/<config>.json. This script computes the checksum again with the same
function (code_checksum of that script) and compares. One line per result file; exit code 1 if a file is stale,
is missing or carries no checksum, else 0. It runs no simulation and writes nothing.

A stale file is brought up to date with: python analysis/dripito_case.py 1000 <config>   (about 12 min each)
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs" / "results"
# the sentence analysis/dripito_case.py writes into the .md file
IN_MD = re.compile(r"checksum of the model code and parameter files: `([0-9a-f]+)`")


def load_analysis():
    """The module analysis/dripito_case.py (analysis is a folder of scripts, not a package)."""
    spec = importlib.util.spec_from_file_location("dripito_case", ROOT / "analysis" / "dripito_case.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def written_checksum(path: Path) -> str | None:
    """The checksum a result file carries, None if the file is missing or has none."""
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        value = json.loads(text).get("code_checksum")
        return str(value) if value else None
    m = IN_MD.search(text)
    return m.group(1) if m else None


def main() -> int:
    analysis = load_analysis()
    bad = 0
    for config in analysis.CONFIGS:
        current = analysis.code_checksum(config)
        for suffix in (".md", ".json"):
            path = RESULTS / f"{config}{suffix}"
            name = path.relative_to(ROOT).as_posix()
            written = written_checksum(path)
            if written == current:
                print(f"fresh   {name}  {current}")
                continue
            bad += 1
            if written is None:
                print(f"MISSING {name}  no such file or no checksum in it; current checksum {current}")
            else:
                print(f"STALE   {name}  written with {written}, current checksum {current}")
    if bad:
        print(f"{bad} result file(s) do not match the present model code and parameter files. "
              "Regenerate with: python analysis/dripito_case.py 1000 <config>")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
