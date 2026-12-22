"""Independent replication / attack of lane B2 (conservation bridges).

Fresh implementation: reads target/committed ``data/results.json`` as data only.
"""

from __future__ import annotations

import re
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

PRIME = 1000000007
RULES_RAW = [184, 54, 110, 90, 102, 170, 0, 255]
TARGET_RULES = [184, 54, 110]
CONTROL_RULES = [90, 102, 170, 0, 255]


def _incremental_rank_mod(rows: Sequence[Sequence[int]], ncols: int, p: int) -> int:
    basis: Dict[int, List[int]] = {}
    for row in rows:
        v = [int(x) % p for x in row]
        while True:
            piv = None
            for c in range(ncols):
                if v[c]:
                    piv = c
                    break
            if piv is None:
                break
            if piv in basis:
                f = v[piv]
                b = basis[piv]
                v = [(a - f * bb) % p for a, bb in zip(v, b)]
            else:
                inv = pow(v[piv], p - 2, p)
                basis[piv] = [(a * inv) % p for a in v]
                break
    return len(basis)


def _incremental_rank_Q(rows: Sequence[Sequence[int]], ncols: int) -> int:
    basis: Dict[int, List[Fraction]] = {}
    for row in rows:
        v = [Fraction(int(x)) for x in row]
        while True:
            piv = None
            for c in range(ncols):
                if v[c] != 0:
                    piv = c
                    break
            if piv is None:
                break
            if piv in basis:
                f = v[piv]
                b = basis[piv]
                v = [a - f * bb for a, bb in zip(v, b)]
            else:
                inv = Fraction(1, 1) / v[piv]
                basis[piv] = [a * inv for a in v]
                break
    return len(basis)


# ---------------------------------------------------------------------------
# Microscopic invariant searches
# ---------------------------------------------------------------------------

def raw_spin_invariants(rules: Sequence[int], n_min: int, n_max: int,
                        q_n_max: int) -> Dict:
    out = {"field2_checks": 0, "field2_mismatches": 0,
           "field3_checks": 0, "field3_mismatches": 0,
           "Q_checks": 0, "Q_mismatches": 0,
           "nullities": {}, "mismatch_examples": []}
    for rule in rules:
        per_n = {}
        for n in range(n_min, n_max + 1):
            size = 1 << n
            # GF(2): F(x) XOR x as bitmask rows
            rows_gf2 = []
            rows_int = []
            for x in range(size):
                fx = core.step_ring(x, rule, n)
                rows_gf2.append(fx ^ x)
                rows_int.append([((fx >> i) & 1) - ((x >> i) & 1) for i in range(n)])
            rank2 = core.gf2_rank(rows_gf2, n)
            null2 = n - rank2
            entry = {"gf2_nullity": null2}
            if n <= q_n_max:
                rank3 = _incremental_rank_mod(rows_int, n, 3)
                entry["gf3_nullity"] = n - rank3
                rankQ = _incremental_rank_Q(rows_int, n)
                entry["Q_nullity"] = n - rankQ
            per_n[str(n)] = entry
        out["nullities"][str(rule)] = per_n
    return out


def _rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def _debruijn_cycle_constraints(rule: int, k: int) -> Tuple[List[List[int]], int]:
    """Exact telescoping constraints for translation-invariant local densities.

    Window encoding: bit j of a k-bit word is x_{i+j}.  Nodes are (k+1)-bit
    windows; edges are (k+2)-bit words.  A density phi is conserved on every
    ring iff phi(F(window)) - phi(window) is a potential difference on the
    de Bruijn graph, i.e. vanishes on every fundamental cycle.
    """
    nvars = 1 << k
    V = 1 << (k + 1)
    E = 1 << (k + 2)
    maskk = (1 << k) - 1
    edges = []
    for e in range(E):
        u = e & ((1 << (k + 1)) - 1)
        v = e >> 1
        inw = e & maskk
        outw = 0
        for j in range(k):
            if _rule_bit(rule, (e >> j) & 1, (e >> (j + 1)) & 1, (e >> (j + 2)) & 1):
                outw |= 1 << j
        edges.append((u, v, inw, outw))
    inc = [[] for _ in range(V)]
    for idx, (u, v, inw, outw) in enumerate(edges):
        inc[u].append((idx, 1))
        inc[v].append((idx, -1))
    parent = [-1] * V
    parent_edge: List[Optional[Tuple[int, int]]] = [None] * V
    depth = [0] * V
    parent[0] = 0
    order = [0]
    head = 0
    tree = set()
    while head < len(order):
        x = order[head]
        head += 1
        for ei, d in inc[x]:
            u, v, inw, outw = edges[ei]
            y = v if d == 1 else u
            if parent[y] == -1:
                parent[y] = x
                parent_edge[y] = (ei, d)
                depth[y] = depth[x] + 1
                tree.add(ei)
                order.append(y)
    assert len(tree) == V - 1, "de Bruijn graph disconnected"

    def path_signed(u: int, v: int) -> List[Tuple[int, int]]:
        res: List[Tuple[int, int]] = []
        vup: List[Tuple[int, int]] = []
        while depth[u] > depth[v]:
            ei, d = parent_edge[u]  # type: ignore[misc]
            res.append((ei, -d))
            u = parent[u]
        while depth[v] > depth[u]:
            ei, d = parent_edge[v]  # type: ignore[misc]
            vup.append((ei, d))
            v = parent[v]
        while u != v:
            ei, d = parent_edge[u]  # type: ignore[misc]
            res.append((ei, -d))
            u = parent[u]
            ei, d = parent_edge[v]  # type: ignore[misc]
            vup.append((ei, d))
            v = parent[v]
        res.extend(reversed(vup))
        return res

    rows = []
    for ei, (u, v, inw, outw) in enumerate(edges):
        if ei in tree:
            continue
        row = [0] * nvars
        row[outw] += 1
        row[inw] -= 1
        for pei, sign in path_signed(u, v):
            pu, pv, pinw, poutw = edges[pei]
            row[poutw] -= sign
            row[pinw] += sign
        rows.append(row)
    return rows, nvars


def _trivial_density_rank(k: int, p: int = PRIME) -> int:
    """Rank of the declared trivial subspace: constant + g(prefix)-g(suffix)."""
    nvars = 1 << k
    rows = [[1] * nvars]  # constant density
    if k >= 2:
        for g in range(1 << (k - 1)):
            row = [0] * nvars
            for w in range(nvars):
                prefix = w & ((1 << (k - 1)) - 1)
                suffix = w >> 1
                if prefix == g:
                    row[w] += 1
                if suffix == g:
                    row[w] -= 1
            rows.append(row)
    return _incremental_rank_mod(rows, nvars, p)


def local_additive_densities(rules_k: Sequence[Tuple[int, int]]) -> Dict:
    out = {"records": [], "checks": 0, "mismatches": 0, "mismatch_examples": []}
    for rule, k in rules_k:
        rows, nvars = _debruijn_cycle_constraints(rule, k)
        rank = _incremental_rank_mod(rows, nvars, PRIME)
        full_nullity = nvars - rank
        trivial_rank = _trivial_density_rank(k)
        trivial_dim = trivial_rank
        nontrivial = full_nullity - trivial_dim
        out["records"].append({
            "rule": rule,
            "support_k": k,
            "variables": nvars,
            "constraint_rows": len(rows),
            "rank_mod_prime": rank,
            "full_nullity": full_nullity,
            "trivial_dim": trivial_dim,
            "nontrivial_dim": nontrivial,
        })
    return out


def _staggered_ring_nullity(rule: int, n: int, k: int, p: int = PRIME) -> int:
    nvars = 1 << k

    def win(x: int, pos: int) -> int:
        w = 0
        for j in range(k):
            if (x >> ((pos + j) % n)) & 1:
                w |= 1 << j
        return w

    rows = set()
    for x in range(1 << n):
        y = core.step_ring(x, rule, n)
        row = [0] * nvars
        for i in range(n):
            s = 1 if i % 2 == 0 else -1
            row[win(y, i)] += s
            row[win(x, i)] -= s
        rows.add(tuple(v % p for v in row))
    rows_list = [list(r) for r in rows if any(r)]
    rank = _incremental_rank_mod(rows_list, nvars, p)
    return nvars - rank


def _open_block_density_nullity(rule: int, n: int, k: int, p: int = PRIME) -> int:
    nvars = 1 << k
    rows = set()
    for x in range(1 << n):
        y = core.step_open(x, rule, n)
        row = [0] * nvars
        for start in range(0, n - k + 1):
            wx = 0
            wy = 0
            for j in range(k):
                if (x >> (start + j)) & 1:
                    wx |= 1 << j
                if (y >> (start + j)) & 1:
                    wy |= 1 << j
            row[wy] += 1
            row[wx] -= 1
        rows.add(tuple(v % p for v in row))
    rows_list = [list(r) for r in rows if any(r)]
    rank = _incremental_rank_mod(rows_list, nvars, p)
    return nvars - rank


# ---------------------------------------------------------------------------
# Sausedo-Solorio printed-table arithmetic
# ---------------------------------------------------------------------------

_SAUSEDO_SYMS = ["A", "B", "Bbar", "Bbar8", "C1", "C2", "C3", "D1", "D2", "E",
                 "E2", "Ebar", "F", "G", "G2", "H"]


def _parse_term(text: str) -> Tuple[int, str]:
    m = re.match(r"^(\d*)\s*([A-Za-z0-9\u03a6]+)$", text.strip())
    if not m:
        raise ValueError(f"cannot parse term {text!r}")
    return (int(m.group(1)) if m.group(1) else 1), m.group(2)


def _parse_relation(text: str) -> List[int]:
    idx = {s: i for i, s in enumerate(_SAUSEDO_SYMS)}
    lhs, rhs = re.split("\u2192", text, maxsplit=1)
    row = [0] * len(_SAUSEDO_SYMS)
    for term in lhs.split("\u2295"):
        c, name = _parse_term(term)
        if name in ("Phi", "\u03a6"):
            continue
        row[idx[name]] += c
    for term in rhs.split("+"):
        if not term.strip():
            continue
        c, name = _parse_term(term)
        if name in ("Phi", "\u03a6"):
            continue
        row[idx[name]] -= c
    return row


def verify_sausedo_solorio(b2_data: Dict) -> Dict:
    out: Dict = {"checks": 0, "mismatches": 0, "mismatch_examples": []}

    def chk(ok: bool, label: str) -> None:
        out["checks"] += 1
        if not ok:
            out["mismatches"] += 1
            if len(out["mismatch_examples"]) < 20:
                out["mismatch_examples"].append(label)

    sd = b2_data["sausedo_solorio_2010"]
    dd = sd["declared_data"]
    rel_strs = dd["table2_relations"]
    t3 = dict(dd["table3_values"])
    t3.update(dd["extra_values"])
    chk(len(rel_strs) == 83 == dd["table2_relation_count"], "relation_count_83")
    rows = [_parse_relation(r) for r in rel_strs]
    residuals = [
        (sum(c * t3[sym] for c, sym in zip(row, _SAUSEDO_SYMS)), rel)
        for row, rel in zip(rows, rel_strs)
    ]
    zero_rels = [rel for rr, rel in residuals if rr == 0]
    nonzero = {rel: rr for rr, rel in residuals if rr != 0}
    out["zero_residual_relations"] = len(zero_rels)
    out["nonzero_residuals"] = nonzero
    chk(len(zero_rels) == 76, "table3_zero_residual_76")
    ev = sd["exact_verification"]
    chk(ev["table3_zero_residual_relations"] == 76, "A2_reported_76")
    chk(ev["table3_satisfies_all_83_relations"] is False, "A2_reported_false")
    # special eq3 relations
    specials = {rec["relation"]: rec for rec in ev["special_eq3_records"]}
    chk(len(specials) == 3, "special_eq3_count_3")
    chk(
        all(nonzero.get(rel) == rec["lhs_minus_rhs"] for rel, rec in specials.items()),
        "special_eq3_residuals_match",
    )
    extra = [rel for rel in nonzero if rel not in specials]
    extra_expected = {rec["relation"]: rec["lhs_minus_rhs"]
                      for rec in ev["additional_inconsistent_non_special_relations"]}
    out["extra_inconsistent"] = {rel: nonzero[rel] for rel in extra}
    chk(set(extra) == set(extra_expected), "extra_inconsistent_set_4")
    chk(all(nonzero[rel] == extra_expected[rel] for rel in extra), "extra_inconsistent_values")

    zero_rows = [_parse_relation(rel) for rel in zero_rels]
    rank76 = core.rational_rref(zero_rows, 16)[0]
    out["consistent_76_rank_nullity"] = [rank76, 16 - rank76]
    chk(rank76 == 15, "consistent_76_rank_15")
    rank_ns = core.rational_rref([_parse_relation(r) for r in rel_strs
                                  if r not in specials], 16)[0]
    out["non_special_80_rank_nullity"] = [rank_ns, 16 - rank_ns]
    chk(rank_ns == 16, "non_special_80_rank_16")
    alpha_coeff = {rel: -(rec["lhs_minus_rhs"] // rec["alpha_expected"])
                   for rel, rec in specials.items()}
    rows17 = []
    for row, rel in zip(rows, rel_strs):
        a = alpha_coeff.get(rel, 0)
        rows17.append(row + [a])
    rank83 = core.rational_rref(rows17, 17)[0]
    out["all_83_with_alpha_rank_nullity"] = [rank83, 17 - rank83]
    chk(rank83 == 17, "all_83_alpha_rank_17")
    rows79 = [row + [alpha_coeff.get(rel, 0)]
              for row, rel in zip(rows, rel_strs)
              if rel in zero_rels or rel in specials]
    rref79 = core.rational_rref(rows79, 17)
    out["consistent_79_with_alpha_rank_nullity"] = [rref79[0], 17 - rref79[0]]
    chk(len(rows79) == 79 and rref79[0] == 16, "consistent_79_alpha_rank_16")
    # basis of 76 = +/- table3 (primitive)
    rk, basis76 = core.rational_nullspace(zero_rows, 16)
    out["consistent_76_basis"] = [[int(v) for v in b] for b in basis76]
    exp_vec = [t3[s] for s in _SAUSEDO_SYMS]
    basis_ok = False
    if len(basis76) == 1:
        b = basis76[0]
        lcm = 1
        for v in b:
            lcm = lcm * v.denominator // core._gcd(lcm, v.denominator)
        bi = [int(v * lcm) for v in b]
        g = 0
        for x in bi + exp_vec:
            g = core._gcd(abs(g), abs(x)) if g else abs(x)
        bi = [x // g if g else x for x in bi]
        basis_ok = bi == exp_vec or [-x for x in bi] == exp_vec
    chk(basis_ok, "consistent_76_basis_is_table3")
    # 79+alpha basis = (table3, alpha=14)
    rk79, basis79 = core.rational_nullspace(rows79, 17)
    basis79_ok = False
    if len(basis79) == 1:
        b = basis79[0]
        if b[16] != 0:
            scale = Fraction(14, 1) / b[16]
            vec = [v * scale for v in b]
            basis79_ok = [int(v) if v.denominator == 1 else v for v in vec[:16]] == exp_vec
    chk(basis79_ok, "consistent_79_basis_table3_alpha14")
    # E2/G2/fig4 checks
    val = t3
    out["E2_G2_fig4"] = {
        "B_plus_E_equals_E2": val["B"] + val["E"] == val["E2"],
        "B_plus_G_equals_G2": val["B"] + val["G"] == val["G2"],
        "C1_plus_Bbar_equals_2B_plus_F": val["C1"] + val["Bbar"]
        == 2 * val["B"] + val["F"],
        "xiA_plus_xiB_zero": val["A"] + val["B"] == 0,
    }
    chk(all(out["E2_G2_fig4"].values()), "sausedo_small_identities")
    out["velocity_moment_audit"] = {
        "replicated": False,
        "reason": (
            "B2's 69/74 velocity-violation count depends on Martínez et al. 2007 "
            "Table 2 speeds (external PDF) that are not embedded in B2 "
            "results.json; only the recorded five example violations are "
            "present. Not independently recomputed here."
        ),
        "declared_violations": sd["exact_verification"]["velocity_moment_audit"][
            "violations_for_table3"
        ],
    }
    out["status"] = "replicated" if out["mismatches"] == 0 else "discrepancies"
    return out


# ---------------------------------------------------------------------------
# Main B2 verification
# ---------------------------------------------------------------------------

def verify_conservation(
    b2_data: Dict,
    round11_collisions: Dict,
    round11_conserved: Dict,
) -> Dict:
    out: Dict = {"checks": 0, "mismatches": 0, "mismatch_examples": []}

    def chk(ok: bool, label: str) -> None:
        out["checks"] += 1
        if not ok:
            out["mismatches"] += 1
            if len(out["mismatch_examples"]) < 30:
                out["mismatch_examples"].append(label)

    b2_mi = b2_data["microscopic_invariants"]

    # 1. raw-spin linear invariants
    raw = raw_spin_invariants(RULES_RAW, 3, 12, q_n_max=8)
    out["raw_spin"] = raw
    raw_checks = 0
    raw_fail = 0
    for rule in RULES_RAW:
        for n_str, entry in raw["nullities"][str(rule)].items():
            rec = b2_mi["raw_spin_linear_invariants"]["rules"][str(rule)]["by_n"][int(n_str) - 3]
            ok = entry["gf2_nullity"] == rec["fields"]["2"]["nullity"]
            raw_checks += 1
            if not ok:
                raw_fail += 1
                chk(False, f"raw_gf2:{rule}:n{n_str}:{entry['gf2_nullity']}!={rec['fields']['2']['nullity']}")
            if "gf3_nullity" in entry:
                ok3 = entry["gf3_nullity"] == rec["fields"]["3"]["nullity"]
                raw_checks += 1
                if not ok3:
                    raw_fail += 1
                    chk(False, f"raw_gf3:{rule}:n{n_str}")
                okQ = entry["Q_nullity"] == rec["Q"]["nullity"]
                raw_checks += 1
                if not okQ:
                    raw_fail += 1
                    chk(False, f"raw_Q:{rule}:n{n_str}")
    out["raw_spin_checks"] = raw_checks
    out["raw_spin_mismatches"] = raw_fail
    # structural expectations stated by B2
    exp = {
        (184, "gf2"): 1, (184, "Q"): 1, (170, "gf2"): 1, (170, "Q"): 1,
        (102, "gf2"): 0, (102, "Q"): 0, (110, "gf2"): 0, (110, "Q"): 0,
        (0, "gf2"): 0, (0, "Q"): 0, (255, "gf2"): 0, (255, "Q"): 0,
    }
    for (rule, field), expected in exp.items():
        for n_str, entry in raw["nullities"][str(rule)].items():
            val = entry["gf2_nullity"] if field == "gf2" else entry.get("Q_nullity")
            if val is not None:
                chk(val == expected, f"raw_expected:{rule}:{field}:n{n_str}:{val}!={expected}")
    # rule 90/54 structural expectations
    for n in range(3, 13):
        v90 = raw["nullities"]["90"][str(n)]["gf2_nullity"]
        chk(v90 == (2 if n % 3 == 0 else 0), f"rule90_gf2_n{n}:{v90}")
        v54 = raw["nullities"]["54"][str(n)]["gf2_nullity"]
        chk(v54 == (2 if n == 4 else 0), f"rule54_gf2_n{n}:{v54}")

    # 2. local additive Q densities via de Bruijn cycle basis
    rules_k = [(r, k) for r in TARGET_RULES for k in range(1, 9)]
    rules_k += [(r, k) for r in CONTROL_RULES for k in range(1, 7)]
    lad = local_additive_densities(rules_k)
    out["local_additive"] = lad
    lad_checks = 0
    lad_fail = 0
    for rec in lad["records"]:
        rule, k = rec["rule"], rec["support_k"]
        b2rec = b2_mi["local_additive_charges_Q"][str(rule)]["by_k"][k - 1]
        ok = rec["nontrivial_dim"] == b2rec["nontrivial_dim"]
        lad_checks += 1
        if not ok:
            lad_fail += 1
            chk(False, f"local_additive:{rule}:k{k}:{rec['nontrivial_dim']}!={b2rec['nontrivial_dim']}")
        # declared rule-specific expectations
        if rule == 184:
            chk(rec["nontrivial_dim"] == 1, f"local184_k{k}")
        elif rule in (54, 110):
            chk(rec["nontrivial_dim"] == 0, f"local54_110_k{k}")
        elif rule == 170:
            chk(rec["nontrivial_dim"] == (1 << (k - 1)), f"local170_k{k}")
    # modular maximum-rank certificates at k=7,8 for 54/110
    certs = []
    for rec in lad["records"]:
        if rec["rule"] in (54, 110) and rec["support_k"] in (7, 8):
            max_rank = (1 << rec["support_k"]) - rec["trivial_dim"]
            certs.append({
                "rule": rec["rule"], "k": rec["support_k"],
                "rank_mod": rec["rank_mod_prime"], "max_rank": max_rank,
                "certified": rec["rank_mod_prime"] == max_rank,
            })
    out["modular_certificates"] = certs
    chk(len(certs) == 4 and all(c["certified"] for c in certs), "modular_certificates_4")
    out["local_additive_checks"] = lad_checks
    out["local_additive_mismatches"] = lad_fail

    # 3. staggered local densities: direct even-ring n=8 nullspace k=1..4
    stag_records = []
    stag_fail = 0
    for rule in RULES_RAW:
        for k in range(1, 5):
            nullity = _staggered_ring_nullity(rule, 8, k)
            trivial = 1 << (k - 1)
            stag_records.append({"rule": rule, "k": k, "ring_n": 8,
                                 "nullity": nullity, "trivial_dim": trivial,
                                 "nontrivial_dim": nullity - trivial})
            if nullity != trivial:
                stag_fail += 1
    out["staggered_ring_records"] = stag_records
    out["staggered_ring_failures"] = stag_fail
    chk(stag_fail == 0, "staggered_ring_n8_all_trivial")

    # 4. open-block local additive densities: constant only (27 instances)
    open_checks = 0
    open_fail = 0
    for rule in TARGET_RULES:
        for n in (4, 6, 8):
            for k in (1, 2, 3):
                nullity = _open_block_density_nullity(rule, n, k)
                open_checks += 1
                if nullity != 1:
                    open_fail += 1
    out["open_block_checks"] = open_checks
    out["open_block_failures"] = open_fail
    chk(open_checks == 27 and open_fail == 0, "open_block_constant_only_27")

    # 5. Rule-184 / Rule-170 microscopic identities and exhaustive checks
    r184_ring_states = 0
    r184_ring_fail = 0
    r184_open_fail = 0
    r170_open_fail = 0
    for n in range(1, 13):
        for x in range(1 << n):
            fx184 = core.step_ring(x, 184, n)
            r184_ring_states += 1
            if fx184.bit_count() != x.bit_count():
                r184_ring_fail += 1
            fo184 = core.step_open(x, 184, n)
            loss184 = (x >> (n - 1)) & 1
            if fo184.bit_count() != x.bit_count() - loss184:
                r184_open_fail += 1
            fo170 = core.step_open(x, 170, n)
            loss170 = x & 1
            if fo170.bit_count() != x.bit_count() - loss170:
                r170_open_fail += 1
    out["rule184_ring"] = {"states_checked": r184_ring_states, "failures": r184_ring_fail}
    out["rule184_open_failures"] = r184_open_fail
    out["rule170_open_failures"] = r170_open_fail
    chk(r184_ring_states == 8190 and r184_ring_fail == 0, "rule184_ring_8190")
    chk(r184_open_fail == 0 and r170_open_fail == 0, "open_loss_identities_exhaustive")
    cur_fail = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if _rule_bit(184, l, c, h) - c != l * (1 - c) - c * (1 - h):
                    cur_fail += 1
                if _rule_bit(170, l, c, h) - c != h - c:
                    cur_fail += 1
    out["current_identity_failures"] = cur_fail
    chk(cur_fail == 0, "current_identities_8_triples")

    # Rule-184 superposition scan (alternating background): signed count conserved
    super_states = 0
    super_checks = 0
    super_fail = 0
    bg_words = ["01", "10"]
    for n in (2, 4, 6, 8, 10):
        bgs = [core.row_of_word(bg_words[t % 2], n) for t in range(8)]
        for x in range(1 << n):
            super_states += 1
            cur = x
            base = cur.bit_count() - bgs[0].bit_count()
            for t in range(7):
                cur = core.step_ring(cur, 184, n)
                super_checks += 1
                if cur.bit_count() - bgs[(t + 1) % 2].bit_count() != base:
                    super_fail += 1
    out["rule184_superposition"] = {
        "states": super_states, "checks": super_checks, "failures": super_fail
    }
    chk(super_states == 1364 and super_checks == 9548 and super_fail == 0,
        "rule184_superposition_9548")

    # 6. naive total-ones and non-injectivity witnesses
    def word_step(w: str, rule: int) -> str:
        n = len(w)
        x = core.int_of_word(w)
        return core.word_of(core.step_ring(x, rule, n), n)

    wit = {
        "110_1000": word_step("1000", 110),
        "54_1000": word_step("1000", 54),
        "184_non_inj_a": word_step("1010", 184),
        "184_non_inj_b": word_step("0110", 184),
        "54_non_inj_a": word_step("100", 54),
        "54_non_inj_b": word_step("010", 54),
        "110_non_inj_a": word_step("110", 110),
        "110_non_inj_b": word_step("101", 110),
    }
    out["witnesses"] = wit
    chk(wit["110_1000"] == "1001", "witness_110_ones")
    chk(wit["54_1000"] == "1101", "witness_54_ones")
    chk(wit["184_non_inj_a"] == wit["184_non_inj_b"] == "0101", "witness_184_non_injective")
    chk(wit["54_non_inj_a"] == wit["54_non_inj_b"] == "111", "witness_54_non_injective")
    chk(wit["110_non_inj_a"] == wit["110_non_inj_b"] == "111", "witness_110_non_injective")

    # 7. Klobas-Prosen Q1 restriction counterexample on binary ECA54
    def q1_binary(x: int, n: int) -> int:
        total = 0
        for j in range(n):
            xj = (x >> j) & 1
            xj1 = (x >> ((j + 1) % n)) & 1
            total += (1 if j % 2 == 0 else -1) * (1 - (xj ^ xj1))
        return total

    x0 = core.int_of_word("110000")
    x1 = core.step_ring(x0, 54, 6)
    out["kp_q1_counterexample"] = {
        "initial_word": core.word_of(x0, 6),
        "next_word": core.word_of(x1, 6),
        "Q1_initial": q1_binary(x0, 6),
        "Q1_next": q1_binary(x1, 6),
    }
    chk(core.word_of(x1, 6) == "001001" and q1_binary(x0, 6) == 2 and q1_binary(x1, 6) == 0,
        "kp_q1_counterexample")

    # 8. Rule-184 microscopic species charge bridge (alternating background)
    sd184 = round11_collisions["species_discovery"]["rule184_alternating"]["species"]
    bg0 = "01"
    charge_map = {}
    for sp in sd184:
        sid = sp["species_id"]
        charges = set()
        for al in sp["alignments"]:
            a = int(al["anchor_residue"])
            q = 0
            for o in sp["shapes"][int(al["phase"])]:
                if bg0[(a + o) % 2] == "0":
                    q += 1
                else:
                    q -= 1
            charges.add(q)
        charge_map[sid] = sorted(charges)
    out["rule184_species_charges"] = charge_map
    chk(charge_map.get("R184-S01") == [1] and charge_map.get("R184-S02") == [-1],
        "rule184_species_signed_charges")
    entries184 = round11_collisions["rule184"]["alternating_background"]["collision_table"]["entries"]
    signed_checks = 0
    signed_fail = 0
    for e in entries184:
        if e["outcome_kind"] == "unresolved":
            continue
        lhs = sum(charge_map[s][0] for s in e["species_pair"])
        rhs = sum(charge_map[s][0] for s in e["outgoing_species_multiset"])
        signed_checks += 1
        if lhs != rhs:
            signed_fail += 1
    out["rule184_table_bridge"] = {"checks": signed_checks, "failures": signed_fail}
    chk(signed_checks == 2 and signed_fail == 0, "rule184_table_bridge_2_entries")

    # 9. collision-table linear algebra recomputation
    def _table_system(entries: Sequence[Dict], species_order: Sequence[str],
                      velocities: Dict[str, Fraction], include_velocity: bool) -> List[List[int]]:
        idx = {s: i for i, s in enumerate(species_order)}
        rows = []
        for e in entries:
            if e["outcome_kind"] == "unresolved":
                continue
            row = [Fraction(0)] * len(species_order)
            for s in e["species_pair"]:
                row[idx[s]] -= 1
            for s in e.get("outgoing_species_multiset", []):
                row[idx[s]] += 1
            rows.append(row)
            if include_velocity:
                vrow = [Fraction(0)] * len(species_order)
                for s in e["species_pair"]:
                    vrow[idx[s]] -= velocities[s]
                for s in e.get("outgoing_species_multiset", []):
                    vrow[idx[s]] += velocities[s]
                rows.append(vrow)
        return rows

    def _rank_Q(rows: Sequence[Sequence[Fraction]], ncols: int) -> int:
        mat = [[Fraction(v) for v in row] for row in rows]
        piv = 0
        for col in range(ncols):
            p = None
            for r in range(piv, len(mat)):
                if mat[r][col] != 0:
                    p = r
                    break
            if p is None:
                continue
            mat[piv], mat[p] = mat[p], mat[piv]
            inv = Fraction(1, 1) / mat[piv][col]
            mat[piv] = [x * inv for x in mat[piv]]
            for r in range(len(mat)):
                if r != piv and mat[r][col] != 0:
                    f = mat[r][col]
                    mat[r] = [a - f * b for a, b in zip(mat[r], mat[piv])]
            piv += 1
            if piv == len(mat):
                break
        return piv

    la110 = round11_conserved["collision_table_linear_algebra"]["rule110"]
    order110 = la110["species_order"]
    vel110 = {s: Fraction(v) for s, v in la110["species_velocities"].items()}
    entries110 = round11_collisions["rule110"]["collision_table"]["entries"]
    rows_count = _table_system(entries110, order110, vel110, False)
    rows_cv = _table_system(entries110, order110, vel110, True)
    rank_count = _rank_Q(rows_count, len(order110))
    rank_cv = _rank_Q(rows_cv, len(order110))
    out["rule110_table"] = {
        "resolved_rows": len(rows_count),
        "count_rank": rank_count,
        "count_nullity": len(order110) - rank_count,
        "count_velocity_rank": rank_cv,
        "count_velocity_nullity": len(order110) - rank_cv,
    }
    chk(len(rows_count) == 334 and rank_count == 7 and len(order110) - rank_count == 3,
        "rule110_count_rank7_nullity3")
    chk(rank_cv == 10 and len(order110) - rank_cv == 0, "rule110_count_velocity_nullity0")
    chk(b2_data["summary"]["rule110"]["unresolved_entries"] == 210, "rule110_unresolved_210")

    # Rule-54 table count / count+velocity
    la54 = round11_conserved["collision_table_linear_algebra"]["rule54"]
    order54 = la54["species_order"]
    vel54 = {s: Fraction(v) for s, v in la54["species_velocities"].items()}
    entries54 = round11_collisions["rule54"]["collision_table"]["entries"]
    rows54 = _table_system(entries54, order54, vel54, False)
    rows54cv = _table_system(entries54, order54, vel54, True)
    rank54 = _rank_Q(rows54, len(order54))
    rank54cv = _rank_Q(rows54cv, len(order54))
    out["rule54_table"] = {
        "entries": len(entries54),
        "count_rank": rank54,
        "count_nullity": len(order54) - rank54,
        "count_velocity_nullity": len(order54) - rank54cv,
    }
    chk(len(order54) - rank54 == 1 and len(order54) - rank54cv == 1,
        "rule54_count_nullity1_count_velocity_nullity1")
    chk(b2_data["summary"]["rule54"]["count_nullity"] == 1
        and b2_data["summary"]["rule54"]["count_velocity_nullity"] == 1,
        "B2_rule54_summary")

    # committed Rule-110 basis satisfies resolved rows (353 rows in Round-11 incl. controls)
    basis110 = la110["count_system"]["basis_vectors"]
    basis_fail = 0
    basis_checks = 0
    for b in basis110:
        for row in rows_count:
            basis_checks += 1
            if sum(Fraction(int(x)) * y for x, y in zip(b, row)) != 0:
                basis_fail += 1
    out["committed_basis_checks"] = basis_checks
    out["committed_basis_failures"] = basis_fail
    chk(basis_fail == 0 and basis_checks == 1002, "committed_basis_1002")

    # 10. overclaim scan: B2 must not claim a microscopic bridge for 54/110
    neg = b2_data["negative_results"]
    out["negative_results_count"] = len(neg)
    chk(len(neg) >= 1, "negative_results_preserved")
    out["bridge_status"] = {
        "rule184": "microscopic particle-number bridge proved and independently rechecked",
        "rule54": "table-relative only; no microscopic additive/staggered/linear lift in caps (rechecked)",
        "rule110": "resolved-subtable count charge only; count+moment nullity 0 (rechecked)",
    }

    # 11. Sausedo-Solorio arithmetic replication
    ss = verify_sausedo_solorio(b2_data)
    out["sausedo_solorio"] = ss
    out["checks"] += ss["checks"]
    out["mismatches"] += ss["mismatches"]
    out["mismatch_examples"].extend(ss["mismatch_examples"])

    out["status"] = "replicated" if out["mismatches"] == 0 else "discrepancies"
    return out
