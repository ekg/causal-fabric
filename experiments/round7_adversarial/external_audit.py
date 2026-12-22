"""Read-only snapshot and bounded smoke audit of sibling Round-7 worktrees.

This module is run manually (``python3 -m experiments.round7_adversarial.external_audit``)
to regenerate ``external_spot_checks.json``.  It only reads sibling files and
runs short pure-function subprocesses with ``PYTHONDONTWRITEBYTECODE=1``; it
never writes to a sibling worktree.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
WORKTREE_ROOT = HERE.parents[1]
PARENT_DIR = WORKTREE_ROOT.parent

LANE_BRANCH_TAGS = {
    "lane1_clockfree_theory": "round7-l1-clockfree-theory",
    "lane2_clockfree_models": "round7-l2-clockfree-models",
    "lane3_lean_clockfree": "round7-l3-lean-clockfree",
    "lane4_compressed_theory": "round7-l4-compressed-theory",
    "lane5_slp_algorithms": "round7-l5-slp-algorithms",
    "lane6_nonlinear_screen": "round7-l6-nonlinear-screen",
    "lane7_hardness": "round7-l7-hardness",
    "lane8_source": "round7-l8-source",
    "lane10_goal_bench": "round7-l10-goal-bench",
}


def git_branch(worktree: Path) -> str:
    try:
        return subprocess.run(
            ["git", "-C", str(worktree), "branch", "--show-current"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        ).stdout.strip()
    except Exception:
        return ""


def find_sibling_worktrees() -> dict[str, Path]:
    found: dict[str, Path] = {}
    if not PARENT_DIR.exists():
        return found
    for child in sorted(PARENT_DIR.iterdir()):
        if not child.is_dir() or not child.name.startswith("pi-worktree-"):
            continue
        branch = git_branch(child)
        for lane, tag in LANE_BRANCH_TAGS.items():
            if tag in branch:
                found[lane] = child
    return found


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot_lane(worktree: Path, branch: str) -> dict[str, Any]:
    files: dict[str, str] = {}
    exp = worktree / "experiments"
    if exp.exists():
        for path in sorted(exp.glob("round7*/*")):
            if path.is_file() and "__pycache__" not in str(path):
                files[str(path.relative_to(worktree))] = sha256(path)
        for path in sorted(exp.glob("round7*/data/*")):
            if path.is_file():
                files[str(path.relative_to(worktree))] = sha256(path)
    tests = worktree / "tests"
    if tests.exists():
        for path in sorted(tests.glob("test_round7*.py")):
            if path.is_file():
                files[str(path.relative_to(worktree))] = sha256(path)
    commit = ""
    try:
        commit = subprocess.run(
            ["git", "-C", str(worktree), "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        ).stdout.strip()
    except Exception:
        pass
    return {"branch": branch, "worktree": worktree.name, "commit": commit, "files": files}


def run_sibling_json(worktree: Path, code: str, timeout: int = 20) -> dict[str, Any]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        proc = subprocess.run(
            [sys.executable, "-c", code],
            cwd=str(worktree),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "timeout"}
    if proc.returncode != 0:
        return {"ok": False, "returncode": proc.returncode, "stderr": proc.stderr[-1000:]}
    text = proc.stdout.strip()
    try:
        return {"ok": True, "data": json.loads(text.splitlines()[-1])}
    except Exception as exc:
        return {"ok": False, "error": f"json parse: {exc}", "stdout": text[-1000:]}


def lane1_spot_check(worktree: Path) -> dict[str, Any]:
    code = r'''
import json
from experiments.round7_clockfree_theory import core
T=4
clk=core.clock_source(T)
cost=core.process_cost(clk,T)
s3=core.search_phase_sources(3,3)["min_states"]
s4=core.search_phase_sources(4,4)["min_states"]
print(json.dumps({
  "T":4,
  "clock_states":len(clk.states),
  "clock_transition_entries":len(clk.transition),
  "cost_states_le_h":cost["states_le_h"],
  "cost_state_bits":cost["state_bits"],
  "cost_table_entries":cost["table_entries"],
  "search_min_states_T3_max3":s3,
  "search_min_states_T4_max4":s4,
}))
'''
    return run_sibling_json(worktree, code, timeout=15)


def lane2_spot_check(worktree: Path) -> dict[str, Any]:
    code = r'''
import json
from experiments.round7_clockfree_models import core
rep=core.clock_port_report(tuple(range(4)), tuple(range(4)))
print(json.dumps({
  "clock_alphabet_size":rep["clock_alphabet_size"],
  "phase_generator_states":rep["phase_generator"]["states"],
  "phase_generator_state_bits":rep["phase_generator"]["state_bits"],
  "phase_generator_program_entries":rep["phase_generator"]["program_entries"],
  "clock_stream_info_bits":rep["clock_stream_info_bits"],
}))
'''
    return run_sibling_json(worktree, code, timeout=15)


def lane5_spot_check(worktree: Path) -> dict[str, Any]:
    code = r'''
import json, itertools
from experiments.round7_slp_algorithms import core as c

def inf_cone(rule, word, T, i):
    arr=[word[j] if 0<=j<len(word) else 0 for j in range(i-T, i+T+1)]
    for _ in range(T):
        arr=[(rule>>(4*arr[k-1]+2*arr[k]+arr[k+1]))&1 for k in range(1,len(arr)-1)]
    return arr[0]

def ring_evolve(rule, word, T):
    n=len(word); cur=list(word)
    for _ in range(T):
        cur=[(rule>>(4*cur[(i-1)%n]+2*cur[i]+cur[(i+1)%n]))&1 for i in range(n)]
    return cur

checks=0; fails=[]
for H in (0,1,2):
    N=1<<H
    for word in itertools.product((0,1), repeat=N):
        slp=c.canonical_dyadic_from_word(word)
        for rule in c.AFFINE_RULES:
            for T in (0,1,2,3,5,8,17):
                row=ring_evolve(rule,word,T)
                for i in range(N):
                    got=c.predict_dyadic(slp,rule,T,i,model="ring")["bit"]
                    checks+=1
                    if got!=row[i] and len(fails)<8: fails.append(["ring",H,word,rule,T,i,got,row[i]])
                for i in sorted({-N-1,-1,0,N-1,N,N//2}):
                    want=inf_cone(rule,word,T,i)
                    got=c.predict_dyadic(slp,rule,T,i,model="infinite")["bit"]
                    checks+=1
                    if got!=want and len(fails)<8: fails.append(["inf",H,word,rule,T,i,got,want])
# Huge T ring check against known algebra.
g=c.canonical_dyadic_from_word((1,0,1,0))
res90=c.predict_dyadic(g,90,1<<20,0,model="ring")
res150=c.predict_dyadic(g,150,1<<20,0,model="ring")
# Non-dyadic reject, non-affine reject.
nd=c.slp_from_word((1,0,1))
try:
    c.predict_dyadic(nd,90,3,0,model="ring")
    nd_reject=False
except ValueError:
    nd_reject=True
try:
    c.predict_dyadic(g,30,1,0,model="ring")
    na_reject=False
except c.NotAffineRuleError:
    na_reject=True
print(json.dumps({
  "checks":checks,
  "fails":fails,
  "huge_T_rule90_linear_bit":res90["linear_bit"],
  "huge_T_rule150_bit":res150["bit"],
  "nondyadic_rejected":nd_reject,
  "nonaffine_rejected":na_reject,
}))
'''
    return run_sibling_json(worktree, code, timeout=20)


def lane6_spot_check(worktree: Path) -> dict[str, Any]:
    code = r'''
import json
from experiments.round7_nonlinear_screen import structure as S
from experiments.round7_nonlinear_screen import rules as R
named=[32,128,136,160,192,238,250,251,252,254]
specs={str(r): S.derive_window_spec(r,4) for r in named}
rels=S.find_shift_relations(max_total=4)
rel_rules=sorted(rels)
rel_nonlin=[r for r in rel_rules if not R.is_affine(r)]
# Truth/degree checks for focus rules.
focus={}
for r in (30,110,128,32,251):
    focus[str(r)]={"affine":R.is_affine(r),"anf_degree":R.anf_degree(r)}
print(json.dumps({
  "window_specs":specs,
  "relation_count_max_total4":len(rel_rules),
  "relation_nonlinear_count":len(rel_nonlin),
  "relation_rules":rel_rules[:10],
  "focus":focus,
}))
'''
    return run_sibling_json(worktree, code, timeout=20)


def lane7_spot_check(worktree: Path) -> dict[str, Any]:
    code = r'''
import json
from experiments.round7_hardness import core as c
from experiments.round7_hardness import checks
row=(1,0,0,1,1,1,0,1)
slp=c.SLP(); root=slp.from_word(row,balanced=True)
stats=slp.program_bits(root)
res=c.cone_query_from_slp(slp,root,len(row),110,3,2)
ring=c.evolve_ring(row,110,2)
guard=checks.check_structural_guards()
print(json.dumps({
  "orbit110":list(c.rule_orbit(110)),
  "orbit30":list(c.rule_orbit(30)),
  "linear_rules":[r for r in range(256) if c.is_linear_rule(r)],
  "affine_count":sum(1 for r in range(256) if c.is_affine_rule(r)),
  "slp_nodes":stats["nodes"],
  "slp_depth":stats["depth_nodes"],
  "cone_value":res[0],
  "direct_ring_value":(ring[3] if False else c.evolve_ring(row,110,2)[3]),
  "structural_guard_failures":guard["failure_count"],
  "lift_small":c.lift_arithmetic(2,4,4,2),
}))
'''
    return run_sibling_json(worktree, code, timeout=20)


def lane10_spot_check(worktree: Path) -> dict[str, Any]:
    code = r'''
import json
from experiments.round7_goal_bench import ca
prof=ca.additive_support_profile(3072,150,1023)
prof90=ca.additive_support_profile(3072,90,1023)
print(json.dumps({
  "rule150_support_k10":prof["support_size"],
  "rule90_support_k10":prof90["support_size"],
  "cone_evals_8_5":ca.cone_rule_evals(8,5),
  "cone_base_8_5":ca.cone_base_queries(8,5),
  "rule128_class_label":ca.RULE_INFO[128]["class"],
  "rule128_D":ca.RULE_INFO[128]["D"],
  "D_rule60":ca.RULE_INFO[60]["D"],
  "D_rule90":ca.RULE_INFO[90]["D"],
  "D_rule102":ca.RULE_INFO[102]["D"],
  "rule_eval_15_000":ca.rule_eval(15,0,0,0),
  "rule_eval_15_100":ca.rule_eval(15,1,0,0),
}))
'''
    return run_sibling_json(worktree, code, timeout=15)


def build_external_report() -> dict[str, Any]:
    worktrees = find_sibling_worktrees()
    snapshot: dict[str, Any] = {}
    for lane, wt in worktrees.items():
        snapshot[lane] = snapshot_lane(wt, git_branch(wt))

    spot_results: dict[str, Any] = {}
    if "lane1_clockfree_theory" in worktrees:
        spot_results["lane1"] = lane1_spot_check(worktrees["lane1_clockfree_theory"])
    if "lane2_clockfree_models" in worktrees:
        spot_results["lane2"] = lane2_spot_check(worktrees["lane2_clockfree_models"])
    if "lane5_slp_algorithms" in worktrees:
        spot_results["lane5"] = lane5_spot_check(worktrees["lane5_slp_algorithms"])
    if "lane6_nonlinear_screen" in worktrees:
        spot_results["lane6"] = lane6_spot_check(worktrees["lane6_nonlinear_screen"])
    if "lane7_hardness" in worktrees:
        spot_results["lane7"] = lane7_spot_check(worktrees["lane7_hardness"])
    if "lane10_goal_bench" in worktrees:
        spot_results["lane10"] = lane10_spot_check(worktrees["lane10_goal_bench"])

    # Independent cross-checks derived in our own lane (no sibling import).
    independent = {
        "lane1_clock_source_T4_expected_states": 5,
        "lane1_clock_source_T4_expected_bits": 3,
        "lane2_phase_generator_T4_states": 4,
        "lane2_phase_generator_T4_bits": 2,
        "clock_cost_T_plus_1_vs_T_discrepancy_T_values_1_to_8": [1, 2, 4, 8],
        "rule150_support_sequence_k1_to_10": [3, 5, 11, 21, 43, 85, 171, 341, 683, 1365],
        "rule60_90_102_dense_support_k10": 1024,
        "cone_E_8_5": 24,
        "cone_B_8_5": 8,
        "local_constant_map_rules_T2": [0, 8, 64, 239, 253, 255],
        "small_ring_N4_extra_constant_rules_T2": [90, 128, 165, 254],
        "small_ring_N5_extra_constant_rules_T2": [128, 254],
        "rule128_all_one_fixed_not_nilpotent": True,
        "open_fixed_zero_vs_infinite_zero_background_rule15_T2": {
            "open_fixed_zero": 1,
            "infinite_zero_bg": 0,
        },
        "decision_tree_depth_histogram": {"0": 2, "1": 6, "2": 54, "3": 194},
        "monotone_unate_self_dual_counts": {"monotone": 20, "unate": 104, "self_dual": 16},
    }

    findings = [
        {
            "id": "F1_clock_source_convention_split",
            "finding": "Lane 1 charges the acyclic one-shot phase source as T+1 states / ceil log2(T+1) bits, while lane 2 clock_port_report uses T states / ceil log2(T) bits. Both are internally consistent under their stated conventions: T+1 is minimal for exact prefix trace language quiescent at T; T states suffice for cyclic/holding sources (and for closed-loop products whose environment blocks after T). Bit charges differ at T=1,2,4,8,...; e.g. T=4 is 3 bits vs 2 bits.",
            "evidence": "experiments/round7_adversarial/clockfree_audit.py::clock_source_minimality_audit; sibling spot checks lane1/lane2",
        },
        {
            "id": "F2_quiescence_definition_gap",
            "finding": "Lane 1 quiescence is partial 'no enabled events' (table entries 0 for a one-state halt); lane 2 quiescence is total absorbing constant-output state (|A|*|C| entries and nonempty constant output stream). Same state count, different suchness observable/output language and table entries. Cross-lane cost comparisons must declare which quiescence semantics is used.",
            "evidence": "experiments/round7_adversarial/clockfree_audit.py::blocking_quiescence_audit",
        },
        {
            "id": "F3_open_boundary_vs_infinite_line",
            "finding": "A fixed-zero open boundary and an infinite line whose initial row is zero outside [0,N) are different models: in the latter, affine rules with constant term do not preserve finite support (rule 15 takes an all-zero line to all-ones in one step and back in two; rule 51 likewise). The naive Frobenius offset formula with out-of-range terms dropped already fails at N=2, T=2, rule 90, x=1 (want 1, naive 0) for the open fixed-zero model because finite-boundary shifts do not commute. Lane 5 explicitly separates ring/infinite/open models and correctly handles the affine constant background.",
            "evidence": "experiments/round7_adversarial/slp_audit.py::additive_formula_audit.open_boundary_naive_truncation and ::boundary_model_audit; lane5 C7",
        },
        {
            "id": "F4_rule128_label_and_small_ring_constancy",
            "finding": "Rule 128 is AND-cone and is not nilpotent: both all-zero and all-one states are fixed; its lane-10 internal RULE_INFO class label 'nonlinear_nilpotent' is misleading. Lane 4's 'exactly six rules become spatially constant by T=2' holds for local maps/infinite line or rings with N>2T+1 (six: 0,8,64,239,253,255), but fails on small rings: at T=2, N=4 adds {90,128,165,254}; N=5 adds {128,254}; N=3 has 64 such rules.",
            "evidence": "experiments/round7_adversarial/nonlinear_audit.py::spatial_constancy_audit; slp_audit.py::closed_form_and_support_audit; lane10 RULE_INFO spot check",
        },
        {
            "id": "F5_dyadic_algorithm_scope",
            "finding": "Lane 5's polynomial-in-(g,H,log T) 4x4-matrix query is restricted to canonical dyadic grammars (root length 2^H and every cat exactly equal power-of-two halves). Arbitrary SLPs (including non-power-of-two ring widths or unbalanced grammars) fall back to Frobenius term enumeration, whose explicit support 2^popcount(T) can equal T+1=2^L at T=2^L-1; no poly(g,logN,logT) claim for arbitrary SLP follows from the dyadic path. Bounded smoke checks of lane 5 predict_dyadic on all dyadic rows H<=2 x 16 affine rules x T<=17 (ring and infinite) found 0 mismatches.",
            "evidence": "experiments/round7_adversarial/slp_audit.py::frobenius_slp_query_audit; external_audit.py spot check lane5",
        },
        {
            "id": "F6_hardness_claims_conditional",
            "finding": "Lane 7's M4 Rule-110 EXPTIME-hardness is conditional on unverified hypothesis H1 (glider-level compiler uniformity/phase/succinct target computability). No unconditional EXPTIME-hardness is asserted; unconditional M1-M2 P-completeness rests on cited Neary-Woods P-completeness plus local explicit->SLP/window reductions. Rule 30 has no reduction. Fixed-rule vs rule-as-input differ only by an 8-bit constant lookup for ECA; a toy two-rule system shows rule-as-answer reductions cannot substitute for fixed-rule constructions.",
            "evidence": "experiments/round7_adversarial/hardness_audit.py::all_hardness_audits; lane7 notes/claims",
        },
        {
            "id": "F7_affine_orbit_literal_formula_padding",
            "finding": "For affine complement literal rules (e.g. 15,51,85) on the infinite zero-background line, output outside the initial support is not zero when T mod 2 = 1; only the w0 argument is zero-padded. Lane 4's phrasing 'zero padding outside [0,N-1]' is correct if read as w0 padding plus the xor(T mod2) term, but would be wrong if read as zero output padding; our rule-15 boundary audit gives the exact separation at T=2.",
            "evidence": "experiments/round7_adversarial/slp_audit.py::boundary_model_audit; hardness_audit.py rule_as_answer_toy",
        },
    ]

    return {
        "audit_lane": "round7_adversarial",
        "snapshot_note": "Read-only snapshot of sibling Round-7 worktrees at audit time. Hash records exact files read; spot checks used pure functions under PYTHONDONTWRITEBYTECODE=1 with bounded inputs; no sibling file was modified.",
        "sibling_snapshot": snapshot,
        "spot_check_results": spot_results,
        "independent_cross_checks": independent,
        "discrepancies_and_findings": findings,
    }


def main() -> int:
    report = build_external_report()
    out = HERE / "external_spot_checks.json"
    out.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    print(f"wrote {out} with {len(report['sibling_snapshot'])} sibling worktrees")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
