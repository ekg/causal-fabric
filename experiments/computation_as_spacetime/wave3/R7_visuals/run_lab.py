#!/usr/bin/env python3
"""Wave-3 laboratory runner and Wave-2 + Wave-3 index checker.

Default mode is read-only for existing Wave-2 artifacts and writes nothing:
  1. reads and validates the committed Wave-2 verification summary and lab files;
  2. regenerates the Wave-3 R7 SVGs into a temporary directory and checks them
     byte-for-byte against the committed outputs (valid XML, self-contained);
  3. runs the Wave-3 R7 unittest suite;
  4. prints a deterministic JSON summary and exits 0 iff all checks pass.

Optional --wave2-verify copies the Wave-2 laboratory to a temporary directory
and runs its own verify_all.py there (so the repository's committed Wave-2
artifacts are not rewritten) before performing the Wave-3 checks.

Python standard library only; no network client imports.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
WAVE2 = HERE.parents[1] / "wave2"
NOTE = HERE.parents[3] / "notes" / "computation_as_spacetime" / "wave3" / "R7_visuals.md"
SVG_NS = "http://www.w3.org/2000/svg"
EXPECTED_SVGS = [
    "fig1_grid_expander_tree.svg",
    "fig2_covering_twins.svg",
    "fig3_repair_lineage.svg",
]
FORBIDDEN = re.compile(r"<script|href\s*=|xlink:href|url\(|@import|<image", re.I)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd: list[str], cwd: Path, timeout: int = 180) -> dict:
    env = os.environ.copy()
    env["PYTHONHASHSEED"] = "0"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for key in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY",
                "ALL_PROXY", "all_proxy"):
        env[key] = ""
    proc = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True,
                          text=True, timeout=timeout)
    return {"cmd": cmd, "returncode": proc.returncode,
            "ok": proc.returncode == 0,
            "stdout_tail": (proc.stdout or "")[-1200:],
            "stderr_tail": (proc.stderr or "")[-1200:]}


def check_wave2_index() -> list[dict]:
    checks = []
    def add(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    summary_path = WAVE2 / "verification_summary.json"
    add("wave2/verification_summary.json exists", summary_path.is_file())
    if summary_path.is_file():
        try:
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
            add("wave2 summary overall_ok", summary.get("overall_ok") is True)
            lanes = [x.get("lane") for x in summary.get("lanes", [])]
            add("wave2 summary lists environment+core+L1-L8",
                lanes == ["environment", "core", "L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8"],
                str(lanes))
            add("wave2 summary has no failed checks",
                summary.get("counts", {}).get("checks_failed") == 0)
        except Exception as exc:  # noqa: BLE001
            add("wave2 summary parses", False, f"{type(exc).__name__}: {exc}")
    add("wave2 README exists", (WAVE2 / "README.md").is_file())
    for lane_dir in ["L1_ca_spacetime", "L2_foliations", "L3_objects_gliders",
                     "L4_compatibility", "L5_blinded", "L6_observer",
                     "L7_visualizations", "L8_independent_oracle"]:
        add(f"wave2/{lane_dir} exists", (WAVE2 / lane_dir).is_dir())
    for rel in ["outputs/fig1_ca_glider_fabric.svg", "outputs/fig2_foliations.svg",
                "outputs/fig3_parity_obstruction.svg"]:
        add(f"wave2 L7 {rel} exists", (WAVE2 / "L7_visualizations" / rel).is_file())
    add("wave3 note exists", NOTE.is_file())
    add("wave3 README exists", (HERE / "README.md").is_file())
    add("wave3 runner exists", (HERE / "run_lab.py").is_file())
    return checks


def check_self_contained_svg(path: Path) -> tuple[bool, str]:
    text = path.read_text(encoding="utf-8")
    try:
        root = ET.fromstring(text)
        xml_ok = root.tag == f"{{{SVG_NS}}}svg"
    except Exception as exc:  # noqa: BLE001
        return False, f"XML error: {exc}"
    stripped = text.replace(f'xmlns="{SVG_NS}"', "")
    ok = xml_ok and FORBIDDEN.search(text) is None and "http" not in stripped
    if not ok:
        return False, "forbidden external reference or invalid SVG"
    return True, "valid self-contained SVG"


def check_wave3() -> tuple[list[dict], list[dict]]:
    checks = []
    commands = []
    def add(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    add("generate_visuals.py exists", (HERE / "generate_visuals.py").is_file())
    add("test_visuals.py exists", (HERE / "test_visuals.py").is_file())
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        rec = run([sys.executable, str(HERE / "generate_visuals.py"),
                   "--outdir", str(tmp / "outputs")], HERE)
        commands.append(rec)
        add("R7 generator exits 0", rec["ok"], rec["stderr_tail"])
        for name in EXPECTED_SVGS:
            fresh = tmp / "outputs" / name
            committed = HERE / "outputs" / name
            add(f"fresh {name} exists", fresh.is_file())
            add(f"committed {name} exists", committed.is_file())
            if fresh.is_file() and committed.is_file():
                ok, detail = check_self_contained_svg(fresh)
                add(f"{name} self-contained", ok, detail)
                add(f"{name} committed matches fresh",
                    sha256(fresh) == sha256(committed),
                    f"sha256 {sha256(committed)}")
    rec = run([sys.executable, "-m", "unittest", "discover", "-s", str(HERE),
               "-p", "test_*.py", "-q"], HERE, timeout=240)
    commands.append(rec)
    add("R7 unittest suite exits 0", rec["ok"], rec["stderr_tail"])
    return checks, commands


def maybe_wave2_verify() -> tuple[list[dict], list[dict], dict | None]:
    checks = []
    commands = []
    if not (WAVE2 / "verify_all.py").is_file():
        checks.append({"check": "wave2 verify_all.py exists", "ok": False, "detail": ""})
        return checks, commands, None
    with tempfile.TemporaryDirectory() as td:
        dst = Path(td) / "wave2"
        shutil.copytree(WAVE2, dst, ignore=shutil.ignore_patterns("__pycache__"))
        rec = run([sys.executable, str(dst / "verify_all.py")], dst, timeout=300)
        commands.append(rec)
        checks.append({"check": "wave2 verify_all.py (temp copy) exits 0",
                       "ok": rec["ok"], "detail": rec["stderr_tail"]})
        result = None
        sp = dst / "verification_summary.json"
        if sp.is_file():
            result = json.loads(sp.read_text(encoding="utf-8"))
        return checks, commands, result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wave2-verify", action="store_true",
                        help="also run Wave-2 verify_all.py on a temporary copy")
    args = parser.parse_args(argv)
    all_checks = []
    all_commands = []
    all_checks.extend(check_wave2_index())
    wave2_temp_summary = None
    if args.wave2_verify:
        c, cmd, wave2_temp_summary = maybe_wave2_verify()
        all_checks.extend(c)
        all_commands.extend(cmd)
    c3, cmd3 = check_wave3()
    all_checks.extend(c3)
    all_commands.extend(cmd3)
    ok = all(item["ok"] for item in all_checks) and all(c["ok"] for c in all_commands)
    payload = {
        "program": "computation_as_spacetime_wave3",
        "lane": "R7_visuals",
        "stdlib_only": True,
        "network_used": False,
        "overall_ok": ok,
        "wave2_verify_run": bool(args.wave2_verify),
        "wave2_temp_summary_ok": None if wave2_temp_summary is None else wave2_temp_summary.get("overall_ok"),
        "checks_total": len(all_checks),
        "checks_passed": sum(1 for x in all_checks if x["ok"]),
        "checks_failed": sum(1 for x in all_checks if not x["ok"]),
        "checks": all_checks,
        "commands": [{"cmd": " ".join(c["cmd"]), "ok": c["ok"],
                      "returncode": c["returncode"]} for c in all_commands],
    }
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
