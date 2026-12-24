"""Independent publication/structure/numerical audit for Round-19 manuscript.

All arithmetic is exact (int, bool, Fraction, finite partitions, GF(2) bit
masks).  No floating-point arithmetic, third-party libraries, randomness,
clock access or sibling-lane imports occur here.  Sibling lane artifacts and
root docs are read only as committed text/JSON/TSV.
"""

from __future__ import annotations

import hashlib
import json
import re
from fractions import Fraction
from itertools import product
from pathlib import Path


# ---------------------------------------------------------------------------
# hashing and canonical JSON
# ---------------------------------------------------------------------------

def canonical_json(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_bytes(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


# ---------------------------------------------------------------------------
# exact finite partitions (restricted growth strings on range(n))
# ---------------------------------------------------------------------------

def all_rgs_partitions(n: int) -> list:
    """All set partitions of range(n) as canonical restricted growth strings."""
    out = []

    def rec(i: int, labels: list, mx: int) -> None:
        if i == n:
            out.append(tuple(labels))
            return
        for b in range(mx + 2):
            if b <= mx + 1:
                rec(i + 1, labels + [b], mx if b <= mx else b)

    if n == 0:
        return [()]
    rec(1, [0], 0)
    return sorted(set(out))


def class_count(rgs) -> int:
    return len(set(rgs))


def meet_rgs(p, q) -> tuple:
    """Meet (common refinement) of two partitions in RGS form."""
    out = []
    seen = []
    for x in range(len(p)):
        key = (p[x], q[x])
        if key not in seen:
            seen.append(key)
        out.append(seen.index(key))
    return tuple(out)


def refines_rgs(p, q) -> bool:
    """True iff partition p refines q (ker(p) subset ker(q))."""
    for i in range(len(p)):
        for j in range(len(p)):
            if p[i] == p[j] and q[i] != q[j]:
                return False
    return True


# ---------------------------------------------------------------------------
# independent arithmetic spot checks
# ---------------------------------------------------------------------------

def spot_partition_meet() -> dict:
    """Proposition 2.4 witness on X={0,1,2}."""
    p = (0, 1, 1)
    q = (0, 0, 1)
    m = meet_rgs(p, q)
    return {
        "n": 3,
        "p": list(p),
        "q": list(q),
        "p_classes": class_count(p),
        "q_classes": class_count(q),
        "meet_rgs": list(m),
        "meet_classes": class_count(m),
        "meet_violates_cap2": class_count(m) > 2,
        "ok": (class_count(p) == 2 and class_count(q) == 2
               and class_count(m) == 3),
    }


def exact_lp_two_layer(pair_kernels: list, caps=None) -> dict:
    """Exact rational vertex enumeration of the R1 separator LP.

    Variables x_e = log2(q_e) >= 0 with pairwise constraints
    x_i + x_j >= log2(|kernel_ij|).  Pair kernels are powers of two here.
    Returns the exact Fraction optimum (if any vertex exists).
    """
    m = len(pair_kernels[0]) if pair_kernels else 0
    edges = sorted({e for trio in pair_kernels for e in trio[:2]})
    idx = {e: k for k, e in enumerate(edges)}
    lines = []
    # nonnegativity x_k = 0
    for k in range(len(edges)):
        row = [Fraction(0)] * len(edges)
        row[k] = Fraction(1)
        lines.append((row, Fraction(0)))
    # pair constraints x_i + x_j >= rhs  -> line x_i + x_j = rhs
    for (a, b, rhs) in pair_kernels:
        row = [Fraction(0)] * len(edges)
        row[idx[a]] += 1
        row[idx[b]] += 1
        lines.append((row, Fraction(rhs)))
    # bounds x_k <= cap_k if provided
    if caps:
        for k, e in enumerate(edges):
            if e in caps:
                row = [Fraction(0)] * len(edges)
                row[k] = Fraction(1)
                lines.append((row, Fraction(caps[e])))
    best = None
    n = len(edges)
    from itertools import combinations
    for combo in combinations(range(len(lines)), n):
        A = [list(lines[t][0]) for t in combo]
        b = [lines[t][1] for t in combo]
        x = solve_linear_fraction(A, b, n)
        if x is None:
            continue
        if any(v < 0 for v in x):
            continue
        feasible = True
        for (a, b, rhs) in pair_kernels:
            if x[idx[a]] + x[idx[b]] < Fraction(rhs):
                feasible = False
                break
        if feasible and caps:
            for k, e in enumerate(edges):
                if e in caps and x[k] > Fraction(caps[e]):
                    feasible = False
                    break
        if feasible:
            val = sum(x)
            if best is None or val < best:
                best = val
    return {"edges": edges, "optimum": None if best is None else str(best),
            "optimum_is_2": best == Fraction(2, 1)}


def solve_linear_fraction(A: list, b: list, n: int):
    """Exact Gaussian elimination over Fraction; None if singular."""
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            return None
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [M[r][j] - f * M[col][j] for j in range(n + 1)]
    return [M[i][n] for i in range(n)]


def spot_three_edge_kernel_gap() -> dict:
    """Exhaustive 15^3 partition check of the minimal 3-edge kernel gap."""
    parts = all_rgs_partitions(4)
    theta = (0, 0, 0, 1)
    ident = (0, 1, 2, 3)
    total = 0
    feasible = 0
    zero_le4 = 0
    zero_le2 = 0
    min_prod = None
    min_witness = None
    feasible_tuples = 0
    for p0, p1, p2 in product(parts, repeat=3):
        total += 1
        if (refines_rgs(meet_rgs(p0, p1), theta)
                and refines_rgs(meet_rgs(p0, p2), theta)
                and refines_rgs(meet_rgs(p1, p2), ident)):
            feasible += 1
            prod = class_count(p0) * class_count(p1) * class_count(p2)
            feasible_tuples += 1
            if prod <= 4:
                zero_le4 += 1
            if prod <= 2:
                zero_le2 += 1
            if min_prod is None or prod < min_prod:
                min_prod = prod
                min_witness = {
                    "p0": list(p0), "p1": list(p1), "p2": list(p2),
                    "product": prod,
                }
    lp = exact_lp_two_layer(
        [("e0", "e1", 1), ("e0", "e2", 1), ("e1", "e2", 2)])
    return {
        "domain_size": 4,
        "bell4": len(parts),
        "triples_total": total,
        "feasible_tuples_total": feasible,
        "feasible_tuples_product_le_4": zero_le4,
        "feasible_tuples_product_le_2": zero_le2,
        "min_realizable_product": min_prod,
        "min_witness": min_witness,
        "r1_lp_optimum_bits": lp["optimum"],
        "r1_lp_is_2": lp["optimum_is_2"],
        "gap_bits_from_lp": (min_prod.bit_length() - 1) - 2 if min_prod else None,
        "ok": (total == 3375 and feasible == 1039 and zero_le4 == 0
               and min_prod == 8 and lp["optimum_is_2"]),
    }


def joint_class_count(partitions: list, n_x: int) -> dict:
    """mask -> number of joint classes for a 4-partition profile."""
    k = len(partitions)
    counts = {0: 1}
    for mask in range(1, 1 << k):
        idx = [i for i in range(k) if (mask >> i) & 1]
        seen = set()
        for x in range(n_x):
            seen.add(tuple(partitions[i][x] for i in idx))
        counts[mask] = len(seen)
    return counts


def spot_ingleton_profile() -> dict:
    """Recompute the 8-point Ingleton profile and the 4*5 < 7*3 witness."""
    parts = [
        [0, 0, 0, 0, 1, 0, 2, 3],
        [0, 1, 0, 1, 2, 1, 1, 2],
        [0, 0, 0, 1, 2, 0, 1, 2],
        [0, 1, 0, 1, 0, 0, 0, 2],
    ]
    c = joint_class_count(parts, 8)
    listed = [c[m] for m in range(1, 16)]
    lhs = c[1] * c[2] * c[7] * c[11] * c[12]
    rhs = c[3] * c[5] * c[9] * c[6] * c[10]
    submod_pairs = []
    for a in range(1, 16):
        for b in range(1, 16):
            inter = a & b
            rhs_c = c[a | b] * (c[inter] if inter else 1)
            if c[a] * c[b] < rhs_c:
                submod_pairs.append({
                    "a": a, "b": b,
                    "lhs_product": c[a] * c[b],
                    "rhs_product": rhs_c,
                })
    return {
        "n": 8,
        "joint_class_counts_mask_1_to_15": listed,
        "ingleton_lhs_product": lhs,
        "ingleton_rhs_product": rhs,
        "ingleton_violated": lhs > rhs,
        "class_count_submodularity_violations": len(submod_pairs),
        "first_violation": submod_pairs[0] if submod_pairs else None,
        "ok": (listed == [4, 3, 5, 3, 5, 4, 6, 3, 5, 5, 6, 6, 6, 7, 7]
               and lhs == 2592 and rhs == 2500
               and len(submod_pairs) == 2),
    }


def spot_q6_factors() -> dict:
    """Exact q=6 memory/cap factor tradeoff check."""
    factors = [(6,), (2, 3), (2, 2, 2)]
    table = []
    for f in factors:
        p = 1
        for a in f:
            p *= a
        table.append({
            "factors": list(f),
            "max_classes": max(f),
            "sum_classes": sum(f),
            "product": p,
            "feasible_q6": p >= 6,
        })
    # M=2: minimum product >= 6 with each factor <= 2
    best_prod = None
    best_k = None
    for k in range(1, 5):
        p = 1
        for _ in range(k):
            p *= 2
        if p >= 6:
            best_prod = p
            best_k = k
            break
    ratio = Fraction(best_prod, 6)
    return {
        "factor_table": table,
        "max_classes_sequence": [row["max_classes"] for row in table],
        "sum_classes_sequence": [row["sum_classes"] for row in table],
        "M2_min_k": best_k,
        "M2_min_product": best_prod,
        "M2_penalty_ratio": "%d/%d" % (ratio.numerator, ratio.denominator),
        "ok": ([row["max_classes"] for row in table] == [6, 3, 2]
               and [row["sum_classes"] for row in table] == [6, 5, 6]
               and best_k == 3 and best_prod == 8
               and ratio == Fraction(4, 3)),
    }


# ---------------------------------------------------------------------------
# GF(2) cyclic polynomials for Rule-150 spot checks
# ---------------------------------------------------------------------------

def cyclic_mul(a: int, b: int, n: int) -> int:
    out = 0
    for i in range(n):
        if (a >> i) & 1:
            for j in range(n):
                if (b >> j) & 1:
                    out ^= 1 << ((i + j) % n)
    return out


def bit_list(mask: int, n: int) -> list:
    return [e for e in range(n) if (mask >> e) & 1]


def mult_matrix_gf2(mask: int, n: int) -> list:
    cols = []
    for j in range(n):
        img = cyclic_mul(mask, 1 << j, n)
        cols.append([(img >> i) & 1 for i in range(n)])
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def rank_gf2(matrix: list) -> int:
    basis = {}
    rank = 0
    for row in matrix:
        x = 0
        for j, bit in enumerate(row):
            if bit:
                x |= 1 << j
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                rank += 1
                break
    return rank


def rule150_poly(n: int) -> int:
    return (1 << 0) | (1 << 1) | (1 << (n - 1))


def rule150_inverse(n: int):
    p = rule150_poly(n)
    for cand in range(1, 1 << n):
        if cyclic_mul(p, cand, n) == 1:
            return cand
    return None


def rule150_formula_q(n: int) -> int:
    k = n // 3
    q = 1
    for i in range(1, k + 1):
        q ^= 1 << ((3 * i) % n)
        q ^= 1 << ((-3 * i) % n)
    return q


def multiplicative_order(mask: int, n: int) -> int:
    acc = 1
    for order in range(1, 64):
        acc = cyclic_mul(acc, mask, n)
        if acc == 1:
            return order
    return -1


def cyclic_radius(mask: int, n: int) -> int:
    supp = bit_list(mask, n)
    if not supp:
        return 0
    best = None
    for shift in range(n):
        ds = []
        for e in supp:
            d = (e - shift) % n
            ds.append(min(d, n - d))
        rad = max(ds)
        if best is None or rad < best:
            best = rad
    return best


def spot_rule150_ring() -> dict:
    rows = []
    for n in (4, 5, 6, 7, 8):
        p = rule150_poly(n)
        q = rule150_inverse(n)
        rank = rank_gf2(mult_matrix_gf2(p, n))
        row = {
            "n": n,
            "p_support": bit_list(p, n),
            "invertible": q is not None,
            "rank": rank,
            "expected_rank": n if (n % 3 != 0) else 4,
            "q_support": bit_list(q, n) if q is not None else None,
            "P_eq_Q": (p == q),
        }
        if n in (5, 7, 8):
            qf = rule150_formula_q(n)
            row["formula_q_matches"] = (qf == q)
            row["q_support_size"] = len(bit_list(qf, n))
            row["q_radius"] = cyclic_radius(qf, n)
            row["expected_q_support_size"] = 2 * (n // 3) + 1
            row["expected_q_radius"] = (n - 1) // 2
            row["P_eq_Q"] = (p == qf)
            order = multiplicative_order(p, n)
            row["ord_P"] = order
            row["D1_Q"] = order - 1
        rows.append(row)
    n4 = rows[0]
    ok = (
        n4["invertible"] and n4["q_support"] == [0, 1, 3]
        and rows[1]["invertible"] and rows[1]["rank"] == 5
        and rows[1]["formula_q_matches"] and rows[1]["q_support_size"] == 3
        and rows[1]["q_radius"] == 2 and rows[1]["D1_Q"] == 2
        and (not rows[2]["invertible"]) and rows[2]["rank"] == 4
        and rows[3]["invertible"] and rows[3]["rank"] == 7
        and rows[3]["formula_q_matches"] and rows[3]["q_support_size"] == 5
        and rows[3]["q_radius"] == 3 and rows[3]["D1_Q"] == 6
        and rows[4]["invertible"] and rows[4]["rank"] == 8
        and rows[4]["formula_q_matches"] and rows[4]["q_support_size"] == 5
        and rows[4]["q_radius"] == 3 and rows[4]["D1_Q"] == 3
        and all(row["rank"] == row["expected_rank"] for row in rows)
    )
    return {"rows": rows, "ok": ok}


def spot_and_on_f2_2() -> dict:
    """Independent AND/period-subspace check on F2^2."""
    # order of points: (0,0)=0, (0,1)=1, (1,0)=2, (1,1)=3
    values = [0, 0, 0, 1]
    fibers = {}
    for x, v in enumerate(values):
        fibers.setdefault(v, []).append(x)
    sizes = sorted(len(v) for v in fibers.values())
    # period subspace T = {v in F2^2: f(x+v)=f(x) for all x}
    period = []
    for v in range(4):
        good = True
        for x in range(4):
            y = x ^ v
            if values[y] != values[x]:
                good = False
                break
        if good:
            period.append(v)
    return {
        "values": values,
        "class_count": len(fibers),
        "fiber_sizes": sizes,
        "period_subspace": period,
        "period_dim": {1: 0, 2: 1, 4: 2}.get(len(period), -1),
        "min_linear_rank_factorizing_and": 2,
        "coset_partition": (sizes == [2, 2]),
        "ok": (len(fibers) == 2 and sizes == [1, 3]
               and period == [0] and len(period) == 1),
    }


# ---------------------------------------------------------------------------
# manuscript structure and text checks
# ---------------------------------------------------------------------------

THEOREM_RE = re.compile(
    r"^\*\*(Theorem|Proposition|Lemma|Corollary)\s+([0-9]+\.[0-9]+)")


def parse_theorem_blocks(text: str) -> dict:
    lines = text.splitlines()
    starts = []
    for i, line in enumerate(lines):
        m = THEOREM_RE.match(line)
        if m:
            starts.append((i, m.group(1), m.group(2), line))
    blocks = []
    for idx, (i, kind, num, line) in enumerate(starts):
        end = starts[idx + 1][0] if idx + 1 < len(starts) else len(lines)
        block_lines = lines[i:end]
        block_text = "\n".join(block_lines)
        qed_count = block_text.count("QED")
        has_proof = "*Proof.*" in block_text
        # bold header may wrap over several lines; collect until closing '**'
        header_parts = [lines[i]]
        j = i
        while header_parts[-1].count("**") < 2 and j + 1 < end:
            j += 1
            header_parts.append(lines[j])
        header_text = " ".join(header_parts)
        refs = sorted(set(re.findall(r"R19[A-Z]+-[0-9A-Z]+", header_text)))
        tier_in_header = ("Tier 1" in header_text or "Tier 2" in header_text
                          or "Tier 3" in header_text)
        blocks.append({
            "kind": kind,
            "number": num,
            "line": i + 1,
            "header": header_text[:160],
            "qed_count": qed_count,
            "has_proof": has_proof,
            "claim_refs": refs,
            "tier_tag_in_header": tier_in_header,
            "unprotected": qed_count == 0 or not has_proof,
        })
    # orphan QED = QED lines outside every block span
    block_lines_set = set()
    for idx, (i, kind, num, line) in enumerate(starts):
        end = starts[idx + 1][0] if idx + 1 < len(starts) else len(lines)
        block_lines_set.update(range(i, end))
    orphan_qeds = [i + 1 for i, l in enumerate(lines)
                   if "QED" in l and i not in block_lines_set]
    # numbering sequence per section
    numbering_ok = True
    by_section = {}
    for b in blocks:
        sec, sub = b["number"].split(".")
        by_section.setdefault(sec, []).append(int(sub))
    for sec, subs in by_section.items():
        if subs != list(range(1, len(subs) + 1)):
            numbering_ok = False
    placeholders = {}
    for token in ("TODO", "TBD", "FIXME", "???", "PLACEHOLDER", "XXX"):
        hits = [i + 1 for i, l in enumerate(lines) if token in l]
        if hits:
            placeholders[token] = hits
    editorial = {
        "mangled_sentence_question": [
            i + 1 for i, l in enumerate(lines)
            if ("states/infinite inputs?" in l or "inputs?—" in l)
        ],
        "theorems_2_4_range_citation": [
            i + 1 for i, l in enumerate(lines)
            if "Theorems 2.2–2.4" in l
        ],
    }
    tier_mentions = [i + 1 for i, l in enumerate(lines) if "Tier " in l]
    spacetime_lines = [i + 1 for i, l in enumerate(lines)
                       if "spacetime" in l.lower()]
    return {
        "line_count": len(lines),
        "headers": [l for l in lines if l.startswith("#")],
        "theorem_block_count": len(blocks),
        "qed_total": text.count("QED"),
        "blocks": blocks,
        "unprotected_blocks": [
            {"kind": b["kind"], "number": b["number"], "line": b["line"]}
            for b in blocks if b["unprotected"]
        ],
        "blocks_without_claim_ref": [
            {"kind": b["kind"], "number": b["number"], "line": b["line"]}
            for b in blocks if not b["claim_refs"]
        ],
        "blocks_with_tier_tag": [
            b["number"] for b in blocks if b["tier_tag_in_header"]
        ],
        "orphan_qed_lines": orphan_qeds,
        "numbering_ok": numbering_ok,
        "placeholders": placeholders,
        "editorial": editorial,
        "tier_mentions": tier_mentions,
        "spacetime_mentions": spacetime_lines,
        "tier1_claim_explicit": "Every statement in this manuscript is explicitly in one of three tiers" in text,
        "references_present": {
            "Kinser": "Kinser" in text,
            "Vámos": "Vámos" in text,
            "Tarry": "Tarry" in text,
            "Kari": "Kari" in text,
            "Beaur": "Beaur" in text,
            "HSMR": "Hernandez Serrano" in text,
            "core_audit": "round19_core_audit" in text,
            "applied_audit": "round19_applied_audit" in text,
        },
    }


def extract_manuscript_claim_refs(text: str) -> dict:
    refs = sorted(set(re.findall(r"R19[A-Z]+-[0-9A-Z]+", text)))
    return {
        "all": refs,
        "non_claim_labels": [r for r in refs if not r[-1].isdigit()],
        "claim_ids": [r for r in refs if r[-1].isdigit()],
    }


# ---------------------------------------------------------------------------
# manifest, claims and test-count verification (read-only)
# ---------------------------------------------------------------------------

ROUND19_LANES = [
    "round19_foundation", "round19_distinctions", "round19_gap",
    "round19_algebra", "round19_resource", "round19_ca_recovery",
    "round19_cybernetics", "round19_prior_art",
]


def resolve_manifest_path(root: Path, base: Path, name: str):
    for cand in (base / name, base / "data" / name, root / name):
        if cand.exists():
            return cand
    return None


def verify_round19_manifests(root: Path) -> dict:
    records = []
    mismatches = []
    schema_issues = []
    total_hashes = 0
    for lane in ROUND19_LANES:
        base = root / "experiments" / lane
        m = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
        rfile = resolve_manifest_path(
            root, base, m.get("results_file", "data/results.json"))
        if rfile is None:
            mismatches.append({"lane": lane, "kind": "missing_results"})
            continue
        rsha = sha256_file(rfile)
        total_hashes += 1
        if rsha != m.get("results_sha256"):
            mismatches.append({"lane": lane, "kind": "results_sha256"})
        if rfile.stat().st_size != m.get("results_bytes"):
            mismatches.append({"lane": lane, "kind": "results_bytes"})
        src = m.get("source_sha256", {})
        basename_only = []
        for name, want in sorted(src.items()):
            p = resolve_manifest_path(root, base, name)
            if p is None:
                mismatches.append({"lane": lane, "kind": "missing",
                                   "name": name})
                continue
            got = sha256_file(p)
            total_hashes += 1
            if got != want:
                mismatches.append({"lane": lane, "kind": "source_sha256",
                                   "name": name})
            if "/" not in name:
                basename_only.append(name)
        if basename_only:
            schema_issues.append({
                "lane": lane,
                "issue": "source_sha256 keys are basenames, not repo-relative",
                "keys": basename_only,
            })
        # check counts against lane results and claims
        results = json.loads(rfile.read_text(encoding="utf-8"))
        summary = results.get("summary", {})
        res_checks = results.get("check_count", summary.get("check_count"))
        if res_checks != m.get("check_count"):
            mismatches.append({"lane": lane, "kind": "check_count",
                               "manifest": m.get("check_count"),
                               "results": res_checks})
        claims_lines = [ln for ln in (base / "claims.tsv").read_text(
            encoding="utf-8").splitlines() if ln.strip()]
        n_claims = len(claims_lines) - 1
        if n_claims != m.get("claim_count"):
            mismatches.append({"lane": lane, "kind": "claim_count",
                               "manifest": m.get("claim_count"),
                               "claims_tsv": n_claims})
        records.append({
            "lane": lane,
            "results_sha256": rsha,
            "source_entries": len(src),
            "check_count": m.get("check_count"),
            "claim_count": m.get("claim_count"),
            "basename_only_keys": basename_only,
        })
    return {
        "lanes": records,
        "mismatches": mismatches,
        "schema_issues": schema_issues,
        "total_hashes_checked": total_hashes,
        "ok": (len(mismatches) == 0 and len(records) == len(ROUND19_LANES)),
    }


def parse_claims_tsv(path: Path) -> dict:
    lines = [ln for ln in path.read_text(encoding="utf-8").splitlines()
             if ln.strip()]
    header = lines[0].split("\t")
    rows = [ln.split("\t") for ln in lines[1:]]
    ids = [r[0] for r in rows if r]
    return {"header": header, "rows": rows, "ids": ids,
            "row_count": len(rows)}


def r19_claims_in_root(root: Path) -> dict:
    parsed = parse_claims_tsv(root / "claims.tsv")
    r19 = [r for r in parsed["rows"] if r and r[0].startswith("R19")]
    prefix_counts = {}
    for r in r19:
        pref = r[0].split("-")[0]
        prefix_counts[pref] = prefix_counts.get(pref, 0) + 1
    statuses = {}
    allowed = {"proved", "independently reproduced", "qualified",
               "conjectural", "refuted", "open", "attested", "negative"}
    bad_status = []
    for r in r19:
        st = r[2] if len(r) > 2 else ""
        statuses[st] = statuses.get(st, 0) + 1
        if st not in allowed:
            bad_status.append((r[0], st))
    return {
        "total_rows": parsed["row_count"],
        "r19_row_count": len(r19),
        "r19_prefix_counts": prefix_counts,
        "r19_status_counts": statuses,
        "bad_statuses": bad_status,
        "r19_ids": sorted(r[0] for r in r19),
    }


def lane_claim_counts(root: Path) -> dict:
    out = {}
    allowed = {"proved", "independently reproduced", "qualified",
               "conjectural", "refuted", "open", "attested", "negative"}
    bad = []
    for lane in ROUND19_LANES:
        parsed = parse_claims_tsv(root / "experiments" / lane / "claims.tsv")
        out[lane] = parsed["row_count"]
        for r in parsed["rows"]:
            if len(r) != 9:
                bad.append((lane, r[0] if r else "", "columns"))
            elif r[2] not in allowed:
                bad.append((lane, r[0], r[2]))
    return {"claim_counts": out, "bad_claims": bad}


def test_function_counts(root: Path) -> dict:
    out = {}
    for lane in ROUND19_LANES:
        p = root / "tests" / ("test_%s.py" % lane)
        text = p.read_text(encoding="utf-8")
        out[lane] = len(re.findall(r"^def test_", text, re.M))
    return out


def load_lane_results(root: Path, lane: str) -> dict:
    p = root / "experiments" / lane / "data" / "results.json"
    return json.loads(p.read_text(encoding="utf-8"))
