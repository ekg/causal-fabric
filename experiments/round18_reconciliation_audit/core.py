"""Exact-arithmetic and text-scan core for the Round-18 reconciliation audit.

All functions are deterministic and side-effect free: they read committed
text/JSON/TSV files (never import or edit sibling lanes, tools or docs) and
return plain JSON-serialisable dictionaries.  Central arithmetic is exact
(``int``, ``fractions.Fraction``); no floating point, randomness or wall
clock is used anywhere in this module.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import re
from fractions import Fraction
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANE = "round18_reconciliation_audit"
OWNER = "round18-reconciliation-audit"
PREFIX = "R18RECA-"
ROUND = 18
BASE_COMMIT = "47a5794"

DOCS = [
    "manuscript_round18.md",
    "report_round18.md",
    "GOAL_SPEC.md",
    "STATUS.md",
    "README.md",
    "ASSUMPTIONS.md",
    "COUNTEREXAMPLES.md",
    "REFINEMENT.md",
]

CANONICAL_STATUSES = (
    "proved",
    "independently reproduced",
    "conjectural",
    "refuted",
    "numerically supported",
)


# --------------------------------------------------------------------------
# io helpers
# --------------------------------------------------------------------------

def read_text(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def sha256_file(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def load_tsv(rel: str) -> list[dict]:
    with (ROOT / rel).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def load_json(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def round18_lane_dirs(include_self: bool = False) -> list[str]:
    """Committed Round-18 lane directories.  The auditor lane itself is
    excluded by default so that every count/enumeration describes the audited
    integration, not the audit."""
    dirs = sorted(
        p.name for p in (ROOT / "experiments").glob("round18_*") if p.is_dir()
    )
    if include_self:
        return dirs
    return [d for d in dirs if d != LANE]


def canonical_status(raw: str) -> str:
    """Re-implementation of tools/build_claims.canonical_status as text logic
    (the tool is never imported)."""
    low = raw.strip().lower()
    if "refuted" in low:
        return "refuted"
    if (
        "missing evidence" in low
        or "preprint claim" in low
        or "preprint source" in low
        or "reported" in low
        or "interpretation" in low
        or "conjecture" in low
        or low.startswith("conditional")
        or low.startswith("researcher inference")
    ):
        return "conjectural"
    if low == "open" or "conjectural" in low or "coverage-limited negative" in low or "open_obstructed" in low or "register/open" in low or "open_conditional" in low or "negative_open" in low:
        return "conjectural"
    if low in ("attested", "certified"):
        return "independently reproduced"
    if low == "negative":
        return "proved"
    if low in ("qualified", "confirmed"):
        return "independently reproduced"
    if low == "scoped_structured_no_go":
        return "proved"
    if "numerically supported" in low:
        return "numerically supported"
    norm = low.replace("_", " ").replace("-", " ")
    if "independently reproduced" in norm:
        return "independently reproduced"
    if (
        low.startswith("proved")
        or low.startswith("derived")
        or low.startswith("formalization")
        or low.startswith("standard")
        or low.startswith("exact")
    ):
        return "proved"
    return "UNCLASSIFIED"


# --------------------------------------------------------------------------
# exact arithmetic helpers (GF(2)[S]/(S^N - 1) bit masks, integer spans)
# --------------------------------------------------------------------------

def gf2_mul(a: int, b: int, n: int) -> int:
    """Multiply two GF(2) polynomials modulo S^n - 1 (bit k = coefficient S^k)."""
    out = 0
    i = 0
    x = a
    while x:
        if x & 1:
            step = i % n
            for k in range(n):
                if (b >> k) & 1:
                    out ^= 1 << ((k + step) % n)
        x >>= 1
        i += 1
    return out


def gf2_pow(a: int, e: int, n: int) -> int:
    out = 1
    base = a
    while e:
        if e & 1:
            out = gf2_mul(out, base, n)
        base = gf2_mul(base, base, n)
        e >>= 1
    return out


def mask_support(mask: int, n: int) -> list[int]:
    return [k for k in range(n) if (mask >> k) & 1]


def rho_mask(mask: int, n: int) -> int:
    """Circular support radius ``max_k min(k, n-k)``; ``rho(1) = 0``."""
    supp = mask_support(mask, n)
    if not supp:
        return 0
    return max(min(k, n - k) for k in supp)


def min_arc_span(supp: list[int], n: int) -> int:
    """Number of cells in the shortest cyclic arc covering ``supp``."""
    s = sorted(supp)
    if not s:
        return 0
    if len(s) == 1:
        return 1
    gaps = [(s[(i + 1) % len(s)] - s[i]) % n for i in range(len(s))]
    return n - max(gaps) + 1


def layout_min_span(supp: list[int], n: int) -> int:
    """Minimal circular span over the declared relabeling group Aff(Z_n)."""
    best = n + 1
    for m in range(1, n):
        if gcd(m, n) != 1:
            continue
        span = min_arc_span([(m * e) % n for e in supp], n)
        if span < best:
            best = span
    return best


def layout_radius(supp: list[int], n: int) -> int:
    """``ceil((span - 1) / 2)``, which equals ``span // 2`` for integer spans."""
    return layout_min_span(supp, n) // 2


# --------------------------------------------------------------------------
# 1. coherent target / threshold table (manuscript Appendix B.1, section 4)
# --------------------------------------------------------------------------

def threshold_table(n_max: int = 8) -> dict:
    rows = []
    for n in range(1, n_max + 1):
        lhs = 16 ** n
        rhs = 729 ** n
        r = 1
        while lhs * r ** 3 <= rhs:
            r += 1
        cert = lhs * (r - 1) ** 3 <= rhs < lhs * r ** 3
        N = 4 ** n
        N2 = N * N
        c = 1
        while 2 * (c + 1) ** 2 - (c + 1) <= N2:
            c += 1
        sylvester = 2 * c * c - c <= N2 < 2 * (c + 1) ** 2 - (c + 1)
        u = 2 ** (n - 1) * (2 ** n + 1) - 1
        t_upper = min(4 ** n - 1, c)
        trivial_impossible = t_upper < r
        pauli_impossible = min(u, c, 4 ** n - 1) < r
        rows.append(
            {
                "n": n,
                "N": N,
                "target": r,
                "target_certificate": cert,
                "class_k_value": 4 ** n,
                "crossing_bound_C_n": c,
                "crossing_bound_certificate": sylvester,
                "pauli_quadratic_upper_U_n": u,
                "trivial_upper": t_upper,
                "trivial_impossible": trivial_impossible,
                "pauli_impossible": pauli_impossible,
                "trivial_verdict": "impossible" if trivial_impossible else "open",
                "pauli_verdict": "impossible" if pauli_impossible else "open",
            }
        )
    trivial_lower = [2, 6, 16, 36, 96]  # 2; 6; 16; 6*6; 16*6
    pauli_lower = [2, 6, 12, 36, 72]  # 2; 6; 6*2; 6*6; 12*6
    lower_cert = (
        trivial_lower[2] == 16 * 1
        and pauli_lower[2] == 6 * 2
        and trivial_lower[3] == 6 * 6
        and pauli_lower[3] == 6 * 6
        and trivial_lower[4] == 16 * 6
        and pauli_lower[4] == 12 * 6
    )
    intervals = {
        "T_trivial_n2": [trivial_lower[1], rows[1]["trivial_upper"]],
        "T_pauli_n2": [pauli_lower[1], rows[1]["pauli_quadratic_upper_U_n"]],
        "T_trivial_n3": [trivial_lower[2], rows[2]["trivial_upper"]],
        "T_pauli_n3": [pauli_lower[2], rows[2]["pauli_quadratic_upper_U_n"]],
        "T_trivial_n4": [trivial_lower[3], rows[3]["trivial_upper"]],
        "T_trivial_n5": [trivial_lower[4], rows[4]["trivial_upper"]],
        "T_pauli_n4": [pauli_lower[3], rows[3]["pauli_quadratic_upper_U_n"]],
        "T_pauli_n5": [pauli_lower[4], rows[4]["pauli_quadratic_upper_U_n"]],
    }
    return {
        "rows": rows,
        "certified_lower_bounds": {
            "T_trivial_n1_to_5": trivial_lower,
            "T_pauli_n1_to_5": pauli_lower,
            "certificate_ok": bool(lower_cert),
        },
        "intervals": intervals,
        "historical_n2_brackets": {
            "T_trivial": ["[6,16]", "[6,15] (R18CALG-08)", "[6,11] (R18CN6-04)"],
            "T_pauli": ["[6,12]", "[6,9] (R18CALG-08)"],
        },
    }


def parse_markdown_table(lines: list[str], header_prefix: str) -> list[list[str]]:
    """Parse the first markdown table whose header row contains ``header_prefix``."""
    rows: list[list[str]] = []
    started = False
    for line in lines:
        s = line.strip()
        if not started:
            if s.startswith("|") and header_prefix in s:
                started = True
            continue
        if not s.startswith("|"):
            break
        cells = [c.strip() for c in s.strip("|").split("|")]
        if all(set(c) <= set("-: ") for c in cells):
            continue
        rows.append(cells)
    return rows


def manuscript_threshold_table_check() -> dict:
    """Compare the recomputed threshold table with manuscript Appendix B.1."""
    lines = read_text("manuscript_round18.md").splitlines()
    table = parse_markdown_table(lines, "| n | N=4^n | target_n |")
    rec = threshold_table()
    mismatches = []
    if len(table) != len(rec["rows"]):
        mismatches.append(f"row count {len(table)} != {len(rec['rows'])}")
    for cells, row in zip(table, rec["rows"]):
        try:
            n = int(cells[0])
            N = int(cells[1])
            target = int(cells[2])
            C = int(cells[3])
            T_upper = int(cells[4])
            t_status = cells[5]
            U = int(cells[6])
            p_status = cells[7]
        except (ValueError, IndexError):
            mismatches.append(f"unparsable row {cells}")
            continue
        if (
            n != row["n"]
            or N != row["N"]
            or target != row["target"]
            or C != row["crossing_bound_C_n"]
            or T_upper != row["trivial_upper"]
            or U != row["pauli_quadratic_upper_U_n"]
        ):
            mismatches.append(f"numeric mismatch at n={n}: {cells}")
        if not t_status.startswith(row["trivial_verdict"]):
            mismatches.append(f"trivial verdict mismatch at n={n}: {t_status}")
        if not p_status.startswith(row["pauli_verdict"]):
            mismatches.append(f"pauli verdict mismatch at n={n}: {p_status}")
    return {
        "rows_parsed": len(table),
        "mismatches": mismatches,
        "ok": not mismatches and len(table) == 8,
    }


# --------------------------------------------------------------------------
# 2. matrix-multiplication windows (Appendix B.2, section 4.5)
# --------------------------------------------------------------------------

def mm_windows() -> dict:
    """Recompute the published M_r subrank windows.

    Constructive lower bound 3r-3 for r>=3 (2 at r=2); quadratic upper bound
    r(r+1)/2 minus 1 for even r and for odd r>=5 (odd-side equality exclusion
    R18MMR-04); exact values at r=2,3,4.
    """
    table = {}
    lower_override = {16: 81, 32: 189, 64: 729, 9: 36}
    upper_override = {9: 45}
    for r in (2, 3, 4, 5, 6, 7, 8, 9, 16, 32, 64):
        lower = 2 if r == 2 else lower_override.get(r, 3 * r - 3)
        upper = r * (r + 1) // 2
        if r == 2:
            upper = 2
        elif r == 3:
            upper = 6
        elif r == 4:
            upper = 9
        else:
            upper = r * (r + 1) // 2 - 1
        if r in upper_override:
            upper = upper_override[r]
        table[r] = {"lower": lower, "upper": upper}
    exact = {2: 2, 3: 6, 4: 9}
    return {
        "windows": {str(k): v for k, v in table.items()},
        "exact": {str(k): v for k, v in exact.items()},
        "consistent": all(
            table[r]["lower"] == table[r]["upper"] == exact[r] for r in exact
        ),
        "border_rank_claims": {
            "R(M_2)=Rbar(M_2)=7": 7,
            "R(M_3) in [17,23]": [17, 23],
            "R(M_4) in [31,48]": [31, 48],
            "R(T(G_3))=Rbar(T(G_3))=64": 64,
        },
    }


def manuscript_mm_table_check() -> dict:
    lines = read_text("manuscript_round18.md").splitlines()
    table = parse_markdown_table(lines, "| M_r | constructive lower |")
    rec = mm_windows()["windows"]
    mismatches = []
    for cells in table:
        try:
            r = int(cells[0].replace("M_", ""))
            lower = int(cells[1])
            upper = int(cells[2])
        except (ValueError, IndexError):
            mismatches.append(f"unparsable row {cells}")
            continue
        want = rec.get(str(r))
        if want is None:
            mismatches.append(f"unexpected r={r}")
            continue
        if lower != want["lower"] or upper != want["upper"]:
            mismatches.append(
                f"row r={r}: {lower},{upper} != {want['lower']},{want['upper']}"
            )
    return {
        "rows_parsed": len(table),
        "mismatches": mismatches,
        "ok": not mismatches and len(table) == 7,
    }


# --------------------------------------------------------------------------
# 3. omega certificate (exact integer comparisons)
# --------------------------------------------------------------------------

def omega_certificate() -> dict:
    num, den = 2371552, 1000000
    frac = Fraction(num, den)
    checks = {
        "exact_rational_74111_over_31250": str(frac) == "74111/31250",
        "upper_lt_3": frac < 3,
        "lower_ge_2": frac >= 2,
        "2_pow_in_[4,8)": 2 ** num >= 4 ** den and 2 ** num < 8 ** den,
        "2_pow_strictly_gt_4": 2 ** num > 4 ** den,
        "3_pow_in_[9,14)": 3 ** num >= 9 ** den and 3 ** num < 14 ** den,
        "4_pow_in_[16,32)": 4 ** num >= 16 ** den and 4 ** num < 32 ** den,
        "4_pow_lt_49": 4 ** num < 49 ** den,
    }
    return {
        "input_omega_numerator": num,
        "input_omega_denominator": den,
        "exact_fraction": str(frac),
        "decimal_string": "2.371552",
        "basis": (
            "arXiv:2307.07970v2 (SODA 2024, DOI 10.1137/1.9781611977912.134) "
            "abstract: omega <= 2.371552 (improved from 2.371866), "
            "alpha >= 0.321334"
        ),
        "checks": checks,
        "ok": all(checks.values()),
    }


# --------------------------------------------------------------------------
# 4. Rule-150 inverse family (Theorem 6.1, Appendix B.4)
# --------------------------------------------------------------------------

def rule150_family(n_max: int = 60) -> dict:
    rows = []
    failures = []
    for n in range(4, n_max + 1):
        if n % 3 == 0:
            continue
        r = n % 3
        k = (n - r) // 3
        P = (1 << 0) | (1 << 1) | (1 << (n - 1))
        Q = 1 << 0
        for i in range(1, k + 1):
            Q ^= 1 << ((3 * i) % n)
            Q ^= 1 << ((-3 * i) % n)
        prod = gf2_mul(P, Q, n)
        support_ok = mask_support(Q, n) == [e for e in range(n) if e % 3 in (0, r)]
        row = {
            "n": n,
            "k": k,
            "r": r,
            "inverse_ok": prod == 1,
            "support_size": bin(Q).count("1"),
            "support_size_ok": bin(Q).count("1") == 2 * k + 1,
            "support_residues_ok": support_ok,
            "rho_P": rho_mask(P, n),
            "rho_Q": rho_mask(Q, n),
            "rho_P_ok": rho_mask(P, n) == 1,
            "rho_Q_ok": rho_mask(Q, n) == (n - 1) // 2,
            "P_eq_Q": P == Q,
            "distinct_ok": (P == Q) == (n == 4),
        }
        rows.append(row)
        if not all(
            row[key]
            for key in (
                "inverse_ok",
                "support_size_ok",
                "support_residues_ok",
                "rho_P_ok",
                "rho_Q_ok",
                "distinct_ok",
            )
        ):
            failures.append(n)
    b4 = {}
    for n in (5, 7, 8, 10, 11, 13, 64):
        r = n % 3
        k = (n - r) // 3
        rhoP, rhoQ = 1, (n - 1) // 2
        b4[n] = {
            "rho_P": rhoP,
            "rho_Q": rhoQ,
            "A_min": [rhoP, rhoQ],
            "W_R_min": [2 * n * (rhoP + 1), 2 * n * (rhoQ + 1)],
            "q_min": [4, 2 ** (2 * ((n - 1) // 2))],
            "support_size_Q": 2 * k + 1,
        }
    return {
        "n_checked": len(rows),
        "rows": rows,
        "failures": failures,
        "appendix_b4_rows": {str(k): v for k, v in b4.items()},
        "ok": not failures and len(rows) > 0,
    }


def parse_int_cell(cell: str) -> int:
    """Parse an integer or an exact power-of-two expression like ``2^{62}``."""
    s = cell.strip()
    m = re.fullmatch(r"2\^\{?([0-9]+)\}?", s)
    if m:
        return 2 ** int(m.group(1))
    return int(s)


def manuscript_b4_table_check() -> dict:
    """Compare the recomputed B.4 cost table with manuscript Appendix B.4."""
    lines = read_text("manuscript_round18.md").splitlines()
    table = parse_markdown_table(lines, "| n | rho(P) | rho(Q) |")
    rec = rule150_family()["appendix_b4_rows"]
    mismatches = []
    for cells in table:
        try:
            n = int(cells[0])
            rho_p, rho_q = int(cells[1]), int(cells[2])
            amin_p, amin_q = [parse_int_cell(x) for x in cells[3].split("/")]
            wr_p, wr_q = [parse_int_cell(x) for x in cells[4].split("/")]
            qm_p, qm_q = [parse_int_cell(x) for x in cells[5].split("/")]
        except (ValueError, IndexError):
            mismatches.append(f"unparsable row {cells}")
            continue
        want = rec.get(str(n))
        if want is None:
            mismatches.append(f"unexpected n={n}")
            continue
        if [rho_p, rho_q] != [want["rho_P"], want["rho_Q"]]:
            mismatches.append(f"rho row n={n}")
        if [amin_p, amin_q] != want["A_min"]:
            mismatches.append(f"A_min row n={n}")
        if [wr_p, wr_q] != want["W_R_min"]:
            mismatches.append(f"W_R_min row n={n}")
        if [qm_p, qm_q] != want["q_min"]:
            mismatches.append(f"q_min row n={n}")
    return {
        "rows_parsed": len(table),
        "mismatches": mismatches,
        "ok": not mismatches and len(table) == 7,
    }


# --------------------------------------------------------------------------
# 5. layout-invariant radii (section 6.5)
# --------------------------------------------------------------------------

def layout_radius_family() -> dict:
    rows = []
    failures = []
    declared = (5, 7, 8, 10, 11, 13, 14, 16, 25, 32, 40, 64)
    for n in declared:
        r = n % 3
        k = (n - r) // 3
        supp_p = [0, 1, n - 1]
        supp_q = sorted(
            {0}
            | {(3 * i) % n for i in range(1, k + 1)}
            | {(-3 * i) % n for i in range(1, k + 1)}
        )
        rp = layout_radius(supp_p, n)
        rq = layout_radius(supp_q, n)
        ok = rp == 1 and rq == (n - 1) // 3
        rows.append(
            {
                "n": n,
                "R_star_P": rp,
                "R_star_Q": rq,
                "predicted": [1, (n - 1) // 3],
                "ok": ok,
            }
        )
        if not ok:
            failures.append(n)
    by_n = {row["n"]: row for row in rows}
    return {
        "rows": rows,
        "failures": failures,
        "sum_at_64": by_n[64]["R_star_P"] + by_n[64]["R_star_Q"],
        "ok": not failures and by_n[64]["R_star_P"] + by_n[64]["R_star_Q"] < 32,
    }


# --------------------------------------------------------------------------
# 6. ECA rule labels versus the declared ring polynomial convention
# --------------------------------------------------------------------------

def eca_rule_number(fn) -> int:
    """``f_R(l, c, h) = (R >> (4l + 2c + h)) & 1``."""
    return sum(fn((i >> 2) & 1, (i >> 1) & 1, i & 1) << i for i in range(8))


def eca_rule_labels() -> dict:
    """Ring convention declared in round18_ca_bridge results.conventions:
    bit k of the mask is the coefficient of ``S^k`` and
    ``(P_p x)_i = sum_k p_k x_{i+k}``; hence ``S`` pulls ``x_{i+1}`` (the
    right neighbour h) and ``S^{-1}`` pulls ``x_{i-1}`` (the left neighbour l).
    """
    rules = {
        "rule_90 = l xor h": eca_rule_number(lambda l, c, h: l ^ h),
        "rule_102 = c xor h": eca_rule_number(lambda l, c, h: c ^ h),
        "rule_60 = l xor c": eca_rule_number(lambda l, c, h: l ^ c),
        "rule_150 = l xor c xor h": eca_rule_number(lambda l, c, h: l ^ c ^ h),
    }
    n = 8
    m_90 = (1 << 1) | (1 << (n - 1))
    m_1_plus_S = (1 << 0) | (1 << 1)
    m_1_plus_Sinv = (1 << 0) | (1 << (n - 1))

    def masks(N: int) -> tuple[int, int, int]:
        return (
            (1 << 1) | (1 << (N - 1)),            # P_90 = S + S^-1
            (1 << 0) | (1 << 1),                  # 1 + S     = rule 102
            (1 << 0) | (1 << (N - 1)),            # 1 + S^-1  = rule 60
        )

    with_p60 = True
    with_p102_iff = True
    for N, k in ((8, 0), (8, 1), (9, 0), (11, 1), (16, 2)):
        p90, _, p60 = masks(N)
        lhs = gf2_pow(p90, 2 ** k, N)
        rhs = gf2_mul(1 << ((2 ** k) % N), gf2_pow(p60, 2 ** (k + 1), N), N)
        with_p60 = with_p60 and lhs == rhs
    for N, k in ((8, 0), (8, 1), (8, 2), (6, 1), (12, 1), (9, 0)):
        p90, p102, _ = masks(N)
        lhs = gf2_pow(p90, 2 ** k, N)
        rhs = gf2_mul(1 << ((2 ** k) % N), gf2_pow(p102, 2 ** (k + 1), N), N)
        with_p102_iff = with_p102_iff and ((lhs == rhs) == ((4 * 2 ** k) % N == 0))
    return {
        "rule_numbers": rules,
        "masks_N8": {
            "S+S^-1": m_90,
            "1+S": m_1_plus_S,
            "1+S^-1": m_1_plus_Sinv,
        },
        "identity_checks": {
            "P90_pow_equals_S_pow_times_P60_pow_unconditional": with_p60,
            "P90_pow_equals_S_pow_times_P102_pow_iff_N_divides_4_2k": with_p102_iff,
        },
        "ok": (
            rules["rule_90 = l xor h"] == 90
            and rules["rule_102 = c xor h"] == 102
            and rules["rule_60 = l xor c"] == 60
            and rules["rule_150 = l xor c xor h"] == 150
            and with_p60
            and with_p102_iff
        ),
    }


# --------------------------------------------------------------------------
# 7. claim ledger audits (root vs lane, duplicates, status mapping)
# --------------------------------------------------------------------------

def lane_prefix_map() -> dict:
    txt = read_text("tools/build_claims.py")
    pairs = re.findall(
        r'"(experiments/round18_[a-z0-9_]+/claims\.tsv)":\s*"([A-Z0-9]+-)"', txt
    )
    return {rel: pref for rel, pref in pairs}


def ledger_ledgers_list() -> list[str]:
    txt = read_text("tools/build_claims.py")
    m = re.search(r"LEDGERS\s*=\s*\[(.*?)\]", txt, re.S)
    if not m:
        return []
    return re.findall(r'"([^"]+claims\.tsv)"', m.group(1))


def claims_ledger_audit() -> dict:
    root_rows = load_tsv("claims.tsv")
    root = {r["id"]: r for r in root_rows}
    id_counts: dict[str, int] = {}
    for r in root_rows:
        id_counts[r["id"]] = id_counts.get(r["id"], 0) + 1
    duplicates = sorted(k for k, v in id_counts.items() if v > 1)
    prefix = lane_prefix_map()
    lanes = round18_lane_dirs(include_self=True)
    unregistered_lanes = []
    lane_row_total = 0
    mismatches = []
    status_pairs = []
    unclassified = []
    lane_ids: set[str] = set()
    for lane in lanes:
        rel = f"experiments/{lane}/claims.tsv"
        pref = prefix.get(rel)
        if pref is None:
            unregistered_lanes.append(lane)
            continue
        rows = load_tsv(rel)
        lane_row_total += len(rows)
        for r in rows:
            cid = r["id"] if r["id"].startswith(pref) else pref + r["id"]
            lane_ids.add(cid)
            rr = root.get(cid)
            if rr is None:
                mismatches.append(f"missing root row {cid}")
                continue
            for col in ("claim", "evidence", "owner", "round"):
                if (rr.get(col) or "").strip() != (r.get(col) or "").strip():
                    mismatches.append(f"{cid}:{col} differs")
            raw = (r.get("status") or "").strip()
            mapped = canonical_status(raw)
            if mapped == "UNCLASSIFIED":
                unclassified.append([lane, cid, raw])
            if raw not in CANONICAL_STATUSES or rr["status"] != raw:
                status_pairs.append(
                    {
                        "lane": lane,
                        "id": cid,
                        "lane_status": raw,
                        "root_status": rr["status"],
                        "canonical_mapping": mapped,
                    }
                )
    r18_root = {i for i, r in root.items() if r["round"] == "18"}
    return {
        "total_claims": len(root_rows),
        "r18_claims": len(r18_root),
        "lane_row_total": lane_row_total,
        "root_equals_lane_rows": lane_row_total == len(r18_root),
        "extra_in_root": sorted(r18_root - lane_ids),
        "missing_from_root": sorted(lane_ids - r18_root),
        "duplicate_ids": duplicates,
        "field_mismatches": mismatches,
        "unregistered_r18_lanes": unregistered_lanes,
        "status_mapping_rows": status_pairs,
        "unclassified_statuses": unclassified,
        "ok": (
            not duplicates
            and not mismatches
            and not unclassified
            and lane_row_total == len(r18_root)
            and not (r18_root - lane_ids)
            and not (lane_ids - r18_root)
        ),
    }


def claims_status_vector() -> dict:
    all_rows = load_tsv("claims.tsv")
    r18_rows = [r for r in all_rows if r["round"] == "18"]
    r18_vector: dict[str, int] = {}
    for r in r18_rows:
        r18_vector[r["status"]] = r18_vector.get(r["status"], 0) + 1
    all_vector: dict[str, int] = {}
    for r in all_rows:
        all_vector[r["status"]] = all_vector.get(r["status"], 0) + 1
    return {
        "r18_total": len(r18_rows),
        "r18_status_vector": dict(sorted(r18_vector.items())),
        "total": len(all_rows),
        "all_status_vector": dict(sorted(all_vector.items())),
    }


def status_mapping_findings() -> list[dict]:
    """Findings on lane-local status strings that lose information (or invert
    polarity) in the integrated ledger."""
    out = []
    flattened: list[str] = []
    for row in claims_ledger_audit()["status_mapping_rows"]:
        raw = row["lane_status"].lower()
        root_status = row["root_status"]
        if raw.startswith("proved") and root_status == "refuted":
            out.append(
                {
                    "key": "status_inversion_" + row["id"],
                    "severity": "medium",
                    "category": "claims_status_mapping",
                    "location": (
                        f"claims.tsv / experiments/{row['lane']}/claims.tsv ({row['id']})"
                    ),
                    "observation": (
                        f"lane status {row['lane_status']!r} is mapped by the "
                        f"substring rule 'refuted' to root status {root_status!r}, "
                        "inverting the polarity of a proved theorem"
                    ),
                }
            )
        elif raw.startswith("proved") and root_status == "proved" and any(
            tok in raw
            for tok in ("conditional", "cited", "open", "region", "refuted", "inherited")
        ):
            flattened.append(f"{row['id']} ({row['lane_status']})")
    if flattened:
        out.append(
            {
                "key": "status_flattening_group",
                "severity": "low",
                "category": "claims_status_mapping",
                "location": "claims.tsv (integrated ledger status column)",
                "observation": (
                    f"{len(flattened)} lane rows with qualified statuses "
                    "(proved_conditional_*, proved_with_cited_*, proved_and_open_status, "
                    "proved_region_level) are flattened to plain 'proved' by "
                    "tools/build_claims.canonical_status, while bare 'conditional' rows "
                    "become 'conjectural': " + "; ".join(flattened)
                ),
            }
        )
    return out


# --------------------------------------------------------------------------
# 8. manifest integrity / schema audits
# --------------------------------------------------------------------------

HASH_GROUP_KEYS = (
    "source_sha256",
    "owned_source_sha256",
    "read_only_provenance_sha256",
    "audited_target_sha256",
    "cited_text_sha256",
    "primary_source_quote_sha256",
)


def manifest_integrity_audit() -> dict:
    lanes = round18_lane_dirs()
    results_ok = []
    results_bad = []
    bytes_bad = []
    groups = {
        k: {"entries": 0, "match": 0, "mismatch": [], "non_path_keyed": 0}
        for k in HASH_GROUP_KEYS
    }
    schema = []
    claim_count_mismatch = []
    missing_manifest = []
    missing_results = []
    for lane in lanes:
        base = f"experiments/{lane}"
        mrel = f"{base}/manifest.json"
        if not (ROOT / mrel).exists():
            missing_manifest.append(lane)
            continue
        m = load_json(mrel)
        rrel = m.get("results_file", "data/results.json")
        cand = [f"{base}/{rrel}", rrel]
        found = next((c for c in cand if (ROOT / c).exists()), None)
        if found is None:
            missing_results.append([lane, rrel])
        else:
            digest = sha256_file(found)
            if m.get("results_sha256") == digest:
                results_ok.append(lane)
            else:
                results_bad.append(lane)
            size = (ROOT / found).stat().st_size
            if m.get("results_bytes") not in (None, size):
                bytes_bad.append([lane, m.get("results_bytes"), size])
        rows = load_tsv(f"{base}/claims.tsv")
        if m.get("claim_count") != len(rows):
            claim_count_mismatch.append([lane, m.get("claim_count"), len(rows)])
        for key in HASH_GROUP_KEYS:
            g = m.get(key)
            if not isinstance(g, dict):
                continue
            for name, want in g.items():
                want = want["sha256"] if isinstance(want, dict) else want
                grp = groups[key]
                # A lane's own result/manifest hashes recorded as audit targets in
                # another manifest are self-referential for this recomputation.
                # Exclude those target-pin entries so the reconciliation audit is
                # byte-idempotent when it writes new results/manifest bytes.
                if (lane != "round18_reconciliation_audit" and
                        isinstance(name, str) and
                        name.startswith("experiments/round18_reconciliation_audit/")):
                    grp.setdefault("self_referential_excluded", 0)
                    grp["self_referential_excluded"] += 1
                    continue
                grp["entries"] += 1
                if not isinstance(want, str):
                    # list/empty quote-hash collections are not file paths
                    grp["non_path_keyed"] += 1
                    continue
                cands = [f"{base}/{name}", f"{base}/data/{name}", name]
                path = next((c for c in cands if (ROOT / c).exists()), None)
                if path is None:
                    grp["non_path_keyed"] += 1
                    continue
                if sha256_file(path) == want:
                    grp["match"] += 1
                else:
                    grp["mismatch"].append(f"{lane}:{name}")
        schema.append(
            {
                "lane": lane,
                "has_check_count": "check_count" in m,
                "has_failed_checks": "failed_checks" in m,
                "results_file_repo_relative": str(m.get("results_file", "")).startswith(
                    "experiments/"
                ),
                "hash_groups": sorted(k for k in HASH_GROUP_KEYS if k in m),
            }
        )
    essential_ok = all(
        groups[k]["mismatch"] == []
        for k in ("source_sha256", "read_only_provenance_sha256")
    )
    return {
        "lane_count": len(lanes),
        "results_sha256_match": len(results_ok),
        "results_sha256_mismatch": results_bad,
        "results_bytes_mismatch": bytes_bad,
        "missing_manifest": missing_manifest,
        "missing_results_file": missing_results,
        "hash_groups": groups,
        "claim_count_mismatch": claim_count_mismatch,
        "schema": schema,
        "lanes_without_check_count": [
            s["lane"] for s in schema if not s["has_check_count"]
        ],
        "lanes_with_repo_relative_results_file": [
            s["lane"] for s in schema if s["results_file_repo_relative"]
        ],
        "ok": (
            not results_bad
            and not bytes_bad
            and not missing_manifest
            and not missing_results
            and not claim_count_mismatch
            and essential_ok
        ),
    }


def tools_registration_audit() -> dict:
    repro = read_text("tools/reproduce.sh")
    verify = read_text("tools/verify_manifests.py")
    lanes = round18_lane_dirs(include_self=True)
    prefix = lane_prefix_map()
    ledgers = ledger_ledgers_list()
    rows = []
    for lane in lanes:
        rel = f"experiments/{lane}/claims.tsv"
        rows.append(
            {
                "lane": lane,
                "in_id_prefix_map": rel in prefix,
                "in_ledgers": rel in ledgers,
                "in_reproduce_sh": f"experiments.{lane}.run_all" in repro,
                "has_test_file": (ROOT / f"tests/test_{lane}.py").exists(),
                "verify_manifests_globbed": "experiments/round18_*/manifest.json" in verify,
            }
        )
    unregistered = [
        r["lane"]
        for r in rows
        if r["lane"] != LANE
        and not (
            r["in_id_prefix_map"]
            and r["in_ledgers"]
            and r["in_reproduce_sh"]
            and r["has_test_file"]
        )
    ]
    audit_row = next((r for r in rows if r["lane"] == LANE), None)
    return {
        "lanes": rows,
        "unregistered_other_lanes": unregistered,
        "audit_lane_row": audit_row,
        "ok": not unregistered,
    }


# --------------------------------------------------------------------------
# 9. snapshot counts vs documents
# --------------------------------------------------------------------------

SNAPSHOT_TOKENS = {
    "lanes": [r"\b27 lanes\b", r"\b27 round18", r"\b27 Round-18", r"\b27 R18"],
    "claims_total": [r"4,397 claims", r"4397 claims", r"4,397 total"],
    "r18_claims": [r"\b387 Round-18\b", r"\b387 R18\b"],
    "tests": [r"3,491 tests", r"\b3,491\b"],
    "test_files": [r"282 (?:test )?files"],
    "r18_hashes": [r"174 (?:Round-18|R18) hashes", r"174 R18"],
}


def snapshot_counts() -> dict:
    lanes = round18_lane_dirs()
    root_rows = load_tsv("claims.tsv")
    r18 = [r for r in root_rows if r["round"] == "18"]
    vector: dict[str, int] = {}
    for r in r18:
        vector[r["status"]] = vector.get(r["status"], 0) + 1
    test_files = sorted(p.name for p in (ROOT / "tests").glob("test_*.py"))
    r18_test_files = [t for t in test_files if t.startswith("test_round18_")]
    static_defs = 0
    r18_defs = 0
    for name in test_files:
        txt = (ROOT / "tests" / name).read_text(encoding="utf-8")
        n = len(re.findall(r"^def test_", txt, re.M))
        static_defs += n
        if name.startswith("test_round18_"):
            r18_defs += n
    integ = manifest_integrity_audit()
    hash_entries = {k: v["entries"] for k, v in integ["hash_groups"].items()}
    return {
        "lanes": len(lanes),
        "claims_total": len(root_rows),
        "r18_claims": len(r18),
        "r18_status_vector": dict(sorted(vector.items())),
        "test_files": len(test_files),
        "round18_test_files": len(r18_test_files),
        "static_test_functions": static_defs,
        "round18_static_test_functions": r18_defs,
        "r18_manifests": integ["lane_count"],
        "results_sha256_entries": integ["results_sha256_match"],
        "hash_entries": hash_entries,
        "hash_entries_group_total": sum(hash_entries.values()),
        "hash_entries_total": sum(hash_entries.values())
        + integ["results_sha256_match"],
        "documented_snapshot": {
            "lanes": 27,
            "claims_total": 4397,
            "r18_claims": 387,
            "r18_status_vector": {
                "proved": 255,
                "conjectural": 22,
                "independently reproduced": 98,
                "refuted": 12,
            },
            "test_files": 282,
            "tests": 3491,
            "r18_hashes": 174,
            "r18_manifests": 27,
        },
    }


# --------------------------------------------------------------------------
# 10. document scans
# --------------------------------------------------------------------------

def doc_lines(doc: str) -> list[str]:
    return read_text(doc).splitlines()


def find_line(doc: str, pattern: str, flags: int = 0) -> int | None:
    for i, line in enumerate(doc_lines(doc), 1):
        if re.search(pattern, line, flags):
            return i
    return None


NONEXISTENT_LANE_TOKENS = (
    "heterodox5",
    "source_novelty2",
    "coherent_frontier2",
    "spectral_moment3",
    "ca_process2",
    "mm_frontier2",
)


def doc_stale_scan() -> dict:
    """Scan the eight Round-18 documents for stale assertions.

    The scan is recomputed at run time, so the register stays accurate if the
    documents are repaired.
    """
    findings: list[dict] = []
    lanes = round18_lane_dirs()
    counts = snapshot_counts()

    # (a) stale snapshot-count tokens
    for key, patterns in SNAPSHOT_TOKENS.items():
        hits = []
        for doc in DOCS:
            for i, line in enumerate(doc_lines(doc), 1):
                if any(re.search(p, line, re.I) for p in patterns):
                    hits.append(f"{doc}:{i}")
        if hits:
            findings.append(
                {
                    "key": f"stale_snapshot_token_{key}",
                    "severity": (
                        "medium"
                        if key in ("lanes", "claims_total", "r18_claims")
                        else "low"
                    ),
                    "category": "stale_snapshot_counts",
                    "location": ", ".join(hits),
                    "observation": (
                        f"stale snapshot token for {key} retained in {len(hits)} "
                        "document location(s); committed tree counts: "
                        f"lanes={counts['lanes']}, claims={counts['claims_total']}, "
                        f"r18_claims={counts['r18_claims']}, "
                        f"test_files={counts['test_files']}, "
                        f"static_tests={counts['static_test_functions']}, "
                        f"r18_manifests={counts['r18_manifests']}, "
                        "source_sha256+results_sha256="
                        f"{counts['hash_entries'].get('source_sha256', 0) + counts['results_sha256_entries']}"
                    ),
                }
            )

    # (b) report_round18.md stale coherent-extraction statements
    rep = "report_round18.md"
    line = find_line(rep, r"stays in `\[6,16\]` with target 13")
    if line:
        findings.append(
            {
                "key": "report_stale_trivial_n2_bracket",
                "severity": "medium",
                "category": "stale_mathematical_claim",
                "location": f"{rep}:{line}",
                "observation": (
                    "report states T_trivial^2 stays in [6,16] with target 13 open; "
                    "R18CN6-03/04 prove Q(T_trivial^x2)<=11<13 and "
                    "Q(T_trivial^x3)<=45<46 (current intervals [6,11] and [16,45])"
                ),
            }
        )
    line = find_line(rep, r"T_trivial n>=2 remains open")
    if line:
        findings.append(
            {
                "key": "report_stale_trivial_open_scope",
                "severity": "medium",
                "category": "stale_mathematical_claim",
                "location": f"{rep}:{line}",
                "observation": (
                    "report states T_trivial n>=2 remains open; targets n=2,3 are "
                    "obstructed (13,46 impossible), the open range is n=4..8"
                ),
            }
        )
    line = find_line(rep, r"at n>=2\.$")
    if line:
        findings.append(
            {
                "key": "report_stale_open_frontier_n2",
                "severity": "low",
                "category": "stale_mathematical_claim",
                "location": f"{rep}:{line}",
                "observation": (
                    "report section 3 lists Q(T_trivial^⊗n) open at n>=2; the open "
                    "range is n>=4 (n=2,3 obstructed)"
                ),
            }
        )
    # (c) manuscript header integration pointer
    ms = "manuscript_round18.md"
    line = find_line(ms, r"final integration state at")
    if line:
        findings.append(
            {
                "key": "manuscript_stale_integration_pointer",
                "severity": "low",
                "category": "stale_pointer",
                "location": f"{ms}:{line}",
                "observation": (
                    "manuscript header pins the final integration state at d34c40d; "
                    f"the current base is {BASE_COMMIT} with later lanes integrated"
                ),
            }
        )

    # (d) references to non-existent wave-7 lanes
    for i, line_text in enumerate(doc_lines(ms), 1):
        if any(tok in line_text for tok in NONEXISTENT_LANE_TOKENS):
            findings.append(
                {
                    "key": "manuscript_nonexistent_lane_ref",
                    "severity": "medium",
                    "category": "broken_reference",
                    "location": f"{ms}:{i}",
                    "observation": (
                        "manuscript section 7 refers to wave-7 lanes "
                        f"{list(NONEXISTENT_LANE_TOKENS)} that do not exist under "
                        "experiments/"
                    ),
                }
            )
            break

    # (e) STATUS header goal id / update pointer
    head_txt = " ".join(doc_lines("STATUS.md")[:5])
    if "mxz7xg16-lt6i14" in head_txt:
        findings.append(
            {
                "key": "status_stale_goal_header",
                "severity": "low",
                "category": "stale_pointer",
                "location": "STATUS.md:1",
                "observation": (
                    "STATUS header names active goal mxz7xg16-lt6i14 (Round-15) and "
                    "'Updated: Round-15' although the active goal is my0rmxio-n1hkoc"
                ),
            }
        )

    # (f) GOAL_SPEC G14 wave2_audit claim count
    gs = "GOAL_SPEC.md"
    m = re.search(r"`round18_wave2_audit` \((\d+)\)", read_text(gs))
    if m:
        stated = int(m.group(1))
        actual = len(load_tsv("experiments/round18_wave2_audit/claims.tsv"))
        if stated != actual:
            line = find_line(gs, r"`round18_wave2_audit` \(%d\)" % stated)
            findings.append(
                {
                    "key": "goalspec_wave2_claim_count",
                    "severity": "low",
                    "category": "wrong_count",
                    "location": f"{gs}:{line}",
                    "observation": (
                        f"GOAL_SPEC G14 lists round18_wave2_audit with {stated} "
                        f"claims; lane claims.tsv/manifest/root ledger have {actual}"
                    ),
                }
            )

    # (g) bare numeric lane claim ids
    bare = []
    for lane in lanes:
        rows = load_tsv(f"experiments/{lane}/claims.tsv")
        if rows and not rows[0]["id"].startswith("R18"):
            bare.append(lane)
    if bare:
        findings.append(
            {
                "key": "bare_numeric_claim_ids",
                "severity": "informational",
                "category": "id_convention",
                "location": ", ".join(f"experiments/{l}/claims.tsv" for l in bare),
                "observation": (
                    f"{len(bare)} lanes use bare numeric claim ids (01, 02, ...); "
                    "tools/build_claims.py re-prefixes them so the integrated ledger "
                    "is unambiguous, but the lane files are not self-prefixed"
                ),
            }
        )

    # (h) README Round-18 truncated target list
    readme = read_text("README.md")
    if "targets 4/13/46/163/582" in readme:
        findings.append(
            {
                "key": "readme_target_list_truncated",
                "severity": "low",
                "category": "stale_mathematical_claim",
                "location": "README.md:96",
                "observation": (
                    "README lists coherent targets 4/13/46/163/582 only; the "
                    "certified table is 4,13,46,163,582,2076,7415,26483"
                ),
            }
        )

    # (i) residual manifest / notes mismatches (reported globally, located per lane)
    for lane in lanes:
        base = f"experiments/{lane}"
        obs = []
        notes = f"{base}/notes.md"
        if (ROOT / notes).exists():
            txt = read_text(notes)
            if lane == "round18_ca_bridge" and "P_102 = I + S^{-1}" in txt:
                line = find_line(notes, r"P_102 = I \+ S\^\{-1\}")
                obs.append(
                    (
                        "ca_bridge_notes_p102_label",
                        f"{notes}:{line}",
                        "notes section 7.2 states P_102 = I + S^-1; under the lane's "
                        "declared ring convention (bit k = coeff of S^k, "
                        "(P_p x)_i = sum_k p_k x_{i+k}) 1 + S^-1 is ECA rule 60 "
                        "(l xor c) and rule 102 is 1 + S (c xor h); claims "
                        "R18CAB-07 and manuscript section 6.3 already use P_60",
                    )
                )
        res_rel = f"{base}/data/results.json"
        if (ROOT / res_rel).exists():
            res = load_json(res_rel)
            if lane == "round18_ca_bridge":
                blob = json.dumps(res)
                if "mask_P102_power" in blob or "rho_and_D1_102" in blob:
                    obs.append(
                        (
                            "ca_bridge_results_stale_field_names",
                            res_rel,
                            "results.json still names the frame-depth fields "
                            "mask_P102_power / rho_and_D1_102 while the underlying "
                            "polynomial is 1 + S^-1 (rule 60)",
                        )
                    )
            if lane == "round18_manuscript_audit":
                summary = res.get("summary") or {}
                if summary.get("failed_checks"):
                    obs.append(
                        (
                            "manuscript_audit_failed_checks",
                            res_rel,
                            "committed results.json records all_checks_passed=false "
                            f"with failed_checks={summary.get('failed_checks')} while "
                            "manuscript Appendix B.5 reports 17/17 checks",
                        )
                    )
        for key, loc, observation in obs:
            findings.append(
                {
                    "key": key,
                    "severity": "low",
                    "category": "residual_lane_artifact",
                    "location": loc,
                    "observation": observation,
                }
            )

    return {"findings": findings, "ok": True}


def doc_lane_coverage() -> dict:
    lanes = round18_lane_dirs()
    coverage = {}
    for doc in DOCS:
        txt = read_text(doc)
        missing = [
            lane
            for lane in lanes
            if lane not in txt and lane.replace("round18_", "") not in txt
        ]
        coverage[doc] = {
            "lanes_mentioned": len(lanes) - len(missing),
            "of": len(lanes),
            "missing_count": len(missing),
            "missing": missing,
        }
    ms = read_text("manuscript_round18.md")
    appendix_a = ms[ms.index("## Appendix A"): ms.index("## Appendix B")]
    mentioned = {
        lane for lane in lanes if lane in appendix_a or lane.replace("round18_", "") in appendix_a
    }
    for n in ("wave1", "wave2", "wave3"):
        if f"round18_{n}" in appendix_a:
            mentioned.add(f"round18_{n}_audit")
    coverage["manuscript_round18.md#AppendixA"] = {
        "lanes_mentioned": len(mentioned),
        "of": len(lanes),
        "missing_count": len(lanes) - len(mentioned),
        "missing": sorted(set(lanes) - mentioned),
    }
    return coverage


def doc_topic_coverage() -> dict:
    topics = {
        "crossing_cut_sylvester_theorem": ["crossing-cut", "2r^2"],
        "slice_determinant_GL_invariant": ["R18AR-06", "R18AR-08", "determinant factor"],
        "one_uniform_rigidity_refuted": ["R18AR-04"],
        "Q_M5_window": ["Q(M_5)"],
        "s_window_inverse_theorem": ["s-window"],
        "layout_invariant_costs": ["layout-invariant", "layout-minimized"],
        "group_algebra_asymptotics": ["Q~(A_{G", "R~(A_{G"],
        "fourier_4n_minus_2_bound": ["4^n-2"],
        "moment_asymptotic_hierarchy": ["moment_asymptotic", "R18MAS"],
        "coherent_n6_crossing": ["coherent_n6", "R18CN6"],
        "mm_rank_sandwich": ["mm_rank_sandwich", "R18MMR"],
        "ca_analytic": ["ca_analytic", "R18CAA"],
    }
    out = {}
    for topic, tokens in topics.items():
        per_doc = {doc: any(tok in read_text(doc) for tok in tokens) for doc in DOCS}
        out[topic] = {
            "docs": per_doc,
            "mentioned_in": [d for d, ok in per_doc.items() if ok],
            "missing_from": [d for d, ok in per_doc.items() if not ok],
        }
    return out


def doc_topic_findings() -> list[dict]:
    out = []
    for topic, info in doc_topic_coverage().items():
        if info["missing_from"]:
            out.append(
                {
                    "key": f"topic_omission_{topic}",
                    "severity": "low" if len(info["missing_from"]) <= 6 else "medium",
                    "category": "documentation_omission",
                    "location": ", ".join(info["missing_from"]),
                    "observation": (
                        f"wave-4..7 result topic {topic} is documented only in "
                        f"{info['mentioned_in'] or ['<none>']}"
                    ),
                }
            )
    return out


def doc_lane_coverage_findings() -> list[dict]:
    out = []
    for doc, info in doc_lane_coverage().items():
        if info["missing_count"]:
            out.append(
                {
                    "key": f"lane_coverage_{doc}",
                    "severity": "medium" if info["missing_count"] > 10 else "low",
                    "category": "documentation_omission",
                    "location": doc,
                    "observation": (
                        f"{doc} names {info['lanes_mentioned']}/{info['of']} Round-18 "
                        f"lanes; {info['missing_count']} lanes are not mentioned"
                    ),
                }
            )
    return out


# --------------------------------------------------------------------------
# 11. manuscript structure / bibliography / audit ledger consistency
# --------------------------------------------------------------------------

def manuscript_structure_audit() -> dict:
    ms = read_text("manuscript_round18.md")
    statements = re.findall(r"\*\*(Theorem|Lemma|Corollary) ([0-9]+\.[0-9]+)", ms)
    qed_count = len(re.findall(r"QED", ms))
    refs_block = ms[ms.index("## References"): ms.index("## Appendix A")]
    entries = re.findall(r"^(\d+)\. ", refs_block, re.M)
    dois = re.findall(r"`(10\.[^`]+)`", refs_block)
    arxiv = re.findall(
        r"arXiv:((?:[0-9]{4}\.[0-9]{4,5}|[a-z-]+/[0-9]{7})(?:v[0-9]+)?)", refs_block
    )
    placeholders = re.findall(r"xxxxx|TODO|FIXME|PLACEHOLDER", refs_block)
    bad_doi = [d for d in dois if not re.match(r"^10\.\d{4,9}/\S+$", d)]
    bad_arxiv = [
        a
        for a in arxiv
        if not re.match(r"^(?:[0-9]{4}\.[0-9]{4,5}|[a-z-]+/[0-9]{7})(v[0-9]+)?$", a)
    ]
    dup_doi = sorted({d for d in dois if dois.count(d) > 1})
    ref25_christandl = bool(
        re.search(r"25\. M\. van den Berg, M\. Christandl", refs_block)
    )
    body = ms[: ms.index("## References")]
    clusters = {
        "CLVW20": ("CLVW20", "Christandl, A. Lucia, P. Vrana", body, refs_block),
        "KMZ20": ("KMZ20", "Kopparty", body, refs_block),
        "KSS": ("KSS", "Kleinberg", body, refs_block),
        "Landsberg": ("Landsberg", "Landsberg", body, refs_block),
        "Strassen": ("Strassen", "Strassen", body, refs_block),
        "Vrana-Zuiddam": ("Vrana", "Vrana, J. Zuiddam", body, refs_block),
    }
    cluster_map = {}
    for name, (used, needle, b, r) in clusters.items():
        cluster_map[name] = {
            "used_in_body": used in b,
            "resolved_in_references": needle in r,
        }
    unresolved = [
        k
        for k, v in cluster_map.items()
        if v["used_in_body"] and not v["resolved_in_references"]
    ]
    return {
        "statement_count": len(statements),
        "statements": [f"{a} {b}" for a, b in statements],
        "qed_count": qed_count,
        "bibliography_entries": len(entries),
        "doi_count": len(dois),
        "arxiv_count": len(arxiv),
        "malformed_doi": bad_doi,
        "malformed_arxiv": bad_arxiv,
        "duplicate_doi": dup_doi,
        "placeholder_tokens": placeholders,
        "ref25_christandl_attribution_present": ref25_christandl,
        "citation_cluster_map": cluster_map,
        "unresolved_clusters": unresolved,
        "ok": (
            not bad_doi
            and not bad_arxiv
            and not dup_doi
            and not placeholders
            and not unresolved
            and len(entries) >= 25
        ),
    }


def audit_ledger_consistency() -> dict:
    """Compare the report section 2 and manuscript Appendix B.5 audit ledgers
    with the committed lane manifests and results."""
    report = read_text("report_round18.md")
    table_lines = [l for l in report.splitlines() if l.strip().startswith("| `round18_")]
    rows = []
    for l in table_lines:
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        rows.append(
            {
                "lane": cells[0].strip("`"),
                "checks": cells[1],
                "target": cells[2],
                "verdict": cells[3],
            }
        )
    issues = []
    for row in rows:
        lane = row["lane"]
        mrel = f"experiments/{lane}/manifest.json"
        rrel = f"experiments/{lane}/data/results.json"
        if not (ROOT / mrel).exists():
            issues.append(
                {
                    "key": f"report_row_missing_lane_{lane}",
                    "lane": lane,
                    "problem": "lane missing",
                }
            )
            continue
        m = load_json(mrel)
        stated_checks = row["checks"].split("/")[0]
        if m.get("check_count") is not None and str(m["check_count"]) != stated_checks:
            issues.append(
                {
                    "key": f"report_check_count_{lane}",
                    "lane": lane,
                    "problem": (
                        f"report check count {stated_checks} != manifest {m['check_count']}"
                    ),
                }
            )
        vc = None
        if (ROOT / rrel).exists():
            res = load_json(rrel)
            vc = res.get("verdict_counts")
            if not isinstance(vc, dict):
                leg = res.get("verdict_ledger")
                if isinstance(leg, dict) and isinstance(leg.get("counts"), dict):
                    vc = leg["counts"]
        if isinstance(vc, dict) and vc:
            norm = {
                "confirmed": vc.get("confirmed", 0),
                "qualified": vc.get("qualified", 0)
                + vc.get("confirmed_with_qualification", 0),
                "refuted": vc.get("refuted", 0),
                "open": vc.get("open", 0),
                "reframed": vc.get("confirmed_with_reframing", 0),
                "counterexample": vc.get("confirmed_with_counterexample", 0),
            }
            for label, count in norm.items():
                pat = rf"(\d+)\s+(?:[a-z]+\s+){{0,2}}{label}"
                m2 = re.search(pat, row["verdict"])
                if m2 and int(m2.group(1)) != count:
                    issues.append(
                        {
                            "key": f"report_verdict_{lane}_{label}",
                            "lane": lane,
                            "problem": (
                                f"report states {m2.group(1)} {label}; lane verdict "
                                f"counts give {count} (raw: {vc})"
                            ),
                        }
                    )
    audited_in_report = {r["lane"] for r in rows}
    audit_lanes = [
        lane
        for lane in round18_lane_dirs()
        if lane.endswith("_audit") or lane.startswith("round18_heterodox")
    ]
    missing_from_report = sorted(set(audit_lanes) - audited_in_report)

    ms = read_text("manuscript_round18.md")
    b5 = ms[ms.index("### B.5"):]
    b5_issues = []
    for l in b5.splitlines():
        if not l.strip().startswith("| `round18_"):
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        lane = cells[0].strip("`")
        stated = cells[1]
        rrel = f"experiments/{lane}/data/results.json"
        if not (ROOT / rrel).exists():
            continue
        res = load_json(rrel)
        summary = res.get("summary") or {}
        if summary.get("failed_checks"):
            b5_issues.append(
                {
                    "key": f"appendix_b5_{lane}",
                    "lane": lane,
                    "problem": (
                        f"Appendix B.5 reports {stated} checks but committed "
                        "results.json has all_checks_passed=false with "
                        f"failed_checks={summary['failed_checks']}"
                    ),
                }
            )
    return {
        "report_rows": rows,
        "report_row_lanes": sorted(audited_in_report),
        "audit_lanes_missing_from_report": missing_from_report,
        "issues": issues,
        "appendix_b5_issues": b5_issues,
        "ok": True,
    }


def all_results_flag_audit() -> dict:
    flags = []
    for lane in round18_lane_dirs():
        rrel = f"experiments/{lane}/data/results.json"
        if not (ROOT / rrel).exists():
            continue
        res = load_json(rrel)
        summary = res.get("summary")
        if isinstance(summary, dict) and (
            summary.get("all_checks_passed") is False or summary.get("failed_checks")
        ):
            flags.append(
                {
                    "lane": lane,
                    "failed_checks": summary.get("failed_checks", []),
                    "check_count": summary.get("check_count"),
                }
            )
    return {"lanes_with_failed_checks": flags, "ok": True}


# --------------------------------------------------------------------------
# 12. cross-round superseded claim scan
# --------------------------------------------------------------------------

SUPERSEDED_PATTERNS = (
    (
        r"\[sqrt\(6\),4\]",
        "Q~ bracket [sqrt(6),4] (committed sharpening chain [sqrt(5),4] -> [sqrt(6),4] "
        "-> [9/2^{4/3},4], R17TCSF-06)",
    ),
    (
        r"\[sqrt\(5\),4\]",
        "Q~ bracket [sqrt(5),4] (committed sharpening chain -> [sqrt(6),4] -> "
        "[9/2^{4/3},4]; Q~(K_4)=4 exact, R17K4-07)",
    ),
    (
        r"Q\(T_pauli\) in \[2,3\]",
        "Q(T_pauli) in [2,3] superseded by the exact Q(T_pauli)=2 (R18Q2P/R18Q2AUD)",
    ),
    (
        r"single-copy Q in \{2,3\}",
        "single-copy Q in {2,3} superseded by the exact Q(T_pauli)=2 (R18Q2P)",
    ),
)

MARKER_RE = re.compile(
    r"supersed|sharpened|sharpens|outdated|historical|improv|strictly|post-audit|refuted|later",
    re.I,
)
SUCCESSOR_RE = re.compile(r"729/16|9/2\^\{4/3\}|2\^\{2 ?H_2\(1/3\)\}|2\^\{2H_2\(1/3\)\}")


def superseded_claim_scan() -> dict:
    rows = load_tsv("claims.tsv")
    hits = []
    for r in rows:
        for pat, note in SUPERSEDED_PATTERNS:
            if not re.search(pat, r["claim"]):
                continue
            if MARKER_RE.search(r["claim"]) or SUCCESSOR_RE.search(r["claim"]):
                continue
            if r["status"] not in ("proved", "independently reproduced"):
                continue
            hits.append(
                {
                    "key": f"superseded_claim_{r['id']}",
                    "severity": "informational",
                    "category": "superseded_claim_without_marker",
                    "location": f"claims.tsv ({r['id']}, owner {r['owner']})",
                    "observation": (
                        f"status={r['status']} retains a superseded bound "
                        f"({note}) with no supersession marker inside the claim row"
                    ),
                }
            )
            break
    return {"findings": hits, "ok": True}


# --------------------------------------------------------------------------
# 13. arithmetic hygiene (AST scan of owned modules)
# --------------------------------------------------------------------------

BANNED_MODULES = {
    "numpy",
    "scipy",
    "sympy",
    "random",
    "time",
    "datetime",
    "mpmath",
    "torch",
    "decimal",
}


def arithmetic_hygiene() -> dict:
    lane_dir = ROOT / "experiments" / LANE
    owned = sorted(list(lane_dir.glob("*.py")) + [ROOT / "tests" / f"test_{LANE}.py"])
    problems = []
    floats = []
    for path in owned:
        if not path.exists():
            continue
        src = path.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = alias.name.split(".")[0]
                    if root in BANNED_MODULES:
                        problems.append(f"{path.name}: import {alias.name}")
                    if root == "experiments" and path.name != "__init__.py":
                        problems.append(f"{path.name}: sibling import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = (node.module or "").split(".")[0]
                if mod in BANNED_MODULES:
                    problems.append(f"{path.name}: from {node.module}")
            elif isinstance(node, ast.Constant) and isinstance(node.value, float):
                floats.append(f"{path.name}:{node.lineno}")
    return {
        "owned_modules": [p.name for p in owned if p.exists()],
        "banned_imports": problems,
        "float_literals": floats,
        "ok": not problems and not floats,
    }
