"""Counterbalanced Phase 6/7 comparison. Both executables consume identical Wasm."""
import argparse
import hashlib
import json
from pathlib import Path
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tool"))
from devtool.games import busy, computer
import subprocess

def compare(old, new, modules, out, pairs):
    def sha(p):
        return hashlib.sha256(p.read_bytes()).hexdigest()

    data = {"cpu": computer(), "module": sha(modules / "arena.wasm"),
            "bench": [sha(old), sha(new)], "runs": []}
    for i in range(pairs):
        for index in (i % 2, 1 - i % 2):
            usage = round(busy(0.5) * 100, 1)
            raw = subprocess.check_output([(old, new)[index], modules, "checkpoint"], timeout=90)
            result = json.loads(raw)
            row = {"pair": i, "phase": index + 6, "busy_pct": usage, "measurements": result}
            data["runs"].append(row)
            out.write_text(json.dumps(data, indent=2) + "\n")
            print(i, index + 6, usage, result["checkpoint reload into changed code"]["median"], flush=True)
    for name in result:
        def values(phase):
            return [r["measurements"][name]["median"] for r in data["runs"] if r["phase"] == phase]
        a, b = values(6), values(7)
        ratios = [y / x for x, y in zip(a, b)]
        print(name, statistics.median(a), statistics.median(b), statistics.median(ratios),
              sum(x > 1 for x in ratios), "of", pairs)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("old", "new", "modules", "out"):
        parser.add_argument(argument, type=Path)
    parser.add_argument("--pairs", type=int, default=12)
    compare(**vars(parser.parse_args()))
