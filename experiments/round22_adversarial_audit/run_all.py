"""Runner for Round-22 adversarial audit lane."""
from __future__ import annotations
import hashlib, json
from pathlib import Path
from . import sections
ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round22_adversarial_audit"; OWNER = "round22-adversarial-audit"; ROUND = 22; PREFIX = "R22ADV-"
COMMAND = "python3 -m experiments.round22_adversarial_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round22_adversarial_audit.py"
SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"]
def sha(b): return hashlib.sha256(b).hexdigest()
def shaf(p): return sha(p.read_bytes())
def claim_count():
    p = LANE_DIR / "claims.tsv"
    return max(0, len([l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]) - 1) if p.exists() else 0
def main():
    body = sections.build_results(); results = {"lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX, **body}
    d = LANE_DIR / "data"; d.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode()
    (d / "results.json").write_bytes(blob)
    src = {str((REL_DIR / n).as_posix()): shaf(LANE_DIR / n) for n in SOURCE_NAMES if (LANE_DIR / n).exists()}
    tp = ROOT / "tests" / "test_round22_adversarial_audit.py"
    if tp.exists(): src["tests/test_round22_adversarial_audit.py"] = shaf(tp)
    man = {"lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX,
           "command": COMMAND, "test_command": TEST_COMMAND, "results_file": "data/results.json",
           "results_sha256": sha(blob), "results_bytes": len(blob), "source_sha256": src,
           "check_count": results["summary"]["check_count"], "claim_count": claim_count(),
           "notes_file": "notes.md", "parameters": {"targets": sections.TARGETS}}
    (LANE_DIR / "manifest.json").write_text(json.dumps(man, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"lane": LANE, "results_bytes": len(blob), "results_sha256": man["results_sha256"],
                      "check_count": man["check_count"], "checks_passed": results["summary"]["checks_passed"],
                      "failed_checks": results["summary"]["failed_checks"], "claim_count": man["claim_count"]}, sort_keys=True))
if __name__ == "__main__": main()
