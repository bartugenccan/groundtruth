"""CI gate: is results/latest.json from this code, and did recall@10 drop against the baseline?

CI has no corpus and no Ollama, so it cannot recompute retrieval. Instead `evaluate --save` runs
locally and stores the numbers with a fingerprint of everything that influences them; CI only
checks that the fingerprint still matches and that the numbers did not fall.

Run: python -m groundtruth.gate
"""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Files whose content changes retrieval results. README, docs and tests deliberately do not.
FINGERPRINTED = ["groundtruth/*.py", "golden/v2.jsonl", "requirements.txt"]
LATEST = ROOT / "results" / "latest.json"
BASELINE = ROOT / "results" / "baseline.json"
MAX_DROP = 0.01  # one point of recall@10
METRIC = "recall@10"


def fingerprint(root: Path = ROOT, patterns: list[str] = FINGERPRINTED) -> str:
    """SHA-256 over the relative path and content of every matching file, in sorted order."""
    files = sorted({path for pattern in patterns for path in root.glob(pattern)})
    digest = hashlib.sha256()
    for path in files:
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        digest.update(path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return digest.hexdigest()


def check(latest: dict, baseline: dict, current_fingerprint: str) -> list[str]:
    """Reasons the gate fails; an empty list means green."""
    problems = []
    if latest.get("fingerprint") != current_fingerprint:
        problems.append(
            "results/latest.json was not produced by this code: "
            "run `python -m groundtruth.evaluate --save` and commit the result"
        )
    for strategy, base in baseline[METRIC].items():
        new = latest.get(METRIC, {}).get(strategy)
        if new is None:
            problems.append(f"{strategy}: missing from latest.json")
        elif base - new > MAX_DROP + 1e-9:
            problems.append(
                f"{strategy}: {METRIC} fell {base:.4f} -> {new:.4f} (limit {MAX_DROP})"
            )
    return problems


def main() -> int:
    latest = json.loads(LATEST.read_text())
    baseline = json.loads(BASELINE.read_text())
    problems = check(latest, baseline, fingerprint())
    for problem in problems:
        print(f"FAIL {problem}")
    if not problems:
        print(
            f"OK {METRIC} within {MAX_DROP} of baseline for {', '.join(baseline[METRIC])}"
        )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
