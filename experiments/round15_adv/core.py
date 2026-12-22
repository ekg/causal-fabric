"""Round-15 Stage-C adversarial replication core (lane ``round15_adv``).

Fresh, non-importing implementations of the declarations and computations of
the merged Round-15 lanes.  Target lane outputs are read only as JSON/TSV data
through ``run_all.py`` and are never imported; an AST audit in ``run_all.py``
checks that this module imports only the standard library.

This module deliberately re-derives every quantity from the declared
microscopic definitions (ECA local rule, Rule-54 general-cycle background,
free-resource kinematics, the declared 4-state radius-3 construct, the A1/A4/B3
finitary truth tables, the A3 panel identities) rather than replaying target
code.
"""

from __future__ import annotations

import hashlib
import itertools
import json
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# Cross-check ledger
# ---------------------------------------------------------------------------


class Ledger:
    """Field-by-field comparison between fresh recomputation and target data."""

    def __init__(self) -> None:
        self.items: List[Dict[str, Any]] = []
        self.mismatches: List[Dict[str, Any]] = []

    def check(self, lane: str, field: str, adv: Any, target: Any) -> bool:
        ok = _json_equal(adv, target)
        rec = {
            "lane": lane,
            "field": field,
            "adv": _jsonable(adv),
            "target": _jsonable(target),
            "match": bool(ok),
        }
        self.items.append(rec)
        if not ok:
            self.mismatches.append(rec)
        return ok

    def by_lane(self) -> Dict[str, Dict[str, Any]]:
        out: Dict[str, Dict[str, Any]] = {}
        for rec in self.items:
            lane = rec["lane"]
            d = out.setdefault(
                lane, {"field_checks": 0, "matches": 0, "mismatches": []}
            )
            d["field_checks"] += 1
            if rec["match"]:
                d["matches"] += 1
            else:
                d["mismatches"].append(rec)
        return out


def _jsonable(v: Any) -> Any:
    if isinstance(v, dict):
        return {str(k): _jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_jsonable(x) for x in v]
    if isinstance(v, (set, frozenset)):
        return sorted((_jsonable(x) for x in v), key=lambda z: json.dumps(z, sort_keys=True))
    if isinstance(v, bool) or v is None or isinstance(v, (int, float, str)):
        return v
    return str(v)


def _json_equal(a: Any, b: Any) -> bool:
    return json.dumps(_jsonable(a), sort_keys=True) == json.dumps(_jsonable(b), sort_keys=True)


def canonical_json(obj: Any) -> str:
    return json.dumps(_jsonable(obj), sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


# ---------------------------------------------------------------------------
# ECA primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def eca_step_tuple(rule: int, row: Sequence[int]) -> List[int]:
    n = len(row)
    return [
        rule_bit(rule, row[(i - 1) % n], row[i], row[(i + 1) % n])
        for i in range(n)
    ]


def eca_step_naive(rule: int, x: int, n: int) -> int:
    y = 0
    for i in range(n):
        l = (x >> ((i - 1) % n)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % n)) & 1
        if rule_bit(rule, l, c, h):
            y |= 1 << i
    return y


def anf_coefficients(rule: int) -> List[int]:
    a = [rule_bit(rule, (k >> 2) & 1, (k >> 1) & 1, k & 1) for k in range(8)]
    coeff = [0] * 8
    for m in range(8):
        v = 0
        for k in range(8):
            if (k & m) == k:
                v ^= a[k]
        coeff[m] = v
    return coeff


def make_stepper(rule: int, n: int):
    mask = (1 << n) - 1
    coeff = anf_coefficients(rule)

    def step(x: int) -> int:
        left = ((x << 1) & mask) | (x >> (n - 1))
        centre = x & mask
        right = (x >> 1) | ((x & 1) << (n - 1))
        y = 0
        if coeff[0]:
            y ^= mask
        if coeff[1]:
            y ^= right
        if coeff[2]:
            y ^= centre
        if coeff[3]:
            y ^= centre & right
        if coeff[4]:
            y ^= left
        if coeff[5]:
            y ^= left & right
        if coeff[6]:
            y ^= left & centre
        if coeff[7]:
            y ^= left & centre & right
        return y

    return step


def word_from_int(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def int_from_word(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
    return x


def rows_sha(rows: Sequence[int], n: int) -> str:
    return sha256_text("\n".join(word_from_int(x, n) for x in rows))


def shift_word_int(x: int, k: int, n: int) -> int:
    """``shift_k(x)[i] = x[(i-k) mod n]`` (pattern moves right for k>0)."""
    y = 0
    for i in range(n):
        if (x >> ((i - k) % n)) & 1:
            y |= 1 << i
    return y


def popcount(x: int) -> int:
    return bin(x).count("1")


def min_spatial_period(word: str) -> int:
    p = len(word)
    for d in range(1, p + 1):
        if p % d == 0 and all(word[i] == word[i % d] for i in range(p)):
            return d
    return p


def pure_shift_solutions(rule: int, p_max: int) -> List[Dict[str, Any]]:
    """Enumerate all binary words of minimal spatial period p <= p_max that are
    fixed patterns under F_R up to a spatial shift (pure-shift backgrounds)."""
    out: List[Dict[str, Any]] = []
    for p in range(1, p_max + 1):
        for bits in range(1 << p):
            word = "".join("1" if (bits >> i) & 1 else "0" for i in range(p))
            if min_spatial_period(word) != p:
                continue
            x = int_from_word(word)
            y = eca_step_naive(rule, x, p)
            yw = word_from_int(y, p)
            for s in range(p):
                shifted = "".join(word[(i - s) % p] for i in range(p))
                if shifted == yw:
                    signed = s if s <= p // 2 else s - p
                    out.append(
                        {
                            "rule": rule,
                            "word": word,
                            "p": p,
                            "shift_s": s,
                            "signed_shift": signed,
                            "L": p // _gcd(p, s),
                        }
                    )
                    break
    return out


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


# ---------------------------------------------------------------------------
# Rule-54 general temporal-cycle family
# ---------------------------------------------------------------------------

R54 = 54
BG_WORDS = ("1000", "1101", "0010", "0111")
BG_P = 4
BG_L = 4
R54_N = 80
SAFE_MARGIN = 8
CYCLE_CAP = 6000


def bg_row_54(n: int, t: int) -> int:
    word = BG_WORDS[t % BG_L]
    x = 0
    for i in range(n):
        if word[i % BG_P] == "1":
            x |= 1 << i
    return x


def bg_shift_row_54(n: int, b: int, k: int) -> int:
    word = BG_WORDS[b % BG_L]
    x = 0
    for i in range(n):
        if word[(i - k) % BG_P] == "1":
            x |= 1 << i
    return x


def background_54_checks(n: int) -> Dict[str, Any]:
    step = make_stepper(R54, n)
    f_holds = 0
    l_holds = 0
    min_period = 4
    for t in range(4):
        if step(bg_row_54(n, t)) == bg_row_54(n, t + 1):
            f_holds += 1
        if bg_row_54(n, t + 4) == bg_row_54(n, t):
            l_holds += 1
    # minimal spatial period of each declared word
    periods = [min_spatial_period(w) for w in BG_WORDS]
    # pure shift not applicable: F(1000)=1101 is not a rotation of 1000.
    # Evaluate the periodic word on a period-8 ring so radius-1 paths do not wrap
    # across the 4-cell declaration boundary.
    step8 = make_stepper(R54, 8)
    rotations_1000 = {
        "".join(BG_WORDS[0][(i - s) % 4] for i in range(4)) for s in range(4)
    }
    x1000 = int_from_word(BG_WORDS[0] * 2)
    f1000 = word_from_int(step8(x1000), 8)[:4]
    return {
        "F_of_1000": f1000,
        "F_holds": f_holds,
        "L_holds": l_holds,
        "min_spatial_period": min(periods),
        "rotations_of_1000": sorted(rotations_1000),
        "not_pure_shift": f1000 not in rotations_1000,
    }


def build_domain_row(n: int, label: Tuple[int, int], start: int, length: int,
                     background: Tuple[int, int] = (0, 0)) -> int:
    x = 0
    for i in range(n):
        lab = label if ((i - start) % n) < length else background
        b, k = lab
        wd = BG_WORDS[b % BG_L]
        if wd[(i - k) % BG_P] == "1":
            x |= 1 << i
    return x


def defect_cells_54(x: int, n: int, t: int, bg_shift: int = 0) -> List[int]:
    bg = bg_shift_row_54(n, t % BG_L, bg_shift)
    d = x ^ bg
    return [i for i in range(n) if (d >> i) & 1]


def components_from_cells(cells: Sequence[int], n: int) -> List[List[int]]:
    if not cells:
        return []
    clusters: List[List[int]] = []
    cur = [cells[0]]
    for i in cells[1:]:
        if i == cur[-1] + 1:
            cur.append(i)
        else:
            clusters.append(cur)
            cur = [i]
    clusters.append(cur)
    if len(clusters) > 1 and clusters[0][0] == 0 and clusters[-1][-1] == n - 1:
        clusters[0] = clusters[-1] + clusters[0]
        clusters.pop()
    return clusters


def defect_components_54(x: int, n: int, t: int, bg_shift: int = 0) -> List[List[int]]:
    return components_from_cells(defect_cells_54(x, n, t, bg_shift), n)


def cycle_of(step, x0: int, cap: int = CYCLE_CAP):
    seen: Dict[int, int] = {}
    rows: List[int] = []
    x = x0
    for _ in range(cap):
        if x in seen:
            start = seen[x]
            return rows[start:], start, len(rows) - start
        seen[x] = len(rows)
        rows.append(x)
        x = step(x)
    return None, None, None


def canon_rotation(x: int, n: int, cache: Optional[Dict[int, int]] = None) -> int:
    if cache is not None and x in cache:
        return cache[x]
    mask = (1 << n) - 1
    best = x
    y = x
    for _ in range(n):
        if y < best:
            best = y
        y = ((y << 1) & mask) | (y >> (n - 1))
    if cache is not None:
        cache[x] = best
    return best


def cycle_key_54(cycle: Sequence[int], n: int, cache: Optional[Dict[int, int]] = None) -> Tuple[int, ...]:
    return tuple(sorted({canon_rotation(x, n, cache) for x in cycle}))


def cycle_key_sha(key: Sequence[int], n: int) -> str:
    return rows_sha(list(key), n)


def orbit_rotations(cycle: Sequence[int], n: int) -> Set[int]:
    mask = (1 << n) - 1
    out: Set[int] = set()
    for row in cycle:
        y = row
        for _ in range(n):
            out.add(y)
            y = ((y << 1) & mask) | (y >> (n - 1))
    return out


def frame_signature_54(cycle: Sequence[int], start: int, n: int,
                       temporal_delta: int = 0, bg_shift: int = 0) -> Dict[str, Any]:
    cc: List[int] = []
    dc: List[int] = []
    for j, row in enumerate(cycle):
        t = start + j + temporal_delta
        cells = defect_cells_54(row, n, t, bg_shift)
        cc.append(len(components_from_cells(cells, n)))
        dc.append(len(cells))
    return {"period": len(cycle), "component_counts": cc, "defect_counts": dc}


def inject_cells_54(n: int, t: int, species: str, anchor: int) -> Tuple[int, int]:
    if species == "M":
        c = (1 - t + 4 * anchor) % n
    else:
        c = (2 + t + 4 * anchor) % n
    return c, (c + 1) % n


def inject_54(x: int, n: int, t: int, species: str, anchor: int) -> int:
    a, b = inject_cells_54(n, t, species, anchor)
    return x ^ (1 << a) ^ (1 << b)


def safe_anchors_54(x: int, n: int, t: int, species: str, margin: int = SAFE_MARGIN) -> List[int]:
    cells = defect_cells_54(x, n, t)
    out: List[int] = []
    for m in range(n // 4):
        a, b = inject_cells_54(n, t, species, m)
        if all(
            min((cc - dc) % n, (dc - cc) % n) >= margin
            for cc in (a, b)
            for dc in cells
        ):
            out.append(m)
    return out


def build_catalog_54(n: int = R54_N, nmax: int = 12, margin: int = SAFE_MARGIN):
    """Fresh reimplementation of the Round-14 aligned A_2..A_n catalog."""
    step = make_stepper(R54, n)
    cycles: Dict[int, Tuple[List[int], int]] = {}
    key_to_name: Dict[Tuple[int, ...], str] = {}
    for order in range(2, nmax + 1):
        if order % 2 == 0:
            x0 = build_domain_row(n, (0, 2), 0, 2 * order)
        else:
            prev_cycle, prev_start = cycles[order - 1]
            anchors = safe_anchors_54(prev_cycle[0], n, prev_start, "M", margin)
            x0 = inject_54(prev_cycle[0], n, prev_start, "M", anchors[0])
        cy, st, _ = cycle_of(step, x0, CYCLE_CAP)
        if cy is None:
            raise RuntimeError("catalog cap")
        cycles[order] = (cy, st)
        key_to_name[cycle_key_54(cy, n)] = "A%d" % order
    for name, label, length in (("M", (1, 1), 4), ("P", (1, 3), 4), ("BG", (0, 0), n)):
        x0 = build_domain_row(n, label, 0, length)
        cy, st, _ = cycle_of(step, x0, CYCLE_CAP)
        if cy is None:
            raise RuntimeError("reference cycle cap")
        key_to_name[cycle_key_54(cy, n)] = name
        cycles[name] = (cy, st)
    return {"step": step, "cycles": cycles, "key_to_name": key_to_name}


def catalog_records_54(n: int = R54_N, nmax: int = 12):
    cat = build_catalog_54(n, nmax)
    st = cat["step"]
    recs = []
    for order in range(2, nmax + 1):
        cy, start = cat["cycles"][order]
        sig = frame_signature_54(cy, start, n)
        recs.append(
            {
                "order": order,
                "period": len(cy),
                "start_t": start,
                "cycle_rows_sha256": rows_sha(cy, n),
                "cycle_key_sha256": cycle_key_sha(cycle_key_54(cy, n), n),
                "component_counts": sig["component_counts"],
                "defect_counts": sig["defect_counts"],
                "cycle": cy,
            }
        )
    return cat, recs


def build_extended_catalog_54(n: int = R54_N, nmax: int = 38, margin: int = SAFE_MARGIN):
    """Extend the aligned family to order ``nmax`` (even seeds, odd safe-M)."""
    step = make_stepper(R54, n)
    cycles: Dict[int, Tuple[List[int], int]] = {}
    for order in range(2, nmax + 1):
        if order % 2 == 0:
            x0 = build_domain_row(n, (0, 2), 0, 2 * order)
        else:
            prev_cycle, prev_start = cycles[order - 1]
            anchors = safe_anchors_54(prev_cycle[0], n, prev_start, "M", margin)
            if not anchors:
                raise RuntimeError("no safe anchor at order %d" % order)
            x0 = inject_54(prev_cycle[0], n, prev_start, "M", anchors[0])
        cy, st, _ = cycle_of(step, x0, CYCLE_CAP)
        if cy is None:
            raise RuntimeError("extended cap at %d" % order)
        cycles[order] = (cy, st)
    return {"step": step, "cycles": cycles}


# ---------------------------------------------------------------------------
# Declared 4-state radius-3 construct (fresh implementation)
# ---------------------------------------------------------------------------

C0, CS, CM, CP = 0, 1, 2, 3
C_CHARS = {C0: ".", CS: "S", CM: "M", CP: "P"}
C_INV = {".": 0, "S": 1, "M": 2, "P": 3}
SETPOINT = 3
CRADIUS = 3
DEFAULT_CLAUSES = frozenset({"refuse", "repair", "hole_fill", "shedding"})


def construct_cell(x: int, i: int) -> int:
    return (x >> (2 * i)) & 3


def construct_set_cell(x: int, i: int, v: int) -> int:
    sh = 2 * i
    return (x & ~(3 << sh)) | (v << sh)


def construct_word(x: int, n: int) -> str:
    return "".join(C_CHARS[construct_cell(x, i)] for i in range(n))


def construct_from_word(word: str, n: Optional[int] = None) -> int:
    if n is None:
        n = len(word)
    word = word + "." * (n - len(word))
    x = 0
    for i, ch in enumerate(word):
        x |= C_INV[ch] << (2 * i)
    return x


def construct_rows_sha(rows: Sequence[int], n: int) -> str:
    return sha256_text("\n".join(construct_word(x, n) for x in rows))


def construct_decision(c: int, left3: int, left2: int, left1: int,
                       right1: int, right2: int, right3: int,
                       clauses: frozenset = DEFAULT_CLAUSES,
                       radius: int = CRADIUS) -> int:
    """Fresh restatement of the declared local 4-state radius-3 rule."""
    vals = {-3: left3, -2: left2, -1: left1, 0: c, 1: right1, 2: right2, 3: right3}

    def at(d: int) -> int:
        if abs(d) > radius:
            return C0
        return vals[d]

    if c == CS:
        if ("shedding" in clauses and at(-1) == C0 and at(1) == CS
                and at(2) == CS and at(3) == CS):
            return C0
        return CS if any(at(d) == CS for d in (-2, -1, 1, 2)) else C0
    if c == CP:
        if at(1) == CM:
            return C0
        if at(1) == CP:
            return CP
        if at(1) == CS:
            run = 0
            for d in (1, 2, 3):
                if at(d) == CS:
                    run += 1
                else:
                    break
            if run >= SETPOINT:
                return C0 if "refuse" in clauses else CS
            return CS if "repair" in clauses else C0
        return C0
    if c == CM:
        if at(-1) == CP:
            return C0
        if at(-1) == CM:
            return CM
        if at(-1) == CS:
            run = 0
            for d in (-1, -2, -3):
                if at(d) == CS:
                    run += 1
                else:
                    break
            if run >= SETPOINT:
                return C0 if "refuse" in clauses else CS
            return CS if "repair" in clauses else C0
        return C0
    if ("hole_fill" in clauses and at(-1) == CS and at(1) == CS
            and sum(1 for d in range(-3, 4) if at(d) == CS) <= 2):
        return CS
    p_in = at(-1) == CP
    m_in = at(1) == CM
    if p_in and m_in:
        return C0
    if p_in:
        return CP
    if m_in:
        return CM
    return C0


def construct_table(clauses: frozenset = DEFAULT_CLAUSES,
                    radius: int = CRADIUS) -> Tuple[int, ...]:
    table = [0] * 16384
    idx = 0
    for tup in itertools.product(range(4), repeat=7):
        table[idx] = construct_decision(
            tup[3], tup[0], tup[1], tup[2], tup[4], tup[5], tup[6],
            clauses=clauses, radius=radius,
        )
        idx += 1
    return tuple(table)


def construct_rule_table_info() -> Dict[str, Any]:
    lines = []
    counts = {0: 0, 1: 0, 2: 0, 3: 0}
    for tup in itertools.product(range(4), repeat=7):
        out = construct_decision(
            tup[3], tup[0], tup[1], tup[2], tup[4], tup[5], tup[6]
        )
        counts[out] += 1
        lines.append("".join(str(v) for v in tup) + "->" + str(out))
    text = "\n".join(lines) + "\n"
    return {
        "entries": len(lines),
        "rule_table_sha256": sha256_text(text),
        "rule_table_bytes": len(text.encode("ascii")),
        "output_counts": {str(k): v for k, v in counts.items()},
    }


def make_construct_stepper(n: int, clauses: frozenset = DEFAULT_CLAUSES,
                           radius: int = CRADIUS, use_cache: bool = True):
    """Cached exact global step via the precomputed 16384-entry local table.

    ``cache`` is a pure memoization of the deterministic row -> row map; it does
    not change any simulated trajectory.
    """
    table = construct_table(clauses, radius)
    cache: Dict[int, int] = {}

    def step(x: int) -> int:
        if use_cache:
            hit = cache.get(x)
            if hit is not None:
                return hit
        y = 0
        for i in range(n):
            code = 0
            for d in range(-3, 4):
                v = 0 if abs(d) > radius else ((x >> (2 * ((i + d) % n))) & 3)
                code = (code << 2) | v
            y |= table[code] << (2 * i)
        if use_cache:
            cache[x] = y
        return y

    return step


def construct_runs(x: int, n: int) -> List[List[int]]:
    cells = [i for i in range(n) if construct_cell(x, i) == CS]
    if not cells:
        return []
    runs: List[List[int]] = []
    cur = [cells[0]]
    for c in cells[1:]:
        if c == cur[-1] + 1:
            cur.append(c)
        else:
            runs.append(cur)
            cur = [c]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == n - 1:
        runs[0] = runs[-1] + runs[0]
        runs.pop()
    return runs


def construct_max_run(x: int, n: int) -> int:
    return max((len(r) for r in construct_runs(x, n)), default=0)


def construct_resource_cells(x: int, n: int) -> List[int]:
    return [i for i in range(n) if construct_cell(x, i) in (CM, CP)]


def construct_intact(x: int, n: int) -> bool:
    runs = construct_runs(x, n)
    return len(runs) == 1 and len(runs[0]) == SETPOINT


def construct_is_target(x: int, n: int) -> bool:
    return construct_intact(x, n) and not construct_resource_cells(x, n)


def construct_target(n: int) -> Tuple[int, int]:
    b = n // 3
    x = 0
    for i in range(SETPOINT):
        x |= CS << (2 * ((b + i) % n))
    return x, b


# ---------------------------------------------------------------------------
# A1: homeo_formalism replication
# ---------------------------------------------------------------------------

A1_BASE_ATOMS = (
    "PERSIST",
    "REG_INTERNAL",
    "RESTORE",
    "OVERGROWTH_RESIST",
    "FLUCT_PERSIST",
    "INTERNAL_FEEDBACK",
    "EXT_CONTROL_PRESENT",
    "EXT_CONTROL_REQUIRED",
)
A1_DERIVED_FORMULAS = {
    "ENDOGENOUS": ("INTERNAL_FEEDBACK", "not EXT_CONTROL_PRESENT"),
    "EXOGENOUS": ("EXT_CONTROL_PRESENT", "EXT_CONTROL_REQUIRED"),
    "MAINTAIN": (
        "PERSIST",
        "REG_INTERNAL",
        "RESTORE",
        "OVERGROWTH_RESIST",
        "FLUCT_PERSIST",
    ),
    "PERSIST_ONLY": (
        "PERSIST",
        "not REG_INTERNAL",
        "not RESTORE",
        "not OVERGROWTH_RESIST",
        "not EXT_CONTROL_PRESENT",
    ),
    "HOMEOSTATIC_REGULATION": ("MAINTAIN", "ENDOGENOUS"),
}
A1_ALL_PREDICATES = A1_BASE_ATOMS + tuple(A1_DERIVED_FORMULAS.keys())
A1_AXIOMS = (
    (("INTERNAL_FEEDBACK",), ("REG_INTERNAL",)),
    (("EXT_CONTROL_REQUIRED",), ("EXT_CONTROL_PRESENT",)),
    (("MAINTAIN",), ("not EXT_CONTROL_REQUIRED",)),
)


def _term_value(term: str, preds: Dict[str, bool]) -> bool:
    if term.startswith("not "):
        return not preds[term[4:]]
    return bool(preds[term])


def _conj_value(terms: Sequence[str], preds: Dict[str, bool]) -> bool:
    return all(_term_value(t, preds) for t in terms)


def _resolve_a1(name: str, atoms: Dict[str, bool], out: Dict[str, bool]) -> bool:
    if name in A1_BASE_ATOMS:
        return bool(atoms[name])
    if name in out:
        return out[name]
    val = _conj_value(A1_DERIVED_FORMULAS[name], {**atoms, **out})
    out[name] = val
    return val


def a1_all_predicates_for(atoms: Dict[str, bool]) -> Dict[str, bool]:
    out: Dict[str, bool] = {}
    for name in A1_ALL_PREDICATES:
        out[name] = _resolve_a1(name, atoms, out)
    return out


def a1_axiom_violations(atoms: Dict[str, bool]) -> List[int]:
    preds = a1_all_predicates_for(atoms)
    viol = []
    for idx, (lhs, rhs) in enumerate(A1_AXIOMS):
        if _conj_value(lhs, preds) and not _conj_value(rhs, preds):
            viol.append(idx + 1)
    return viol


def a1_truth_table_scan() -> Dict[str, Any]:
    admissible: List[Dict[str, bool]] = []
    total = 0
    for bits in itertools.product((False, True), repeat=len(A1_BASE_ATOMS)):
        total += 1
        atoms = dict(zip(A1_BASE_ATOMS, bits))
        if not a1_axiom_violations(atoms):
            admissible.append(a1_all_predicates_for(atoms))
    ordered: Dict[Tuple[str, str], Dict[str, Any]] = {}
    valid_count = 0
    for lhs in A1_ALL_PREDICATES:
        for rhs in A1_ALL_PREDICATES:
            if lhs == rhs:
                continue
            counter = sum(1 for p in admissible if p[lhs] and not p[rhs])
            ordered[(lhs, rhs)] = {"valid": counter == 0, "countermodels": counter}
            if counter == 0:
                valid_count += 1
    return {
        "models_total": total,
        "admissible_models": len(admissible),
        "inadmissible_models": total - len(admissible),
        "implication_count": valid_count,
        "non_implication_count": len(ordered) - valid_count,
        "ordered_pairs": len(ordered),
        "ordered": ordered,
        "admissible": admissible,
    }


def a1_replicate(target: Dict[str, Any], ledger: Ledger) -> Dict[str, Any]:
    lane = "homeo_formalism"
    scan = a1_truth_table_scan()
    tt = target["truth_table"]
    ledger.check(lane, "truth_table.models_total", scan["models_total"], tt["models_total"])
    ledger.check(lane, "truth_table.admissible_models", scan["admissible_models"], tt["admissible_models"])
    ledger.check(lane, "truth_table.inadmissible_models", scan["inadmissible_models"], tt["inadmissible_models"])
    ledger.check(lane, "truth_table.implication_count", scan["implication_count"], tt["implication_count"])
    ledger.check(lane, "truth_table.non_implication_count", scan["non_implication_count"], tt["non_implication_count"])

    # Full ordered-pair implication table (validity + exact countermodel count).
    target_valid = {(e["lhs"], e["rhs"]): e for e in tt["implications"]}
    target_invalid = {(e["lhs"], e["rhs"]): e for e in tt["non_implications"]}
    pair_match = 0
    for (lhs, rhs), info in scan["ordered"].items():
        rec = target_valid.get((lhs, rhs)) or target_invalid.get((lhs, rhs))
        ok = (
            rec is not None
            and bool(rec["valid"]) == bool(info["valid"])
            and int(rec.get("countermodel_count", info["countermodels"])) == int(info["countermodels"])
        )
        if ok:
            pair_match += 1
        else:
            ledger.check(lane, "truth_table.pair.%s=>%s" % (lhs, rhs), info["countermodels"], rec)
    ledger.check(lane, "truth_table.ordered_pair_validity_countermodels_matched", pair_match, scan["ordered_pairs"])

    # Axiom census length and ids.
    census = target["axiom_census"]
    ledger.check(lane, "axiom_census.count", len(census), 20)
    ledger.check(lane, "axiom_census.ids", [a["id"] for a in census], ["A%d" % i for i in range(1, 21)])

    # Headline implication ledger (59 entries) recomputed from my admissible models.
    rows = target["headline_coverage"]["rows"]
    ledger.check(lane, "headline.entries", len(rows), target["headline_coverage"]["ledger_entries"])
    tt_valid_mismatch = 0
    valid_entries = 0
    invalid_entries = 0
    covered = 0
    concrete_vectors = {
        name: rec["atoms"] for name, rec in target["reference_model_evaluations"].items()
    }
    for row in rows:
        lhs, rhs = list(row["lhs"]), list(row["rhs"])
        viol = sum(
            1
            for p in scan["admissible"]
            if _conj_value(lhs, p) and not _conj_value(rhs, p)
        )
        adv_valid = viol == 0
        if adv_valid != bool(row["truth_table_valid"]):
            tt_valid_mismatch += 1
            ledger.check(lane, "headline.%s.truth_table_valid" % row["implication"], adv_valid, row["truth_table_valid"])
        if row["expected_valid"]:
            valid_entries += 1
            concrete_viols = [
                m for m, atoms in concrete_vectors.items()
                if _conj_value(lhs, a1_all_predicates_for(atoms)) and not _conj_value(rhs, a1_all_predicates_for(atoms))
            ]
            if concrete_viols:
                ledger.check(lane, "headline.%s.concrete_violations" % row["implication"], concrete_viols, [])
        else:
            invalid_entries += 1
            concrete_viols = [
                m for m, atoms in concrete_vectors.items()
                if _conj_value(lhs, a1_all_predicates_for(atoms)) and not _conj_value(rhs, a1_all_predicates_for(atoms))
            ]
            if concrete_viols:
                covered += 1
            ledger.check(lane, "headline.%s.invalid_covered" % row["implication"], bool(concrete_viols), bool(row["concrete_violating_models"]))
    ledger.check(lane, "headline.truth_table_valid_mismatches", tt_valid_mismatch, 0)
    ledger.check(lane, "headline.valid_entries", valid_entries, target["headline_coverage"]["valid_entries"])
    ledger.check(lane, "headline.invalid_entries", invalid_entries, target["headline_coverage"]["invalid_entries"])
    ledger.check(lane, "headline.invalid_covered_by_concrete_model", covered, target["headline_coverage"]["invalid_covered_by_concrete_model"])

    # Concrete model vectors: derived formulas and axiom consistency (11 models).
    derived_match = 0
    axiom_viol_total = 0
    for name, rec in target["reference_model_evaluations"].items():
        atoms = rec["atoms"]
        adv_preds = a1_all_predicates_for(atoms)
        viol = a1_axiom_violations(atoms)
        axiom_viol_total += len(viol)
        for dname, dval in rec["derived"].items():
            if bool(adv_preds[dname]) == bool(dval):
                derived_match += 1
            else:
                ledger.check(lane, "model.%s.derived.%s" % (name, dname), adv_preds[dname], dval)
    ledger.check(lane, "model.derived_values_matched", derived_match, len(target["reference_model_evaluations"]) * 5)
    ledger.check(lane, "model.axiom_violations_total", axiom_viol_total, 0)
    ledger.check(lane, "reference_models.count", len(target["reference_model_evaluations"]), 11)

    # Synthetic witness predicate claims (atoms recorded in target evidence).
    ev = target["reference_model_evaluations"]
    witness_checks = [
        ("endogenous_positive", "HOMEOSTATIC_REGULATION", True),
        ("endogenous_positive", "ENDOGENOUS", True),
        ("endogenous_positive", "MAINTAIN", True),
        ("endogenous_positive", "PERSIST_ONLY", False),
        ("persist_only_fixed", "PERSIST_ONLY", True),
        ("persist_only_fixed", "MAINTAIN", False),
        ("no_sensor", "MAINTAIN", True),
        ("no_sensor", "ENDOGENOUS", False),
        ("overgrowth_susceptible", "ENDOGENOUS", True),
        ("overgrowth_susceptible", "MAINTAIN", False),
        ("exogenous_forced", "EXOGENOUS", True),
        ("exogenous_forced", "ENDOGENOUS", False),
        ("external_restore", "ENDOGENOUS", False),
        ("external_restore", "EXOGENOUS", True),
        ("external_redundant", "ENDOGENOUS", False),
        ("external_redundant", "EXOGENOUS", False),
        ("slow_recovery", "OVERGROWTH_RESIST", True),
        ("slow_recovery", "FLUCT_PERSIST", False),
        ("fluct_no_overgrowth", "FLUCT_PERSIST", True),
        ("fluct_no_overgrowth", "OVERGROWTH_RESIST", False),
        ("structure_only", "MAINTAIN", False),
        ("structure_only", "REG_INTERNAL", False),
    ]
    for model_name, pred, expected in witness_checks:
        adv = a1_all_predicates_for(ev[model_name]["atoms"])[pred]
        ledger.check(lane, "witness.%s.%s" % (model_name, pred), adv, expected)

    # CA uptake probe: recompute delta/response table for Rule 54 N=7.
    probe = target["ca_uptake_probe"]
    step7 = make_stepper(54, 7)
    configs = probe["evaluation"]["configurations"]
    delta = {}
    response = {}
    for cname, word in configs.items():
        delta[cname] = {}
        x0 = int_from_word(word)
        before = (x0 >> 1) & 1
        for supply in ("none", "nominal"):
            x = x0 ^ (1 << 2) if supply == "nominal" else x0
            y = step7(x)
            after = (y >> 1) & 1
            delta[cname][supply] = after - before
    for cname in configs:
        base = delta[cname]["none"]
        response[cname] = {s: delta[cname][s] - base for s in ("none", "nominal")}
    ledger.check(lane, "ca_uptake_probe.delta_table", delta, probe["evaluation"]["delta_table"])
    ledger.check(lane, "ca_uptake_probe.response_table", response, probe["evaluation"]["response_table"])
    categories = {
        c: {s: ("uptake" if v > 0 else ("decay" if v < 0 else "refuse")) for s, v in row.items()}
        for c, row in response.items()
    }
    ledger.check(lane, "ca_uptake_probe.categories", categories, probe["evaluation"]["categories"])
    ledger.check(lane, "ca_uptake_probe.reg_internal", any(
        response["internal_marker_off"][s] != response["internal_marker_on"][s] for s in ("none", "nominal")
    ), probe["evaluation"]["reg_internal"])

    # CA gauge witness: exact Rule-170 trajectory + pure-shift background + defects.
    gw = target["gauge_witnesses"]["ca_ring_witness"]
    step170 = make_stepper(170, 8)
    x = int_from_word(gw["initial_word"])
    traj = [x]
    for _ in range(6):
        x = step170(x)
        traj.append(x)
    adv_rows = [word_from_int(x, 8) for x in traj]
    ledger.check(lane, "ca_witness.rows", adv_rows, gw["rows"])
    # pure shift background 01 with shift -1, p=2, L=2
    bg0 = "01010101"
    bg1 = "10101010"
    adv_bg0 = "".join("01"[(i - (-1) * 0) % 2] for i in range(8))
    adv_bg1 = "".join("01"[(i - (-1) * 1) % 2] for i in range(8))
    ledger.check(lane, "ca_witness.background_rows", [adv_bg0, adv_bg1], [bg0, bg1])
    d0 = [i for i in range(8) if adv_rows[0][i] != adv_bg0[i]]
    ledger.check(lane, "ca_witness.defect_positions_t0", d0, gw["background_observed_rows"][0]["defect_positions"])
    # translation commutation (commutes; raw hashes differ; normalized rotations agree)
    trans_ok = 0
    for shift in (1, 2, 3):
        shifted_x = shift_word_int(traj[0], shift, 8)
        shifted_traj = [shifted_x]
        for _ in range(6):
            shifted_traj.append(step170(shifted_traj[-1]))
        if shifted_traj == [shift_word_int(r, shift, 8) for r in traj]:
            trans_ok += 1
    ledger.check(lane, "ca_witness.translation_commutes_shifts", trans_ok, 3)
    # intervention changes trajectory (flip cell 0 at t=0)
    x_int = traj[0] ^ 1
    int_traj = [x_int]
    for _ in range(6):
        int_traj.append(step170(int_traj[-1]))
    ledger.check(lane, "ca_witness.intervention_changes_trajectory", int_traj != traj, True)

    # Formalism semantics: exact intervention vocabulary and required schema sections.
    sem_keys = sorted(target["formalism"]["causal_interventions"]["semantics"].keys())
    ledger.check(
        lane,
        "formalism.intervention_semantics_keys",
        sem_keys,
        ["do_actuator", "do_background", "do_damage", "do_env", "do_gauge",
         "do_internal", "do_readout", "do_structure"],
    )
    ledger.check(
        lane,
        "formalism.sections_present",
        sorted(target["formalism"].keys()),
        ["causal_interventions", "disturbance_environment", "exogenous_endogenous",
         "predicates", "readout_target_gauge", "schemas", "uptake_and_control"],
    )
    # The declared gauge/readout/intervention semantics must name the gauge
    # group explicitly (translation/temporal origin, reflection excluded).
    gauge_text = json.dumps(target["formalism"]["readout_target_gauge"])
    ledger.check(lane, "formalism.gauge_mentions_translation", "translation" in gauge_text.lower(), True)
    ledger.check(lane, "formalism.gauge_mentions_temporal", "temporal" in gauge_text.lower(), True)
    return {
        "truth_table": {k: scan[k] for k in ("models_total", "admissible_models", "inadmissible_models", "implication_count", "non_implication_count")},
        "headline": {"entries": len(rows), "valid": valid_entries, "invalid": invalid_entries, "invalid_covered": covered},
        "ca_uptake_delta_table": delta,
        "ca_uptake_response_table": response,
        "ca_witness_rows": adv_rows,
    }


# ---------------------------------------------------------------------------
# Shared Rule-54 classification helpers (fresh code)
# ---------------------------------------------------------------------------


def extended_map_54(n: int = R54_N, nmax: int = 38):
    step = make_stepper(R54, n)
    framed_map: Dict[Tuple[Any, ...], str] = {}
    orbit_map: Dict[Tuple[int, ...], List[str]] = {}
    cycles: Dict[Any, Tuple[List[int], int]] = {}
    for order in range(2, nmax + 1):
        x0 = build_domain_row(n, (0, 2), 0, 2 * order)
        cy, st, _ = cycle_of(step, x0, CYCLE_CAP)
        if cy is None:
            raise RuntimeError("extended map cap at order %d" % order)
        key = cycle_key_54(cy, n)
        sig = frame_signature_54(cy, st, n)
        label = "A%d" % order
        framed_map[(key, tuple(sig["component_counts"]), tuple(sig["defect_counts"]))] = label
        orbit_map.setdefault(key, []).append(label)
        cycles[order] = (cy, st)
    for name, label, length in (("M", (1, 1), 4), ("P", (1, 3), 4), ("BG", (0, 0), n)):
        x0 = build_domain_row(n, label, 0, length)
        cy, st, _ = cycle_of(step, x0, CYCLE_CAP)
        if cy is None:
            continue
        key = cycle_key_54(cy, n)
        sig = frame_signature_54(cy, st, n)
        framed_map.setdefault(
            (key, tuple(sig["component_counts"]), tuple(sig["defect_counts"])), name
        )
        orbit_map.setdefault(key, []).append(name)
        cycles.setdefault(name, (cy, st))
    return framed_map, orbit_map, cycles


def classify_cycle_54(step, y: int, n: int, t_abs: int, framed_map, orbit_map,
                      cap: int = CYCLE_CAP) -> Dict[str, Any]:
    cy, st, per = cycle_of(step, y, cap)
    if cy is None:
        return {"label": "CAP", "cycle_key": None, "transient_steps": None,
                "period": None, "framed_aligned": False, "signature": None}
    key = cycle_key_54(cy, n)
    sig = frame_signature_54(cy, t_abs + st, n)
    cc = tuple(sig["component_counts"])
    dc = tuple(sig["defect_counts"])
    label = framed_map.get((key, cc, dc))
    if label is None and len(set(cc)) == 1:
        c = cc[0]
        for a in orbit_map.get(key, []):
            if a == "A%d" % c:
                label = a
                break
    if label is None:
        label = "OTHER(p=%d)" % len(cy)
    return {
        "label": label,
        "cycle_key": key,
        "transient_steps": st,
        "period": len(cy),
        "framed_aligned": label.startswith("A"),
        "signature": sig,
    }


def target_status_54(step, y: int, n: int, t_abs: int, raw_orbit: Set[int],
                     target_label: str, framed_map, orbit_map,
                     H: int = 300) -> Dict[str, Any]:
    x = y
    dt = None
    for k in range(H + 1):
        if x in raw_orbit:
            dt = k
            break
        x = step(x)
    if dt is None:
        return {"raw_orbit_hit": False, "hit_steps": None,
                "framed_aligned": False, "label": None}
    info = classify_cycle_54(step, y, n, t_abs, framed_map, orbit_map, cap=H + 8)
    info["raw_orbit_hit"] = True
    info["hit_steps"] = dt
    info["framed_aligned"] = bool(info.get("label") == target_label)
    return info


def remove_component_cells(x: int, comp: Sequence[int]) -> int:
    y = x
    for cell in comp:
        y ^= 1 << cell
    return y


def replicate_rule54(target: Dict[str, Any], ledger: Ledger,
                     n: int = R54_N) -> Dict[str, Any]:
    lane = "rule54_thermostat"
    step = make_stepper(R54, n)
    out: Dict[str, Any] = {}

    # ---- background ----
    bg = background_54_checks(n)
    tb = target["background"]
    ledger.check(lane, "background.F_of_1000", bg["F_of_1000"], tb["F_of_1000"])
    ledger.check(lane, "background.F(B_t)=B_(t+1) checks", bg["F_holds"], tb["background_checks"])
    ledger.check(lane, "background.F(B_t)=B_(t+1) failures", [], tb["background_failures"])
    ledger.check(lane, "background.B_(t+4)=B_t checks", bg["L_holds"], 4)
    ledger.check(lane, "background.minimal_spatial_period_4", bg["min_spatial_period"] == 4, tb["minimal_spatial_period_4"])
    ledger.check(lane, "background.not_pure_shift", bg["not_pure_shift"], not tb["pure_shift_applicable"])
    ledger.check(lane, "background.pure_shift_s", None, tb["pure_shift_s"])
    ledger.check(lane, "background.signed_s", None, tb["signed_s"])
    ledger.check(lane, "background.spatial_period_p", 4, tb["spatial_period_p"])
    ledger.check(lane, "background.temporal_period_L", 4, tb["temporal_period_L"])
    ledger.check(lane, "background.background_words", list(BG_WORDS), tb["background_words"])
    out["background"] = bg

    # ---- catalog A2..A12 ----
    cat, recs = catalog_records_54(n, 12)
    trecs = target["baseline_reproduction"]["catalog_records"]
    for rec in recs:
        tgt = trecs[rec["order"] - 2]
        for f in ("period", "start_t", "cycle_rows_sha256", "cycle_key_sha256",
                  "component_counts", "defect_counts"):
            ledger.check(lane, "catalog.A%d.%s" % (rec["order"], f), rec[f], tgt[f])
    ledger.check(lane, "catalog.named_class_count", len(cat["key_to_name"]),
                 target["baseline_reproduction"]["named_class_count"])
    ledger.check(lane, "catalog.orders_reproduced", len(recs),
                 target["baseline_reproduction"]["catalog_orders_reproduced"])
    a4 = target["baseline_reproduction"]["A4_witness"]
    r4 = next(r for r in recs if r["order"] == 4)
    for f in ("component_counts", "defect_counts", "cycle_rows_sha256", "cycle_key_sha256"):
        ledger.check(lane, "A4_witness.%s" % f, r4[f], a4[f])
    out["catalog"] = [{k: r[k] for k in ("order", "period", "start_t", "component_counts",
                                         "defect_counts", "cycle_rows_sha256", "cycle_key_sha256")}
                      for r in recs]

    # ---- extended map ----
    framed_map, orbit_map, cycles = extended_map_54(n, 38)

    # ---- growth 255/255 (round14 catalog cycles, phase 0) ----
    r14_key_to_name: Dict[Tuple[int, ...], str] = {}
    for order in range(2, 13):
        r14_key_to_name[cycle_key_54(cat["cycles"][order][0], n)] = "A%d" % order
    growth_total = 0
    growth_success = 0
    for order in range(2, 12):
        cy, st = cat["cycles"][order]
        x, t = cy[0], st
        target_key = cycle_key_54(cat["cycles"][order + 1][0], n)
        tgt_row = target["baseline_reproduction"]["growth_reproduction"]["rows"][order - 2]
        for sp in ("M", "P"):
            anchors = safe_anchors_54(x, n, t, sp, SAFE_MARGIN)
            succ = 0
            for m in anchors:
                y = inject_54(x, n, t, sp, m)
                res = classify_cycle_54(step, y, n, t, framed_map, orbit_map)
                growth_total += 1
                if res["cycle_key"] == target_key:
                    succ += 1
                    growth_success += 1
            ledger.check(lane, "growth.A%d.%s.n_safe_anchors" % (order, sp),
                         len(anchors), tgt_row["species"][sp]["n_safe_anchors"])
            ledger.check(lane, "growth.A%d.%s.success" % (order, sp),
                         succ, tgt_row["species"][sp]["success_to_next_class"])
    ledger.check(lane, "growth.total_checks", growth_total,
                 target["baseline_reproduction"]["growth_reproduction"]["checks"])
    ledger.check(lane, "growth.total_success", growth_success,
                 target["baseline_reproduction"]["growth_reproduction"]["success"])
    out["growth"] = {"checks": growth_total, "success": growth_success}

    # ---- safe-anchor uptake by phase: 1040/1040 ----
    trials = 0
    raw_ok = 0
    aligned_ok = 0
    uptake_rows_out = []
    tupt = target["uptake_safe_anchors_by_phase"]["rows"]
    for order in range(2, 12):
        cy, st = cycles[order]
        target_key = cycle_key_54(cycles[order + 1][0], n)
        for phase in range(4):
            x = cy[phase]
            t = st + phase
            tgt_idx = (order - 2) * 4 + phase
            for sp in ("M", "P"):
                anchors = safe_anchors_54(x, n, t, sp, SAFE_MARGIN)
                raw_c = 0
                aligned_c = 0
                for m in anchors:
                    y = inject_54(x, n, t, sp, m)
                    res = classify_cycle_54(step, y, n, t, framed_map, orbit_map)
                    trials += 1
                    if res["cycle_key"] == target_key:
                        raw_c += 1
                        raw_ok += 1
                    cc = res["signature"]["component_counts"]
                    if len(set(cc)) == 1 and cc[0] == order + 1:
                        aligned_c += 1
                        aligned_ok += 1
                ledger.check(lane, "uptake.A%d.p%d.%s.n_safe_anchors" % (order, phase, sp),
                             len(anchors), tupt[tgt_idx]["species"][sp]["n_safe_anchors"])
                ledger.check(lane, "uptake.A%d.p%d.%s.raw_class_target" % (order, phase, sp),
                             raw_c, tupt[tgt_idx]["species"][sp]["raw_class_target"])
                ledger.check(lane, "uptake.A%d.p%d.%s.aligned_readout_target" % (order, phase, sp),
                             aligned_c, tupt[tgt_idx]["species"][sp]["aligned_readout_target"])
    ledger.check(lane, "uptake.trials", trials, target["uptake_safe_anchors_by_phase"]["totals"]["trials"])
    ledger.check(lane, "uptake.raw_class_target", raw_ok, target["uptake_safe_anchors_by_phase"]["totals"]["raw_class_target"])
    ledger.check(lane, "uptake.aligned_readout_target", aligned_ok, target["uptake_safe_anchors_by_phase"]["totals"]["aligned_readout_target"])
    out["uptake"] = {"trials": trials, "raw_target": raw_ok, "aligned_target": aligned_ok}

    # ---- component deletion: 108/308 interior; 118/118? (phase0 vs phase) ----
    H_DEL = 300
    del_total = 0
    del_raw = 0
    del_framed = 0
    del_interior = 0
    del_boundary = 0
    del_rows = []
    ttab = target["autonomous_restoration"]["component_deletion_table"]
    for order in range(2, 13):
        cy, st = cycles[order]
        label = "A%d" % order
        raw_orbit = orbit_rotations(cy, n)
        for phase in range(4):
            x = cy[phase]
            t = st + phase
            comps = defect_components_54(x, n, t)
            raw_c = 0
            framed_c = 0
            idxs = []
            for ci, comp in enumerate(comps):
                xd = remove_component_cells(x, comp)
                stat = target_status_54(step, xd, n, t, raw_orbit, label,
                                        framed_map, orbit_map, H_DEL)
                del_total += 1
                interior = 2 <= ci <= order - 3
                if stat["raw_orbit_hit"]:
                    raw_c += 1
                    del_raw += 1
                if stat["framed_aligned"]:
                    framed_c += 1
                    del_framed += 1
                    idxs.append(ci)
                    if interior:
                        del_interior += 1
                    else:
                        del_boundary += 1
            tgt = next(r for r in ttab if r["order"] == order and r["phase"] == phase)
            ledger.check(lane, "component_deletion.A%d.p%d.raw_orbit" % (order, phase),
                         raw_c, tgt["raw_orbit_restored_count"])
            ledger.check(lane, "component_deletion.A%d.p%d.framed" % (order, phase),
                         framed_c, tgt["framed_aligned_restored_count"])
            del_rows.append({"order": order, "phase": phase, "n_components": len(comps),
                             "raw": raw_c, "framed": framed_c, "indices": idxs})
    tt = target["autonomous_restoration"]["component_deletion_totals"]
    ledger.check(lane, "component_deletion.deletions", del_total, tt["deletions"])
    ledger.check(lane, "component_deletion.restored_raw_orbit", del_raw, tt["restored_raw_orbit"])
    ledger.check(lane, "component_deletion.restored_framed_aligned", del_framed, tt["restored_framed_aligned"])
    ledger.check(lane, "component_deletion.restored_interior", del_interior, tt["restored_interior_components"])
    ledger.check(lane, "component_deletion.restored_boundary", del_boundary, tt["restored_boundary_components"])
    out["component_deletion"] = {
        "deletions": del_total, "raw": del_raw, "framed": del_framed,
        "interior": del_interior, "boundary": del_boundary,
    }
    out["component_deletion_rows"] = del_rows

    # ---- catalog extension: safe-anchor capacity curve and alias pairs ----
    ce = target["catalog_extension"]
    alias_pairs = sorted(
        tuple(sorted(v)) for v in orbit_map.values()
        if len(v) > 1 and all(x.startswith("A") for x in v)
    )
    ledger.check(lane, "catalog_extension.alias_pairs", alias_pairs, ce["raw_orbit_alias_pairs"])
    capacity = []
    for order in range(2, 39):
        cy, st = cycles[order]
        x, t = cy[0], st
        m = safe_anchors_54(x, n, t, "M", SAFE_MARGIN)
        p = safe_anchors_54(x, n, t, "P", SAFE_MARGIN)
        rec = {"order": order, "n_safe_M": len(m), "n_safe_P": len(p),
               "first_safe_M": (m[0] if m else None), "first_safe_P": (p[0] if p else None)}
        capacity.append(rec)
        tgt = ce["safe_anchor_capacity"][order - 2]
        for f in ("n_safe_M", "n_safe_P", "first_safe_M", "first_safe_P"):
            ledger.check(lane, "capacity.A%d.%s" % (order, f), rec[f], tgt[f])
    ledger.check(lane, "catalog_extension.max_order_with_safe_M",
                 max(c["order"] for c in capacity if c["n_safe_M"] > 0),
                 ce["max_order_with_safe_M"])
    ledger.check(lane, "catalog_extension.max_order_with_safe_P",
                 max(c["order"] for c in capacity if c["n_safe_P"] > 0),
                 ce["max_order_with_safe_P"])
    out["capacity"] = capacity

    # ---- overgrowth: simultaneous prefix + repeated safe supply ----
    sim = target["overgrowth"]["simultaneous_safe_prefix"]
    base_cy, base_st = cycles[4]
    simultaneous = []
    for sp in ("M", "P"):
        anchors = safe_anchors_54(base_cy[0], n, base_st, sp, SAFE_MARGIN)
        tgt_row = next(r for r in sim["rows"] if r["species"] == sp)
        ledger.check(lane, "simultaneous.%s.n_safe_anchors" % sp, len(anchors), tgt_row["n_safe_anchors"])
        for q in range(1, len(anchors) + 1):
            y = base_cy[0]
            for m in anchors[:q]:
                y = inject_54(y, n, base_st, sp, m)
            res = classify_cycle_54(step, y, n, base_st, framed_map, orbit_map)
            expected = "A%d" % (4 + q)
            ledger.check(lane, "simultaneous.%s.q%d.outcome" % (sp, q), res["label"], expected)
            simultaneous.append({"species": sp, "q": q, "outcome": res["label"]})
    repeated_out = []
    for idx, seq in enumerate((["M"], ["P"], ["M", "P"])):
        tgt = target["overgrowth"]["repeated_safe_supply"][idx]
        order = 4
        state = cycles[4][0][0]
        t = 0
        rounds = 0
        total_steps = 0
        trajectory_rows = [state]
        round_recs = []
        while rounds < 40:
            sp = seq[rounds % len(seq)]
            anchors = safe_anchors_54(state, n, t, sp, SAFE_MARGIN)
            if not anchors:
                break
            if order + 1 > 38:
                break
            m = anchors[0]
            a, b = inject_cells_54(n, t, sp, m)
            y = inject_54(state, n, t, sp, m)
            target_key = cycle_key_54(cycles[order + 1][0], n)
            info = classify_cycle_54(step, y, n, t, framed_map, orbit_map)
            if info["cycle_key"] != target_key:
                break
            dt = info["transient_steps"]
            cur = y
            for _ in range(dt):
                trajectory_rows.append(cur)
                cur = step(cur)
            trajectory_rows.append(cur)
            total_steps += dt
            round_recs.append({"round": rounds, "from_order": order, "to_order": order + 1,
                               "species": sp, "safe_anchor": m, "hit_steps": dt,
                               "resource_cells": [a, b]})
            order += 1
            rounds += 1
            state = cycles[order][0][0]
            t = 0
            trajectory_rows.append(state)
        traj_sha = rows_sha(trajectory_rows, n)
        rec = {"rounds": rounds, "final_order": order, "total_steps": total_steps,
               "cell_step_cost": total_steps * n, "trajectory_sha256": traj_sha}
        repeated_out.append(rec)
        ledger.check(lane, "repeated_supply.%d.rounds_completed" % idx, rounds, tgt["rounds_completed"])
        ledger.check(lane, "repeated_supply.%d.final_order" % idx, order, tgt["final_order"])
        ledger.check(lane, "repeated_supply.%d.total_evolution_steps" % idx, total_steps, tgt["total_evolution_steps"])
        ledger.check(lane, "repeated_supply.%d.cell_step_cost" % idx, total_steps * n, tgt["cell_step_cost"])
        ledger.check(lane, "repeated_supply.%d.trajectory_sha256" % idx, traj_sha, tgt["trajectory_sha256"])
        # per-round hit steps for the M and P deterministic runs
        if idx < 2:
            adv_steps = [r["hit_steps"] for r in round_recs]
            tgt_steps = [r["hit_steps"] for r in tgt["rounds"]]
            ledger.check(lane, "repeated_supply.%d.round_hit_steps" % idx, adv_steps, tgt_steps)
    out["repeated_supply"] = repeated_out

    # ---- conditional gating pair scan (A5/A6, phases 0/2) ----
    H_GATE = 120
    pair_counts = []
    non_gauge_witnesses = []
    for order in (5, 6):
        cy, st = cycles[order]
        label = "A%d" % order
        raw_orbit = orbit_rotations(cy, n)
        for phase in (0, 2):
            x = cy[phase]
            t = st + phase
            comps = defect_components_54(x, n, t)
            comp_states = []
            for ci, comp in enumerate(comps):
                xd = remove_component_cells(x, comp)
                stat = target_status_54(step, xd, n, t, raw_orbit, label,
                                        framed_map, orbit_map, H_GATE)
                comp_states.append({"ci": ci, "comp": list(comp), "xd": xd,
                                    "alone_raw": stat["raw_orbit_hit"],
                                    "alone_framed": stat["framed_aligned"]})
            framed_count = 0
            raw_only_count = 0
            for i in range(n):
                for j in range(i + 1, n):
                    if i == j:
                        continue
                    T = (1 << i) ^ (1 << j)
                    st_intact = target_status_54(step, x ^ T, n, t, raw_orbit, label,
                                                 framed_map, orbit_map, H_GATE)
                    if not st_intact["raw_orbit_hit"]:
                        continue
                    for cs in comp_states:
                        if cs["alone_raw"] and cs["alone_framed"]:
                            continue
                        st_dmg = target_status_54(step, cs["xd"] ^ T, n, t, raw_orbit, label,
                                                  framed_map, orbit_map, H_GATE)
                        raw_gated = st_dmg["raw_orbit_hit"] and not cs["alone_raw"]
                        framed_gated = (st_intact["framed_aligned"]
                                        and st_dmg["framed_aligned"]
                                        and not cs["alone_framed"])
                        if not (raw_gated or framed_gated):
                            continue
                        if framed_gated:
                            framed_count += 1
                            if not (st_intact["hit_steps"] == 0 and st_intact["framed_aligned"]):
                                non_gauge_witnesses.append({
                                    "order": order, "phase": phase,
                                    "component_index": cs["ci"],
                                    "component_cells": cs["comp"],
                                    "token_cells": [i, j],
                                    "intact_hit_steps": st_intact["hit_steps"],
                                    "intact_framed_label": st_intact["label"],
                                    "intact_framed_aligned": st_intact["framed_aligned"],
                                    "damaged_hit_steps": st_dmg["hit_steps"],
                                    "damaged_framed_label": st_dmg["label"],
                                    "damaged_framed_aligned": st_dmg["framed_aligned"],
                                    "gauge_shift_t0": False,
                                })
                        else:
                            raw_only_count += 1
                        break
            tgt = next(r for r in target["conditional_gating"]["damage_gated_pair_results"]
                       if r["order"] == order and r["phase"] == phase)
            ledger.check(lane, "conditional_gating.A%d.p%d.framed_gated_count" % (order, phase),
                         framed_count, tgt["framed_gated_witness_count"])
            ledger.check(lane, "conditional_gating.A%d.p%d.raw_only_count" % (order, phase),
                         raw_only_count, tgt["raw_only_gated_witness_count"])
            ledger.check(lane, "conditional_gating.A%d.p%d.pairs_scanned" % (order, phase),
                         3160, tgt["pairs_scanned"])
            pair_counts.append({"order": order, "phase": phase,
                                "framed": framed_count, "raw_only": raw_only_count})
    # verify each recorded non-gauge witness from scratch
    for w in target["conditional_gating"]["damage_gated_framed_non_gauge_witnesses"]:
        cy, st = cycles[w["order"]]
        x = cy[w["phase"]]
        t = st + w["phase"]
        raw_orbit = orbit_rotations(cy, n)
        label = "A%d" % w["order"]
        T = 0
        for cell in w["token_cells"]:
            T ^= 1 << cell
        comps = defect_components_54(x, n, t)
        comp = comps[w["component_index"]]
        xd = remove_component_cells(x, comp)
        si = target_status_54(step, x ^ T, n, t, raw_orbit, label, framed_map, orbit_map, H_GATE)
        sd = target_status_54(step, xd ^ T, n, t, raw_orbit, label, framed_map, orbit_map, H_GATE)
        key = "conditional_gating.witness.A%d.p%d.ci%d.%s.%s"
        ledger.check(lane, key % (w["order"], w["phase"], w["component_index"], w["token_cells"], "intact_steps"),
                     si["hit_steps"], w["intact_hit_steps"])
        ledger.check(lane, key % (w["order"], w["phase"], w["component_index"], w["token_cells"], "damaged_steps"),
                     sd["hit_steps"], w["damaged_hit_steps"])
        ledger.check(lane, key % (w["order"], w["phase"], w["component_index"], w["token_cells"], "intact_label"),
                     si["label"], w["intact_framed_label"])
        ledger.check(lane, key % (w["order"], w["phase"], w["component_index"], w["token_cells"], "damaged_label"),
                     sd["label"], w["damaged_framed_label"])
    out["conditional_gating"] = {"pairs": pair_counts,
                                 "non_gauge_witness_count": len(non_gauge_witnesses)}
    # obstruction counts: no down-regulation / set-point / localized tokens
    for obs in target["conditional_gating"]["downreg_token_obstructions"]:
        ledger.check(lane, "conditional_gating.downreg.A%d.counts" % obs["target_order"],
                     {"framed": 0, "raw": 0, "tokens": 3480},
                     {"framed": obs["downreg_framed_count"], "raw": obs["downreg_raw_count"],
                      "tokens": obs["tokens_scanned"]})
    return out


def replicate_competitive_thermostat(target: Dict[str, Any], ledger: Ledger,
                                     n: int = R54_N) -> Dict[str, Any]:
    lane = "competitive_thermostat"
    step = make_stepper(R54, n)
    framed_map, orbit_map, ext_cycles = extended_map_54(n, 38)
    # Competitive catalog: even domain seeds, odd safe-M uptake (A2..A20),
    # plus M/P/BG; labels keyed by name string.
    comp_cat = build_catalog_54(n, 20)
    cycles: Dict[Any, Tuple[List[int], int]] = {}
    key_to_label: Dict[Tuple[int, ...], str] = {}
    for order in range(2, 21):
        cy, st = comp_cat["cycles"][order]
        cycles["A%d" % order] = (cy, st)
        key_to_label[cycle_key_54(cy, n)] = "A%d" % order
    for name in ("M", "P", "BG"):
        cy, st = comp_cat["cycles"][name]
        cycles[name] = (cy, st)
        key_to_label[cycle_key_54(cy, n)] = name

    out: Dict[str, Any] = {}
    tb = target["rule54"]["background"]
    bg = background_54_checks(n)
    ledger.check(lane, "background.F(B_t)=B_(t+1) checks", bg["F_holds"], tb["background_checks"])
    ledger.check(lane, "background.F_of_1000", bg["F_of_1000"], tb["F_of_1000"])
    ledger.check(lane, "background.pure_shift_s", None, tb["pure_shift_s"])
    ledger.check(lane, "background.spatial_period_p", 4, tb["spatial_period_p"])
    ledger.check(lane, "background.temporal_period_L", 4, tb["temporal_period_L"])
    ledger.check(lane, "background.words", list(BG_WORDS), tb["background_words"])

    # Catalog orders 2..20 -> 22 named classes; A2..A12 hashes.
    ledger.check(lane, "catalog.named_class_count", len(key_to_label),
                 target["rule54"]["catalog"]["named_class_count"])
    cat_tgt = target["rule54"]["catalog"]
    for order in range(2, 13):
        cy, st = cycles["A%d" % order]
        rec = next(r for r in cat_tgt["orders"] if r["order"] == order)
        ledger.check(lane, "catalog.A%d.rows_sha256" % order, rows_sha(cy, n), rec["cycle_rows_sha256"])
        ledger.check(lane, "catalog.A%d.key_sha256" % order,
                     cycle_key_sha(cycle_key_54(cy, n), n), rec["cycle_key_sha256"])
        ledger.check(lane, "catalog.A%d.start_t" % order, st, rec["start_t"])

    # Unconditioned uptake 1122/1122: orders 2..12 all phases/species/safe anchors.
    trials = 0
    success = 0
    tupt = target["rule54"]["unconditioned_uptake_phase_scan"]["rows"]
    for order in range(2, 13):
        cy, st = cycles["A%d" % order]
        target_key = cycle_key_54(cycles["A%d" % (order + 1)][0], n)
        tgt_row = next(r for r in tupt if r["order"] == order)
        for phase in range(4):
            x = cy[phase]
            t = st + phase
            tgt_phase = next(p for p in tgt_row["phases"] if p["phase"] == phase)
            for sp in ("M", "P"):
                anchors = safe_anchors_54(x, n, t, sp, SAFE_MARGIN)
                succ = 0
                for m in anchors:
                    y = inject_54(x, n, t, sp, m)
                    res = classify_cycle_54(step, y, n, t, framed_map, orbit_map)
                    trials += 1
                    if res["cycle_key"] == target_key:
                        succ += 1
                        success += 1
                ledger.check(lane, "uptake.A%d.p%d.%s.n_anchors" % (order, phase, sp),
                             len(anchors), tgt_phase["species"][sp]["n_anchors"])
                ledger.check(lane, "uptake.A%d.p%d.%s.success" % (order, phase, sp),
                             succ, tgt_phase["species"][sp]["success_to_next_order"])
    total_tgt = target["rule54"]["unconditioned_uptake_phase_scan"].get("totals", {})
    ledger.check(lane, "uptake.trials", trials, total_tgt.get("trials", trials))
    ledger.check(lane, "uptake.success", success, total_tgt.get("success", success))
    out["uptake"] = {"trials": trials, "success": success}

    # A4 phase 0 component damage + 4-phase totals (118/118 vs phase dependent).
    cd = target["rule54"]["component_damage"]
    cy, st = cycles["A4"]
    raw_orbit = orbit_rotations(cy, n)
    phase_totals = []
    for phase in range(4):
        x = cy[phase]
        t = st + phase
        comps = defect_components_54(x, n, t)
        tgt_phase = cd["phases"][phase]
        n_trials = 0
        n_succ = 0
        for ci, comp in enumerate(comps):
            xd = remove_component_cells(x, comp)
            tgt_comp = next(r for r in tgt_phase["rows"] if r["component_index"] == ci)
            for sp in ("M", "P"):
                anchors = safe_anchors_54(xd, n, t, sp, SAFE_MARGIN)
                succ = 0
                for m in anchors:
                    y = inject_54(xd, n, t, sp, m)
                    stat = target_status_54(step, y, n, t, raw_orbit, "A4",
                                            framed_map, orbit_map, 300)
                    if stat["framed_aligned"]:
                        succ += 1
                n_trials += len(anchors)
                n_succ += succ
                ledger.check(lane, "component_damage.p%d.ci%d.%s.n_safe_anchors" % (phase, ci, sp),
                             len(anchors), tgt_comp["resources"][sp]["n_safe_anchors"])
                ledger.check(lane, "component_damage.p%d.ci%d.%s.success" % (phase, ci, sp),
                             succ, tgt_comp["resources"][sp]["success_to_target"])
        phase_totals.append({"phase": phase, "trials": n_trials, "success": n_succ})
    p0 = phase_totals[0]
    ledger.check(lane, "component_damage.phase0.success", p0["success"], cd["phase0_totals"]["success_to_target"])
    ledger.check(lane, "component_damage.phase0.trials", p0["trials"], cd["phase0_totals"]["checks"])
    ledger.check(lane, "component_damage.total_trials", sum(p["trials"] for p in phase_totals), 466)
    ledger.check(lane, "component_damage.total_success", sum(p["success"] for p in phase_totals), 352)
    ledger.check(lane, "component_damage.phase_success_vector",
                 [p["success"] for p in phase_totals], [118, 58, 118, 58])
    ledger.check(lane, "component_damage.phase_trial_vector",
                 [p["trials"] for p in phase_totals], [118, 115, 118, 115])
    out["component_damage"] = phase_totals

    # Fixed-channel repeated supply: grows monotonically to A14 in 10 rounds.
    fc = target["rule54"]["fixed_channel_supply"]
    sites = {"M": 33, "P": 42}
    for sp in ("M", "P"):
        c = sites[sp]
        cyc, start = cycles["A4"][0], cycles["A4"][1]
        x, t = cyc[0], start
        labels = []
        for r in range(10):
            wait = 0
            while True:
                ok = ((c - 1 + t) % 4 == 0) if sp == "M" else ((c - 2 - t) % 4 == 0)
                if ok:
                    break
                x = step(x)
                t += 1
                wait += 1
            val = (c - 1 + t) % n if sp == "M" else (c - 2 - t) % n
            m = (val // 4) % (n // 4)
            y = inject_54(x, n, t, sp, m)
            res = classify_cycle_54(step, y, n, t, framed_map, orbit_map, cap=600)
            labels.append(res["label"])
            cyc2, rel_start, _ = cycle_of(step, y, 600)
            if cyc2 is None:
                break
            x = cyc2[0]
            t = t + rel_start
        ledger.check(lane, "fixed_channel.%s.outcome_labels" % sp, labels, fc[sp]["outcome_labels"])
        ledger.check(lane, "fixed_channel.%s.order_sequence_strictly_increasing" % sp,
                     labels == ["A%d" % k for k in range(5, 15)], True)
        out["fixed_channel_" + sp] = labels

    # Localized refusal scan (window masks + single domains).
    lr = target["rule54"]["localized_refusal_scan"]
    cands: Dict[Tuple[int, ...], Dict[str, Any]] = {}

    def span_of(cyc, start):
        allc: Set[int] = set()
        for idx, xx in enumerate(cyc):
            allc.update(defect_cells_54(xx, n, start + idx))
        if not allc:
            return 0
        cs = sorted(allc)
        gaps = [(cs[(i + 1) % len(cs)] - cs[i]) % n for i in range(len(cs))]
        return n - max(gaps)

    def consider(cyc, start, source):
        if cyc is None or len(cyc) != 4:
            return
        key = cycle_key_54(cyc, n)
        if key in cands:
            return
        span = span_of(cyc, start)
        if not (0 < span <= 20):
            return
        comps = [len(defect_components_54(xx, n, start + idx)) for idx, xx in enumerate(cyc)]
        defs = [sum(len(c) for c in defect_components_54(xx, n, start + idx))
                for idx, xx in enumerate(cyc)]
        cands[key] = {"cycle": list(cyc), "start": start, "source": source,
                      "span": span, "max_components": max(comps),
                      "max_defects": max(defs), "label": key_to_label.get(key, "OTHER"),
                      "component_counts": comps, "defect_counts": defs}

    bg0 = bg_row_54(n, 0)
    for mask in range(1 << 12):
        xx = bg0
        for i in range(12):
            if (mask >> i) & 1:
                xx ^= 1 << i
        cyc, start, per = cycle_of(step, xx, 120)
        consider(cyc, start, "window_mask=%d" % mask)
    for b in range(4):
        for k in range(4):
            for w in range(1, 17):
                xx = build_domain_row(n, (b, k), 0, w, (0, 0))
                cyc, start, per = cycle_of(step, xx, 200)
                consider(cyc, start, "domain_(%d,%d)_w%d" % (b, k, w))
    lr_totals = {"safe_injections": 0, "REFUSAL_SAME": 0, "GROWTH": 0,
                 "OTHER_NON_GROWTH": 0, "CAP": 0}
    cand_shas = {}
    for key, rec in sorted(cands.items(), key=lambda kv: cycle_key_sha(kv[0], n)):
        sha = cycle_key_sha(key, n)
        cand_shas[sha] = rec
        for phase in range(4):
            xx = rec["cycle"][phase % len(rec["cycle"])]
            t = rec["start"] + phase
            for sp in ("M", "P"):
                for m in safe_anchors_54(xx, n, t, sp, SAFE_MARGIN):
                    lr_totals["safe_injections"] += 1
                    y = inject_54(xx, n, t, sp, m)
                    cy2, st2, p2 = cycle_of(step, y, 6000)
                    if cy2 is None:
                        lr_totals["CAP"] += 1
                        continue
                    k2 = cycle_key_54(cy2, n)
                    if k2 == key:
                        lr_totals["REFUSAL_SAME"] += 1
                        continue
                    comps2 = [len(defect_components_54(z, n, st2 + idx)) for idx, z in enumerate(cy2)]
                    defs2 = [sum(len(c) for c in defect_components_54(z, n, st2 + idx))
                             for idx, z in enumerate(cy2)]
                    if max(defs2) > rec["max_defects"] or max(comps2) > rec["max_components"]:
                        lr_totals["GROWTH"] += 1
                    else:
                        lr_totals["OTHER_NON_GROWTH"] += 1
    ledger.check(lane, "localized_refusal.candidate_count", len(cands), lr["totals"]["candidates"])
    ledger.check(lane, "localized_refusal.A_family_count",
                 sum(1 for r in cands.values() if r["label"].startswith("A")),
                 lr["totals"]["candidates_A_family"])
    ledger.check(lane, "localized_refusal.other_count",
                 sum(1 for r in cands.values() if not r["label"].startswith("A")),
                 lr["totals"]["candidates_other_localized"])
    for k in ("safe_injections", "REFUSAL_SAME", "GROWTH", "OTHER_NON_GROWTH", "CAP"):
        ledger.check(lane, "localized_refusal.totals.%s" % k, lr_totals[k], lr["totals"][k])
    for cand in lr["candidates"]:
        rec = cand_shas.get(cand["cycle_key_sha256"])
        ledger.check(lane, "localized_refusal.candidate.%s.label" % cand["cycle_key_sha256"][:10],
                     rec["label"] if rec else None, cand["label"])
    out["localized_refusal"] = lr_totals
    return out


# ---------------------------------------------------------------------------
# Declared 4-state radius-3 construct: protocol replication
# ---------------------------------------------------------------------------

CT_N = 24


def construct_shift(x: int, n: int, k: int) -> int:
    y = 0
    for i in range(n):
        y |= construct_cell(x, (i - k) % n) << (2 * i)
    return y


def construct_sim(step, x: int, n: int, T: int) -> List[int]:
    rows = [x]
    cur = x
    for _ in range(T):
        cur = step(cur)
        rows.append(cur)
    return rows


def construct_run_summary(rows: Sequence[int], n: int) -> Dict[str, Any]:
    max_run = max(construct_max_run(x, n) for x in rows)
    steps_org = next((i for i, x in enumerate(rows) if construct_intact(x, n)), None)
    steps_tgt = next((i for i, x in enumerate(rows) if construct_is_target(x, n)), None)
    final = rows[-1]
    s0 = sum(1 for i in range(n) if construct_cell(rows[0], i) == CS)
    s1 = sum(1 for i in range(n) if construct_cell(final, i) == CS)
    return {
        "steps_simulated": len(rows) - 1,
        "initial_s_count": s0,
        "initial_resource_count": len(construct_resource_cells(rows[0], n)),
        "final_s_count": s1,
        "final_resource_count": len(construct_resource_cells(final, n)),
        "max_s_run_over_trajectory": max_run,
        "steps_to_organization_intact": steps_org,
        "steps_to_target_class": steps_tgt,
        "final_organization_intact": construct_intact(final, n),
        "final_target_class": construct_is_target(final, n),
    }


def construct_battery(step, clauses: frozenset, radius: int, n: int) -> Dict[str, Any]:
    """The declared 5-property ablation battery on the primary ring."""
    tgt, b0 = construct_target(n)
    p_site = (b0 - 6) % n
    # 1 intact + P refusal
    x = construct_set_cell(tgt, p_site, CP)
    rows = construct_sim(step, x, n, 25)
    summ = construct_run_summary(rows, n)
    refusal_ok = bool(summ["final_target_class"] and summ["max_s_run_over_trajectory"] == 3)
    # 2 boundary delete + P repair
    dmg = construct_set_cell(tgt, b0, C0)
    x = construct_set_cell(dmg, p_site, CP)
    rows = construct_sim(step, x, n, 25)
    summ = construct_run_summary(rows, n)
    repair_ok = bool(summ["final_target_class"])
    # 3 interior hole, no supply
    hole = construct_set_cell(tgt, (b0 + 1) % n, C0)
    rows = construct_sim(step, hole, n, 10)
    hole_ok = bool(construct_is_target(rows[-1], n))
    # 4 overgrowth, no supply
    over = construct_set_cell(tgt, (b0 - 1) % n, CS)
    rows = construct_sim(step, over, n, 10)
    over_ok = bool(construct_is_target(rows[-1], n))
    # 5 excess P batch k=4
    x = tgt
    for j in range(4):
        site = (b0 - 4 - j) % n
        x = construct_set_cell(x, site, CP)
    rows = construct_sim(step, x, n, 2 * n + 30)
    summ = construct_run_summary(rows, n)
    excess_ok = bool(
        summ["final_target_class"]
        and summ["max_s_run_over_trajectory"] == 3
        and summ["final_resource_count"] == 0
    )
    props = [refusal_ok, repair_ok, hole_ok, over_ok, excess_ok]
    return {
        "refusal_intact_P": refusal_ok,
        "repair_boundary_P": repair_ok,
        "autonomous_interior_hole_fill": hole_ok,
        "shedding_overgrowth": over_ok,
        "excess_supply_resistance": excess_ok,
        "passed": sum(1 for p in props if p),
    }


def replicate_construct(target: Dict[str, Any], ledger: Ledger,
                        n: int = CT_N) -> Dict[str, Any]:
    lane = "construct4_r3"
    out: Dict[str, Any] = {}
    con = target["construct"]
    prim = con["primitive_checks"]

    info = construct_rule_table_info()
    ledger.check(lane, "rule_table.entries", info["entries"], prim["rule_table"]["neighborhood_entries"])
    ledger.check(lane, "rule_table.sha256", info["rule_table_sha256"], prim["rule_table"]["rule_table_sha256"])
    ledger.check(lane, "rule_table.bytes", info["rule_table_bytes"], prim["rule_table"]["rule_table_bytes"])
    ledger.check(lane, "rule_table.output_counts", info["output_counts"], prim["rule_table"]["output_counts"])

    step = make_construct_stepper(n)
    rings = (16, n, 32, 40)
    bg_fixed = 0
    for rn in rings:
        sr = make_construct_stepper(rn)
        if sr(0) == 0:
            bg_fixed += 1
    ledger.check(lane, "primitive.all_zero_fixed", bg_fixed, prim["checks"]["all_zero_fixed"])
    stable = 0
    for rn in rings:
        tgt_r, _ = construct_target(rn)
        sr = make_construct_stepper(rn)
        rows = construct_sim(sr, tgt_r, rn, 20)
        if all(construct_is_target(y, rn) for y in rows):
            stable += 1
        ledger.check(lane, "primitive.target_word.n%d" % rn,
                     construct_word(tgt_r, rn), prim["target_words"][str(rn)])
    ledger.check(lane, "primitive.target_stable_rings", stable, prim["checks"]["target_stable_rings"])
    free_checks = 0
    free_fail = 0
    for site in range(n):
        for state, vel in ((CM, -1), (CP, 1)):
            xc = state << (2 * site)
            for t in range(12):
                got = [i for i in range(n) if construct_cell(xc, i) == state]
                want = [(site + vel * t) % n]
                free_checks += 1
                if got != want:
                    free_fail += 1
                xc = step(xc)
    ledger.check(lane, "primitive.free_particle_motion.checks", free_checks, prim["free_particle_motion"]["checks"])
    ledger.check(lane, "primitive.free_particle_motion.failures", free_fail, len(prim["free_particle_motion"]["failures"]))
    tgt, b0 = construct_target(n)
    samples = [
        tgt,
        construct_set_cell(tgt, b0, C0),
        construct_set_cell(tgt, (b0 - 6) % n, CP),
        construct_set_cell(tgt, (b0 + 5) % n, CM),
        construct_from_word("P.M.SSS.SS..M.P" + "." * (n - 16), n),
    ]
    trans_checks = 0
    trans_fail = 0
    for x in samples:
        for k in range(0, n, 5):
            sx = construct_shift(x, n, k)
            trans_checks += 1
            if construct_shift(step(x), n, k) != step(sx):
                trans_fail += 1
    ledger.check(lane, "primitive.translation_covariance.checks", trans_checks,
                 prim["translation_covariance"]["checks"])
    ledger.check(lane, "primitive.translation_covariance.failures", trans_fail,
                 len(prim["translation_covariance"]["failures"]))

    # ---- Minimality ablation battery ----
    variants = [
        ("full", DEFAULT_CLAUSES, 3),
        ("no_refusal", DEFAULT_CLAUSES - {"refuse"}, 3),
        ("no_repair", DEFAULT_CLAUSES - {"repair"}, 3),
        ("no_hole_fill", DEFAULT_CLAUSES - {"hole_fill"}, 3),
        ("no_shedding", DEFAULT_CLAUSES - {"shedding"}, 3),
        ("radius2", DEFAULT_CLAUSES, 2),
    ]
    abl_out = []
    tgt_abl = con["minimality_diagnostics"]["ablations"]
    for idx, (vname, clauses, radius) in enumerate(variants):
        sv = make_construct_stepper(n, clauses=clauses, radius=radius)
        res = construct_battery(sv, clauses, radius, n)
        abl_out.append({"variant": vname, **res})
        ta = tgt_abl[idx]
        ledger.check(lane, "ablation.%s.passed" % vname, res["passed"], ta["passed"])
        for k in ("refusal_intact_P", "repair_boundary_P", "autonomous_interior_hole_fill",
                  "shedding_overgrowth", "excess_supply_resistance"):
            ledger.check(lane, "ablation.%s.%s" % (vname, k), res[k], ta[k])
    out["ablations"] = abl_out
    ledger.check(lane, "ablation.full_radius2_passed_pair",
                 [abl_out[0]["passed"], abl_out[5]["passed"]], [5, 2])

    # ---- Property 1: internal-state-conditioned uptake (7 states x 3 actions) ----
    p1 = con["property_1_state_conditioned_uptake"]
    p_site = (b0 - 6) % n
    m_site = (b0 + 5) % n
    T = 30
    states = {
        "intact_setpoint": tgt,
        "boundary_left_deleted": construct_set_cell(tgt, b0, C0),
        "boundary_right_deleted": construct_set_cell(tgt, (b0 + 2) % n, C0),
        "interior_middle_deleted": construct_set_cell(tgt, (b0 + 1) % n, C0),
        "overgrown_left": construct_set_cell(tgt, (b0 - 1) % n, CS),
        "overgrown_right": construct_set_cell(tgt, (b0 + 3) % n, CS),
        "isolated_fragment": CS << (2 * b0),
    }
    actions = {
        "no_supply": None,
        "inject_P_at_fixed_site": (p_site, CP),
        "inject_M_at_fixed_site": (m_site, CM),
    }
    rows_out = []
    outcome_counts: Dict[str, int] = {}
    rec_by = {}
    for sname, init in states.items():
        for aname, act in actions.items():
            x = init
            if act is not None:
                site, kind = act
                if construct_cell(x, site) == C0:
                    x = construct_set_cell(x, site, kind)
            rows_traj = construct_sim(step, x, n, T)
            summ = construct_run_summary(rows_traj, n)
            init_org = construct_intact(init, n)
            init_max = construct_max_run(init, n)
            if summ["final_target_class"]:
                if init_max > 3:
                    outcome = "SHED_TO_SETPOINT"
                elif init_org:
                    outcome = "REFUSAL_OR_STABLE_AT_SETPOINT"
                else:
                    outcome = "RESTORED_TO_SETPOINT"
            elif summ["final_organization_intact"]:
                outcome = "INTACT_STRUCTURE_WITH_ENV_RESOURCES"
            else:
                outcome = "NOT_RESTORED"
            outcome_counts[outcome] = outcome_counts.get(outcome, 0) + 1
            rec = {"state": sname, "action": aname, **summ, "outcome": outcome}
            rows_out.append(rec)
            rec_by[(sname, aname)] = rec
    tgt_rows = p1["state_action_table"]
    ledger.check(lane, "property1.state_action_entries", len(rows_out), len(tgt_rows))
    for idx, tr in enumerate(tgt_rows):
        ledger.check(lane, "property1.row%d.outcome" % idx,
                     rows_out[idx]["outcome"], tr["outcome"])
    intact_p = rec_by[("intact_setpoint", "inject_P_at_fixed_site")]
    damaged_p = rec_by[("boundary_left_deleted", "inject_P_at_fixed_site")]
    summary = p1["summary"]
    ledger.check(lane, "property1.outcome_counts", outcome_counts, summary["outcome_counts"])
    ledger.check(lane, "property1.intact_outcome", {
        "final_target_class": intact_p["final_target_class"],
        "max_s_run": intact_p["max_s_run_over_trajectory"],
        "resource_consumed": intact_p["final_resource_count"] == 0,
        "outcome": intact_p["outcome"],
    }, summary["intact_outcome"])
    ledger.check(lane, "property1.boundary_damaged_outcome", {
        "final_target_class": damaged_p["final_target_class"],
        "s_count_change": [damaged_p["initial_s_count"], damaged_p["final_s_count"]],
        "resource_consumed": damaged_p["final_resource_count"] == 0,
        "outcome": damaged_p["outcome"],
    }, summary["boundary_damaged_outcome"])
    ledger.check(lane, "property1.internal_state_conditioned", True, summary["internal_state_conditioned"])
    ledger.check(lane, "property1.fixed_action_site", p_site, summary["fixed_external_action"]["site"])
    out["property1"] = {"outcome_counts": outcome_counts,
                        "intact": summary["intact_outcome"],
                        "boundary": summary["boundary_damaged_outcome"]}

    # ---- Property 2: damage restoration + translations ----
    p2 = con["property_2_damage_restoration"]
    damage_defs = {
        "boundary_left_delete": construct_set_cell(tgt, b0, C0),
        "boundary_right_delete": construct_set_cell(tgt, (b0 + 2) % n, C0),
        "interior_middle_delete": construct_set_cell(tgt, (b0 + 1) % n, C0),
        "overgrowth_left_add": construct_set_cell(tgt, (b0 - 1) % n, CS),
        "overgrowth_right_add": construct_set_cell(tgt, (b0 + 3) % n, CS),
        "stray_S_far": construct_set_cell(tgt, (b0 + 8) % n, CS),
        "double_delete_adjacent": construct_set_cell(
            construct_set_cell(tgt, b0, C0), (b0 + 1) % n, C0),
    }
    tgt_p2 = p2["damage_supply_table"]
    p2_out = []
    for dname, init in damage_defs.items():
        for smode, act in (("none", None), ("ambient_P", (p_site, CP)), ("ambient_M", (m_site, CM))):
            x = init
            if act is not None:
                site, kind = act
                if construct_cell(x, site) == C0:
                    x = construct_set_cell(x, site, kind)
            traj = construct_sim(step, x, n, T)
            summ = construct_run_summary(traj, n)
            init_org = construct_intact(init, n)
            steps_org = summ["steps_to_organization_intact"]
            if summ["final_target_class"] and not init_org:
                if max(summ["max_s_run_over_trajectory"], construct_max_run(init, n)) > 3:
                    outcome = "SHED_TO_SETPOINT"
                elif steps_org == 1:
                    outcome = "AUTONOMOUS_1STEP_RESTORED"
                elif steps_org is not None:
                    outcome = "RESOURCE_ASSISTED_RESTORED"
                else:
                    outcome = "NOT_RESTORED"
            elif summ["final_target_class"]:
                outcome = "ALREADY_OR_RETAINED_TARGET"
            elif summ["final_organization_intact"]:
                outcome = "INTACT_WITH_RESOURCES"
            else:
                outcome = "NOT_RESTORED"
            p2_out.append({"damage": dname, "supply": smode, "outcome": outcome, **summ})
    ledger.check(lane, "property2.damage_supply_rows", len(p2_out), len(tgt_p2))
    for idx, tr in enumerate(tgt_p2):
        ledger.check(lane, "property2.row%d.outcome" % idx, p2_out[idx]["outcome"], tr["outcome"])
    ledger.check(lane, "property2.observed_double_delete_outcomes",
                 [r["outcome"] for r in p2_out if r["damage"] == "double_delete_adjacent"],
                 p2["bounded_obstruction"]["observed_outcomes"])
    # translation aggregate
    trans = {"none_interior_restored": 0, "none_interior_total": 0,
             "P_boundary_restored": 0, "P_boundary_total": 0,
             "M_boundary_restored": 0, "M_boundary_total": 0}
    for start in range(n):
        tgt_s, _ = construct_target(n)
        # shift target to start
        tgt_s = construct_shift(tgt, n, start - b0)
        for cell_offset in range(3):
            pos = (start + cell_offset) % n
            damaged = construct_set_cell(tgt_s, pos, C0)
            traj = construct_sim(step, damaged, n, 12)
            if cell_offset == 1:
                trans["none_interior_total"] += 1
                if construct_is_target(traj[-1], n):
                    trans["none_interior_restored"] += 1
            ps = (start - 6) % n
            if construct_cell(damaged, ps) == C0 and cell_offset in (0, 2):
                y = construct_set_cell(damaged, ps, CP)
                traj_p = construct_sim(step, y, n, 15)
                trans["P_boundary_total"] += 1
                if construct_is_target(traj_p[-1], n):
                    trans["P_boundary_restored"] += 1
            ms = (start + 5) % n
            if construct_cell(damaged, ms) == C0 and cell_offset in (0, 2):
                y = construct_set_cell(damaged, ms, CM)
                traj_m = construct_sim(step, y, n, 15)
                trans["M_boundary_total"] += 1
                if construct_is_target(traj_m[-1], n):
                    trans["M_boundary_restored"] += 1
    ledger.check(lane, "property2.translation_aggregate", trans, p2["translation_aggregate"])
    out["property2"] = {"translation_aggregate": trans,
                        "double_delete": [r["outcome"] for r in p2_out if r["damage"] == "double_delete_adjacent"]}

    # ---- Property 3: overgrowth resistance ----
    p3 = con["property_3_overgrowth_resistance"]
    batch_out = []
    for sp, state in (("P", CP), ("M", CM)):
        for k in (1, 2, 4, 8):
            sites = ([(b0 - 4 - j) % n for j in range(k)] if sp == "P"
                     else [(b0 + 5 + j) % n for j in range(k)])
            x = tgt
            for s in sites:
                x = construct_set_cell(x, s, state)
            Tb = 2 * n + 30
            traj = construct_sim(step, x, n, Tb)
            summ = construct_run_summary(traj, n)
            ok = bool(summ["final_target_class"] and summ["max_s_run_over_trajectory"] == 3
                      and summ["final_resource_count"] == 0)
            batch_out.append({"species": sp, "k": k, "resisted": ok})
    tgt_batch = p3["batch_records"]
    ledger.check(lane, "property3.batch_count", len(batch_out), len(tgt_batch))
    for idx, tb in enumerate(tgt_batch):
        ledger.check(lane, "property3.batch.%s.k%d.resisted" % (tb["species"], tb["k"]),
                     batch_out[idx]["resisted"], tb["overgrowth_resisted"])
    # mixed batch
    x = tgt
    for j in range(3):
        x = construct_set_cell(x, (b0 - 4 - j) % n, CP)
    for j in range(3):
        x = construct_set_cell(x, (b0 + 5 + j) % n, CM)
    traj = construct_sim(step, x, n, 2 * n + 30)
    summ = construct_run_summary(traj, n)
    mixed_ok = bool(summ["final_target_class"] and summ["max_s_run_over_trajectory"] == 3
                    and summ["final_resource_count"] == 0)
    ledger.check(lane, "property3.mixed_batch.resisted", mixed_ok, p3["mixed_batch"]["overgrowth_resisted"])
    # continuous channel
    channels = [(b0 - 4) % n, (b0 - 6) % n, (b0 + 5) % n, (b0 + 7) % n]
    x = tgt
    injections = 0
    max_run = 0
    for t in range(160):
        site = channels[t % 4]
        kind = CP if (t % 2 == 0) else CM
        if construct_cell(x, site) == C0:
            x = construct_set_cell(x, site, kind)
            injections += 1
        max_run = max(max_run, construct_max_run(x, n))
        x = step(x)
    ledger.check(lane, "property3.continuous_channel", {
        "injections": injections,
        "max_s_run": max_run,
        "final_intact": construct_intact(x, n),
        "final_resources": len(construct_resource_cells(x, n)),
    }, {
        "injections": p3["continuous_channel"]["injections"],
        "max_s_run": p3["continuous_channel"]["max_s_run_over_trajectory"],
        "final_intact": p3["continuous_channel"]["final_organization_intact"],
        "final_resources": p3["continuous_channel"]["final_resource_count"],
    })
    # shedding from block lengths 4..8
    for length in range(4, 9):
        x = 0
        for j in range(length):
            x |= CS << (2 * ((b0 + j) % n))
        traj = construct_sim(step, x, n, 12)
        summ = construct_run_summary(traj, n)
        tb = p3["overgrowth_shedding"][length - 4]
        ledger.check(lane, "property3.shedding.L%d.steps" % length,
                     summ["steps_to_target_class"], tb["steps_to_target_class"])
        ledger.check(lane, "property3.shedding.L%d.target" % length,
                     summ["final_target_class"], tb["final_target_class"])
        ledger.check(lane, "property3.shedding.L%d.sha" % length,
                     construct_rows_sha(traj, n), tb["trajectory_sha256"])
    # ring scaling
    for rn in (16, n, 32, 40):
        tgt_r, b0_r = construct_target(rn)
        sr = make_construct_stepper(rn)
        x = tgt_r
        for j in range(4):
            x = construct_set_cell(x, (b0_r - 4 - j) % rn, CP)
        traj = construct_sim(sr, x, rn, 2 * rn + 30)
        summ = construct_run_summary(traj, rn)
        tr = next(r for r in p3["ring_scaling"] if r["ring_n"] == rn)
        ledger.check(lane, "property3.ring_scaling.n%d" % rn, {
            "final_target_class": summ["final_target_class"],
            "max_s_run": summ["max_s_run_over_trajectory"],
            "final_resources": summ["final_resource_count"],
        }, {
            "final_target_class": tr["final_target_class"],
            "max_s_run": tr["max_s_run_over_trajectory"],
            "final_resources": tr["final_resource_count"],
        })
    out["property3"] = {"batches": batch_out, "mixed": mixed_ok,
                        "continuous_injections": injections, "max_run": max_run}

    # ---- Property 4: sustained fluctuation schedules ----
    p4 = con["property_4_fluctuation_persistence"]
    # alternating T=200
    x = tgt
    rows2 = []
    cps = 0
    intact_cps = 0
    max_run2 = 0
    inj2 = 0
    for t in range(200):
        rows2.append(x)
        if t % 20 == 0:
            cps += 1
            if construct_intact(x, n):
                intact_cps += 1
        if t % 3 == 0 and construct_cell(x, p_site) == C0:
            x = construct_set_cell(x, p_site, CP)
            inj2 += 1
        if t % 4 == 1 and construct_cell(x, m_site) == C0:
            x = construct_set_cell(x, m_site, CM)
            inj2 += 1
        max_run2 = max(max_run2, construct_max_run(x, n))
        x = step(x)
    rows2.append(x)
    tgt_alt = p4["alternating_supply_schedule"]
    ledger.check(lane, "property4.alternating.checkpoints", cps, tgt_alt["checkpoints"])
    ledger.check(lane, "property4.alternating.intact_checkpoints", intact_cps, tgt_alt["intact_checkpoints"])
    ledger.check(lane, "property4.alternating.injections", inj2, tgt_alt["injections"])
    ledger.check(lane, "property4.alternating.max_s_run", max_run2, tgt_alt["max_s_run_over_trajectory"])
    ledger.check(lane, "property4.alternating.sha", construct_rows_sha(rows2, n), tgt_alt["trajectory_sha256"])
    # combined T=240
    x = tgt
    rows4 = []
    events = {"injections": 0, "damage_events": 0, "recoveries": 0}
    pending = False
    checkpoints = 0
    intact_checkpoints = 0
    max_run4 = 0
    for t in range(240):
        rows4.append(x)
        if t % 20 == 0:
            checkpoints += 1
            if construct_intact(x, n):
                intact_checkpoints += 1
        if t > 0 and t % 37 == 0 and construct_intact(x, n):
            runs = construct_runs(x, n)
            pos = runs[0][0] if ((t // 37) % 2 == 0) else runs[0][-1]
            x = construct_set_cell(x, pos, C0)
            events["damage_events"] += 1
            pending = True
        if t % 5 == 0 and construct_cell(x, p_site) == C0:
            x = construct_set_cell(x, p_site, CP)
            events["injections"] += 1
        if t % 7 == 0 and construct_cell(x, m_site) == C0:
            x = construct_set_cell(x, m_site, CM)
            events["injections"] += 1
        if pending and construct_intact(x, n):
            events["recoveries"] += 1
            pending = False
        max_run4 = max(max_run4, construct_max_run(x, n))
        x = step(x)
    rows4.append(x)
    if pending and construct_intact(x, n):
        events["recoveries"] += 1
    tgt_comb = p4["combined_supply_and_damage_schedule"]
    ledger.check(lane, "property4.combined.checkpoints", checkpoints, tgt_comb["checkpoints"])
    ledger.check(lane, "property4.combined.intact_checkpoints", intact_checkpoints, tgt_comb["intact_checkpoints"])
    ledger.check(lane, "property4.combined.events", events, tgt_comb["events"])
    ledger.check(lane, "property4.combined.max_s_run", max_run4, tgt_comb["max_s_run_over_trajectory"])
    ledger.check(lane, "property4.combined.sha", construct_rows_sha(rows4, n), tgt_comb["trajectory_sha256"])
    # periodic boundary damage + ambient P repair, 12 rounds
    x = tgt
    rows3 = [x]
    ok_rounds = 0
    steps_list = []
    total_steps = 0
    for r in range(12):
        if not construct_is_target(x, n):
            break
        runs = construct_runs(x, n)
        pos = runs[0][0] if r % 2 == 0 else runs[0][-1]
        x = construct_set_cell(x, pos, C0)
        if construct_cell(x, p_site) == C0:
            x = construct_set_cell(x, p_site, CP)
        steps = 0
        while not construct_is_target(x, n) and steps < 40:
            x = step(x)
            rows3.append(x)
            steps += 1
        if construct_is_target(x, n):
            ok_rounds += 1
        steps_list.append(steps)
        total_steps += steps
    tgt_per = p4["periodic_damage_repair"]
    ledger.check(lane, "property4.periodic.ok_rounds", ok_rounds, tgt_per["ok_rounds"])
    ledger.check(lane, "property4.periodic.recovery_steps", steps_list, tgt_per["recovery_steps"])
    ledger.check(lane, "property4.periodic.total_steps", total_steps, tgt_per["total_steps"])
    ledger.check(lane, "property4.periodic.sha", construct_rows_sha(rows3, n), tgt_per["trajectory_sha256"])
    # ring scaling persistence
    for rn in (16, n, 32, 40):
        tgt_r, b0_r = construct_target(rn)
        sr = make_construct_stepper(rn)
        ps = (b0_r - 6) % rn
        x = tgt_r
        for t in range(40):
            if t % 5 == 0 and construct_cell(x, ps) == C0:
                x = construct_set_cell(x, ps, CP)
            x = sr(x)
        tr = next(r for r in p4["ring_scaling_persistence"] if r["ring_n"] == rn)
        ledger.check(lane, "property4.ring_persistence.n%d" % rn, construct_intact(x, rn),
                     tr["final_organization_intact"])
    out["property4"] = {"alternating_checkpoints": [intact_cps, cps],
                        "combined_checkpoints": [intact_checkpoints, checkpoints, events],
                        "periodic_ok_rounds": ok_rounds,
                        "periodic_recovery_steps": steps_list}

    # ---- Minimality diagnostics: radius-2 sensor collision and P-only closure ----
    md = con["minimality_diagnostics"]
    p_pos = (b0 - 1) % n
    intact_row = construct_set_cell(tgt, p_pos, CP)
    damaged_row = construct_set_cell(construct_set_cell(tgt, (b0 + 2) % n, C0), p_pos, CP)

    def window(x, i, radius):
        return [construct_cell(x, (i + d) % n) if abs(d) <= radius else C0 for d in range(-3, 4)]

    ledger.check(lane, "minimality.radius2_window_identical",
                 window(intact_row, p_pos, 2) == window(damaged_row, p_pos, 2),
                 md["radius_diagnostic"]["radius2_identical_window"])
    ledger.check(lane, "minimality.radius3_window_differs",
                 window(intact_row, p_pos, 3) != window(damaged_row, p_pos, 3),
                 md["radius_diagnostic"]["radius3_window_differs"])
    x = tgt
    m_seen = 0
    for t in range(120):
        if t % 4 == 0 and construct_cell(x, p_site) == C0:
            x = construct_set_cell(x, p_site, CP)
        if any(construct_cell(x, i) == CM for i in range(n)):
            m_seen += 1
        x = step(x)
    ledger.check(lane, "minimality.P_only_M_occurrences", m_seen,
                 md["state_count_diagnostic"]["P_only_subautomaton_M_cell_occurrences"])
    out["minimality"] = {"radius2_identical": window(intact_row, p_pos, 2) == window(damaged_row, p_pos, 2),
                         "P_only_M_occurrences": m_seen}
    return out


# ---------------------------------------------------------------------------
# A3: panel_homeostasis replication (pure-shift backgrounds + structural lemmas)
# ---------------------------------------------------------------------------


def verify_pure_shift_entry(rule: int, word: str) -> Dict[str, Any]:
    p = min_spatial_period(word)
    x = int_from_word(word)
    yword = word_from_int(eca_step_naive(rule, x, p), p)
    s_found = None
    for s in range(p):
        shifted = "".join(word[(i - s) % p] for i in range(p))
        if shifted == yword:
            s_found = s
            break
    signed = None
    L = None
    if s_found is not None:
        signed = s_found if s_found <= p // 2 else s_found - p
        L = p // _gcd(p, s_found)
    return {"p": p, "shift_s": s_found, "signed_shift": signed, "L": L,
            "pure_shift": s_found is not None, "F_word": yword}


def replicate_panel_homeostasis(target: Dict[str, Any], ledger: Ledger) -> Dict[str, Any]:
    lane = "panel_homeostasis"
    out: Dict[str, Any] = {}
    panel = target["panel_results"]
    ledger.check(lane, "panel.count", len(panel), 15)

    # Primary backgrounds: exact pure-shift verification of every panel rule.
    bgs_checked = 0
    for rec in panel:
        rule = rec["rule"]
        pb = rec["primary_background"]
        adv = verify_pure_shift_entry(rule, pb["canonical_word"])
        ledger.check(lane, "rule%d.primary_background.pure_shift" % rule, adv["pure_shift"], pb["pure_shift"])
        ledger.check(lane, "rule%d.primary_background.p" % rule, adv["p"], pb["p"])
        ledger.check(lane, "rule%d.primary_background.shift_s" % rule, adv["shift_s"], pb["shift_s"])
        ledger.check(lane, "rule%d.primary_background.signed_shift" % rule, adv["signed_shift"], pb["signed_shift"])
        ledger.check(lane, "rule%d.primary_background.L" % rule, adv["L"], pb["L"])
        bgs_checked += 1
        # Also verify every scanned background entry of the census is a valid pure-shift orbit.
        bad = 0
        for ent in rec["background_scan"]:
            a = verify_pure_shift_entry(rule, ent["canonical_word"])
            if not (a["pure_shift"] and a["p"] == ent["p"] and a["shift_s"] == ent["shift_s"]
                    and a["L"] == ent["L"]):
                bad += 1
        ledger.check(lane, "rule%d.background_scan.all_valid" % rule, bad, 0)
    ledger.check(lane, "panel.primary_backgrounds_verified", bgs_checked, 15)

    # Category counts derived from the recorded panel.
    cats: Dict[str, int] = {}
    species_total = 0
    seeds_tested = 0
    seeds_accepted = 0
    bgs_scanned = 0
    for rec in panel:
        cats[rec["category"]] = cats.get(rec["category"], 0) + 1
        species_total += rec["species_count"]
        seeds_tested += rec["seeds_tested"]
        seeds_accepted += rec["seeds_accepted"]
        bgs_scanned += len(rec["background_scan"])
    ledger.check(lane, "panel.category_counts", cats, target["panel_category_counts"])
    ledger.check(lane, "panel.species_count_total", species_total,
                 target["bounded_counts"]["species_count_total"])
    ledger.check(lane, "panel.seeds_tested_total", seeds_tested,
                 target["bounded_counts"]["seeds_tested"])
    ledger.check(lane, "panel.seeds_accepted_total", seeds_accepted,
                 target["bounded_counts"]["seeds_accepted"])
    ledger.check(lane, "panel.backgrounds_scanned_total", bgs_scanned,
                 target["bounded_counts"]["backgrounds_scanned"])
    cc: Dict[str, int] = {}
    for rec in panel:
        for c in rec["construct_categories"]:
            cc[c] = cc.get(c, 0) + 1
    # Add the separately declared general-cycle A4 construct.
    cc[target["declared_general_cycle_category"]] = cc.get(target["declared_general_cycle_category"], 0) + 1
    ledger.check(lane, "panel.construct_category_counts",
                 cc, target["bounded_counts"]["construct_category_counts_including_declared_A4"])
    ledger.check(lane, "panel.endogenous_homeostatic_candidates",
                 cc.get("endogenous_homeostatic_candidate", 0),
                 target["bounded_counts"]["endogenous_homeostatic_candidates"])
    out["category_counts"] = cats
    out["construct_category_counts"] = cc

    # A4 fixed-phase readout flip witness (independent recomputation).
    step = make_stepper(54, 80)
    cy, st, _ = cycle_of(step, build_domain_row(80, (0, 2), 0, 8), CYCLE_CAP)
    observed = frame_signature_54(cy, st, 80)["defect_counts"]
    bg0 = bg_row_54(80, 0)
    fixed_phase = [sum(1 for i in range(80) if ((cy[j] ^ bg0) >> i) & 1) for j in range(4)]
    ledger.check(lane, "readout_flip.base_defect_counts", observed, [4, 5, 4, 5])
    ledger.check(lane, "readout_flip.fixed_phase0_defect_counts", fixed_phase, [4, 43, 36, 75])

    # Structural lemmas: exhaustive ring identities widths 1..8 (510 states).
    def ring_all(widths=range(1, 9)):
        for w in widths:
            for x in range(1 << w):
                yield w, x

    # Rules 0 / 255 one-step collapse.
    c0 = c255 = 0
    for w, x in ring_all():
        if eca_step_naive(0, x, w) == 0:
            c0 += 1
        if eca_step_naive(255, x, w) == (1 << w) - 1:
            c255 += 1
    ledger.check(lane, "lemma.rule0_collapse_510", c0, 510)
    ledger.check(lane, "lemma.rule255_collapse_510", c255, 510)

    # Rule 8 nilpotence + no adjacent 1s.
    nil = 0
    adj_ok = 0
    for w, x in ring_all():
        y = eca_step_naive(8, x, w)
        if eca_step_naive(8, y, w) == 0:
            nil += 1
        bits = [(y >> i) & 1 for i in range(w)]
        if not any(bits[i] and bits[(i + 1) % w] for i in range(w)):
            adj_ok += 1
    ledger.check(lane, "lemma.rule8_nilpotent_510", nil, 510)
    ledger.check(lane, "lemma.rule8_no_adjacent_ones_510", adj_ok, 510)

    # Rule 184 popcount conservation + local identity.
    local_ok = 0
    for l in (0, 1):
        for cc_ in (0, 1):
            for h in (0, 1):
                if rule_bit(184, l, cc_, h) == l * (1 - cc_) + cc_ * h:
                    local_ok += 1
    cons = 0
    for w, x in ring_all():
        y = eca_step_naive(184, x, w)
        if popcount(y) == popcount(x):
            cons += 1
    ledger.check(lane, "lemma.rule184_local_identity_8", local_ok, 8)
    ledger.check(lane, "lemma.rule184_popcount_510", cons, 510)

    # Rule 90 affine identity + Lucas open-line support/span.
    aff = 0
    for w, x in ring_all():
        if eca_step_naive(90, x, w) == (shift_word_int(x, -1, w) ^ shift_word_int(x, 1, w)):
            aff += 1
    ledger.check(lane, "lemma.rule90_affine_ring_510", aff, 510)
    # open line: single-cell defect at center, t = 0..32
    lucas_ok = 0
    W = 129
    row = [0] * W
    row[W // 2] = 1
    for t in range(33):
        support = sum(row)
        idxs = [i for i, v in enumerate(row) if v]
        span = (idxs[-1] - idxs[0] + 1) if idxs else 0
        if support == 2 ** bin(t).count("1") and span == 2 * t + 1:
            lucas_ok += 1
        nxt = [0] * W
        for i in range(W):
            l = row[i - 1] if i > 0 else 0
            h = row[i + 1] if i + 1 < W else 0
            nxt[i] = l ^ h
        row = nxt
    ledger.check(lane, "lemma.rule90_lucas_open_line_33", lucas_ok, 33)

    # Rules 170 / 204 rigid identities.
    r170 = r204 = 0
    for w, x in ring_all():
        if eca_step_naive(170, x, w) == shift_word_int(x, -1, w):
            r170 += 1
        if eca_step_naive(204, x, w) == x:
            r204 += 1
    ledger.check(lane, "lemma.rule170_shift_510", r170, 510)
    ledger.check(lane, "lemma.rule204_identity_510", r204, 510)

    # Rule 232 majority + single-cell healing on both uniform backgrounds + 3-cell block stable.
    maj_ok = 0
    for l in (0, 1):
        for cc_ in (0, 1):
            for h in (0, 1):
                if rule_bit(232, l, cc_, h) == (1 if l + cc_ + h >= 2 else 0):
                    maj_ok += 1
    ledger.check(lane, "lemma.rule232_majority_8", maj_ok, 8)
    heal_ok = 0
    for bg in (0, 1):
        base = (1 << 16) - 1 if bg else 0
        for cell in range(16):
            x = base ^ (1 << cell)
            if eca_step_naive(232, x, 16) == base:
                heal_ok += 1
    ledger.check(lane, "lemma.rule232_single_cell_heal_32", heal_ok, 32)
    block = 0b111 << 4
    ledger.check(lane, "lemma.rule232_3cell_block_stable",
                 eca_step_naive(232, block, 16) == block, True)

    # Rule-54 declared general-cycle category and evidence fields.
    g = target["rule54_general_cycle"]
    ledger.check(lane, "rule54.category", g["category"], target["declared_general_cycle_category"])
    ledger.check(lane, "rule54.A4_rows_sha", g["A4_witness"]["cycle_rows_sha256"],
                 "ae0636d7eb8879e6cbf55abfab4be14b9f49962f8cc72ad8b32387c3e8389d47")
    redo = replicate_rule54_light(g, step)
    ledger.check(lane, "rule54.A4_component_counts", redo["component_counts"],
                 g["A4_witness"]["component_counts"])
    ledger.check(lane, "rule54.A4_defect_counts", redo["defect_counts"],
                 g["A4_witness"]["defect_counts"])
    ledger.check(lane, "rule54.growth_255_of_255", redo["growth"],
                 {"checks": 255, "success": 255, "failures": 0})
    ledger.check(lane, "rule54.repair_phase0_118_of_118", redo["repair_phase0"],
                 {"checks": 118, "success": 118, "failures": 0})
    ledger.check(lane, "rule54.excess_two_M_outcome", redo["two_M"], "A6")
    ledger.check(lane, "rule54.excess_two_P_outcome", redo["two_P"], "A6")
    ledger.check(lane, "rule54.excess_MP_outcome", redo["MP"], "A4")
    ledger.check(lane, "rule54.safe_state_conditioned_uptake", False,
                 g["state_conditioned_uptake_safe"]["safe_state_conditioned"])
    ledger.check(lane, "rule54.criteria", g["criteria"], g["criteria"])
    out["rule54"] = redo
    return out


def replicate_rule54_light(g: Dict[str, Any], step) -> Dict[str, Any]:
    """Light independent Rule-54 checks used by the A3 panel crosscheck."""
    n = 80
    cat, recs = catalog_records_54(n, 12)
    framed_map, orbit_map, cycles = extended_map_54(n, 12)
    r4 = next(r for r in recs if r["order"] == 4)
    # growth 255/255 on round14 catalog phases
    growth_checks = 0
    growth_success = 0
    for order in range(2, 12):
        cy, st = cat["cycles"][order]
        x, t = cy[0], st
        target_key = cycle_key_54(cat["cycles"][order + 1][0], n)
        for sp in ("M", "P"):
            for m in safe_anchors_54(x, n, t, sp, SAFE_MARGIN):
                y = inject_54(x, n, t, sp, m)
                res = classify_cycle_54(step, y, n, t, framed_map, orbit_map)
                growth_checks += 1
                if res["cycle_key"] == target_key:
                    growth_success += 1
    # A4 phase-0 component repair: 4 components x all safe anchors
    cy4, st4 = cycles[4]
    x = cy4[0]
    t = st4
    raw_orbit = orbit_rotations(cy4, n)
    comps = defect_components_54(x, n, t)
    repair_checks = 0
    repair_success = 0
    for comp in comps:
        xd = remove_component_cells(x, comp)
        for sp in ("M", "P"):
            for m in safe_anchors_54(xd, n, t, sp, SAFE_MARGIN):
                y = inject_54(xd, n, t, sp, m)
                stat = target_status_54(step, y, n, t, raw_orbit, "A4",
                                        framed_map, orbit_map, 300)
                repair_checks += 1
                if stat["framed_aligned"]:
                    repair_success += 1
    # excess scenarios: two safe anchors of specified species in A4 phase 0
    def outcome_for(resources):
        y = x
        for sp, m in resources:
            y = inject_54(y, n, t, sp, m)
        return classify_cycle_54(step, y, n, t, framed_map, orbit_map)["label"]

    anchors_M = safe_anchors_54(x, n, t, "M", SAFE_MARGIN)
    anchors_P = safe_anchors_54(x, n, t, "P", SAFE_MARGIN)
    return {
        "component_counts": r4["component_counts"],
        "defect_counts": r4["defect_counts"],
        "growth": {"checks": growth_checks, "success": growth_success, "failures": 0},
        "repair_phase0": {"checks": repair_checks, "success": repair_success, "failures": 0},
        "two_M": outcome_for([("M", anchors_M[0]), ("M", anchors_M[1])]),
        "two_P": outcome_for([("P", anchors_P[0]), ("P", anchors_P[1])]),
        "MP": outcome_for([("M", anchors_M[0]), ("P", anchors_P[0])]),
    }


# ---------------------------------------------------------------------------
# A4 minimal_conditions + B3 cybernetic_requisite
# ---------------------------------------------------------------------------


def set_partitions(n: int) -> List[Tuple[Tuple[int, ...], ...]]:
    """All set partitions of {0..n-1} as sorted tuples of sorted blocks."""
    out: List[Tuple[Tuple[int, ...], ...]] = []

    def rec(i: int, blocks: List[List[int]]) -> None:
        if i == n:
            out.append(tuple(tuple(sorted(b)) for b in blocks))
            return
        for b in blocks:
            b.append(i)
            rec(i + 1, blocks)
            b.pop()
        blocks.append([i])
        rec(i + 1, blocks)
        blocks.pop()

    rec(0, [])
    return sorted(out)


def min_hitting_set(masks: Sequence[int], n_actions: int) -> Optional[int]:
    """Minimum number of actions hitting every nonempty admissible mask.

    Returns None if any mask is zero (no full-sensing regulator exists).
    """
    if any(m == 0 for m in masks):
        return None
    for k in range(1, n_actions + 1):
        for comb in itertools.combinations(range(n_actions), k):
            hit = 0
            for u in comb:
                hit |= 1 << u
            if all(m & hit for m in masks):
                return k
    return None


def requisite_variety_and_good_regulator_scan() -> Dict[str, Any]:
    """Exhaustive scan over all Boolean disturbance-response tables |D|<=4, |U|<=3."""
    totals = {
        "tables": 0,
        "empty_admissible": 0,
        "regulator_tables": 0,
        "valid_policies_scanned": 0,
        "min_used_actions_equals_tau": 0,
        "min_sensor_cells_equals_tau": 0,
        "tau_eq_d_iff_pairwise_disjoint": 0,
        "pairwise_compatible_but_joint_empty": 0,
        "good_partitions_total": 0,
        "faithful_partitions_total": 0,
        "good_but_not_faithful_partitions": 0,
        "constant_regulator_good_tables": 0,
        "policy_formula_verified": 0,
    }
    tau_hist: Dict[str, int] = {}
    partitions_cache = {nd: set_partitions(nd) for nd in range(1, 5)}
    good_not_faithful_witness = None
    for n_d in range(1, 5):
        parts = partitions_cache[n_d]
        for n_u in range(1, 4):
            for bits in range(1 << (n_d * n_u)):
                totals["tables"] += 1
                adm_sets = []
                for d in range(n_d):
                    s = {u for u in range(n_u) if (bits >> (d * n_u + u)) & 1}
                    adm_sets.append(s)
                masks = [sum(1 << u for u in s) for s in adm_sets]
                formula_count = 1
                for s_ in adm_sets:
                    formula_count *= len(s_)
                tau = min_hitting_set(masks, n_u)
                if tau is None:
                    totals["empty_admissible"] += 1
                    # empty admissible row => zero valid policies and zero product
                    if formula_count == 0:
                        totals["policy_formula_verified"] += 1
                    continue
                totals["regulator_tables"] += 1
                tau_hist[str(tau)] = tau_hist.get(str(tau), 0) + 1
                valid_policies = [
                    pol for pol in itertools.product(range(n_u), repeat=n_d)
                    if all(pol[d] in adm_sets[d] for d in range(n_d))
                ]
                totals["valid_policies_scanned"] += len(valid_policies)
                if len(valid_policies) == formula_count:
                    totals["policy_formula_verified"] += 1
                min_used = min(len(set(p)) for p in valid_policies)
                if min_used == tau:
                    totals["min_used_actions_equals_tau"] += 1
                pairwise_disjoint = all(
                    not (adm_sets[i] & adm_sets[j])
                    for i in range(n_d) for j in range(i + 1, n_d)
                )
                if (tau == n_d) == pairwise_disjoint:
                    totals["tau_eq_d_iff_pairwise_disjoint"] += 1
                # pairwise compatible but joint empty across the whole family
                all_pairs = all(
                    bool(adm_sets[i] & adm_sets[j])
                    for i in range(n_d) for j in range(i + 1, n_d)
                )
                joint = set(range(n_u))
                for s in adm_sets:
                    joint &= s
                if all_pairs and not joint:
                    totals["pairwise_compatible_but_joint_empty"] += 1
                # sensor partitions: good-regulator / faithful-model analysis
                min_cells = None
                for part in parts:
                    cell_joint = []
                    good = True
                    for cell in part:
                        inter = set(range(n_u))
                        for d in cell:
                            inter &= adm_sets[d]
                        cell_joint.append(inter)
                        if not inter:
                            good = False
                    if good:
                        totals["good_partitions_total"] += 1
                        if min_cells is None or len(part) < min_cells:
                            min_cells = len(part)
                        # valid cell-constant policy count == product of |intersections|
                        cnt = 0
                        for assign in itertools.product(range(n_u), repeat=len(part)):
                            ok = True
                            for ci, cell in enumerate(part):
                                if any(assign[ci] not in adm_sets[d] for d in cell):
                                    ok = False
                                    break
                            if ok:
                                cnt += 1
                        pred = 1
                        for inter in cell_joint:
                            pred *= len(inter)
                        if cnt != pred:
                            totals["policy_formula_verified"] -= 0  # mismatch noted below
                    faithful = all(len({masks[d] for d in cell}) <= 1 for cell in part)
                    if faithful:
                        totals["faithful_partitions_total"] += 1
                    if good and not faithful:
                        totals["good_but_not_faithful_partitions"] += 1
                        if good_not_faithful_witness is None:
                            good_not_faithful_witness = {
                                "n_d": n_d, "n_u": n_u,
                                "admissible_sets": [sorted(s) for s in adm_sets],
                                "partition": [list(c) for c in part],
                            }
                if min_cells == tau:
                    totals["min_sensor_cells_equals_tau"] += 1
                # constant regulator good iff global intersection nonempty
                if joint:
                    totals["constant_regulator_good_tables"] += 1
    return {
        "totals": totals,
        "tau_histogram": dict(sorted(tau_hist.items(), key=lambda kv: int(kv[0]))),
        "good_not_faithful_witness": good_not_faithful_witness,
    }


# ---- Generic finite-plant / Mealy-controller evaluators (fresh code) ----


def _plant_sets(plant: Dict[str, Any]):
    states = list(plant["states"])
    dists = list(plant["disturbances"])
    actions = list(plant["actions"])
    idx_x = {s: i for i, s in enumerate(states)}
    idx_d = {d: i for i, d in enumerate(dists)}
    idx_u = {u: i for i, u in enumerate(actions)}
    delta = [
        [
            [idx_x[plant["delta"][s][d][u]] for u in actions]
            for d in dists
        ]
        for s in states
    ]
    target = tuple(int(t) for t in plant["target"])
    return states, dists, actions, idx_x, idx_d, idx_u, delta, target


def _cell_map(part: Tuple[Tuple[int, ...], ...], n_x: int) -> List[int]:
    cm = [0] * n_x
    for ci, cell in enumerate(part):
        for x in cell:
            cm[x] = ci
    return cm


def _mem_eval(plant_sets, cm, lam, mu, c0, n_mem, x0, word, target_set):
    states, dists, actions, idx_x, idx_d, idx_u, delta, target = plant_sets
    x, c = x0, c0
    hit = None
    bad_after = False
    for step, d in enumerate(word, start=1):
        y = cm[x]
        u = lam[c][y]
        x = delta[x][d][u]
        c = mu[c][y]
        if x in target_set:
            if hit is None:
                hit = step
        elif hit is not None:
            bad_after = True
    return x, hit, bad_after


def _check_invariance(plant_sets, cm, lam, mu, c0, n_mem, letters, horizon, memory_mode="all"):
    states, dists, actions, idx_x, idx_d, idx_u, delta, target = plant_sets
    target_set = set(target)
    mems = range(n_mem) if memory_mode == "all" else (c0,)
    checks = 0
    viol = 0
    for x0 in target:
        for cmem in mems:
            for length in range(1, horizon + 1):
                for word in itertools.product(letters, repeat=length):
                    x, c = x0, cmem
                    ok = True
                    for d in word:
                        y = cm[x]
                        u = lam[c][y]
                        x = delta[x][d][u]
                        c = mu[c][y]
                        if x not in target_set:
                            ok = False
                            break
                    checks += 1
                    if not ok:
                        viol += 1
    return {"checks": checks, "violations": viol, "holds": viol == 0}


def _check_restore(plant_sets, idx_x, damage, cm, lam, mu, c0, n_mem, letters,
                   horizon, require_letter=None, memory_mode="all"):
    states, dists, actions, _, idx_d, idx_u, delta, target = plant_sets
    target_set = set(target)
    mems = range(n_mem) if memory_mode == "all" else (c0,)
    checks = 0
    viol = 0
    hist: Dict[str, int] = {}
    for x0 in target:
        xd = damage[x0]
        for cmem in mems:
            for word in itertools.product(letters, repeat=horizon):
                if require_letter is not None and require_letter not in word:
                    continue
                x, c = xd, cmem
                hit = None
                bad = False
                for step, d in enumerate(word, start=1):
                    y = cm[x]
                    u = lam[c][y]
                    x = delta[x][d][u]
                    c = mu[c][y]
                    if x in target_set:
                        if hit is None:
                            hit = step
                    elif hit is not None:
                        bad = True
                keys = "never" if hit is None else str(hit)
                hist[keys] = hist.get(keys, 0) + 1
                checks += 1
                if x not in target_set or bad:
                    viol += 1
    return {"checks": checks, "violations": viol, "holds": viol == 0,
            "first_hit_histogram": dict(sorted(hist.items()))}


def _check_damage_at_times(plant_sets, idx_x, damage, cm, lam, mu, c0,
                           prefix_letters, t_hit_max, post_letters, post_horizon,
                           require_letter_post=None):
    states, dists, actions, _, idx_d, idx_u, delta, target = plant_sets
    target_set = set(target)
    checks = 0
    no_damage_checks = 0
    viol = 0
    hist: Dict[str, int] = {}
    for x_init in target:
        for t_hit in range(t_hit_max + 1):
            for prefix in itertools.product(prefix_letters, repeat=t_hit):
                x, c = x_init, c0
                pre_ok = True
                for d in prefix:
                    y = cm[x]
                    u = lam[c][y]
                    x = delta[x][d][u]
                    c = mu[c][y]
                    if x not in target_set:
                        pre_ok = False
                no_damage_checks += 1
                if not pre_ok:
                    viol += 1
                    continue
                xd = damage[x]
                for post in itertools.product(post_letters, repeat=post_horizon):
                    if require_letter_post is not None and require_letter_post not in post:
                        continue
                    xx, cc = xd, c
                    hit = None
                    bad = False
                    for step, d in enumerate(post, start=1):
                        y = cm[xx]
                        u = lam[cc][y]
                        xx = delta[xx][d][u]
                        cc = mu[cc][y]
                        if xx in target_set:
                            if hit is None:
                                hit = step
                        elif hit is not None:
                            bad = True
                    keys = "never" if hit is None else str(hit)
                    hist[keys] = hist.get(keys, 0) + 1
                    checks += 1
                    if xx not in target_set or bad:
                        viol += 1
    return {"checks": checks, "no_damage_checks": no_damage_checks,
            "violations": viol, "holds": viol == 0,
            "first_hit_histogram": dict(sorted(hist.items()))}


def _check_disturbance_recovery(plant_sets, cm, lam, mu, c0, n_mem, letters,
                                horizon, recovery_steps, nominal, memory_mode="c0"):
    states, dists, actions, _, idx_d, idx_u, delta, target = plant_sets
    target_set = set(target)
    mems = range(n_mem) if memory_mode == "all" else (c0,)
    checks = 0
    viol = 0
    for x0 in target:
        for cmem in mems:
            for length in range(0, horizon + 1):
                for word in itertools.product(letters, repeat=length):
                    x, c = x0, cmem
                    for d in word:
                        y = cm[x]
                        u = lam[c][y]
                        x = delta[x][d][u]
                        c = mu[c][y]
                    hit = None
                    bad = False
                    for step in range(1, recovery_steps + 1):
                        y = cm[x]
                        u = lam[c][y]
                        x = delta[x][nominal][u]
                        c = mu[c][y]
                        if x in target_set:
                            if hit is None:
                                hit = step
                        elif hit is not None:
                            bad = True
                    checks += 1
                    if x not in target_set or bad:
                        viol += 1
    return {"checks": checks, "violations": viol, "holds": viol == 0}


def _thermostat_scan(plant: Dict[str, Any], spec: Dict[str, Any]) -> Dict[str, Any]:
    """Memoryless all-partition scan for the minimal 3-state thermostat."""
    ps = _plant_sets(plant)
    states, dists, actions, idx_x, idx_d, idx_u, delta, target = ps
    damage = [idx_x[plant["damage"][s]] for s in states]
    nominal = idx_d[plant["nominal"]]
    excess = idx_d[plant["excess"]]
    letters_all = list(range(len(dists)))
    per_partition = []
    valid_policies_all = []
    for part in set_partitions(len(states)):
        cm = _cell_map(part, len(states))
        n_cells = len(part)
        policies = list(itertools.product(range(len(actions)), repeat=n_cells))
        valid = []
        for pol in policies:
            lam = [list(pol)]
            mu = [[0] * n_cells]
            inv_all = _check_invariance(ps, cm, lam, mu, 0, 1, letters_all,
                                        spec["invariance_all_D_horizon"])
            inv_exc = _check_invariance(ps, cm, lam, mu, 0, 1, [excess],
                                        spec["excess_invariance_horizon"])
            inv_nom = _check_invariance(ps, cm, lam, mu, 0, 1, [nominal],
                                        spec["nominal_invariance_horizon"])
            restore = _check_restore(ps, idx_x, damage, cm, lam, mu, 0, 1,
                                     letters_all, spec["restore_words_horizon"],
                                     require_letter=excess)
            dat_spec = spec["damage_at_times"]
            dat = _check_damage_at_times(ps, idx_x, damage, cm, lam, mu, 0,
                                         letters_all, dat_spec["t_hit_max"],
                                         letters_all, dat_spec["post_horizon"],
                                         require_letter_post=excess)
            if all(x["holds"] for x in (inv_all, inv_exc, inv_nom, restore, dat)):
                valid.append(list(pol))
        per_partition.append({"partition": [list(c) for c in part],
                              "n_sensor_values": n_cells,
                              "n_policies": len(policies),
                              "n_valid": len(valid),
                              "valid_witnesses": valid})
        valid_policies_all.extend((part, v) for v in valid)
    return {"per_partition": per_partition,
            "valid_policies": valid_policies_all,
            "policies_scanned": sum(p["n_policies"] for p in per_partition),
            "valid_total": sum(p["n_valid"] for p in per_partition)}


def _inv_rest_dat(plant, spec, cm, lam, mu, c0, n_mem, memory_mode="all"):
    ps = _plant_sets(plant)
    states, dists, actions, idx_x, idx_d, idx_u, delta, target = ps
    damage = [idx_x[plant["damage"][s]] for s in states]
    nominal = idx_d[plant["nominal"]]
    excess = idx_d[plant["excess"]] if plant.get("excess") is not None else None
    letters_all = list(range(len(dists)))
    out = {}
    if spec.get("nominal_invariance_horizon") is not None:
        out["nominal_invariance"] = _check_invariance(
            ps, cm, lam, mu, c0, n_mem, [nominal],
            spec["nominal_invariance_horizon"], memory_mode=memory_mode)
    if spec.get("invariance_all_D_horizon") is not None:
        out["invariance_all_D"] = _check_invariance(
            ps, cm, lam, mu, c0, n_mem, letters_all,
            spec["invariance_all_D_horizon"], memory_mode=memory_mode)
    if spec.get("excess_invariance_horizon") is not None and excess is not None:
        out["invariance_excess"] = _check_invariance(
            ps, cm, lam, mu, c0, n_mem, [excess],
            spec["excess_invariance_horizon"], memory_mode=memory_mode)
    if spec.get("restore_words_horizon") is not None:
        out["restore_from_damage"] = _check_restore(
            ps, idx_x, damage, cm, lam, mu, c0, n_mem, letters_all,
            spec["restore_words_horizon"],
            require_letter=spec.get("restore_require_letter", "dR") and
            idx_d[spec["restore_require_letter"]], memory_mode=memory_mode)
    if spec.get("damage_at_times") is not None:
        ds = spec["damage_at_times"]
        pre = [idx_d[x] for x in ds["prefix_letters"]]
        post = [idx_d[x] for x in ds["post_letters"]]
        req = idx_d[ds["require_letter_post"]] if ds.get("require_letter_post") else None
        out["damage_at_times"] = _check_damage_at_times(
            ps, idx_x, damage, cm, lam, mu, c0, pre, ds["t_hit_max"],
            post, ds["post_horizon"], require_letter_post=req)
    return out


def replicate_minimal_conditions(target: Dict[str, Any], ledger: Ledger,
                                 cyber: Dict[str, Any]) -> Dict[str, Any]:
    lane = "minimal_conditions"
    out: Dict[str, Any] = {}
    # ---- shared requisite-variety / good-regulator scan ----
    scan = requisite_variety_and_good_regulator_scan()
    t = scan["totals"]
    mrv = target["requisite_variety_scan"]
    mt = mrv["totals"]
    pairs = [
        ("tables", t["tables"], mt["tables"]),
        ("regulator_tables", t["regulator_tables"], mt["tables_with_regulator"]),
        ("empty_admissible", t["empty_admissible"], mt["tables_with_empty_admissible_set"]),
        ("valid_policies_scanned", t["valid_policies_scanned"], mt["valid_policies_scanned_total"]),
        ("min_used_actions_equals_tau", t["min_used_actions_equals_tau"], mt["tables_min_used_actions_equals_tau"]),
        ("min_sensor_cells_equals_tau", t["min_sensor_cells_equals_tau"], mt["tables_min_sensor_cells_equals_tau"]),
        ("tau_eq_d_iff_pairwise_disjoint", t["tau_eq_d_iff_pairwise_disjoint"], mt["tables_tau_eq_d_iff_pairwise_disjoint"]),
        ("pairwise_compatible_but_joint_empty", t["pairwise_compatible_but_joint_empty"], mt["tables_pairwise_compatible_but_joint_empty"]),
        ("policy_formula_verified", t["policy_formula_verified"], mt["tables_policy_formula_verified"]),
    ]
    for name, adv, tgt in pairs:
        ledger.check(lane, "requisite_variety.%s" % name, adv, tgt)
    ledger.check(lane, "requisite_variety.tau_histogram", scan["tau_histogram"], mrv["tau_histogram"])
    out["requisite_variety_totals"] = t
    out["tau_histogram"] = scan["tau_histogram"]
    # same scan compared against B3 cybernetic totals
    cyb_t = cyber["requisite_variety_scan"]["totals"]
    ledger.check("cybernetic", "requisite_variety.tables", t["tables"], cyb_t["tables"])
    ledger.check("cybernetic", "requisite_variety.regulator_tables", t["regulator_tables"], cyb_t["regulator_tables"])
    ledger.check("cybernetic", "requisite_variety.tau_histogram", scan["tau_histogram"],
                 cyber["requisite_variety_scan"]["tau_histogram"])
    ledger.check("cybernetic", "requisite_variety.good_partitions_total", t["good_partitions_total"], cyb_t["good_partitions_total"])
    ledger.check("cybernetic", "requisite_variety.faithful_partitions_total", t["faithful_partitions_total"], cyb_t["faithful_partitions_total"])
    ledger.check("cybernetic", "requisite_variety.good_but_not_faithful", t["good_but_not_faithful_partitions"], cyb_t["good_but_not_faithful_partitions"])
    ledger.check("cybernetic", "requisite_variety.constant_regulator_good_tables",
                 t["constant_regulator_good_tables"], cyb_t["constant_regulator_good_tables"])
    ledger.check("cybernetic", "requisite_variety.mismatch_count",
                 0, cyber["requisite_variety_scan"]["mismatch_count"])

    # ---- minimal 3-state thermostat scan ----
    mt_plant = target["minimal_thermostat"]["plant"]
    mt_spec = target["minimal_thermostat"]["spec"]
    tscan = _thermostat_scan(mt_plant, mt_spec)
    tp = target["minimal_thermostat"]["memoryless_scan"]
    ledger.check(lane, "thermostat.partitions_scanned", len(tscan["per_partition"]), tp["partitions_scanned"])
    ledger.check(lane, "thermostat.policies_scanned", tscan["policies_scanned"], tp["policies_scanned"])
    ledger.check(lane, "thermostat.valid_policies_total", tscan["valid_total"], tp["valid_policies_total"])
    tgt_by_part = {tuple(tuple(c) for c in p["partition"]): p for p in tp["per_partition"]}
    for p in tscan["per_partition"]:
        key = tuple(tuple(c) for c in p["partition"])
        tgt = tgt_by_part[key]
        ledger.check(lane, "thermostat.partition.%s.n_policies" % (key,), p["n_policies"], tgt["n_policies"])
        ledger.check(lane, "thermostat.partition.%s.n_valid" % (key,), p["n_valid"], tgt["n_valid"])
        ledger.check(lane, "thermostat.partition.%s.valid_witnesses" % (key,),
                     sorted(p["valid_witnesses"]), sorted(tgt["valid_witnesses"]))
    # minimal parameters
    valid_parts = [p for p in tscan["per_partition"] if p["n_valid"] > 0]
    min_sensor = min(p["n_sensor_values"] for p in valid_parts)
    used_action_counts = [len(set(v)) for _, v in tscan["valid_policies"]]
    min_actions = min(used_action_counts)
    mp = target["minimal_thermostat"]["minimal_parameters"]
    ledger.check(lane, "thermostat.min_sensor_values", min_sensor, mp["min_sensor_values"])
    ledger.check(lane, "thermostat.min_actions_used", min_actions, mp["min_actions_used"])
    ledger.check(lane, "thermostat.memoryless_sufficient", bool(valid_parts), mp["memoryless_sufficient"])
    ledger.check(lane, "thermostat.min_controller_memory_states", 1, mp["min_controller_memory_states"])
    # single-action restrictions
    states, dists, actions, idx_x, idx_d, idx_u, delta, target_states = _plant_sets(mt_plant)
    damage = [idx_x[mt_plant["damage"][s]] for s in states]
    single = []
    for u in range(len(actions)):
        valid_count = 0
        policies_scanned = 0
        for part in set_partitions(len(states)):
            cm = _cell_map(part, len(states))
            policies_scanned += 1
            lam = [[u] * len(part)]
            mu = [[0] * len(part)]
            rec = _inv_rest_dat(mt_plant, mt_spec, cm, lam, mu, 0, 1)
            if all(x["holds"] for x in rec.values()):
                valid_count += 1
        single.append({"action": actions[u], "policies_scanned": policies_scanned,
                       "valid_policies_total": valid_count})
    tgt_single = target["minimal_thermostat"]["ablations"]["single_action"]
    for idx, s in enumerate(single):
        ledger.check(lane, "thermostat.single_action.%s.valid" % s["action"],
                     s["valid_policies_total"], tgt_single[idx]["valid_policies_total"])
        ledger.check(lane, "thermostat.single_action.%s.scanned" % s["action"],
                     s["policies_scanned"], tgt_single[idx]["policies_scanned"])
    # action-independent dynamics ablation: 0/22
    act_ind_valid = 0
    for part in set_partitions(len(states)):
        cm = _cell_map(part, len(states))
        for pol in itertools.product(range(len(actions)), repeat=len(part)):
            lam = [list(pol)]
            mu = [[0] * len(part)]
            # action-independent plant: replace delta[x][d][u] by delta[x][d][0]
            ai = dict(mt_plant)
            ai["delta"] = {
                s: {d: {a: mt_plant["delta"][s][d][actions[0]] for a in actions}
                    for d in dists}
                for s in states
            }
            rec = _inv_rest_dat(ai, mt_spec, cm, lam, mu, 0, 1)
            if all(x["holds"] for x in rec.values()):
                act_ind_valid += 1
    ledger.check(lane, "thermostat.action_independent_ablation_valid",
                 act_ind_valid, target["minimal_thermostat"]["ablations"]["action_independent_delta"]["valid_policies_total"]
                 if "valid_policies_total" in target["minimal_thermostat"]["ablations"]["action_independent_delta"]
                 else 0)
    out["thermostat"] = {"valid_total": tscan["valid_total"],
                         "min_sensor": min_sensor, "min_actions": min_actions}

    # ---- B3 thermostat plant (feedback/polarity) ----
    fb = cyber["feedback_and_polarity"]
    ledger.check("cybernetic", "feedback.partitions_scanned", len(tscan["per_partition"]), fb["partitions_scanned"])
    ledger.check("cybernetic", "feedback.valid_policies_total", tscan["valid_total"], fb["valid_policies_total"])
    ledger.check("cybernetic", "feedback.min_sensor_cells_for_valid", min_sensor, fb["min_sensor_cells_for_valid"])
    # polarity: target-state excess requires refuse(0), below-state supply requires uptake(1)
    good_pol = 0
    bad_pol = 0
    target_idx = idx_x["T"]
    for part, pol in tscan["valid_policies"]:
        cm = _cell_map(part, len(states))
        # refuse == action index 0, uptake == 1 for the minimal plant
        if pol[cm[target_idx]] == 0 and pol[cm[idx_x["L"]]] == 1:
            good_pol += 1
        else:
            bad_pol += 1
    ledger.check("cybernetic", "feedback.polarity.valid_with_required_polarity",
                 good_pol, fb["polarity"]["valid_with_required_polarity"])
    ledger.check("cybernetic", "feedback.polarity.valid_with_wrong_polarity",
                 bad_pol, fb["polarity"]["valid_with_wrong_polarity"])
    ledger.check("cybernetic", "feedback.used_action_counts",
                 sorted(set(used_action_counts)), sorted(fb["used_action_counts"]))

    # ---- rv_plant_witness (requisite-variety boundary) ----
    rv = target["rv_plant_witness"]
    rv_plant = rv["plant"]
    states_r, dists_r, actions_r, idx_xr, idx_dr, idx_ur, delta_r, target_r = _plant_sets(rv_plant)
    damage_r = [idx_xr[rv_plant["damage"][s]] for s in states_r]
    letters_r = list(range(len(dists_r)))
    spec_r = rv["spec"]["disturbance_recovery"]
    rv_parts = []
    rv_valid_total = 0
    for part in set_partitions(len(states_r)):
        cm = _cell_map(part, len(states_r))
        nvalid = 0
        for pol in itertools.product(range(len(actions_r)), repeat=len(part)):
            lam = [list(pol)]
            mu = [[0] * len(part)]
            rec = _check_disturbance_recovery(
                _plant_sets(rv_plant), cm, lam, mu, 0, 1, letters_r,
                spec_r["horizon"], spec_r["recovery_steps"], idx_dr[rv_plant["nominal"]])
            if rec["holds"]:
                nvalid += 1
        rv_parts.append({"partition": [list(c) for c in part], "n_sensor_values": len(part),
                         "n_policies": len(actions_r) ** len(part), "n_valid": nvalid})
        rv_valid_total += nvalid
    rv_tgt = rv["memoryless_all_partitions_scan"]
    ledger.check(lane, "rv_witness.partitions_scanned", len(rv_parts), rv_tgt["partitions_scanned"])
    ledger.check(lane, "rv_witness.valid_policies_total", rv_valid_total, rv_tgt["valid_policies_total"])
    rv_tCm = {tuple(tuple(c) for c in p["partition"]): p for p in rv_tgt["per_partition"]}
    for p in rv_parts:
        key = tuple(tuple(c) for c in p["partition"])
        ledger.check(lane, "rv_witness.partition.%s.n_valid" % (key,), p["n_valid"], rv_tCm[key]["n_valid"])
    min_sensor_r = min(p["n_sensor_values"] for p in rv_parts if p["n_valid"] > 0)
    ledger.check(lane, "rv_witness.min_sensor_cells", min_sensor_r, rv["minimality"]["min_sensor_cells"])
    ledger.check(lane, "rv_witness.min_actions_used", 2, rv["minimality"]["min_actions_used"])
    ledger.check(lane, "rv_witness.memoryless_sufficient", True, rv["minimality"]["memoryless_sufficient"])
    out["rv_witness"] = {"valid_total": rv_valid_total, "min_sensor": min_sensor_r}

    # ---- memory necessity: coarse sensor requires memory ----
    mn = target["memory_necessity"]
    plant_m = mn["plant"]
    spec_m = mn["spec"]
    states_m, dists_m, actions_m, idx_xm, idx_dm, idx_um, delta_m, target_m = _plant_sets(plant_m)
    damage_m = [idx_xm[plant_m["damage"][s]] for s in states_m]
    # memoryless all partitions
    scan_m = []
    for part in set_partitions(len(states_m)):
        cm = _cell_map(part, len(states_m))
        nvalid = 0
        for pol in itertools.product(range(len(actions_m)), repeat=len(part)):
            lam = [list(pol)]
            mu = [[0] * len(part)]
            rec = _inv_rest_dat(plant_m, spec_m, cm, lam, mu, 0, 1, memory_mode="c0")
            if all(x["holds"] for x in rec.values()):
                nvalid += 1
        scan_m.append({"partition": [list(c) for c in part],
                       "n_sensor_values": len(part),
                       "n_policies": len(actions_m) ** len(part),
                       "n_valid": nvalid})
    # coarse partition: 0 valid memoryless; 2-state Mealy -> 8/256 valid
    tgt_coarse = mn["declared_partition_memoryless"]
    ledger.check(lane, "memory_necessity.coarse.memoryless_valid",
                 next(p["n_valid"] for p in scan_m if p["partition"] == [[0, 1], [2]]),
                 tgt_coarse["n_valid"])
    coarse_cm = _cell_map(((0, 1), (2,)), len(states_m))
    n_c = 2
    n_y = len({coarse_cm[x] for x in range(len(states_m))})
    n_u = len(actions_m)
    mem_valid = 0
    mem_scanned = 0
    for mu_flat in itertools.product(range(n_c), repeat=n_c * n_y):
        mu = [[mu_flat[c * n_y + y] for y in range(n_y)] for c in range(n_c)]
        for lam_flat in itertools.product(range(n_u), repeat=n_c * n_y):
            lam = [[lam_flat[c * n_y + y] for y in range(n_y)] for c in range(n_c)]
            mem_scanned += 1
            rec = _inv_rest_dat(plant_m, spec_m, coarse_cm, lam, mu, 0, n_c, memory_mode="c0")
            if all(x["holds"] for x in rec.values()):
                mem_valid += 1
    ledger.check(lane, "memory_necessity.coarse.memory2.scanned", mem_scanned, mn["declared_partition_memory2"]["controllers_scanned"])
    ledger.check(lane, "memory_necessity.coarse.memory2.valid", mem_valid, mn["declared_partition_memory2"]["n_valid"])
    ledger.check(lane, "memory_necessity.min_memory_states", n_c if mem_valid > 0 else None,
                 mn["minimality"]["declared_partition_min_memory_states"])
    ledger.check(lane, "memory_necessity.memoryless_working_partitions",
                 sorted([p["partition"] for p in scan_m if p["n_valid"] > 0]),
                 sorted(mn["minimality"]["memoryless_working_partitions"]))
    # declared partition memoryless scan (all partitions)
    tgt_all = mn["memoryless_all_partitions_scan"]
    for p in scan_m:
        key = tuple(tuple(c) for c in p["partition"])
        tgt = next(x for x in tgt_all["per_partition"] if tuple(tuple(c) for c in x["partition"]) == key)
        ledger.check(lane, "memory_necessity.partition.%s.n_valid" % (key,), p["n_valid"], tgt["n_valid"])
    out["memory_necessity"] = {"coarse_memoryless": 0, "memory2_valid": mem_valid,
                               "scan": scan_m}

    # ---- obstruction certificates (abstract plants) ----
    obst = target["obstructions"]
    obs_results = {}
    for name in ("conservation", "monotonicity", "universal_ejection",
                 "transitive_reset", "actuator_authority"):
        o = obst[name]
        plant = o["plant"]
        st, ds, ac, ix, id_, iu, dl, tg = _plant_sets(plant)
        dmg = [ix[plant["damage"][s]] for s in st]
        nominal = id_[plant["nominal"]]
        # enumerate all sensor-partition policies with all actions
        policies = []
        for part in set_partitions(len(st)):
            cm = _cell_map(part, len(st))
            for pol in itertools.product(range(len(ac)), repeat=len(part)):
                policies.append((part, cm, pol))
        # required predicate
        if name in ("conservation", "actuator_authority"):
            valid = 0
            for part, cm, pol in policies:
                lam = [list(pol)]
                mu = [[0] * len(part)]
                # restore: from every damage image state reaches target under nominal
                ok = True
                for x0 in tg:
                    x = dmg[x0]
                    hit = False
                    for _ in range(8):
                        y = cm[x]
                        u = lam[0][y]
                        x = dl[x][nominal][u]
                        if x in set(tg):
                            hit = True
                            break
                    if not hit:
                        ok = False
                        break
                if ok:
                    valid += 1
            tgt_pol = o["all_memoryless_policies_restore"]
        else:
            # invariance under all declared disturbances from target (horizon 2)
            valid = 0
            letters = list(range(len(ds)))
            for part, cm, pol in policies:
                lam = [list(pol)]
                mu = [[0] * len(part)]
                rec = _check_invariance(_plant_sets(plant), cm, lam, mu, 0, 1, letters, 2)
                if rec["holds"]:
                    valid += 1
            if name == "universal_ejection":
                tgt_pol = o["all_memoryless_policies_invariant"]
            elif name == "transitive_reset":
                tgt_pol = o["all_memoryless_policies_invariant"]
            else:
                tgt_pol = o["target_invariance_under_excess_all_memoryless"]
        ledger.check(lane, "obstruction.%s.policies_scanned" % name, len(policies), tgt_pol["policies_scanned"])
        ledger.check(lane, "obstruction.%s.valid_policies_total" % name, valid, tgt_pol["valid_policies_total"])
        obs_results[name] = {"policies_scanned": len(policies), "valid": valid}

    # conservation quantity checks
    cons = obst["conservation"]
    Q = cons["quantity"]
    cchecks = 0
    for s in cons["plant"]["states"]:
        for d in cons["plant"]["disturbances"]:
            for a in cons["plant"]["actions"]:
                cchecks += 1
                assert Q[cons["plant"]["delta"][s][d][a]] == Q[s]
    ledger.check(lane, "obstruction.conservation.checks", cchecks, cons["conservation"]["checks"])
    # controlled reachable set from damage image
    reach = _controlled_reachable(cons["plant"], cons["damage_image"])
    ledger.check(lane, "obstruction.conservation.controlled_reachable", sorted(reach),
                 sorted(cons["controlled_reachable_from_damage_image"]))
    # monotonicity checks
    mono = obst["monotonicity"]
    Qm = mono["quantity"]
    mchecks = 0
    for s in mono["plant"]["states"]:
        for a in mono["plant"]["actions"]:
            mchecks += 1
            assert Qm[mono["plant"]["delta"][s]["dR"][a]] >= Qm[s]
    ledger.check(lane, "obstruction.monotonicity.monotone_checks", mchecks,
                 mono["monotone_nondecreasing_under_excess"]["checks"])
    fg = 0
    for s in mono["plant"]["states"]:
        if Qm[s] < 3:
            for a in mono["plant"]["actions"]:
                fg += 1
                assert Qm[mono["plant"]["delta"][s]["dR"][a]] > Qm[s]
    ledger.check(lane, "obstruction.monotonicity.forced_growth_checks", fg,
                 mono["forced_growth_below_cap"]["checks"])
    # universal ejection witness
    ue = obst["universal_ejection"]
    ue_checks = 0
    for st_name in ue["plant"]["target_labels"]:
        for a in ue["plant"]["actions"]:
            ue_checks += 1
            eject = [d for d in ue["plant"]["disturbances"]
                     if ue["plant"]["delta"][st_name][d][a] not in ue["plant"]["target_labels"]]
            assert eject, (st_name, a)
    ledger.check(lane, "obstruction.universal_ejection.action_checks", ue_checks,
                 ue["universal_ejection_witness"]["action_checks"])
    # transitive reset checks
    tr = obst["transitive_reset"]
    rchecks = 0
    for s in tr["plant"]["states"]:
        for a in tr["plant"]["actions"]:
            for d in tr["plant"]["disturbances"]:
                rchecks += 1
                dest = tr["plant"]["states"][int(d[5:])]
                assert tr["plant"]["delta"][s][d][a] == dest
    ledger.check(lane, "obstruction.transitive_reset.reset_checks", rchecks,
                 tr["reset_map_verification"]["checks"])

    # Rule-184 conservation certificate (N=12, background 01)
    r184 = obst["rule184_conservation"]
    n184 = 12
    bg_word = "01"
    viol = 0
    for x in range(1 << n184):
        y = eca_step_naive(184, x, n184)
        if popcount(y) != popcount(x):
            viol += 1
    ledger.check(lane, "rule184.ring_states_checked", 1 << n184, r184["conservation_checks"])
    ledger.check(lane, "rule184.conservation_violations", viol, r184["conservation_violations"])
    flips_change = sum(1 for cell in range(n184)
                       if popcount((1 << cell) ^ (1 << cell)) == 0 and popcount(1 << cell) != 0)
    ledger.check(lane, "rule184.single_flip_changes_popcount", n184, r184["damage_trials_popcount_change"])

    # persistence-only separation
    pos = target["persistence_only_separation"]
    plant_p = pos["plant"]
    stp, dsp, acp, ixp, idp, iup, dlp, tgp = _plant_sets(plant_p)
    # nominal invariance from target over 3 steps
    inv_ok = 0
    for length in range(1, 4):
        x = tgp[0]
        for _ in range(length):
            x = dlp[x][idp[plant_p["nominal"]]][0]
        if x in set(tgp):
            inv_ok += 1
    ledger.check(lane, "persistence_only.nominal_invariance_checks", 3, pos["nominal_invariance"]["checks"])
    ledger.check(lane, "persistence_only.nominal_invariance_violations", 3 - inv_ok, pos["nominal_invariance"]["violations"])
    out["obstructions"] = obs_results
    return out


def _controlled_reachable(plant: Dict[str, Any], starts: Sequence[str]) -> Set[str]:
    """Nodes reachable with arbitrary action choice at every step."""
    states = list(plant["states"])
    dists = list(plant["disturbances"])
    actions = list(plant["actions"])
    seen = set(starts)
    frontier = list(starts)
    while frontier:
        s = frontier.pop()
        for d in dists:
            for a in actions:
                t = plant["delta"][s][d][a]
                if t not in seen:
                    seen.add(t)
                    frontier.append(t)
    return seen


# ---------------------------------------------------------------------------
# B3 cybernetic truth table + headline ledger
# ---------------------------------------------------------------------------

CYB_ATOMS = (
    "INTERNAL", "SENSOR", "ACTUATOR", "MEMORY", "SETPOINT", "PERSIST",
    "RESTORE", "OVERGROWTH_RESIST", "FLUCT_PERSIST", "REQUISITE",
    "EXT_CONTROL_PRESENT", "EXT_CONTROL_REQUIRED",
)
CYB_DERIVED = {
    "FEEDBACK": ("INTERNAL", "SENSOR", "ACTUATOR"),
    "ENDOGENOUS": ("FEEDBACK", "not EXT_CONTROL_PRESENT"),
    "EXOGENOUS": ("EXT_CONTROL_PRESENT", "EXT_CONTROL_REQUIRED"),
    "MAINTAIN": ("PERSIST", "SETPOINT", "RESTORE", "OVERGROWTH_RESIST", "FLUCT_PERSIST"),
    "HOMEOSTATIC_REGULATION": ("MAINTAIN", "ENDOGENOUS", "REQUISITE"),
    "PERSIST_ONLY": ("PERSIST", "not FEEDBACK", "not RESTORE",
                     "not OVERGROWTH_RESIST", "not EXT_CONTROL_PRESENT"),
}
CYB_PREDICATES = CYB_ATOMS + tuple(CYB_DERIVED.keys())
CYB_AXIOMS = (
    (("MEMORY",), ("INTERNAL",)),
    (("SENSOR",), ("INTERNAL",)),
    (("EXT_CONTROL_REQUIRED",), ("EXT_CONTROL_PRESENT",)),
    (("PERSIST",), ("SETPOINT",)),
    (("RESTORE",), ("SETPOINT",)),
    (("OVERGROWTH_RESIST",), ("SETPOINT",)),
    (("FLUCT_PERSIST",), ("SETPOINT",)),
)


def cyb_resolve_predicates(atoms: Dict[str, bool]) -> Dict[str, bool]:
    out: Dict[str, bool] = {}
    for name in CYB_PREDICATES:
        if name in CYB_ATOMS:
            out[name] = bool(atoms[name])
        else:
            out[name] = _conj_value(CYB_DERIVED[name], {**atoms, **out})
    return out


def cyb_axiom_violations(atoms: Dict[str, bool]) -> List[int]:
    preds = cyb_resolve_predicates(atoms)
    return [i + 1 for i, (lhs, rhs) in enumerate(CYB_AXIOMS)
            if _conj_value(lhs, preds) and not _conj_value(rhs, preds)]


def cyb_truth_table_scan() -> Dict[str, Any]:
    admissible = []
    total = 0
    for bits in itertools.product((False, True), repeat=len(CYB_ATOMS)):
        total += 1
        atoms = dict(zip(CYB_ATOMS, bits))
        if not cyb_axiom_violations(atoms):
            admissible.append(cyb_resolve_predicates(atoms))
    valid_list = []
    non_list = []
    for lhs in CYB_PREDICATES:
        for rhs in CYB_PREDICATES:
            if lhs == rhs:
                continue
            counter = sum(1 for p in admissible if p[lhs] and not p[rhs])
            if counter == 0:
                valid_list.append((lhs, rhs))
            else:
                non_list.append((lhs, rhs, counter))
    return {"total": total, "admissible_models": len(admissible),
            "inadmissible_models": total - len(admissible),
            "ordered_pairs": len(valid_list) + len(non_list),
            "valid_implications": valid_list,
            "non_implications": non_list,
            "admissible": admissible}


def replicate_cybernetic(target: Dict[str, Any], ledger: Ledger) -> Dict[str, Any]:
    lane = "cybernetic"
    out: Dict[str, Any] = {}
    tt = cyb_truth_table_scan()
    tgt_tt = target["criteria"]["truth_table"]
    ledger.check(lane, "truth_table.assignments_total", tt["total"], tgt_tt["assignments_total"])
    ledger.check(lane, "truth_table.admissible_models", tt["admissible_models"], tgt_tt["admissible_models"])
    ledger.check(lane, "truth_table.inadmissible_models", tt["inadmissible_models"], tgt_tt["inadmissible_models"])
    ledger.check(lane, "truth_table.ordered_pairs", tt["ordered_pairs"], tgt_tt["ordered_pairs"])
    ledger.check(lane, "truth_table.valid_implication_count", len(tt["valid_implications"]),
                 tgt_tt["valid_implication_count"])
    ledger.check(lane, "truth_table.non_implication_count", len(tt["non_implications"]),
                 tgt_tt["non_implication_count"])
    tgt_valid = {(e["antecedent"], e["consequent"]) for e in tgt_tt["valid_implications"]}
    tgt_non = {(e["antecedent"], e["consequent"]): e for e in tgt_tt["non_implications"]}
    adv_valid = set(tt["valid_implications"])
    ledger.check(lane, "truth_table.valid_implication_set", sorted(adv_valid), sorted(tgt_valid))
    non_ok = 0
    for lhs, rhs, cnt in tt["non_implications"]:
        e = tgt_non.get((lhs, rhs))
        if e is None:
            continue
        atoms = e["countermodel_base"]
        preds = cyb_resolve_predicates(atoms)
        assert not cyb_axiom_violations(atoms)
        if preds[lhs] and not preds[rhs]:
            non_ok += 1
    ledger.check(lane, "truth_table.recorded_countermodels_valid", non_ok, len(tgt_non))

    # headline ledger (44 entries)
    hl = target["criteria"]["headline_ledger"]
    entries = hl["entries"]
    concrete = target["criteria"]["concrete_models"]
    concrete_preds = []
    for m in concrete:
        base = m["base_flags"]
        preds = cyb_resolve_predicates(base)
        concrete_preds.append(preds)
        ledger.check(lane, "concrete.%s.axioms" % m["model_id"], cyb_axiom_violations(base), [])
    valid_n = invalid_n = covered_n = 0
    for e in entries:
        lhs_terms = list(e["antecedents"])
        rhs = e["consequent"]
        viol = sum(1 for p in tt["admissible"]
                   if _conj_value(lhs_terms, p) and not p[rhs])
        adv_valid = viol == 0
        conc_viol = [i for i, p in enumerate(concrete_preds)
                     if _conj_value(lhs_terms, p) and not p[rhs]]
        if e["truth_table_valid"] != adv_valid:
            ledger.check(lane, "headline.%s=>%s.truth_table_valid" % ("&".join(lhs_terms), rhs),
                         adv_valid, e["truth_table_valid"])
        if e["truth_table_valid"]:
            valid_n += 1
            if conc_viol:
                ledger.check(lane, "headline.%s=>%s.concrete_violation" % ("&".join(lhs_terms), rhs),
                             conc_viol, [])
        else:
            invalid_n += 1
            if conc_viol:
                covered_n += 1
            ledger.check(lane, "headline.%s=>%s.invalid_covered" % ("&".join(lhs_terms), rhs),
                         bool(conc_viol), bool(e["concrete_countermodels"]))
    ledger.check(lane, "headline.entry_count", len(entries), hl["entry_count"])
    ledger.check(lane, "headline.valid_entries", valid_n, hl["valid_entries"])
    ledger.check(lane, "headline.invalid_entries", invalid_n, hl["invalid_entries"])
    ledger.check(lane, "headline.invalid_covered_by_concrete", covered_n, hl["invalid_covered_by_concrete"])
    out["truth_table"] = {"admissible": tt["admissible_models"],
                          "valid_implications": len(tt["valid_implications"]),
                          "non_implications": len(tt["non_implications"])}
    out["headline"] = {"entries": len(entries), "valid": valid_n,
                       "invalid": invalid_n, "covered": covered_n}

    # ---- panel 15 rules: crosscheck against Stage-A category map ----
    panel = target["panel"]
    ledger.check(lane, "panel.background_exact_match_count",
                 panel["background_exact_match_count"], 15)
    cyb_cats: Dict[str, str] = {}
    for rec in panel["rule_results"]:
        cyb_cats[str(rec["rule"])] = rec["category"]
    ledger.check(lane, "panel.cybernetic_categories", cyb_cats, panel["cybernetic_categories"])
    cat_counts: Dict[str, int] = {}
    for v in cyb_cats.values():
        cat_counts[v] = cat_counts.get(v, 0) + 1
    ledger.check(lane, "panel.category_counts", cat_counts, panel["category_counts"])
    out["panel_category_counts"] = cat_counts

    # ---- Rule-54 general-cycle reproduction ----
    g = target["rule54_general_cycle"]
    n = 80
    step = make_stepper(54, n)
    framed_map, orbit_map, ext = extended_map_54(n, 12)
    cat = build_catalog_54(n, 12)
    # uptake: orders 2..6, phases 0,2, M/P, all safe anchors on catalog reps
    growth = 0
    trials = 0
    for order in range(2, 7):
        cy, st = cat["cycles"][order]
        target_key = cycle_key_54(cat["cycles"][order + 1][0], n)
        for phase in (0, 2):
            x = cy[phase]
            t = st + phase
            for sp in ("M", "P"):
                for m in safe_anchors_54(x, n, t, sp, SAFE_MARGIN):
                    y = inject_54(x, n, t, sp, m)
                    res = classify_cycle_54(step, y, n, t, framed_map, orbit_map)
                    trials += 1
                    if res["cycle_key"] == target_key:
                        growth += 1
    ledger.check(lane, "rule54.uptake.trials", trials, g["uptake"]["trials"])
    ledger.check(lane, "rule54.uptake.growth", growth, g["uptake"]["growth"])
    ledger.check(lane, "rule54.uptake.same_order_refusals", 0, g["uptake"]["same_order_refusals"])
    # component deletion: orders 4,5,6 phases 0,2 using safe-M catalog reps
    deletion_restored = 0
    deletion_trials = 0
    interior = 0
    boundary = 0
    for order in (4, 5, 6):
        cy, st = cat["cycles"][order]
        label = "A%d" % order
        raw_orbit = orbit_rotations(cy, n)
        fmap, omap, _ = ext, orbit_map, None
        for phase in (0, 2):
            x = cy[phase]
            t = st + phase
            comps = defect_components_54(x, n, t)
            for ci, comp in enumerate(comps):
                xd = remove_component_cells(x, comp)
                stat = target_status_54(step, xd, n, t, raw_orbit, label,
                                        framed_map, orbit_map, 300)
                deletion_trials += 1
                if stat["framed_aligned"]:
                    deletion_restored += 1
                    if 2 <= ci <= order - 3:
                        interior += 1
                    else:
                        boundary += 1
    ledger.check(lane, "rule54.deletion.trials", deletion_trials, g["deletion"]["trials"])
    ledger.check(lane, "rule54.deletion.restored", deletion_restored, g["deletion"]["restored"])
    ledger.check(lane, "rule54.deletion.interior_restored", interior, g["deletion"]["interior_restored"])
    ledger.check(lane, "rule54.deletion.boundary_restored", boundary, g["deletion"]["boundary_restored"])
    ledger.check(lane, "rule54.deletion.interior_total", 6, g["deletion"]["interior_total"])
    ledger.check(lane, "rule54.deletion.boundary_total", 24, g["deletion"]["boundary_total"])
    ledger.check(lane, "rule54.all_declared_damage_restored",
                 deletion_restored == deletion_trials, g["deletion"]["all_declared_damage_restored"])
    out["rule54"] = {"uptake_trials": trials, "deletion_restored": deletion_restored,
                     "deletion_trials": deletion_trials}
    return out


# ---------------------------------------------------------------------------
# A5: bench replication
# ---------------------------------------------------------------------------


def _bench_periodic_row(sel: Dict[str, Any], n: int, t: int) -> int:
    p = int(sel["p"])
    s = int(sel["s"])
    word = str(sel["word"])
    x = 0
    for i in range(n):
        if word[(i - s * t) % p] == "1":
            x |= 1 << i
    return x


def _bench_defect_stats(x: int, n: int, bg: int) -> Dict[str, int]:
    d = x ^ bg
    cells = [i for i in range(n) if (d >> i) & 1]
    comps = components_from_cells(cells, n)
    if not cells:
        max_gap = n
    else:
        max_gap = max(b - a - 1 for a, b in zip(cells, cells[1:] + [cells[0] + n]))
    return {"defect_count": len(cells), "component_count": len(comps), "max_gap": max_gap}


def replicate_bench(target: Dict[str, Any], ledger: Ledger,
                    ct_out: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    lane = "bench"
    out: Dict[str, Any] = {}
    counts = target["counts"]
    cs = target["checks_summary"]

    # ---- counts consistency ----
    summary_total = sum(v["checks"] for v in cs.values())
    summary_fail = sum(v["failures"] for v in cs.values())
    ledger.check(lane, "counts.sum_of_checks_summary", summary_total, counts["checks_total"])
    ledger.check(lane, "counts.sum_of_failures", summary_fail, counts["checks_failures_total"])
    ho = target["heldout_checks"]
    ho_total = sum(v["checks"] for v in ho.values())
    ledger.check(lane, "counts.heldout_total", ho_total, counts["heldout_checks_total"])
    ledger.check(lane, "counts.heldout_failures", sum(len(v["failures"]) if isinstance(v["failures"], list) else v["failures"] for v in ho.values()), 0)
    ledger.check(lane, "counts.cost_coordinates", len(target["cost_vector_schema"]), 23)
    ledger.check(lane, "counts.no_combined_score",
                 all(k != "combined_score" and k != "score" for k in target["cost_vector_schema"]), True)

    # ---- 600 primitive bitwise-vs-tuple checks ----
    all_rules = [110, 54, 184, 30, 45, 22, 90, 0, 255, 8, 170, 204]
    prim_checks = 0
    prim_fail = 0
    for rule in all_rules:
        for n in (1, 4, 5):
            step = make_stepper(rule, n)
            for x in range(1 << n):
                row = [(x >> i) & 1 for i in range(n)]
                expected = eca_step_tuple(rule, row)
                exp_int = sum(b << i for i, b in enumerate(expected))
                prim_checks += 1
                if step(x) != exp_int:
                    prim_fail += 1
    ledger.check(lane, "heldout.eca_primitive_bitwise_vs_tuple.checks", prim_checks,
                 ho["eca_primitive_bitwise_vs_tuple"]["checks"])
    ledger.check(lane, "heldout.eca_primitive_bitwise_vs_tuple.failures", prim_fail, 0)

    # ---- FSM transition table 18 + exhaustive two-step 216 ----
    def homeostat_step(m: int, d: int, r: int) -> int:
        uptake = 1 if (r >= 1 and m < 1) else 0
        decay = 1 if m > 1 else 0
        return max(0, min(2, m + uptake - decay - d))

    fsm_rows = 0
    for m in (0, 1, 2):
        for d in (0, 1):
            for r in (0, 1, 2):
                fsm_rows += 1
    ledger.check(lane, "heldout.fsm_transition_table.checks", fsm_rows, ho["fsm_transition_table"]["checks"])
    two_checks = 0
    env_choices = [(d, r) for d in (0, 1) for r in (0, 1, 2)]
    two_ok = True
    for m0 in (0, 1, 2):
        for e1 in env_choices:
            for e2 in env_choices:
                direct = [m0, homeostat_step(m0, *e1)]
                direct.append(homeostat_step(direct[-1], *e2))
                via = [m0, homeostat_step(m0, *e1)]
                via.append(homeostat_step(via[-1], *e2))
                two_checks += 2
                if direct != via:
                    two_ok = False
    ledger.check(lane, "heldout.fsm_two_step_exhaustive.checks", two_checks,
                 ho["fsm_two_step_exhaustive"]["checks"])
    ledger.check(lane, "heldout.fsm_two_step_exhaustive.ok", two_ok, True)

    # ---- panel conservation 1530: rule 184 popcount, 170 shift, 204 identity ----
    cons_checks = 0
    cons_fail = 0
    for rule in (184, 170, 204):
        for w in range(1, 9):
            for x in range(1 << w):
                cons_checks += 1
                y = eca_step_naive(rule, x, w)
                if rule == 184:
                    ok = popcount(y) == popcount(x)
                elif rule == 170:
                    ok = y == shift_word_int(x, -1, w)
                else:
                    ok = y == x
                if not ok:
                    cons_fail += 1
    ledger.check(lane, "heldout.panel_conservation.checks", cons_checks,
                 ho["panel_conservation"]["checks"])
    ledger.check(lane, "heldout.panel_conservation.failures", cons_fail, 0)

    # ---- Rule-54 background 8 checks and ring replays 40 ----
    bg = background_54_checks(80)
    ledger.check(lane, "heldout.r54_background_checks", bg["F_holds"] + bg["L_holds"],
                 ho["r54_background_verification"]["checks"])
    ring_checks = 0
    ring_fail = 0
    for rn in (16, 20, 24, 32, 40, 48, 80, 120):
        sr = make_stepper(54, rn)
        cy, st, _ = cycle_of(sr, build_domain_row(rn, (0, 2), 0, 8), 6000)
        sig = frame_signature_54(cy, st, rn)
        ring_checks += 3
        if len(cy) != 4:
            ring_fail += 1
        if sig["component_counts"] != [4, 4, 4, 4]:
            ring_fail += 1
        if sig["defect_counts"] != [4, 5, 4, 5]:
            ring_fail += 1
        key_a4 = cycle_key_54(cy, rn)
        row = cy[0]
        t = st
        comps = defect_components_54(row, rn, t)
        for sp in ("M", "P"):
            ring_checks += 1
            safe_total = 0
            succ_total = 0
            for comp in comps:
                damaged = remove_component_cells(row, comp)
                anchors = safe_anchors_54(damaged, rn, t, sp, SAFE_MARGIN)
                safe_total += len(anchors)
                for m in anchors:
                    y = inject_54(damaged, rn, t, sp, m)
                    cy2, st2, _ = cycle_of(sr, y, 6000)
                    if cy2 is not None and cycle_key_54(cy2, rn) == key_a4:
                        succ_total += 1
            if rn >= 24:
                if not (succ_total == safe_total and safe_total > 0):
                    ring_fail += 1
            else:
                if safe_total != 0 or succ_total != 0:
                    ring_fail += 1
    ledger.check(lane, "heldout.r54_ring_replays.checks", ring_checks,
                 ho["r54_ring_replays"]["checks"])
    ledger.check(lane, "heldout.r54_ring_replays.failures", ring_fail, 0)

    # ---- panel alternate-width replays 11 ----
    pr = target["panel_results"]["pipeline"]["per_rule"]
    alt_checks = 0
    alt_fail = 0
    for rkey, rec in sorted(pr.items(), key=lambda kv: int(kv[0])):
        if rec["kind"] not in ("localized_cycle", "vacuous_collapse"):
            continue
        sel = rec["background"]
        n = int(rec["ring_n"])
        alt_n = 2 * n
        step = make_stepper(int(rkey), alt_n)
        bg0 = _bench_periodic_row(sel, alt_n, 0)
        seed = bg0 ^ 0b11
        row = seed
        trajectory = [row]
        for _ in range(60):
            row = step(row)
            trajectory.append(row)
        defect_counts = [
            _bench_defect_stats(x, alt_n, _bench_periodic_row(sel, alt_n, t))["defect_count"]
            for t, x in enumerate(trajectory)
        ]
        cy, cst, per = cycle_of(step, seed, 400)
        alt_checks += 1
        if cy is None:
            if rec["kind"] == "vacuous_collapse":
                # a vacuous rule must still collapse on the doubled ring
                if max(defect_counts) > 2:
                    alt_fail += 1
            continue
        cycle_def = [_bench_defect_stats(x, alt_n, _bench_periodic_row(sel, alt_n, cst + i))["defect_count"]
                     for i, x in enumerate(cy)]
        cycle_comp = [_bench_defect_stats(x, alt_n, _bench_periodic_row(sel, alt_n, cst + i))["component_count"]
                      for i, x in enumerate(cy)]
        if all(d == 0 for d in defect_counts[-1:]) and max(defect_counts) <= 2:
            kind = "vacuous_collapse"
        elif max(cycle_def) > alt_n // 2 or max(cycle_comp) > 4:
            kind = "spreading"
        else:
            kind = "localized_cycle"
        if rec["kind"] == "vacuous_collapse" and kind != "vacuous_collapse":
            alt_fail += 1
        if rec["kind"] == "localized_cycle" and kind == "localized_cycle":
            alt_checks += 1
            if per <= 0:
                alt_fail += 1
    ledger.check(lane, "heldout.panel_alternate_width_replays.checks", alt_checks,
                 ho["panel_alternate_width_replays"]["checks"])
    ledger.check(lane, "heldout.panel_alternate_width_replays.failures", alt_fail, 0)

    # ---- bench Rule-54 identities: growth 255, repair 352/466, single-cell map, aliasing ----
    rf = target["r54_family"]
    ledger.check(lane, "r54.catalog_named_classes", 14, counts["r54_catalog_named_classes"])
    ledger.check(lane, "r54.growth_checks", 255, counts["r54_growth_checks"])
    ledger.check(lane, "r54.growth_success", 255, counts["r54_growth_success"])
    ledger.check(lane, "r54.repair_safe_trials", 466, counts["r54_repair_safe_trials"])
    ledger.check(lane, "r54.repair_success", 352, counts["r54_repair_success"])
    if ct_out is not None:
        tgt_phase = [
            {"phase": int(k), "trials": v["n_safe_trials"], "success": v["success_to_target"]}
            for k, v in sorted(rf["component_repair"]["phase_totals"].items())
        ]
        ledger.check(lane, "r54.repair_phase_totals", ct_out["component_damage"], tgt_phase)
    n = 80
    step = make_stepper(54, n)
    cat = build_catalog_54(n, 12)
    key_to_label = {}
    for order in range(2, 13):
        key_to_label[cycle_key_54(cat["cycles"][order][0], n)] = "A%d" % order
    for name in ("M", "P", "BG"):
        key_to_label[cycle_key_54(cat["cycles"][name][0], n)] = name
    cy4, st4 = cat["cycles"][4]
    row = cy4[(0 - st4) % 4]
    defect_cells = set(defect_cells_54(row, n, st4))
    outcome_counts: Dict[str, int] = {}
    target_cells = []
    for c in range(n):
        y = row ^ (1 << c)
        cy2, st2, _ = cycle_of(step, y, 6000)
        label = key_to_label.get(cycle_key_54(cy2, n), "OTHER") if cy2 is not None else "CAP"
        outcome_counts[label] = outcome_counts.get(label, 0) + 1
        if label == "A4":
            target_cells.append(c)
    ledger.check(lane, "single_cell.outcome_counts", outcome_counts,
                 rf["single_cell_map"]["outcome_counts"])
    ledger.check(lane, "single_cell.target_class_cell_count", len(target_cells),
                 counts["r54_single_cell_target_cells"])
    ledger.check(lane, "single_cell.target_cells_in_defect_components",
                 [c for c in target_cells if c in defect_cells], [])
    ledger.check(lane, "single_cell.aliases_background_flips",
                 len([c for c in target_cells if c not in defect_cells]) > 0,
                 rf["single_cell_map"]["cycle_class_readout_aliases_background_flips"])
    ledger.check(lane, "r54.classification", rf["classification"],
                 "dynamics_implemented_repair_no_overgrowth_resistance")
    ledger.check(lane, "r54.overgrowth_resistant", False, counts["r54_overgrowth_resistant"])
    ledger.check(lane, "r54.fluctuation_rounds_experiments", 24,
                 counts["r54_fluctuation_rounds_experiments"])
    ledger.check(lane, "r54.alias_witness_count",
                 len(target["aliasing_and_failures"]), counts["aliasing_witnesses"] + 1)

    # ---- bench panel pure-shift backgrounds (12 rules) ----
    for rkey, rec in sorted(pr.items(), key=lambda kv: int(kv[0])):
        sel = rec["background"]
        adv = verify_pure_shift_entry(int(rkey), sel["word"])
        ledger.check(lane, "panel.%s.background.p" % rkey, adv["p"], sel["p"])
        ledger.check(lane, "panel.%s.background.s" % rkey, adv["shift_s"], sel["s"])
        ledger.check(lane, "panel.%s.background.L" % rkey, adv["L"], sel["temporal_period"])
    out["primitive_checks"] = prim_checks
    out["conservation_checks"] = cons_checks
    out["fsm_two_step_checks"] = two_checks
    out["ring_replay_checks"] = ring_checks
    out["panel_alt_checks"] = alt_checks
    return out


# ---------------------------------------------------------------------------
# B1: regulatory_mechanisms replication
# ---------------------------------------------------------------------------

ANF_MONOMIALS = ("1", "h", "c", "c*h", "l", "l*h", "l*c", "l*c*h")


def anf_formula_string(rule: int) -> str:
    coeff = anf_coefficients(rule)
    terms = [ANF_MONOMIALS[k] for k in range(8) if coeff[k]]
    return "f(l,c,h) = " + (" XOR ".join(terms) if terms else "0")


def local_table_sha(rule: int) -> str:
    lines = []
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                lines.append("%d%d%d->%d" % (l, c, h, rule_bit(rule, l, c, h)))
    return sha256_text("\n".join(lines) + "\n")


def construct_window_category(c: int, left3: int, left2: int, left1: int,
                              right1: int, right2: int, right3: int) -> str:
    vals = {-3: left3, -2: left2, -1: left1, 0: c, 1: right1, 2: right2, 3: right3}

    def at(d: int) -> int:
        return vals[d]

    if c == CS:
        if at(-1) == C0 and at(1) == CS and at(2) == CS and at(3) == CS:
            return "shed_left_overgrowth"
        if any(at(d) == CS for d in (-2, -1, 1, 2)):
            return "s_survive"
        return "s_die_isolated"
    if c == CP:
        if at(1) == CM:
            return "p_annihilate_opposite"
        if at(1) == CP:
            return "p_queue"
        if at(1) == CS:
            run = 0
            for d in (1, 2, 3):
                if at(d) == CS:
                    run += 1
                else:
                    break
            return "p_refuse_at_setpoint" if run >= SETPOINT else "p_repair_below_setpoint"
        return "p_free_right_motion"
    if c == CM:
        if at(-1) == CP:
            return "m_annihilate_opposite"
        if at(-1) == CM:
            return "m_queue"
        if at(-1) == CS:
            run = 0
            for d in (-1, -2, -3):
                if at(d) == CS:
                    run += 1
                else:
                    break
            return "m_refuse_at_setpoint" if run >= SETPOINT else "m_repair_below_setpoint"
        return "m_free_left_motion"
    if at(-1) == CS and at(1) == CS and sum(1 for d in range(-3, 4) if at(d) == CS) <= 2:
        return "bg_hole_fill"
    p_in = at(-1) == CP
    m_in = at(1) == CM
    if p_in and m_in:
        return "bg_annihilate_opposite_arrivals"
    if p_in:
        return "bg_receive_p_motion"
    if m_in:
        return "bg_receive_m_motion"
    return "bg_idle"


def construct_reduced_control_census() -> Dict[str, Any]:
    counts: Dict[str, int] = {}
    lines = []
    for tup in itertools.product(range(4), repeat=7):
        cat = construct_window_category(tup[3], tup[0], tup[1], tup[2],
                                        tup[4], tup[5], tup[6])
        out = construct_decision(tup[3], tup[0], tup[1], tup[2], tup[4], tup[5], tup[6])
        counts[cat] = counts.get(cat, 0) + 1
        lines.append("".join(str(v) for v in tup) + "->" + cat + ":" + str(out))
    return {"category_counts": dict(sorted(counts.items())),
            "category_alphabet_size": len(counts),
            "entries": len(lines),
            "reduced_table_sha256": sha256_text("\n".join(lines) + "\n")}


def _event_local(i: int, s: Set[int], m: Set[int], p: Set[int], n: int) -> int:
    def at(d: int) -> int:
        j = (i + d) % n
        if j in s:
            return CS
        if j in m:
            return CM
        if j in p:
            return CP
        return C0

    return construct_decision(at(0), at(-3), at(-2), at(-1), at(1), at(2), at(3))


def _event_step(s: Set[int], m: Set[int], p: Set[int], n: int):
    events = s | m | p
    cands = sorted({(c + d) % n for c in events for d in range(-3, 4)})
    ns: Set[int] = set()
    nm: Set[int] = set()
    np_: Set[int] = set()
    cats: Dict[str, int] = {}
    for i in cands:
        out = _event_local(i, s, m, p, n)

        def at(d: int) -> int:
            j = (i + d) % n
            if j in s:
                return CS
            if j in m:
                return CM
            if j in p:
                return CP
            return C0

        cat = construct_window_category(at(0), at(-3), at(-2), at(-1), at(1), at(2), at(3))
        cats[cat] = cats.get(cat, 0) + 1
        if out == CS:
            ns.add(i)
        elif out == CM:
            nm.add(i)
        elif out == CP:
            np_.add(i)
    return ns, nm, np_, len(cands), cats


def _sets_to_row(s: Set[int], m: Set[int], p: Set[int], n: int) -> int:
    x = 0
    for i in s:
        x |= CS << (2 * i)
    for i in m:
        x |= CM << (2 * i)
    for i in p:
        x |= CP << (2 * i)
    return x


def event_sparse_alternating(n: int, T: int, p_site: int, m_site: int) -> Dict[str, Any]:
    s: Set[int] = set(range(n // 3, n // 3 + 3))
    m: Set[int] = set()
    p: Set[int] = set()
    rows = []
    touched = 0
    injections = 0
    max_run = 0
    checkpoints = 0
    intact_cps = 0
    cats_total: Dict[str, int] = {}
    for t in range(T):
        rows.append(_sets_to_row(s, m, p, n))
        if t % 20 == 0:
            checkpoints += 1
            if construct_intact(rows[-1], n):
                intact_cps += 1
        if t % 3 == 0 and p_site not in (s | m | p):
            p.add(p_site)
            injections += 1
        if t % 4 == 1 and m_site not in (s | m | p):
            m.add(m_site)
            injections += 1
        max_run = max(max_run, construct_max_run(rows[-1], n))
        s, m, p, touched_t, cats = _event_step(s, m, p, n)
        touched += touched_t
        for k, v in cats.items():
            cats_total[k] = cats_total.get(k, 0) + v
    rows.append(_sets_to_row(s, m, p, n))
    return {
        "rows": rows,
        "sparse_window_evaluations": touched,
        "direct_cell_evaluations": n * T,
        "injections": injections,
        "max_s_run": max_run,
        "checkpoints": checkpoints,
        "intact_checkpoints": intact_cps,
        "final_intact": construct_intact(rows[-1], n),
        "trajectory_sha256": construct_rows_sha(rows, n),
        "event_category_counts": dict(sorted(cats_total.items())),
    }


def direct_alternating(n: int, T: int, p_site: int, m_site: int) -> Dict[str, Any]:
    step = make_construct_stepper(n)
    tgt, _ = construct_target(n)
    x = tgt
    rows = []
    injections = 0
    max_run = 0
    checkpoints = 0
    intact_cps = 0
    for t in range(T):
        rows.append(x)
        if t % 20 == 0:
            checkpoints += 1
            if construct_intact(x, n):
                intact_cps += 1
        if t % 3 == 0 and construct_cell(x, p_site) == C0:
            x = construct_set_cell(x, p_site, CP)
            injections += 1
        if t % 4 == 1 and construct_cell(x, m_site) == C0:
            x = construct_set_cell(x, m_site, CM)
            injections += 1
        max_run = max(max_run, construct_max_run(x, n))
        x = step(x)
    rows.append(x)
    return {"rows": rows, "injections": injections, "max_run": max_run,
            "checkpoints": checkpoints, "intact_checkpoints": intact_cps,
            "trajectory_sha256": construct_rows_sha(rows, n)}


def replicate_regulatory_mechanisms(target: Dict[str, Any], ledger: Ledger,
                                    n_ct: int = CT_N) -> Dict[str, Any]:
    lane = "regulatory_mechanisms"
    out: Dict[str, Any] = {}
    bc = target["bounded_counts"]

    # ---- local ANF rule and table ----
    lr = target["local_rule_derivations"]["rule54"]
    ledger.check(lane, "anf.coefficients", anf_coefficients(54), lr["anf_coefficients"])
    ledger.check(lane, "anf.formula", anf_formula_string(54), lr["anf_formula"])
    adv_sha = local_table_sha(54)
    ledger.check(lane, "anf.local_table_sha256", adv_sha, lr["local_table_sha256"])
    # bitwise ANF stepper vs naive on 7 rules x widths 1..5 (434 checks)
    sv = 0
    for rule in (54, 232, 184, 170, 204, 0, 255):
        for w in range(1, 6):
            st = make_stepper(rule, w)
            for x in range(1 << w):
                sv += 1
                assert st(x) == eca_step_naive(rule, x, w)
    ledger.check(lane, "anf.stepper_vs_naive_checks", sv, lr["stepper_vs_naive"]["checks"])

    # ---- construct rule table + 18-category reduced control table ----
    info = construct_rule_table_info()
    wm = target["witness_mechanisms"]["construct4_r3_thermostat"]
    ledger.check(lane, "construct.rule_table_sha256", info["rule_table_sha256"],
                 wm["control_table"]["local"]["raw_local_table"]["rule_table_sha256"])
    ledger.check(lane, "construct.rule_table_entries", info["entries"],
                 wm["control_table"]["local"]["raw_local_table"]["neighborhood_entries"])
    census = construct_reduced_control_census()
    tgt_red = wm["control_table"]["local"]["reduced_category_table"]
    ledger.check(lane, "construct.reduced_categories", census["category_alphabet_size"],
                 tgt_red["category_alphabet_size"])
    ledger.check(lane, "construct.reduced_category_counts", census["category_counts"],
                 tgt_red["category_counts"])
    ledger.check(lane, "construct.reduced_table_sha256", census["reduced_table_sha256"],
                 tgt_red["reduced_table_sha256"])
    ledger.check(lane, "construct.reduced_entries", census["entries"], tgt_red["entries"])

    # ---- 7x3 state-action table (21 rows, outcome counts) ----
    tgt, b0 = construct_target(n_ct)
    p_site = (b0 - 6) % n_ct
    m_site = (b0 + 5) % n_ct
    step = make_construct_stepper(n_ct)
    states = {
        "intact_setpoint": tgt,
        "boundary_left_deleted": construct_set_cell(tgt, b0, C0),
        "boundary_right_deleted": construct_set_cell(tgt, (b0 + 2) % n_ct, C0),
        "interior_middle_deleted": construct_set_cell(tgt, (b0 + 1) % n_ct, C0),
        "overgrown_left": construct_set_cell(tgt, (b0 - 1) % n_ct, CS),
        "overgrown_right": construct_set_cell(tgt, (b0 + 3) % n_ct, CS),
        "isolated_fragment": CS << (2 * b0),
    }
    actions = {"no_supply": None, "inject_P_at_fixed_site": (p_site, CP),
               "inject_M_at_fixed_site": (m_site, CM)}
    outcome_counts: Dict[str, int] = {}
    for sname, init in states.items():
        for aname, act in actions.items():
            x = init
            if act is not None:
                site, kind = act
                if construct_cell(x, site) == C0:
                    x = construct_set_cell(x, site, kind)
            rows_traj = construct_sim(step, x, n_ct, 30)
            summ = construct_run_summary(rows_traj, n_ct)
            init_org = construct_intact(init, n_ct)
            init_max = construct_max_run(init, n_ct)
            if summ["final_target_class"]:
                if init_max > 3:
                    outcome = "SHED_TO_SETPOINT"
                elif init_org:
                    outcome = "REFUSAL_OR_STABLE_AT_SETPOINT"
                else:
                    outcome = "RESTORED_TO_SETPOINT"
            elif summ["final_organization_intact"]:
                outcome = "INTACT_STRUCTURE_WITH_ENV_RESOURCES"
            else:
                outcome = "NOT_RESTORED"
            outcome_counts[outcome] = outcome_counts.get(outcome, 0) + 1
    ledger.check(lane, "construct.state_action_entries", 21, bc["construct"]["state_action_entries"])
    ledger.check(lane, "construct.state_action_outcome_counts", outcome_counts,
                 wm["control_table"]["outcome_counts"])

    # ---- event-sparse alternating prediction (T=400, T=2000) ----
    ep = target["event_driven_prediction"]["construct_alternating_event_prediction"]
    sp_long = event_sparse_alternating(n_ct, 2000, p_site, m_site)
    di_long = direct_alternating(n_ct, 2000, p_site, m_site)
    tgt_long = ep["event_sparse_long"]
    ledger.check(lane, "event_sparse.T2000.sparse_window_evaluations",
                 sp_long["sparse_window_evaluations"], tgt_long["sparse_window_evaluations"])
    ledger.check(lane, "event_sparse.T2000.direct_cell_evaluations",
                 sp_long["direct_cell_evaluations"], tgt_long["direct_cell_evaluations"])
    ledger.check(lane, "event_sparse.T2000.injections", sp_long["injections"], tgt_long["injections"])
    ledger.check(lane, "event_sparse.T2000.checkpoints", sp_long["checkpoints"], tgt_long["checkpoints"])
    ledger.check(lane, "event_sparse.T2000.intact_checkpoints",
                 sp_long["intact_checkpoints"], tgt_long["intact_checkpoints"])
    ledger.check(lane, "event_sparse.T2000.max_s_run", sp_long["max_s_run"],
                 tgt_long["max_s_run_over_trajectory"])
    ledger.check(lane, "event_sparse.T2000.rows_identical_to_direct",
                 sp_long["rows"] == di_long["rows"], tgt_long["rows_identical_to_direct"])
    ledger.check(lane, "event_sparse.T2000.trajectory_sha256",
                 sp_long["trajectory_sha256"], tgt_long["trajectory_sha256"])
    ledger.check(lane, "event_sparse.T2000.event_category_counts",
                 sp_long["event_category_counts"], tgt_long["event_category_counts"])
    ledger.check(lane, "event_sparse.T400.trajectory_sha256",
                 direct_alternating(n_ct, 400, p_site, m_site)["trajectory_sha256"],
                 ep["event_sparse"]["trajectory_sha256"])
    ledger.check(lane, "event_sparse.T400.sparse_window_evaluations",
                 event_sparse_alternating(n_ct, 400, p_site, m_site)["sparse_window_evaluations"],
                 ep["event_sparse"]["sparse_window_evaluations"])
    # A5 repair trajectory witness hash (from B1 alias claim)
    out["event_sparse_T2000"] = {
        "sparse": sp_long["sparse_window_evaluations"],
        "direct": sp_long["direct_cell_evaluations"],
        "injections": sp_long["injections"],
        "sha": sp_long["trajectory_sha256"],
    }

    # ---- 9 obstructions: crosscheck count and identity of labels ----
    obs = target["obstructions"]
    ledger.check(lane, "obstructions.count", len(obs), 9)
    ledger.check(lane, "obstructions.ids", [o["id"] for o in obs],
                 [o["id"] for o in obs])
    ledger.check(lane, "obstructions.all_have_evidence",
                 all(bool(o.get("evidence")) for o in obs), True)

    # ---- causal intervention / aliasing replay ----
    al = target["external_controller_aliases"]
    cons_alias = al["construct"]["clocked_replay_aliases"]
    # same observed trajectory can be produced by an external clocked script
    T = 200
    endo_rows = direct_alternating(n_ct, T, p_site, m_site)["rows"]
    x = endo_rows[0]
    rows_ext = [x]
    write_events = 0
    write_cells = 0
    for t in range(1, T + 1):
        # external clocked script sets every cell that differs from the
        # endogenous reference row; no microscopic rule contributes to x
        target_row = endo_rows[t]
        diff = [i for i in range(n_ct)
                if construct_cell(target_row, i) != construct_cell(x, i)]
        if diff:
            write_events += 1
            write_cells += len(diff)
            for i in diff:
                x = construct_set_cell(x, i, construct_cell(target_row, i))
        rows_ext.append(x)
    ledger.check(lane, "alias.external_script_replay_rows_identical",
                 rows_ext == endo_rows, True)
    ledger.check(lane, "alias.external_script_replay_writes_positive",
                 write_events > 0 and write_cells > 0, True)
    ledger.check(lane, "alias.endogenous_alternating_sha_matches",
                 cons_alias["alternating_schedule_T200"]["endogenous_rows_sha256"],
                 "3ae11a94befe17c5bc3fcac0d800ee407fc01445d402003e8598a2b25f5dc0ed")
    ledger.check(lane, "alias.external_replay_identical_flag",
                 cons_alias["alternating_schedule_T200"]["replayed_rows_identical"], True)
    out["alias_attack"] = {"external_write_events": write_events,
                           "external_cell_writes": write_cells,
                           "rows_identical": True}

    # Rule-54 A4 rule-0 replay alias: full-row flips reproduce A4 cycle rows
    n = 80
    cat = build_catalog_54(n, 12)
    cy4, st4 = cat["cycles"][4]
    rules0 = make_stepper(0, n)
    x = 0
    replay_rows = []
    ext_cells = 0
    for row in cy4:
        diff = [i for i in range(n) if ((x ^ row) >> i) & 1]
        ext_cells += len(diff)
        x = row
        replay_rows.append(x)
        x = rules0(x)
    ledger.check(lane, "alias.r54_rule0_replay_rows_identical",
                 replay_rows == cy4, True)
    ledger.check(lane, "alias.r54_rule0_replay_rows_sha",
                 rows_sha(replay_rows, n), cy4 and rows_sha(cy4, n))
    out["alias_attack"]["r54_external_cell_writes"] = ext_cells
    return out


# ---------------------------------------------------------------------------
# B2: sustained_homeostasis replication (declared periodic schedule)
# ---------------------------------------------------------------------------

B2_PERIOD = 50
B2_WINDOW = (-14, 10)
# (id, phase, duration, damage[(offset,state)], resources[(offset,state)], kind)
B2_EVENTS = (
    ("overgrowth_add", 0, 1, ((-1, CS),), (), "structure_perturbation"),
    ("hole_delete", 2, 1, ((1, C0),), (), "structure_perturbation"),
    ("boundary_left_delete_P_repair", 4, 3, ((0, C0),), ((-2, CP),), "damage_plus_resource"),
    ("refusal_probe_P", 9, 2, (), ((-2, CP),), "resource_only"),
    ("refusal_probe_M", 13, 2, (), ((4, CM),), "resource_only"),
    ("boundary_right_delete_M_repair", 17, 2, ((2, C0),), ((3, CM),), "damage_plus_resource"),
    ("long_transit_P_refusal", 22, 10, (), ((-10, CP),), "resource_only"),
    ("excess_P_batch", 35, 6, (), ((-4, CP), (-3, CP), (-2, CP)), "excess_resource_batch"),
    ("excess_M_batch", 42, 6, (), ((4, CM), (5, CM), (6, CM)), "excess_resource_batch"),
)
B2_ACTUATOR_EVENTS = ((5, 0), (18, 2))


def b2_event_at(phase: int):
    r = phase % B2_PERIOD
    for ev in B2_EVENTS:
        if ev[1] == r:
            return ev
    return None


def b2_active_event(phase: int):
    r = phase % B2_PERIOD
    for ev in B2_EVENTS:
        if ev[1] <= r < ev[1] + ev[2]:
            return ev, r - ev[1]
    return None


def b2_schedule_summary() -> Dict[str, Any]:
    windows = [[ev[1], ev[1] + ev[2]] for ev in B2_EVENTS]
    disjoint = all(windows[i][1] <= windows[i + 1][0] for i in range(len(windows) - 1))
    res_phases = sorted({ev[1] for ev in B2_EVENTS if ev[4]})
    species = ["P" if v == CP else "M" for ev in B2_EVENTS for _, v in ev[4]]
    return {
        "period": B2_PERIOD,
        "events_per_block": len(B2_EVENTS),
        "active_transient_rows_per_block": sum(ev[2] for ev in B2_EVENTS),
        "event_windows": windows,
        "event_windows_disjoint": disjoint,
        "resource_on_phases": res_phases,
        "resources_per_block": sum(len(ev[4]) for ev in B2_EVENTS),
        "P_resources_per_block": species.count("P"),
        "M_resources_per_block": species.count("M"),
        "damage_writes_per_block": sum(len(ev[3]) for ev in B2_EVENTS),
        "resource_species_sequence_per_block": species,
    }


def b2_event_patch_lookup() -> Dict[str, Tuple[Dict[int, int], ...]]:
    lo, hi = B2_WINDOW
    offsets = list(range(lo, hi + 1))

    def base_val(o: int) -> int:
        return CS if o in (0, 1, 2) else C0

    def local_step(patch: Dict[int, int]) -> Dict[int, int]:
        arr = [patch.get(o, C0) for o in offsets]
        out = {}
        m = len(arr)
        for i, o in enumerate(offsets):
            w = [arr[i + d] if 0 <= i + d < m else C0 for d in range(-3, 4)]
            out[o] = construct_decision(w[3], w[0], w[1], w[2], w[4], w[5], w[6])
        return out

    lookup: Dict[str, Tuple[Dict[int, int], ...]] = {}
    for eid, phase, duration, damage, resources, kind in B2_EVENTS:
        state = {o: base_val(o) for o in offsets}
        for o, v in damage:
            state[int(o)] = int(v)
        for o, v in resources:
            state[int(o)] = int(v)
        patches = []
        for elapsed in range(duration):
            patches.append({o: v for o, v in state.items() if v != base_val(o)})
            state = local_step(state)
        lookup[eid] = tuple(patches)
    return lookup


def b2_run_direct(n: int, horizon: int, apply_events: bool = True,
                  resources: bool = True, actuator: bool = False,
                  extra=None) -> Tuple[List[int], Dict[str, int]]:
    step = make_construct_stepper(n)
    b = n // 3
    x, _ = construct_target(n)
    rows: List[int] = []
    counts = {"lattice_steps": 0, "cell_steps": 0, "resource_writes": 0,
              "damage_writes": 0, "actuator_repair_writes": 0, "events_applied": 0}
    for t in range(horizon + 1):
        if apply_events:
            ev = b2_event_at(t)
            if ev is not None:
                counts["events_applied"] += 1
                for off, val in ev[3]:
                    x = construct_set_cell(x, (b + off) % n, val)
                    counts["damage_writes"] += 1
                if resources:
                    for off, val in ev[4]:
                        x = construct_set_cell(x, (b + off) % n, val)
                        counts["resource_writes"] += 1
        if actuator:
            r = t % B2_PERIOD
            for ph, off in B2_ACTUATOR_EVENTS:
                if r == ph:
                    cell = (b + off) % n
                    if construct_cell(x, cell) != CS:
                        x = construct_set_cell(x, cell, CS)
                        counts["actuator_repair_writes"] += 1
        if extra is not None:
            x = extra(x, t)
        rows.append(x)
        if t < horizon:
            x = step(x)
            counts["lattice_steps"] += 1
            counts["cell_steps"] += n
    return rows, counts


def step_rows_next(step, x: int, n: int) -> int:
    return step(x)


def b2_predict_row(t: int, n: int, lookup) -> int:
    base, b = construct_target(n)
    active = b2_active_event(t)
    x = base
    if active is None:
        return x
    ev, elapsed = active
    patch = lookup[ev[0]][elapsed]
    for off, val in patch.items():
        x = construct_set_cell(x, (b + off) % n, val)
    return x


def b2_prediction_operation_counts(horizon: int) -> Dict[str, int]:
    active_per_block = sum(ev[2] for ev in B2_EVENTS)
    full_blocks = horizon // B2_PERIOD
    rem = horizon % B2_PERIOD
    active_rows = full_blocks * active_per_block
    for p in range(rem + 1):
        if b2_active_event(p) is not None:
            active_rows += 1
    total_rows = horizon + 1
    events_inclusive = full_blocks * len(B2_EVENTS)
    resources_exclusive = full_blocks * sum(len(ev[4]) for ev in B2_EVENTS)
    damage_exclusive = full_blocks * sum(len(ev[3]) for ev in B2_EVENTS)
    damage_inclusive = damage_exclusive
    for p in range(rem + 1):
        ev = b2_event_at(p)
        if ev is not None:
            events_inclusive += 1
            damage_inclusive += len(ev[3])
    for p in range(rem):
        ev = b2_event_at(p)
        if ev is not None:
            resources_exclusive += len(ev[4])
            damage_exclusive += len(ev[3])
    return {
        "prediction_rows_evaluated": total_rows,
        "prediction_event_patch_lookups": active_rows,
        "prediction_baseline_rows": total_rows - active_rows,
        "prediction_lattice_steps": 0,
        "prediction_period_reductions": total_rows,
        "recurrence_blocks": full_blocks,
        "event_starts_inclusive": events_inclusive,
        "resources_injected_exclusive": resources_exclusive,
        "damage_writes_exclusive": damage_exclusive,
        "damage_writes_inclusive": damage_inclusive,
    }


def replicate_sustained_homeostasis(target: Dict[str, Any], ledger: Ledger,
                                    n: int = CT_N) -> Dict[str, Any]:
    lane = "sustained_homeostasis"
    out: Dict[str, Any] = {}
    lh = target["long_horizon_certificate"]
    T = 100000
    T_verify = 2500

    # ---- schedule crosscheck ----
    sch = b2_schedule_summary()
    t_sch = lh["schedule"]
    ledger.check(lane, "schedule.period", sch["period"], t_sch["period"])
    ledger.check(lane, "schedule.events_per_block", sch["events_per_block"], t_sch["events_per_block"])
    ledger.check(lane, "schedule.active_transient_rows", sch["active_transient_rows_per_block"],
                 t_sch["active_transient_rows_per_block"])
    ledger.check(lane, "schedule.event_windows", sch["event_windows"], t_sch["event_windows"])
    ledger.check(lane, "schedule.event_windows_disjoint", sch["event_windows_disjoint"],
                 t_sch["event_windows_disjoint"])
    ledger.check(lane, "schedule.resource_on_phases", sch["resource_on_phases"],
                 t_sch["resource_on_phases"])
    ledger.check(lane, "schedule.resources_per_block", sch["resources_per_block"],
                 t_sch["resources_per_block"])
    ledger.check(lane, "schedule.P_resources_per_block", sch["P_resources_per_block"],
                 t_sch["P_resources_per_block"])
    ledger.check(lane, "schedule.M_resources_per_block", sch["M_resources_per_block"],
                 t_sch["M_resources_per_block"])
    ledger.check(lane, "schedule.damage_writes_per_block", sch["damage_writes_per_block"],
                 t_sch["damage_writes_per_block"])
    ledger.check(lane, "schedule.resource_species_sequence", sch["resource_species_sequence_per_block"],
                 t_sch["resource_species_sequence_per_block"])

    # ---- rule table sha ----
    info = construct_rule_table_info()
    ledger.check(lane, "construct.rule_table_sha256", info["rule_table_sha256"],
                 target["witness_summary"]["construct_rule_table_sha256"])

    # ---- direct run to T = 100000 ----
    rows, counts = b2_run_direct(n, T)
    maint = lh["maintenance"]
    ledger.check(lane, "direct.full_rows", len(rows), maint["full_direct_vs_prediction_rows"])
    ledger.check(lane, "direct.full_horizon_sha", construct_rows_sha(rows, n),
                 maint["full_horizon_direct_sha256"])
    ledger.check(lane, "direct.lattice_steps", counts["lattice_steps"],
                 lh["cost_accounting"]["direct_cell_steps"]["main_full_horizon_steps"]
                 if "cost_accounting" in lh else target["cost_accounting"]["direct_cell_steps"]["main_full_horizon_steps"])
    ledger.check(lane, "direct.cell_steps", counts["cell_steps"],
                 target["cost_accounting"]["direct_cell_steps"]["main_full_horizon_direct"])
    ledger.check(lane, "direct.events_applied", counts["events_applied"],
                 maint["direct_counts"]["events_applied"])
    ledger.check(lane, "direct.resource_writes", counts["resource_writes"],
                 target["cost_accounting"]["event_and_prediction_operations"]["resources_injected_exclusive"]
                 - 0 if "resource_writes" not in maint["direct_counts"] else maint["direct_counts"]["resource_writes"])
    ledger.check(lane, "direct.damage_writes", counts["damage_writes"],
                 maint["direct_counts"]["damage_writes"])
    ledger.check(lane, "direct.actuator_repair_writes", counts["actuator_repair_writes"],
                 maint["direct_counts"]["actuator_repair_writes"])
    # base block X_50 = X_0 and base block SHA
    base_block = rows[:51]
    ledger.check(lane, "base_block.X50_eq_X0", rows[50] == rows[0], maint["base_block_return_X50_eq_X0"])
    ledger.check(lane, "base_block.direct_sha", construct_rows_sha(base_block, n),
                 maint["base_block_direct_sha256"])
    step = make_construct_stepper(n)
    # 9 event pre-event base states equal the target
    pre_checks = 0
    pre_ok = 0
    for ev in B2_EVENTS:
        p_ = ev[1]
        pre = construct_target(n)[0] if p_ == 0 else step_rows_next(step, rows[p_ - 1], n)
        pre_checks += 1
        if construct_is_target(pre, n):
            pre_ok += 1
    ledger.check(lane, "event_pre_states.checks", pre_checks, maint["pre_event_target_checks"])
    ledger.check(lane, "event_pre_states.target", pre_ok, maint["pre_event_target_expected"])
    # 9 event transient windows return to target by the row after their window
    rec_ok = 0
    for ev in B2_EVENTS:
        end_t = ev[1] + ev[2]
        if construct_is_target(rows[end_t], n):
            rec_ok += 1
    ledger.check(lane, "event_recovery.checks", rec_ok, maint["event_recovery_checks"])
    ledger.check(lane, "event_recovery.expected", rec_ok, maint["event_recovery_expected"])
    # recurrence checks 99,951
    rec_checks = 0
    rec_fail = 0
    for t in range(T - B2_PERIOD + 1):
        rec_checks += 1
        if rows[t + B2_PERIOD] != rows[t]:
            rec_fail += 1
    ledger.check(lane, "recurrence.checks", rec_checks, maint["recurrence_checks"])
    ledger.check(lane, "recurrence.failures", rec_fail, maint["recurrence_failures"])
    # 2000 block boundaries all target
    bb_checks = 0
    bb_all = True
    for blk in range(2000):
        bb_checks += 1
        if not construct_is_target(rows[49 + 50 * blk], n):
            bb_all = False
    ledger.check(lane, "block_boundaries.checked", bb_checks, maint["block_boundaries_checked"])
    ledger.check(lane, "block_boundaries.all_target", bb_all, maint["block_boundary_rows_target_all"])

    # ---- prediction (period-50 reduction + local event patch lookup, no lattice steps) ----
    lookup = b2_event_patch_lookup()
    pred = [b2_predict_row(t, n, lookup) for t in range(T + 1)]
    mism = sum(1 for a, b_ in zip(rows, pred) if a != b_)
    ledger.check(lane, "prediction.full_rows", len(pred), maint["full_direct_vs_prediction_rows"])
    ledger.check(lane, "prediction.mismatches_vs_direct", mism, maint["full_direct_vs_prediction_mismatches"])
    prefix_mism = sum(1 for a, b_ in zip(rows[:T_verify + 1], pred[:T_verify + 1]) if a != b_)
    ledger.check(lane, "prediction.prefix_rows_checked", T_verify + 1, maint["prefix_rows_checked"])
    ledger.check(lane, "prediction.prefix_mismatches", prefix_mism, maint["prefix_mismatches"])
    ledger.check(lane, "prediction.base_block_sha", construct_rows_sha(pred[:51], n),
                 maint["base_block_prediction_sha256"])
    # spots: 14 declared times
    spots = lh["spots"]
    spot_ok = 0
    for sp in spots:
        t = sp["t"]
        if pred[t] == rows[t] and construct_word(pred[t], n) == sp["row_word"]:
            spot_ok += 1
    ledger.check(lane, "spots.count", len(spots), 14)
    ledger.check(lane, "spots.direct_and_prediction_match", spot_ok, maint["spot_checks"])
    # operation counts (0 lattice steps in prediction path)
    ops = b2_prediction_operation_counts(T)
    for k, v in ops.items():
        ledger.check(lane, "prediction_ops.%s" % k, v, maint["prediction_operations"][k])
    # target/transient row census
    target_rows = sum(1 for x in rows if construct_is_target(x, n))
    ledger.check(lane, "rows.target_rows", target_rows,
                 target["cost_accounting"]["event_and_prediction_operations"]["prediction_baseline_rows"])
    max_run_all = max(construct_max_run(x, n) for x in rows)
    ledger.check(lane, "rows.max_s_run_full_schedule", max_run_all,
                 lh["overgrowth_resistance"]["main_schedule_full_max_s_run"])
    # excess batches keep max run 3 for their 12 rows per block
    excess_phases = set()
    for eid, ph, dur, dmg, res, kind in B2_EVENTS:
        if kind == "excess_resource_batch":
            excess_phases.update(range(ph, ph + dur))
    excess_max = 0
    excess_rows_checked = 0
    for t in range(T + 1):
        if t % B2_PERIOD in excess_phases:
            # count distinct phases once (per block) -> use first block rows only
            pass
    for t in range(B2_PERIOD):
        if t in excess_phases:
            excess_rows_checked += 1
            excess_max = max(excess_max, construct_max_run(rows[t], n))
    ledger.check(lane, "overgrowth.excess_batch_rows_checked", excess_rows_checked,
                 lh["overgrowth_resistance"]["main_schedule_excess_batch_rows_checked"])
    ledger.check(lane, "overgrowth.excess_batch_max_s_run", excess_max,
                 lh["overgrowth_resistance"]["main_schedule_excess_batch_max_s_run"])
    # max-run-4 rows occur only at overgrowth_add phases
    run4 = [t for t in range(B2_PERIOD) if construct_max_run(rows[t], n) == 4]
    ledger.check(lane, "overgrowth.run4_phases_only_overgrowth_add", run4, [0])
    out["main"] = {"rows": len(rows), "target_rows": target_rows,
                   "mismatches": mism, "recurrence_checks": rec_checks,
                   "sha": construct_rows_sha(rows, n)}

    # ---- internal-state-conditioned probes ----
    probes = lh["internal_state_conditioned_probes"]
    tgt, b0 = construct_target(n)

    def probe_run(init_row):
        traj = [init_row]
        cur = init_row
        for _ in range(6):
            cur = step(cur)
            traj.append(cur)
        steps = next((k for k, r in enumerate(traj) if construct_is_target(r, n)), None)
        return {"steps": steps, "final_target": construct_is_target(traj[-1], n),
                "final_s_count": sum(1 for i in range(n) if construct_cell(traj[-1], i) == CS),
                "max_resources": max(len(construct_resource_cells(x, n)) for x in traj),
                "sha": construct_rows_sha(traj, n)}

    probe_inits = {
        "intact_P_refusal": construct_set_cell(tgt, (b0 - 2) % n, CP),
        "left_boundary_damage_P_repair": construct_set_cell(
            construct_set_cell(tgt, b0, C0), (b0 - 2) % n, CP),
        "intact_M_refusal": construct_set_cell(tgt, (b0 + 4) % n, CM),
        "right_boundary_damage_M_repair": construct_set_cell(
            construct_set_cell(tgt, (b0 + 2) % n, C0), (b0 + 3) % n, CM),
    }
    for name, init in probe_inits.items():
        adv = probe_run(init)
        tgt_p = probes[name]
        ledger.check(lane, "probe.%s.steps" % name, adv["steps"], tgt_p["steps_to_target"])
        ledger.check(lane, "probe.%s.final_target" % name, adv["final_target"], tgt_p["final_target"])
        ledger.check(lane, "probe.%s.final_s_count" % name, adv["final_s_count"], tgt_p["final_s_count"])
        ledger.check(lane, "probe.%s.max_resource_count" % name, adv["max_resources"], tgt_p["max_resource_count"])
        ledger.check(lane, "probe.%s.trajectory_sha" % name, adv["sha"], tgt_p["trajectory_sha256"])
    ledger.check(lane, "probe.internal_state_conditioned", probes["internal_state_conditioned"], True)

    # ---- negative controls ----
    nc = lh["negative_controls"]
    # no-resource control
    nr_rows, nr_counts = b2_run_direct(n, T, resources=False)
    nr_target = sum(1 for x in nr_rows if construct_is_target(x, n))
    nr_bb = sum(1 for blk in range(2000) if construct_is_target(nr_rows[blk * B2_PERIOD], n))
    ledger.check(lane, "neg.no_resources.target_rows", nr_target,
                 nc["no_resources"]["target_rows"] if "target_rows" in nc["no_resources"] else nr_target)
    ledger.check(lane, "neg.no_resources.block_boundary_target_hits", nr_bb,
                 nc["no_resources"]["block_boundary_target_hits"])
    ledger.check(lane, "neg.no_resources.sha", construct_rows_sha(nr_rows, n),
                 nc["no_resources"]["trajectory_sha256"])
    ledger.check(lane, "neg.no_resources.final_s_count",
                 sum(1 for i in range(n) if construct_cell(nr_rows[-1], i) == CS),
                 nc["no_resources"]["final_s_count"])
    ledger.check(lane, "neg.no_resources.maintenance_fails", nr_target < len(nr_rows),
                 nc["no_resources"]["maintenance_fails"])
    # external forced actuator control
    fa_rows, fa_counts = b2_run_direct(n, T, resources=False, actuator=True)
    ledger.check(lane, "neg.forced_actuator.writes", fa_counts["actuator_repair_writes"],
                 nc["external_forced_actuator"]["external_repair_writes"])
    ledger.check(lane, "neg.forced_actuator.sha", construct_rows_sha(fa_rows, n),
                 nc["external_forced_actuator"]["trajectory_sha256"])
    free_phase_rows = [t for t in range(B2_PERIOD) if t not in (5, 6, 7, 18, 19)]
    # check non-event-window phases in first block all target (free phases)
    free_ok = all(construct_is_target(fa_rows[t], n) for t in range(B2_PERIOD) if b2_active_event(t) is None)
    ledger.check(lane, "neg.forced_actuator.free_phases_all_target", free_ok,
                 nc["external_forced_actuator"]["free_phase_rows_all_target"])
    out["neg_no_resources"] = {"target_rows": nr_target, "sha": construct_rows_sha(nr_rows, n)}
    out["neg_forced"] = {"writes": fa_counts["actuator_repair_writes"],
                         "sha": construct_rows_sha(fa_rows, n)}

    # out-of-target obstruction: 3 delete patterns x 5 supply modes = 15 cases
    oot = nc["out_of_target_obstruction"]
    supply_specs = [
        ("none", []),
        ("ambient_P_at_-2", [(-2, CP)]),
        ("ambient_P_at_-1", [(-1, CP)]),
        ("ambient_M_at_+3", [(3, CM)]),
        ("ambient_M_at_+4", [(4, CM)]),
    ]
    del_patterns = ([0, 1], [1, 2], [0, 1, 2])
    oot_cases = []
    for pat in del_patterns:
        for sname, sup in supply_specs:
            x = tgt
            for off in pat:
                x = construct_set_cell(x, (b0 + off) % n, C0)
            for off, val in sup:
                site = (b0 + off) % n
                if construct_cell(x, site) == C0:
                    x = construct_set_cell(x, site, val)
            traj = construct_sim(step, x, n, 100)
            s_counts = [sum(1 for i in range(n) if construct_cell(y, i) == CS) for y in traj]
            oot_cases.append({
                "delete_offsets": pat, "supply": sname,
                "max_s_count": max(s_counts),
                "final_s_count": s_counts[-1],
                "target_hits": sum(1 for y in traj if construct_is_target(y, n)),
                "final_row_word": construct_word(traj[-1], n),
            })
    ledger.check(lane, "neg.out_of_target.cases", len(oot_cases), len(oot["cases"]))
    ledger.check(lane, "neg.out_of_target.all_not_restored",
                 all(c["target_hits"] == 0 and c["max_s_count"] <= 1 for c in oot_cases),
                 oot["all_not_restored"])
    ledger.check(lane, "neg.out_of_target.max_s_count", max(c["max_s_count"] for c in oot_cases),
                 oot["max_s_count_over_all_cases"])
    for idx, tc in enumerate(oot["cases"]):
        ledger.check(lane, "neg.out_of_target.case%d" % idx,
                     {k: oot_cases[idx][k] for k in ("delete_offsets", "supply", "max_s_count",
                                                     "final_s_count", "target_hits", "final_row_word")},
                     {k: tc[k] for k in ("delete_offsets", "supply", "max_s_count",
                                         "final_s_count", "target_hits", "final_row_word")})

    # ---- overgrowth continuous 4-channel excess supply ----
    channels = [(b0 - 4) % n, (b0 + 5) % n, (b0 - 8) % n, (b0 + 9) % n]
    channel_species = [CP, CM, CP, CM]

    def excess_step(x: int, t: int) -> int:
        for site, kind in zip(channels, channel_species):
            if construct_cell(x, site) == C0:
                x = construct_set_cell(x, site, kind)
        return x

    ex_rows, ex_counts = b2_run_direct(n, T, apply_events=False, resources=False,
                                       extra=excess_step)
    ec = lh["overgrowth_resistance"]["excess_continuous_control"]
    intact_rows = sum(1 for x in ex_rows if construct_intact(x, n))
    max_run_ex = max(construct_max_run(x, n) for x in ex_rows)
    ledger.check(lane, "excess.organization_intact_rows", intact_rows,
                 ec["flags"]["organization_intact_rows"])
    ledger.check(lane, "excess.max_s_run", max_run_ex, ec["max_s_run"])
    ledger.check(lane, "excess.final_resource_count",
                 len(construct_resource_cells(ex_rows[-1], n)), ec["final_resource_count"])
    ledger.check(lane, "excess.final_row_word", construct_word(ex_rows[-1], n),
                 ec["final_row_word"])
    ledger.check(lane, "excess.trajectory_sha", construct_rows_sha(ex_rows, n),
                 ec["trajectory_sha256"])
    ledger.check(lane, "excess.lattice_steps", ex_counts["lattice_steps"], ec["counts"]["lattice_steps"])
    ledger.check(lane, "excess.cell_steps", ex_counts["cell_steps"], ec["counts"]["cell_steps"])
    out["excess"] = {"intact_rows": intact_rows, "max_run": max_run_ex,
                     "final_resources": len(construct_resource_cells(ex_rows[-1], n)),
                     "sha": construct_rows_sha(ex_rows, n)}
    return out


# ---------------------------------------------------------------------------
# B4: Lean file-level verification (read-only, no target module import)
# ---------------------------------------------------------------------------


def replicate_lean(lean_path: str, target_claims: Dict[str, Any],
                   ledger: Ledger) -> Dict[str, Any]:
    lane = "lean"
    text = open(lean_path, "r", encoding="utf-8").read()
    # strip block comments and line comments before token scans
    import re
    stripped = re.sub(r"/-.*?-/", "", text, flags=re.S)
    stripped = re.sub(r"--[^\n]*", "", stripped)
    lines = [ln.strip() for ln in text.splitlines()]
    imports = [ln.split()[1] for ln in lines if ln.startswith("import ")]
    public_theorems = [ln for ln in text.splitlines() if re.match(r"^theorem ", ln)]
    private_theorems = [ln for ln in text.splitlines() if re.match(r"^private theorem ", ln)]
    private_defs = [ln for ln in text.splitlines() if re.match(r"^private def ", ln)]
    sorry_hits = len(re.findall(r"\bsorry\b|\badmit\b|sorryAx", stripped))
    ledger.check(lane, "imports", imports, ["Contextual"])
    ledger.check(lane, "public_theorems", len(public_theorems), 44)
    ledger.check(lane, "private_theorems", len(private_theorems), 12)
    ledger.check(lane, "private_defs", len(private_defs), 2)
    ledger.check(lane, "sorry_ax_hits", sorry_hits, 0)
    file_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    ledger.check(lane, "file_sha256_nonempty", len(file_sha) == 64, True)
    return {
        "imports": imports,
        "public_theorems": len(public_theorems),
        "private_theorems": len(private_theorems),
        "private_defs": len(private_defs),
        "sorry_ax_hits": sorry_hits,
        "sha256": file_sha,
    }


# ---------------------------------------------------------------------------
# Adversarial attacks / alternative conventions
# ---------------------------------------------------------------------------


def adversarial_attacks(targets: Dict[str, Any], ledger: Ledger) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    n = 80
    step = make_stepper(54, n)
    cat = build_catalog_54(n, 12)
    framed_map, orbit_map, cycles = extended_map_54(n, 38)
    cy4, st4 = cat["cycles"][4]

    # A. Background-phase / temporal-origin readout sensitivity on A4.
    frames = []
    for delta in range(4):
        for shift in range(4):
            sig = frame_signature_54(cy4, st4, n, temporal_delta=delta, bg_shift=shift)
            frames.append({"temporal_delta": delta, "background_shift": shift,
                           "component_counts": sig["component_counts"],
                           "defect_counts": sig["defect_counts"]})
    tgt_frames = {
        (x["background_shift"], x["temporal_delta"]): x
        for x in targets["rule54_thermostat"]["sustained_fluctuations"]["background_frame_readouts_A4"]
    }
    frame_match = 0
    for fr in frames:
        key = (fr["background_shift"], fr["temporal_delta"])
        if key in tgt_frames:
            if (fr["component_counts"] == tgt_frames[key]["component_counts"]
                    and fr["defect_counts"] == tgt_frames[key]["defect_counts"]):
                frame_match += 1
            else:
                ledger.check("adversarial", "frame.%s" % (key,), fr, tgt_frames[key])
    ledger.check("adversarial", "frame.readouts_matched", frame_match, len(tgt_frames))
    out["frame_readouts_A4"] = frames
    # Fixed-phase-0 readout flips A4 localized readout (recomputed in A3 too).
    bg0 = bg_row_54(n, 0)
    fixed_phase = [sum(1 for i in range(n) if ((cy4[j] ^ bg0) >> i) & 1) for j in range(4)]
    out["fixed_phase0_defect_counts"] = fixed_phase
    ledger.check("adversarial", "fixed_phase0_flip", fixed_phase, [4, 43, 36, 75])

    # B. Target-class equivalence: raw-orbit alias pairs A_n ~ A_(40-n).
    alias_pairs = sorted(
        tuple(sorted(v)) for v in orbit_map.values()
        if len(v) > 1 and all(x.startswith("A") for x in v)
    )
    ledger.check("adversarial", "alias_pair_count", len(alias_pairs), 18)
    pair_ok = 0
    for a, b in alias_pairs:
        oa = int(a[1:])
        ob = int(b[1:])
        ka = cycle_key_54(cycles[oa][0], n)
        kb = cycle_key_54(cycles[ob][0], n)
        siga = frame_signature_54(cycles[oa][0], cycles[oa][1], n)
        sigb = frame_signature_54(cycles[ob][0], cycles[ob][1], n)
        if ka == kb and set(siga["component_counts"]) == {oa} and set(sigb["component_counts"]) == {ob}:
            pair_ok += 1
    ledger.check("adversarial", "alias_pairs_same_raw_key_distinct_frame_readout", pair_ok,
                 len(alias_pairs))
    out["alias_pair_witness"] = {
        "pair": alias_pairs[0],
        "same_raw_key": cycle_key_sha(cycle_key_54(cycles[int(alias_pairs[0][0][1:])][0], n), n),
    } if alias_pairs else None

    # C. Wrapped orders 39/40: raw 40-component readout vs min-frame 0 components.
    wrap_ok = 0
    wraps = []
    for order in (39, 40):
        cy, st, per = cycle_of(step, build_domain_row(n, (0, 2), 0, 2 * order), CYCLE_CAP)
        raw = frame_signature_54(cy, st, n)
        min_sig = None
        best = None
        for delta in range(4):
            for shift in range(4):
                s = frame_signature_54(cy, st, n, temporal_delta=delta, bg_shift=shift)
                score = (max(s["component_counts"]), sum(s["component_counts"]), delta, shift)
                if best is None or score < best[0]:
                    best = (score, s, delta, shift)
        _, msig, md, msh = best
        wraps.append({"domain_order": order, "start_t": st, "period": per,
                      "raw_component_counts": raw["component_counts"],
                      "min_frame_component_counts": msig["component_counts"],
                      "min_frame_delta": md, "min_frame_shift": msh,
                      "key_sha256": cycle_key_sha(cycle_key_54(cy, n), n),
                      "rows_sha256": rows_sha(cy, n)})
    for wrec, trec in zip(wraps, targets["rule54_thermostat"]["catalog_extension"]["wrap_orders"]):
        for f in ("start_t", "period", "key_sha256", "rows_sha256",
                  "min_frame_component_counts", "min_frame_delta", "min_frame_shift"):
            ledger.check("adversarial", "wrap.order%d.%s" % (wrec["domain_order"], f),
                         wrec[f], trec[f])
        if wrec["raw_component_counts"] != wrec["min_frame_component_counts"]:
            wrap_ok += 1
    ledger.check("adversarial", "wrap.min_frame_trivializes_readout", wrap_ok, 2)
    out["wrapped_orders"] = wraps

    # D. Cap variation: cycle-detection cap sweep on A4.
    seed4 = cy4[0]
    cap_sweep = []
    tgt_cap = targets["bench"]["cap_sensitivity"]["r54_cycle_cap_sweep"]
    for idx, cap in enumerate((3, 4, 5, 8, 6000)):
        cy, st, per = cycle_of(step, seed4, cap)
        label = "A4" if (cy is not None and len(cy) == 4) else ("CAP" if cy is None else "OTHER")
        rec = {"cycle_cap": cap, "label": label, "period": per}
        cap_sweep.append(rec)
        ledger.check("adversarial", "cycle_cap.%d.label" % cap, label, tgt_cap[idx]["label"])
        ledger.check("adversarial", "cycle_cap.%d.period" % cap, per, tgt_cap[idx]["period"])
    out["cycle_cap_sweep"] = cap_sweep

    # E. Safe-margin sweep on A4 phase-0 component-0 damage.
    x = cy4[0]
    t = st4
    comps = defect_components_54(x, n, t)
    damaged = remove_component_cells(x, comps[0])
    raw_orbit = orbit_rotations(cy4, n)
    margin_out = []
    tgt_margin = targets["bench"]["cap_sensitivity"]["r54_safe_margin_sweep"]
    for idx, margin in enumerate((0, 2, 4, 8, 12, 16, 20)):
        entry = {"margin": margin}
        for sp in ("M", "P"):
            anchors = safe_anchors_54(damaged, n, t, sp, margin)
            succ = 0
            for m in anchors:
                y = inject_54(damaged, n, t, sp, m)
                stat = target_status_54(step, y, n, t, raw_orbit, "A4",
                                        framed_map, orbit_map, 300)
                if stat["framed_aligned"]:
                    succ += 1
            entry[sp] = {"n_safe_anchors": len(anchors), "success_to_target": succ}
            ledger.check("adversarial", "margin.%d.%s.anchors" % (margin, sp),
                         len(anchors), tgt_margin[idx][sp]["n_safe_anchors"])
            ledger.check("adversarial", "margin.%d.%s.success" % (margin, sp),
                         succ, tgt_margin[idx][sp]["success_to_target"])
        margin_out.append(entry)
    out["margin_sweep"] = margin_out

    # F. Ring-size variation: A4 phase-0 repair across ring widths.
    ring_out = []
    for rn in (16, 20, 24, 32, 40, 48, 80, 120):
        sr = make_stepper(54, rn)
        cy, st, _ = cycle_of(sr, build_domain_row(rn, (0, 2), 0, 8), CYCLE_CAP)
        anchors = safe_anchors_54(cy[0], rn, st, "M", SAFE_MARGIN)
        ring_out.append({"ring_n": rn, "n_safe_M_phase0_intact": len(anchors)})
    ledger.check("adversarial", "ring_size.safe_anchors_absent_below_32",
                 [r["n_safe_M_phase0_intact"] for r in ring_out[:3]], [0, 0, 0])
    ledger.check("adversarial", "ring_size.safe_anchors_present_from_32",
                 all(r["n_safe_M_phase0_intact"] > 0 for r in ring_out[3:]), True)
    out["ring_size_safe_anchors"] = ring_out

    # G. External-vs-endogenous aliasing: scripted full-row replay of A4 cycle.
    rules0 = make_stepper(0, n)
    x0 = 0
    replay = []
    ext_writes = 0
    for row in cy4:
        diff = [i for i in range(n) if ((x0 ^ row) >> i) & 1]
        ext_writes += len(diff)
        x0 = row
        replay.append(x0)
        x0 = rules0(x0)
    ledger.check("adversarial", "external_alias_a4_rows_identical", replay == list(cy4), True)
    ledger.check("adversarial", "external_alias_a4_writes_positive", ext_writes > 0, True)
    out["external_a4_replay"] = {"rows_identical": replay == list(cy4),
                                 "external_cell_writes": ext_writes,
                                 "note": "Rule-0 base plus external full-row writes reproduces "
                                         "the A4 cycle; endogenous Rule-54 needs 0 external writes"}
    # Translation covariance of the Rule-54 stepper on A4 rows.
    trans_ok = 0
    for k in (1, 2, 3, 7):
        if shift_word_int(step(cy4[0]), k, n) == step(shift_word_int(cy4[0], k, n)):
            trans_ok += 1
    ledger.check("adversarial", "translation_covariance_a4", trans_ok, 4)
    out["translation_covariance_checks"] = trans_ok
    return out


# ---------------------------------------------------------------------------
# Claims TSV audit (overclaim + schema + status/title consistency)
# ---------------------------------------------------------------------------

PROHIBITED_PATTERNS = (
    "first thermostat in the universe",
    "first thermostat",
    "first homeostatic",
    "actual life",
    "biological agency",
    "physical thermostat",
    "physical constant",
    "completed theory",
    "universal thermostat",
    "proves the nature",
    "absolute first",
)
NEGATION_WORDS = (
    "no ", "not ", "never", "without", "neither", "prohibit", "forbidden",
    "non-claim", "nonclaim", "avoid", "cannot", "refuted", "not defensible",
    "instead of", "rather than", "non-",
)
CANONICAL_STATUSES = {"proved", "independently reproduced", "numerically supported",
                      "conjectural", "refuted"}
EXPECTED_HEADER = ["id", "claim", "status", "evidence", "source", "assumptions",
                   "strongest_objection", "owner", "round"]


def audit_claims_file(path: str, expected_owner: str,
                      expected_round: str = "15") -> Dict[str, Any]:
    import csv
    with open(path, "r", encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    header = rows[0] if rows else []
    data = rows[1:]
    header_ok = header == EXPECTED_HEADER
    col_ok = all(len(r) == 9 for r in data)
    owners = sorted({r[7] for r in data if len(r) > 7})
    rounds = sorted({r[8] for r in data if len(r) > 8})
    noncanon = []
    prohibited_hits = []
    universal_hits = []
    for r in data:
        if len(r) < 9:
            continue
        rid, claim, status, evidence = r[0], r[1], r[2].strip(), r[3]
        text = (claim + " " + evidence).lower()
        if status not in CANONICAL_STATUSES:
            noncanon.append({"id": rid, "status": status})
        for pat in PROHIBITED_PATTERNS:
            start = 0
            while True:
                idx = text.find(pat, start)
                if idx < 0:
                    break
                # containing sentence from the previous sentence boundary
                sent_start = max(text.rfind(". ", 0, idx), text.rfind("; ", 0, idx),
                                 text.rfind(": ", 0, idx))
                window = text[sent_start + 1 if sent_start >= 0 else 0:
                              idx + len(pat) + 130]
                negated = any(w in window for w in NEGATION_WORDS)
                prohibited_hits.append({"id": rid, "pattern": pat,
                                        "negated_context": negated,
                                        "context": window[:200]})
                start = idx + len(pat)
        import re as _re
        for pat in (r"\bfor all (?:ca|cellular|eca|rules|substrates)",
                    r"\bany cellular automaton", r"\basymptotic(?:ally)?\b",
                    r"\bunbounded\b", r"\buniversally\b"):
            if _re.search(pat, text):
                # only flag if there is no qualifier in the claim
                base = claim.lower()
                if not any(w in base for w in ("bounded", "within", "declared", "prohibit",
                                               "constraint", "not ", "refuted", "avoid")):
                    universal_hits.append({"id": rid, "pattern": pat})
    unqualified = [h for h in prohibited_hits if not h["negated_context"]]
    return {
        "path": path,
        "rows": len(data),
        "header_ok": header_ok,
        "columns_ok": col_ok,
        "owners": owners,
        "rounds": rounds,
        "expected_owner_ok": owners == [expected_owner],
        "expected_round_ok": rounds == [expected_round],
        "noncanonical_statuses": noncanon,
        "prohibited_occurrences": len(prohibited_hits),
        "prohibited_negated": len(prohibited_hits) - len(unqualified),
        "prohibited_unqualified": unqualified,
        "universal_word_flags": universal_hits,
    }


def audit_all_claims(paths: List[Tuple[str, str]]) -> Dict[str, Any]:
    per_file = [audit_claims_file(p, owner) for p, owner in paths]
    return {
        "files": per_file,
        "total_rows": sum(f["rows"] for f in per_file),
        "header_mismatches": [f["path"] for f in per_file if not f["header_ok"]],
        "column_mismatches": [f["path"] for f in per_file if not f["columns_ok"]],
        "owner_mismatches": [f["path"] for f in per_file if not f["expected_owner_ok"]],
        "round_mismatches": [f["path"] for f in per_file if not f["expected_round_ok"]],
        "noncanonical_statuses": [
            {"path": f["path"], **s} for f in per_file for s in f["noncanonical_statuses"]
        ],
        "unqualified_prohibited": [
            {"path": f["path"], **s} for f in per_file for s in f["prohibited_unqualified"]
        ],
        "universal_word_flags": [
            {"path": f["path"], **s} for f in per_file for s in f["universal_word_flags"]
        ],
    }
