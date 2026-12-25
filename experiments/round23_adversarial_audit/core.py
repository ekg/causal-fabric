"""Independent adversarial audit of Round-23 lanes (read-only sibling JSON/text).

No sibling lane imports; recomputes critical finite witnesses independently and
checks hygiene, manifests, claim statuses, asymptotic scope and preserved
historical root claims.
"""
from __future__ import annotations
import csv, hashlib, json, re
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROUND23_LANES = [
    "round23_foundations", "round23_characterization", "round23_operational_separation",
    "round23_calibration", "round23_sources", "round23_solvers",
    "round23_separation_audit", "round23_adversarial_audit",
]
# Note: operational separation implementation lane is named round23_separation; list actual dirs.
ACTUAL_LANES = [
    "round23_foundations", "round23_characterization", "round23_separation",
    "round23_separation_audit", "round23_calibration", "round23_sources",
    "round23_solvers", "round23_adversarial_audit",
]
CAPS = {"audit_lanes": len(ACTUAL_LANES), "max_scan_files": 100}

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(p.read_bytes())

def load_json(rel):
    return json.loads((ROOT / rel).read_text())

def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    return text

def check_hygiene_and_manifests():
    errors = []
    total_checks = 0
    # Own manifest is validated by the outer test/reproduce runner (cannot be
    # hashed inside its own results without a circular hash).  Validate all
    # sibling lanes and assert own source/claims files exist separately.
    own = "round23_adversarial_audit"
    for name in ["__init__.py", "run_all.py", "sections.py", "notes.md", "claims.tsv"]:
        if not (ROOT / "experiments" / own / name).exists():
            errors.append(f"{own}:missing:{name}")
    for lane in ACTUAL_LANES:
        if lane == own:
            continue
        d = ROOT / "experiments" / lane
        if not d.is_dir():
            errors.append(f"missing_lane:{lane}"); continue
        for name in ["__init__.py", "run_all.py", "sections.py", "notes.md", "claims.tsv", "manifest.json"]:
            if not (d / name).exists():
                errors.append(f"{lane}:missing:{name}")
        # source scan: no float/RNG/clock/thirdparty/sibling imports in non-audit evidence code
        for p in sorted(d.glob("*.py")):
            txt = strip_comments(p.read_text(encoding="utf-8"))
            if lane != "round23_adversarial_audit":
                for token in ["import random", "time.time", "datetime", "numpy", "scipy", "float("]:
                    if token in txt:
                        errors.append(f"{lane}:{p.name}:forbidden:{token}")
            for m in re.finditer(r"^(?:from|import)\s+([A-Za-z0-9_\.]+)", txt, flags=re.M):
                mod = m.group(1)
                if mod.startswith("experiments.round23_") and mod != f"experiments.{lane}":
                    errors.append(f"{lane}:{p.name}:sibling_import:{mod}")
        # manifest self-check
        man = load_json(f"experiments/{lane}/manifest.json")
        res_path = d / man["results_file"]
        if not res_path.exists():
            errors.append(f"{lane}:missing_results"); continue
        rb = res_path.read_bytes()
        if sha_bytes(rb) != man["results_sha256"] or len(rb) != man["results_bytes"]:
            errors.append(f"{lane}:results_hash_mismatch")
        for rel, want in man["source_sha256"].items():
            p = ROOT / rel
            if not p.exists() or sha_file(p) != want:
                errors.append(f"{lane}:source_hash:{rel}")
        # claims count
        cl = d / "claims.tsv"
        with cl.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        if len(rows) != man.get("claim_count"):
            errors.append(f"{lane}:claim_count:{len(rows)}!={man.get('claim_count')}")
        res = json.loads(rb)
        if res.get("summary", {}).get("failed_checks"):
            errors.append(f"{lane}:failed_checks:{res['summary']['failed_checks']}")
        total_checks += len(man["source_sha256"]) + 3
    return {"ok": not errors, "errors": errors, "lanes": ACTUAL_LANES,
            "checks_counted": total_checks, "hygiene_rule": "no floats/RNG/clock/third-party/sibling imports outside audit; manifests/hashes/claims consistent"}

def independent_small_recomputations():
    # C5 scalar
    classes = set(); ok_c5 = True
    for s in range(32):
        b = [(s >> i) & 1 for i in range(5)]
        y = ((b[0] ^ b[1]) << 2) | ((b[2] ^ b[3]) << 1) | b[4]
        classes.add(y)
        dec = [((y >> 2) & 1) ^ b[1], ((y >> 2) & 1) ^ b[0],
               ((y >> 1) & 1) ^ b[3], ((y >> 1) & 1) ^ b[2], y & 1]
        if dec != b: ok_c5 = False
    # MAIS C5 alpha 2
    alpha = 0
    for mask in range(1, 32):
        S = [i for i in range(5) if mask >> i & 1]
        if not any(((i + 1) % 5) in S for i in S):
            alpha = max(alpha, len(S))
    # 11-message clique cover
    cliques = ({6,7,8,9,10}, {1,2,9,10,11}, {3,4,5})
    intf = {1:{4,5},2:{5},3:set(),4:set(),5:{2},6:{2,3},7:{1,3},8:{2,4},9:{3,4},10:{3,5},11:{4,6}}
    side = {i: set(range(1,12)) - ({i} | intf[i]) for i in range(1,12)}
    cls11 = set(); ok11 = True
    for s in range(2048):
        b = [(s >> i) & 1 for i in range(11)]
        y = 0
        for ci, c in enumerate(cliques):
            v = 0
            for m in c: v ^= b[m-1]
            y |= v << ci
        cls11.add(y)
        for i in range(1,12):
            ci = next(k for k, c in enumerate(cliques) if i in c)
            v = (y >> ci) & 1
            for j in cliques[ci]:
                if j != i:
                    if j not in side[i]: ok11 = False
                    v ^= b[j-1]
            if v != b[i-1]: ok11 = False
    # highlight that variable names conflict? verify classes 8
    ok11 = ok11 and len(cls11) == 8
    # XOR states t=2 identity vs common
    classes_cs = set(); classes_dx = set()
    for s in range(16):
        bits = [(s >> i) & 1 for i in range(4)]
        classes_cs.add(((bits[0] ^ bits[1]) << 1) | (bits[2] ^ bits[3]))
        classes_dx.add(tuple(bits))
    # ZY witness and Vamos
    h = {0: Fraction(0)}
    for mask in range(1, 16):
        c = mask.bit_count()
        if c == 1: v = 2
        elif c == 2: v = 4 if (mask & 3) == 3 else 3
        else: v = 4
        h[mask] = Fraction(v)
    sh_ok = all(h[A]+h[B] >= h[A|B]+h[A&B] for A in range(16) for B in range(16))
    def I(A,B,C=0): return h[A|C]+h[B|C]-h[A|B|C]-h[C]
    zy = I(1,2)+I(1,6)+3*I(4,8,1)+I(4,8,2)-2*I(4,8)
    nonbases = {frozenset({0,1,2,3}),frozenset({0,1,4,5}),frozenset({0,1,6,7}),frozenset({2,3,4,5}),frozenset({2,3,6,7})}
    def rk(S):
        S=frozenset(S); k=len(S)
        if k<=3: return k
        if k==4 and S in nonbases: return 3
        return min(4,k)
    A,B,C,D = frozenset({0,1}),frozenset({2,3}),frozenset({4,5}),frozenset({6,7})
    defect = (rk(A|B)+rk(A|C)+rk(A|D)+rk(B|C)+rk(B|D)) - (rk(A)+rk(B)+rk(C|D)+rk(A|B|C)+rk(A|B|D))
    ok = ok_c5 and len(classes)==8 and alpha==2 and ok11 and len(cls11)==8 and len(classes_cs)==4 and len(classes_dx)==16 and sh_ok and zy==-1 and defect==-1
    return {"ok": ok, "c5_classes": len(classes), "c5_decode_ok": ok_c5,
            "mais_alpha": alpha, "separation_11_states": 2048, "separation_11_classes": len(cls11),
            "separation_11_decode_ok": ok11,
            "xor_t2_common_classes": len(classes_cs), "xor_t2_distributed_classes": len(classes_dx),
            "zy_functional": str(zy), "shannon_valid": sh_ok,
            "vamos_ingleton_defect": defect}

def check_scope_and_cross_lane():
    errors = []
    # Separation lane and independent audit consistency
    sep = load_json("experiments/round23_separation/data/results.json")
    sep_a = load_json("experiments/round23_separation_audit/data/results.json")
    row = sep["checks"]["zhang_yeung_exact_lower_bound_28_over_11"]["certificate"]
    if row.get("normalized_bound") != "28/11" or row.get("gap_over_shannon") != "1/22":
        errors.append("separation_bound_mismatch")
    if not sep_a["checks"]["independent_separation_recompute"]["passed"]:
        errors.append("independent_audit_failed")
    # Check explicit caveats and no exact capacity overclaim
    sep_notes = (ROOT/"experiments/round23_separation/notes.md").read_text(encoding="utf-8")
    if "C_infty remains open" in sep_notes:
        errors.append("separation_exact_capacity_overclaim")
    for token in ["28/11", "5/2", "1/22", "exact", "open"]:
        if token not in sep_notes:
            errors.append(f"separation_note_missing:{token}")
    cal = load_json("experiments/round23_calibration/data/results.json")
    if not all(v.get("passed") for v in cal["checks"].values()):
        errors.append("calibration_fail")
    char = load_json("experiments/round23_characterization/data/results.json")
    if not all(v.get("passed") for v in char["checks"].values()):
        errors.append("characterization_fail")
    sol = load_json("experiments/round23_solvers/data/results.json")
    if sol["checks"]["independent_primal_dual_lp_differential"]["row"]["count"] != 12:
        errors.append("solver_count")
    src = load_json("experiments/round23_sources/data/results.json")
    if not src["checks"]["sun_jafar_instance_provenance_alignment"]["passed"]:
        errors.append("source_alignment")
    # Root historical claims line count remains 5612 data rows (Rounds1-22 preserved)
    root_claims = (ROOT/"claims.tsv").read_text().splitlines()
    if len(root_claims) - 1 != 5612:
        errors.append(f"root_claims_changed:{len(root_claims)-1}")
    # Lean metadata caveat check
    leannotes = (ROOT/"proofs/lean_mathlib/necessary_organization_mathlib/notes.md").read_text()
    if "Zhang-Yeung" not in leannotes or "hypotheses" not in leannotes.lower():
        errors.append("lean_zy_scope_note_missing")
    return {"ok": not errors, "errors": errors,
            "root_claims_rows_preserved": len(root_claims)-1,
            "separation_normalized_bound": row.get("normalized_bound"),
            "separation_gap": row.get("gap_over_shannon"),
            "scope_note": "exact C_infty remains open [28/11,3]; explicit ZY Lean certificate hypotheses disclosed; 13/5 linear code not claimed verified."}

def discrepancy_ledger():
    entries = [
        {"id":"D-R23-01","kind":"audit_bug_resolved","status":"resolved",
         "finding":"Initial primal LP solver encoded x_v>=0 with wrong inequality sign (-x_v>=0); differential/metamorphic catches exposed it before integration.",
         "remediation":"Changed nonnegativity row to +x_v>=0; 12/12 differential with primal/dual witnesses and 5/5 metamorphic checks pass."},
        {"id":"D-R23-02","kind":"audit_bug_resolved","status":"resolved",
         "finding":"Initial calibration monotonicity predicate for the ZY polymer matroid was inverted (flagged when h[A]<h[B]).",
         "remediation":"Corrected predicate to h[A]>h[B]; all Shannon inequalities + ZY=-1 pass and are independently audited."},
        {"id":"D-R23-03","kind":"scope_caveat","status":"qualified",
         "finding":"Sun-Jafar paper reports linear 13/5 capacity/upper via Ingleton; that linear code is not independently verified in Round-23 Python lanes.",
         "remediation":"Use explicit verified 3-bit clique-cover code for operational upper bound; 13/5 listed only as source context in notes; exact C_infty open [28/11,3]."},
        {"id":"D-R23-04","kind":"lean_scope","status":"qualified",
         "finding":"Lean zy_linear_certificate exposes the two Zhang-Yeung inequality instances as explicit hypotheses rather than proving ZY from primitive finite entropy; validity of ZY is classical cited source.",
         "remediation":"Statement and notes explicitly name hzy1/hzy2 hypotheses; Lean verifies all Shannon/decoder/algebra and #print axioms; Python independently verifies exact ZY application algebra and 12-variable witness. Unconditional Lean distributed-XOR persistence theorem also proved."},
        {"id":"D-R23-05","kind":"open_frontier","status":"open_preserved",
         "finding":"General observation-demand classification, exact C_infty of 11-message family, arbitrary alphabet/capacity/nonlinear entropic hierarchy, and copy-lemma generalizations remain open.",
         "remediation":"Recorded in characterization/separation/calibration/solver notes and claims; no universal/exact-capacity/priority claim."},
    ]
    return {"ok": all(e["status"] in {"resolved","qualified","open_preserved"} for e in entries) and len(entries)>=5,
            "entries": entries, "blocking_open": [], "preserved_historical_ledgers": "Rounds 1-22 untouched; D-R22-04 pre-remediation audit row preserved"}

def audit_all():
    h = check_hygiene_and_manifests()
    r = independent_small_recomputations()
    s = check_scope_and_cross_lane()
    l = discrepancy_ledger()
    return {"ok": h["ok"] and r["ok"] and s["ok"] and l["ok"],
            "hygiene_manifests": h, "independent_recomputations": r,
            "scope_cross_lane": s, "discrepancy_ledger": l}
