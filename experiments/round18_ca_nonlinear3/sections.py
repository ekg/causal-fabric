"""Exact certificates and result sections for lane ``round18_ca_nonlinear3``.

Design rules: exact integer arithmetic only, no floats, no randomness, no wall
clock, no sibling-lane import.  Every bounded scan is capped as declared in
``conventions.caps``; all all-``n`` statements live in ``notes.md`` /
``claims.tsv`` grounded in analytic proofs and are listed in
``theorem_index``.
"""

from __future__ import annotations

import collections
import hashlib
import itertools
import json
from pathlib import Path

from . import core as C

ROOT = Path(__file__).resolve().parents[2]

LANE = "round18_ca_nonlinear3"
OWNER = "round18-ca-nonlinear3"
ROUND = 18
PREFIX = "R18CNL3-"
BASE_COMMIT = "a597269"

# ---------------------------------------------------------------------------
# Declared caps (finite exact computations only)
# ---------------------------------------------------------------------------

CAPS = {
    "eca_rules": 256,
    "composition_eca_ordered_pairs": 484,
    "triangular_b_max": 3,
    "triangular_power_m_max": 3,
    "two_offset_halfwidth_max": 4,
    "two_offset_b_negative_counterexample": {"offsets": [-2, -1], "rule": "AND"},
    "window4_rules": 65536,
    "window4_extra_delays": 1,
    "dilated_u_max": 4,
    "dilated_spot_u": [5, 6],
    "layout_n": [5, 7],
    "layout_rules": "the 10 left-permutive full-dependency ECA rules",
    "mn_verify_continuation_depth_max": 4,
}

# ---------------------------------------------------------------------------
# Primary sources (fetched in this lane; exact URLs, responses, caveats)
# ---------------------------------------------------------------------------

LEVINE_TITLE = "Regular Language Invariance under One-Dimensional Cellular Automaton Rules"
LEVINE_JOURNAL = "Complex Systems 6 (1992) 163-178"
LEVINE_URL = "https://content.wolfram.com/sites/13/2018/02/06-2-5.pdf"
LEVINE_QUOTE_MEALY = (
    "A Mealy machine (a finite automaton that produces output on state "
    "transition; for more information see [3]) is constructed with k^{2r} "
    "states, one state for each string of length 2r"
)
LEVINE_QUOTE_PERMUTIVE = (
    "Then R is left permutive if R'(pa_1),...,R'(pa_k) permute the elements of "
    "Sigma, for all p such that |p| = d-1. Right permutive rules are defined "
    "similarly (see [4])."
)
LEVINE_QUOTE_SURJECTIVE = (
    "Then R_2 is also a left permutive rule, and hence surjective"
)
LEVINE_QUOTE_ECA_NUMBERING = (
    "one-dimensional, two-state, radius 1 cellular automata are specified by an "
    "eight-digit binary number in which the leftmost digit is R(111), followed "
    "by R(110), ... R(000)"
)

MIHOV_URL = "https://lml.bas.bg/~stoyan/finite-state-techniques.pdf"
MIHOV_TITLE = "Finite-State Techniques: Automata, Transducers and Bimachines"
MIHOV_QUOTE_TOC = (
    "5.4 Minimal subsequential finite-state transducers - Myhill-Nerode "
    "relation for subsequential transducers . . . . . . . . . . . . . . . . . "
    ". . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . "
    ". . . . . 102"
)

SEARCH_IDS = ["my10n3wrvlhlri", "my10n5i90gpqot"]
FETCH_IDS = ["my10nkhsvqddak", "my10nrh3fgg1v7"]


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _q(text):
    """Normalized quote hash: collapse whitespace, lowercase."""
    norm = " ".join(text.lower().split())
    return _sha(norm)


def sources():
    return [
        {
            "id": "LEVINE1992",
            "title": LEVINE_TITLE,
            "author": "Lenore Levine",
            "venue": LEVINE_JOURNAL,
            "url": LEVINE_URL,
            "fetched_via": "fetch_content mode=readable, response my10nkhsvqddak",
            "used_for": [
                "Section 2: de Bruijn-style Mealy machine with one state per 2r-bit window for a radius-r CA local rule (sliding-window transducer)",
                "p.170: definition of left-permutive / right-permutive rules by effective diameter",
                "p.171 Theorem 9 proof: 'and hence surjective' for left-permutive rules",
                "p.171: standard two-state radius-one ECA numbering (leftmost digit R(111))",
            ],
            "quotes": [
                {"text": LEVINE_QUOTE_MEALY, "sha256_normalized": _q(LEVINE_QUOTE_MEALY), "location": "Section 2, p.164"},
                {"text": LEVINE_QUOTE_PERMUTIVE, "sha256_normalized": _q(LEVINE_QUOTE_PERMUTIVE), "location": "p.170"},
                {"text": LEVINE_QUOTE_SURJECTIVE, "sha256_normalized": _q(LEVINE_QUOTE_SURJECTIVE), "location": "p.171, Theorem 9 proof"},
                {"text": LEVINE_QUOTE_ECA_NUMBERING, "sha256_normalized": _q(LEVINE_QUOTE_ECA_NUMBERING), "location": "Section 4.1, p.171"},
            ],
            "caveats": (
                "Journal article (Complex Systems, 1992). Extracted PDF text has normalized "
                "spacing/ligature artifacts, so quotes are whitespace-normalized before hashing "
                "and are not claimed to be typographically exact. The paper invokes "
                "'left permutive => surjective' without proof and cites [2]; our lane proves the "
                "finite-window surjectivity lemma used in R18CNL3-02 self-containedly and uses "
                "Levine only for terminology and the standard Mealy construction."
            ),
        },
        {
            "id": "MIHOV_SCHULZ2018",
            "title": MIHOV_TITLE,
            "author": "Stoyan Mihov, Klaus U. Schulz",
            "venue": "Cambridge University Press, pre-publication version dated November 29, 2018",
            "url": MIHOV_URL,
            "fetched_via": "fetch_content mode=readable, response my10nrh3fgg1v7 (first 100 pages extracted)",
            "used_for": [
                "terminology: Section 5.4 'Minimal subsequential finite-state transducers - Myhill-Nerode relation for subsequential transducers'",
                "terminology: Section 3.4 Myhill-Nerode equivalence for minimal deterministic automata",
            ],
            "quotes": [
                {"text": MIHOV_QUOTE_TOC, "sha256_normalized": _q(MIHOV_QUOTE_TOC), "location": "Table of contents, p.v"},
            ],
            "caveats": (
                "Pre-publication PDF; the fetch extracted only the first 100 pages, so the body of "
                "Section 5.4 (p.102) was not retrieved. Used for terminology/pointers only, with "
                "search response my10n5i90gpqot as context; all state-count proofs in this lane are "
                "self-contained."
            ),
        },
        {
            "id": "KARI2024",
            "title": "Cellular Automata (lecture notes)",
            "author": "Jarkko Kari",
            "venue": "University of Turku, Spring 2024, unrefereed lecture notes",
            "url": "https://users.utu.fi/jkari/wp-content/uploads/sites/1251/2023/12/fullnotes.pdf",
            "fetched_via": "not re-fetched in this lane; recorded as committed sibling text (fetch id my0zvx7f9ck7ir in experiments/round18_ca_memory3/data/results.json)",
            "used_for": ["ECA numbering and permutivity terminology via committed sibling notes text only"],
            "quotes": [],
            "caveats": "Unrefereed notes; no theorem is imported. Any assertion in this lane is proved self-containedly or certified in-lane.",
        },
        {
            "id": "SEARCH_CONTEXT",
            "title": "Leftmost-permutive 1D CA surjectivity; minimal subsequential transducer residual-state principle",
            "author": "web_search providers (aggregated snippets)",
            "venue": "search responses",
            "url": "response ids: " + ", ".join(SEARCH_IDS),
            "fetched_via": "web_search (no theorem imported from snippets; used only to locate primary sources)",
            "used_for": ["context for permutive-surjective framing and Myhill-Nerode minimal transducer state counts"],
            "quotes": [],
            "caveats": "Search snippets are not sources; only the two fetched documents above are cited.",
        },
    ]


LINEAGE_FILES = [
    "ROUND18_BRIEF.md",
    "experiments/round18_ca_nonlinear/notes.md",
    "experiments/round18_ca_memory3/notes.md",
    "experiments/round18_ca_spacetime/notes.md",
    "experiments/round18_ca_general/notes.md",
    "experiments/round18_ca_analytic/notes.md",
    "experiments/round18_ca_bridge/notes.md",
    "experiments/round18_ca_intrinsic2/notes.md",
    "experiments/round18_ca_process2/notes.md",
]


def provenance_sha256():
    out = {}
    for rel in LINEAGE_FILES:
        p = ROOT / rel
        if p.exists():
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


# ---------------------------------------------------------------------------
# ECA window reproduction certificate (independent of sibling code)
# ---------------------------------------------------------------------------


def eca_certificate():
    offs = C.ECA_OFFSETS
    dist = collections.Counter()
    dep_dist = collections.Counter()
    joint = collections.Counter()
    lp = []
    rp_only = []
    for tab in range(256):
        dep = C.dep_offsets(offs, tab)
        q = C.q_min(offs, tab)
        dist[q["q_min"]] += 1
        dep_dist[dep] += 1
        joint[(dep, q["q_min"])] += 1
        if C.left_permutive(offs, tab):
            lp.append(tab)
            if dep == (-1, 0, 1) and not C.perm_in_offset(offs, tab, 1):
                pass
        elif C.right_permutive(offs, tab) and dep == (-1, 0, 1):
            rp_only.append(tab)
    lp_full = [t for t in lp if C.dep_offsets(offs, t) == (-1, 0, 1)]
    lp_full_left_only = [t for t in lp_full if not C.right_permutive(offs, t)]
    delay_vectors = {
        "rule_1": C.q_delay_vector(offs, 1, 3),
        "rule_45": C.q_delay_vector(offs, 45, 3),
        "rule_150": C.q_delay_vector(offs, 150, 3),
        "rule_30": C.q_delay_vector(offs, 30, 3),
    }
    nonlinear_witness = {str(r): C.q_min(offs, r)["q_min"] for r in (1, 127, 128, 254)}
    ver = C.mn_verify(offs, 1, 1)
    return {
        "q_min_distribution": {str(k): v for k, v in sorted(dist.items())},
        "dependency_set_distribution": {
            ",".join(str(o) for o in k) if k else "empty": v for k, v in sorted(dep_dist.items(), key=lambda z: (len(z[0]), z[0]))
        },
        "joint_dependency_q": {
            ("empty" if not k[0] else ",".join(str(o) for o in k[0])) + "|q=" + str(k[1]): v
            for k, v in sorted(joint.items(), key=lambda z: (len(z[0][0]), z[0][0], z[0][1]))
        },
        "left_permutive_rules": lp,
        "left_permutive_full_dependency_rules": lp_full,
        "left_permutive_full_dependency_not_right_permutive": lp_full_left_only,
        "right_permutive_only_full_dependency_rules": sorted(rp_only),
        "delay_vectors_d0_to_d0_plus_3": delay_vectors,
        "nonlinear_klein_orbit_state_counts": nonlinear_witness,
        "mn_verify_rule_1_delay_1": ver,
        "committed_cross_check": {
            "source": "experiments/round18_ca_memory3/notes.md sections 6 and 3 (read as text, never imported)",
            "claimed_distribution": {"1": 6, "2": 22, "3": 88, "4": 140},
            "claimed_left_permutive_full_dependency": [30, 45, 75, 105, 120, 135, 150, 180, 210, 225],
            "claimed_right_permutive_only_q3": [86, 89, 101, 106, 149, 154, 166, 169],
            "claimed_rule_1_delay_sequence": [3, 4, 6, 10],
            "claimed_rule_45_delay_sequence": [4, 8, 16, 32],
            "claimed_rule_150_delay_sequence": [4, 8, 16, 32],
            "claimed_rule_1_q_min": 3,
        },
    }


def eca_certificate_ok(cert):
    cc = cert["committed_cross_check"]
    return (
        cert["q_min_distribution"] == cc["claimed_distribution"]
        and cert["left_permutive_full_dependency_rules"] == cc["claimed_left_permutive_full_dependency"]
        and cert["right_permutive_only_full_dependency_rules"] == cc["claimed_right_permutive_only_q3"]
        and cert["delay_vectors_d0_to_d0_plus_3"]["rule_1"] == cc["claimed_rule_1_delay_sequence"]
        and cert["delay_vectors_d0_to_d0_plus_3"]["rule_45"] == cc["claimed_rule_45_delay_sequence"]
        and cert["delay_vectors_d0_to_d0_plus_3"]["rule_150"] == cc["claimed_rule_150_delay_sequence"]
        and cert["mn_verify_rule_1_delay_1"]["classes"] == cc["claimed_rule_1_q_min"]
        and cert["mn_verify_rule_1_delay_1"]["all_distinguished"]
        and cert["mn_verify_rule_1_delay_1"]["well_defined"]
    )


# ---------------------------------------------------------------------------
# R18CNL3-02: left-permutive composition law certificate
# ---------------------------------------------------------------------------


def _b_sign(x):
    return 1 if x > 0 else (-1 if x < 0 else 0)


def expected_q(b, a):
    return 1 << (max(0, b) - a)


def composition_certificate():
    offs = C.ECA_OFFSETS
    lp = [t for t in range(256) if C.left_permutive(offs, t)]
    failures = []
    strict_pairs = []
    rows = 0
    defect_hist = collections.Counter()
    for f in lp:
        df = C.dep_offsets(offs, f)
        af, bf = df[0], df[-1]
        qf = C.mn_classes(offs, f, max(0, bf))
        for g in lp:
            dg = C.dep_offsets(offs, g)
            ag, bg = dg[0], dg[-1]
            qg = C.mn_classes(offs, g, max(0, bg))
            F_offs, F_tab = C.compose(offs, f, offs, g)
            dF = C.dep_offsets(F_offs, F_tab)
            rows += 1
            ok = True
            if not dF:
                ok = False
            else:
                aF, bF = dF[0], dF[-1]
                if aF != af + ag or bF != bf + bg:
                    ok = False
                if not C.left_permutive(F_offs, F_tab):
                    ok = False
                if not C.perm_in_offset(F_offs, F_tab, aF):
                    ok = False
                qF = C.mn_classes(F_offs, F_tab, max(0, bF))
                if qF != expected_q(bf + bg, af + ag):
                    ok = False
                # exact submultiplicativity criterion
                lhs = max(0, bf + bg)
                rhs = max(0, bf) + max(0, bg)
                defect = rhs - lhs
                if qF * (1 << defect) != qf * qg:
                    ok = False
                if defect != 0:
                    defect_hist[str(defect)] += 1
                    strict_pairs.append(
                        {
                            "f": f,
                            "g": g,
                            "a_f": af,
                            "b_f": bf,
                            "a_g": ag,
                            "b_g": bg,
                            "a_F": aF,
                            "b_F": bF,
                            "q_f": qf,
                            "q_g": qg,
                            "q_F": qF,
                            "product": qf * qg,
                            "defect_exponent": defect,
                        }
                    )
            if not ok:
                failures.append({"f": f, "g": g})
    # explicit strict witness beyond ECA: rule 30 composed with XOR on (-2,-1)
    og = (-2, -1)
    tg = 0
    for x in range(4):
        tg |= (((x >> 0) & 1) ^ ((x >> 1) & 1)) << x
    F_offs, F_tab = C.compose(offs, 30, og, tg)
    dF = C.dep_offsets(F_offs, F_tab)
    strict_witness = {
        "f": {"rule": "ECA 30", "offsets": list(offs), "dep": list(C.dep_offsets(offs, 30))},
        "g": {"offsets": list(og), "table": tg, "dep": list(C.dep_offsets(og, tg)), "description": "g(x)_i = x_{i-2} XOR x_{i-1}"},
        "composed_window": list(F_offs),
        "composed_dep": list(dF),
        "left_permutive_composed": C.left_permutive(F_offs, F_tab),
        "q_f": C.mn_classes(offs, 30, 1),
        "q_g": C.mn_classes(og, tg, 0),
        "q_composed": C.mn_classes(F_offs, F_tab, max(0, dF[-1])),
        "product": C.mn_classes(offs, 30, 1) * C.mn_classes(og, tg, 0),
        "defect_exponent": max(0, 1) + max(0, -1) - max(0, 0),
    }
    return {
        "rows": rows,
        "failures": failures,
        "all_ok": not failures,
        "strict_pair_count": len(strict_pairs),
        "strict_defect_histogram": dict(sorted(defect_hist.items())),
        "strict_pairs_first": strict_pairs[:8],
        "strict_witness_non_eca": strict_witness,
    }


# ---------------------------------------------------------------------------
# Triangular family: exact repeated-execution powers
# ---------------------------------------------------------------------------


def triangular_certificate():
    rows = 0
    failures = []
    table_summary = []
    for b in (1, 2, 3):
        # h on b variables x_{i+1..i+b}: truth table on 2**b inputs,
        # index = sum_j x_{i+1+j} 2**j ; variable b-1 must be genuine.
        for h in range(1 << (1 << b)):
            # genuine dependence on variable b-1
            genuine = False
            for x in range(1 << b):
                if not (x >> (b - 1)) & 1:
                    if ((h >> x) & 1) != ((h >> (x | (1 << (b - 1)))) & 1):
                        genuine = True
                        break
            if not genuine:
                continue
            # f(x)_i = x_i XOR h(x_{i+1..i+b}); offsets (b,...,1,0) so that
            # bit j of the composed window maps to offsets[j]
            f_offsets = tuple(range(b, -1, -1))
            f_table = 0
            for x in range(1 << (b + 1)):
                # bit j of x <-> offset b-j ; offset 0 is bit b (the identity term)
                idx_h = (x << 1) & ((1 << b) - 1)  # bits for offsets 0..b-1 shifted
                # build h-index from bits at offsets 1..b
                hv = 0
                for j in range(b):
                    off = j + 1
                    bit = (x >> (b - off)) & 1
                    hv |= bit << j
                val = ((x >> b) & 1) ^ ((h >> hv) & 1)
                f_table |= val << x
            q1 = C.q_min(f_offsets, f_table)
            ok = (
                q1["dep"][0] == 0
                and q1["dep"][-1] == b
                and C.left_permutive(f_offsets, f_table)
                and q1["q_min"] == (1 << b)
            )
            if not ok:
                failures.append({"b": b, "h": h, "stage": "base"})
            for m in (1, 2, 3):
                Pm_offs, Pm_tab = C.power(f_offsets, f_table, m)
                dP = C.dep_offsets(Pm_offs, Pm_tab)
                qm = C.q_min(Pm_offs, Pm_tab)
                ok = (
                    dP[0] == 0
                    and dP[-1] == m * b
                    and C.left_permutive(Pm_offs, Pm_tab)
                    and qm["q_min"] == (1 << (m * b))
                    and qm["q_min"] == q1["q_min"] ** m
                )
                rows += 1
                if not ok:
                    failures.append({"b": b, "h": h, "m": m, "dep": list(dP), "q": qm["q_min"]})
                if b == 2 and h == 0b10000000 and m in (1, 2, 3):
                    table_summary.append(
                        {
                            "b": b,
                            "h_table": h,
                            "m": m,
                            "window": [Pm_offs[0], Pm_offs[-1]],
                            "dep": list(dP),
                            "a": qm["a"],
                            "b": qm["b"],
                            "W": qm["W"],
                            "q_min": qm["q_min"],
                        }
                    )
    return {
        "rows": rows,
        "failures": failures,
        "all_ok": not failures,
        "example_rows": table_summary,
        "note": "triangular family f(x)_i = x_i XOR h(x_{i+1..x_{i+b}}) with h genuinely depending on its last argument; all h for b=1,2,3 and powers m=1,2,3",
    }


# ---------------------------------------------------------------------------
# R18CNL3-03: two-offset dependency theorem and the b<0 counterexample
# ---------------------------------------------------------------------------


def two_offset_certificate():
    rows_pos = 0
    rows_neg = 0
    failures = []
    grid = []
    neg_dist = collections.Counter()
    for a in (-3, -2, -1, 0, 1):
        for width in (1, 2, 3, 4):
            b = a + width
            offs = (b, a)  # bit 0 <-> offset a, bit 1 <-> offset b
            # all functions of 2 variables genuinely depending on both
            dist = collections.Counter()
            for tab in range(16):
                d = C.dep_offsets(offs, tab)
                if len(d) != 2:
                    continue
                q = C.q_min(offs, tab)
                exp = expected_q(b, a)
                dist[q["q_min"]] += 1
                if b >= 0:
                    rows_pos += 1
                    if q["q_min"] != exp:
                        failures.append({"a": a, "b": b, "table": tab, "q": q["q_min"], "expected": exp})
                else:
                    rows_neg += 1
                    neg_dist["%d|%d" % (a, b)] += 1
            grid.append({"a": a, "b": b, "q_distribution": {str(k): v for k, v in sorted(dist.items())}, "expected": expected_q(b, a)})
    # explicit b<0 counterexample: AND on offsets (-2,-1)
    offs = (-1, -2)  # bit0 <-> -2, bit1 <-> -1
    and_tab = 0
    for x in range(4):
        x0 = x & 1  # offset -2
        x1 = (x >> 1) & 1  # offset -1
        and_tab |= (x0 & x1) << x
    q_and = C.q_min(offs, and_tab)
    ver = C.mn_verify(offs, and_tab, 0)
    or_tab = 0
    for x in range(4):
        or_tab |= ((x & 1) | ((x >> 1) & 1)) << x
    return {
        "b_nonneg_rows": rows_pos,
        "b_nonneg_failures": failures,
        "b_nonneg_all_ok": not failures,
        "b_negative_rows": rows_neg,
        "b_negative_row_histogram": dict(sorted(neg_dist.items())),
        "grid": grid,
        "counterexample_and_neg2_neg1": {
            "offsets": [-2, -1],
            "rule": "AND(x_{i-2}, x_{i-1})",
            "dep": list(q_and["dep"]),
            "a": q_and["a"],
            "b": q_and["b"],
            "W": q_and["W"],
            "q_min": q_and["q_min"],
            "window_bound": q_and["window_bound"],
            "mn_verify": ver,
        },
    }


# ---------------------------------------------------------------------------
# R18CNL3-04: exhaustive classification of all 65536 four-cell windows
# ---------------------------------------------------------------------------


def window4_certificate():
    offs = C.W4_OFFSETS
    qdist = collections.Counter()
    joint = collections.Counter()
    perm_a_violations = []
    attained_not_perm_a = 0
    defects = collections.Counter()
    defect_examples = {}
    w0_rules = 0
    delay_pairs = collections.Counter()
    delay_monotone_violations = 0
    delay_strict = 0
    by_dsize_attainment = collections.Counter()
    for tab in range(1 << 16):
        dep = C.dep_offsets(offs, tab)
        q = C.q_min(offs, tab)
        qm = q["q_min"]
        qdist[qm] += 1
        joint[("empty" if not dep else ",".join(str(o) for o in dep), qm)] += 1
        if not dep:
            w0_rules += 1
            continue
        a, b = dep[0], dep[-1]
        W = q["W"]
        bound = 1 << W
        pa = C.perm_in_offset(offs, tab, a)
        if pa and qm != bound:
            perm_a_violations.append(tab)
        if (not pa) and qm == bound:
            attained_not_perm_a += 1
        if qm < bound:
            defects[W] += 1
            key = ",".join(str(o) for o in dep)
            if key not in defect_examples:
                defect_examples[key] = {"count": 0, "first_tables": []}
            defect_examples[key]["count"] += 1
            if len(defect_examples[key]["first_tables"]) < 3:
                defect_examples[key]["first_tables"].append(tab)
        by_dsize_attainment[(len(dep), 1 if qm == bound else 0)] += 1
        # delay monotonicity at d0, d0+1
        d0 = max(0, b)
        q0 = C.mn_classes(offs, tab, d0)
        q1 = C.mn_classes(offs, tab, d0 + 1)
        delay_pairs[(q0, q1)] += 1
        if q1 < q0:
            delay_monotone_violations += 1
        if q1 > q0:
            delay_strict += 1
    return {
        "rules_total": 1 << 16,
        "q_min_distribution": {str(k): v for k, v in sorted(qdist.items())},
        "joint_dependency_q": {("%s|q=%d" % k): v for k, v in sorted(joint.items())},
        "dependency_free_rules_W0": w0_rules,
        "permutivity_in_min_offset_sufficiency": {
            "violations": perm_a_violations,
            "violation_count": len(perm_a_violations),
        },
        "attaining_window_bound_without_permutivity": attained_not_perm_a,
        "defect_counts_by_W": {str(k): v for k, v in sorted(defects.items())},
        "defect_examples_by_dependency_set": defect_examples,
        "attainment_by_dependency_size": {
            "%d|%s" % (k[0], "attains" if k[1] else "below"): v for k, v in sorted(by_dsize_attainment.items())
        },
        "delay_check": {
            "extra_delay": 1,
            "monotonicity_violations": delay_monotone_violations,
            "strictly_increasing_pairs": delay_strict,
            "distinct_patterns": len(delay_pairs),
            "patterns": {"%d->%d" % k: v for k, v in sorted(delay_pairs.items())},
        },
    }


# ---------------------------------------------------------------------------
# R18CNL3-04: one-sided-permutive dilation theorem and layout conjugation
# ---------------------------------------------------------------------------


def _phi_genuine_2var():
    """All 10 Boolean functions of two variables genuinely depending on both.

    Table bit (a + 2*b) is phi(a, b); a is the first argument (offset -u in the
    right-permutive family), b the second (offset 0).
    """
    out = []
    for tab in range(16):
        d = C.dep_offsets((0, 1), tab)
        if len(d) == 2:
            out.append(tab)
    return out


def _phi_columns(tab):
    """Column functions b -> phi(a fixed, b)?  Returns per-b (phi(0,b), phi(1,b))."""
    cols = []
    for b in (0, 1):
        cols.append((((tab >> (0 + 2 * b)) & 1), ((tab >> (1 + 2 * b)) & 1)))
    return cols


def _phi_nonconstant_columns(tab):
    return sum(1 for c in _phi_columns(tab) if c[0] != c[1])


def _dilated_right(u, phi_tab):
    """y_i = x_{i+u} XOR phi(x_{i-u}, x_i); window (u, 0, -u) -> index h+2c+4l."""
    offsets = (u, 0, -u)
    table = 0
    for x in range(8):
        h = x & 1
        c = (x >> 1) & 1
        l = (x >> 2) & 1
        val = h ^ ((phi_tab >> (l + 2 * c)) & 1)
        table |= val << x
    return offsets, table


def _dilated_left(u, phi_tab):
    """y_i = x_{i-u} XOR phi(x_i, x_{i+u}); window (u, 0, -u) -> index h+2c+4l."""
    offsets = (u, 0, -u)
    table = 0
    for x in range(8):
        h = x & 1
        c = (x >> 1) & 1
        l = (x >> 2) & 1
        val = l ^ ((phi_tab >> (c + 2 * h)) & 1)
        table |= val << x
    return offsets, table


def dilated_one_sided_certificate():
    phis = _phi_genuine_2var()
    rows = []
    failures = []
    for phi in phis:
        ncols = _phi_nonconstant_columns(phi)
        right_expected_kind = "4^u" if ncols == 2 else "3^u"
        for u in range(1, CAPS["dilated_u_max"] + 1):
            # left-permutive orientation: always q_min = 4^u
            oL, tL = _dilated_left(u, phi)
            qL = C.q_min(oL, tL)
            okL = (
                list(qL["dep"]) == [-u, 0, u]
                and C.left_permutive(oL, tL)
                and qL["q_min"] == (1 << (2 * u))
            )
            if not okL:
                failures.append({"family": "left", "phi": phi, "u": u, "q": qL["q_min"]})
            # right-permutive-only orientation
            oR, tR = _dilated_right(u, phi)
            qR = C.q_min(oR, tR)
            base = 4 if ncols == 2 else 3
            # closed-form residual count pred = (f(0)+f(1))^u, f(v)=2 if column v non-const else 1
            f0 = 2 if _phi_columns(phi)[0][0] != _phi_columns(phi)[0][1] else 1
            f1 = 2 if _phi_columns(phi)[1][0] != _phi_columns(phi)[1][1] else 1
            okR = (
                list(qR["dep"]) == [-u, 0, u]
                and C.right_permutive(oR, tR)
                and C.permutive_offsets(oR, tR) in ((u,), (-u, 0, u))
                and qR["q_min"] == base ** u
                and qR["q_min"] == (f0 + f1) ** u
                and qR["q_min"] <= (1 << (2 * u))
            )
            if not okR:
                failures.append({"family": "right", "phi": phi, "u": u, "q": qR["q_min"], "expected": base ** u})
            rows.append(
                {
                    "phi_table": phi,
                    "phi_columns": [list(c) for c in _phi_columns(phi)],
                    "nonconstant_columns": ncols,
                    "u": u,
                    "left_q_min": qL["q_min"],
                    "right_q_min": qR["q_min"],
                    "right_closed_form": base ** u,
                    "right_expected_kind": right_expected_kind,
                    "window_bound": 1 << (2 * u),
                }
            )
    # spot rows at larger u for phi = OR (table 14) and phi = XOR (table 6)
    spot = []
    for phi in (14, 6):
        for u in CAPS["dilated_spot_u"]:
            oL, tL = _dilated_left(u, phi)
            oR, tR = _dilated_right(u, phi)
            qL = C.q_min(oL, tL)
            qR = C.q_min(oR, tR)
            base = 4 if _phi_nonconstant_columns(phi) == 2 else 3
            ok = qL["q_min"] == 4 ** u and qR["q_min"] == base ** u
            spot.append(
                {
                    "phi_table": phi,
                    "u": u,
                    "left_q_min": qL["q_min"],
                    "right_q_min": qR["q_min"],
                    "expected_left": 4 ** u,
                    "expected_right": base ** u,
                    "ok": ok,
                }
            )
            if not ok:
                failures.append({"family": "spot", "phi": phi, "u": u})
    return {
        "phi_genuine_2var_tables": phis,
        "rows": len(rows),
        "failures": failures,
        "all_ok": not failures,
        "theorem": (
            "for every genuine binary phi and every u>=1: the right-permutive dilated rule "
            "y_i = x_{i+u} XOR phi(x_{i-u}, x_i) has dep {-u,0,u} and exact q_min = (f0+f1)^u where "
            "f_v = 2 if column v of phi is non-constant else 1, i.e. 4^u when both columns are "
            "non-constant (phi = XOR/XNOR) and 3^u otherwise; the left-permutive dilated rule "
            "y_i = x_{i-u} XOR phi(x_i, x_{i+u}) has exact q_min = 4^u"
        ),
        "spot_rows": spot,
        "right_family_histogram": {str(k): v for k, v in sorted(collections.Counter(
            ("3^u" if r["right_expected_kind"] == "3^u" else "4^u") for r in rows).items())},
    }


def layout_certificate():
    offs = C.ECA_OFFSETS
    rules = [t for t in range(256) if C.left_permutive(offs, t) and C.dep_offsets(offs, t) == (-1, 0, 1)]
    # the 10 rules are exactly y_i = x_{i-1} XOR psi(x_i, x_{i+1}) for the ten genuine 2-var psi
    psi_type = {}
    for r in rules:
        # psi(c,h) = x_{i-1} component: f = l XOR psi(c,h)
        psi = 0
        for x in range(8):
            l = (x >> 2) & 1
            c = (x >> 1) & 1
            h = x & 1
            val = ((r >> x) & 1) ^ l
            psi |= val << (c + 2 * h)
        psi_type[r] = _phi_nonconstant_columns(psi)
    rows = []
    failures = []
    for n in CAPS["layout_n"]:
        units = [m for m in range(1, n) if _gcd(m, n) == 1]
        for m in units:
            u = C.signed_rep(pow(m, -1, n), n)
            for r in rules:
                cell0 = C.conjugated_cell0_table(offs, r, n, m)
                dep = C.conjugated_dep_offsets(offs, r, n, m)
                radius = max((C.circ_dist(e, n) for e in dep), default=0)
                loffs, ltab = C.induced_local_rule(cell0, dep, n)
                lq = C.q_min(loffs, ltab)
                perm = C.permutive_offsets(loffs, ltab)
                d = abs(u)
                if u > 0:
                    expected = 4 ** u
                    left_case = True
                else:
                    expected = (4 ** (-u)) if psi_type[r] == 2 else (3 ** (-u))
                    left_case = psi_type[r] == 2
                ok = (
                    radius == d
                    and list(loffs) == sorted({u, 0, -u})
                    and (-u) in perm
                    and C.left_permutive(loffs, ltab) == left_case
                    and lq["q_min"] == expected
                    and radius == C.circ_dist(pow(m, -1, n), n)
                )
                if not ok:
                    failures.append(
                        {
                            "n": n,
                            "m": m,
                            "u": u,
                            "rule": r,
                            "radius": radius,
                            "q": lq["q_min"],
                            "expected": expected,
                        }
                    )
                rows.append(
                    {
                        "n": n,
                        "m": m,
                        "m_inv": pow(m, -1, n),
                        "u": u,
                        "rule": r,
                        "psi_nonconstant_columns": psi_type[r],
                        "radius": radius,
                        "induced_offsets": list(loffs),
                        "permutive_offsets": list(perm),
                        "left_permutive": C.left_permutive(loffs, ltab),
                        "q_min": lq["q_min"],
                        "expected": expected,
                    }
                )
    orbit = {}
    for row in rows:
        key = "n=%d|rule=%d" % (row["n"], row["rule"])
        orbit.setdefault(key, {})[str(row["m"])] = row["q_min"]
    return {
        "rows": len(rows),
        "failures": failures,
        "all_ok": not failures,
        "rules": rules,
        "psi_nonconstant_columns": {str(k): v for k, v in sorted(psi_type.items())},
        "sample_rows": [row for row in rows if row["n"] == 5 and row["rule"] == 30],
        "orbit_q_min": {k: orbit[k] for k in sorted(orbit)},
        "claim_checked": (
            "for the 10 left-permutive full-dependency ECA rules on rings n=5,7 and every unit m in U_n: "
            "rho(Phi_m) = circ(m^{-1}) = |signed(m^{-1})|; the induced local rule has dependency offsets "
            "{-u,0,u} with u = signed(m^{-1}) and is permutive in -u; if u>0 it is left-permutive with "
            "exact q_min = 4^u, if u<0 it is right-permutive-only with exact q_min = 3^{|u|} for the eight "
            "non-affine rules and 4^{|u|} (permutive in all three offsets) for the affine rules 105,150; "
            "the orbit minimum of q_min is attained at m=1 or m=n-1 and the orbit maximum at the unit "
            "with the largest |signed(m^{-1})|"
        ),
    }


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return a


# ---------------------------------------------------------------------------
# Obstruction / open register and non-claims
# ---------------------------------------------------------------------------


def obstruction_register():
    return {
        "entries": [
            {
                "id": "O1",
                "kind": "proved scope / non-identification",
                "statement": (
                    "No function of the complete labeled boundary spectrum B(T) decides the streaming state "
                    "count q_min or the dependency radius dep of a rule: the matched complete-spectrum pair "
                    "T_{P_n}, T_{Q_n} has q_min=4 versus 2^{2 floor((n-1)/2)} (R18CM3-04 as committed text). "
                    "The initial-set/sweep costs in this lane are rule-intrinsic and are never identified with B(T)."
                ),
            },
            {
                "id": "O2",
                "kind": "proved exact law with strict-violation scope",
                "statement": (
                    "Composition of two left-permutive rules is left-permutive with exactly additive dependency "
                    "endpoints, so q_min(f o g) = 2^{max(0,b_f+b_g)-a_f-a_g}; multiplicativity q_min(f)q_min(g) "
                    "holds iff max(0,b_f+b_g) = max(0,b_f)+max(0,b_g). Strict defect occurs only when b_f and b_g "
                    "have opposite signs with b_f+b_g < 0; the defect exponent is then max(0,b_f)+max(0,b_g)."
                ),
            },
            {
                "id": "O3",
                "kind": "proved theorem with boundary counterexample",
                "statement": (
                    "For |D|=2 and max D >= 0 the window bound q_min = 2^{max(0,b)-a} holds for every rule; for "
                    "max D < 0 it fails (AND on offsets {-2,-1} has q_min=3 < 4), so no all-offset two-variable "
                    "theorem exists."
                ),
            },
            {
                "id": "O4",
                "kind": "exhaustive finite classification (bounded class)",
                "statement": (
                    "All 65536 local rules on the four-cell window (-1,0,1,2) are classified exactly by q_min "
                    "and dependency set (see window4_classification_certificate); the class is closed under "
                    "nothing beyond itself and is not promoted to wider windows or larger alphabets."
                ),
            },
            {
                "id": "O5",
                "kind": "proved orientation asymmetry and layout scope",
                "statement": (
                    "Causal orientation changes streaming memory exponentially even at fixed dependency offsets: "
                    "the left-permutive dilation y_i = x_{i-u} XOR phi(x_i,x_{i+u}) has q_min = 4^u, while the "
                    "right-permutive-only dilation y_i = x_{i+u} XOR phi(x_{i-u},x_i) has q_min = 3^u (= (f0+f1)^u) "
                    "for the eight phi with exactly one non-constant column and 4^u for phi = XOR/XNOR. Unit "
                    "relabelling (layout) therefore inflates the dependency radius to circ(m) and moves q_min along "
                    "the 3^u/4^u ladder according to the sign of signed(m^{-1}); the orbit minimum is attained at "
                    "m=1 or m=n-1. This yields no layout-invariant memory separation and is the opposite motion to "
                    "the linear inverse-pair layout minimisation of committed R18CM3-04."
                ),
            },
            {
                "id": "O6",
                "kind": "open gap",
                "statement": (
                    "No general closed form for q_min of non-left-permutive nonlinear rules beyond the exhaustive "
                    "radius-one and four-cell-window classes; no all-n matched-spectrum nonlinear pair with a "
                    "proved cost separation; no b>=3 exhaustive partitioned classification; no check of whether "
                    "left-permutivity is preserved under composition with non-left-permutive factors."
                ),
            },
        ],
        "open_questions": [
            "Is there a structural characterization of q_min(f) = 2^W beyond permutivity in the minimal dependency offset (sufficient but not necessary)?",
            "Closed form for q_min of rules with |D| = 3 and max D < 0, where the two-offset argument breaks?",
            "Does exact multiplicativity q_min(f^m) = q_min(f)^m hold beyond the left-permutive class (e.g. for right-permutive-only rules with q_min=3)?",
            "All-n matched-spectrum nonlinear pairs with a proved causal cost separation (currently only the n=4,k<=4 witness of committed R18CM3-09 as text).",
            "Exact partitioned periodic streaming classification for b>=3 over all 2^b! bijections (not attempted here; caps allow neither exhaustive enumeration nor verification of state counts at scale in-lane).",
            "Whether the finite-window surjectivity lemma extends to higher-dimensional or Cayley-graph neighbourhoods.",
        ],
        "non_claims": [
            "No quantum, special-relativistic, physical, biological, agency or completed-theory claim.",
            "No static B(T)-to-causal-complexity identification; every cost statement is rule-intrinsic with an explicit bridge.",
            "No matrix-multiplication / omega>2 claim.",
            "No promotion of a bounded exact scan to an all-n theorem; the all-n statements (R18CNL3-02, R18CNL3-03, R18CNL3-05 corollary) are proved analytically.",
            "No priority/novelty claim beyond 'not found in the consulted sources'.",
        ],
    }


THEOREMS = [
    {"id": "R18CNL3-01", "status": "proved", "title": "Declared exact models, fields, conventions and caps"},
    {"id": "R18CNL3-02", "status": "proved", "title": "Left-permutive composition law and exact repeated-execution memory multiplicativity (all radii)"},
    {"id": "R18CNL3-03", "status": "proved", "title": "Exact two-offset streaming memory theorem (max D >= 0) and the max D < 0 counterexample"},
    {"id": "R18CNL3-04", "status": "proved", "title": "One-sided-permutive dilation theorem (all u): 4^u versus 3^u causal-orientation asymmetry, plus exact ring-conjugation layout certificate"},
    {"id": "R18CNL3-05", "status": "proved", "title": "Exhaustive exact classification of all 65536 four-cell-window local rules (bounded finite class)"},
    {"id": "R18CNL3-06", "status": "independently reproduced", "title": "Independent reproduction of committed ECA streaming-state and delay facts plus explicit strict composition-defect witnesses"},
    {"id": "R18CNL3-07", "status": "proved", "title": "Obstruction register, honest negatives, scope limits and open questions"},
    {"id": "R18CNL3-08", "status": "independently reproduced", "title": "Deterministic exact certificate ledger and reproducibility"},
]


# ---------------------------------------------------------------------------
# Determinism / no-float helpers
# ---------------------------------------------------------------------------


def walk_no_float(obj, path="root", bad=None):
    if bad is None:
        bad = []
    if isinstance(obj, bool):
        return bad
    if isinstance(obj, float):
        bad.append(path)
        return bad
    if isinstance(obj, dict):
        for k, v in obj.items():
            walk_no_float(v, path + "." + str(k), bad)
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            walk_no_float(v, path + "[" + str(i) + "]", bad)
    return bad


def build():
    results = {}
    checks = {}

    conventions = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "exact_arithmetic": [
            "Python integers",
            "GF(2) truth tables as integer bit masks",
            "exact Myhill-Nerode partition refinement of the de Bruijn Mealy machine",
            "exact finite local composition of truth tables",
            "exact ring lifts and exact finite conjugation by sigma_m",
            "exact integer Gram matrices with integer characteristic polynomials (Faddeev-LeVerrier)",
        ],
        "fields": {"rules": "GF(2) (Boolean local truth tables)", "spectra": "Q/Z (integer Gram matrices)"},
        "forbidden": ["floating point", "randomness", "wall clock", "third-party libraries", "sibling-lane import"],
        "models": {
            "L": "local rule f on the bi-infinite binary stream, finite integer offset window, reduced dependency set D(f), interval [a,b]=[min D, max D]",
            "T": "causal deterministic streaming transducer (Q, delta, g) with declared delay d >= max(0,b); q_f(d) = exact Myhill-Nerode class count of L=d-a past windows; q_min(f) = min over d",
            "R": "ring lift to Z_n, dependency offsets of output cell 0, dependency radius rho = max circular distance, conjugation Phi_m = sigma_m o Phi o sigma_m^{-1} for units m in U_n",
            "B": "complete labeled boundary spectrum of the 2n-leg graph tensor on canonical complement-pair leg cuts (inherited convention, used only for scope statements here)",
        },
        "conventions_detail": {
            "eca_offsets": list(C.ECA_OFFSETS),
            "eca_bit_order": "bit j of the window index is the stream bit at offsets[j]; for ECA offsets (1,0,-1) the index is h + 2c + 4l = standard Wolfram code",
            "window4_offsets": list(C.W4_OFFSETS),
            "window4_bit_order": "index = x_{i-1} + 2 x_i + 4 x_{i+1} + 8 x_{i+2}",
            "q_min": "exact minimum number of states of a causal deterministic streaming transducer realizing the local rule, attained at the minimal causal delay d0=max(0,b) (committed R18CM3-02 read as text)",
            "window_bound": "2^{W} with W = max(0,b) - a (sliding-window upper bound)",
            "left_permutive": "permutive in the minimal dependency offset a = min D(f)",
        },
        "caps": CAPS,
        "search_response_ids": SEARCH_IDS,
        "fetch_response_ids": FETCH_IDS,
    }

    results["conventions"] = conventions
    results["sources"] = sources()
    results["provenance_sha256"] = provenance_sha256()

    # --- R18CNL3-06 / reproduction -----------------------------------------
    eca = eca_certificate()
    results["eca_window_certificate"] = eca

    # --- R18CNL3-02 --------------------------------------------------------
    comp = composition_certificate()
    results["composition_certificate"] = comp

    tri = triangular_certificate()
    results["triangular_power_certificate"] = tri

    # --- R18CNL3-03 --------------------------------------------------------
    two = two_offset_certificate()
    results["two_offset_certificate"] = two

    # --- R18CNL3-04 --------------------------------------------------------
    w4 = window4_certificate()
    results["window4_classification_certificate"] = w4

    # --- R18CNL3-04 --------------------------------------------------------
    dil = dilated_one_sided_certificate()
    results["dilated_one_sided_certificate"] = dil
    lay = layout_certificate()
    results["layout_conjugation_certificate"] = lay

    # --- R18CNL3-07 --------------------------------------------------------
    reg = obstruction_register()
    results["obstruction_register"] = reg
    results["theorem_index"] = [t["id"] for t in THEOREMS]
    results["theorems"] = THEOREMS

    # --- checks ------------------------------------------------------------
    srcs = results["sources"]
    quote_hashes_ok = all(
        all(len(q["sha256_normalized"]) == 64 for q in s["quotes"]) for s in srcs
    )
    checks["C01"] = {
        "declarations_conventions_caps_sources": (
            quote_hashes_ok
            and len(srcs) >= 3
            and conventions["prefix"] == "R18CNL3-"
            and len(conventions["caps"]) >= 8
        )
    }
    checks["C02"] = {"eca_reproduction_cross_check": eca_certificate_ok(eca)}
    checks["C03"] = {
        "left_permutive_composition_law": comp["all_ok"]
        and comp["rows"] == CAPS["composition_eca_ordered_pairs"]
        and comp["strict_witness_non_eca"]["q_composed"]
        == comp["strict_witness_non_eca"]["product"] // (1 << comp["strict_witness_non_eca"]["defect_exponent"])
        and comp["strict_witness_non_eca"]["left_permutive_composed"]
    }
    checks["C04"] = {"triangular_power_multiplicativity": tri["all_ok"] and tri["rows"] > 0}
    checks["C05"] = {
        "two_offset_theorem_and_counterexample": (
            two["b_nonneg_all_ok"]
            and two["b_nonneg_rows"] > 0
            and two["counterexample_and_neg2_neg1"]["q_min"] == 3
            and two["counterexample_and_neg2_neg1"]["window_bound"] == 4
            and two["counterexample_and_neg2_neg1"]["mn_verify"]["all_distinguished"]
        )
    }
    checks["C06"] = {
        "window4_exhaustive_classification": (
            w4["rules_total"] == CAPS["window4_rules"]
            and sum(w4["q_min_distribution"].values()) == CAPS["window4_rules"]
            and w4["permutivity_in_min_offset_sufficiency"]["violation_count"] == 0
            and w4["delay_check"]["monotonicity_violations"] == 0
        )
    }
    checks["C07"] = {
        "dilation_theorem_and_layout": (
            dil["all_ok"]
            and dil["rows"] > 0
            and all(s["ok"] for s in dil["spot_rows"])
            and lay["all_ok"]
            and lay["rows"] > 0
        )
    }
    checks["C08"] = {
        "obstruction_register_complete": (
            len(reg["entries"]) == 6
            and len(reg["open_questions"]) == 6
            and len(reg["non_claims"]) == 5
        )
    }
    checks["C09"] = {
        "theorem_index": len(THEOREMS) == 8
        and [t["id"] for t in THEOREMS] == ["R18CNL3-%02d" % i for i in range(1, 9)]
    }
    blob = json.dumps(results, sort_keys=True)
    round_trip = json.loads(blob)
    checks["C10"] = {
        "no_float_and_canonical_round_trip": (
            walk_no_float(results) == []
            and walk_no_float(round_trip) == []
            and json.dumps(round_trip, sort_keys=True) == blob
        )
    }
    results["checks"] = checks
    results["summary"] = {
        "check_count": len(checks),
        "checks_passed": sum(1 for v in checks.values() if all(v.values())),
        "all_checks_passed": all(all(v.values()) for v in checks.values()),
    }
    return results
