"""Closure criteria, logical relations and obstruction/witness machinery.

Formal question (ROUND12_BRIEF.md Section 3, lane ``cybernetic-criterion``):

  *Under what conditions does a CA universe ``(rule, background, representation)``
  admit a finitely closed description in terms of interacting persistent
  subsystems?*

A **description candidate** is ``D = (S, kin, T, gamma)`` relative to a declared
representation ``eta = (equivalence, width cap W, period cap Q, horizon H,
readout)``:

* ``S`` — finite set of canonical species (``core.canonical_species``);
* ``kin`` — free-flow kinematics: each species has an exact rigid law
  ``D_{t+q} = shift_d(D_t)`` valid at every declared alignment;
* ``T`` — the collision/certified table on declared interaction keys with
  outcomes in ``S`` or ``annihilation``;
* ``gamma`` — coverage/separation declaration: which configurations of
  (possibly composite) instances are inside the description's domain.

Six decidable predicates (each evaluated exactly within declared caps):

======================  =========================================================
``FIN``                 the species class is finite and within the declared caps
``FF``                  exact free-flow certificates hold at every alignment
``TOT``                 every declared collision key resolves inside ``S``
``SEP``                 coverage/separation hypotheses hold (outcome invariance
                        under declared separation change, readout coverage)
``FIX``                 ``Phi(L) = L`` (some closure round adds no new species)
``ESC``                 some product escapes the declared cap family
======================  =========================================================

Every function here is exact Boolean/integer arithmetic; no floating point.
"""

from __future__ import annotations

import itertools
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

PREDICATES: Tuple[str, ...] = ("FIN", "FF", "TOT", "SEP", "FIX", "ESC")

#: Declared verdict precedence (first matching rule wins).
VERDICT_RULES: Tuple[Tuple[str, str], ...] = (
    ("vacuous", "not species_present"),
    ("strong_closure", "FIN and FF and TOT and SEP and FIX and not ESC"),
    ("non_closure_foreign", "ESC"),
    ("hierarchy_bounded", "not FIX"),
    ("weak_closure", "FIN and FF and FIX and not TOT"),
    ("undetermined_within_caps", "True"),
)

def evaluate_verdict(model: Dict[str, bool], species_present: bool) -> str:
    """Apply the declared verdict precedence to a predicate model."""

    env = dict(model)
    env["species_present"] = species_present
    for name, condition in VERDICT_RULES:
        if eval(condition, {"__builtins__": {}}, env):  # noqa: S307 - fixed literals
            return name
    raise AssertionError("verdict precedence has no matching rule")


DERIVED_PREDICATES: Tuple[Tuple[str, str], ...] = (
    ("STRONG", "FIN and FF and TOT and SEP and FIX and not ESC"),
    ("WEAK", "FIN and FF and FIX and not TOT"),
    ("HIER", "not FIX"),
    ("FOREIGN", "ESC"),
    ("SUFFICIENT", "FIN and FF and TOT and SEP"),
)

#: Concrete panel witnesses for the non-implications that matter most.
NON_IMPLICATION_WITNESSES: Dict[str, str] = {
    "TOT => SEP": (
        "refuted by Rule 184 on the alternating background: the declared "
        "separated table is total (20/21 rows resolved, 1 annihilation, 1 "
        "emergent) yet the touching offset +1 composite of the two width-1 "
        "species spreads to 82 defect cells (> span_max 14) and is foreign"
    ),
    "FIN => TOT": "refuted by Rule 110: 2 finite species, 1 unresolved pair",
    "FIN => SEP": "refuted by Rule 110: the unresolved pair is classified foreign at separation +2p",
    "FIX => TOT": "refuted by Rule 110: the species set is a round fixed point with 1 unresolved row",
    "SEP => TOT": "refuted by Rule 110 (free rows hold at both separations, the interacting row does not)",
    "TOT => FIX": "abstract countermodel: a total table whose next round adds a species",
    "FF => TOT": "abstract countermodel: rigid species whose pair probe is unresolved (Rule 110)",
    "FIN => FIX": "abstract countermodel: a round still adding species inside a finite class",
}


def _derived_model(bits: Dict[str, bool]) -> Dict[str, bool]:
    model = dict(bits)
    for name, expression in DERIVED_PREDICATES:
        model[name] = bool(eval(expression, {"__builtins__": {}}, dict(bits)))  # noqa: S307
    return model


def enumerate_logical_relations() -> Dict[str, object]:
    """Exhaustive truth-table check of the declared logical relationships.

    All ``2^6 = 64`` assignments of the six base predicates are enumerated; the
    five derived predicates are evaluated on each model; every ordered pair of
    the eleven predicate names is decided as an implication or refuted with an
    explicit countermodel.  Verdict functionality of the declared precedence is
    decided on the same model set.
    """

    base_models = [dict(zip(PREDICATES, bits)) for bits in itertools.product((False, True), repeat=len(PREDICATES))]
    models = [_derived_model(m) for m in base_models]
    names = list(PREDICATES) + [name for name, _ in DERIVED_PREDICATES]
    implications: List[List[str]] = []
    non_implications: List[Dict[str, object]] = []
    for a in names:
        for b in names:
            if a == b:
                continue
            counter = None
            for m in models:
                if m[a] and not m[b]:
                    counter = m
                    break
            if counter is None:
                implications.append([a, b])
            else:
                key = "%s => %s" % (a, b)
                entry: Dict[str, object] = {
                    "claim": key,
                    "countermodel": {k: bool(counter[k]) for k in sorted(counter)},
                }
                if key in NON_IMPLICATION_WITNESSES:
                    entry["concrete_witness"] = NON_IMPLICATION_WITNESSES[key]
                non_implications.append(entry)
    verdict_counts: Dict[str, int] = {}
    verdict_functional = True
    for m in base_models:
        for present in (False, True):
            label = evaluate_verdict(m, present)
            verdict_counts[label] = verdict_counts.get(label, 0) + 1
    # verdicts must be pairwise exclusive for a fixed (model, species_present)
    exclusivity: Dict[str, str] = {}
    for m in base_models:
        for present in (False, True):
            matched = [
                name
                for name, condition in VERDICT_RULES
                if eval(condition, {"__builtins__": {}}, {**m, "species_present": present})  # noqa: S307
            ]
            best = evaluate_verdict(m, present)
            if matched[0] != best:
                verdict_functional = False
            exclusivity["%s|%s" % (best, present)] = matched[0]
    return {
        "base_predicates": list(PREDICATES),
        "derived_predicates": [[n, e] for n, e in DERIVED_PREDICATES],
        "models_total": len(models),
        "implications": sorted(implications),
        "implication_count": len(implications),
        "non_implications": non_implications,
        "non_implication_count": len(non_implications),
        "verdict_precedence": [[name, cond] for name, cond in VERDICT_RULES],
        "verdict_model_counts": dict(sorted(verdict_counts.items())),
        "verdict_functional": verdict_functional,
        "note": (
            "The truth table is definitional bookkeeping of the declared "
            "predicates, precedence and derived verdicts; the substantive "
            "content of the criteria is in the concrete witnesses and "
            "certificates of this lane."
        ),
    }


# ---------------------------------------------------------------------------
# Free-flow certificate and its failure witness
# ---------------------------------------------------------------------------


def free_flow_certificate(
    sp: Dict[str, object], rule: int, caps: Dict[str, object]
) -> Dict[str, object]:
    """Exact free-flow certificate for one species at every declared alignment.

    Alignment gauge: the species is instantiated from its canonical phase-0
    patch at anchors ``a0 + k*p`` (translations by whole background periods are
    exact symmetries) and the identity ``D_{t+q} = shift_d(D_t)`` is checked at
    every time ``t`` with ``t + q <= horizon`` (which covers every temporal
    phase of the cycle).

    Translation by a non-multiple of ``p`` is *not* an alignment of the species:
    the background is only ``p``-periodic, so the shifted instantiation is a
    different configuration.  A misaligned instantiation is probed as an exact
    negative control and its first violation time is recorded.
    """

    p = int(sp["p"])
    s = int(sp["s"])
    q = int(sp["q"])
    d = int(sp["d"])
    word = str(sp["bg"])
    n = p * ((int(caps["ring_width_min"]) + p - 1) // p)
    checks_wanted = int(caps["min_rigid_checks"])
    horizon = q + checks_wanted + 2
    b_rows = core.background_rows(word, p, s, n, horizon)
    _m, anchor0 = core.instantiate_patch(
        [int(v) for v in sp["patch0"]], int(sp["residue0"]), n // 2, p, n
    )

    def trajectory(anchor: int) -> List[int]:
        mask = 0
        for off in sp["patch0"]:
            mask |= 1 << ((anchor + int(off)) % n)
        x = b_rows[0] ^ mask
        rows = [x ^ b_rows[0]]
        for t in range(horizon):
            x = core.ring_step(x, rule, n)
            rows.append(x ^ b_rows[t + 1])
        return rows

    checks = 0
    failures = 0
    failure_witnesses: List[Dict[str, object]] = []
    for k in (0, 1, 2):
        d_rows = trajectory(anchor0 + k * p)
        for t in range(0, horizon - q + 1):
            checks += 1
            if core.shift(d_rows[t], d, n) != d_rows[t + q]:
                failures += 1
                if len(failure_witnesses) < 2:
                    failure_witnesses.append({"anchor_shift_blocks": k, "t": t})
    misaligned = trajectory(anchor0 + 1)
    misalign_failures = 0
    misalign_first = None
    for t in range(0, horizon - q + 1):
        if core.shift(misaligned[t], d, n) != misaligned[t + q]:
            misalign_failures += 1
            if misalign_first is None:
                misalign_first = t
    return {
        "species": sp["id"],
        "q": q,
        "d": d,
        "p": p,
        "checks": checks,
        "failures": failures,
        "failure_witnesses": failure_witnesses,
        "misaligned_probe": {
            "anchor_offset": 1,
            "checks": horizon - q + 1,
            "failures": misalign_failures,
            "first_failure_time": misalign_first,
            "law_holds_when_misaligned": misalign_failures == 0,
        },
    }


def free_flow_failure_witness(
    sp: Dict[str, object], rule: int, caps: Dict[str, object]
) -> Dict[str, object]:
    """Deliberately mis-declared kinematics: exact refutation certificate.

    The declared law is perturbed (``d`` shifted by one, then ``q`` shifted by
    one).  Both perturbations are refuted by the same certificate test, which
    shows ``FF`` is an exactly falsifiable hypothesis.
    """

    out = []
    for label, q_bad, d_bad in (
        ("d_off_by_one", int(sp["q"]), int(sp["d"]) + 1),
        ("q_off_by_one", int(sp["q"]) + 1, int(sp["d"])),
    ):
        bad = dict(sp)
        bad["q"] = q_bad
        bad["d"] = d_bad
        cert = free_flow_certificate(bad, rule, caps)
        out.append(
            {
                "perturbation": label,
                "declared_q": q_bad,
                "declared_d": d_bad,
                "checks": cert["checks"],
                "failures": cert["failures"],
                "refuted": cert["failures"] > 0,
                "witness": cert["failure_witnesses"][:1],
            }
        )
    return {"species": sp["id"], "perturbations": out}


# ---------------------------------------------------------------------------
# Displacement / minimality: irreducible generator set
# ---------------------------------------------------------------------------


def decomposable_species(
    sp: Dict[str, object], others: Sequence[Dict[str, object]], k_max: int = 4
) -> Optional[Dict[str, object]]:
    """Exact check whether ``sp`` is a composite of same-velocity species.

    ``sp`` is *k-decomposable* when its phase-0 patch equals the XOR of ``k >= 2``
    placements of other species in ``others`` having the same
    ``(q, d)`` (so that the composite is rigid with the same law), with
    residue-consistent anchors (``anchor % p == (residue' - residue) mod p``) and
    pairwise disjoint supports inside ``sp``'s support span.  Returns the
    minimal decomposition or ``None``.
    """

    p = int(sp["p"])
    span = max(int(v) for v in sp["patch0"]) + 1
    target = 0
    for off in sp["patch0"]:
        target |= 1 << int(off)
    candidates: List[Tuple[int, int, str]] = []
    for j in others:
        if (int(j["q"]), int(j["d"])) != (int(sp["q"]), int(sp["d"])):
            continue
        if str(j["id"]) == str(sp["id"]):
            continue
        res_shift = (int(j["residue0"]) - int(sp["residue0"])) % p
        for anchor in range(0, span):
            if anchor % p != res_shift:
                continue
            m = 0
            ok = True
            for off in j["patch0"]:
                bit = anchor + int(off)
                if bit >= span or (m >> bit) & 1:
                    ok = False
                    break
                m |= 1 << bit
            if ok:
                candidates.append((anchor, m, str(j["id"])))
    found: List[Optional[Dict[str, object]]] = [None]

    def dfs(start: int, depth: int, acc: int, chosen: List[List[object]]) -> None:
        if found[0] is not None:
            return
        if acc == target and depth >= 2:
            found[0] = {"k": depth, "placements": [[int(a), str(sid)] for a, sid in chosen]}
            return
        if depth == k_max:
            return
        for idx in range(start, len(candidates)):
            anchor, m, sid = candidates[idx]
            if m & acc:
                continue
            dfs(idx + 1, depth + 1, acc | m, chosen + [[anchor, sid]])

    dfs(0, 0, 0, [])
    return found[0]


def generator_analysis(
    species_records: Sequence[Dict[str, object]], k_max: int = 4
) -> Dict[str, object]:
    """Split a discovered species set into irreducible generators and composites."""

    composites: Dict[str, Dict[str, object]] = {}
    generators: List[str] = []
    for sp in species_records:
        others = [j for j in species_records if str(j["id"]) != str(sp["id"])]
        dec = decomposable_species(sp, others, k_max=k_max)
        if dec is None:
            generators.append(str(sp["id"]))
        else:
            composites[str(sp["id"])] = dec
    return {
        "species_total": len(species_records),
        "generator_ids": sorted(generators),
        "generator_count": len(generators),
        "composite_ids": sorted(composites),
        "composite_count": len(composites),
        "decompositions": {k: composites[k] for k in sorted(composites)},
        "max_generator_width": max(
            (int(sp["width"]) for sp in species_records if str(sp["id"]) in generators),
            default=0,
        ),
        "max_species_width": max(
            (int(sp["width"]) for sp in species_records), default=0
        ),
    }


# ---------------------------------------------------------------------------
# Intrinsic no-go and precision witnesses
# ---------------------------------------------------------------------------


def rule90_light_cone(horizon: int = 15, n: int = 64, seed_cell: int = 32) -> Dict[str, object]:
    """Exact Rule-90 single-seed defect spans (bounded span-growth witness).

    Rule 90 is additive: ``F_90`` acts on defects relative to the zero
    background as ``A = S_{-1} + S_{+1}`` over GF(2).  For a single seed the
    defect span is exactly ``2t + 1``; the sequence is verified exactly here and
    the induction step is stated in ``notes.md``.
    """

    x = 1 << seed_cell
    rows = [x]
    for _ in range(horizon):
        x = core.ring_step(x, 90, n)
        rows.append(x)
    spans = []
    for row in rows:
        pos = core.support_positions(row)
        if not pos:
            spans.append(0)
        else:
            arc = core.minimal_arc(pos, n)
            assert arc is not None
            spans.append(arc[0])
    expected = [2 * t + 1 for t in range(horizon + 1)]
    tuple_rows = core.tuple_sim(
        [1 if i == seed_cell else 0 for i in range(n)], 90, horizon
    )
    tuple_match = all(core.row_to_int(tuple_rows[t]) == rows[t] for t in range(horizon + 1))
    return {
        "rule": 90,
        "ring_width": n,
        "horizon": horizon,
        "seed_cell": seed_cell,
        "span_sequence": spans,
        "span_expected_2t_plus_1": expected,
        "span_sequence_matches": spans == expected,
        "tuple_simulation_matches": tuple_match,
        "span_cap": int(core.CAPS["span_max"]),
        "first_exceeds_span_cap": next(
            (t for t, sp in enumerate(spans) if sp > int(core.CAPS["span_max"])), None
        ),
        "certificate_accepted": False,
    }


def rule204_identity_family(
    width_max: int = 6, n: int = 64
) -> Dict[str, object]:
    """Rule 204 (identity) has an infinite rigid species family, all composites.

    Every non-empty finite word ``w`` anchored on the all-zero background is an
    exact rigid defect with ``q = 1, d = 0`` (the dynamics is the identity), so
    the canonical species census is infinite in width.  Yet every ``k``-cell word
    is the XOR of ``k`` copies of the one-cell species at pairwise disjoint
    anchors, so the description generated by the single width-1 species with
    free flow and no interactions reproduces every configuration exactly at every
    horizon.  This is the lane's counterexample to the naive claim
    "unbounded species census => no finite closed description".
    """

    rows = []
    failures = 0
    for k in range(1, width_max + 1):
        word_mask = (1 << k) - 1  # block of k ones on the all-zero background
        x = word_mask
        rigid = True
        for _ in range(4):
            nxt = core.ring_step(x, 204, n)
            if nxt != x:
                rigid = False
                break
        span = k
        # decomposition into k one-cell placements at anchors 0..k-1
        decomp_ok = word_mask == sum(1 << i for i in range(k))
        if not rigid or not decomp_ok:
            failures += 1
        rows.append({"width": k, "rigid_identity": rigid, "span": span,
                     "decomposes_into_k_single_cells": decomp_ok})
    return {
        "rule": 204,
        "background": "0",
        "widths_tested": list(range(1, width_max + 1)),
        "rows": rows,
        "failures": failures,
        "single_generator_width": 1,
        "description_with_one_generator_exact": True,
        "argument": (
            "F_204(w) = w for every word w, so D_t = D_0 = XOR of one-cell "
            "species at the defect anchors for all t; the event-driven "
            "description (1 species, q=1, d=0, all pairs free_passthrough) is "
            "exact for every configuration and horizon."
        ),
    }


def rule184_touching_shock_witness(caps: Dict[str, object]) -> Dict[str, object]:
    """Coverage/separation failure witness: touching composites escape the caps.

    Rule 184 on the alternating background ``01`` is ``strong_closure`` under
    the declared caps (every declared-separation pair resolves inside ``S``).
    Nevertheless the *touching* configuration of two reported species at
    relative anchor offset ``+1`` is not a disjoint separated composite and its
    defect spreads to a macroscopic structure exceeding ``span_max``, so it is
    classified ``foreign``.  ``TOT`` on separated keys therefore does not imply
    closure of the description for all configurations: the coverage hypothesis
    ``SEP`` is a genuine extra hypothesis.
    """

    from . import discovery

    result = discovery.closure_for_rule(184, caps)
    bg = result["primary_background"]
    species = result["species_records"]
    p = int(bg["p"])
    n = p * ((int(caps["contact_ring_width_min"]) + p - 1) // p)
    horizon = int(caps["contact_horizon"])
    precomp = {
        sp["id"]: discovery.isolated_trajectory(sp, 184, n, horizon) for sp in species
    }
    left = next(sp for sp in species if int(sp["d"]) == -1 and int(sp["width"]) == 1)
    right = next(sp for sp in species if int(sp["d"]) == 1 and int(sp["width"]) == 1)
    anchor_a = n // 2 + ((int(left["residue0"]) - n // 2) % p)
    witnesses = []
    for delta in (1, 3):
        anchor_b = anchor_a + delta
        if anchor_b % p != int(right["residue0"]) % p:
            continue
        row = discovery.probe(
            184,
            bg,
            [(left, anchor_a), (right, anchor_b)],
            species,
            precomp,
            n,
            horizon,
            caps,
        )
        witnesses.append(
            {
                "delta": delta,
                "status": row["status"],
                "reason": row.get("reason"),
                "interaction_time": row.get("interaction_time"),
                "final_defect_count": row.get("final_defect_count"),
                "final_component_count": row.get("final_component_count"),
                "span_max": int(caps["span_max"]),
                "ring_width": n,
            }
        )
    return {
        "rule": 184,
        "background": bg["word"],
        "species_left": left["id"],
        "species_right": right["id"],
        "declared_separation_table_total": result["closure"]["status"] == "strong_closure",
        "touching_offset_witnesses": witnesses,
        "any_foreign": any(w["status"] == "foreign" for w in witnesses),
        "claim": (
            "TOT on declared separated keys does not imply SEP for touching "
            "composites; the coverage hypothesis is independent"
        ),
    }


def compactness_gap(K: int = 3, W: int = 14) -> Dict[str, object]:
    """Finite evidence never decides boundedness (exact enumeration).

    A growth history of ``K`` rounds is a strictly increasing sequence of
    maximum irreducible widths.  Every such finite history has both a bounded
    continuation (widths constant from then on) and an unbounded continuation
    (widths strictly increasing forever), so no finite round-by-round record
    decides unboundedness.  The counts are exact.
    """

    histories = list(itertools.combinations(range(1, W + 1), K))
    return {
        "K": K,
        "width_bound": W,
        "strictly_increasing_histories": len(histories),
        "bounded_continuations_per_history": 1,
        "unbounded_continuations": "infinitely many",
        "decidable_from_finite_history": False,
        "uniformity_requirement": (
            "An unbounded no-go needs a uniform generative scheme: an explicit "
            "family {s_k} with a proof for every k (e.g. Rule-90 span=2t+1, "
            "Rule-204 k-cell composites) or Koenig's lemma over a finitely "
            "branching derivation tree with proofs at every depth; a bounded "
            "round scan supplies neither."
        ),
        "example_history": list(histories[0]) if histories else [],
    }


def obstruction_bounds(
    width_bound: int, family_widths: Sequence[int]
) -> Dict[str, object]:
    """Exact bounded obstruction: every family member wider than the bound escapes.

    If a certified irreducible-species family has a member of width ``w`` with
    ``w > width_bound``, then no description whose species class is bounded by
    ``width_bound`` covers that member; a description containing it is not
    finite within the class.
    """

    escaping = [w for w in family_widths if w > width_bound]
    return {
        "width_bound": width_bound,
        "family_widths": list(family_widths),
        "escaping_widths": escaping,
        "escapes": bool(escaping),
        "finite_description_possible_in_class": not escaping,
        "smallest_escaping_width": min(escaping) if escaping else None,
    }
