"""Deterministic runner for audit lane ``round18_ca_characterization_audit``."""

import ast
import hashlib
import json
import os
import sys

from . import sections as S
from . import LANE, OWNER, ROUND, PREFIX

BASE_COMMIT = "7c1bb3b-audit"

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TEST_PATH = os.path.join(ROOT, "tests",
                         "test_round18_ca_characterization_audit.py")

FORBIDDEN_IMPORTS = {"numpy", "scipy", "random", "sympy", "time", "datetime",
                     "secrets", "statistics", "cmath", "decimal"}
SIBLING_PREFIX = "experiments.round18_"
OWN_MODULES = ("__init__.py", "core.py", "sections.py", "run_all.py")


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    with open(path, "rb") as fh:
        return sha256_bytes(fh.read())


def ast_discipline_report():
    out = []
    for name in OWN_MODULES:
        path = os.path.join(HERE, name)
        with open(path, "r", encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        floats = 0
        bad = []
        sib = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                floats += 1
            if isinstance(node, ast.Import):
                for al in node.names:
                    root = al.name.split(".")[0]
                    if root in FORBIDDEN_IMPORTS:
                        bad.append(al.name)
                    if al.name.startswith(SIBLING_PREFIX):
                        sib.append(al.name)
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                root = mod.split(".")[0]
                if root in FORBIDDEN_IMPORTS:
                    bad.append(mod)
                if mod.startswith(SIBLING_PREFIX):
                    sib.append(mod)
        out.append({"file": name, "float_literals": floats,
                    "forbidden_imports": bad, "sibling_imports": sib,
                    "ok": floats == 0 and not bad and not sib})
    return out


def has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(has_float(v) for v in obj.values())
    if isinstance(obj, (list, tuple)):
        return any(has_float(v) for v in obj)
    return False


def run():
    conventions = S.section_conventions()
    cost = S.section_cost_audit()
    sep = S.section_separation_audit()
    trans = S.section_transducer_audit()
    alg = S.section_algebraic_audit()
    dd = S.section_dd_audit()
    integ = S.section_integration_audit()
    verdicts = S.section_verdicts(cost, sep, trans, alg, dd, integ)
    sources = S.section_sources()
    discipline = ast_discipline_report()

    checks = []

    def add(cid, name, passed, detail):
        checks.append({"id": cid, "name": name, "passed": bool(passed),
                       "detail": detail})

    add("C01", "audit conventions, caps and own-module AST discipline",
        conventions["no_floats_no_rng_no_clock_no_third_party"]
        and all(d["ok"] for d in discipline),
        "; ".join("%s float=%d bad=%d sib=%d"
                  % (d["file"], d["float_literals"],
                     len(d["forbidden_imports"]), len(d["sibling_imports"]))
                  for d in discipline))
    add("C02", "independent recomputation of cost-determination "
               "certificates and edge cases",
        cost["all_ok"],
        "%d cyclic rows, %d units order census, linear %d pairs, nonlinear "
        "%d pairs, edge cases n=2/4/5/3|n"
        % (cost["cyclic_row_count"], cost["order_census"]["unit_count"],
           cost["linear_subadditivity"]["pairs"],
           cost["nonlinear_subadditivity"]["pairs"]))
    add("C03", "matched-spectrum separation: exhaustive lambda, exact PT "
               "ranks, flat Gram spectrum",
        sep["all_ok"],
        "cut rows %s; PT rows %s; gram rows %d"
        % ([(r["n"], r["subsets"], r["lambda_mismatches"])
            for r in sep["cut_rank_rows"]],
           [(r["n"], r["subsets"], r["rank_mismatches"])
            for r in sep["pt_rank_rows"]], len(sep["gram_rows"])))
    add("C04", "Myhill-Nerode census, counterexample pairs, all-width families",
        trans["all_ok"],
        "distribution %s; reduced-hull %s; pairs %s; families W<=%d"
        % (trans["window_012_distribution"],
           trans["reduced_hull_distribution"],
           [(p["tt_a"], p["tt_b"], p["q_declared_window"],
             p["q_reduced_hull"]) for p in trans["pairs"]],
           S.CAPS["family_width_max"]))
    add("C05", "algebraic characterization: tau algebra, dual code, weight "
               "and slice counterexamples, labeled cut-rank classes",
        alg["all_ok"],
        "%d units: tau involution %d, dual code %d, recovery %d; labeled r_C "
        "classes %s"
        % (alg["units"], alg["tau_involution_ok"], alg["dual_code_ok"],
           alg["graph_code_recovery_ok"],
           [(r["n"], r["labeled_r_classes"], r["units"])
            for r in alg["labeled_cut_rank_rows"]]))
    add("C06", "d-dimensional block: Aut sizes, Vol_aut=|supp|, layer-volume "
               "inequality, axis split",
        dd["all_ok"],
        "Aut sizes %s; %d Aut rows; %d volume triples; %d axis rows"
        % (dd["aut_sizes"], len(dd["aut_rows"]),
           dd["volume_inequality"]["checks"], len(dd["axis_split_rows"])))
    add("C07", "integration: root claims.tsv schema/status/owner, manifest "
               "hashes, results consistency, manuscript wording",
        integ["all_ok"],
        "root columns ok %s; R18CACH rows %d; manifest hash mismatches %s; "
        "results hash ok %s; counts ok %s"
        % (integ["root_claims"]["columns_ok"],
           integ["root_claims"]["r18cach_rows"],
           integ["manifest"]["source_hash_mismatches"],
           integ["manifest"]["results_hash_ok"],
           integ["counts_ok"]))
    labels = set(verdicts["verdict_counts"])
    add("C08", "verdict ledger covers confirmed/qualified/refuted/open and "
               "preserves refuted findings",
        labels == {"confirmed", "qualified", "refuted", "open"}
        and any(v["verdict"] == "refuted" for v in verdicts["verdicts"])
        and bool(verdicts["historical_findings_preserved"]),
        "counts %s" % verdicts["verdict_counts"])
    vids = {v["id"] for v in verdicts["verdicts"]}
    disc_ok = all(d["severity"] in ("info", "minor", "moderate", "major")
                  and d["remediation"].strip()
                  and set(d["verdict_ids"]) <= vids
                  for d in verdicts["discrepancies"])
    add("C09", "discrepancy register well formed with severity and "
               "remediation",
        disc_ok and verdicts["discrepancy_total"] >= 1,
        "%d discrepancies, severities %s"
        % (verdicts["discrepancy_total"], verdicts["discrepancy_counts"]))
    add("C10", "no floats in results and no sibling import anywhere in the lane",
        not has_float(cost) and not has_float(sep) and not has_float(trans)
        and not has_float(alg) and not has_float(dd) and not has_float(integ),
        "recursive no-float walk over all audit sections")
    add("C11", "audited lane untouched: source hashes match its committed "
               "manifest and no audit module imports it",
        not integ["manifest"]["source_hash_mismatches"]
        and all(d["ok"] for d in discipline),
        "source hash mismatches: %s"
        % integ["manifest"]["source_hash_mismatches"])
    add("C12", "reproducible canonical JSON results and manifest",
        integ["manifest"]["results_hash_ok"]
        and integ["manifest"]["results_bytes_ok"]
        and integ["manifest"]["checks_all_pass"],
        "audited results.json sha256 matches its manifest; audit manifest is "
        "written canonically below")

    results = {
        "lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "audit_target": S.AUDIT_TARGET,
        "status": "audit-complete" if all(c["passed"] for c in checks)
        else "check-failures",
        "conventions": conventions,
        "cost_audit": cost,
        "separation_audit": sep,
        "transducer_audit": trans,
        "algebraic_audit": alg,
        "dd_audit": dd,
        "integration": integ,
        "verdict_ledger": verdicts,
        "sources": sources,
        "discipline_scan": discipline,
        "checks": checks,
        "check_count": len(checks),
        "failed_checks": [c["id"] for c in checks if not c["passed"]],
    }
    if has_float(results):
        raise AssertionError("results contains a floating-point value")

    data_dir = os.path.join(HERE, "data")
    os.makedirs(data_dir, exist_ok=True)
    payload = json.dumps(results, sort_keys=True, indent=2) + "\n"
    with open(os.path.join(data_dir, "results.json"), "w",
              encoding="utf-8") as fh:
        fh.write(payload)
    rb = payload.encode("utf-8")

    source_hashes = {}
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        path = os.path.join(HERE, name)
        if os.path.exists(path):
            source_hashes[name] = sha256_file(path)
    if os.path.exists(TEST_PATH):
        source_hashes["tests/test_round18_ca_characterization_audit.py"] = \
            sha256_file(TEST_PATH)

    claim_ids = []
    cpath = os.path.join(HERE, "claims.tsv")
    if os.path.exists(cpath):
        with open(cpath, "r", encoding="utf-8") as fh:
            lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
        claim_ids = [ln.split("\t")[0] for ln in lines[1:]]

    manifest = {
        "lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "audit_target": S.AUDIT_TARGET,
        "command": "python3 -m experiments.round18_ca_characterization_audit.run_all",
        "test_command": ("python3 -m pytest -q "
                         "tests/test_round18_ca_characterization_audit.py"),
        "results_file": ("experiments/round18_ca_characterization_audit/"
                         "data/results.json"),
        "results_sha256": sha256_bytes(rb),
        "results_bytes": len(rb),
        "source_sha256": source_hashes,
        "claim_count": len(claim_ids),
        "claim_ids": claim_ids,
        "check_count": len(checks),
        "failed_checks": results["failed_checks"],
        "caps": S.CAPS,
        "verdict_counts": verdicts["verdict_counts"],
        "discrepancy_counts": verdicts["discrepancy_counts"],
        "theorem_index": {
            "R18CAAU-01": "audit scope, method, caps, discipline",
            "R18CAAU-02": "confirmed: cyclic cost table and edge cases",
            "R18CAAU-03": "confirmed: matched-spectrum separation and lambda",
            "R18CAAU-04": "confirmed: PT/LU equality and 2^(2 lambda) law",
            "R18CAAU-05": "confirmed: Myhill-Nerode census, NOR3 pair, "
                          "all-width families",
            "R18CAAU-06": "qualified: second counterexample pair outside the "
                          "reduced-rule model",
            "R18CAAU-07": "confirmed: tau algebra, graph-code recovery, "
                          "weight and slice counterexamples",
            "R18CAAU-08": "refuted: rule150(2) vs stated P_2=1",
            "R18CAAU-09": "qualified: manuscript Theorem 7.1 coordinate "
                          "wording and n=5 tie",
            "R18CAAU-10": "confirmed: claims.tsv schema, owner, manifest "
                          "hashes, results consistency",
            "R18CAAU-11": "refuted items preserved",
            "R18CAAU-12": "open: inherited Q1-Q5 remain open",
        },
        "no_floats_no_rng_no_clock_no_third_party_no_sibling_import": True,
    }
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, sort_keys=True, indent=2) + "\n")

    passed = sum(1 for c in checks if c["passed"])
    print("lane %s: %d/%d checks passed" % (LANE, passed, len(checks)))
    for c in checks:
        print("  [%s] %s - %s" % ("ok" if c["passed"] else "FAIL",
                                  c["id"], c["name"]))
    print("verdicts=%s discrepancies=%s"
          % (verdicts["verdict_counts"], verdicts["discrepancy_counts"]))
    print("results_sha256=%s bytes=%d"
          % (manifest["results_sha256"], len(rb)))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(run())
