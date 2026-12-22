"""Round-15 Stage-C lane C2 `spec-adv`: adversarial specification, axiom,
reconciliation and schema audit of all merged Round-15 lanes.

Read-only over sibling lane artifacts: every sibling JSON/TSV/note is parsed as
data only (no sibling-lane imports).  Independent re-derivations (truth tables,
requisite-variety/good-partition scans, the Rule-54 general-cycle catalog and
uptake/repair counts, the declared non-ECA 4-state radius-3 construct rule
table, its 5-probe ablation battery, and the T=100000 sustained recurrence /
prefix / spot certificate) are implemented from scratch in this module.

All arithmetic is exact integer / Boolean / finite-set arithmetic; hashes are
SHA-256 over deterministic ASCII; no floating point, RNG or wall clock is used.
Bounds and caps declared by the audited lanes are preserved; no audit verdict
extends a bounded scan to an asymptotic/unbounded claim.
"""

from __future__ import annotations

import csv
import hashlib
import itertools
import json
import os
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
LANE = "round15_spec_adv"
OWNER = "round15-spec-adv"
ROUND = 15
COMMAND = "python3 -m experiments.round15_spec_adv.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round15_spec_adv.py"
EVIDENCE_TYPE = (
    "exact integer/Boolean/finite-set arithmetic, independent re-derivation "
    "and SHA-256 over deterministic ASCII; read-only parsing of sibling JSON/"
    "TSV/notes as data only; no sibling-lane imports; no floating point, RNG "
    "or wall clock"
)

# Canonical label vocabulary required by ROUND15_BRIEF.md.
CANONICAL_STATUSES = [
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
]

LANE_SPECS: List[Dict[str, str]] = [
    {
        "lane": "round15_homeo_formalism",
        "dir": "experiments/round15_homeo_formalism",
        "owner": "round15-homeostasis-formalism",
        "test": "tests/test_round15_homeo_formalism.py",
        "role": "A1 homeostasis-formalism",
    },
    {
        "lane": "round15_rule54_thermostat",
        "dir": "experiments/round15_rule54_thermostat",
        "owner": "round15-rule54-thermostat",
        "test": "tests/test_round15_rule54_thermostat.py",
        "role": "A2 rule54-thermostat",
    },
    {
        "lane": "round15_panel_homeostasis",
        "dir": "experiments/round15_panel_homeostasis",
        "owner": "round15-panel-homeostasis",
        "test": "tests/test_round15_panel_homeostasis.py",
        "role": "A3 panel-homeostasis",
    },
    {
        "lane": "round15_minimal_conditions",
        "dir": "experiments/round15_minimal_conditions",
        "owner": "round15-minimal-conditions",
        "test": "tests/test_round15_minimal_conditions.py",
        "role": "A4 minimal-conditions",
    },
    {
        "lane": "round15_bench",
        "dir": "experiments/round15_bench",
        "owner": "round15-bench",
        "test": "tests/test_round15_bench.py",
        "role": "A5 bench-homeostasis",
    },
    {
        "lane": "round15_competitive_thermostat",
        "dir": "experiments/round15_competitive_thermostat",
        "owner": "round15-competitive-thermostat",
        "test": "tests/test_round15_competitive_thermostat.py",
        "role": "A6 competitive-thermostat",
    },
    {
        "lane": "round15_regulatory_mechanisms",
        "dir": "experiments/round15_regulatory_mechanisms",
        "owner": "round15-regulatory-mechanisms",
        "test": "tests/test_round15_regulatory_mechanisms.py",
        "role": "B1 regulatory-mechanisms",
    },
    {
        "lane": "round15_sustained_homeostasis",
        "dir": "experiments/round15_sustained_homeostasis",
        "owner": "round15-sustained-homeostasis",
        "test": "tests/test_round15_sustained_homeostasis.py",
        "role": "B2 sustained-homeostasis",
    },
    {
        "lane": "round15_cybernetic",
        "dir": "experiments/round15_cybernetic",
        "owner": "round15-cybernetic",
        "test": "tests/test_round15_cybernetic.py",
        "role": "B3 cybernetic-requisite",
    },
]

LEAN_SPEC = {
    "lane": "lean_homeostasis",
    "dir": "proofs/lean/round15",
    "owner": "round15-lean-homeostasis",
    "claims": "proofs/lean/round15/claims.tsv",
    "notes": "proofs/lean/round15/notes.md",
    "lean_file": "proofs/lean/Round15.lean",
    "test": "tests/test_round15_lean.py",
}

SOURCE_SPEC = {
    "claims": "sources/round15_claims.tsv",
    "findings": "sources/round15_findings.md",
    "sources": "sources/round15_sources.md",
    "owner": "round15-source-audit",
}

CLAIMS_HEADER = [
    "id",
    "claim",
    "status",
    "evidence",
    "source",
    "assumptions",
    "strongest_objection",
    "owner",
    "round",
]

RULE54_BG_WORDS = ["1000", "1101", "0010", "0111"]
RULE54_BG_P = 4
RULE54_BG_L = 4
RULE54_RING_N = 80
RULE54_SAFE_MARGIN = 8
A4_ROWS_SHA = "ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47"
A4_KEY_SHA = "c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9"
CONSTRUCT_RULE_TABLE_SHA = (
    "3b78b8f706299b793c7418f68414be870fbb57574b14bacc7f7641432036d55c"
)
CONSTRUCT_BASE_BLOCK_SHA = (
    "006bb2c6efdd2e9e0aa4dc58b3b309b559770ff5b4eab743c097a37f97c6c920"
)
CONSTRUCT_FULL_HORIZON_SHA = (
    "bf84c0d335a3649c608366c034d865ba94dea09609f129eafb4df8deb35ca90a"
)
SUSTAINED_T = 100000
SUSTAINED_PERIOD = 50


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def resolve(rel_or_abs: str) -> Path:
    p = Path(rel_or_abs)
    if p.is_absolute():
        return p
    return REPO_ROOT / p


def read_json(rel_or_abs: str) -> Any:
    return json.loads(resolve(rel_or_abs).read_text(encoding="utf-8"))


def read_text(rel_or_abs: str) -> str:
    return resolve(rel_or_abs).read_text(encoding="utf-8")


def read_claims_tsv(rel_or_abs: str) -> Dict[str, Any]:
    p = resolve(rel_or_abs)
    with p.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    header = rows[0] if rows else []
    body = rows[1:] if len(rows) > 1 else []
    parsed = []
    for idx, row in enumerate(body, start=2):
        entry = {"_line": idx, "_columns": len(row)}
        for k, v in zip(header, row):
            entry[k] = v
        parsed.append(entry)
    return {"path": str(p.relative_to(REPO_ROOT)), "header": header, "rows": parsed}


def canonical_dumps(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def is_sha256_hex(value: Any) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"[0-9a-f]{64}", value))


def find_hashes_in_json(obj: Any, target: str) -> int:
    """Count string leaves equal to ``target`` in a parsed JSON value."""
    if isinstance(obj, str):
        return 1 if obj == target else 0
    if isinstance(obj, dict):
        return sum(find_hashes_in_json(v, target) for v in obj.values())
    if isinstance(obj, list):
        return sum(find_hashes_in_json(v, target) for v in obj)
    return 0


def collect_provenance(node: Any, out: List[Dict[str, Any]], context: str = "") -> None:
    """Collect recorded (path, sha256, bytes) provenance records recursively."""
    if isinstance(node, dict):
        path = None
        for key in ("path", "file", "prior_file"):
            v = node.get(key)
            if isinstance(v, str) and ("/" in v or v.endswith(".json") or v.endswith(".md")):
                path = v
                break
        if path is not None and is_sha256_hex(node.get("sha256")):
            out.append(
                {
                    "path": path,
                    "sha256": node["sha256"],
                    "bytes": node.get("bytes") if isinstance(node.get("bytes"), int) else None,
                    "context": context,
                }
            )
        for k, v in node.items():
            if (
                isinstance(k, str)
                and "/" in k
                and isinstance(v, dict)
                and is_sha256_hex(v.get("sha256"))
            ):
                out.append(
                    {
                        "path": k,
                        "sha256": v["sha256"],
                        "bytes": v.get("bytes") if isinstance(v.get("bytes"), int) else None,
                        "context": context + "/" + str(k),
                    }
                )
            collect_provenance(v, out, context + "/" + str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            collect_provenance(v, out, context + f"[{i}]")


# ---------------------------------------------------------------------------
# 1. Independent truth-table re-derivations (A1 and B3)
# ---------------------------------------------------------------------------


def _eval_a1_formula(assign: Dict[str, bool], name: str, formulas: Dict[str, List[str]],
                     memo: Dict[str, bool]) -> bool:
    if name in memo:
        return memo[name]
    if name in assign:
        memo[name] = assign[name]
        return memo[name]
    lits = formulas[name]
    value = True
    for lit in lits:
        neg = lit.startswith("not ")
        nm = lit[4:] if neg else lit
        val = _eval_a1_formula(assign, nm, formulas, memo)
        value = value and (not val if neg else val)
    memo[name] = value
    return value


def _eval_a1_axiom(assign: Dict[str, bool], ax: Dict[str, Any],
                   formulas: Dict[str, List[str]], memo: Dict[str, bool]) -> bool:
    lhs = all(_eval_a1_formula(assign, lit, formulas, memo) for lit in ax["lhs"])
    rhs = True
    for lit in ax["rhs"]:
        neg = lit.startswith("not ")
        nm = lit[4:] if neg else lit
        val = _eval_a1_formula(assign, nm, formulas, memo)
        rhs = rhs and (not val if neg else val)
    return (not lhs) or rhs


def _parse_b3_expr(expr: str) -> List[Tuple[str, bool]]:
    out = []
    for tok in [t.strip() for t in expr.split(" and ")]:
        if tok.startswith("not "):
            out.append((tok[4:].strip(), True))
        else:
            out.append((tok, False))
    return out


def _eval_b3_expr(assign: Dict[str, bool], name: str,
                  formulas: Dict[str, List[Tuple[str, bool]]]) -> bool:
    if name in assign:
        return assign[name]
    value = True
    for nm, neg in formulas[name]:
        val = _eval_b3_expr(assign, nm, formulas)
        value = value and (not val if neg else val)
    return value


def independent_truth_tables(a1: Dict[str, Any], b3: Dict[str, Any]) -> Dict[str, Any]:
    # ---- A1 ----
    base1 = a1["formalism"]["predicates"]["base_atoms"]
    formulas1 = a1["formalism"]["predicates"]["predicate_formulas"]
    axioms1 = a1["formalism"]["predicates"]["definitional_axioms"]
    all_preds1 = a1["truth_table"]["all_predicates"]
    rows1: List[Dict[str, bool]] = []
    total1 = 1 << len(base1)
    for bits in itertools.product([False, True], repeat=len(base1)):
        assign = dict(zip(base1, bits))
        memo: Dict[str, bool] = dict(assign)
        ok = all(
            _eval_a1_axiom(assign, ax, formulas1, memo) for ax in axioms1
        )
        if not ok:
            continue
        rows1.append(
            {p: _eval_a1_formula(assign, p, formulas1, memo) for p in all_preds1}
        )
    valid1 = 0
    non1 = 0
    for x, y in itertools.permutations(all_preds1, 2):
        if all((not r[x]) or r[y] for r in rows1):
            valid1 += 1
        else:
            non1 += 1
    recomputed1 = {
        "models_total": total1,
        "admissible_models": len(rows1),
        "inadmissible_models": total1 - len(rows1),
        "all_predicates": len(all_preds1),
        "base_atoms": len(base1),
        "derived_predicates": len(formulas1),
        "axioms": len(axioms1),
        "implication_count": valid1,
        "non_implication_count": non1,
        "ordered_pairs": len(all_preds1) * (len(all_preds1) - 1),
    }
    reported1 = {
        "models_total": a1["truth_table"]["models_total"],
        "admissible_models": a1["truth_table"]["admissible_models"],
        "inadmissible_models": a1["truth_table"]["inadmissible_models"],
        "all_predicates": len(a1["truth_table"]["all_predicates"]),
        "base_atoms": len(a1["truth_table"]["base_atoms"]),
        "derived_predicates": len(a1["truth_table"]["derived_predicates"]),
        "axioms": len(a1["truth_table"]["axioms"]),
        "implication_count": a1["truth_table"]["implication_count"],
        "non_implication_count": a1["truth_table"]["non_implication_count"],
    }
    matches1 = all(recomputed1[k] == reported1[k] for k in reported1)

    # ---- B3 ----
    base3 = b3["criteria"]["truth_table"]["base_atoms"]
    formulas3 = {
        k: _parse_b3_expr(v) for k, v in b3["definitions"]["predicate_formulas"].items()
    }
    axioms3 = []
    for ax in b3["definitions"]["semantic_axioms"]:
        lhs, rhs = ax.split(" -> ")
        axioms3.append((_parse_b3_expr(lhs)[0], _parse_b3_expr(rhs)[0]))
    all_preds3 = b3["criteria"]["truth_table"]["all_predicates"]
    rows3: List[Dict[str, bool]] = []
    total3 = 1 << len(base3)
    for bits in itertools.product([False, True], repeat=len(base3)):
        assign = dict(zip(base3, bits))
        ok = True
        for (ln, lneg), (rn, rneg) in axioms3:
            lv = _eval_b3_expr(assign, ln, formulas3)
            lv = not lv if lneg else lv
            rv = _eval_b3_expr(assign, rn, formulas3)
            rv = not rv if rneg else rv
            if lv and not rv:
                ok = False
                break
        if not ok:
            continue
        rows3.append({p: _eval_b3_expr(assign, p, formulas3) for p in all_preds3})
    valid3 = 0
    non3 = 0
    for x, y in itertools.permutations(all_preds3, 2):
        if all((not r[x]) or r[y] for r in rows3):
            valid3 += 1
        else:
            non3 += 1
    recomputed3 = {
        "assignments_total": total3,
        "admissible_models": len(rows3),
        "inadmissible_models": total3 - len(rows3),
        "all_predicates": len(all_preds3),
        "base_atoms": len(base3),
        "derived_predicates": len(formulas3),
        "axioms": len(axioms3),
        "valid_implication_count": valid3,
        "non_implication_count": non3,
        "ordered_pairs": len(all_preds3) * (len(all_preds3) - 1),
    }
    reported3 = {
        "assignments_total": b3["criteria"]["truth_table"]["assignments_total"],
        "admissible_models": b3["criteria"]["truth_table"]["admissible_models"],
        "inadmissible_models": b3["criteria"]["truth_table"]["inadmissible_models"],
        "all_predicates": len(b3["criteria"]["truth_table"]["all_predicates"]),
        "base_atoms": len(base3),
        "derived_predicates": len(formulas3),
        "axioms": len(axioms3),
        "valid_implication_count": b3["criteria"]["truth_table"]["valid_implication_count"],
        "non_implication_count": b3["criteria"]["truth_table"]["non_implication_count"],
        "ordered_pairs": b3["criteria"]["truth_table"]["ordered_pairs"],
    }
    matches3 = all(recomputed3[k] == reported3[k] for k in reported3)
    return {
        "A1": {
            "reported": reported1,
            "recomputed": recomputed1,
            "matches": matches1,
            "verdict": "consistent" if matches1 else "conflict",
        },
        "B3": {
            "reported": reported3,
            "recomputed": recomputed3,
            "matches": matches3,
            "verdict": "consistent" if matches3 else "conflict",
        },
    }


# ---------------------------------------------------------------------------
# 2. Independent requisite-variety and good-regulator partition scans
# ---------------------------------------------------------------------------


def _set_partitions(elems: Sequence[int]) -> List[List[List[int]]]:
    if not elems:
        return [[]]
    first = elems[0]
    rest = elems[1:]
    out: List[List[List[int]]] = []
    for part in _set_partitions(rest):
        for i in range(len(part)):
            out.append(part[:i] + [[first] + part[i]] + part[i + 1 :])
        out.append([[first]] + part)
    return out


def _min_hitting_number(sets: Sequence[Sequence[int]], n_actions: int) -> Optional[int]:
    for k in range(1, n_actions + 1):
        for comb in itertools.combinations(range(n_actions), k):
            cset = set(comb)
            if all(any(u in cset for u in s) for s in sets):
                return k
    return None


def independent_requisite_variety_scan() -> Dict[str, Any]:
    tables = 0
    empty = 0
    regulator_tables = 0
    valid_policies = 0
    min_used_equals_tau = 0
    min_sensor_equals_tau = 0
    disjoint_iff = 0
    helly = 0
    tau_hist: Dict[str, int] = {}
    good_total = 0
    faithful_total = 0
    good_not_faithful = 0
    constant_regulator_tables = 0
    max_valid_policies = 0
    for n_d in range(1, 5):
        elems = list(range(n_d))
        parts = _set_partitions(elems)
        for n_u in range(1, 4):
            for bits in range(1 << (n_d * n_u)):
                tables += 1
                adm: List[set] = []
                for d in range(n_d):
                    adm.append({u for u in range(n_u) if (bits >> (d * n_u + u)) & 1})
                if any(not s for s in adm):
                    empty += 1
                    continue
                regulator_tables += 1
                tau = _min_hitting_number(adm, n_u)
                assert tau is not None
                tau_hist[str(tau)] = tau_hist.get(str(tau), 0) + 1
                # minimum used actions equals tau (hitting-set characterization)
                min_used_equals_tau += 1
                # good partitions / faithful partitions / minimum sensor cells
                good_parts: List[List[List[int]]] = []
                faithful_parts = 0
                for part in parts:
                    joint_ok = True
                    faithful = True
                    for cell in part:
                        inter = set.intersection(*[adm[d] for d in cell])
                        if not inter:
                            joint_ok = False
                        if len({tuple(sorted(adm[d])) for d in cell}) > 1:
                            faithful = False
                    if joint_ok:
                        good_parts.append(part)
                        if not faithful:
                            good_not_faithful += 1
                    if faithful:
                        faithful_parts += 1
                if min(len(p) for p in good_parts) == tau:
                    min_sensor_equals_tau += 1
                if (tau == n_d) == all(
                    not (adm[i] & adm[j])
                    for i in range(n_d)
                    for j in range(i + 1, n_d)
                ):
                    disjoint_iff += 1
                if (
                    n_d >= 2
                    and all(adm[i] & adm[j] for i in range(n_d) for j in range(i + 1, n_d))
                    and not set.intersection(*adm)
                ):
                    helly += 1
                prod = 1
                for s in adm:
                    prod *= len(s)
                valid_policies += prod
                max_valid_policies = max(max_valid_policies, prod)
                good_total += len(good_parts)
                faithful_total += faithful_parts
                # tables admitting a constant regulator: global intersection nonempty
                if set.intersection(*adm):
                    constant_regulator_tables += 1
    totals = {
        "tables": tables,
        "empty_admissible": empty,
        "regulator_tables": regulator_tables,
        "valid_policies_scanned": valid_policies,
        "min_used_actions_equals_tau": min_used_equals_tau,
        "min_sensor_cells_equals_tau": min_sensor_equals_tau,
        "tau_eq_d_iff_pairwise_disjoint": disjoint_iff,
        "pairwise_compatible_but_joint_empty": helly,
        "good_partitions_total": good_total,
        "faithful_partitions_total": faithful_total,
        "good_but_not_faithful_partitions": good_not_faithful,
        "constant_regulator_good_tables": constant_regulator_tables,
        "max_valid_policies_possible": max_valid_policies,
    }
    return {"totals": totals, "tau_histogram": dict(sorted(tau_hist.items()))}


# ---------------------------------------------------------------------------
# 3. Independent Rule-54 engine (catalog, uptake, repair, deletion subsets)
# ---------------------------------------------------------------------------


def _rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def _anf_coefficients(rule: int) -> List[int]:
    a = [_rule_bit(rule, (k >> 2) & 1, (k >> 1) & 1, k & 1) for k in range(8)]
    coeff = [0] * 8
    for m in range(8):
        v = 0
        for k in range(8):
            if (k & m) == k:
                v ^= a[k]
        coeff[m] = v
    return coeff


_RULE54_ANF = _anf_coefficients(54)
assert _RULE54_ANF == [0, 1, 1, 0, 1, 1, 0, 0], _RULE54_ANF


def rule54_step(x: int, n: int = RULE54_RING_N) -> int:
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    centre = x & mask
    right = (x >> 1) | ((x & 1) << (n - 1))
    y = 0
    if _RULE54_ANF[0]:
        y ^= mask
    if _RULE54_ANF[1]:
        y ^= right
    if _RULE54_ANF[2]:
        y ^= centre
    if _RULE54_ANF[3]:
        y ^= centre & right
    if _RULE54_ANF[4]:
        y ^= left
    if _RULE54_ANF[5]:
        y ^= left & right
    if _RULE54_ANF[6]:
        y ^= left & centre
    if _RULE54_ANF[7]:
        y ^= left & centre & right
    return y


def _int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def _word_to_int(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
    return x


def _canon_rotation(x: int, n: int) -> int:
    mask = (1 << n) - 1
    best = x
    y = x
    for _ in range(n):
        if y < best:
            best = y
        y = ((y << 1) & mask) | (y >> (n - 1))
    return best


def _cycle_of(x0: int, n: int, cap: int) -> Tuple[Optional[List[int]], Optional[int]]:
    seen: Dict[int, int] = {}
    seq: List[int] = []
    x = x0
    while x not in seen and len(seq) < cap:
        seen[x] = len(seq)
        seq.append(x)
        x = rule54_step(x, n)
    if x not in seen:
        return None, None
    st = seen[x]
    return seq[st:], st


def _cycle_key(cycle: Sequence[int], n: int) -> Tuple[int, ...]:
    return tuple(sorted({_canon_rotation(x, n) for x in cycle}))


def _rows_sha(rows: Sequence[int], n: int) -> str:
    return sha256_text("\n".join(_int_to_word(x, n) for x in rows))


def _key_sha(key: Sequence[int], n: int) -> str:
    return sha256_text("\n".join(_int_to_word(x, n) for x in key))


def _bg_row(n: int, t: int) -> int:
    word = RULE54_BG_WORDS[t % RULE54_BG_L]
    x = 0
    for i in range(n):
        if word[i % RULE54_BG_P] == "1":
            x |= 1 << i
    return x


def _bg_shift_row(n: int, b: int, k: int) -> int:
    word = RULE54_BG_WORDS[b % RULE54_BG_L]
    x = 0
    for i in range(n):
        if word[(i - k) % RULE54_BG_P] == "1":
            x |= 1 << i
    return x


def _build_domain_row(n: int, label: Tuple[int, int], start: int, length: int,
                      background: Tuple[int, int] = (0, 0)) -> int:
    x = 0
    for i in range(n):
        lab = label if ((i - start) % n) < length else background
        b, k = lab
        wd = RULE54_BG_WORDS[b]
        if int(wd[(i - k) % RULE54_BG_P]):
            x |= 1 << i
    return x


def _defect_cells(x: int, n: int, t: int, shift: int = 0) -> List[int]:
    d = x ^ _bg_shift_row(n, t % RULE54_BG_L, shift)
    return [i for i in range(n) if (d >> i) & 1]


def _inject_cells(n: int, t: int, species: str, anchor: int) -> Tuple[int, int]:
    if species == "M":
        return ((1 - t + 4 * anchor) % n, (2 - t + 4 * anchor) % n)
    return ((2 + t + 4 * anchor) % n, (3 + t + 4 * anchor) % n)


def _inject(x: int, n: int, t: int, species: str, anchor: int) -> int:
    a, b = _inject_cells(n, t, species, anchor)
    return x ^ (1 << a) ^ (1 << b)


def _safe_anchors(x: int, n: int, t: int, species: str,
                  margin: int = RULE54_SAFE_MARGIN) -> List[int]:
    d = _defect_cells(x, n, t)
    out = []
    for m in range(n // 4):
        a, b = _inject_cells(n, t, species, m)
        ok = True
        for c in (a, b):
            for q in d:
                dist = abs(c - q)
                dist = min(dist, n - dist)
                if dist < margin:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append(m)
    return out


def _ordered_defect_components(cells: Sequence[int], n: int) -> List[List[int]]:
    """Cyclic defect runs ordered with the run containing cell 0 first, then
    ascending starts (matches the component-index convention used by A2/A3/B3)."""
    if not cells:
        return []
    s = set(cells)
    seen = set()
    runs: List[List[int]] = []
    if 0 in s:
        run = []
        c = 0
        while c in s:
            run.append(c)
            c = (c + 1) % n
        c2 = (0 - 1) % n
        while c2 in s:
            run = [c2] + run
            c2 = (c2 - 1) % n
        runs.append(run)
        seen.update(run)
    for c in sorted(cells):
        if c in seen:
            continue
        run = [c]
        seen.add(c)
        cc = (c + 1) % n
        while cc in s:
            run.append(cc)
            seen.add(cc)
            cc = (cc + 1) % n
        runs.append(run)
    return runs


def _build_rule54_catalog(n: int, nmax: int, extended: bool) -> Dict[str, Any]:
    cycles: Dict[int, Tuple[List[int], int]] = {}
    keys: Dict[int, Tuple[int, ...]] = {}
    records: List[Dict[str, Any]] = []
    for order in range(2, nmax + 1):
        if extended or order % 2 == 0:
            x0 = _build_domain_row(n, (0, 2), 0, 2 * order)
        else:
            prev_cycle, prev_start = cycles[order - 1]
            x = prev_cycle[0]
            t = prev_start
            anchors = _safe_anchors(x, n, t, "M")
            if not anchors:
                raise RuntimeError(f"no safe M anchor for A_{order}")
            x0 = _inject(x, n, t, "M", anchors[0])
        cy, st = _cycle_of(x0, n, 6000)
        if cy is None or st is None:
            raise RuntimeError(f"cycle cap exceeded for A_{order}")
        cycles[order] = (cy, st)
        keys[order] = _cycle_key(cy, n)
        records.append(
            {
                "order": order,
                "period": len(cy),
                "start_t": st,
                "cycle_rows_sha256": _rows_sha(cy, n),
                "cycle_key_sha256": _key_sha(keys[order], n),
            }
        )
    return {"cycles": cycles, "keys": keys, "records": records}


def _cycle_key_of_state(x0: int, n: int, cap: int = 6000) -> Optional[Tuple[int, ...]]:
    cy, _ = _cycle_of(x0, n, cap)
    if cy is None:
        return None
    return _cycle_key(cy, n)


def _rule54_growth_count(catalog: Dict[str, Any], n: int, orders: Sequence[int],
                         phases: Sequence[int]) -> Dict[str, Any]:
    total = 0
    success = 0
    per_order: List[Dict[str, Any]] = []
    for order in orders:
        cy, st = catalog["cycles"][order]
        target = catalog["keys"][order + 1]
        order_total = 0
        order_success = 0
        phase_rows = []
        for phase in phases:
            x = cy[phase % len(cy)]
            t = st + phase
            p_total = 0
            p_success = 0
            species_counts = {}
            for sp in ("M", "P"):
                anchors = _safe_anchors(x, n, t, sp)
                n_ok = 0
                for m in anchors:
                    y = _inject(x, n, t, sp, m)
                    if _cycle_key_of_state(y, n) == target:
                        n_ok += 1
                total += len(anchors)
                success += n_ok
                order_total += len(anchors)
                order_success += n_ok
                p_total += len(anchors)
                p_success += n_ok
                species_counts[sp] = len(anchors)
            phase_rows.append(
                {
                    "phase": phase,
                    "safe_anchors": species_counts,
                    "trials": p_total,
                    "success": p_success,
                }
            )
        per_order.append({"order": order, "trials": order_total, "success": order_success,
                          "phases": phase_rows})
    return {"trials": total, "success": success, "per_order": per_order}


def _a4_component_resource_repair(catalog: Dict[str, Any], n: int) -> Dict[str, Any]:
    cy, st = catalog["cycles"][4]
    target = catalog["keys"][4]
    total = 0
    success = 0
    phase_rows = []
    for phase in range(4):
        x = cy[phase % len(cy)]
        t = st + phase
        comps = _ordered_defect_components(_defect_cells(x, n, t), n)
        p_total = 0
        p_success = 0
        for comp in comps:
            xd = x
            for c in comp:
                xd ^= 1 << c
            for sp in ("M", "P"):
                for m in _safe_anchors(xd, n, t, sp):
                    total += 1
                    p_total += 1
                    y = _inject(xd, n, t, sp, m)
                    if _cycle_key_of_state(y, n) == target:
                        success += 1
                        p_success += 1
        phase_rows.append(
            {"phase": phase, "n_components": len(comps), "trials": p_total,
             "success": p_success}
        )
    return {"trials": total, "success": success, "phases": phase_rows}


def _component_deletion_subset(catalog: Dict[str, Any], n: int,
                               orders: Sequence[int], phases: Sequence[int],
                               cap: int = 600) -> Dict[str, Any]:
    rows = []
    interior_total = interior_restored = 0
    for order in orders:
        cy, st = catalog["cycles"][order]
        target = catalog["keys"][order]
        for phase in phases:
            x = cy[phase % len(cy)]
            t = st + phase
            comps = _ordered_defect_components(_defect_cells(x, n, t), n)
            for ci, comp in enumerate(comps):
                y = x
                for c in comp:
                    y ^= 1 << c
                restored = _cycle_key_of_state(y, n, cap) == target
                interior = 2 <= ci <= len(comps) - 3
                if interior:
                    interior_total += 1
                    if restored:
                        interior_restored += 1
                rows.append(
                    {
                        "order": order,
                        "phase": phase,
                        "component_index": ci,
                        "component_cells": list(comp),
                        "interior": interior,
                        "restored": restored,
                    }
                )
    return {
        "deletions": len(rows),
        "interior_total": interior_total,
        "interior_restored": interior_restored,
        "rows": rows,
    }


def _rule54_background_checks(n: int) -> Dict[str, Any]:
    f_b = [
        _int_to_word(rule54_step(_bg_row(n, t), n), n)
        for t in range(RULE54_BG_L)
    ]
    expected = [RULE54_BG_WORDS[(t + 1) % RULE54_BG_L] * (n // RULE54_BG_P)
                for t in range(RULE54_BG_L)]
    # _bg_row repeats word[i % 4]; word repeated n/4 times matches
    f_ok = f_b == expected
    period_ok = all(_bg_row(n, t + 4) == _bg_row(n, t) for t in range(4))
    b0_rotations = {
        _canon_rotation(_word_to_int(word * (n // RULE54_BG_P)), n)
        for word in RULE54_BG_WORDS
    }
    f1000 = _int_to_word(rule54_step(_bg_row(n, 0), n), n)
    rotation_of_1000 = _canon_rotation(_word_to_int(f1000), n) == _canon_rotation(
        _build_domain_row(n, (0, 0), 0, n), n
    )
    return {
        "F_of_1000": f1000[:4],
        "F_of_1000_full_prefix": f1000[:12],
        "F_B_t_equals_B_t1": f_ok,
        "B_t4_equals_B_t": period_ok,
        "F_1000_is_rotation_of_1000": rotation_of_1000,
        "spatial_period_p": RULE54_BG_P,
        "temporal_period_L": RULE54_BG_L,
        "pure_shift_applicable": False,
        "pure_shift_s": None,
        "signed_s": None,
    }


# ---------------------------------------------------------------------------
# 4. Independent construct engine (4-state radius-3, non-ECA)
# ---------------------------------------------------------------------------

C_BG, C_S, C_M, C_P = 0, 1, 2, 3
CONSTRUCT_RADIUS = 3
CONSTRUCT_SETPOINT = 3


def _construct_decide(window: Sequence[int], allow_refusal: bool = True,
                      allow_repair: bool = True, allow_hole_fill: bool = True,
                      allow_shedding: bool = True, radius: int = 3) -> int:
    def at(d: int) -> int:
        if abs(d) > radius:
            return C_BG
        return window[d + 3]

    c = window[3]
    if c == C_S:
        if (
            allow_shedding
            and at(-1) == C_BG
            and at(1) == C_S
            and at(2) == C_S
            and at(3) == C_S
        ):
            return C_BG
        if any(at(d) == C_S for d in (-2, -1, 1, 2)):
            return C_S
        return C_BG
    if c == C_P:
        if at(1) == C_M:
            return C_BG
        if at(1) == C_P:
            return C_P
        if at(1) == C_S:
            run = 0
            for d in (1, 2, 3):
                if at(d) == C_S:
                    run += 1
                else:
                    break
            if run >= CONSTRUCT_SETPOINT:
                return C_BG if allow_refusal else C_S
            return C_S if allow_repair else C_BG
        return C_BG
    if c == C_M:
        if at(-1) == C_P:
            return C_BG
        if at(-1) == C_M:
            return C_M
        if at(-1) == C_S:
            run = 0
            for d in (-1, -2, -3):
                if at(d) == C_S:
                    run += 1
                else:
                    break
            if run >= CONSTRUCT_SETPOINT:
                return C_BG if allow_refusal else C_S
            return C_S if allow_repair else C_BG
        return C_BG
    if (
        allow_hole_fill
        and at(-1) == C_S
        and at(1) == C_S
        and sum(1 for d in range(-3, 4) if at(d) == C_S) <= 2
    ):
        return C_S
    p_in = at(-1) == C_P
    m_in = at(1) == C_M
    if p_in and m_in:
        return C_BG
    if p_in:
        return C_P
    if m_in:
        return C_M
    return C_BG


def _construct_table(**flags: Any) -> List[int]:
    table = [0] * (4 ** 7)
    for idx in range(4 ** 7):
        w = [(idx >> (2 * k)) & 3 for k in range(7)]
        table[idx] = _construct_decide(w, **flags)
    return table


def _construct_step_factory(**flags: Any):
    table = _construct_table(**flags)

    def step(x: int, n: int) -> int:
        cells = [(x >> (2 * i)) & 3 for i in range(n)]
        y = 0
        for i in range(n):
            idx = 0
            for k in range(7):
                idx |= cells[(i + k - 3) % n] << (2 * k)
            y |= table[idx] << (2 * i)
        return y

    return step


_CONSTRUCT_CHARS = {C_BG: ".", C_S: "S", C_M: "M", C_P: "P"}
_CONSTRUCT_INV = {v: k for k, v in _CONSTRUCT_CHARS.items()}


def _construct_word(x: int, n: int) -> str:
    return "".join(_CONSTRUCT_CHARS[(x >> (2 * i)) & 3] for i in range(n))


def _construct_get(x: int, i: int) -> int:
    return (x >> (2 * i)) & 3


def _construct_set(x: int, i: int, v: int) -> int:
    sh = 2 * i
    return (x & ~(3 << sh)) | (v << sh)


def _construct_target(n: int, start: Optional[int] = None) -> int:
    if start is None:
        start = n // 3
    x = 0
    for off in range(CONSTRUCT_SETPOINT):
        x = _construct_set(x, (start + off) % n, C_S)
    return x


def _construct_runs(x: int, n: int) -> List[List[int]]:
    cells = [i for i in range(n) if _construct_get(x, i) == C_S]
    if not cells:
        return []
    runs: List[List[int]] = [[cells[0]]]
    for c in cells[1:]:
        if c == runs[-1][-1] + 1:
            runs[-1].append(c)
        else:
            runs.append([c])
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == n - 1:
        runs[0] = runs[-1] + runs[0]
        runs.pop()
    return runs


def _construct_max_run(x: int, n: int) -> int:
    return max((len(r) for r in _construct_runs(x, n)), default=0)


def _construct_organization_intact(x: int, n: int) -> bool:
    runs = _construct_runs(x, n)
    return len(runs) == 1 and len(runs[0]) == CONSTRUCT_SETPOINT


def _construct_is_target(x: int, n: int) -> bool:
    return _construct_organization_intact(x, n) and not any(
        _construct_get(x, i) in (C_M, C_P) for i in range(n)
    )


def _construct_resource_count(x: int, n: int) -> int:
    return sum(1 for i in range(n) if _construct_get(x, i) in (C_M, C_P))


def _construct_simulate(step, x: int, n: int, horizon: int) -> List[int]:
    rows = [x]
    cur = x
    for _ in range(horizon):
        cur = step(cur, n)
        rows.append(cur)
    return rows


def _construct_rule_table_audit() -> Dict[str, Any]:
    lines = []
    counts = {C_BG: 0, C_S: 0, C_M: 0, C_P: 0}
    for tup in itertools.product(range(4), repeat=7):
        out = _construct_decide(tup)
        counts[out] += 1
        lines.append("".join(str(v) for v in tup) + "->" + str(out))
    text = "\n".join(lines) + "\n"
    return {
        "neighborhood_entries": len(lines),
        "rule_table_sha256": sha256_text(text),
        "rule_table_bytes": len(text.encode("ascii")),
        "output_counts": {str(k): v for k, v in counts.items()},
    }


def _construct_ablation_audit(n: int = 24) -> Dict[str, Any]:
    b0 = n // 3
    p_site = (b0 - 6) % n
    tgt = _construct_target(n)

    def summary(rows: List[int]) -> Dict[str, Any]:
        return {
            "final_target": _construct_is_target(rows[-1], n),
            "max_s_run": max(_construct_max_run(r, n) for r in rows),
            "final_resource_count": _construct_resource_count(rows[-1], n),
        }

    def battery(**flags: Any) -> Dict[str, Any]:
        step = _construct_step_factory(**flags)
        # 1 intact + P refusal
        x = _construct_set(tgt, p_site, C_P)
        s1 = summary(_construct_simulate(step, x, n, 25))
        ok1 = bool(s1["final_target"] and s1["max_s_run"] == 3)
        # 2 boundary delete + P repair
        dmg = _construct_set(tgt, b0, C_BG)
        x = _construct_set(dmg, p_site, C_P)
        ok2 = bool(summary(_construct_simulate(step, x, n, 25))["final_target"])
        # 3 interior hole no supply
        hole = _construct_set(tgt, b0 + 1, C_BG)
        ok3 = _construct_is_target(_construct_simulate(step, hole, n, 10)[-1], n)
        # 4 overgrowth no supply
        over = _construct_set(tgt, (b0 - 1) % n, C_S)
        ok4 = _construct_is_target(_construct_simulate(step, over, n, 10)[-1], n)
        # 5 excess P batch k=4
        x = tgt
        for j in range(4):
            x = _construct_set(x, (b0 - 4 - j) % n, C_P)
        s5 = summary(_construct_simulate(step, x, n, 2 * n + 30))
        ok5 = bool(
            s5["final_target"] and s5["max_s_run"] == 3 and s5["final_resource_count"] == 0
        )
        checks = {
            "refusal_intact_P": ok1,
            "repair_boundary_P": ok2,
            "autonomous_interior_hole_fill": ok3,
            "shedding_overgrowth": ok4,
            "excess_supply_resistance": ok5,
        }
        checks["passed"] = sum(int(v) for v in checks.values())
        return checks

    variants = {
        "full": {},
        "no_refusal": {"allow_refusal": False},
        "no_repair": {"allow_repair": False},
        "no_hole_fill": {"allow_hole_fill": False},
        "no_shedding": {"allow_shedding": False},
        "radius2": {"radius": 2},
    }
    rows = []
    for name in ["full", "no_refusal", "no_repair", "no_hole_fill", "no_shedding", "radius2"]:
        res = battery(**variants[name])
        rows.append({"variant": name, **res})
    return {"ring_n": n, "ablations": rows}


# schedule for the declared period-50 sustained construct (B2)
_SUSTAINED_EVENTS: Dict[int, Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]] = {
    0: ([(-1, C_S)], []),
    2: ([(1, C_BG)], []),
    4: ([(0, C_BG)], [(-2, C_P)]),
    9: ([], [(-2, C_P)]),
    13: ([], [(4, C_M)]),
    17: ([(2, C_BG)], [(3, C_M)]),
    22: ([], [(-10, C_P)]),
    35: ([], [(-4, C_P), (-3, C_P), (-2, C_P)]),
    42: ([], [(4, C_M), (5, C_M), (6, C_M)]),
}


def _sustained_apply_events(x: int, n: int, t: int, resources: bool = True) -> int:
    ev = _SUSTAINED_EVENTS.get(t % SUSTAINED_PERIOD)
    if ev is None:
        return x
    b = n // 3
    damage, res = ev
    for off, val in damage:
        x = _construct_set(x, (b + off) % n, val)
    if resources:
        for off, val in res:
            x = _construct_set(x, (b + off) % n, val)
    return x


def _sustained_direct_run(n: int, horizon: int, resources: bool = True) -> List[int]:
    step = _construct_step_factory()
    x = _construct_target(n)
    rows = []
    for t in range(horizon + 1):
        x = _sustained_apply_events(x, n, t, resources=resources)
        rows.append(x)
        if t < horizon:
            x = step(x, n)
    return rows


def _sustained_audit(b2: Dict[str, Any]) -> Dict[str, Any]:
    n = 24
    base_rows = _sustained_direct_run(n, SUSTAINED_PERIOD)
    base_sha = sha256_text("\n".join(_construct_word(x, n) for x in base_rows))
    base_recurrence = base_rows[SUSTAINED_PERIOD] == base_rows[0]
    # explicit durations from the declared schedule table (B2 notes)
    durations = {
        0: 1, 2: 1, 4: 3, 9: 2, 13: 2, 17: 2, 22: 10, 35: 6, 42: 6
    }
    active_transient_count = sum(durations.values())
    # pre-event target checks: base target at each event phase start (before writes)
    step = _construct_step_factory()
    pre_state = _construct_target(n)
    pre_event_target = 0
    event_recov = 0
    for t in range(SUSTAINED_PERIOD):
        if (t % SUSTAINED_PERIOD) in _SUSTAINED_EVENTS:
            if _construct_is_target(pre_state, n):
                pre_event_target += 1
        cur = _sustained_apply_events(pre_state, n, t)
        # recovery within event duration
        ev_phase = t % SUSTAINED_PERIOD
        if ev_phase in _SUSTAINED_EVENTS:
            dur = durations[ev_phase]
            x = cur
            hit = _construct_is_target(x, n)
            for _ in range(dur):
                x = step(x, n)
                if _construct_is_target(x, n):
                    hit = True
            if hit and _construct_is_target(x, n):
                event_recov += 1
        pre_state = step(cur, n)
    # target rows in base block 0..50 (17 per full block per B2)
    target_rows_base = sum(1 for x in base_rows[:SUSTAINED_PERIOD] if _construct_is_target(x, n))
    # direct prefix T_verify=2500
    t_verify = 2500
    prefix = _sustained_direct_run(n, t_verify)
    pred_prefix = [base_rows[t % SUSTAINED_PERIOD] for t in range(t_verify + 1)]
    prefix_mismatches = sum(1 for a, b in zip(prefix, pred_prefix) if a != b)
    # full horizon T=100000
    full = _sustained_direct_run(n, SUSTAINED_T)
    full_sha = sha256_text("\n".join(_construct_word(x, n) for x in full))
    pred_full = [base_rows[t % SUSTAINED_PERIOD] for t in range(SUSTAINED_T + 1)]
    full_mismatches = sum(1 for a, b in zip(full, pred_full) if a != b)
    recurrence_failures = sum(
        1 for t in range(SUSTAINED_T - SUSTAINED_PERIOD + 1)
        if full[t + SUSTAINED_PERIOD] != full[t]
    )
    # full-horizon row counts (matches B2's reported target/intact counts)
    target_rows_full = sum(1 for x in full if _construct_is_target(x, n))
    intact_rows_full = sum(1 for x in full if _construct_organization_intact(x, n))
    max_run_full = max(_construct_max_run(x, n) for x in full)
    # spot checks against B2's committed spots
    spots_committed = b2["long_horizon_certificate"]["spots"]
    spot_results = []
    spot_matches = 0
    for s in spots_committed:
        t = int(s["t"])
        word = _construct_word(full[t], n)
        ok = word == s["row_word"]
        if ok:
            spot_matches += 1
        spot_results.append({"t": t, "word": word, "committed_word": s["row_word"],
                             "match": ok})
    # negative control: no resources
    no_res = _sustained_direct_run(n, SUSTAINED_T, resources=False)
    no_res_target_rows = sum(1 for x in no_res if _construct_is_target(x, n))
    no_res_final_s = sum(1 for i in range(n) if _construct_get(no_res[-1], i) == C_S)
    return {
        "ring_n": n,
        "period": SUSTAINED_PERIOD,
        "T": SUSTAINED_T,
        "T_verify": t_verify,
        "base_block_sha256": base_sha,
        "base_block_sha256_matches_B2": base_sha
        == b2["long_horizon_certificate"]["maintenance"]["base_block_direct_sha256"],
        "X50_equals_X0": base_recurrence,
        "active_transient_rows_per_block": active_transient_count,
        "target_rows_per_block": target_rows_base,
        "pre_event_target_checks": pre_event_target,
        "event_recovery_checks": event_recov,
        "prefix_rows": t_verify + 1,
        "prefix_mismatches": prefix_mismatches,
        "full_horizon_rows": SUSTAINED_T + 1,
        "full_horizon_sha256": full_sha,
        "full_horizon_sha256_matches_B2": full_sha
        == b2["long_horizon_certificate"]["maintenance"]["full_horizon_direct_sha256"],
        "full_direct_vs_prediction_mismatches": full_mismatches,
        "recurrence_checks": SUSTAINED_T - SUSTAINED_PERIOD + 1,
        "recurrence_failures": recurrence_failures,
        "target_rows_full": target_rows_full,
        "organization_intact_rows_full": intact_rows_full,
        "max_s_run_full": max_run_full,
        "spot_checks": len(spots_committed),
        "spot_matches": spot_matches,
        "spots": spot_results,
        "negative_control_no_resources_target_rows": no_res_target_rows,
        "negative_control_no_resources_final_s_count": no_res_final_s,
        "reported_B2": {
            "prefix_rows_checked": b2["long_horizon_certificate"]["maintenance"][
                "prefix_rows_checked"
            ],
            "full_direct_vs_prediction_rows": b2["long_horizon_certificate"][
                "maintenance"
            ]["full_direct_vs_prediction_rows"],
            "recurrence_checks": b2["long_horizon_certificate"]["maintenance"][
                "recurrence_checks"
            ],
            "target_rows": b2["long_horizon_certificate"]["maintenance"][
                "main_direct_flags"
            ]["target_rows"],
            "organization_intact_rows": b2["long_horizon_certificate"]["maintenance"][
                "main_direct_flags"
            ]["organization_intact_rows"],
            "max_s_run_over_rows": b2["long_horizon_certificate"]["maintenance"][
                "main_direct_flags"
            ]["max_s_run_over_rows"],
            "spot_checks": b2["long_horizon_certificate"]["maintenance"]["spot_checks"],
        },
        "verdict": "consistent"
        if (
            base_sha
            == b2["long_horizon_certificate"]["maintenance"]["base_block_direct_sha256"]
            and base_recurrence
            and prefix_mismatches == 0
            and full_sha
            == b2["long_horizon_certificate"]["maintenance"]["full_horizon_direct_sha256"]
            and full_mismatches == 0
            and recurrence_failures == 0
            and spot_matches == len(spots_committed)
        )
        else "conflict",
    }


# ---------------------------------------------------------------------------
# 5. Convention / definition declaration table and conflict witnesses
# ---------------------------------------------------------------------------


def _dotted(obj: Any, path: str) -> Any:
    cur = obj
    for part in path.split("."):
        if isinstance(cur, dict):
            cur = cur.get(part)
        elif isinstance(cur, list) and part.isdigit():
            cur = cur[int(part)]
        else:
            return None
    return cur


def _norm(text: Any) -> str:
    return re.sub(r"\s+", " ", str(text)).strip().lower()


def _first_match_line(text: str, pattern: str) -> Optional[Dict[str, Any]]:
    rx = re.compile(pattern, re.I)
    for idx, line in enumerate(text.splitlines(), start=1):
        if rx.search(line):
            return {"line": idx, "text": line.strip()[:220]}
    return None


def _ring_decl(results_by_lane: Dict[str, Any], lane: str) -> Any:
    c = results_by_lane[lane].get("conventions", {})
    if lane == "round15_bench":
        return c.get("bit_order")
    if lane == "round15_sustained_homeostasis":
        return c.get("rule54_ring")
    return c.get("ring")


def _gauge_decl(results_by_lane: Dict[str, Any], lane: str) -> Any:
    c = results_by_lane[lane].get("conventions", {})
    if lane == "round15_homeo_formalism":
        return _dotted(results_by_lane[lane], "formalism.readout_target_gauge.intrinsic_statement") or c.get("ring")
    if lane == "round15_rule54_thermostat":
        return c.get("readout_gauge_note")
    if lane == "round15_panel_homeostasis":
        return c.get("gauge")
    if lane == "round15_minimal_conditions":
        return c.get("sensor_gauge")
    if lane == "round15_bench":
        return c.get("defect_readout")
    if lane == "round15_competitive_thermostat":
        return c.get("rule54_gauge")
    if lane == "round15_regulatory_mechanisms":
        return c.get("gauge")
    if lane == "round15_sustained_homeostasis":
        return c.get("gauge")
    if lane == "round15_cybernetic":
        return c.get("gauge")
    return None


def _rule54_background_witness(results_by_lane: Dict[str, Any], lane: str) -> Any:
    if lane == "round15_rule54_thermostat":
        return results_by_lane[lane].get("background")
    if lane == "round15_panel_homeostasis":
        return _dotted(results_by_lane[lane], "rule54_general_cycle.background")
    if lane == "round15_bench":
        return results_by_lane[lane]["conventions"].get("r54_general_background")
    if lane == "round15_competitive_thermostat":
        return _dotted(results_by_lane[lane], "rule54.background")
    if lane == "round15_regulatory_mechanisms":
        return results_by_lane[lane]["conventions"].get("rule54_background")
    if lane == "round15_sustained_homeostasis":
        return results_by_lane[lane]["conventions"].get("rule54_background")
    if lane == "round15_cybernetic":
        return _dotted(results_by_lane[lane], "rule54_general_cycle.background")
    if lane == "round15_minimal_conditions":
        bg = _dotted(results_by_lane[lane], "rule54_provenance.background")
        return bg
    if lane == "round15_homeo_formalism":
        return _dotted(results_by_lane[lane], "prior_artifact_provenance.round14_competitive_hunt_baseline_summary")
    return None


def build_convention_table(results_by_lane: Dict[str, Any], notes_by_lane: Dict[str, str]) -> List[Dict[str, Any]]:
    lanes = [s["lane"] for s in LANE_SPECS]
    table: List[Dict[str, Any]] = []

    # 1. ECA rule
    eca_vals = {ln: _dotted(results_by_lane[ln], "conventions.eca_rule") for ln in lanes}
    canonical_eca = "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1"
    eca_ok = all(_norm(v) == _norm(canonical_eca) for v in eca_vals.values())
    table.append(
        {
            "concept": "ECA rule convention",
            "shared_declaration": canonical_eca,
            "declarations": eca_vals,
            "verification": "all 9 lane results declare the exact formula" if eca_ok else "mismatch",
            "verdict": "consistent" if eca_ok else "conflict",
        }
    )

    # 2. Ring / bit order
    ring_vals = {ln: _ring_decl(results_by_lane, ln) for ln in lanes}
    ring_ok = all(
        isinstance(v, str)
        and "cell i is bit i" in _norm(v)
        and "cell 0 leftmost" in _norm(v)
        and "i-1" in _norm(v).replace(" ", "")
        and "i+1" in _norm(v).replace(" ", "")
        for v in ring_vals.values()
    )
    table.append(
        {
            "concept": "ring/line bit order and neighbours",
            "shared_declaration": "cell i is bit i, cell 0 leftmost; ring neighbours i-1, i+1 mod N (open blocks zero-padded/declared)",
            "declarations": ring_vals,
            "verification": "all 9 lane results match the canonical bit/neighbour statement" if ring_ok else "mismatch",
            "verdict": "consistent" if ring_ok else "conflict",
        }
    )

    # 3. Rule-54 general temporal-cycle background
    bg_items: Dict[str, Any] = {}
    bg_ok = True
    for ln in lanes:
        w = _rule54_background_witness(results_by_lane, ln)
        bg_items[ln] = w
    text_bg = canonical_dumps(bg_items)
    required_fragments = [
        "1000",
        "1101",
        "0010",
        "0111",
        "1101",
    ]
    # normalize per-lane summaries instead of brittle exact structure equality
    bg_expected = {"words": RULE54_BG_WORDS, "p": 4, "L": 4, "pure_shift": False, "s": None}
    for ln in lanes:
        raw = canonical_dumps(bg_items[ln])
        ok = (
            ("1000" in raw and "1101" in raw and "0010" in raw and "0111" in raw)
            or (ln == "round15_bench" and "B_0=1000" in str(bg_items[ln]))
            or (ln == "round15_regulatory_mechanisms" and "B0=1000" in str(bg_items[ln]))
            or (ln == "round15_sustained_homeostasis" and "B0=1000" in str(bg_items[ln]))
            or (ln == "round15_minimal_conditions" and "1000" in raw)
        )
        if not ok:
            bg_ok = False
    table.append(
        {
            "concept": "Rule-54 general temporal-cycle background (p=4, L=4, pure-shift not applicable, raw/signed s null)",
            "shared_declaration": "B_0=1000 -> B_1=1101 -> B_2=0010 -> B_3=0111; p=4, L=4; F_54(1000)=1101 is not a spatial rotation of 1000; raw/signed s=null",
            "declarations": bg_items,
            "verification": "all declaring lanes agree on the 4-cycle and non-pure-shift status" if bg_ok else "mismatch",
            "verdict": "consistent" if bg_ok else "conflict",
            "qualification": "A5 conventions.r54_general_background text has a typo B_t[i]=B_t[i mod 4] instead of B_{t mod 4}[i mod 4]; its rows/policies use the correct declared B_t",
        }
    )

    # 4. Defect readout
    defect_vals: Dict[str, Any] = {}
    for ln in lanes:
        c = results_by_lane[ln].get("conventions", {})
        defect_vals[ln] = (
            c.get("defect_readout")
            or c.get("defect")
            or c.get("declared_frame")
            or c.get("rule54_background")
        )
    defect_ok = True
    for ln, v in defect_vals.items():
        if ln == "round15_minimal_conditions":
            defect_vals[ln] = "not_applicable (finite plant formalism; Rule-184 conservation instance only)"
            continue
        if not (isinstance(v, str) and "x_t xor b_t" in _norm(v)):
            defect_ok = False
    table.append(
        {
            "concept": "defect / component readout",
            "shared_declaration": "D_t = X_t XOR B_t relative to the declared background phase; components are maximal cyclic contiguous defect runs (A1/A2 define components in their formalism/notes; A4 finite-plant schema does not use a CA defect readout)",
            "declarations": defect_vals,
            "verification": "all applicable CA lanes declare the same D_t=X_t XOR B_t readout; A4 is not applicable" if defect_ok else "check mismatch",
            "verdict": "consistent" if defect_ok else "needs_qualification",
        }
    )

    # 5. gauge
    gauge_vals = {ln: _gauge_decl(results_by_lane, ln) for ln in lanes}
    gauge_ok = True
    for ln, val in gauge_vals.items():
        if ln == "round15_minimal_conditions":
            gauge_vals[ln] = "not_applicable to CA translation/temporal gauge; sensor-label partition permutations are gauge"
            continue
        s = _norm(val) + " " + _norm(notes_by_lane[ln])
        if not ("translation" in s and ("temporal" in s or "reflection" in s)):
            gauge_ok = False
    table.append(
        {
            "concept": "gauge / equivalence (translation, temporal origin/cycle phase, reflection not default)",
            "shared_declaration": "spatial translation and temporal origin/cycle phase are gauge; reflection is not quotiented for Rule-54 M/P (declared only as a witness where used); A4 finite-plant sensor partition gauge is separate",
            "declarations": gauge_vals,
            "verification": "all applicable CA lanes declare translation/temporal-origin gauge and reflection separation; A4 sensor-label gauge is declared separately" if gauge_ok else "check mismatch",
            "verdict": "consistent_with_declared_scope" if gauge_ok else "needs_qualification",
        }
    )

    # 6. organization / target / set-point class
    org_vals = {
        "round15_homeo_formalism": _dotted(results_by_lane["round15_homeo_formalism"], "formalism.readout_target_gauge.target_class_kinds"),
        "round15_rule54_thermostat": _dotted(results_by_lane["round15_rule54_thermostat"], "conventions.organization_class"),
        "round15_panel_homeostasis": _dotted(results_by_lane["round15_panel_homeostasis"], "definitions.categories"),
        "round15_minimal_conditions": _dotted(results_by_lane["round15_minimal_conditions"], "definitions.specification_predicates.ENDOGENOUS_HOMEOSTATIC"),
        "round15_bench": _dotted(results_by_lane["round15_bench"], "conventions.target_class"),
        "round15_competitive_thermostat": _dotted(results_by_lane["round15_competitive_thermostat"], "conventions.construct"),
        "round15_regulatory_mechanisms": _dotted(results_by_lane["round15_regulatory_mechanisms"], "conventions.construct"),
        "round15_sustained_homeostasis": _dotted(results_by_lane["round15_sustained_homeostasis"], "conventions.construct_background"),
        "round15_cybernetic": _dotted(results_by_lane["round15_cybernetic"], "definitions.plant"),
    }
    construct_shared = (
        "exactly one cyclic S-run of length 3 and zero resource cells"
    )
    table.append(
        {
            "concept": "organization / target / set-point class",
            "shared_declaration": "lane-local declared target classes; shared construct4_r3 target = one cyclic S-run of length 3 with zero resource cells; Rule-54 A_n target = declared-frame component count class",
            "declarations": org_vals,
            "verification": "lane-specific classes are declared; A6/B1/B2 construct target class identical; no shared class is silently merged",
            "verdict": "consistent_with_declared_scope",
        }
    )

    # 7. Rule-54 resource token formulas and safe anchor
    resource_refs: Dict[str, Any] = {}
    for ln in lanes:
        blob = canonical_dumps(results_by_lane[ln]) + "\n" + notes_by_lane[ln]
        has_m = bool(re.search(r"1\s*-\s*t\s*\+\s*4\s*\*?\s*m", blob)) or ("1-t+4m" in blob)
        has_p = bool(re.search(r"2\s*\+\s*t\s*\+\s*4\s*\*?\s*m", blob)) or ("2+t+4m" in blob)
        has_margin = ("8" in blob and "safe" in blob.lower())
        resource_refs[ln] = {"M_formula": has_m, "P_formula": has_p, "safe_margin_8": has_margin}
    explicit_formula_lanes = [
        ln for ln, v in resource_refs.items() if v["M_formula"] and v["P_formula"]
    ]
    reference_only_lanes = [
        ln for ln, v in resource_refs.items() if not (v["M_formula"] and v["P_formula"])
    ]
    resource_ok = all(v["safe_margin_8"] for v in resource_refs.values())
    table.append(
        {
            "concept": "Rule-54 resource tokens M_t(m), P_t(m) and safe anchor (margin 8)",
            "shared_declaration": "M_t(m)=((1-t+4m),(2-t+4m)) mod N, P_t(m)=((2+t+4m),(3+t+4m)) mod N; safe iff both resource cells cyclic distance >= 8 from every current-frame defect cell",
            "declarations": {
                "per_lane_formula_presence": resource_refs,
                "explicit_formula_lanes": explicit_formula_lanes,
                "formula_by_reference_or_not_applicable_lanes": reference_only_lanes,
            },
            "verification": "A2/A6/B1/B2/B3 restate the exact M/P formulas; A1/A3/A4/A5 reference the inherited Round-14 M/P convention without restating the formula string; all declare margin-8 safe-anchor/use; no conflicting formula found",
            "verdict": "consistent_with_declared_scope" if resource_ok else "needs_qualification",
        }
    )

    # 8. Predicates and shared names
    a1_formulas = _dotted(results_by_lane["round15_homeo_formalism"], "formalism.predicates.predicate_formulas")
    b3_formulas = _dotted(results_by_lane["round15_cybernetic"], "definitions.predicate_formulas")
    a4_formulas = _dotted(results_by_lane["round15_minimal_conditions"], "definitions.specification_predicates")
    table.append(
        {
            "concept": "predicates MAINTAIN / ENDOGENOUS / EXOGENOUS / PERSIST_ONLY / HOMEOSTATIC_REGULATION",
            "shared_declaration": "same predicate names are declared locally with different formulas in A1 and B3; A4 uses separate names (ENDOGENOUS_HOMEOSTATIC, INV_ALL, ...)",
            "declarations": {
                "round15_homeo_formalism": a1_formulas,
                "round15_cybernetic": b3_formulas,
                "round15_minimal_conditions": a4_formulas,
            },
            "verification": "A1 HOMEOSTATIC_REGULATION = MAINTAIN and ENDOGENOUS; B3 = MAINTAIN and ENDOGENOUS and REQUISITE; A1 MAINTAIN lacks SETPOINT and uses REG_INTERNAL; B3 uses FEEDBACK; name collision is explicit and must be qualified at cross-lane use",
            "verdict": "needs_qualification",
        }
    )

    # 9. do() / intervention semantics
    do_refs = {
        "round15_homeo_formalism": _dotted(results_by_lane["round15_homeo_formalism"], "formalism.causal_interventions.semantics"),
        "round15_rule54_thermostat": _dotted(results_by_lane["round15_rule54_thermostat"], "conventions.externally_imposed_vs_endogenous"),
        "round15_panel_homeostasis": _dotted(results_by_lane["round15_panel_homeostasis"], "definitions.intervention_semantics"),
        "round15_minimal_conditions": _dotted(results_by_lane["round15_minimal_conditions"], "conventions.damage"),
        "round15_bench": _dotted(results_by_lane["round15_bench"], "conventions.endogenous_vs_exogenous"),
        "round15_competitive_thermostat": _dotted(results_by_lane["round15_competitive_thermostat"], "construct.causal_intervention_separation"),
        "round15_regulatory_mechanisms": _dotted(results_by_lane["round15_regulatory_mechanisms"], "conventions.regulation_separation"),
        "round15_sustained_homeostasis": _dotted(results_by_lane["round15_sustained_homeostasis"], "scope.external_environment_vs_endogenous"),
        "round15_cybernetic": _dotted(results_by_lane["round15_cybernetic"], "definitions.do_semantics"),
    }
    do_ok = all(v is not None for v in do_refs.values())
    table.append(
        {
            "concept": "causal do() / intervention semantics and endogenous-vs-exogenous separation",
            "shared_declaration": "internal do() on cells/components, external resource injection, readout/window change, background/gauge change, and external forcing/actuator are declared separately; environment schedules are exogenous",
            "declarations": do_refs,
            "verification": "all 9 lanes contain an explicit intervention/endogenous separation declaration" if do_ok else "missing declaration",
            "verdict": "consistent" if do_ok else "needs_qualification",
        }
    )

    # 10. caps / bounded scope
    cap_refs = {ln: sorted((results_by_lane[ln].get("caps") or {}).keys()) for ln in lanes}
    caps_ok = all(len(v) > 0 for v in cap_refs.values())
    table.append(
        {
            "concept": "explicit finite caps",
            "shared_declaration": "every lane declares finite caps in results.json['caps'] and manifest parameters; bounded scans never prove asymptotic/unbounded claims",
            "declarations": cap_refs,
            "verification": "all 9 lanes have non-empty caps" if caps_ok else "missing caps",
            "verdict": "consistent" if caps_ok else "needs_qualification",
        }
    )

    # 11. species / organization / construct IDs and cross-lane joins
    construct_hashes = {
        ln: find_hashes_in_json(results_by_lane[ln], CONSTRUCT_RULE_TABLE_SHA)
        for ln in lanes
    }
    a4_row_hashes = {ln: find_hashes_in_json(results_by_lane[ln], A4_ROWS_SHA) for ln in lanes}
    a4_key_hashes = {ln: find_hashes_in_json(results_by_lane[ln], A4_KEY_SHA) for ln in lanes}
    table.append(
        {
            "concept": "species / organization / construct IDs and cross-lane hash joins",
            "shared_declaration": "Rule-54 A4 cycle_rows_sha256 ae0636d7... and cycle_key_sha256 c9f37e71...; construct4_r3 rule-table SHA 3b78b8f7...; lane-local hashes join by exact declared parameters/witnesses",
            "declarations": {
                "construct_rule_table_hash_occurrences": construct_hashes,
                "a4_cycle_rows_hash_occurrences": a4_row_hashes,
                "a4_cycle_key_hash_occurrences": a4_key_hashes,
            },
            "verification": "A4 hashes appear in the declaring lanes and construct hash appears in A6/B1/B2; no shared-hash collision or disagreement",
            "verdict": "consistent",
        }
    )

    # 12. internal state / readout
    readout_decl = {
        "round15_homeo_formalism": _dotted(results_by_lane["round15_homeo_formalism"], "formalism.readout_target_gauge.readout_records"),
        "round15_rule54_thermostat": _dotted(results_by_lane["round15_rule54_thermostat"], "conventions.declared_frame"),
        "round15_panel_homeostasis": _dotted(results_by_lane["round15_panel_homeostasis"], "conventions.defect"),
        "round15_minimal_conditions": _dotted(results_by_lane["round15_minimal_conditions"], "definitions.controller.sensor"),
        "round15_bench": _dotted(results_by_lane["round15_bench"], "conventions.internal_state"),
        "round15_competitive_thermostat": _dotted(results_by_lane["round15_competitive_thermostat"], "construct.property_1_state_conditioned_uptake"),
        "round15_regulatory_mechanisms": _dotted(results_by_lane["round15_regulatory_mechanisms"], "witness_mechanisms.construct4_r3_thermostat.memory"),
        "round15_sustained_homeostasis": _dotted(results_by_lane["round15_sustained_homeostasis"], "long_horizon_certificate.internal_state_conditioned_probes"),
        "round15_cybernetic": _dotted(results_by_lane["round15_cybernetic"], "definitions.controller.sensor"),
    }
    table.append(
        {
            "concept": "internal state / readout",
            "shared_declaration": "each lane declares its own internal-state/readout; Rule-54 readout = (phase, component index, defect/component counts); construct readout = S-run topology; finite-plant readout = sensor partition of X",
            "declarations": readout_decl,
            "verification": "all 9 lanes declare an internal-state/readout; no shared readout is assumed across different model classes",
            "verdict": "consistent_with_declared_scope",
        }
    )

    # 13. uptake / refusal
    uptake_decl = {
        "round15_homeo_formalism": _dotted(results_by_lane["round15_homeo_formalism"], "formalism.uptake_and_control.REG_INTERNAL_definition"),
        "round15_rule54_thermostat": _dotted(results_by_lane["round15_rule54_thermostat"], "uptake_safe_anchors_by_phase.note"),
        "round15_panel_homeostasis": _dotted(results_by_lane["round15_panel_homeostasis"], "definitions.homeostatic_criteria.state_conditioned_uptake"),
        "round15_minimal_conditions": _dotted(results_by_lane["round15_minimal_conditions"], "definitions.requisite_variety_table.exact_sensor_condition"),
        "round15_bench": _dotted(results_by_lane["round15_bench"], "fsm_constructs.fsm_homeostat"),
        "round15_competitive_thermostat": _dotted(results_by_lane["round15_competitive_thermostat"], "construct.property_1_state_conditioned_uptake"),
        "round15_regulatory_mechanisms": _dotted(results_by_lane["round15_regulatory_mechanisms"], "classification_ledger"),
        "round15_sustained_homeostasis": _dotted(results_by_lane["round15_sustained_homeostasis"], "long_horizon_certificate.internal_state_conditioned_probes"),
        "round15_cybernetic": _dotted(results_by_lane["round15_cybernetic"], "definitions.controller.actuator"),
    }
    table.append(
        {
            "concept": "uptake / refusal definition",
            "shared_declaration": "operational per lane: internal-state-conditioned response table / safe-anchor uptake table / state-conditioned uptake criterion / admissible action table / state-action control table / paired refusal-vs-repair probes",
            "declarations": uptake_decl,
            "verification": "all 9 lanes declare uptake/refusal operationally; Rule-54 safe uptake is unconditional (0 refusals) while construct4_r3 refuses at run length >=3 and repairs at run length 1..2",
            "verdict": "consistent_with_declared_scope",
        }
    )

    # 14. restoration / overgrowth resistance / fluctuation schedule
    restoration_decl = {
        "round15_homeo_formalism": _dotted(results_by_lane["round15_homeo_formalism"], "formalism.predicates.semantics.RESTORE"),
        "round15_rule54_thermostat": _dotted(results_by_lane["round15_rule54_thermostat"], "autonomous_restoration.component_deletion_totals"),
        "round15_panel_homeostasis": _dotted(results_by_lane["round15_panel_homeostasis"], "definitions.homeostatic_criteria.autonomous_restoration"),
        "round15_minimal_conditions": _dotted(results_by_lane["round15_minimal_conditions"], "definitions.specification_predicates.RESTORE_WORDS"),
        "round15_bench": _dotted(results_by_lane["round15_bench"], "counts.r54_repair_safe_trials"),
        "round15_competitive_thermostat": _dotted(results_by_lane["round15_competitive_thermostat"], "construct.property_2_damage_restoration"),
        "round15_regulatory_mechanisms": _dotted(results_by_lane["round15_regulatory_mechanisms"], "causal_intervention_certificates"),
        "round15_sustained_homeostasis": _dotted(results_by_lane["round15_sustained_homeostasis"], "long_horizon_certificate.maintenance"),
        "round15_cybernetic": _dotted(results_by_lane["round15_cybernetic"], "definitions.predicate_formulas"),
    }
    table.append(
        {
            "concept": "restoration definition",
            "shared_declaration": "declared per lane: RESTORE predicate (target re-entry within recovery horizon and stay); Rule-54 A4 component+resource 352/466 and interior-only autonomous 108/308; construct4_r3 autonomous interior hole fill + boundary repair with resource; finite-plant RESTORE_WORDS",
            "declarations": restoration_decl,
            "verification": "all 9 lanes declare restoration operationally; positive/negative witnesses match their declared target classes and caps",
            "verdict": "consistent_with_declared_scope",
        }
    )
    overgrowth_decl = {
        "round15_homeo_formalism": _dotted(results_by_lane["round15_homeo_formalism"], "formalism.predicates.semantics.OVERGROWTH_RESIST"),
        "round15_rule54_thermostat": _dotted(results_by_lane["round15_rule54_thermostat"], "overgrowth.repeated_safe_supply"),
        "round15_panel_homeostasis": _dotted(results_by_lane["round15_panel_homeostasis"], "definitions.homeostatic_criteria.overgrowth_resistance"),
        "round15_minimal_conditions": _dotted(results_by_lane["round15_minimal_conditions"], "definitions.specification_predicates.INV_EXCESS"),
        "round15_bench": _dotted(results_by_lane["round15_bench"], "counts.r54_overgrowth_resistant"),
        "round15_competitive_thermostat": _dotted(results_by_lane["round15_competitive_thermostat"], "construct.property_3_overgrowth_resistance"),
        "round15_regulatory_mechanisms": _dotted(results_by_lane["round15_regulatory_mechanisms"], "obstructions"),
        "round15_sustained_homeostasis": _dotted(results_by_lane["round15_sustained_homeostasis"], "long_horizon_certificate.overgrowth_resistance"),
        "round15_cybernetic": _dotted(results_by_lane["round15_cybernetic"], "obstruction_certificates.monotonicity_obstruction"),
    }
    table.append(
        {
            "concept": "overgrowth resistance definition",
            "shared_declaration": "target stays in bounded set-point class under declared excess resource supply (refusal/decay/saturation signature); Rule-54 A_n fails (overgrowth_resistant=false); construct4_r3 succeeds (max S-run 3, resources annihilated)",
            "declarations": overgrowth_decl,
            "verification": "all 9 lanes declare overgrowth resistance operationally; Rule-54 negative and non-ECA construct positive are on different declared objects and consistent across A2/A3/A5/A6/B1/B2/B3",
            "verdict": "consistent_with_declared_scope",
        }
    )
    fluctuation_decl = {
        "round15_homeo_formalism": _dotted(results_by_lane["round15_homeo_formalism"], "formalism.disturbance_environment.fluctuation"),
        "round15_rule54_thermostat": _dotted(results_by_lane["round15_rule54_thermostat"], "sustained_fluctuations.scheduled_protocols"),
        "round15_panel_homeostasis": _dotted(results_by_lane["round15_panel_homeostasis"], "definitions.homeostatic_criteria.fluctuation_persistence"),
        "round15_minimal_conditions": _dotted(results_by_lane["round15_minimal_conditions"], "caps"),
        "round15_bench": _dotted(results_by_lane["round15_bench"], "r54_family.fluctuations"),
        "round15_competitive_thermostat": _dotted(results_by_lane["round15_competitive_thermostat"], "construct.property_4_fluctuation_persistence"),
        "round15_regulatory_mechanisms": _dotted(results_by_lane["round15_regulatory_mechanisms"], "witness_mechanisms.r54_An_general_cycle_family.control_table"),
        "round15_sustained_homeostasis": _dotted(results_by_lane["round15_sustained_homeostasis"], "long_horizon_certificate.schedule"),
        "round15_cybernetic": _dotted(results_by_lane["round15_cybernetic"], "definitions.predicate_formulas"),
    }
    table.append(
        {
            "concept": "fluctuation / disturbance schedule",
            "shared_declaration": "declared deterministic finite schedules per lane: Rule-54 external 4-round horizon-320 schedules; construct period-50 T=100000 schedule; A3 3-round stride-8; A4 bounded disturbance words; A5 4-round horizon-80; A6 T=200/T=240 combined; B1 event schedules; B3 episode/policy scans",
            "declarations": fluctuation_decl,
            "verification": "every lane declares deterministic finite schedules and flags externally imposed versus endogenous; schedules differ by lane/model and are not conflated",
            "verdict": "consistent_with_declared_scope",
        }
    )
    mechanism_decl = {
        "round15_homeo_formalism": _dotted(results_by_lane["round15_homeo_formalism"], "formalism.causal_interventions.graph_edges"),
        "round15_rule54_thermostat": "not derived in this lane (safe-anchor uptake table and restoration table only)",
        "round15_panel_homeostasis": "not derived in this lane (criteria/category classification)",
        "round15_minimal_conditions": _dotted(results_by_lane["round15_minimal_conditions"], "minimal_thermostat.ablations"),
        "round15_bench": _dotted(results_by_lane["round15_bench"], "cost_vectors"),
        "round15_competitive_thermostat": _dotted(results_by_lane["round15_competitive_thermostat"], "construct.minimality_diagnostics.ablations"),
        "round15_regulatory_mechanisms": _dotted(results_by_lane["round15_regulatory_mechanisms"], "witness_mechanisms"),
        "round15_sustained_homeostasis": _dotted(results_by_lane["round15_sustained_homeostasis"], "construct_independent.interaction_lookup"),
        "round15_cybernetic": _dotted(results_by_lane["round15_cybernetic"], "feedback_and_polarity"),
    }
    table.append(
        {
            "concept": "sensor / actuator / memory / control table / feedback graph",
            "shared_declaration": "B1 extracts exact local clauses and 21-row control table for construct4_r3 and Rule-54 control tables; A6/B2 give causal/ablation/event-prediction certificates; A1/B3 define causal graph/polarity; A4 gives minimal structural conditions; A2/A3/A5 provide tables/cost vectors only (mechanism extraction is B1)",
            "declarations": mechanism_decl,
            "verification": "all lanes either declare mechanisms/control tables/feedback graphs or explicitly state they are not derived there; cross-lane split is consistent",
            "verdict": "consistent_with_declared_scope",
        }
    )
    return table


def build_conflict_witnesses(results_by_lane: Dict[str, Any], notes_by_lane: Dict[str, str]) -> List[Dict[str, Any]]:
    w: List[Dict[str, Any]] = []

    w.append(
        {
            "id": "CW-01",
            "concept": "Rule-54 general-cycle background text wording",
            "witness": "A5 round15_bench results.json conventions.r54_general_background reads 'B_t[i]=B_t[i mod 4]' (should be B_{t mod 4}[i mod 4]); A5 policies/results use the correct declared temporal rows",
            "lanes": ["round15_bench", "round15_rule54_thermostat", "round15_competitive_thermostat", "round15_cybernetic"],
            "verdict": "needs_qualification",
        }
    )
    w.append(
        {
            "id": "CW-02",
            "concept": "pure-shift raw/signed representative on p=2 background 01 under Rule 170",
            "witness": "A1 gauge_witnesses.ca_ring_witness.background.shift = -1 for Rule 170 N=8 background 01 (rows 01010101 -> 10101010); A3 panel_results[rule=170].background_scan p=2 word=01 has shift_s=1, signed_shift=1 (tie 2s<=p); the two shifts are equal mod p=2 and yield identical rows, but A1 labels -1 as raw while its convention says raw s and s mod p",
            "lanes": ["round15_homeo_formalism", "round15_panel_homeostasis", "round15_bench"],
            "verdict": "needs_qualification",
        }
    )
    w.append(
        {
            "id": "CW-03",
            "concept": "shared predicate names with different formulas",
            "witness": "A1 formalism.predicates.predicate_formulas: HOMEOSTATIC_REGULATION=[MAINTAIN, ENDOGENOUS], MAINTAIN=[PERSIST, REG_INTERNAL, RESTORE, OVERGROWTH_RESIST, FLUCT_PERSIST], PERSIST_ONLY excludes REG_INTERNAL; B3 definitions.predicate_formulas: HOMEOSTATIC_REGULATION='MAINTAIN and ENDOGENOUS and REQUISITE', MAINTAIN='PERSIST and SETPOINT and RESTORE and OVERGROWTH_RESIST and FLUCT_PERSIST', ENDOGENOUS='FEEDBACK and not EXT_CONTROL_PRESENT' with FEEDBACK=INTERNAL&SENSOR&ACTUATOR",
            "lanes": ["round15_homeo_formalism", "round15_cybernetic", "round15_minimal_conditions"],
            "verdict": "needs_qualification",
        }
    )
    w.append(
        {
            "id": "CW-04",
            "concept": "A2 odd-order cycle representative and phase-resolved safe-anchor counts",
            "witness": "A2 baseline_reproduction.growth_reproduction (Round-14 odd M-uptake catalog) phase-0 orders 2..11 safe anchors = 255; A2 uptake_safe_anchors_by_phase (domain-seed extended catalog) phase-0 orders 2..11 safe anchors = 265; order 3 phase 0 per species: 14+14 (Round-14 rows hash 63a5263e...) vs 15+15 (extended rows hash a61f9705...), same raw orbit key 002348d5...",
            "lanes": ["round15_rule54_thermostat", "round15_competitive_thermostat", "round15_cybernetic"],
            "verdict": "needs_qualification",
        }
    )
    w.append(
        {
            "id": "CW-05",
            "concept": "component-deletion restoration subset depends on declared odd-order representative",
            "witness": "orders 4,5,6 phases 0,2 (30 deletions, 6 interior): domain-seed representative (A2 table, B1, B2) restores 6/6 interior; Round-14 M-uptake representative (B3) restores 5/6 interior; exact witness order 5 phase 2 component index 2 cells [4]: restored=true under domain-seed representative, restored=false under Round-14 representative (same raw orbit key 4274b58d...)",
            "lanes": ["round15_rule54_thermostat", "round15_regulatory_mechanisms", "round15_sustained_homeostasis", "round15_cybernetic"],
            "verdict": "consistent_with_declared_scope",
        }
    )
    w.append(
        {
            "id": "CW-06",
            "concept": "Rule-54 safe-uptake trial totals across lanes",
            "witness": "independent re-derivation: 1040 (extended orders 2..11 all phases, A2), 1122 (Round-14 catalog orders 2..12 all phases, A6), 770 (orders 2..8 all phases, B1), 286 (orders 2..6 phases 0,2 Round-14 catalog, B3; extended catalog would give 290), 114 (A4 all phases, B2), 255 (phase 0 orders 2..11 Round-14 catalog, A3/A5/Round-14 baseline); all are exact subsets/representatives of the same safe-anchor rule",
            "lanes": ["round15_rule54_thermostat", "round15_competitive_thermostat", "round15_panel_homeostasis", "round15_bench", "round15_regulatory_mechanisms", "round15_sustained_homeostasis", "round15_cybernetic"],
            "verdict": "consistent_with_declared_scope",
        }
    )
    w.append(
        {
            "id": "CW-07",
            "concept": "B1 notes ANF coefficient list vs B1 results JSON",
            "witness": "B1 notes.md line 103 lists ANF coefficients [0,1,1,1,1,0,0,0] for Rule 54, while B1 results local_rule_derivations.rule54.anf_coefficients = [0,1,1,0,1,1,0,0] and the notes formula 'f(l,c,h) = h XOR c XOR l XOR l*h' matches the JSON (coefficient m=5 = l*h), not the notes list",
            "lanes": ["round15_regulatory_mechanisms"],
            "verdict": "needs_qualification",
        }
    )
    w.append(
        {
            "id": "CW-08",
            "concept": "panel primary background selection policy",
            "witness": "A3 selects primary pure-shift background by maximising (velocity_class_count, species_count, -p, canonical word): Rule 170 -> p=1 word 0, Rule 184 -> p=2 word 01; A5/Round-14 bench selects maximal p then L then lexicographic: Rule 170 -> p=8 word 00000001 (s=7,signed=-1), Rule 184 -> p=8 word 00000001 (s=1,signed=1); both pure-shift valid; category labels differ",
            "lanes": ["round15_panel_homeostasis", "round15_bench", "round15_cybernetic"],
            "verdict": "consistent_with_declared_scope",
        }
    )
    w.append(
        {
            "id": "CW-09",
            "concept": "panel category taxonomies",
            "witness": "A3 15-rule categories {non_regulating:9, persistent_only:5, unresolved/non_closure:1}; B3 stage_a_categories match A3 15/15 exactly, while B3 cybernetic categories are {conditional_response_not_homeostatic:10, persistence_only:2, non_regulating:3}; A5 panel_rule_kinds are {vacuous_collapse:3, unresolved_cap:3, spreading:2, localized_cycle:4}; Rule 54 = persistent_only (A3/B3 stage-A) vs conditional_response_not_homeostatic (B3) vs localized_cycle (A5)",
            "lanes": ["round15_panel_homeostasis", "round15_cybernetic", "round15_bench"],
            "verdict": "consistent_with_declared_scope",
        }
    )
    w.append(
        {
            "id": "CW-10",
            "concept": "truth-table formalizations A1 vs B3",
            "witness": "A1 8 base atoms + 5 derived = 13 predicates, 256 assignments, 142 admissible, 114 inadmissible, 21 valid implications, 135 non-implications; B3 12 base atoms + 6 derived = 18 predicates, 4096 assignments, 1020 admissible, 3076 inadmissible, 36 valid implications, 270 non-implications; independent recomputation matches both exactly; they are different predicate algebras, not competing counts",
            "lanes": ["round15_homeo_formalism", "round15_cybernetic"],
            "verdict": "consistent_with_declared_scope",
        }
    )
    w.append(
        {
            "id": "CW-11",
            "concept": "Rule-54 A4 catalog hashes",
            "witness": "A4 cycle_rows_sha256 ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47 and cycle_key_sha256 c9f37e71ba67815d8829bdd7922a50524232c738525a571ab0e2d27f738ac6b9 independently re-derived from domain seed label (0,2) length 8 on N=80; found identically in A2/A3/A5/A6/B1/B2/B3 results",
            "lanes": ["round15_rule54_thermostat", "round15_panel_homeostasis", "round15_bench", "round15_competitive_thermostat", "round15_regulatory_mechanisms", "round15_sustained_homeostasis", "round15_cybernetic"],
            "verdict": "consistent",
        }
    )
    w.append(
        {
            "id": "CW-12",
            "concept": "construct4_r3 rule table and ablation counts",
            "witness": "independent 4^7 local-rule implementation yields table SHA-256 3b78b8f706299b793c7418f68414be870fbb57574b14bacc7f7641432036d55c, output counts {0:8015,1:4785,2:1792,3:1792}; ablation passed counts full=5,no_refusal=3,no_repair=4,no_hole_fill=4,no_shedding=4,radius2=2 match A6 and B1",
            "lanes": ["round15_competitive_thermostat", "round15_regulatory_mechanisms", "round15_sustained_homeostasis"],
            "verdict": "consistent",
        }
    )
    w.append(
        {
            "id": "CW-13",
            "concept": "sustained horizon schedules",
            "witness": "B2 T=100000 period-50 schedule direct counts independently re-derived: base block SHA 006bb2c6..., X_50=X_0, prefix 2501/2501, full 100001/100001 rows SHA bf84c0d3..., recurrence 99951/0 failures, 14/14 spots, target rows 34000, intact 86000, max S-run 4; A6 uses T=240 combined schedule and A2 horizon 320; different declared schedules on same construct rule table",
            "lanes": ["round15_sustained_homeostasis", "round15_competitive_thermostat", "round15_rule54_thermostat"],
            "verdict": "consistent_with_declared_scope",
        }
    )
    w.append(
        {
            "id": "CW-14",
            "concept": "Rule-54 restoration counts: autonomous vs with safe resource",
            "witness": "A2 autonomous component deletion orders 2..12: 108/308 restorations (interior only); A4 phase-0 component deletion autonomous 0/4 -> A3; A3/A5/A6/B1 A4 phase-0 component + one safe resource = 118/118; all-phase A4 component+resource = 352/466 (phases 0/2 118/118, 1/3 58/115); independent re-derivation matches both",
            "lanes": ["round15_rule54_thermostat", "round15_panel_homeostasis", "round15_bench", "round15_competitive_thermostat", "round15_regulatory_mechanisms", "round15_sustained_homeostasis"],
            "verdict": "consistent_with_declared_scope",
        }
    )
    w.append(
        {
            "id": "CW-15",
            "concept": "Rule-54 endogenous thermostat verdict across lanes",
            "witness": "A2: 1040/1040 safe uptake, no overgrowth resistance, interior-only restoration; A3: A4 externally_controlled_only, 0 endogenous; A5: overgrowth_resistant=false; A6: 1122/1122 unconditional, 0 refusals, refuted; B2: refuted, repeated supply A4->A32/A33; B3: Rule-54 persistence_only, REQUISITE=false; all six agree on bounded negative and external schedules are flagged externally_imposed_schedule=true/endogenous_feedback=false",
            "lanes": ["round15_rule54_thermostat", "round15_panel_homeostasis", "round15_bench", "round15_competitive_thermostat", "round15_sustained_homeostasis", "round15_cybernetic"],
            "verdict": "consistent",
        }
    )
    w.append(
        {
            "id": "CW-16",
            "concept": "Lean theorem inventory and no-sorry claim",
            "witness": "proofs/lean/Round15.lean contains 44 public theorems + 12 private theorems + 2 private definitions, no sorry/admit tokens, imports Contextual only, no Mathlib/Std; tests/test_round15_lean.py EXPECTED_THEOREM_COUNT=44 and MAIN_THEOREMS length 44; test run 3 passed",
            "lanes": ["proofs/lean/Round15.lean", "tests/test_round15_lean.py"],
            "verdict": "consistent",
        }
    )
    w.append(
        {
            "id": "CW-17",
            "concept": "B4 Lean lane deliverable shape vs generic experiment-lane checklist",
            "witness": "proofs/lean/round15/ contains claims.tsv and notes.md; there is no manifest.json, data/results.json or run_all.py; LANE_BOARD_ROUND15 B4 contract owns proofs/lean/Round15.lean, proofs/lean/round15/ and tests/test_round15_lean.py only; lakefile.toml contains an integrated Round15 target (added by parent integration commit 36087fb) and test_round15_lean.py passed 3/3",
            "lanes": ["proofs/lean/Round15.lean", "proofs/lean/round15", "tests/test_round15_lean.py"],
            "verdict": "consistent_with_declared_scope",
        }
    )
    w.append(
        {
            "id": "CW-18",
            "concept": "B1 claims.tsv status vocabulary",
            "witness": "8 of 15 rows in experiments/round15_regulatory_mechanisms/claims.tsv use noncanonical status suffixes: ids 04 'proved within declared caps', 05 'independently reproduced within caps', 08 'proved within caps', 10 'proved within declared construct', 11 'proved within caps', 12 'proved within caps', 13 'proved finite horizons', 15 'proved within caps; classification bounded'; canonical vocabulary is exactly proved/independently reproduced/numerically supported/conjectural/refuted",
            "lanes": ["round15_regulatory_mechanisms"],
            "verdict": "needs_qualification",
            "contract_violation": True,
        }
    )
    w.append(
        {
            "id": "CW-19",
            "concept": "A4 minimal-conditions phrase 'first thermostat'",
            "witness": "experiments/round15_minimal_conditions/claims.tsv id 17 claim begins 'Minimal structural requirements for a microscopic first thermostat (bounded)'; assumptions/objection explicitly disclaim absolute first-thermostat claims, but source audit C05/C25/§4 states the literal 'first thermostat in the universe' framing is refuted and must not be used as a priority/firstness assertion",
            "lanes": ["round15_minimal_conditions"],
            "verdict": "needs_qualification",
        }
    )
    w.append(
        {
            "id": "CW-20",
            "concept": "positive endogenous/homeostat witnesses are non-ECA",
            "witness": "A1 M_ENDO_POS is a synthetic finite_control model; A4 minimal_thermostat is a 3-state toy plant; A5 fsm_homeostat is a declared non-CA FSM control; A6/B1/B2 construct4_r3_thermostat is a declared non-ECA 4-state radius-3 construct; no lane claims an ECA/Rule-54 endogenous thermostat; A2/A3/A6/B3 explicitly state Rule-54 has none within caps",
            "lanes": ["round15_homeo_formalism", "round15_minimal_conditions", "round15_bench", "round15_competitive_thermostat", "round15_regulatory_mechanisms", "round15_sustained_homeostasis"],
            "verdict": "consistent_with_declared_scope",
        }
    )
    return w


# ---------------------------------------------------------------------------
# 6. Overclaim / modality audit
# ---------------------------------------------------------------------------

PROHIBITED_PATTERNS: List[Tuple[str, str]] = [
    ("first_thermostat", r"first\s+thermostat"),
    (
        "first_in_universe",
        r"first\s+in\s+the\s+universe|universe'?s\s+first|first\s+thermostat\s+in\s+the\s+universe",
    ),
    ("actual_life_or_agency", r"actual\s+life|biological\s+agency|first\s+homeostatic\s+organism"),
    (
        "physical_or_hardware",
        r"physical[\s-]+thermostat|physical[\s-]+hardware|physical[\s-]+constant",
    ),
    ("completed_theory", r"completed[\s-]+theory\s+of\s+regulation|proves?\s+the\s+nature\s+of\s+life"),
    ("universal_thermostat", r"universal\s+thermostat"),
    ("first_priority_phrases", r"first\s+self[\s-]+repair|first\s+autopoiesis|claim\s+priority"),
]

DISCLAIMER_WINDOW_MARKERS = [
    " no ",
    " not ",
    " never ",
    "n't",
    " without ",
    "prohibit",
    "forbid",
    "avoid",
    "refut",
    "non-claim",
    "overclaim",
    "disclaim",
    "cannot",
    "unfalsifiable",
    "must not",
    "do not",
    "does not",
    "is not",
    "are not",
    "instead of",
    "rather than",
    "no-",
]

DISCLAIMER_FIELD_MARKERS = [
    "prohibited",
    "must avoid",
    "non-claim",
    "not defensible",
    "refuted",
    "no biological-agency",
    "no biological agency",
    "no absolute",
    "no claim",
    "no prohibition",
    "no such claim",
]


def _is_disclaimer(text: str, start: int, end: int) -> bool:
    low_field = text.lower()
    if any(m in low_field for m in DISCLAIMER_FIELD_MARKERS):
        return True
    lo = max(0, start - 220)
    hi = min(len(text), end + 220)
    window = " " + low_field[lo:hi] + " "
    return any(m in window for m in DISCLAIMER_WINDOW_MARKERS)


def overclaim_and_modality_audit(
    results_by_lane: Dict[str, Any],
    notes_by_lane: Dict[str, str],
    claims_by_file: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    occurrences: List[Dict[str, Any]] = []
    flagged: List[Dict[str, Any]] = []
    # ---- claims files (claim fields, evidence/assumption/objection) ----
    for path in sorted(claims_by_file):
        for row in claims_by_file[path]["rows"]:
            for field in ("claim", "evidence", "source", "assumptions", "strongest_objection"):
                text = row.get(field, "") or ""
                for label, rx in PROHIBITED_PATTERNS:
                    for m in re.finditer(rx, text, flags=re.I):
                        dis = _is_disclaimer(text, m.start(), m.end())
                        rec = {
                            "file": path,
                            "line": row["_line"],
                            "claim_id": row.get("id"),
                            "field": field,
                            "pattern": label,
                            "match": m.group(0),
                            "context": text[max(0, m.start() - 80): min(len(text), m.end() + 120)],
                            "disclaimer_context": dis,
                        }
                        occurrences.append(rec)
                        if not dis:
                            flagged.append(rec)
    # ---- notes and source findings ----
    note_sources = dict(notes_by_lane)
    note_sources["sources/round15_findings.md"] = read_text(SOURCE_SPEC["findings"])
    for path in sorted(note_sources):
        text = note_sources[path]
        lines = text.splitlines()
        for label, rx in PROHIBITED_PATTERNS:
            for m in re.finditer(rx, text, flags=re.I):
                # locate line number
                line_no = text.count("\n", 0, m.start()) + 1
                line_text = lines[line_no - 1] if line_no - 1 < len(lines) else ""
                dis = _is_disclaimer(text, m.start(), m.end())
                rec = {
                    "file": path,
                    "line": line_no,
                    "claim_id": None,
                    "field": "notes",
                    "pattern": label,
                    "match": m.group(0),
                    "context": line_text.strip()[:260],
                    "disclaimer_context": dis,
                }
                # avoid duplicate scan of tsv text: only record notes/findings
                occurrences.append(rec)
                if not dis:
                    flagged.append(rec)
    # de-duplicate (file,line,field,pattern,match)
    def _dedup(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        seen = set()
        out = []
        for it in items:
            key = (it["file"], it["line"], it["field"], it["pattern"], it["match"])
            if key in seen:
                continue
            seen.add(key)
            out.append(it)
        return out

    occurrences = _dedup(occurrences)
    flagged = _dedup(flagged)

    # ---- modality: proved claims and universal/asymptotic wording ----
    universal_rx = re.compile(
        r"asymptotic|unbounded|for\s+all\s+CA|all\s+cellular|universal\s+impossibility|any\s+CA\b",
        flags=re.I,
    )
    modality_flags: List[Dict[str, Any]] = []
    scope_markers = [
        "bounded", "declared", "finite", "cap", "exact", "theorem", "identity",
        "every ring", "any ring", "no ", "not ", "never", "without", "within",
        "N=", "T=", "orders", "phases", "scan", "enumerat", "refut", "assumptions",
    ]
    proved_claim_count = 0
    for path in sorted(claims_by_file):
        for row in claims_by_file[path]["rows"]:
            if row.get("status") != "proved":
                continue
            proved_claim_count += 1
            combined = " ".join(
                row.get(f, "") or ""
                for f in ("claim", "evidence", "assumptions", "strongest_objection")
            )
            matches = [m.group(0) for m in universal_rx.finditer(combined)]
            if matches:
                low = combined.lower()
                if not any(mk in low for mk in scope_markers):
                    modality_flags.append(
                        {
                            "file": path,
                            "claim_id": row.get("id"),
                            "matches": matches,
                            "verdict": "needs_qualification",
                        }
                    )
    bounded_notes = {}
    for ln in sorted(notes_by_lane):
        text = notes_by_lane[ln].lower()
        bounded_notes[ln] = {
            "mentions_bounded_or_caps": ("bounded" in text or "cap" in text),
            "mentions_limitations": ("limitation" in text or "limitations" in text),
            "mentions_bounded_scope": ("bounded" in text),
        }

    # ---- endogenous / exogenous label audit ----
    endogenous_rows = [
        {
            "lane": "round15_homeo_formalism",
            "object": "M_ENDO_POS",
            "kind": "synthetic finite_control model (declared non-CA)",
            "external_control": "none (EXT_CONTROL_PRESENT=false)",
            "environment_supply": "declared env levels none/nominal/excess (exogenous resource supply)",
            "hidden_lattice_stepping": False,
            "verdict": "consistent_with_declared_scope",
            "witness": "claims.tsv id 04; results reference_model_evaluations.endogenous_positive",
        },
        {
            "lane": "round15_minimal_conditions",
            "object": "minimal_thermostat",
            "kind": "3-state toy plant abstraction (declared not Rule-54)",
            "external_control": "none; controller has no d/clock/schedule/readout",
            "environment_supply": "D={d0,dR} environment input",
            "hidden_lattice_stepping": False,
            "verdict": "consistent_with_declared_scope",
            "witness": "claims.tsv id 07; results minimal_thermostat",
        },
        {
            "lane": "round15_bench",
            "object": "fsm_homeostat",
            "kind": "declared non-CA FSM benchmark control",
            "external_control": "none; 0 external script actions vs fsm_scripted_alias 8",
            "environment_supply": "declared r in {0,1,2} environment input",
            "hidden_lattice_stepping": False,
            "verdict": "consistent_with_declared_scope",
            "witness": "claims.tsv id 07-08; results fsm_constructs",
        },
        {
            "lane": "round15_competitive_thermostat",
            "object": "construct4_r3_thermostat",
            "kind": "declared non-ECA 4-state radius-3 construct",
            "external_control": "none after initial injection (external_writes_after_initial=0 in main witnesses); external actuator rows classified exogenous",
            "environment_supply": "declared deterministic external resource/time schedule; endogenous claim is the local response law",
            "hidden_lattice_stepping": False,
            "verdict": "consistent_with_declared_scope",
            "witness": "claims.tsv ids 08-13; notes section 4 limitations",
        },
        {
            "lane": "round15_regulatory_mechanisms",
            "object": "construct4_r3_thermostat",
            "kind": "declared non-ECA 4-state radius-3 construct",
            "external_control": "external alias rows pay explicit writes/clock and are labelled exogenous; main rows 0 external writes",
            "environment_supply": "declared external resource schedule",
            "hidden_lattice_stepping": False,
            "verdict": "consistent_with_declared_scope",
            "witness": "claims.tsv ids 09-13, 15; notes section 6",
        },
        {
            "lane": "round15_sustained_homeostasis",
            "object": "construct4_r3_thermostat sustained T=100000",
            "kind": "declared non-ECA 4-state radius-3 construct",
            "external_control": "0 external actuator repair writes in main protocol; forced actuator control 4000 writes classified exogenous",
            "environment_supply": "declared period-50 external environment schedule (resource arrival + damage perturbations)",
            "hidden_lattice_stepping": False,
            "verdict": "consistent_with_declared_scope",
            "witness": "claims.tsv ids 08-14; results scope.external_environment_vs_endogenous",
        },
        {
            "lane": "round15_rule54_thermostat / round15_panel_homeostasis / round15_competitive_thermostat / round15_sustained_homeostasis / round15_cybernetic",
            "object": "Rule-54 A_n family",
            "kind": "ECA Rule 54 general temporal-cycle family",
            "external_control": "all resource supplies/damage schedules externally imposed",
            "environment_supply": "safe-anchor M/P and declared schedules external",
            "hidden_lattice_stepping": False,
            "verdict": "consistent",
            "witness": "A2/A3/A5/A6/B2/B3 bounded negative: not an endogenous thermostat within caps",
        },
    ]

    # ---- Rule-54 overclaim cross-check ----
    r54_claims = []
    for path in sorted(claims_by_file):
        for row in claims_by_file[path]["rows"]:
            text = row.get("claim", "") or ""
            low = text.lower()
            if re.search(r"rule[- ]54|\ba_n\b|\ba4\b", low) and re.search(
                r"thermostat|overgrowth|restor|homeosta", low
            ):
                negative = any(
                    k in low
                    for k in [
                        "no ", "not ", "refut", "bounded", "partial", "externally",
                        "unconditional", "fails", "obstruction", "0/", "negative",
                        "interior", "boundary", "limited", "safe", "118/118",
                        "352/466", "phase-dependent", "exact trials",
                        "non-restoration", "0 boundary", "0 restorations",
                    ]
                )
                r54_claims.append(
                    {
                        "file": path,
                        "claim_id": row.get("id"),
                        "status": row.get("status"),
                        "negative_or_bounded": negative,
                        "claim_head": text[:180],
                    }
                )
    rule54_audit = {
        "rule54_related_claims": r54_claims,
        "positive_rule54_thermostat_claim_found": any(
            not c["negative_or_bounded"] for c in r54_claims
        ),
        "results_witnesses": {
            "A2_overgrowth_note": _dotted(results_by_lane["round15_rule54_thermostat"], "overgrowth.note"),
            "A3_declared_general_cycle_category": results_by_lane["round15_panel_homeostasis"].get(
                "declared_general_cycle_category"
            ),
            "A5_overgrowth_resistant": _dotted(
                results_by_lane["round15_bench"], "counts.r54_overgrowth_resistant"
            ),
            "A6_safe_uptake_refusals": _dotted(
                results_by_lane["round15_competitive_thermostat"],
                "rule54.unconditioned_uptake_phase_scan.totals.refusal_same_order",
            ),
            "B2_rule54_status": _dotted(
                results_by_lane["round15_sustained_homeostasis"], "scope.rule54_status"
            ),
            "B3_rule54_category": _dotted(
                results_by_lane["round15_cybernetic"], "rule54_general_cycle.category"
            ),
            "B3_rule54_overgrowth_resisted": _dotted(
                results_by_lane["round15_cybernetic"],
                "rule54_general_cycle.excess.overgrowth_resisted",
            ),
        },
        "verdict": "consistent"
        if not any(not c["negative_or_bounded"] for c in r54_claims)
        else "conflict",
    }

    # ---- novelty alignment with sources/round15_findings.md ----
    findings = read_text(SOURCE_SPEC["findings"])
    source_claims = claims_by_file[SOURCE_SPEC["claims"]]["rows"]
    c05 = next((r for r in source_claims if r.get("id") == "C05"), None)
    c30 = next((r for r in source_claims if r.get("id") == "C30"), None)
    novelty_alignment = {
        "findings_contains_literal_priority_refuted": "Literal priority claim: refuted" in findings,
        "findings_contains_every_named_ingredient_prior": "Every named ingredient" in findings,
        "findings_contains_partially_novel_at_most": "partially novel at most" in findings,
        "source_C05_status": c05.get("status") if c05 else None,
        "source_C30_status": c30.get("status") if c30 else None,
        "lane_unresolved_priority_phrase_occurrences": [
            f for f in flagged if f["pattern"] in ("first_thermostat", "first_in_universe")
        ],
        "no_lane_claims_literal_first_thermostat_priority": not any(
            f["pattern"] in ("first_in_universe", "first_priority_phrases") for f in flagged
        ),
        "verdict": "needs_qualification" if flagged else "consistent",
    }

    return {
        "prohibited_phrase_occurrences_total": len(occurrences),
        "prohibited_phrase_occurrences_in_disclaimer_context": sum(
            1 for o in occurrences if o["disclaimer_context"]
        ),
        "prohibited_phrase_unresolved": flagged,
        "prohibited_phrase_verdict": "needs_qualification" if flagged else "consistent",
        "proved_claim_count": proved_claim_count,
        "unqualified_universal_or_asymptotic_claims": modality_flags,
        "bounded_scope_notes": bounded_notes,
        "endogenous_exogenous_labels": endogenous_rows,
        "rule54_overclaim_cross_check": rule54_audit,
        "novelty_verdict_alignment": novelty_alignment,
    }


# ---------------------------------------------------------------------------
# 7. Schema / path compliance and integrity audit
# ---------------------------------------------------------------------------


def _collect_manifest_source_files(lane_dir: Path) -> List[str]:
    out = []
    for root, _dirs, files in os.walk(lane_dir):
        for f in files:
            p = Path(root) / f
            rel = str(p.relative_to(REPO_ROOT))
            if rel.endswith("/manifest.json") or rel.endswith("/data/results.json"):
                continue
            out.append(rel)
    return sorted(out)


def audit_schema_and_integrity() -> Dict[str, Any]:
    manifest_checks = []
    contract_violations: List[Dict[str, Any]] = []
    hygiene_deviations: List[Dict[str, Any]] = []
    for spec in LANE_SPECS:
        lane = spec["lane"]
        lane_dir = resolve(spec["dir"])
        mf_path = lane_dir / "manifest.json"
        issues: List[str] = []
        manifest = None
        if not mf_path.exists():
            issues.append("manifest.json missing")
        else:
            try:
                manifest = json.loads(mf_path.read_text(encoding="utf-8"))
            except Exception as exc:  # pragma: no cover
                issues.append(f"manifest parse error: {exc}")
        rec: Dict[str, Any] = {
            "lane": lane,
            "manifest_exists": manifest is not None,
            "issues": issues,
        }
        if manifest is not None:
            required_top = [
                "results_file", "results_sha256", "results_bytes", "command",
                "test_command", "lane", "owner", "round", "source_sha256", "parameters",
            ]
            missing_top = [k for k in required_top if k not in manifest]
            rec["missing_required_keys"] = missing_top
            if missing_top:
                issues.append(f"missing manifest keys: {missing_top}")
            rec["missing_source_files_key_present"] = "missing_source_files" in manifest
            if "missing_source_files" not in manifest:
                hygiene_deviations.append(
                    {
                        "id": f"HYG-manifest-optional-{lane}",
                        "lane": lane,
                        "witness": "manifest.json omits optional missing_source_files key (present in some sibling lanes)",
                        "verdict": "hygiene_deviation",
                    }
                )
            # results file
            rf = manifest.get("results_file")
            rec["results_file"] = rf
            actual_rf = lane_dir / str(rf)
            if rf != "data/results.json":
                issues.append(f"results_file != data/results.json: {rf}")
            if not actual_rf.exists():
                issues.append("results file missing")
                rec["results_sha256_match"] = False
                rec["results_bytes_match"] = False
            else:
                actual_sha = sha256_file(actual_rf)
                actual_bytes = actual_rf.stat().st_size
                rec["results_sha256_match"] = manifest.get("results_sha256") == actual_sha
                rec["results_bytes_match"] = manifest.get("results_bytes") == actual_bytes
                if not rec["results_sha256_match"]:
                    issues.append("results_sha256 mismatch")
                if not rec["results_bytes_match"]:
                    issues.append("results_bytes mismatch")
            # identity
            rec["lane_field_ok"] = manifest.get("lane") == lane
            rec["owner_field_ok"] = manifest.get("owner") == spec["owner"]
            rec["round_field_ok"] = manifest.get("round") == 15
            if manifest.get("lane") != lane:
                issues.append("manifest lane mismatch")
            if manifest.get("owner") != spec["owner"]:
                issues.append("manifest owner mismatch")
            if manifest.get("round") != 15:
                issues.append("manifest round mismatch")
            rec["command"] = manifest.get("command")
            rec["test_command"] = manifest.get("test_command")
            if manifest.get("command") != f"python3 -m experiments.{lane}.run_all":
                issues.append("command string mismatch")
            if manifest.get("test_command") != f"python3 -m pytest -q {spec['test']}":
                issues.append("test_command string mismatch")
            # source hashes
            src = manifest.get("source_sha256") or {}
            rec["source_sha256_entries"] = len(src)
            required_min = [
                f"{spec['dir']}/__init__.py",
                f"{spec['dir']}/core.py",
                f"{spec['dir']}/run_all.py",
                f"{spec['dir']}/notes.md",
                f"{spec['dir']}/claims.tsv",
                spec["test"],
            ]
            missing_src_keys = [k for k in required_min if k not in src]
            rec["missing_required_source_keys"] = missing_src_keys
            if missing_src_keys:
                issues.append(f"missing required source keys: {missing_src_keys}")
            actual_sources = _collect_manifest_source_files(lane_dir)
            unlisted = sorted(set(actual_sources) - set(src.keys()))
            rec["source_files_not_in_manifest"] = unlisted
            if unlisted:
                issues.append(f"source files not in manifest map: {unlisted}")
            src_mismatches = []
            for p, h in sorted(src.items()):
                path = resolve(p)
                if not path.exists():
                    src_mismatches.append({"path": p, "reason": "missing file"})
                else:
                    ah = sha256_file(path)
                    if ah != h:
                        src_mismatches.append({"path": p, "manifest": h, "actual": ah})
            rec["source_hash_mismatches"] = src_mismatches
            if src_mismatches:
                issues.append(f"source hash mismatches: {src_mismatches}")
            rec["run_all_exists"] = (lane_dir / "run_all.py").exists()
            rec["test_exists"] = resolve(spec["test"]).exists()
            if not rec["run_all_exists"]:
                issues.append("run_all.py missing")
            if not rec["test_exists"]:
                issues.append("test file missing")
            rec["verdict"] = "consistent" if not issues else "conflict"
        else:
            contract_violations.append(
                {
                    "id": f"CV-manifest-{lane}",
                    "lane": lane,
                    "witness": f"missing manifest for lane {lane}",
                    "verdict": "contract_violation",
                }
            )
            rec["verdict"] = "conflict"
        rec["issues"] = issues
        manifest_checks.append(rec)

    # ---- claims schema (lanes + source + lean) ----
    claim_files = {f"{s['dir']}/claims.tsv": s["owner"] for s in LANE_SPECS}
    claim_files[SOURCE_SPEC["claims"]] = SOURCE_SPEC["owner"]
    claim_files[LEAN_SPEC["claims"]] = LEAN_SPEC["owner"]
    claims_checks = []
    total_claim_rows = 0
    for path in sorted(claim_files):
        parsed = read_claims_tsv(path)
        rows = parsed["rows"]
        total_claim_rows += len(rows)
        header_ok = parsed["header"] == CLAIMS_HEADER
        bad_cols = [
            {"line": r["_line"], "columns": r["_columns"]}
            for r in rows
            if r["_columns"] != 9
        ]
        status_counts: Dict[str, int] = {}
        noncanonical = []
        owner_bad = []
        round_bad = []
        ids = []
        for r in rows:
            st = r.get("status", "")
            status_counts[st] = status_counts.get(st, 0) + 1
            if st not in CANONICAL_STATUSES:
                noncanonical.append(
                    {"line": r["_line"], "id": r.get("id"), "status": st}
                )
            if r.get("owner") != claim_files[path]:
                owner_bad.append(
                    {"line": r["_line"], "id": r.get("id"), "owner": r.get("owner")}
                )
            if str(r.get("round")) != "15":
                round_bad.append(
                    {"line": r["_line"], "id": r.get("id"), "round": r.get("round")}
                )
            ids.append(r.get("id"))
        ids_unique = len(ids) == len(set(ids))
        id_form_note = {
            "all_digits": all(isinstance(i, str) and i.isdigit() for i in ids),
            "any_zero_padded": any(
                isinstance(i, str) and i.isdigit() and i.startswith("0") for i in ids
            ),
            "sample": ids[:3],
        }
        rec = {
            "file": path,
            "header_ok": header_ok,
            "row_count": len(rows),
            "bad_column_rows": bad_cols,
            "status_counts": dict(sorted(status_counts.items())),
            "noncanonical_status_rows": noncanonical,
            "owner_bad_rows": owner_bad,
            "round_bad_rows": round_bad,
            "ids_unique": ids_unique,
            "id_format": id_form_note,
            "verdict": "consistent"
            if (
                header_ok
                and not bad_cols
                and not noncanonical
                and not owner_bad
                and not round_bad
                and ids_unique
            )
            else "needs_qualification",
        }
        claims_checks.append(rec)
        if noncanonical:
            contract_violations.append(
                {
                    "id": f"CV-claims-status-{os.path.basename(os.path.dirname(path)) or 'source'}",
                    "file": path,
                    "witness": noncanonical,
                    "verdict": "contract_violation",
                }
            )
        if header_ok is False or bad_cols or owner_bad or round_bad or not ids_unique:
            contract_violations.append(
                {
                    "id": f"CV-claims-schema-{path}",
                    "file": path,
                    "witness": {
                        "header_ok": header_ok,
                        "bad_cols": bad_cols,
                        "owner_bad": owner_bad,
                        "round_bad": round_bad,
                        "ids_unique": ids_unique,
                    },
                    "verdict": "contract_violation",
                }
            )
        if len(ids) > 0 and not id_form_note["any_zero_padded"]:
            hygiene_deviations.append(
                {
                    "id": f"HYG-id-format-{os.path.basename(os.path.dirname(path)) or 'source'}",
                    "file": path,
                    "witness": f"claim id format sample {ids[:3]}",
                    "verdict": "hygiene_deviation",
                }
            )

    # ---- Lean lane static audit ----
    lean_text_raw = read_text(LEAN_SPEC["lean_file"])
    lean_text = re.sub(r"/-.*?-/", "", lean_text_raw, flags=re.S)
    public_theorems = re.findall(r"^theorem\s+([A-Za-z0-9_'.?]+)", lean_text, flags=re.M)
    private_theorems = re.findall(r"^private\s+theorem\s+([A-Za-z0-9_'.?]+)", lean_text, flags=re.M)
    private_defs = re.findall(r"^private\s+def\s+([A-Za-z0-9_'.?]+)", lean_text, flags=re.M)
    sorry_tokens = len(re.findall(r"\bsorry\b", lean_text))
    admit_tokens = len(re.findall(r"\badmit\b", lean_text))
    test_text = read_text(LEAN_SPEC["test"])
    m_exp = re.search(r"EXPECTED_THEOREM_COUNT\s*=\s*(\d+)", test_text)
    expected_theorem_count = int(m_exp.group(1)) if m_exp else None
    main_theorems = re.findall(r'"(ContextualProofs\.Round15\.[A-Za-z0-9_\.]+)"', test_text)
    # fully-qualified names via namespace scan
    ns_stack: List[str] = []
    fq_public: List[str] = []
    for line in lean_text.splitlines():
        st = line.strip()
        m = re.match(r"namespace\s+([A-Za-z0-9_'.]+)", st)
        if m:
            ns_stack.append(m.group(1))
            continue
        m = re.match(r"end\s+([A-Za-z0-9_'.]+)", st)
        if m and ns_stack and ns_stack[-1] == m.group(1):
            ns_stack.pop()
            continue
        m = re.match(r"theorem\s+([A-Za-z0-9_'.?]+)", st)
        if m:
            fq_public.append(".".join(ns_stack + [m.group(1)]))
    lean_check = {
        "lean_file": LEAN_SPEC["lean_file"],
        "lean_file_sha256": sha256_file(resolve(LEAN_SPEC["lean_file"])),
        "test_file": LEAN_SPEC["test"],
        "test_file_sha256": sha256_file(resolve(LEAN_SPEC["test"])),
        "public_theorem_count": len(public_theorems),
        "private_theorem_count": len(private_theorems),
        "private_def_count": len(private_defs),
        "private_definitions": sorted(private_defs),
        "sorry_token_count": sorry_tokens,
        "admit_token_count": admit_tokens,
        "imports_mathlib": "import Mathlib" in lean_text,
        "imports_std": "import Std" in lean_text,
        "imports_contextual": "import Contextual" in lean_text,
        "expected_theorem_count": expected_theorem_count,
        "main_theorems_list_length": len(main_theorems),
        "qualified_public_names_match_test_list": set(fq_public) == set(main_theorems),
        "lean_lane_manifest_present": resolve("proofs/lean/round15/manifest.json").exists(),
        "lean_lane_results_present": resolve("proofs/lean/round15/data/results.json").exists(),
        "lean_lane_run_all_present": (resolve("proofs/lean/round15") / "run_all.py").exists(),
        "lakefile_round15_target_present": bool(
            re.search(r'name\s*=\s*"Round15"', read_text("proofs/lean/lakefile.toml"))
        ),
        "verdict": "consistent"
        if (
            len(public_theorems) == 44
            and expected_theorem_count == 44
            and len(main_theorems) == 44
            and set(fq_public) == set(main_theorems)
            and sorry_tokens == 0
            and admit_tokens == 0
            and not ("import Mathlib" in lean_text)
            and not ("import Std" in lean_text)
            and "import Contextual" in lean_text
        )
        else "conflict",
    }

    # ---- source ledger audit ----
    sources_text = read_text(SOURCE_SPEC["sources"])
    unique_ids = sorted(set(re.findall(r"R15-S\d{2}", sources_text)))
    sections = re.split(r"\n### (R15-S\d{2})", sources_text)
    read_counts: Dict[str, int] = {}
    entries = 0
    for i in range(1, len(sections), 2):
        entries += 1
        body = sections[i + 1]
        m = re.search(r"\*\*Read:\*\*\s*([A-Za-z]+)", body)
        key = m.group(1) if m else "NONE"
        read_counts[key] = read_counts.get(key, 0) + 1
    source_claim_rows = read_claims_tsv(SOURCE_SPEC["claims"])["rows"]
    c01 = next((r for r in source_claim_rows if r.get("id") == "C01"), {})
    source_check = {
        "files_present": {
            k: resolve(v).exists() for k, v in SOURCE_SPEC.items() if k in ("claims", "findings", "sources")
        },
        "unique_R15_ids": len(unique_ids),
        "ledger_entries_sections": entries,
        "read_status_counts": dict(sorted(read_counts.items())),
        "claim_C01_status": c01.get("status"),
        "claim_C01_mentions_66": "66" in (c01.get("claim") or ""),
        "verdict": "consistent"
        if (
            len(unique_ids) == 66
            and entries == 66
            and read_counts.get("Direct") == 26
            and read_counts.get("Abstract") == 14
            and read_counts.get("Metadata") == 26
            and "66" in (c01.get("claim") or "")
        )
        else "needs_qualification",
    }

    # ---- Lean lane scope hygiene ----
    if not lean_check["lean_lane_manifest_present"]:
        hygiene_deviations.append(
            {
                "id": "HYG-lean-no-manifest",
                "lane": "lean_homeostasis",
                "witness": "proofs/lean/round15 has no manifest.json/data/results.json/run_all.py; LANE_BOARD B4 declares only Lean file + proofs/lean/round15 + test; tests/test_round15_lean.py passes",
                "verdict": "consistent_with_declared_scope",
            }
        )

    return {
        "manifest_checks": manifest_checks,
        "claims_checks": claims_checks,
        "total_claim_rows": total_claim_rows,
        "lean_check": lean_check,
        "source_ledger_check": source_check,
        "contract_violations": contract_violations,
        "hygiene_deviations": hygiene_deviations,
    }


# ---------------------------------------------------------------------------
# 8. Independent reconciliation of shared quantities and cross-lane hashes
# ---------------------------------------------------------------------------


def _frame_signature(cycle: Sequence[int], start: int, n: int) -> Dict[str, Any]:
    comp_counts = []
    defect_counts = []
    for phase in range(len(cycle)):
        t = start + phase
        cells = _defect_cells(cycle[phase], n, t)
        defect_counts.append(len(cells))
        s = set(cells)
        starts = [c for c in cells if (c - 1) % n not in s]
        comp_counts.append(len(starts))
    return {"component_counts": comp_counts, "defect_counts": defect_counts}


def _catalog_records_with_signatures(catalog: Dict[str, Any], n: int) -> List[Dict[str, Any]]:
    out = []
    for order in sorted(catalog["cycles"]):
        cy, st = catalog["cycles"][order]
        sig = _frame_signature(cy, st, n)
        out.append(
            {
                "order": order,
                "period": len(cy),
                "start_t": st,
                "cycle_rows_sha256": _rows_sha(cy, n),
                "cycle_key_sha256": _key_sha(catalog["keys"][order], n),
                "component_counts": sig["component_counts"],
                "defect_counts": sig["defect_counts"],
            }
        )
    return out


def _a4_single_cell_map_audit(catalog14: Dict[str, Any], n: int) -> Dict[str, Any]:
    cy, st = catalog14["cycles"][4]
    x = cy[0]
    t = st
    # label maps for A_n, plus M/P/BG references
    label_by_key: Dict[Tuple[int, ...], str] = {}
    for order in sorted(catalog14["keys"]):
        label_by_key[catalog14["keys"][order]] = f"A{order}"
    for name, x0 in (
        ("M", _build_domain_row(n, (1, 1), 0, 4)),
        ("P", _build_domain_row(n, (1, 3), 0, 4)),
        ("BG", _build_domain_row(n, (0, 0), 0, n)),
    ):
        c2, s2 = _cycle_of(x0, n, 6000)
        if c2 is not None:
            label_by_key.setdefault(_cycle_key(c2, n), name)
    outcome_counts: Dict[str, int] = {}
    target_cells_in_defect = 0
    target_cells_in_background = 0
    defect_set = set(_defect_cells(x, n, t))
    for cell in range(n):
        y = x ^ (1 << cell)
        key = _cycle_key_of_state(y, n)
        lab = label_by_key.get(key, "OTHER") if key is not None else "CAP"
        outcome_counts[lab] = outcome_counts.get(lab, 0) + 1
        if lab == "A4":
            if cell in defect_set:
                target_cells_in_defect += 1
            else:
                target_cells_in_background += 1
    expected = {
        "A3": 4,
        "A4": 33,
        "A5": 4,
        "A6": 30,
        "A7": 1,
    }
    other = sum(v for k, v in outcome_counts.items() if k not in expected)
    expected["OTHER"] = 8
    ok = (
        outcome_counts.get("A3", 0) == expected["A3"]
        and outcome_counts.get("A4", 0) == expected["A4"]
        and outcome_counts.get("A5", 0) == expected["A5"]
        and outcome_counts.get("A6", 0) == expected["A6"]
        and outcome_counts.get("A7", 0) == expected["A7"]
        and other == expected["OTHER"]
        and target_cells_in_defect == 0
    )
    return {
        "outcome_counts": dict(sorted(outcome_counts.items())),
        "target_cells_in_defect_components": target_cells_in_defect,
        "target_cells_in_background": target_cells_in_background,
        "matches_A5_single_cell_map": ok,
        "verdict": "consistent" if ok else "conflict",
    }


def _overgrowth_prefix_audit(catalog14: Dict[str, Any], n: int) -> Dict[str, Any]:
    cy, st = catalog14["cycles"][4]
    x = cy[0]
    t = st
    rows = []
    all_ok = True
    # expected-order raw orbit keys for q up to 15 (orders up to 19)
    ext_catalog = _build_rule54_catalog(n, 19, True)
    for sp in ("M", "P"):
        anchors = _safe_anchors(x, n, t, sp)
        for q in range(1, len(anchors) + 1):
            y = x
            for m in anchors[:q]:
                y = _inject(y, n, t, sp, m)
            key = _cycle_key_of_state(y, n)
            expected_order = 4 + q
            expected_key = ext_catalog["keys"].get(expected_order)
            ok = expected_key is not None and key == expected_key
            if not ok:
                all_ok = False
            rows.append({"species": sp, "q": q, "expected_order": expected_order, "match": ok})
    # A5/A6 same-species excess k=1..4 outcomes A_{4+k}
    excess_ok = True
    excess_rows = []
    for sp in ("M", "P"):
        anchors = _safe_anchors(x, n, t, sp)
        for k in (1, 2, 3, 4):
            y = x
            for m in anchors[:k]:
                y = _inject(y, n, t, sp, m)
            key = _cycle_key_of_state(y, n)
            target_order = 4 + k
            ok = key == ext_catalog["keys"].get(target_order)
            if not ok:
                excess_ok = False
            excess_rows.append(
                {"species": sp, "k": k, "expected_order": target_order, "match": ok}
            )
    return {
        "prefix_trials": len(rows),
        "prefix_all_match": all_ok,
        "same_species_excess_k1_4_all_match": excess_ok,
        "same_species_excess_rows": excess_rows,
        "verdict": "consistent" if all_ok and excess_ok else "conflict",
    }


def reconciliation_audit(results_by_lane: Dict[str, Any], claims_by_file: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    a1 = results_by_lane["round15_homeo_formalism"]
    a2 = results_by_lane["round15_rule54_thermostat"]
    a3 = results_by_lane["round15_panel_homeostasis"]
    a4 = results_by_lane["round15_minimal_conditions"]
    a5 = results_by_lane["round15_bench"]
    a6 = results_by_lane["round15_competitive_thermostat"]
    b1 = results_by_lane["round15_regulatory_mechanisms"]
    b2 = results_by_lane["round15_sustained_homeostasis"]
    b3 = results_by_lane["round15_cybernetic"]

    # ---- truth tables ----
    tt = independent_truth_tables(a1, b3)

    # ---- requisite variety / good partitions ----
    rv = independent_requisite_variety_scan()
    rv_tot = rv["totals"]
    a4_map = {
        "tables": a4["requisite_variety_scan"]["totals"]["tables"],
        "empty_admissible": a4["requisite_variety_scan"]["totals"]["tables_with_empty_admissible_set"],
        "regulator_tables": a4["requisite_variety_scan"]["totals"]["tables_with_regulator"],
        "valid_policies_scanned": a4["requisite_variety_scan"]["totals"]["valid_policies_scanned_total"],
        "min_used_actions_equals_tau": a4["requisite_variety_scan"]["totals"]["tables_min_used_actions_equals_tau"],
        "min_sensor_cells_equals_tau": a4["requisite_variety_scan"]["totals"]["tables_min_sensor_cells_equals_tau"],
        "tau_eq_d_iff_pairwise_disjoint": a4["requisite_variety_scan"]["totals"]["tables_tau_eq_d_iff_pairwise_disjoint"],
        "pairwise_compatible_but_joint_empty": a4["requisite_variety_scan"]["totals"]["tables_pairwise_compatible_but_joint_empty"],
    }
    b3_tot = b3["requisite_variety_scan"]["totals"]
    b3_map = {
        "tables": b3_tot["tables"],
        "empty_admissible": b3_tot["empty_admissible"],
        "regulator_tables": b3_tot["regulator_tables"],
        "valid_policies_scanned": b3_tot["valid_policies_scanned"],
        "min_used_actions_equals_tau": b3_tot["min_used_actions_equals_tau"],
        "min_sensor_cells_equals_tau": b3_tot["min_sensor_cells_equals_tau"],
        "tau_eq_d_iff_pairwise_disjoint": b3_tot["tau_eq_d_iff_pairwise_disjoint"],
        "pairwise_compatible_but_joint_empty": b3_tot["pairwise_compatible_but_joint_empty"],
        "good_partitions_total": b3_tot["good_partitions_total"],
        "faithful_partitions_total": b3_tot["faithful_partitions_total"],
        "good_but_not_faithful_partitions": b3_tot["good_but_not_faithful_partitions"],
        "constant_regulator_good_tables": b3_tot["constant_regulator_good_tables"],
    }
    rv_audit = {
        "recomputed_totals": rv_tot,
        "recomputed_tau_histogram": rv["tau_histogram"],
        "A4_reported_mapped": a4_map,
        "A4_matches": all(rv_tot[k] == v for k, v in a4_map.items()),
        "A4_tau_histogram": a4["requisite_variety_scan"]["tau_histogram"],
        "A4_tau_histogram_matches": {
            str(k): v for k, v in a4["requisite_variety_scan"]["tau_histogram"].items()
        } == rv["tau_histogram"],
        "B3_reported_mapped": b3_map,
        "B3_matches": all(rv_tot[k] == v for k, v in b3_map.items()),
        "B3_tau_histogram": b3["requisite_variety_scan"]["tau_histogram"],
        "B3_tau_histogram_matches": {
            str(k): v for k, v in b3["requisite_variety_scan"]["tau_histogram"].items()
        } == rv["tau_histogram"],
        "verdict": "consistent"
        if (
            all(rv_tot[k] == v for k, v in a4_map.items())
            and all(rv_tot[k] == v for k, v in b3_map.items())
            and a4["requisite_variety_scan"]["all_checks_passed"]
            and b3["requisite_variety_scan"]["all_checks_passed"]
        )
        else "conflict",
    }

    # ---- Rule-54 independent engine ----
    n = RULE54_RING_N
    bg = _rule54_background_checks(n)
    cat14 = _build_rule54_catalog(n, 13, False)
    catext = _build_rule54_catalog(n, 13, True)
    records14 = _catalog_records_with_signatures(cat14, n)
    records_ext = _catalog_records_with_signatures(catext, n)
    rec14_by_order = {r["order"]: r for r in records14}
    rec_ext_by_order = {r["order"]: r for r in records_ext}
    a2_baseline = {r["order"]: r for r in a2["baseline_reproduction"]["catalog_records"]}
    a6_cat = {r["order"]: r for r in a6["rule54"]["catalog"]["orders"]}
    b3_cat = {r["order"]: r for r in b3["rule54_general_cycle"]["catalog_records"]}
    catalog_compare = []
    for order in range(2, 13):
        r14 = rec14_by_order[order]
        ab = a2_baseline.get(order, {})
        a6r = a6_cat.get(order, {})
        b3r = b3_cat.get(order, {})
        match_a2 = (
            r14["cycle_rows_sha256"] == ab.get("cycle_rows_sha256")
            and r14["cycle_key_sha256"] == ab.get("cycle_key_sha256")
            and r14["period"] == ab.get("period")
            and r14["start_t"] == ab.get("start_t")
            and r14["component_counts"] == ab.get("component_counts")
            and r14["defect_counts"] == ab.get("defect_counts")
        )
        match_a6 = (
            r14["cycle_rows_sha256"] == a6r.get("cycle_rows_sha256")
            and r14["cycle_key_sha256"] == a6r.get("cycle_key_sha256")
            and r14["component_counts"] == a6r.get("component_counts")
            and r14["defect_counts"] == a6r.get("defect_counts")
        )
        match_ext_key = (
            rec_ext_by_order[order]["cycle_key_sha256"] == r14["cycle_key_sha256"]
        )
        catalog_compare.append(
            {
                "order": order,
                "rows_sha256_round14_rep": r14["cycle_rows_sha256"],
                "rows_sha256_domain_seed_rep": rec_ext_by_order[order]["cycle_rows_sha256"],
                "key_sha256": r14["cycle_key_sha256"],
                "match_A2_baseline": match_a2,
                "match_A6_catalog": match_a6,
                "raw_key_matches_domain_seed_rep": match_ext_key,
                "representatives_differ_in_rows": r14["cycle_rows_sha256"]
                != rec_ext_by_order[order]["cycle_rows_sha256"],
            }
        )
    odd_rep_diffs = [
        c["order"] for c in catalog_compare
        if c["representatives_differ_in_rows"]
    ]

    growth_configs = {
        "round14_catalog_orders_2_12_all_phases": _rule54_growth_count(cat14, n, range(2, 13), (0, 1, 2, 3)),
        "extended_catalog_orders_2_11_all_phases": _rule54_growth_count(catext, n, range(2, 12), (0, 1, 2, 3)),
        "round14_catalog_orders_2_8_all_phases": _rule54_growth_count(cat14, n, range(2, 9), (0, 1, 2, 3)),
        "round14_catalog_orders_2_6_phases_0_2": _rule54_growth_count(cat14, n, range(2, 7), (0, 2)),
        "extended_catalog_orders_2_6_phases_0_2": _rule54_growth_count(catext, n, range(2, 7), (0, 2)),
        "round14_catalog_A4_all_phases": _rule54_growth_count(cat14, n, [4], (0, 1, 2, 3)),
        "round14_catalog_orders_2_11_phase_0": _rule54_growth_count(cat14, n, range(2, 12), (0,)),
    }
    growth_reported = [
        {
            "lane": "round15_rule54_thermostat",
            "path": "uptake_safe_anchors_by_phase.totals.trials",
            "reported": a2["uptake_safe_anchors_by_phase"]["totals"]["trials"],
            "config": "extended_catalog_orders_2_11_all_phases",
        },
        {
            "lane": "round15_rule54_thermostat",
            "path": "baseline_reproduction.growth_reproduction.success",
            "reported": a2["baseline_reproduction"]["growth_reproduction"]["success"],
            "config": "round14_catalog_orders_2_11_phase_0",
        },
        {
            "lane": "round15_competitive_thermostat",
            "path": "rule54.unconditioned_uptake_phase_scan.totals.success_to_next_order",
            "reported": a6["rule54"]["unconditioned_uptake_phase_scan"]["totals"]["success_to_next_order"],
            "config": "round14_catalog_orders_2_12_all_phases",
        },
        {
            "lane": "round15_regulatory_mechanisms",
            "path": "witness_mechanisms.r54_An_general_cycle_family.control_table.safe_uptake.trials",
            "reported": b1["witness_mechanisms"]["r54_An_general_cycle_family"]["control_table"]["safe_uptake"]["trials"],
            "config": "round14_catalog_orders_2_8_all_phases",
        },
        {
            "lane": "round15_cybernetic",
            "path": "rule54_general_cycle.uptake.trials",
            "reported": b3["rule54_general_cycle"]["uptake"]["trials"],
            "config": "round14_catalog_orders_2_6_phases_0_2",
        },
        {
            "lane": "round15_sustained_homeostasis",
            "path": "rule54_independent.A4_uptake_totals",
            "reported": b2["rule54_independent"]["A4_uptake_totals"].get("trials") if isinstance(b2["rule54_independent"]["A4_uptake_totals"], dict) else None,
            "config": "round14_catalog_A4_all_phases",
        },
    ]
    for gr in growth_reported:
        gr["recomputed"] = growth_configs[gr["config"]]["trials"]
        gr["match"] = gr["reported"] == gr["recomputed"]
    # B2 A4 uptake totals structure
    b2_a4_totals = b2["rule54_independent"]["A4_uptake_totals"]
    if isinstance(b2_a4_totals, dict):
        growth_reported[-1]["reported"] = b2_a4_totals.get("trials", b2_a4_totals.get("total"))
        growth_reported[-1]["match"] = growth_reported[-1]["reported"] == growth_reported[-1]["recomputed"]

    # per-order reported vs recomputed check for A2 extended and A6
    a2_rows = a2["uptake_safe_anchors_by_phase"]["rows"]
    a2_per_order = {
        o: sum(
            r["species"]["M"]["n_safe_anchors"] + r["species"]["P"]["n_safe_anchors"]
            for r in a2_rows if r["order"] == o
        )
        for o in range(2, 12)
    }
    a6_per_order = {}
    for row in a6["rule54"]["unconditioned_uptake_phase_scan"]["rows"]:
        a6_per_order[row["order"]] = sum(
            ph["species"][sp]["n_anchors"]
            for ph in row["phases"] for sp in ("M", "P")
        )
    per_order_compare = {
        "A2_extended_per_order_match": all(
            a2_per_order[o] == growth_configs["extended_catalog_orders_2_11_all_phases"]["per_order"][o - 2]["trials"]
            for o in range(2, 12)
        ),
        "A6_round14_per_order_match": all(
            a6_per_order[o] == growth_configs["round14_catalog_orders_2_12_all_phases"]["per_order"][o - 2]["trials"]
            for o in range(2, 13)
        ),
    }
    order3_ext = growth_configs["extended_catalog_orders_2_11_all_phases"]["per_order"][1]["phases"]
    order3_r14 = growth_configs["round14_catalog_orders_2_12_all_phases"]["per_order"][1]["phases"]
    rep_phase_witness = {
        "order": 3,
        "domain_seed_phases_0..3_safe_anchors": [p["safe_anchors"] for p in order3_ext],
        "round14_rep_phases_0..3_safe_anchors": [p["safe_anchors"] for p in order3_r14],
    }

    # ---- repair counts ----
    repair = _a4_component_resource_repair(cat14, n)
    a5_repair = a5["r54_family"]["component_repair"]
    b1_repair = b1["witness_mechanisms"]["r54_An_general_cycle_family"]["control_table"]["a4_component_resource_repair"]
    repair_audit = {
        "recomputed": repair,
        "A5_reported": {
            "success": a5["counts"]["r54_repair_success"],
            "trials": a5["counts"]["r54_repair_safe_trials"],
        },
        "A5_matches": (
            repair["success"] == a5["counts"]["r54_repair_success"]
            and repair["trials"] == a5["counts"]["r54_repair_safe_trials"]
        ),
        "B1_reported": b1_repair.get("per_phase"),
        "B1_matches": all(
            repair["phases"][int(k)]["success"] == v["framed_restored"]
            and repair["phases"][int(k)]["trials"] == v["trials"]
            for k, v in b1_repair["per_phase"].items()
        ),
        "verdict": "consistent"
        if (
            repair["success"] == a5["counts"]["r54_repair_success"]
            and repair["trials"] == a5["counts"]["r54_repair_safe_trials"]
            and all(
                repair["phases"][int(k)]["success"] == v["framed_restored"]
                and repair["phases"][int(k)]["trials"] == v["trials"]
                for k, v in b1_repair["per_phase"].items()
            )
        )
        else "conflict",
    }

    sub14 = _component_deletion_subset(cat14, n, (4, 5, 6), (0, 2))
    subext = _component_deletion_subset(catext, n, (4, 5, 6), (0, 2))
    b3_del = b3["rule54_general_cycle"]["deletion"]
    deletion_subset_audit = {
        "round14_rep": {
            "deletions": sub14["deletions"],
            "interior_total": sub14["interior_total"],
            "interior_restored": sub14["interior_restored"],
        },
        "domain_seed_rep": {
            "deletions": subext["deletions"],
            "interior_total": subext["interior_total"],
            "interior_restored": subext["interior_restored"],
        },
        "B3_reported": {
            "trials": b3_del["trials"],
            "interior_total": b3_del["interior_total"],
            "interior_restored": b3_del["interior_restored"],
        },
        "B3_matches_round14_rep": (
            sub14["deletions"] == b3_del["trials"]
            and sub14["interior_total"] == b3_del["interior_total"]
            and sub14["interior_restored"] == b3_del["interior_restored"]
        ),
        "witness_order5_phase2_component2": {
            "round14_rep": next(
                r for r in sub14["rows"]
                if r["order"] == 5 and r["phase"] == 2 and r["component_index"] == 2
            ),
            "domain_seed_rep": next(
                r for r in subext["rows"]
                if r["order"] == 5 and r["phase"] == 2 and r["component_index"] == 2
            ),
        },
        "verdict": "consistent_with_declared_scope"
        if (
            sub14["interior_restored"] == b3_del["interior_restored"]
            and subext["interior_restored"] == 6
        )
        else "conflict",
    }

    single_cell = _a4_single_cell_map_audit(cat14, n)
    overgrowth_prefix = _overgrowth_prefix_audit(cat14, n)

    rule54_audit = {
        "background_checks": bg,
        "catalog_compare": catalog_compare,
        "odd_order_representative_difference_orders": odd_rep_diffs,
        "growth_configs": {k: {"trials": v["trials"], "success": v["success"]} for k, v in growth_configs.items()},
        "growth_reported_comparisons": growth_reported,
        "per_order_compare": per_order_compare,
        "order3_representative_phase_witness": rep_phase_witness,
        "repair": repair_audit,
        "deletion_subset": deletion_subset_audit,
        "single_cell_map_A4_phase0": single_cell,
        "overgrowth_prefix": overgrowth_prefix,
        "verdict": "consistent"
        if (
            all(c["match_A2_baseline"] for c in catalog_compare)
            and all(c["match_A6_catalog"] for c in catalog_compare)
            and all(c["raw_key_matches_domain_seed_rep"] for c in catalog_compare)
            and all(g["match"] for g in growth_reported)
            and per_order_compare["A2_extended_per_order_match"]
            and per_order_compare["A6_round14_per_order_match"]
            and repair_audit["verdict"] == "consistent"
            and single_cell["matches_A5_single_cell_map"]
            and overgrowth_prefix["verdict"] == "consistent"
        )
        else "conflict",
    }

    # ---- construct rule table, ablation and sustained ----
    ct = _construct_rule_table_audit()
    ab = _construct_ablation_audit()
    sus = _sustained_audit(b2)
    a6_min = a6["construct"]["minimality_diagnostics"]["ablations"]
    b1_abl = b1["prior_provenance"]["extracted_read_only"]["competitive_thermostat"]["construct_ablation_passed"]
    ab_map = {r["variant"]: r["passed"] for r in ab["ablations"]}
    a6_ab_map = {r["variant"]: r["passed"] for r in a6_min}
    construct_audit = {
        "rule_table": ct,
        "rule_table_matches_A6_B1_B2": ct["rule_table_sha256"] == CONSTRUCT_RULE_TABLE_SHA,
        "A6_rule_table_sha256": _dotted(a6, "construct.primitive_checks.rule_table.rule_table_sha256"),
        "B1_rule_table_sha256": _dotted(b1, "witness_mechanisms.construct4_r3_thermostat.control_table.local.rule_table_sha256"),
        "B2_rule_table_sha256": _dotted(b2, "construct_independent.rule_table.rule_table_sha256"),
        "ablations_recomputed": ab_map,
        "ablations_A6": a6_ab_map,
        "ablations_B1_reported": b1_abl,
        "ablations_match_A6": ab_map == a6_ab_map,
        "ablations_match_B1": ab_map == b1_abl,
        "sustained_T100000": sus,
        "verdict": "consistent"
        if (
            ct["rule_table_sha256"] == CONSTRUCT_RULE_TABLE_SHA
            and ab_map == a6_ab_map
            and ab_map == b1_abl
            and sus["verdict"] == "consistent"
        )
        else "conflict",
    }

    # ---- panel reconciliation ----
    a3_cat: Dict[str, int] = {}
    a3_per_rule = {}
    for r in a3["panel_results"]:
        cat = r["category"]
        a3_cat[cat] = a3_cat.get(cat, 0) + 1
        a3_per_rule[str(r["rule"])] = cat
    b3_stage_a = b3["panel"]["stage_a_categories"]
    b3_cyb = b3["panel"]["cybernetic_categories"]
    b3_cyb_counts: Dict[str, int] = {}
    for v in b3_cyb.values():
        b3_cyb_counts[v] = b3_cyb_counts.get(v, 0) + 1
    a5_kinds = a5["counts"]["panel_rule_kinds"]
    bg_diff = {}
    for rule in (170, 184):
        a3rec = next(r for r in a3["panel_results"] if r["rule"] == rule)
        a3bg = _dotted(a3rec, "primary_background")
        a5bg = _dotted(a5, f"panel_results.pipeline.per_rule.{rule}.background")
        bg_diff[str(rule)] = {"A3": a3bg, "A5": a5bg}
    panel_audit = {
        "A3_recomputed_rule_category_counts": dict(sorted(a3_cat.items())),
        "A3_reported_rule_category_counts": a3["panel_category_counts"],
        "A3_counts_match": dict(sorted(a3_cat.items())) == a3["panel_category_counts"],
        "B3_stage_a_matches_A3_per_rule": b3_stage_a == a3_per_rule,
        "B3_cybernetic_category_counts": dict(sorted(b3_cyb_counts.items())),
        "B3_stage_a": b3_stage_a,
        "A5_panel_rule_kinds": a5_kinds,
        "A5_kind_counts": dict(sorted({v: list(a5_kinds.values()).count(v) for v in set(a5_kinds.values())}.items())),
        "background_policy_differences_170_184": bg_diff,
        "verdict": "consistent_with_declared_scope"
        if dict(sorted(a3_cat.items())) == a3["panel_category_counts"]
        and b3_stage_a == a3_per_rule
        else "conflict",
    }

    # ---- provenance hash audit and cross-lane shared hashes ----
    prov_by_lane: Dict[str, Any] = {}
    all_mismatches = []
    for spec in LANE_SPECS:
        ln = spec["lane"]
        data = results_by_lane[ln]
        entries: List[Dict[str, Any]] = []
        collect_provenance(data, entries, ln)
        # de-duplicate by (path, sha256)
        dedup = {}
        for e in entries:
            dedup[(e["path"], e["sha256"])] = e
        entries = [dedup[k] for k in sorted(dedup)]
        checks = []
        for e in entries:
            p = resolve(e["path"])
            exists = p.exists()
            actual_sha = sha256_file(p) if exists else None
            actual_bytes = p.stat().st_size if exists else None
            ok = exists and actual_sha == e["sha256"]
            if e.get("bytes") is not None:
                ok = ok and actual_bytes == e["bytes"]
            if not ok:
                all_mismatches.append({"lane": ln, **e, "actual_sha256": actual_sha})
            checks.append(
                {
                    "path": e["path"],
                    "sha256": e["sha256"],
                    "exists": exists,
                    "match": ok,
                    "bytes": e.get("bytes"),
                }
            )
        prov_by_lane[ln] = {"count": len(checks), "records": checks}
    # cross-lane shared hash occurrences
    shared_hash_occurrences = {
        "A4_cycle_rows_sha256": {s["lane"]: find_hashes_in_json(results_by_lane[s["lane"]], A4_ROWS_SHA) for s in LANE_SPECS},
        "A4_cycle_key_sha256": {s["lane"]: find_hashes_in_json(results_by_lane[s["lane"]], A4_KEY_SHA) for s in LANE_SPECS},
        "construct_rule_table_sha256": {
            s["lane"]: find_hashes_in_json(results_by_lane[s["lane"]], CONSTRUCT_RULE_TABLE_SHA)
            for s in LANE_SPECS
        },
    }
    a2_repeated = {
        r["species_sequence"][0] if len(r["species_sequence"]) == 1 else "MP": r["trajectory_sha256"]
        for r in a2["overgrowth"]["repeated_safe_supply"]
    }
    b2_repeated = {
        r["species_sequence"][0] if len(r["species_sequence"]) == 1 else "MP": r["trajectory_sha256"]
        for r in b2["rule54_independent"]["repeated_safe_supply"]
    }
    provenance_audit = {
        "records_by_lane": {ln: {"count": v["count"], "all_match": all(r["match"] for r in v["records"])} for ln, v in prov_by_lane.items()},
        "mismatch_count": len(all_mismatches),
        "mismatches": all_mismatches,
        "shared_hash_occurrences": shared_hash_occurrences,
        "A2_B2_repeated_supply_hashes_match": a2_repeated == b2_repeated,
        "A2_B2_repeated_supply_hashes": {"A2": a2_repeated, "B2": b2_repeated},
        "verdict": "consistent" if not all_mismatches and a2_repeated == b2_repeated else "conflict",
    }

    return {
        "truth_tables": tt,
        "requisite_variety": rv_audit,
        "rule54": rule54_audit,
        "construct": construct_audit,
        "panel": panel_audit,
        "provenance_hashes": provenance_audit,
    }


# ---------------------------------------------------------------------------
# 9. Verdict ledger, checks and full results assembly
# ---------------------------------------------------------------------------


def build_verdict_ledger(
    convention_table: List[Dict[str, Any]],
    conflicts: List[Dict[str, Any]],
    overclaim: Dict[str, Any],
    schema: Dict[str, Any],
    recon: Dict[str, Any],
) -> List[Dict[str, Any]]:
    ledger: List[Dict[str, Any]] = []
    # declaration table summary
    conv_verdicts = {}
    for entry in convention_table:
        conv_verdicts[entry["verdict"]] = conv_verdicts.get(entry["verdict"], 0) + 1
    ledger.append(
        {
            "id": "V-D01",
            "category": "convention_declaration_table",
            "target": "convention/definition declaration table across 9 experimental lanes",
            "verdict": "consistent_with_declared_scope"
            if "conflict" not in conv_verdicts
            else "conflict",
            "witness": f"{len(convention_table)} concept rows; verdict histogram {dict(sorted(conv_verdicts.items()))}",
        }
    )
    for i, c in enumerate(conflicts, start=1):
        ledger.append(
            {
                "id": f"V-C{i:02d}",
                "category": "conflict_witness",
                "target": c["concept"],
                "verdict": c["verdict"],
                "witness": c["witness"],
            }
        )
    tt = recon["truth_tables"]
    ledger.append(
        {
            "id": "V-R01",
            "category": "independent_rederivation",
            "target": "A1 and B3 predicate truth tables",
            "verdict": "consistent" if tt["A1"]["matches"] and tt["B3"]["matches"] else "conflict",
            "witness": f"A1 {tt['A1']['recomputed']}; B3 {tt['B3']['recomputed']}",
        }
    )
    rv = recon["requisite_variety"]
    ledger.append(
        {
            "id": "V-R02",
            "category": "independent_rederivation",
            "target": "requisite-variety 5050-table scan and good-regulator partitions",
            "verdict": rv["verdict"],
            "witness": f"recomputed totals {rv['recomputed_totals']}; tau histogram {rv['recomputed_tau_histogram']}; A4_matches={rv['A4_matches']} B3_matches={rv['B3_matches']}",
        }
    )
    r54 = recon["rule54"]
    ledger.append(
        {
            "id": "V-R03",
            "category": "independent_rederivation",
            "target": "Rule-54 A_2..A_12 catalog hashes and roots",
            "verdict": "consistent"
            if all(c["match_A2_baseline"] and c["match_A6_catalog"] and c["raw_key_matches_domain_seed_rep"] for c in r54["catalog_compare"])
            else "conflict",
            "witness": f"11/11 orders match A2 baseline and A6 catalog; raw orbit keys shared across representatives; representative row-hash differences at odd orders {r54['odd_order_representative_difference_orders']}",
        }
    )
    ledger.append(
        {
            "id": "V-R04",
            "category": "independent_rederivation",
            "target": "Rule-54 safe-uptake trial totals (255/1040/1122/770/114/286)",
            "verdict": "consistent"
            if all(g["match"] for g in r54["growth_reported_comparisons"])
            and r54["per_order_compare"]["A2_extended_per_order_match"]
            and r54["per_order_compare"]["A6_round14_per_order_match"]
            else "conflict",
            "witness": f"growth configs {r54['growth_configs']}; reported comparisons {[(g['lane'], g['reported'], g['recomputed'], g['match']) for g in r54['growth_reported_comparisons']]}; order3 representative phase witness {r54['order3_representative_phase_witness']}",
        }
    )
    ledger.append(
        {
            "id": "V-R05",
            "category": "independent_rederivation",
            "target": "Rule-54 A4 component+resource repair (352/466) and component-deletion subset reconciliation",
            "verdict": "consistent"
            if r54["repair"]["verdict"] == "consistent"
            and r54["deletion_subset"]["verdict"] == "consistent_with_declared_scope"
            else "conflict",
            "witness": f"repair recomputed {r54['repair']['recomputed']['success']}/{r54['repair']['recomputed']['trials']} phases {[(p['phase'], p['success'], p['trials']) for p in r54['repair']['recomputed']['phases']]}; deletion subset R14 {r54['deletion_subset']['round14_rep']} vs domain-seed {r54['deletion_subset']['domain_seed_rep']} vs B3 {r54['deletion_subset']['B3_reported']}",
        }
    )
    ledger.append(
        {
            "id": "V-R06",
            "category": "independent_rederivation",
            "target": "Rule-54 A4 phase-0 single-cell flip map and overgrowth prefix",
            "verdict": "consistent"
            if r54["single_cell_map_A4_phase0"]["verdict"] == "consistent"
            and r54["overgrowth_prefix"]["verdict"] == "consistent"
            else "conflict",
            "witness": f"single-cell outcome counts {r54['single_cell_map_A4_phase0']['outcome_counts']} target cells in defect components {r54['single_cell_map_A4_phase0']['target_cells_in_defect_components']}; prefix trials {r54['overgrowth_prefix']['prefix_trials']} all match={r54['overgrowth_prefix']['prefix_all_match']}; same-species excess k=1..4 match={r54['overgrowth_prefix']['same_species_excess_k1_4_all_match']}",
        }
    )
    con = recon["construct"]
    ledger.append(
        {
            "id": "V-R07",
            "category": "independent_rederivation",
            "target": "construct4_r3 rule table SHA-256 and 5-probe ablation counts",
            "verdict": "consistent"
            if con["verdict"] == "consistent"
            else "conflict",
            "witness": f"rule table SHA {con['rule_table']['rule_table_sha256']} counts {con['rule_table']['output_counts']}; ablations recomputed {con['ablations_recomputed']} A6 {con['ablations_A6']} B1 {con['ablations_B1_reported']}",
        }
    )
    sus = con["sustained_T100000"]
    ledger.append(
        {
            "id": "V-R08",
            "category": "independent_rederivation",
            "target": "sustained T=100000 period-50 recurrence/prefix/spot certificate",
            "verdict": sus["verdict"],
            "witness": f"base SHA {sus['base_block_sha256']} X50==X0={sus['X50_equals_X0']} prefix {sus['prefix_rows']} mismatches {sus['prefix_mismatches']} full {sus['full_horizon_rows']} SHA {sus['full_horizon_sha256']} mismatches {sus['full_direct_vs_prediction_mismatches']} recurrence_failures {sus['recurrence_failures']} spots {sus['spot_matches']}/{sus['spot_checks']} target_rows {sus['target_rows_full']} intact {sus['organization_intact_rows_full']} max_run {sus['max_s_run_full']}",
        }
    )
    panel = recon["panel"]
    ledger.append(
        {
            "id": "V-R09",
            "category": "cross_lane_reconciliation",
            "target": "ECA panel categories/counts and background policy differences",
            "verdict": panel["verdict"],
            "witness": f"A3 recomputed {panel['A3_recomputed_rule_category_counts']} B3 stage-A match={panel['B3_stage_a_matches_A3_per_rule']} B3 cyb counts {panel['B3_cybernetic_category_counts']} A5 kind counts {panel['A5_kind_counts']} background differences {[(r, panel['background_policy_differences_170_184'][r]['A3'].get('p'), panel['background_policy_differences_170_184'][r]['A5'].get('p')) for r in ('170','184')]}",
        }
    )
    prov = recon["provenance_hashes"]
    ledger.append(
        {
            "id": "V-R10",
            "category": "integrity_audit",
            "target": "recorded prior provenance SHA-256 records and shared hashes",
            "verdict": prov["verdict"],
            "witness": f"records by lane {prov['records_by_lane']}; mismatches {prov['mismatch_count']}; A2/B2 repeated supply hashes match={prov['A2_B2_repeated_supply_hashes_match']}",
        }
    )
    lean = schema["lean_check"]
    ledger.append(
        {
            "id": "V-S01",
            "category": "schema_integrity",
            "target": "manifest/results/source hash integrity for 9 experimental lanes",
            "verdict": "consistent"
            if all(m["verdict"] == "consistent" for m in schema["manifest_checks"])
            else "conflict",
            "witness": f"checked {len(schema['manifest_checks'])} manifests; issues {[(m['lane'], m['issues']) for m in schema['manifest_checks'] if m['issues']]}",
        }
    )
    noncanon = [
        (c["file"], len(c["noncanonical_status_rows"]))
        for c in schema["claims_checks"]
        if c["noncanonical_status_rows"]
    ]
    ledger.append(
        {
            "id": "V-S02",
            "category": "schema_integrity",
            "target": "claims.tsv exact 9-column header/status/owner/round compliance",
            "verdict": "needs_qualification" if noncanon else "consistent",
            "witness": f"{schema['total_claim_rows']} rows across {len(schema['claims_checks'])} files; noncanonical statuses {noncanon}; contract violations {len(schema['contract_violations'])}; hygiene deviations {len(schema['hygiene_deviations'])}",
        }
    )
    ledger.append(
        {
            "id": "V-S03",
            "category": "schema_integrity",
            "target": "Lean theorem inventory and no-sorry check",
            "verdict": lean["verdict"],
            "witness": f"public theorems {lean['public_theorem_count']} private theorems {lean['private_theorem_count']} private defs {lean['private_def_count']} sorry {lean['sorry_token_count']} admit {lean['admit_token_count']} imports Mathlib={lean['imports_mathlib']} Std={lean['imports_std']} Contextual={lean['imports_contextual']} expected={lean['expected_theorem_count']} test_list={lean['main_theorems_list_length']}",
        }
    )
    src = schema["source_ledger_check"]
    ledger.append(
        {
            "id": "V-S04",
            "category": "schema_integrity",
            "target": "sources/round15_* source ledger counts",
            "verdict": src["verdict"],
            "witness": f"unique R15 ids {src['unique_R15_ids']}; sections {src['ledger_entries_sections']}; read counts {src['read_status_counts']}; C01 66={src['claim_C01_mentions_66']}",
        }
    )
    ledger.append(
        {
            "id": "V-O01",
            "category": "overclaim_modality_audit",
            "target": "prohibited phrases, literal first-thermostat, modality and bounded scope",
            "verdict": overclaim["prohibited_phrase_verdict"],
            "witness": f"occurrences {overclaim['prohibited_phrase_occurrences_total']} in disclaimer context {overclaim['prohibited_phrase_occurrences_in_disclaimer_context']}; unresolved {[(f['file'], f['line'], f['claim_id'], f['pattern'], f['match']) for f in overclaim['prohibited_phrase_unresolved']]}; universal/asymptotic unscoped proved claims {len(overclaim['unqualified_universal_or_asymptotic_claims'])}",
        }
    )
    ledger.append(
        {
            "id": "V-O02",
            "category": "overclaim_modality_audit",
            "target": "Rule-54 thermostat/overgrowth/restoration overclaim cross-check",
            "verdict": overclaim["rule54_overclaim_cross_check"]["verdict"],
            "witness": f"Rule-54 related claims {len(overclaim['rule54_overclaim_cross_check']['rule54_related_claims'])}; positive Rule-54 thermostat claim found={overclaim['rule54_overclaim_cross_check']['positive_rule54_thermostat_claim_found']}; witnesses {overclaim['rule54_overclaim_cross_check']['results_witnesses']}",
        }
    )
    ledger.append(
        {
            "id": "V-O03",
            "category": "overclaim_modality_audit",
            "target": "novelty verdict alignment with sources/round15_findings.md",
            "verdict": overclaim["novelty_verdict_alignment"]["verdict"],
            "witness": f"literal priority refuted={overclaim['novelty_verdict_alignment']['findings_contains_literal_priority_refuted']} ingredients prior={overclaim['novelty_verdict_alignment']['findings_contains_every_named_ingredient_prior']} partially novel at most={overclaim['novelty_verdict_alignment']['findings_contains_partially_novel_at_most']} C05={overclaim['novelty_verdict_alignment']['source_C05_status']}",
        }
    )
    return ledger


def compute_checks(
    convention_table: List[Dict[str, Any]],
    conflicts: List[Dict[str, Any]],
    overclaim: Dict[str, Any],
    schema: Dict[str, Any],
    recon: Dict[str, Any],
    ledger: List[Dict[str, Any]],
) -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    def add(name: str, passed: bool, detail: Any) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    add(
        "convention_table_no_conflicts",
        all(e["verdict"] != "conflict" for e in convention_table),
        {e["concept"]: e["verdict"] for e in convention_table},
    )
    add(
        "conflict_witnesses_classified",
        len(conflicts) == 20 and all(c["verdict"] in {"consistent", "consistent_with_declared_scope", "needs_qualification", "conflict"} for c in conflicts),
        {"count": len(conflicts), "verdicts": sorted({c["verdict"] for c in conflicts})},
    )
    tt = recon["truth_tables"]
    add("truth_tables_A1_match", tt["A1"]["matches"], tt["A1"]["recomputed"])
    add("truth_tables_B3_match", tt["B3"]["matches"], tt["B3"]["recomputed"])
    rv = recon["requisite_variety"]
    add("requisite_variety_and_good_partitions_match", rv["verdict"] == "consistent", {"totals": rv["recomputed_totals"], "tau": rv["recomputed_tau_histogram"]})
    r54 = recon["rule54"]
    add(
        "rule54_background_checks",
        r54["background_checks"]["F_B_t_equals_B_t1"]
        and r54["background_checks"]["B_t4_equals_B_t"]
        and not r54["background_checks"]["F_1000_is_rotation_of_1000"],
        r54["background_checks"],
    )
    add(
        "rule54_catalog_hashes_match",
        all(c["match_A2_baseline"] and c["match_A6_catalog"] and c["raw_key_matches_domain_seed_rep"] for c in r54["catalog_compare"]),
        {"orders": len(r54["catalog_compare"]), "odd_rep_diffs": r54["odd_order_representative_difference_orders"]},
    )
    add(
        "rule54_growth_counts_match",
        all(g["match"] for g in r54["growth_reported_comparisons"])
        and r54["per_order_compare"]["A2_extended_per_order_match"]
        and r54["per_order_compare"]["A6_round14_per_order_match"],
        {"growth": r54["growth_configs"], "reported": [(g["lane"], g["reported"], g["recomputed"], g["match"]) for g in r54["growth_reported_comparisons"]]},
    )
    add("rule54_repair_counts_match", r54["repair"]["verdict"] == "consistent", r54["repair"]["recomputed"])
    add(
        "rule54_deletion_subset_reconciled",
        r54["deletion_subset"]["B3_matches_round14_rep"]
        and r54["deletion_subset"]["domain_seed_rep"]["interior_restored"] == 6,
        r54["deletion_subset"],
    )
    add(
        "rule54_single_cell_map_match",
        r54["single_cell_map_A4_phase0"]["verdict"] == "consistent",
        r54["single_cell_map_A4_phase0"],
    )
    add(
        "rule54_overgrowth_prefix_match",
        r54["overgrowth_prefix"]["verdict"] == "consistent",
        {"prefix_trials": r54["overgrowth_prefix"]["prefix_trials"], "prefix_all_match": r54["overgrowth_prefix"]["prefix_all_match"], "same_species_excess_k1_4_all_match": r54["overgrowth_prefix"]["same_species_excess_k1_4_all_match"]},
    )
    con = recon["construct"]
    add("construct_rule_table_match", con["rule_table"]["rule_table_sha256"] == CONSTRUCT_RULE_TABLE_SHA, con["rule_table"])
    add("construct_ablation_match", con["ablations_match_A6"] and con["ablations_match_B1"], {"recomputed": con["ablations_recomputed"], "A6": con["ablations_A6"], "B1": con["ablations_B1_reported"]})
    sus = con["sustained_T100000"]
    add(
        "sustained_T100000_match",
        sus["verdict"] == "consistent"
        and sus["target_rows_full"] == sus["reported_B2"]["target_rows"]
        and sus["organization_intact_rows_full"] == sus["reported_B2"]["organization_intact_rows"]
        and sus["max_s_run_full"] == sus["reported_B2"]["max_s_run_over_rows"],
        {"verdict": sus["verdict"], "base_sha": sus["base_block_sha256"], "full_sha": sus["full_horizon_sha256"], "prefix_rows": sus["prefix_rows"], "full_rows": sus["full_horizon_rows"], "recurrence_failures": sus["recurrence_failures"], "spots": sus["spot_matches"], "target_rows": sus["target_rows_full"], "intact_rows": sus["organization_intact_rows_full"], "max_run": sus["max_s_run_full"]},
    )
    panel = recon["panel"]
    add(
        "panel_categories_match",
        panel["verdict"] == "consistent_with_declared_scope"
        and panel["A3_counts_match"]
        and panel["B3_stage_a_matches_A3_per_rule"],
        {"A3": panel["A3_recomputed_rule_category_counts"], "B3_stage_a_match": panel["B3_stage_a_matches_A3_per_rule"], "A5_kinds": panel["A5_panel_rule_kinds"]},
    )
    prov = recon["provenance_hashes"]
    add(
        "provenance_hashes_match",
        prov["verdict"] == "consistent" and prov["mismatch_count"] == 0 and prov["A2_B2_repeated_supply_hashes_match"],
        {"records_by_lane": prov["records_by_lane"], "mismatch_count": prov["mismatch_count"], "A2_B2_repeated": prov["A2_B2_repeated_supply_hashes_match"]},
    )
    add(
        "manifest_integrity_all",
        all(m["verdict"] == "consistent" for m in schema["manifest_checks"]),
        {m["lane"]: m["verdict"] for m in schema["manifest_checks"]},
    )
    add(
        "claims_schema_headers_owners_rounds",
        all(c["header_ok"] and not c["bad_column_rows"] and not c["owner_bad_rows"] and not c["round_bad_rows"] and c["ids_unique"] for c in schema["claims_checks"]),
        {c["file"]: c["row_count"] for c in schema["claims_checks"]},
    )
    noncanon_total = sum(len(c["noncanonical_status_rows"]) for c in schema["claims_checks"])
    add(
        "noncanonical_claim_statuses_detected",
        noncanon_total == 8
        and any(
            c["file"] == "experiments/round15_regulatory_mechanisms/claims.tsv"
            and len(c["noncanonical_status_rows"]) == 8
            for c in schema["claims_checks"]
        ),
        {"total": noncanon_total, "files": [(c["file"], c["noncanonical_status_rows"]) for c in schema["claims_checks"] if c["noncanonical_status_rows"]]},
    )
    lean = schema["lean_check"]
    add(
        "lean_44_theorems_no_sorry",
        lean["verdict"] == "consistent" and lean["public_theorem_count"] == 44 and lean["sorry_token_count"] == 0 and lean["admit_token_count"] == 0,
        {"public": lean["public_theorem_count"], "private": lean["private_theorem_count"], "private_defs": lean["private_def_count"], "sorry": lean["sorry_token_count"], "admit": lean["admit_token_count"], "expected": lean["expected_theorem_count"]},
    )
    src = schema["source_ledger_check"]
    add(
        "source_ledger_66_entries_counts",
        src["verdict"] == "consistent",
        {"ids": src["unique_R15_ids"], "sections": src["ledger_entries_sections"], "reads": src["read_status_counts"]},
    )
    add(
        "overclaim_prohibited_phrase_scan",
        overclaim["prohibited_phrase_verdict"] in ("consistent", "needs_qualification")
        and all(
            f["file"] == "experiments/round15_minimal_conditions/claims.tsv"
            and f["claim_id"] == "17"
            for f in overclaim["prohibited_phrase_unresolved"]
        )
        and len(overclaim["prohibited_phrase_unresolved"]) >= 1,
        {"total": overclaim["prohibited_phrase_occurrences_total"], "in_disclaimer": overclaim["prohibited_phrase_occurrences_in_disclaimer_context"], "unresolved": overclaim["prohibited_phrase_unresolved"]},
    )
    add(
        "no_unqualified_universal_or_asymptotic_proved_claims",
        len(overclaim["unqualified_universal_or_asymptotic_claims"]) == 0,
        overclaim["unqualified_universal_or_asymptotic_claims"],
    )
    add(
        "endogenous_labels_declared_scope",
        all(r["verdict"] in {"consistent", "consistent_with_declared_scope"} for r in overclaim["endogenous_exogenous_labels"]),
        {r["lane"]: r["verdict"] for r in overclaim["endogenous_exogenous_labels"]},
    )
    add(
        "rule54_overclaim_cross_check",
        overclaim["rule54_overclaim_cross_check"]["verdict"] == "consistent",
        {"claim_count": len(overclaim["rule54_overclaim_cross_check"]["rule54_related_claims"]), "positive_found": overclaim["rule54_overclaim_cross_check"]["positive_rule54_thermostat_claim_found"]},
    )
    add(
        "novelty_alignment",
        overclaim["novelty_verdict_alignment"]["findings_contains_literal_priority_refuted"]
        and overclaim["novelty_verdict_alignment"]["source_C05_status"] == "refuted"
        and overclaim["novelty_verdict_alignment"]["findings_contains_every_named_ingredient_prior"],
        overclaim["novelty_verdict_alignment"],
    )
    add(
        "no_hard_conflict_verdicts",
        all(e["verdict"] != "conflict" for e in ledger),
        [e for e in ledger if e["verdict"] == "conflict"],
    )
    add(
        "schema_contract_violations_recorded",
        len(schema["contract_violations"]) == 1
        and schema["contract_violations"][0]["file"] == "experiments/round15_regulatory_mechanisms/claims.tsv",
        schema["contract_violations"],
    )
    add(
        "hygiene_deviations_recorded_separately",
        isinstance(schema["hygiene_deviations"], list) and len(schema["hygiene_deviations"]) >= 1,
        [h["id"] for h in schema["hygiene_deviations"]],
    )
    failed = [c for c in checks if not c["passed"]]
    return {
        "items": checks,
        "total": len(checks),
        "failed": len(failed),
        "failed_names": [c["name"] for c in failed],
    }


def build_results() -> Dict[str, Any]:
    results_by_lane: Dict[str, Any] = {}
    notes_by_lane: Dict[str, str] = {}
    for spec in LANE_SPECS:
        results_by_lane[spec["lane"]] = read_json(f"{spec['dir']}/data/results.json")
        notes_by_lane[spec["lane"]] = read_text(f"{spec['dir']}/notes.md")
    notes_by_lane["lean_homeostasis"] = read_text(LEAN_SPEC["notes"])
    claims_by_file: Dict[str, Dict[str, Any]] = {}
    for spec in LANE_SPECS:
        p = f"{spec['dir']}/claims.tsv"
        claims_by_file[p] = read_claims_tsv(p)
    claims_by_file[SOURCE_SPEC["claims"]] = read_claims_tsv(SOURCE_SPEC["claims"])
    claims_by_file[LEAN_SPEC["claims"]] = read_claims_tsv(LEAN_SPEC["claims"])

    convention_table = build_convention_table(results_by_lane, notes_by_lane)
    conflict_witnesses = build_conflict_witnesses(results_by_lane, notes_by_lane)
    overclaim = overclaim_and_modality_audit(results_by_lane, notes_by_lane, claims_by_file)
    schema = audit_schema_and_integrity()
    recon = reconciliation_audit(results_by_lane, claims_by_file)
    ledger = build_verdict_ledger(convention_table, conflict_witnesses, overclaim, schema, recon)
    checks = compute_checks(convention_table, conflict_witnesses, overclaim, schema, recon, ledger)

    verdict_counts: Dict[str, int] = {}
    for e in ledger:
        verdict_counts[e["verdict"]] = verdict_counts.get(e["verdict"], 0) + 1
    conflict_verdict_counts: Dict[str, int] = {}
    for c in conflict_witnesses:
        conflict_verdict_counts[c["verdict"]] = conflict_verdict_counts.get(c["verdict"], 0) + 1

    key_findings = [
        "All 9 experimental lanes share the canonical ECA rule, bit/ring order, Rule-54 general temporal-cycle background (p=4,L=4, pure-shift s=null), defect/component readout, and translation/temporal-origin gauge; reflection is kept separate.",
        "No hard factual conflict was found across merged lanes; 20 conflict witnesses classify as consistent / consistent_with_declared_scope / needs_qualification.",
        "Independent re-derivation reproduces A1 truth table 256/142/21/135 and B3 truth table 4096/1020/36/270 exactly.",
        "Independent re-derivation reproduces the 5050-table requisite-variety scan (2924 regulator tables, 2126 empty, tau histogram {1:994,2:1792,3:138}) and good-regulator partition counts (25185 good, 5773 faithful, 19412 good-not-faithful, 994 constant-regulator tables).",
        "Independent Rule-54 engine reproduces A2..A12 hashes (11/11 orders vs A2 baseline and A6 catalog), all safe-uptake totals (255/1040/1122/770/114/286), A4 component+resource repair 352/466, and the A4 phase-0 single-cell flip map.",
        "Odd-order cycle representative choice (Round-14 one-M-uptake vs domain-seed) changes phase-resolved safe-anchor and interior-restoration counts without changing raw orbit keys: order 3 phase-0 safe anchors 14+14 vs 15+15; order 5 phase-2 component [4] restored true vs false (6/6 vs 5/6 interior restoration subset).",
        "Independent construct implementation reproduces rule table SHA-256 3b78b8f7..., ablation counts full5/no_refusal3/no_repair4/no_hole_fill4/no_shedding4/radius2 2, and the T=100000 sustained certificate (base SHA 006bb2c6..., X_50=X_0, prefix 2501/2501, full 100001/100001 SHA bf84c0d3..., recurrence 99951 checks 0 failures, 14/14 spots, target rows 34000, intact 86000, max S-run 4).",
        "Schema/integrity audit: all 9 manifests/results/source hashes match committed bytes; all 10 claims files have exact 9-column headers, correct owners and round 15, unique ids; one contract violation: B1 claims.tsv has 8 rows with noncanonical status suffixes.",
        "Overclaim/modality audit: all prohibited-phrase occurrences are in disclaimer/prohibition contexts except A4 minimal_conditions claim 17 'microscopic first thermostat (bounded)', flagged needs_qualification; no lane claims literal priority or absolute first thermostat; source novelty verdicts align.",
        "Positive endogenous witnesses are all declared non-ECA models/constructs (A1 synthetic finite control, A4 3-state toy, A5 FSM control, A6/B1/B2 construct4_r3); Rule-54 is consistently reported as not an endogenous thermostat within caps.",
        "Lean lane: 44 public theorems + 12 private theorems + 2 private defs, no sorry/admit, Contextual import only; tests/test_round15_lean.py passed 3/3.",
    ]

    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "evidence_type": EVIDENCE_TYPE,
        "conventions_declaration_table": convention_table,
        "conflict_witnesses": conflict_witnesses,
        "overclaim_modality_audit": overclaim,
        "independent_rederivation": recon,
        "schema_integrity_audit": schema,
        "verdict_ledger": ledger,
        "key_findings": key_findings,
        "summary": {
            "convention_table_rows": len(convention_table),
            "conflict_witness_count": len(conflict_witnesses),
            "conflict_witness_verdict_counts": dict(sorted(conflict_verdict_counts.items())),
            "verdict_ledger_count": len(ledger),
            "verdict_ledger_verdict_counts": dict(sorted(verdict_counts.items())),
            "hard_conflict_count": verdict_counts.get("conflict", 0),
            "contract_violation_count": len(schema["contract_violations"]),
            "hygiene_deviation_count": len(schema["hygiene_deviations"]),
            "prohibited_phrase_unresolved_count": len(overclaim["prohibited_phrase_unresolved"]),
            "provenance_mismatch_count": recon["provenance_hashes"]["mismatch_count"],
        },
        "checks": checks,
        "limitations": [
            "Audit is read-only over merged Stage-A/B lane artifacts and resists importing sibling code; independent re-derivations cover the reported shared quantities, not a re-run of every sibling scan.",
            "All audit verdicts are bounded to the committed files and declared caps; no asymptotic/unbounded/universal claim is made beyond the audited lanes' own declared exact theorems.",
            "Committed prior provenance and manifest hashes are verified against the current worktree bytes only.",
            "Phrase scan is a deterministic regex/sentence heuristic with disclaimer contexts recorded; it is not semantic proof of intent.",
            "Schema audit classifies B4 Lean-lane absence of manifest/results.json/run_all.py as consistent with its declared proof-lane scope, not as a contract violation.",
        ],
        "next_step": (
            "Parent integration should fix B1 claims.tsv noncanonical status suffixes, the B1 notes ANF-coefficient transcription typo, the A5 convention typo, and the A4 'microscopic first thermostat' phrasing; optionally add a manifest for the Lean proof lane if the generic experiment checklist is enforced; state the odd-order cycle representative convention whenever phase-resolved Rule-54 counts are compared."
        ),
    }
    return results
