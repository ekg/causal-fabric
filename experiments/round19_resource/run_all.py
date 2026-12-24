"""Deterministic lane runner for ``round19_resource`` (R19RES-)."""

import ast
import hashlib
import json
import os
import sys

from . import sections as S

LANE = "round19_resource"
OWNER = "round19-resource"
ROUND = 19
PREFIX = "R19RES-"
BASE_COMMIT = "03b9fd9"

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TEST_PATH = os.path.join(ROOT, "tests", "test_round19_resource.py")

FORBIDDEN_IMPORTS = {"numpy", "scipy", "random", "sympy", "time", "datetime",
                     "secrets", "statistics", "cmath", "decimal"}
SIBLING_PREFIX = "experiments.round19_"


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    with open(path, "rb") as fh:
        return sha256_bytes(fh.read())


def ast_discipline_report():
    out = []
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py"):
        path = os.path.join(HERE, name)
        with open(path, "r", encoding="utf-8") as fh:
            src = fh.read()
        tree = ast.parse(src)
        float_literals = 0
        bad_imports = []
        sibling_imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                float_literals += 1
            if isinstance(node, ast.Import):
                for al in node.names:
                    root = al.name.split(".")[0]
                    if root in FORBIDDEN_IMPORTS:
                        bad_imports.append(al.name)
                    if al.name.startswith(SIBLING_PREFIX):
                        sibling_imports.append(al.name)
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                root = mod.split(".")[0]
                if root in FORBIDDEN_IMPORTS:
                    bad_imports.append(mod)
                if mod.startswith(SIBLING_PREFIX):
                    sibling_imports.append(mod)
        out.append({
            "file": name,
            "float_literals": float_literals,
            "forbidden_imports": bad_imports,
            "sibling_imports": sibling_imports,
            "ok": float_literals == 0 and not bad_imports and not sibling_imports,
        })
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
    bounds = S.section_bounds()
    tradeoffs = S.section_tradeoffs()
    composition = S.section_composition()
    product = S.section_product()
    amort = S.section_amortization()
    ledger = S.section_ledger()
    sources = S.section_sources()
    discipline = ast_discipline_report()

    checks = []

    def add(cid, name, passed, detail):
        checks.append({"id": cid, "name": name, "passed": bool(passed),
                       "detail": detail})

    add("C01", "declared conventions, resource fields, model variants, caps",
        conventions["no_floats_no_rng_no_clock_no_sibling_import"]
        and bool(conventions["startup_web_search_response_id"])
        and bool(conventions["startup_fetch_response_ids"])
        and all(f in conventions["resource_signature_fields"]
                for f in ("depth", "max_classes", "sum_classes",
                          "comm_product", "local_max_table", "max_span")),
        "BASE/PRODUCT/LOCALITY/LOCAL_CAP/BROADCAST declared; 13 exact "
        "resource fields; startup search/fetch ids recorded")
    add("C02", "cut/interface exact bounds and finite enumerations",
        bounds["all_enumerations_ok"] and bounds["const_behavior_zero_ok"]
        and all(w["meet_refines_F"] for w in bounds["factor_witnesses"])
        and len(bounds["factor_witnesses"]) == 3,
        "%d topology/behavior enumeration rows verified against cut bounds; "
        "q=6 factor witnesses k=1,2,3" % len(bounds["enumeration_rows"]))
    add("C03", "BASE collapse, q-invariance and memory/edge tradeoffs",
        bounds["q_invariance_ok"] and tradeoffs["all_ok"]
        and tradeoffs["q6_detail"][0]["min_comm_product"] == 8
        and tradeoffs["q6_detail"][1]["min_comm_product"] == 6,
        "q=6 M=2 -> Q=8,k=3; M=3 -> Q=6,k=2,sum=5; M=6 -> Q=6,k=1; "
        "behavior class-count invariance checked")
    add("C04", "serial composition calculus and strict counterexample",
        composition["strict_composition_counterexample"]
        and composition["chain_non_refinement"]["id4_chain2_min_vector"]
        ["comm_product"] == 16
        and composition["chain_non_refinement"]["id4_chain3_min_vector"]
        ["comm_product"] == 64,
        "two q=2 steps compose to depth2/edges2/product4 vs direct "
        "depth1/edge1/product2; chains cannot refine")
    add("C05", "PRODUCT exact region and direct-sum non-additivity",
        product["product_exact_match"]
        and all(r["bits_strictly_subadditive"]
                for r in product["direct_sum_rows"])
        and product["q3_pair_comparison"]["direct_less_than_additive_bits"],
        "id2 x id2 product vector exactly equals combine_parallel; tagged "
        "id3 disjoint union q=6 has log2 6 < 2 log2 3")
    add("C06", "repeated execution amortization and regularization",
        amort["all_ok"]
        and all(x["ok"] for x in amort["xor_certificates"]),
        "per-instance bits log2(q) in PRODUCT; shared table T0+kT1 "
        "amortizes to T1; broadcast XOR 1+1/k vs edge-charged 2")
    add("C07", "LOCALITY and LOCAL_CAP finite tradeoff certificates",
        bounds["combine2_local_cap_2_vectors"] == 0
        and bounds["combine2_local_cap_4_vectors"] == 1
        and all(r["chain_attains_depth_lb"]
                for r in tradeoffs["locality_range_table"])
        and _locality_directory_ok(tradeoffs),
        "combine2 local_cap=2 impossible vs cap=4 feasible; line range "
        "table L<=4; q=6,h=2 memory tradeoff factors (6),(2,3),(2,2,2)")
    add("C08", "machine ledger proved/recovered/refuted/open",
        ledger["summary_counts"]["proved"] >= 10
        and ledger["summary_counts"]["recovered"] >= 4
        and ledger["summary_counts"]["refuted"] >= 5
        and ledger["summary_counts"]["open"] >= 4,
        "%d proved, %d recovered, %d refuted, %d open"
        % (ledger["summary_counts"]["proved"],
           ledger["summary_counts"]["recovered"],
           ledger["summary_counts"]["refuted"],
           ledger["summary_counts"]["open"]))
    add("C09", "primary provenance recorded with exact URLs/DOIs/caveats",
        any(s["id"] == "BRAVERMAN_RAO_2011" for s in sources)
        and any(s["id"] == "LENGAUER_TARJAN_1982" for s in sources)
        and any(s["id"] == "ALON_MATIAS_SZEGEDY_1999" for s in sources)
        and any(s["id"] == "WEBSEARCH_STARTUP" for s in sources),
        "Braverman-Rao arXiv:1106.3595v1, Lengauer-Tarjan JACM 1982 via "
        "secondary survey, AMS 1999, Yao 1979, FKN N 1995; all caveated")
    add("C10", "AST discipline: no floats/RNG/clock/third-party/sibling import",
        all(d["ok"] for d in discipline),
        "; ".join("%s float=%d bad=%d sib=%d"
                  % (d["file"], d["float_literals"],
                     len(d["forbidden_imports"]), len(d["sibling_imports"]))
                  for d in discipline))
    add("C11", "no floats in results and machine-readable ledger shape",
        not has_float(bounds) and not has_float(tradeoffs)
        and not has_float(composition) and not has_float(product)
        and not has_float(amort) and not has_float(ledger)
        and ledger["no_unproved_promotion"],
        "recursive no-float walk on all analytical sections")
    add("C12", "manifest hash discipline and lane files present",
        os.path.exists(os.path.join(HERE, "notes.md"))
        and os.path.exists(os.path.join(HERE, "claims.tsv"))
        and os.path.exists(TEST_PATH),
        "notes.md, claims.tsv and lane pytest file present")

    results = {
        "lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "status": "proved" if all(c["passed"] for c in checks) else "check-failures",
        "startup_web_search": {
            "response_ids": [conventions["startup_web_search_response_id"]]
            + conventions["startup_followup_search_response_ids"],
            "fetch_response_ids": conventions["startup_fetch_response_ids"],
        },
        "conventions": conventions,
        "bounds": bounds,
        "tradeoffs": tradeoffs,
        "composition": composition,
        "product": product,
        "amortization": amort,
        "ledger": ledger,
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
    with open(os.path.join(data_dir, "results.json"), "w", encoding="utf-8") as fh:
        fh.write(payload)
    rb = payload.encode("utf-8")

    source_hashes = {}
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        path = os.path.join(HERE, name)
        if os.path.exists(path):
            source_hashes[os.path.join("experiments", LANE, name)] = sha256_file(path)
    if os.path.exists(TEST_PATH):
        source_hashes["tests/test_round19_resource.py"] = sha256_file(TEST_PATH)

    claim_ids = []
    claims_path = os.path.join(HERE, "claims.tsv")
    if os.path.exists(claims_path):
        with open(claims_path, "r", encoding="utf-8") as fh:
            lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
        for ln in lines[1:]:
            claim_ids.append(ln.split("\t")[0])

    manifest = {
        "lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "command": "python3 -m experiments.round19_resource.run_all",
        "test_command": "python3 -m pytest -q tests/test_round19_resource.py",
        "results_file": "experiments/round19_resource/data/results.json",
        "results_sha256": sha256_bytes(rb),
        "results_bytes": len(rb),
        "source_sha256": source_hashes,
        "claim_count": len(claim_ids),
        "claim_ids": claim_ids,
        "check_count": len(checks),
        "failed_checks": results["failed_checks"],
        "caps": S.CAPS,
        "theorem_index": {
            "R19RES-01": "declared models, signatures, caps, provenance",
            "R19RES-02": "cut/interface class-count lower bounds and path monotonicity",
            "R19RES-03": "BASE collapse/star-normal-form and exact q-only region",
            "R19RES-04": "serial composition exact resource calculus and counterexample",
            "R19RES-05": "PRODUCT exact region and direct-sum non-additivity",
            "R19RES-06": "repeated execution amortization and regularization",
            "R19RES-07": "LOCALITY/LOCAL_CAP tradeoff bounds and finite certificates",
            "R19RES-08": "machine ledger, refuted naive claims, open register",
            "R19RES-09": "primary provenance and reproducibility discipline",
        },
        "no_floats_no_rng_no_clock_no_sibling_import": True,
    }
    with open(os.path.join(HERE, "manifest.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, sort_keys=True, indent=2) + "\n")

    passed = sum(1 for c in checks if c["passed"])
    print("lane %s: %d/%d checks passed" % (LANE, passed, len(checks)))
    for c in checks:
        print("  [%s] %s - %s" % ("ok" if c["passed"] else "FAIL", c["id"], c["name"]))
    print("results_sha256=%s bytes=%d" % (manifest["results_sha256"], len(rb)))
    return 0 if passed == len(checks) else 1


def _locality_directory_ok(tradeoffs):
    rows = tradeoffs["locality_memory_tradeoff_q6_h2"]
    feas = [r for r in rows if r["feasible"]]
    return (len(feas) == 3
            and any(not r["feasible"] for r in rows)
            and all(r["witness_meet_separates_q6"] for r in feas)
            and any(r["bit_penalty_vs_qh"]["ratio"] == "16/9" for r in feas)
            and tradeoffs["local_cap_table"][0]["feasible"] is False
            and tradeoffs["local_cap_table"][1]["feasible"] is True)


if __name__ == "__main__":
    sys.exit(run())
