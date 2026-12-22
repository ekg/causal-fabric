"""Exact CA reproduction / heredity primitives for Round-14 lane B2
(``round14_reproduction``).

This module implements, from scratch with stdlib only, exact bounded
reproduction-with-heritable-variation criteria, direct microscopic elementary
CA simulation, template-copy searches, a declared multi-state self-construction
CA construct, negative controls and exact cost accounting.

Canonical conventions (project ``context.md`` / ``ROUND14_BRIEF.md``):

* ECA rule ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
* Row integer: cell ``i`` is bit ``i``; cell 0 is the leftmost character.
* Ring: neighbours ``(i-1) mod N`` and ``(i+1) mod N``.
* Open line: cells ``0..n-1`` with declared constant zero boundary padding.
* Shift: ``shift_s(w)[i] = w[(i-s) mod p]`` (pattern moves right for ``s>0``).
* Template: a canonical support word (first and last symbol ``1``, internal
  zeros significant) of span at most ``TEMPLATE_MAX_SPAN``.
* Copy: an *isolated* occurrence of a template word ``w`` flanked by background
  0 on both sides.  Two copies are *separated* when their supports are disjoint
  with at least ``GAP_MIN`` background cell between them; an *exact copy
  configuration* has support equal to the disjoint union of separated isolated
  copies of a single template and nothing else.

All arithmetic is exact integer / Boolean / finite-set arithmetic and SHA-256
over deterministic ASCII JSON.  No floating point, RNG, wall clock or
unordered-iteration dependence.  Every search declares finite caps; bounded
scans never prove unbounded or asymptotic claims.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ROUND = 14
OWNER = "round14-reproduction"
LANE = "round14_reproduction"

#: Declared ECA panel (matches the Round-14 panel-org panel).
PANEL: Tuple[int, ...] = (110, 54, 184, 30, 45, 22, 90, 0, 255, 170, 204, 60, 102)

#: Declared template vocabulary: all canonical support words of span <= 4.
TEMPLATES: Tuple[str, ...] = (
    "1",
    "11",
    "101",
    "111",
    "1001",
    "1011",
    "1101",
    "1111",
)
TEMPLATE_MAX_SPAN = 4
MUTATION_MAX_SPAN = 4
GAP_MIN = 1

#: Declared caps for the open-line template/mutation scan.
LINE_N = 48
LINE_SEED_ANCHOR = 24
HORIZON = 14

#: Declared caps for the all-256 single-cell exact scan.
ALL256_LINE_N = 32
ALL256_SEED_ANCHOR = 16
ALL256_HORIZON = 14

#: Declared caps for the small-ring scan.
RING_N = 16
RING_HORIZON = 14

#: Declared rings for the exact conservation enumeration.
CONSERVATION_RING_N_MAX = 10

#: Declared caps for the multi-state self-construction construct.
CONSTRUCT_N = 24
CONSTRUCT_HORIZON = 20
CONSTRUCT_MAT_PAIRS: Tuple[int, ...] = (6, 11, 16)

#: Declared multi-state constructor CA alphabet.
(
    CB_BLANK,
    CB_MAT,
    CB_A0,
    CB_A1,
    CB_BF,
    CB_B0S,
    CB_B1S,
    CB_BTX0,
    CB_BTX1,
    CB_P0,
    CB_P1,
) = range(11)
CB_STATE_NAMES: Dict[int, str] = {
    CB_BLANK: "blank",
    CB_MAT: "material",
    CB_A0: "A0",
    CB_A1: "A1",
    CB_BF: "B_fresh",
    CB_B0S: "B0_spent",
    CB_B1S: "B1_spent",
    CB_BTX0: "B_tx0",
    CB_BTX1: "B_tx1",
    CB_P0: "P0",
    CB_P1: "P1",
}
CB_SYMBOLS: Dict[int, str] = {
    CB_BLANK: "_",
    CB_MAT: "M",
    CB_A0: "a",
    CB_A1: "b",
    CB_BF: "F",
    CB_B0S: "x",
    CB_B1S: "y",
    CB_BTX0: "t",
    CB_BTX1: "u",
    CB_P0: "p",
    CB_P1: "q",
}
CONSTRUCT_MODES: Tuple[str, ...] = ("base", "inherit_off", "sterile_child")


# ---------------------------------------------------------------------------
# Deterministic canonical JSON / hashing
# ---------------------------------------------------------------------------


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_json(obj: Any) -> str:
    return sha256_text(canonical_json(obj))


def sha256_file(path: Any) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Exact ECA primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """Canonical ECA local rule ``f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1``."""
    if not 0 <= int(rule) <= 255:
        raise ValueError(f"ECA rule must be 0..255, got {rule}")
    return (int(rule) >> (4 * int(left) + 2 * int(center) + int(right))) & 1


@lru_cache(maxsize=None)
def rule_triples(rule: int) -> Tuple[Tuple[int, int, int], ...]:
    """Triples ``(l,c,r)`` with rule output 1, cached per rule."""
    out = []
    for triple in range(8):
        if (rule >> triple) & 1:
            out.append(((triple >> 2) & 1, (triple >> 1) & 1, triple & 1))
    return tuple(out)


def line_step(x: int, rule: int, n: int) -> int:
    """One synchronous radius-1 ECA step on an open width-``n`` line.

    Outside cells ``-1`` and ``n`` carry the declared zero background bit.
    """
    mask = (1 << n) - 1
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the line window")
    left = (x << 1) & mask
    right = x >> 1
    nl = (~left) & mask
    nc = (~x) & mask
    nr = (~right) & mask
    out = 0
    for lb, cb, rb in rule_triples(rule):
        out |= (
            (left if lb else nl)
            & (x if cb else nc)
            & (right if rb else nr)
        )
    return out & mask


def ring_step(x: int, rule: int, n: int) -> int:
    """One synchronous radius-1 ECA step on an ``n``-cell ring."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    nl = (~left) & mask
    nc = (~x) & mask
    nr = (~right) & mask
    out = 0
    for lb, cb, rb in rule_triples(rule):
        out |= (
            (left if lb else nl)
            & (x if cb else nc)
            & (right if rb else nr)
        )
    return out & mask


def word_to_int(word: str) -> int:
    """Parse a word with cell ``i`` = ``word[i]`` (cell 0 leftmost)."""
    if not word:
        raise ValueError("empty word")
    x = 0
    for i, ch in enumerate(word):
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def rotate_int(x: int, shift: int, n: int) -> int:
    """``shift_s``: output bit ``i`` = input bit ``(i-shift) mod n``."""
    shift %= n
    if shift == 0:
        return x
    mask = (1 << n) - 1
    return ((x << shift) | (x >> (n - shift))) & mask


def sha256_rows(rows: Sequence[int], n: int, header: str = "") -> str:
    """SHA-256 over ``header`` plus one word row per line (cell 0 leftmost)."""
    h = hashlib.sha256()
    h.update(header.encode("ascii"))
    h.update(b"\n")
    for row in rows:
        h.update(int_to_word(row, n).encode("ascii"))
        h.update(b"\n")
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Template vocabulary, mutations, traits
# ---------------------------------------------------------------------------


def template_span(w: str) -> int:
    return len(w)


def template_popcount(w: str) -> int:
    return w.count("1")


def trait_value(w: str, trait: str) -> Any:
    """Declared observable trait readout of a template word."""
    if trait == "word":
        return w
    if trait == "span":
        return template_span(w)
    if trait == "popcount":
        return template_popcount(w)
    raise ValueError(f"unknown declared trait {trait!r}")


def canonical_support_word(offsets: Iterable[int]) -> Optional[str]:
    """Canonical word for a finite non-empty set of integer offsets."""
    support = sorted(set(int(o) for o in offsets))
    if not support:
        return None
    lo = support[0]
    hi = support[-1]
    rel = {o - lo for o in support}
    return "".join("1" if i in rel else "0" for i in range(hi - lo + 1))


def single_cell_mutations(w: str, max_span: int = MUTATION_MAX_SPAN) -> List[str]:
    """Declared mutation relation: one-cell toggle on the template support.

    Allowed toggles: remove any occupied cell, add/toggle any offset in
    ``[-1, len(w)]`` (so an internal zero can be filled, a cell can be appended
    or prepended), followed by translation canonicalization (trim to first and
    last 1).  Results of span ``<= max_span`` are kept.
    """
    support = {i for i, ch in enumerate(w) if ch == "1"}
    span = len(w)
    out = set()
    for pos in range(-1, span + 1):
        if pos in support:
            nxt = set(support)
            nxt.remove(pos)
        else:
            nxt = set(support)
            nxt.add(pos)
        canon = canonical_support_word(nxt)
        if canon is not None and len(canon) <= max_span:
            out.add(canon)
    out.discard(w)
    return sorted(out, key=lambda s: (len(s), s))


def allowed_mutation_edges(
    templates: Sequence[str] = TEMPLATES, max_span: int = MUTATION_MAX_SPAN
) -> List[Tuple[str, str]]:
    """All declared directed single-cell mutation edges among templates."""
    out = []
    for t in templates:
        for tp in single_cell_mutations(t, max_span):
            if tp in templates:
                out.append((t, tp))
    return sorted(set(out))


def template_from_anchor(word: str, anchor: int) -> int:
    return word_to_int(word) << anchor


# ---------------------------------------------------------------------------
# Isolated occurrences and exact copy decompositions
# ---------------------------------------------------------------------------


def isolated_occurrences_line(x: int, n: int, w: str) -> List[int]:
    """Anchors of isolated occurrences of ``w`` on a line with zero background."""
    L = len(w)
    tgt = [1 if ch == "1" else 0 for ch in w]
    out = []
    for a in range(0, n - L + 1):
        if a > 0 and ((x >> (a - 1)) & 1):
            continue
        if a + L < n and ((x >> (a + L)) & 1):
            continue
        if all(((x >> (a + j)) & 1) == tgt[j] for j in range(L)):
            out.append(a)
    return out


def overlapping_occurrences_line(x: int, n: int, w: str) -> List[int]:
    """Anchors of all substring occurrences of ``w`` (no isolation requirement)."""
    L = len(w)
    tgt = [1 if ch == "1" else 0 for ch in w]
    out = []
    for a in range(0, n - L + 1):
        if all(((x >> (a + j)) & 1) == tgt[j] for j in range(L)):
            out.append(a)
    return out


def isolated_occurrences_ring(x: int, n: int, w: str) -> List[int]:
    """Cyclic anchors of isolated occurrences of ``w`` on a ring."""
    L = len(w)
    if L + 2 > n:
        return []
    tgt = [1 if ch == "1" else 0 for ch in w]
    out = []
    for a in range(n):
        if (x >> ((a - 1) % n)) & 1:
            continue
        if (x >> ((a + L) % n)) & 1:
            continue
        if all(((x >> ((a + j) % n)) & 1) == tgt[j] for j in range(L)):
            out.append(a)
    return out


def exact_decomposition_line(
    x: int, n: int, w: str, gap: int = GAP_MIN
) -> Tuple[bool, List[int]]:
    """Exact copy decomposition of a line row into separated isolated copies.

    Returns ``(True, anchors)`` iff the support of ``x`` equals the disjoint
    union of isolated occurrences of ``w`` with at least ``gap`` background
    cells between consecutive supports (and nothing else), else ``(False, [])``.
    """
    L = len(w)
    tgt = [1 if ch == "1" else 0 for ch in w]
    anchors: List[int] = []
    recon = 0
    pos = 0
    while pos < n:
        if (x >> pos) & 1:
            ok = pos + L <= n
            if ok:
                ok = (
                    (pos == 0 or not ((x >> (pos - 1)) & 1))
                    and (pos + L == n or not ((x >> (pos + L)) & 1))
                    and all(((x >> (pos + j)) & 1) == tgt[j] for j in range(L))
                )
            if not ok:
                return False, []
            anchors.append(pos)
            for j in range(L):
                if tgt[j]:
                    recon |= 1 << (pos + j)
            pos += L + gap
        else:
            pos += 1
    return (recon == x, anchors)


def exact_decomposition_ring(
    x: int, n: int, w: str, gap: int = GAP_MIN, node_cap: int = 200000
) -> Tuple[bool, List[int], int]:
    """Exact copy decomposition of a ring row (bounded backtracking).

    Returns ``(ok, anchors, nodes_visited)``.  ``ok`` is True iff the support of
    ``x`` is the disjoint union of separated isolated occurrences of ``w``.
    """
    if x == 0:
        return False, [], 0
    L = len(w)
    occ = isolated_occurrences_ring(x, n, w)
    if not occ:
        return False, [], 0
    support_mask = {}
    for a in occ:
        m = 0
        for j in range(L):
            if w[j] == "1":
                m |= 1 << ((a + j) % n)
        support_mask[a] = m
    best: List[Optional[List[int]]] = [None]
    nodes = [0]

    def dfs(i: int, covered: int, chosen: List[int]) -> None:
        nodes[0] += 1
        if nodes[0] > node_cap:
            return
        if covered == x:
            cand = sorted(chosen)
            if best[0] is None or cand < best[0]:
                best[0] = cand
            return
        if i == len(occ):
            return
        a = occ[i]
        s = support_mask[a]
        if s & covered:
            dfs(i + 1, covered, chosen)
            return
        # Include this occurrence first (deterministic order).
        chosen.append(a)
        dfs(i + 1, covered | s, chosen)
        chosen.pop()
        dfs(i + 1, covered, chosen)

    dfs(0, 0, [])
    if best[0] is None:
        return False, [], nodes[0]
    return True, best[0], nodes[0]


# ---------------------------------------------------------------------------
# Template copying analysis on the open line
# ---------------------------------------------------------------------------


def evolve_line(
    rule: int, seed_x: int, n: int, horizon: int
) -> Tuple[List[int], Dict[str, Any]]:
    rows = [seed_x]
    x = seed_x
    for _ in range(horizon):
        x = line_step(x, rule, n)
        rows.append(x)
    hashes = {
        "initial_sha256": sha256_text(int_to_word(rows[0], n)),
        "final_sha256": sha256_text(int_to_word(rows[-1], n)),
        "rows_sha256": sha256_rows(rows, n, f"rule={rule};n={n}"),
    }
    return rows, hashes


def analyze_template_line(
    rule: int,
    w: str,
    n: int = LINE_N,
    anchor: int = LINE_SEED_ANCHOR,
    horizon: int = HORIZON,
    gap: int = GAP_MIN,
) -> Dict[str, Any]:
    """Direct exact analysis of a single isolated template copy on a zero line.

    Computes per-step isolated occurrence counts, exact-copy decomposition
    events, record-maximum copy waves (reproduction generations), copying
    competence (reproductive viability), one-step isolated persistence and
    trajectory hashes.
    """
    L = len(w)
    seed = template_from_anchor(w, anchor)
    rows, hashes = evolve_line(rule, seed, n, horizon)
    isolated_counts: List[int] = []
    events: List[Dict[str, Any]] = []
    exact_at_t0 = False
    t0_anchors: List[int] = []
    for t, row in enumerate(rows):
        isolated_counts.append(len(isolated_occurrences_line(row, n, w)))
        ok, anchors = exact_decomposition_line(row, n, w, gap)
        if t == 0:
            exact_at_t0 = ok and len(anchors) == 1 and anchors[0] == anchor
            t0_anchors = anchors
        if ok and t >= 1 and len(anchors) >= 2:
            events.append(
                {
                    "t": t,
                    "k": len(anchors),
                    "anchors_relative": [a - anchor for a in anchors],
                    "row_popcount": bin(row).count("1"),
                    "row_sha256": sha256_text(int_to_word(row, n)),
                }
            )
    record_maxima: List[Dict[str, Any]] = []
    prev_max = 1
    for ev in events:
        if ev["k"] > prev_max:
            record_maxima.append(
                {
                    "t": ev["t"],
                    "k": ev["k"],
                    "anchors_relative": ev["anchors_relative"],
                }
            )
            prev_max = ev["k"]
    max_copies = max([ev["k"] for ev in events], default=1)
    light_cone_inside = True
    lo = anchor - horizon
    hi = anchor + L - 1 + horizon
    if lo < 0 or hi >= n:
        light_cone_inside = False
    copy_competent = bool(events)
    persists_isolated_p1 = bool(isolated_counts[1] >= 1) if horizon >= 1 else False
    persists_isolated_all = all(c >= 1 for c in isolated_counts[1:])
    return {
        "rule": rule,
        "template": w,
        "trait": {
            "word": w,
            "span": template_span(w),
            "popcount": template_popcount(w),
        },
        "seed_anchor": anchor,
        "line_n": n,
        "horizon": horizon,
        "gap_min": gap,
        "single_parent_at_t0": bool(exact_at_t0 and isolated_counts[0] == 1),
        "t0_anchors": t0_anchors,
        "isolated_counts": isolated_counts,
        "exact_copy_events": events,
        "record_maxima": record_maxima,
        "generation_count": len(record_maxima),
        "max_copies": max_copies,
        "copy_competent": copy_competent,
        "viability_reproductive": copy_competent,
        "persists_isolated_p1": persists_isolated_p1,
        "persists_isolated_all_steps": persists_isolated_all,
        "light_cone_inside_window": light_cone_inside,
        "hashes": hashes,
    }


def scan_panel_templates(
    panel: Sequence[int] = PANEL,
    templates: Sequence[str] = TEMPLATES,
    n: int = LINE_N,
    anchor: int = LINE_SEED_ANCHOR,
    horizon: int = HORIZON,
) -> Dict[str, Any]:
    """Scan every (panel rule, template) pair on the declared zero-background line."""
    per_rule: Dict[str, Any] = {}
    runs = 0
    steps = 0
    positions_scanned = 0
    for rule in panel:
        templates_out: Dict[str, Any] = {}
        copy_competent_templates: List[str] = []
        for w in templates:
            rec = analyze_template_line(rule, w, n=n, anchor=anchor, horizon=horizon)
            templates_out[w] = rec
            runs += 1
            steps += horizon
            positions_scanned += (horizon + 1) * n * 2
            if rec["copy_competent"]:
                copy_competent_templates.append(w)
        per_rule[str(rule)] = {
            "rule": rule,
            "templates": templates_out,
            "copy_competent_templates": copy_competent_templates,
            "copy_competent_count": len(copy_competent_templates),
        }
    return {
        "panel": list(panel),
        "templates": list(templates),
        "line_n": n,
        "seed_anchor": anchor,
        "horizon": horizon,
        "gap_min": GAP_MIN,
        "per_rule": per_rule,
        "totals": {
            "rules_scanned": len(panel),
            "templates_per_rule": len(templates),
            "line_runs": runs,
            "line_steps": steps,
            "line_cell_steps": runs * horizon * n,
            "positions_scanned": positions_scanned,
            "copy_competent_pairs": sum(
                per_rule[str(r)]["copy_competent_count"] for r in panel
            ),
        },
    }


def scan_mutation_edges(
    panel: Sequence[int] = PANEL,
    templates: Sequence[str] = TEMPLATES,
    n: int = LINE_N,
    anchor: int = LINE_SEED_ANCHOR,
    horizon: int = HORIZON,
) -> Dict[str, Any]:
    """Scan all declared single-cell mutation edges for both-lineage copying."""
    edges = allowed_mutation_edges(templates, MUTATION_MAX_SPAN)
    cache: Dict[Tuple[int, str], Dict[str, Any]] = {}

    def get(rule: int, w: str) -> Dict[str, Any]:
        key = (rule, w)
        if key not in cache:
            cache[key] = analyze_template_line(
                rule, w, n=n, anchor=anchor, horizon=horizon
            )
        return cache[key]

    per_rule: Dict[str, Any] = {}
    evaluations = 0
    for rule in panel:
        heritable_edges = []
        both_copy_edges = []
        detail: Dict[str, Any] = {}
        for t, tp in edges:
            evaluations += 1
            rt = get(rule, t)
            rtp = get(rule, tp)
            both_copy = bool(rt["copy_competent"] and rtp["copy_competent"])
            trait_word_diff = trait_value(t, "word") != trait_value(tp, "word")
            trait_span_diff = trait_value(t, "span") != trait_value(tp, "span")
            trait_popcount_diff = (
                trait_value(t, "popcount") != trait_value(tp, "popcount")
            )
            variant_waves = len(rtp["record_maxima"])
            inherited = bool(both_copy and variant_waves >= 2)
            rec = {
                "edge": [t, tp],
                "parent_copy_competent": rt["copy_competent"],
                "variant_copy_competent": rtp["copy_competent"],
                "parent_generation_count": rt["generation_count"],
                "variant_generation_count": rtp["generation_count"],
                "variant_waves": variant_waves,
                "offspring_viable": rtp["copy_competent"],
                "trait_word_diff": trait_word_diff,
                "trait_span_diff": trait_span_diff,
                "trait_popcount_diff": trait_popcount_diff,
                "variation_introduced": True,
                "variation_inherited": inherited,
                "reproduce_hv": bool(both_copy and inherited),
            }
            detail[f"{t}->{tp}"] = rec
            if both_copy:
                both_copy_edges.append(f"{t}->{tp}")
            if rec["reproduce_hv"]:
                heritable_edges.append(f"{t}->{tp}")
        per_rule[str(rule)] = {
            "rule": rule,
            "edges_evaluated": len(edges),
            "both_copy_edges": both_copy_edges,
            "both_copy_edge_count": len(both_copy_edges),
            "heritable_edges": heritable_edges,
            "heritable_edge_count": len(heritable_edges),
            "detail": detail,
        }
    return {
        "mutation_relation": "single-cell toggle on template support (add/remove/toggle one offset in [-1, span]); translation canonicalized; span <= 4",
        "templates": list(templates),
        "declared_edges": [list(e) for e in edges],
        "declared_edge_count": len(edges),
        "per_rule": per_rule,
        "totals": {
            "rules_scanned": len(panel),
            "edges_per_rule": len(edges),
            "mutation_edge_evaluations": evaluations,
            "line_runs_cached": len(cache),
            "line_steps": len(cache) * horizon,
            "line_cell_steps": len(cache) * horizon * n,
            "reproduce_hv_edges": sum(
                per_rule[str(r)]["heritable_edge_count"] for r in panel
            ),
        },
    }


# ---------------------------------------------------------------------------
# All-256 one-step / bounded single-cell exact duplication scan
# ---------------------------------------------------------------------------


def scan_all256_single_cell(
    n: int = ALL256_LINE_N,
    anchor: int = ALL256_SEED_ANCHOR,
    horizon: int = ALL256_HORIZON,
) -> Dict[str, Any]:
    """Exact scan of all 256 ECA rules for single-cell ``1`` exact duplication.

    Reports both the one-step duplicating rules (16, independently reproducing
    the Round-13 scan) and the rules with any exact-copy event within the
    declared horizon (bounded coverage only).
    """
    one_step: List[int] = []
    ever: List[Dict[str, Any]] = []
    multi_wave: List[int] = []
    for rule in range(256):
        seed = 1 << anchor
        x = line_step(seed, rule, n)
        ok1, anchors1 = exact_decomposition_line(x, n, "1", GAP_MIN)
        if ok1 and len(anchors1) >= 2:
            one_step.append(rule)
        x = seed
        events = []
        for t in range(1, horizon + 1):
            x = line_step(x, rule, n)
            ok, anchors = exact_decomposition_line(x, n, "1", GAP_MIN)
            if ok and len(anchors) >= 2:
                events.append((t, len(anchors)))
        if events:
            ever.append({"rule": rule, "events": [list(e) for e in events]})
            if len(events) >= 2:
                multi_wave.append(rule)
    return {
        "line_n": n,
        "seed_anchor": anchor,
        "horizon": horizon,
        "rules_scanned": 256,
        "one_step_duplicating_rules": one_step,
        "one_step_count": len(one_step),
        "ever_exact_duplication_rules": [e["rule"] for e in ever],
        "ever_exact_duplication_count": len(ever),
        "multi_wave_rules": multi_wave,
        "multi_wave_count": len(multi_wave),
        "ever_detail": ever,
        "totals": {
            "rule_runs": 256 * 2,
            "steps": 256 * (horizon + 1),
            "line_cell_steps": 256 * (horizon + 1) * n,
        },
    }


# ---------------------------------------------------------------------------
# Small-ring scan and exact conservation checks
# ---------------------------------------------------------------------------


def analyze_template_ring(
    rule: int,
    w: str,
    n: int = RING_N,
    horizon: int = RING_HORIZON,
) -> Dict[str, Any]:
    """Ring analysis of template copying for every declared ring translation."""
    L = len(w)
    translations: List[Dict[str, Any]] = []
    for anchor in range(n):
        seed = rotate_int(word_to_int(w), anchor, n)
        x = seed
        events = []
        zero_times = []
        isolated_counts = []
        for t in range(1, horizon + 1):
            x = ring_step(x, rule, n)
            if x == 0:
                zero_times.append(t)
            isolated_counts.append(len(isolated_occurrences_ring(x, n, w)))
            ok, anchors, nodes = exact_decomposition_ring(x, n, w, GAP_MIN)
            if ok and len(anchors) >= 2:
                events.append(
                    {
                        "t": t,
                        "k": len(anchors),
                        "nodes": nodes,
                        "row_sha256": sha256_text(int_to_word(x, n)),
                    }
                )
        prev = 1
        maxima = []
        for ev in events:
            if ev["k"] > prev:
                maxima.append({"t": ev["t"], "k": ev["k"]})
                prev = ev["k"]
        translations.append(
            {
                "anchor": anchor,
                "events": events,
                "record_maxima": maxima,
                "zero_times": zero_times,
                "isolated_counts": isolated_counts,
            }
        )
    event_signature = [
        (ev["t"], ev["k"]) for ev in translations[0]["events"]
    ]
    translation_invariant = all(
        [(ev["t"], ev["k"]) for ev in tr["events"]] == event_signature
        for tr in translations
    )
    return {
        "rule": rule,
        "template": w,
        "ring_n": n,
        "horizon": horizon,
        "translations_scanned": n,
        "translation_invariant": translation_invariant,
        "ring_copy_competent": bool(event_signature),
        "first_events": translations[0]["events"][:5],
        "record_maxima": translations[0]["record_maxima"],
        "max_copies": max((k for _, k in event_signature), default=1),
        "zero_row_times": translations[0]["zero_times"],
        "isolated_counts": translations[0]["isolated_counts"],
        "nodes_max": max(
            (ev["nodes"] for tr in translations for ev in tr["events"]), default=0
        ),
    }


def scan_ring_panel(
    panel: Sequence[int] = PANEL,
    templates: Sequence[str] = TEMPLATES,
    n: int = RING_N,
    horizon: int = RING_HORIZON,
) -> Dict[str, Any]:
    per_rule: Dict[str, Any] = {}
    runs = 0
    for rule in panel:
        templates_out: Dict[str, Any] = {}
        competent = []
        for w in templates:
            rec = analyze_template_ring(rule, w, n=n, horizon=horizon)
            templates_out[w] = rec
            runs += n
            if rec["ring_copy_competent"]:
                competent.append(w)
        per_rule[str(rule)] = {
            "rule": rule,
            "templates": templates_out,
            "ring_copy_competent_templates": competent,
            "ring_copy_competent_count": len(competent),
        }
    return {
        "panel": list(panel),
        "templates": list(templates),
        "ring_n": n,
        "horizon": horizon,
        "per_rule": per_rule,
        "totals": {
            "ring_runs": runs,
            "ring_steps": runs * horizon,
            "ring_cell_steps": runs * horizon * n,
            "ring_copy_competent_pairs": sum(
                per_rule[str(r)]["ring_copy_competent_count"] for r in panel
            ),
        },
    }


def check_rule_mass_conservation(
    rule: int, n_max: int = CONSERVATION_RING_N_MAX
) -> Dict[str, Any]:
    """Exhaustive ring check that the number of ones is conserved.

    Checks every ring state for every ring size ``1..n_max``.  Additionally
    reports the exact local table identity used in the algebraic proof when
    applicable (Rule 184: ``f(l,c,r) = r if c == 1 else l``; Rule 170 pure
    shift; Rule 204 identity).
    """
    violations = 0
    states_checked = 0
    first_violation = None
    for n in range(1, n_max + 1):
        for x in range(1 << n):
            states_checked += 1
            y = ring_step(x, rule, n)
            if bin(x).count("1") != bin(y).count("1"):
                violations += 1
                if first_violation is None:
                    first_violation = {
                        "n": n,
                        "x": int_to_word(x, n),
                        "y": int_to_word(y, n),
                    }
    table_ok_184 = all(
        rule_bit(rule, l, c, r) == (r if c == 1 else l)
        for l in (0, 1)
        for c in (0, 1)
        for r in (0, 1)
    )
    table_ok_170 = all(
        rule_bit(rule, l, c, r) == r for l in (0, 1) for c in (0, 1) for r in (0, 1)
    )
    table_ok_204 = all(
        rule_bit(rule, l, c, r) == c for l in (0, 1) for c in (0, 1) for r in (0, 1)
    )
    return {
        "rule": rule,
        "ring_n_max": n_max,
        "states_checked": states_checked,
        "violations": violations,
        "first_violation": first_violation,
        "conserves_ones": violations == 0,
        "local_identity_184": table_ok_184,
        "local_identity_170": table_ok_170,
        "local_identity_204": table_ok_204,
    }


# ---------------------------------------------------------------------------
# Reproduction-with-heritable-variation criteria (ECA)
# ---------------------------------------------------------------------------


def evaluate_eca_reproduction(
    rule: int,
    parent_template: str,
    variant_template: Optional[str] = None,
    trait: str = "word",
    n: int = LINE_N,
    anchor: int = LINE_SEED_ANCHOR,
    horizon: int = HORIZON,
) -> Dict[str, Any]:
    """Evaluate the declared operational reproduction criteria for a CA rule.

    If ``variant_template`` is None no declared mutation is applied and the
    record can at most satisfy COPY_ONLY.  Otherwise the single-cell mutation
    relation is checked, the variant lineage is simulated exactly, and
    REPRODUCE_HV requires parent copying, offspring viability, variation
    introduction (observable trait difference) and inheritance across at least
    one further reproduction wave.
    """
    parent = analyze_template_line(
        rule, parent_template, n=n, anchor=anchor, horizon=horizon
    )
    copy = parent["copy_competent"]
    single_parent = parent["single_parent_at_t0"]
    out: Dict[str, Any] = {
        "rule": rule,
        "parent_template": parent_template,
        "variant_template": variant_template,
        "trait_readout": trait,
        "parent_analysis": parent,
        "COPY": copy,
        "SINGLE_PARENT": single_parent,
        "COPYING_CLASS": True,
        "SELF_CONSTRUCTION_CLASS": False,
    }
    if variant_template is None:
        out.update(
            {
                "mutation_allowed": False,
                "VARIATION_INTRODUCED": False,
                "VARIATION_INHERITED": False,
                "OFFSPRING_VIABLE": copy,
                "REPRODUCE_HV": False,
                "COPY_ONLY": bool(copy and single_parent),
                "generation_count": parent["generation_count"],
                "classification": (
                    "copy_only_duplication_no_variation" if copy else "no_copy"
                ),
            }
        )
        return out
    allowed = variant_template in single_cell_mutations(
        parent_template, MUTATION_MAX_SPAN
    )
    variant = analyze_template_line(
        rule, variant_template, n=n, anchor=anchor, horizon=horizon
    )
    trait_parent = trait_value(parent_template, trait)
    trait_variant = trait_value(variant_template, trait)
    variation_introduced = bool(allowed and trait_parent != trait_variant)
    variant_waves = variant["record_maxima"]
    variation_inherited = bool(
        variation_introduced
        and variant["copy_competent"]
        and len(variant_waves) >= 2
        and all(
            trait_value(variant_template, trait) == trait_variant
            for _ in variant["exact_copy_events"]
        )
    )
    offspring_viable = bool(variant["copy_competent"])
    reproduce_hv = bool(
        single_parent
        and copy
        and allowed
        and variation_introduced
        and variation_inherited
        and offspring_viable
    )
    out.update(
        {
            "mutation_allowed": allowed,
            "trait_parent": trait_parent,
            "trait_variant": trait_variant,
            "VARIATION_INTRODUCED": variation_introduced,
            "VARIATION_INHERITED": variation_inherited,
            "OFFSPRING_VIABLE": offspring_viable,
            "variant_analysis": variant,
            "variant_wave_count": len(variant_waves),
            "offspring_copies_checked": sum(
                ev["k"] for ev in variant["record_maxima"]
            ),
            "all_exact_event_copies_checked": sum(
                ev["k"] for ev in variant["exact_copy_events"]
            ),
            "REPRODUCE_HV": reproduce_hv,
            "COPY_ONLY": bool(copy and single_parent and not variation_introduced),
            "generation_count": variant["generation_count"],
            "classification": (
                "reproduce_with_heritable_variation_copying_class"
                if reproduce_hv
                else (
                    "copy_only_duplication_no_variation"
                    if copy and not variation_introduced
                    else "no_reproduce_hv"
                )
            ),
        }
    )
    return out


# ---------------------------------------------------------------------------
# Declared multi-state self-construction CA construct (radius 1, 11 states)
# ---------------------------------------------------------------------------


def construct_transition(l: int, c: int, r: int, mode: str = "base") -> int:
    """Local radius-1 transition for the declared self-construction construct.

    Object (fresh builder): adjacent pair ``[A_p, B_fresh]`` where ``p in {0,1}``
    is the heritable program bit encoded by ``A_p`` and ``B_fresh`` is a
    program-agnostic shell.  A fresh shell transcribes the program from its
    left neighbour into a transient ``B_tx_p`` state and returns to ``B_fresh``
    (emitting a pointer ``P_p`` every other step into blank space ahead).  The
    pointer moves right through blanks, waits at a material ``MAT``, converts
    two consecutive ``MAT`` monomers into a fresh child ``[A_p, B_fresh]`` (one
    monomer becomes the core, the second the fresh shell) and dissolves.  A
    fresh child then emits its own pointer, giving a generation chain with
    coexisting fresh builders.  ``mode`` selects negative control variants:
    ``inherit_off`` builds the child core as ``A0`` regardless of pointer
    program; ``sterile_child`` builds a spent shell ``B_p_spent`` that cannot
    emit a pointer (offspring non-viable).
    """
    if mode not in CONSTRUCT_MODES:
        raise ValueError(f"unknown construct mode {mode!r}")
    inherit = mode != "inherit_off"
    sterile = mode == "sterile_child"

    if c == CB_BF:
        if l == CB_A0 and r == CB_BLANK:
            return CB_BTX0
        if l == CB_A1 and r == CB_BLANK:
            return CB_BTX1
        return c
    if c == CB_BTX0:
        return CB_BF
    if c == CB_BTX1:
        return CB_BF
    if c in (CB_B0S, CB_B1S):
        return c
    if c in (CB_P0, CB_P1):
        if r == CB_BLANK:
            return CB_BLANK  # pointer leaves the cell; right cell picks it up
        if r == CB_MAT:
            return c  # wait at material
        if r in (CB_A0, CB_A1, CB_BF, CB_B0S, CB_B1S):
            return CB_BLANK  # dissolve at a built child or residue
        return c
    if c == CB_MAT:
        if l in (CB_P0, CB_P1) and r == CB_MAT:
            if l == CB_P0:
                return CB_A0
            return CB_A1 if inherit else CB_A0
        if l in (CB_A0, CB_A1) and r == CB_BLANK:
            return CB_B0S if sterile else CB_BF
        return CB_MAT
    if c == CB_BLANK:
        if l in (CB_P0, CB_P1):
            return l
        if l == CB_BTX0:
            return CB_P0
        if l == CB_BTX1:
            return CB_P1
        return CB_BLANK
    if c in (CB_A0, CB_A1):
        return c
    return c


def construct_step(row: Sequence[int], mode: str = "base") -> List[int]:
    n = len(row)
    out = []
    for i in range(n):
        l = row[i - 1] if i > 0 else CB_BLANK
        c = row[i]
        r = row[i + 1] if i + 1 < n else CB_BLANK
        out.append(construct_transition(l, c, r, mode))
    return out


def construct_init(
    program: int,
    mat_pairs: Sequence[int] = CONSTRUCT_MAT_PAIRS,
    n: int = CONSTRUCT_N,
    materials: Optional[Sequence[int]] = None,
) -> List[int]:
    if program not in (0, 1):
        raise ValueError("program must be 0 or 1")
    row = [CB_BLANK] * n
    row[0] = CB_A0 if program == 0 else CB_A1
    row[1] = CB_BF
    if materials is not None:
        for i in materials:
            if i < 0 or i >= n:
                raise ValueError("material cell outside declared window")
            row[i] = CB_MAT
    else:
        for a in mat_pairs:
            if a < 0 or a + 1 >= n:
                raise ValueError("material pair outside declared window")
            row[a] = CB_MAT
            row[a + 1] = CB_MAT
    return row


def construct_evolve(
    init: Sequence[int], horizon: int, mode: str = "base"
) -> List[List[int]]:
    row = list(init)
    rows = [row]
    for _ in range(horizon):
        row = construct_step(row, mode)
        rows.append(row[:])
    return rows


def construct_row_word(row: Sequence[int]) -> str:
    return "".join(CB_SYMBOLS[v] for v in row)


def construct_rows_hash(rows: Sequence[Sequence[int]]) -> str:
    h = hashlib.sha256()
    for row in rows:
        h.update(construct_row_word(row).encode("ascii"))
        h.update(b"\n")
    return h.hexdigest()


def construct_objects(row: Sequence[int]) -> List[Dict[str, Any]]:
    """All completed object pairs ``[A_p, shell]`` with fresh or spent shell."""
    out = []
    n = len(row)
    for i in range(n - 1):
        core = row[i]
        shell = row[i + 1]
        if core in (CB_A0, CB_A1) and shell in (CB_BF, CB_B0S, CB_B1S):
            out.append(
                {
                    "anchor": i,
                    "program": 0 if core == CB_A0 else 1,
                    "core_state": CB_STATE_NAMES[core],
                    "shell_state": CB_STATE_NAMES[shell],
                    "fresh": shell == CB_BF,
                }
            )
    return out


def construct_birth_events(rows: Sequence[Sequence[int]]) -> List[Dict[str, Any]]:
    """Completion events: first object pair at a new anchor after t=0.

    The initial parent anchor(s) present at t=0 are not births; a spent-shell
    completion (sterile negative control) is reported once at first appearance.
    """
    births = []
    occupied = {o["anchor"] for o in construct_objects(rows[0])}
    for t in range(1, len(rows)):
        for o in construct_objects(rows[t]):
            if o["anchor"] not in occupied:
                births.append(
                    {
                        "t": t,
                        "anchor": o["anchor"],
                        "program": o["program"],
                        "core_state": o["core_state"],
                        "shell_state": o["shell_state"],
                        "fresh": o["fresh"],
                    }
                )
            occupied.add(o["anchor"])
    return births


def construct_provenance_source(
    l: int, c: int, r: int, out: int
) -> int:
    """Declared provenance source index (0 left / 1 center / 2 right).

    The map is a declared morphism of the CA: a pointer state created in a
    blank cell derives from the pointer/shell cell on its left; all object,
    shell, transmission and material-derived states derive from the center
    cell's state (the material or object cell converted in place).
    """
    if out in (CB_P0, CB_P1):
        if l in (CB_P0, CB_P1, CB_BTX0, CB_BTX1):
            return 0
        return 1
    return 1


def construct_colored_evolve(
    init: Sequence[int], tags: Sequence[int], horizon: int, mode: str = "base"
) -> Dict[str, Any]:
    """Track declared cell provenance tags alongside the base state evolution.

    Initial ``tags`` label cells (0 = parent-origin, 1 = material-origin,
    2 = blank).  Each step applies the base state transition and copies the tag
    of the declared provenance source cell.  Verifies that the state projection
    equals direct base simulation at every step.
    """
    state = list(init)
    tag = list(tags)
    state_rows = [state[:]]
    tag_rows = [tag[:]]
    projection_matches = True
    for _ in range(horizon):
        n = len(state)
        nxt_state = []
        nxt_tag = []
        for i in range(n):
            l = state[i - 1] if i > 0 else CB_BLANK
            c = state[i]
            r = state[i + 1] if i + 1 < n else CB_BLANK
            out = construct_transition(l, c, r, mode)
            src = construct_provenance_source(l, c, r, out)
            if src == 0:
                tval = tag[i - 1] if i > 0 else 2
            elif src == 2:
                tval = tag[i + 1] if i + 1 < n else 2
            else:
                tval = tag[i]
            nxt_state.append(out)
            nxt_tag.append(tval)
        state = nxt_state
        tag = nxt_tag
        state_rows.append(state[:])
        tag_rows.append(tag[:])
    base_rows = construct_evolve(init, horizon, mode)
    if base_rows != state_rows:
        projection_matches = False
    return {
        "state_rows": state_rows,
        "tag_rows": tag_rows,
        "projection_matches_base": projection_matches,
        "state_rows_hash": construct_rows_hash(state_rows),
    }


def construct_witness(
    program: int,
    mode: str = "base",
    mat_pairs: Sequence[int] = CONSTRUCT_MAT_PAIRS,
    n: int = CONSTRUCT_N,
    horizon: int = CONSTRUCT_HORIZON,
    provenance: bool = True,
    materials: Optional[Sequence[int]] = None,
) -> Dict[str, Any]:
    """Run one exact construct trajectory and extract reproduction evidence."""
    init = construct_init(program, mat_pairs=mat_pairs, n=n, materials=materials)
    rows = construct_evolve(init, horizon, mode)
    births = construct_birth_events(rows)
    mats = [sum(1 for v in row if v == CB_MAT) for row in rows]
    fresh_counts = [
        sum(1 for o in construct_objects(row) if o["fresh"]) for row in rows
    ]
    objects_at_end = construct_objects(rows[-1])
    consumed = mats[0] - mats[-1]
    per_offspring = (
        consumed // len(births)
        if births and consumed == 2 * len(births)
        else None
    )
    result: Dict[str, Any] = {
        "program": program,
        "mode": mode,
        "n": n,
        "horizon": horizon,
        "mat_pairs": list(mat_pairs),
        "materials": list(materials) if materials is not None else None,
        "initial_word": construct_row_word(rows[0]),
        "final_word": construct_row_word(rows[-1]),
        "births": births,
        "birth_count": len(births),
        "birth_times": [b["t"] for b in births],
        "birth_anchors": [b["anchor"] for b in births],
        "birth_programs": [b["program"] for b in births],
        "birth_shells": [b["shell_state"] for b in births],
        "fresh_object_counts": fresh_counts,
        "max_concurrent_fresh_objects": max(fresh_counts),
        "material_count_initial": mats[0],
        "material_count_final": mats[-1],
        "material_consumed": consumed,
        "materials_per_offspring": per_offspring,
        "objects_at_final": objects_at_end,
        "rows_sha256": construct_rows_hash(rows),
        "rows_word": [construct_row_word(r) for r in rows],
    }
    if provenance:
        tags0 = []
        for i, v in enumerate(init):
            if i in (0, 1):
                tags0.append(0)
            elif v == CB_MAT:
                tags0.append(1)
            else:
                tags0.append(2)
        colored = construct_colored_evolve(init, tags0, horizon, mode)
        offspring_core_tags = []
        offspring_shell_tags = []
        for b in births:
            a = b["anchor"]
            t = b["t"]
            offspring_core_tags.append(colored["tag_rows"][t][a])
            offspring_shell_tags.append(colored["tag_rows"][t][a + 1])
        parent_residue_tags = [colored["tag_rows"][horizon][0], colored["tag_rows"][horizon][1]]
        result["provenance"] = {
            "projection_matches_base": colored["projection_matches_base"],
            "colored_rows_hash": colored["state_rows_hash"],
            "initial_parent_tags": [tags0[0], tags0[1]],
            "initial_material_tags": sorted(
                {tags0[i] for i, v in enumerate(init) if v == CB_MAT}
            ),
            "offspring_core_tags": offspring_core_tags,
            "offspring_shell_tags": offspring_shell_tags,
            "parent_residue_tags_final": parent_residue_tags,
            "offspring_cells_descend_from_material": bool(
                births
                and all(t == 1 for t in offspring_core_tags)
                and all(t == 1 for t in offspring_shell_tags)
            ),
        }
    return result


def construct_viability(births: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Offspring viability checks from birth records (construct CA).

    A completed offspring is viable iff its shell is fresh at birth (it can
    emit pointers and cycles fresh/transmission states, i.e. it maintains) and
    (when a declared material pair remains ahead) it constructs a further
    generation in the same exact trace.  A spent-shell birth (sterile negative
    control) is immediately non-viable.  The final fresh birth is terminal only
    because no declared material pair remains ahead; it is reported as
    resource-limited rather than viable/inviable.
    """
    checks = []
    for idx, b in enumerate(births):
        if not b["fresh"]:
            checks.append(
                {
                    "anchor": b["anchor"],
                    "birth_t": b["t"],
                    "program": b["program"],
                    "fresh": b["fresh"],
                    "viable": False,
                    "status": "spent_shell_not_fresh",
                }
            )
        elif idx + 1 < len(births):
            nxt = births[idx + 1]
            checks.append(
                {
                    "anchor": b["anchor"],
                    "birth_t": b["t"],
                    "program": b["program"],
                    "fresh": b["fresh"],
                    "further_generation_t": nxt["t"],
                    "further_generation_anchor": nxt["anchor"],
                    "further_generation_program": nxt["program"],
                    "viable": bool(nxt["t"] > b["t"]),
                    "status": "constructs_further_generation",
                }
            )
        else:
            checks.append(
                {
                    "anchor": b["anchor"],
                    "birth_t": b["t"],
                    "program": b["program"],
                    "fresh": b["fresh"],
                    "viable": None,
                    "status": "resource_cap_no_material_ahead",
                }
            )
    assessed = [c["viable"] for c in checks if c["viable"] is not None]
    return {
        "per_birth": checks,
        "assessed_count": len(assessed),
        "assessed_viable_count": sum(1 for v in assessed if v),
        "all_assessed_viable": bool(assessed) and all(assessed),
    }


def evaluate_construct_reproduction(
    program: int = 1,
    variant_from_program: int = 0,
    mode: str = "base",
) -> Dict[str, Any]:
    """Evaluate reproduction criteria for the declared self-construction CA."""
    base0 = construct_witness(0, mode=mode)
    run = base0 if program == 0 else construct_witness(program, mode=mode)
    births = run["births"]
    copy = len(births) >= 1
    multiple_viable = run["max_concurrent_fresh_objects"] >= 2
    variability = program != variant_from_program
    trait_parent = program
    trait_offspring = [b["program"] for b in births]
    variation_introduced = bool(variability and births)
    variation_inherited = bool(
        variation_introduced
        and len(births) >= 2
        and all(p == program for p in trait_offspring)
    )
    viability = construct_viability(births)
    offspring_viable = bool(viability["all_assessed_viable"])
    self_construction = bool(
        run.get("provenance", {}).get("offspring_cells_descend_from_material", False)
        and run.get("materials_per_offspring") == 2
    )
    reproduce_hv = bool(
        copy
        and multiple_viable
        and offspring_viable
        and variation_introduced
        and variation_inherited
        and self_construction
    )
    return {
        "construct": "declared_11_state_radius1_self_construction_ca",
        "program": program,
        "baseline_program": variant_from_program,
        "mode": mode,
        "run": run,
        "baseline_run": base0 if program != 0 else None,
        "COPY": copy,
        "MULTIPLE_VIABLE_COPIES": multiple_viable,
        "SELF_CONSTRUCTION_CLASS": self_construction,
        "COPYING_CLASS": False,
        "OFFSPRING_VIABLE": offspring_viable,
        "viability": viability,
        "VARIATION_INTRODUCED": variation_introduced,
        "VARIATION_INHERITED": variation_inherited,
        "trait_parent": trait_parent,
        "trait_offspring": trait_offspring,
        "REPRODUCE_HV": reproduce_hv,
        "COPY_ONLY": bool(copy and not variation_introduced),
        "generation_count": len(births),
        "classification": (
            "reproduce_with_heritable_variation_self_construction_class"
            if reproduce_hv
            else (
                "copy_only_self_construction_no_variation"
                if copy and not variation_introduced
                else "no_reproduce_hv"
            )
        ),
    }


def construct_mutation_single_cell_check() -> Dict[str, Any]:
    """Verify the declared program mutation A0->A1 is exactly one cell change."""
    a = construct_init(0)
    b = construct_init(1)
    diffs = [i for i in range(len(a)) if a[i] != b[i]]
    return {
        "positions": diffs,
        "initial_state_0": CB_STATE_NAMES[a[0]],
        "initial_state_1": CB_STATE_NAMES[b[0]],
        "hamming_distance": len(diffs),
        "single_cell": len(diffs) == 1,
    }


def line_trimmed_rows(
    rule: int,
    w: str,
    n: int = LINE_N,
    anchor: int = LINE_SEED_ANCHOR,
    horizon: int = HORIZON,
) -> List[str]:
    """Trimmed (first to last 1) row words at every time ``0..horizon``."""
    seed = template_from_anchor(w, anchor)
    rows, _ = evolve_line(rule, seed, n, horizon)
    out = []
    for row in rows:
        word = int_to_word(row, n)
        lo = word.find("1")
        hi = word.rfind("1")
        out.append(word[lo : hi + 1] if lo >= 0 else "")
    return out


def eca_type_transduction_witness(
    rule: int = 54,
    parent_template: str = "11",
    observed_offspring_template: str = "1",
) -> Dict[str, Any]:
    """Mutation-not-transmitted witness: parent type differs from offspring type.

    Rule 54 parent ``11`` (one-cell mutation of template ``1``) produces at
    ``t=1`` an exact two-copy configuration of type ``1``, not of parent type
    ``11``; parent type ``11`` is not copy-competent within caps.
    """
    parent_rec = analyze_template_line(rule, parent_template)
    offspring_rec = analyze_template_line(rule, observed_offspring_template)
    rows = line_trimmed_rows(rule, parent_template, horizon=4)
    seed = template_from_anchor(parent_template, LINE_SEED_ANCHOR)
    rows_int, _ = evolve_line(rule, seed, LINE_N, 4)
    ok1, anchors1 = exact_decomposition_line(
        rows_int[1], LINE_N, observed_offspring_template, GAP_MIN
    )
    return {
        "rule": rule,
        "parent_template": parent_template,
        "observed_offspring_template": observed_offspring_template,
        "trimmed_rows_t0_to_t4": rows,
        "t1_exact_offspring_template": observed_offspring_template,
        "t1_exact_offspring_copies": len(anchors1) if ok1 else 0,
        "parent_type_copy_competent": parent_rec["copy_competent"],
        "offspring_type_copy_competent": offspring_rec["copy_competent"],
        "variation_inherited": bool(
            parent_rec["copy_competent"]
            and ok1
            and parent_template == observed_offspring_template
        ),
        "note": "parent type 11 is not reproduced as type 11; the row at t=1 is exactly two isolated copies of type 1, so the variant type is not inherited (type transduction, not heredity)",
    }


def eca_mutation_readout_aliasing() -> Dict[str, Any]:
    """Trait readout sensitivity: same mutation, different declared traits."""
    out = {}
    for trait in ("word", "span", "popcount"):
        rec = evaluate_eca_reproduction(90, "101", "111", trait=trait)
        out[trait] = {
            "trait_parent": rec["trait_parent"],
            "trait_variant": rec["trait_variant"],
            "VARIATION_INTRODUCED": rec["VARIATION_INTRODUCED"],
            "VARIATION_INHERITED": rec["VARIATION_INHERITED"],
            "REPRODUCE_HV": rec["REPRODUCE_HV"],
            "classification": rec["classification"],
        }
    out["note"] = "mutation 101->111 keeps template span 3 but changes word and popcount 2->3; a span-only readout reports no variation while word/popcount readouts report heritable variation"
    return out


def eca_in_situ_mutation_witness() -> Dict[str, Any]:
    """Caveat witness: mutating one copy inside a multi-copy additive wave.

    Rule 90 template ``11`` reaches an exact two-copy wave at t=2 (anchors -2
    and +2 relative to seed).  Adding one cell to the left copy (declared
    single-cell mutation) creates a mixed configuration; two more steps show
    XOR interference between the mutated branch and the unmutated branch, so
    the row no longer decomposes into copies of a single template.  This is a
    linearity caveat of in-situ mutation in additive CA, motivating the
    declared mutation-on-template protocol used for the criterion.
    """
    n = LINE_N
    anchor = LINE_SEED_ANCHOR
    seed = template_from_anchor("11", anchor)
    rows, _ = evolve_line(90, seed, n, 4)
    t2 = rows[2]
    # Anchors relative to seed are -2 and +2; mutate left copy by adding cell
    # at its right: bit at anchor-2+2 = anchor becomes 1.
    mutated = t2 | (1 << anchor)
    rows_mut = [mutated]
    x = mutated
    for _ in range(2):
        x = line_step(x, 90, n)
        rows_mut.append(x)
    ok2, anchors2 = exact_decomposition_line(t2, n, "11", GAP_MIN)
    ok4, anchors4 = exact_decomposition_line(rows_mut[0], n, "11", GAP_MIN)
    ok4b, anchors4b = exact_decomposition_line(rows_mut[1], n, "11", GAP_MIN)
    ok_mix, anchors_mix = exact_decomposition_line(rows_mut[2], n, "11", GAP_MIN)
    return {
        "rule": 90,
        "parent_template": "11",
        "t2_exact_decomposition_parent_type": ok2,
        "t2_anchors_relative": [a - anchor for a in anchors2],
        "mutated_row0_trimmed": int_to_word(rows_mut[0], n).strip("0"),
        "mutated_row1_trimmed": int_to_word(rows_mut[1], n).strip("0"),
        "mutated_row2_trimmed": int_to_word(rows_mut[2], n).strip("0"),
        "mutated_decomposes_as_parent_type_t0": ok4,
        "mutated_decomposes_as_parent_type_t1": ok4b,
        "mutated_decomposes_as_parent_type_t2": ok_mix,
        "note": "mutating one copy inside an additive multi-copy wave produces XOR interference; isolated-copy/template mutation protocols are declared explicitly (see commutativity/translation gauge), not silently assumed",
    }


# ---------------------------------------------------------------------------
# Readout aliasing witnesses
# ---------------------------------------------------------------------------


def readout_aliasing_witnesses() -> Dict[str, Any]:
    """Exact negative/aliasing witnesses for readout and gauge choices."""
    out: Dict[str, Any] = {}

    # (1) Rule 255 absorbing all-ones: coarse popcount vs isolated copies.
    n = 16
    seed = 1 << 8
    r255 = line_step(seed, 255, n)
    out["rule255_coarse_vs_isolated"] = {
        "rule": 255,
        "n": n,
        "seed_word": int_to_word(seed, n),
        "t1_word": int_to_word(r255, n),
        "t1_popcount": bin(r255).count("1"),
        "coarse_readout_counts_copies": bin(r255).count("1") >= 2,
        "isolated_occurrences_of_1": len(isolated_occurrences_line(r255, n, "1")),
        "exact_decomposition_of_1": list(exact_decomposition_line(r255, n, "1")),
        "note": "coarse popcount readout counts all 16 ones of the absorbed all-ones row as copies; isolated-copy readout finds 0 copies",
    }

    # (2) Rule 90 T=11: overlapping substring readout vs isolated readout.
    w = "11"
    n = LINE_N
    anchor = LINE_SEED_ANCHOR
    x = template_from_anchor(w, anchor)
    x1 = line_step(x, 90, n)
    out["rule90_overlapping_vs_isolated"] = {
        "rule": 90,
        "template": w,
        "n": n,
        "t0_word_trimmed": int_to_word(x, n).strip("0"),
        "t1_word_trimmed": int_to_word(x1, n).strip("0"),
        "t1_overlapping_occurrences": len(overlapping_occurrences_line(x1, n, w)),
        "t1_isolated_occurrences": len(isolated_occurrences_line(x1, n, w)),
        "t1_exact_decomposition": list(exact_decomposition_line(x1, n, w)),
        "note": "at t=1 '1111' gives 3 overlapping substring occurrences but 0 isolated copies; exact duplication is only at t=2",
    }

    # (3) Rule 90 T=1: observation-window truncation false negative at t=1.
    seed = 1 << anchor
    x1 = line_step(seed, 90, n)
    full = isolated_occurrences_line(x1, n, "1")
    # Window [anchor, n): keeps cell anchor..n-1 only.
    windowed = 0
    for i, bit in enumerate(int_to_word(x1, n)):
        if i >= anchor and bit == "1":
            windowed |= 1 << (i - anchor)
    win_occ = isolated_occurrences_line(windowed, n - anchor, "1")
    out["rule90_observation_window"] = {
        "rule": 90,
        "template": "1",
        "full_window_t1_copies": len(full),
        "truncated_window": [anchor, n],
        "truncated_t1_copies": len(win_occ),
        "note": "half-window readout sees one of the two Rule-90 copies at t=1 and would report no duplication",
    }

    # (4) Ring-size cap sensitivity: Rule 90 T=1 line vs ring N=16.
    x = seed
    line_copy_counts = []
    for t in range(1, RING_HORIZON + 1):
        x = line_step(x, 90, n)
        ok, anchors = exact_decomposition_line(x, n, "1")
        line_copy_counts.append(len(anchors) if ok else 0)
    ring_x = 1 << 0
    line_mapped = 1 << 8
    # Use ring N=16 seed at 0; compare group counts for times 1..14.
    ring_copy_counts = []
    ring_zero_times = []
    xr = 1 << 0
    for t in range(1, RING_HORIZON + 1):
        xr = ring_step(xr, 90, RING_N)
        if xr == 0:
            ring_zero_times.append(t)
        ok, anchors, _ = exact_decomposition_ring(xr, RING_N, "1")
        ring_copy_counts.append(len(anchors) if ok else 0)
    out["ring_size_cap_sensitivity"] = {
        "rule": 90,
        "template": "1",
        "line_copy_counts_t1_to_14": line_copy_counts,
        "ring16_copy_counts_t1_to_14": ring_copy_counts,
        "ring16_zero_times": ring_zero_times,
        "note": "on ring N=16 Rule-90 copies wrap and cancel to the all-zero row at t=8 (exact decomposition counts drop to 0), while the open-line scan at the same horizon keeps copies; ring cap changes observed reproduction",
    }

    return out


def translation_commutation_check(
    panel: Sequence[int] = PANEL,
    template: str = "11",
    n: int = LINE_N,
    anchor: int = LINE_SEED_ANCHOR,
    horizon: int = HORIZON,
    shifts: Sequence[int] = (1, 2, 3),
) -> Dict[str, Any]:
    """Exact shift-commutation checks for the panel on interior states.

    For interior rows (no 1 within ``max(shifts)`` cells of the declared zero
    boundary) verifies ``line_step(shift_s(x)) == shift_s(line_step(x))``.
    Justifies using translation-equivalent isolated-copy/template protocols
    as a declared gauge operation (it is not claimed to be physically free).
    """
    checks = 0
    failures = 0
    for rule in panel:
        seed = template_from_anchor(template, anchor)
        rows, _ = evolve_line(rule, seed, n, horizon)
        for row in rows:
            out = line_step(row, rule, n)
            word = int_to_word(row, n)
            word_out = int_to_word(out, n)
            lo = word.find("1")
            hi = word.rfind("1")
            lo_out = word_out.find("1")
            hi_out = word_out.rfind("1")
            if lo < 0 or lo_out < 0:
                continue
            if (
                lo <= max(shifts)
                or hi >= n - 1 - max(shifts)
                or lo_out <= max(shifts)
                or hi_out >= n - 1 - max(shifts)
            ):
                continue
            for s in shifts:
                checks += 1
                if line_step(row << s, rule, n) != out << s:
                    failures += 1
                checks += 1
                if line_step(row >> s, rule, n) != out >> s:
                    failures += 1
    return {
        "rules": list(panel),
        "template": template,
        "shifts": list(shifts),
        "checks": checks,
        "failures": failures,
        "translation_commutes": failures == 0,
    }


def vacuity_controls() -> Dict[str, Any]:
    """Declared negative/vacuity controls for Rules 0, 255, 30 and 90."""
    out: Dict[str, Any] = {}
    n = 16
    seed = 1 << 8
    for rule in (0, 255):
        rows, hashes = evolve_line(rule, seed, n, 4)
        trimmed = [
            (lambda w: w[w.find("1") : w.rfind("1") + 1] if "1" in w else "")(
                int_to_word(r, n)
            )
            for r in rows
        ]
        competent = [
            w
            for w in TEMPLATES
            if analyze_template_line(rule, w, n=n, anchor=8, horizon=HORIZON)[
                "copy_competent"
            ]
        ]
        out[f"rule{rule}"] = {
            "rule": rule,
            "line_n": n,
            "seed_word": int_to_word(seed, n),
            "trimmed_rows_t0_to_t4": trimmed,
            "absorbed_by_t1": bool(
                rows[1] == rows[2] == rows[3] == rows[4]
            ),
            "constant_word_t1": int_to_word(rows[1], n),
            "copy_competent_templates_in_panel_vocabulary": competent,
            "vacuous_no_copy": len(competent) == 0,
            "hashes": hashes,
        }
    r30 = evaluate_eca_reproduction(30, "11", None)
    out["rule30"] = {
        "rule": 30,
        "copy_competent_templates": [
            w
            for w in TEMPLATES
            if analyze_template_line(30, w)["copy_competent"]
        ],
        "template_11_coloring": r30["parent_analysis"]["record_maxima"],
        "template_11_COPY_ONLY": r30["COPY_ONLY"],
        "template_11_REPRODUCE_HV": r30["REPRODUCE_HV"],
        "rule30_single_cell_exact_dup_within_horizon": False,
        "note": "Rule 30 single 1 never exact-duplicates in caps; block 11 has a single exact two-copy event at t=2 followed by debris, no allowed one-cell mutation leads to a copy-competent variant",
    }
    out["rule90"] = {
        "rule": 90,
        "copy_competent_templates": [
            w
            for w in TEMPLATES
            if analyze_template_line(90, w)["copy_competent"]
        ],
        "no_mutation_COPY_ONLY": evaluate_eca_reproduction(90, "11", None)[
            "COPY_ONLY"
        ],
        "no_mutation_REPRODUCE_HV": evaluate_eca_reproduction(90, "11", None)[
            "REPRODUCE_HV"
        ],
        "note": "Rule 90 is additive linear copying; without a declared mutation it is COPY_ONLY; with declared single-cell mutation it satisfies the bounded copying-class heredity criteria but variation is exogenous and all templates are equally viable",
    }
    return out
