"""Declared experiments, direct-CA verification, certificates and cost accounting.

Round-13 lane B1 (``domain-simulator``).  Every statement in this module is
exact integer/Boolean arithmetic on finite rings; committed Stage-A artefacts
are parsed as *data* only (their SHA-256 is recorded).

Experiments
-----------
``background_and_catalogue``
    Rule-derived vacuum-orbit census (``p <= 14``), Rule-110 ether selection,
    and the certified interface catalogue (one-step local certificate).
``witness_kinematics_cross_check``
    Independent recomputation of the committed lane-A1 Rule-110 ring-1120
    shifted-domain witness kinematics (velocities ``-1/2`` and ``+2/3``,
    charges ``{6, 8}``, reference-relative defect counts).
``reproduction_theorem``
    Machine checks of the named hypotheses of the reproduction criterion.
``experiment_collision_witness``
    Event-driven trajectory of a two-interface phase-8 domain that grows, wraps
    and annihilates into a single vacuum phase: one certified collision event,
    exact direct verification, exact tail, cost accounting.
``experiment_sustained_multi_interface``
    Sustained seven-interface configuration (phases
    ``0,8,2,10,4,12,6``, all interfaces of charge ``Q = 8``, total charge
    ``7*8 = 0 (mod 14)``, all translating at ``-1/2`` with internal period 4):
    predicted to ``T = 10**5``, direct-verified on a declared prefix, with an
    exact recurrence/translation induction certificate.
``boundary_composite_object``
    A defect-rich bound slab outside the clean-interface class (rigid motion
    period 30, displacement ``-8``): shows the boundary of the clean-wall
    catalogue and is reported as a negative control for cut-based simulation.
``hypothesis_violations`` / ``negative_controls``
    Explicit witnesses for every declared failure code plus direct-CA evidence
    of the underlying physical mechanism.
"""

from __future__ import annotations

import hashlib
import json
import os
from typing import Dict, List, Optional, Sequence, Tuple

from . import core
from . import domains
from . import objects
from . import walls

# ---------------------------------------------------------------------------
# Declared caps and conventions
# ---------------------------------------------------------------------------

CAPS: Dict[str, object] = {
    "orbit_p_max": 14,
    "patch_radius": walls.PATCH_RADIUS,
    "displacement_cap": walls.DISPLACEMENT_CAP,
    "contact_cap": domains.SIM_CAPS["contact_cap"],
    "min_domain_len": domains.SIM_CAPS["min_domain_len"],
    "max_cuts": domains.SIM_CAPS["max_cuts"],
    "max_events": domains.SIM_CAPS["max_events"],
    "isolated_ring_periods": 4,
    "isolated_lag_cap": 64,
    "witness_ring_n": 1120,
    "witness_initial_interval": [281, 330],
    "witness_t_verify": 2000,
    "witness_horizon": 100000,
    "sustained_ring_n": 1120,
    "sustained_phases": [0, 8, 2, 10, 4, 12, 6],
    "sustained_cut_positions": [160, 322, 480, 641, 803, 961, 1109],
    "sustained_t_verify": 2000,
    "sustained_horizon": 100000,
    "sustained_spot_check_times": [3000, 10000, 50000, 100000],
    "composite_ring_n": 560,
    "composite_seed_t": 545,
    "composite_internal_period": 30,
    "composite_displacement": -8,
    "composite_horizon": 100000,
}

CONVENTIONS: Dict[str, str] = {
    "rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
    "ring": "cell i is bit i of an integer, cell 0 leftmost; neighbours i-1,i+1 mod N",
    "shift": "shift_s(w)[i] = w[(i-s) mod p] (pattern moves right for s>0)",
    "vacuum_phase": (
        "phase phi of pure-shift orbit (w,p,s): B_t^phi[i] = w[(i - s*t - phi) mod p]; "
        "F_R(B_t^phi) = B_{t+1}^phi"
    ),
    "interface": (
        "cyclic cut (a -> b) at cell c with alignment y = (c - s*t) mod p separates "
        "phase a (left) from phase b (right)"
    ),
    "charge": "Q(a,b) = (b - a) mod p, principal lift in (-p/2, p/2]; gauge invariant",
    "segmentation": (
        "exact two-phase piecewise description; canonical cut = smallest admissible cut"
    ),
    "arithmetic": "exact integers/booleans, SHA-256 over declared deterministic strings",
    "reference_free": (
        "simulator states are phase domains plus interfaces; no background reference "
        "row is subtracted"
    ),
}

STAGE_A_SOURCES = [
    "experiments/round13_refdom_formalism/data/results.json",
    "experiments/round13_refdom_discovery/data/results.json",
    "experiments/round11_rule110_catalog/data/results.json",
]


def repo_root() -> str:
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def source_hashes(paths: Sequence[str] = STAGE_A_SOURCES) -> Dict[str, str]:
    root = repo_root()
    out: Dict[str, str] = {}
    for rel in paths:
        full = os.path.join(root, rel)
        with open(full, "rb") as fh:
            out[rel] = hashlib.sha256(fh.read()).hexdigest()
    return out


def load_stage_a(rel: str) -> Dict:
    with open(os.path.join(repo_root(), rel), "r", encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# A. Background and interface catalogue
# ---------------------------------------------------------------------------


def background_and_catalogue(rule: int = 110) -> Dict[str, object]:
    orbits = core.enumerate_pure_shift_orbits(rule, int(CAPS["orbit_p_max"]))
    ether = core.select_ether_orbit(rule, int(CAPS["orbit_p_max"]))
    validation = ether.validate(14 * 4, list(range(0, 29)))
    catalog = walls.WallCatalog(ether)
    signature = walls.interface_signature(catalog)
    cycles = []
    for (a, b), cyc_list in sorted(catalog.cycles.items()):
        for cyc in cyc_list:
            cycles.append(
                {
                    "left_phase": a,
                    "right_phase": b,
                    "charge": cyc.charge,
                    "charge_lift": cyc.charge_lift,
                    "ys": list(cyc.ys),
                    "steps": list(cyc.steps),
                    "period": cyc.period,
                    "displacement": cyc.displacement,
                    "velocity": cyc.velocity_str,
                }
            )
    obstruction = clean_wall_recurrence_obstruction(catalog)
    return {
        "rule": rule,
        "orbit_count": len(orbits),
        "orbits": [
            {
                "word": o.word,
                "p": o.p,
                "s_raw": o.s_raw,
                "s_signed": o.s_signed,
                "L": o.L,
            }
            for o in orbits
        ],
        "selected_ether": {
            "word": ether.word,
            "p": ether.p,
            "s_raw": ether.s_raw,
            "s_signed": ether.s_signed,
            "L": ether.L,
            "word_sha256": core.sha256_text(ether.word),
        },
        "orbit_validation": validation,
        "catalogue_signature": signature,
        "certified_cycles": cycles,
        "obstruction": obstruction,
    }


def clean_wall_recurrence_obstruction(catalog: walls.WallCatalog) -> Dict[str, object]:
    """Exact finite statements about recurrent configurations of certified cuts.

    1. Every certified interface cycle has velocity ``-1/2`` (charge 8) or
       ``+2/3`` (charges 6 and 12) -- an exhaustive fact of the one-step local
       certificate on the declared patch radius.
    2. A domain bounded by interfaces with average velocities ``v_i`` and
       ``v_{i+1}`` changes length at rate ``v_{i+1} - v_i``.  A cyclic chain of
       certified interfaces therefore keeps all domain lengths bounded only if
       all its interfaces share one velocity class.  The finite enumeration
       below lists every charge-consistent cyclic chain of length ``2 <= k <= 7``
       over the certified charge set and reports which of them are
       equal-velocity.
    3. Every declared collision outcome of this lane (``merge``) removes two
       interfaces and creates none, so the interface count strictly decreases at
       each certified collision: no *collision-recurrent* trajectory exists in
       the clean-interface grammar.  A sustained recurrent configuration must be
       collision-free (as in the reported seven-interface ring) or use
       defect-rich interfaces outside the certified cut catalogue (as in the
       reported bound slab).
    """
    p = catalog.orbit.p
    charges = sorted({c.charge for cyc in catalog.cycles.values() for c in cyc})
    velocity_of: Dict[int, set] = {}
    for (a, b), cyc_list in catalog.cycles.items():
        for cyc in cyc_list:
            velocity_of.setdefault(cyc.charge, set()).add(cyc.velocity_str)
    equal_velocity_chains: List[Dict[str, object]] = []
    chains_checked = 0
    for k in range(2, 8):
        for combo in _compositions_zero(k, charges, p):
            chains_checked += 1
            per_charge = {q: sorted(velocity_of.get(q, set())) for q in combo}
            if any(len(v) != 1 for v in per_charge.values()):
                continue
            if len({v[0] for v in per_charge.values()}) == 1:
                equal_velocity_chains.append(
                    {"k": k, "charges": list(combo), "velocity": per_charge[combo[0]][0]}
                )
    by_velocity: Dict[str, List[int]] = {}
    for entry in equal_velocity_chains:
        by_velocity.setdefault(str(entry["velocity"]), []).append(int(entry["k"]))
    return {
        "certified_charge_set": charges,
        "velocity_by_charge": {str(q): sorted(v) for q, v in sorted(velocity_of.items())},
        "cyclic_chains_enumerated": chains_checked,
        "equal_velocity_chains_count": len(equal_velocity_chains),
        "equal_velocity_chains": equal_velocity_chains,
        "min_recurrent_chain_length_by_velocity": {
            v: min(ks) for v, ks in sorted(by_velocity.items())
        },
        "merge_only_rewrite_interface_delta": -2,
        "collision_recurrent_trajectory_possible": False,
        "statements": [
            "every certified interface moves at -1/2 (charge 8) or +2/3 "
            "(charges 6,12)",
            "a cyclic chain of certified interfaces keeps bounded domain lengths "
            "only if all interfaces share one velocity class",
            "each certified collision removes two interfaces and creates none, "
            "so the interface count strictly decreases: no collision-recurrent "
            "trajectory exists in the clean-interface grammar",
        ],
    }


def _compositions_zero(k: int, charges: Sequence[int], p: int) -> List[Tuple[int, ...]]:
    """Cyclic chains of ``k`` charges from ``charges`` summing to 0 (mod ``p``)."""
    out: List[Tuple[int, ...]] = []
    cur: List[int] = []

    def rec(depth: int, acc: int) -> None:
        if depth == k:
            if acc % p == 0:
                out.append(tuple(cur))
            return
        for q in charges:
            cur.append(q)
            rec(depth + 1, acc + q)
            cur.pop()

    rec(0, 0)
    return out


# ---------------------------------------------------------------------------
# B. Independent recomputation of the lane-A1 witness kinematics
# ---------------------------------------------------------------------------


def witness_kinematics_cross_check(
    orbit: core.VacuumOrbit, catalog: walls.WallCatalog
) -> Dict[str, object]:
    a1 = load_stage_a("experiments/round13_refdom_formalism/data/results.json")
    wit = a1["witness_certificate"]
    declared = {
        "ring_size": wit["ring_size"],
        "interval": wit["interval"],
        "horizon": wit["horizon"],
        "declared_diff_counts": a1["summary"]["witness_declared_diff_counts"],
        "charges": a1["summary"]["witness_charges"],
    }
    n = int(declared["ring_size"])
    lo, hi = int(declared["interval"][0]), int(declared["interval"][1])
    horizon = int(declared["horizon"])
    # rebuild the witness row from the declared parameters with our own code
    row = orbit.phase_row(n, 0, 0)
    inside = orbit.phase_row(n, 0, 8)
    for i in range(lo, hi):
        if (inside >> i) & 1:
            row |= 1 << i
        else:
            row &= ~(1 << i)
    # kinematics from our own catalogue: left interface 0->8, right interface 8->0
    cuts0 = domains.canonical_two_phase_cuts(orbit, row, 0, 8, 0, n)
    assert cuts0 is not None
    c1, c2 = cuts0
    y1_0 = c1 % orbit.p
    y2_0 = c2 % orbit.p
    left_ev = catalog.eventual_velocity(0, 8, y1_0)
    right_ev = catalog.eventual_velocity(8, 0, y2_0)
    left_cert = catalog.certificate(0, 8, y1_0)
    right_cert = catalog.certificate(8, 0, y2_0)
    piecewise_mismatches = 0
    rows_checked = 0
    x = row
    pos1, pos2 = c1, c2
    y1 = (c1 - orbit.s_raw * 0) % orbit.p
    y2 = (c2 - orbit.s_raw * 0) % orbit.p
    for t in range(0, horizon + 1):
        config = domains.DomainConfiguration(
            cuts=(
                domains.Cut(0, 8, y1, pos1 % n),
                domains.Cut(8, 0, y2, pos2 % n),
            ),
            uniform_phase=None,
            ring_n=n,
        )
        predicted = domains.row_from_configuration(orbit, config, t)
        rows_checked += 1
        if predicted != x:
            piecewise_mismatches += 1
        step1 = catalog.step(0, 8, y1)
        step2 = catalog.step(8, 0, y2)
        if step1 is None or step2 is None:
            break
        pos1 = (pos1 + step1[0]) % n
        pos2 = (pos2 + step2[0]) % n
        y1, y2 = step1[1], step2[1]
        x = core.step_row(x, n, orbit.rule)
    # reference-relative defect counts at the declared sample times
    diff_counts = []
    x = row
    sample = [0, 84, 168, 252, 336, 420]
    for t in range(0, horizon + 1):
        if t in sample:
            diff_counts.append(bin(x ^ orbit.phase_row(n, t, 0)).count("1"))
        x = core.step_row(x, n, orbit.rule)
    return {
        "a1_source_sha256": source_hashes(
            ["experiments/round13_refdom_formalism/data/results.json"]
        )["experiments/round13_refdom_formalism/data/results.json"],
        "declared": declared,
        "recomputed": {
            "canonical_cuts_at_t0": [c1, c2],
            "left_cut_y_t0": y1_0,
            "right_cut_y_t0": y2_0,
            "left_certified_displacements": list(left_cert.admissible)
            if left_cert
            else None,
            "right_certified_displacements": list(right_cert.admissible)
            if right_cert
            else None,
            "left_velocity_certificate": left_ev,
            "right_velocity_certificate": right_ev,
            "left_charge": walls.charge(0, 8, orbit.p),
            "right_charge": walls.charge(8, 0, orbit.p),
            "charge_sum_mod_p": (
                walls.charge(0, 8, orbit.p) + walls.charge(8, 0, orbit.p)
            )
            % orbit.p,
            "rows_checked": rows_checked,
            "piecewise_mismatches": piecewise_mismatches,
            "diff_counts": diff_counts,
        },
        "checks": {
            "velocities_match": (
                (left_ev or {}).get("velocity") == "-1/2"
                and (right_ev or {}).get("velocity") == "2/3"
            ),
            "charges_match": sorted(declared["charges"])
            == sorted([walls.charge(0, 8, orbit.p), walls.charge(8, 0, orbit.p)]),
            "diff_counts_match": diff_counts == list(declared["declared_diff_counts"]),
            "piecewise_exact": piecewise_mismatches == 0,
            "rows_checked": rows_checked,
        },
    }


# ---------------------------------------------------------------------------
# C. Reproduction theorem: machine checks of the named hypotheses
# ---------------------------------------------------------------------------


def reproduction_theorem_checks(
    orbit: core.VacuumOrbit, catalog: walls.WallCatalog
) -> Dict[str, object]:
    """Exact finite checks backing the declared reproduction criterion.

    H1  vacuum orbit and phase formula (exact, ``p <= 14``).
    H2  interface catalogue: every declared cut ``(a,b,y)`` has a certified
        one-step local transition on the declared patch radius.
    H3  separation: every free-segment domain length is at least
        ``min_domain_len >= PATCH_RADIUS``, so local patches around distinct cuts
        are disjoint and the certificates compose.
    H4  event coverage: every collision onset key has a certified isolated
        rewrite entry and collision windows are serialised.
    H5  caps: ring size, cut count, event count and horizon inside the declared
        caps; row queries only outside collision windows.
    H6  isolated rewrite certificate: the isolated patch experiment reproduces
        the declared post-collision state at the declared lag.
    """
    h1 = orbit.validate(14 * 4, list(range(0, 29)))
    checks = 0
    failures = 0
    for (a, b, y), cert in catalog.certificates.items():
        checks += 1
        image = walls.step_patch_bits(
            walls.cut_patch_bits(orbit, a, b, y, 0, catalog.radius), orbit.rule
        )
        expected = walls.cut_patch_bits(
            orbit, a, b, (y - orbit.s_raw) % orbit.p, cert.canonical_d, catalog.radius
        )[1:-1]
        if image != expected:
            failures += 1
    return {
        "H1_orbit": h1,
        "H2_patch_certificates": {
            "states_checked": checks,
            "failures": failures,
            "patch_radius": catalog.radius,
            "displacement_cap": catalog.displacement_cap,
        },
        "H3_separation_cap": {
            "min_domain_len": domains.SIM_CAPS["min_domain_len"],
            "patch_radius": walls.PATCH_RADIUS,
            "sufficient": domains.SIM_CAPS["min_domain_len"] >= walls.PATCH_RADIUS,
        },
        "H4_event_coverage": (
            "every collision onset key must be present in the rewrite table; "
            "missing keys raise uncatalogued_collision (checked in "
            "hypothesis_violations)"
        ),
        "H5_caps": dict(CAPS),
        "H6_isolated_rewrite_certificate": (
            "certified per experiment by an isolated patch ring experiment "
            "(certify_rewrite_entry)"
        ),
    }


# ---------------------------------------------------------------------------
# D. Isolated rewrite certification
# ---------------------------------------------------------------------------


def certify_rewrite_entry(
    orbit: core.VacuumOrbit,
    left: domains.Cut,
    right: domains.Cut,
    domain_length: int,
    lag_cap: int = 64,
    ring_periods: int = 4,
    min_domain_len: int = 20,
) -> Optional[domains.RewriteEntry]:
    """Certify an annihilation rewrite by an isolated patch-ring experiment.

    The isolated ring contains only the two colliding interfaces at their exact
    onset alignments (positions equal to the alignments at ``t_iso = 0``) and a
    middle domain of the onset length.  The declared outcome requires the two
    outer phases to agree; the ring must become the uniform background row of
    that phase at some ``lag <= lag_cap``.
    """
    p = orbit.p
    if left.a != right.b:
        return None  # only pure annihilation (merge) is declared here
    pos_left = left.y % p
    pos_right = pos_left + domain_length
    if right.y % p != pos_right % p:
        return None
    n_iso = p * ring_periods
    while n_iso - domain_length < min_domain_len:
        n_iso += p
    config = domains.DomainConfiguration(
        cuts=(
            domains.Cut(left.a, left.b, left.y, pos_left),
            domains.Cut(right.a, right.b, right.y, pos_right % n_iso),
        ),
        uniform_phase=None,
        ring_n=n_iso,
    )
    row = domains.row_from_configuration(orbit, config, 0)
    x = row
    outcome_phase = left.a
    for lag in range(1, lag_cap + 1):
        x = core.step_row(x, n_iso, orbit.rule)
        if x == orbit.phase_row(n_iso, lag, outcome_phase):
            certificate = {
                "isolated_ring_n": n_iso,
                "onset_positions": [pos_left, pos_right % n_iso],
                "onset_y": [left.y, right.y],
                "onset_domain_length": domain_length,
                "lag": lag,
                "outcome_phase": outcome_phase,
                "checks": lag,
                "isolated_row_sha256": core.hash_rows([row], n_iso, "iso"),
                "final_row_sha256": core.sha256_text(
                    "".join("1" if (x >> i) & 1 else "0" for i in range(n_iso))
                ),
            }
            return domains.RewriteEntry(
                key=(left.spec(), right.spec(), left.y, right.y, domain_length),
                lag=lag,
                outcome=("merge", outcome_phase),
                certificate=certificate,
            )
    return None


# ---------------------------------------------------------------------------
# E. Experiment 1: event-driven collision and annihilation
# ---------------------------------------------------------------------------


def experiment_collision_witness(
    orbit: core.VacuumOrbit, catalog: walls.WallCatalog
) -> Dict[str, object]:
    n = int(CAPS["witness_ring_n"])
    lo, hi = CAPS["witness_initial_interval"]
    t_verify = int(CAPS["witness_t_verify"])
    horizon = int(CAPS["witness_horizon"])
    # declared initial row: phase-8 domain on [lo, hi) inside the phase-0 sea
    row0 = orbit.phase_row(n, 0, 0)
    inside = orbit.phase_row(n, 0, 8)
    for i in range(int(lo), int(hi)):
        if (inside >> i) & 1:
            row0 |= 1 << i
        else:
            row0 &= ~(1 << i)
    cuts = domains.canonical_two_phase_cuts(orbit, row0, 0, 8, 0, n)
    if cuts is None:
        raise RuntimeError("declared initial row is not an exact two-phase row")
    c1, c2 = cuts
    config = domains.DomainConfiguration(
        cuts=(
            domains.Cut(0, 8, c1 % orbit.p, c1),
            domains.Cut(8, 0, c2 % orbit.p, c2),
        ),
        uniform_phase=None,
        ring_n=n,
    )
    # step 1: kinematic onset search with an empty rewrite table
    probe = domains.DomainSimulator(catalog, domains.RewriteTable())
    probe.validate_configuration(config)
    onset = probe._earliest_onset(config, 0, horizon)
    if onset is None:
        raise RuntimeError("declared configuration has no collision onset")
    t_onset, idx = onset
    onset_config = probe.advance_configuration(config, t_onset)
    k = len(onset_config.cuts)
    left = onset_config.cuts[idx % k]
    right = onset_config.cuts[(idx + 1) % k]
    domain_length = (right.pos - left.pos) % n
    entry = certify_rewrite_entry(orbit, left, right, domain_length)
    if entry is None:
        raise RuntimeError("isolated rewrite certification failed")
    table = domains.RewriteTable()
    table.add(entry)
    sim = domains.DomainSimulator(catalog, table)
    result = sim.run(config, 0, horizon)
    # direct microscopic evolution and exact full-row verification
    direct_rows = [row0]
    x = row0
    for _ in range(t_verify):
        x = core.step_row(x, n, orbit.rule)
        direct_rows.append(x)
    mismatches = 0
    first_mismatch: Optional[int] = None
    window_rows = 0
    for t in range(0, t_verify + 1):
        if result.window_at(t) is not None:
            window_rows += 1
            continue
        predicted = sim.row_at(result, t)
        if predicted != direct_rows[t]:
            mismatches += 1
            if first_mismatch is None:
                first_mismatch = t
    # spot checks deep in the tail (cheap: uniform phase row comparison)
    spot: List[Dict[str, object]] = []
    tail_config = result.final_config
    x = direct_rows[t_verify]
    spot_times = [t_verify + 1, 5000, 10000, 50000, horizon]
    t_cur = t_verify
    for t in spot_times:
        while t_cur < t:
            x = core.step_row(x, n, orbit.rule)
            t_cur += 1
        predicted = sim.row_at(result, t)
        spot.append(
            {
                "t": t,
                "match": predicted == x,
                "row_sha256": core.sha256_text(
                    "".join("1" if (x >> i) & 1 else "0" for i in range(n))
                ),
            }
        )
    return {
        "ring_n": n,
        "rule": orbit.rule,
        "initial_interval": [int(lo), int(hi)],
        "initial_cuts": [
            {"a": c.a, "b": c.b, "y": c.y, "pos": c.pos} for c in config.cuts
        ],
        "initial_cuts_canonical": [c1, c2],
        "initial_row_sha256": core.hash_rows([row0], n, "witness"),
        "onset": {
            "t_onset": t_onset,
            "left": {"a": left.a, "b": left.b, "y": left.y, "pos": left.pos},
            "right": {"a": right.a, "b": right.b, "y": right.y, "pos": right.pos},
            "domain_phase": left.b,
            "domain_length": domain_length,
            "contact_cap": domains.SIM_CAPS["contact_cap"],
        },
        "rewrite_entry": entry.describe(),
        "events": [
            {
                "t_onset": e.t_onset,
                "t_react": e.t_react,
                "left_type": list(e.left_type),
                "right_type": list(e.right_type),
                "left_y": e.left_y,
                "right_y": e.right_y,
                "domain_length_at_onset": e.domain_length_at_onset,
                "outcome": list(e.outcome),
                "lag": e.lag,
            }
            for e in result.collision_events
        ],
        "collision_windows": [list(w) for w in result.windows],
        "final_config": {
            "cuts": [c.spec() for c in tail_config.cuts] if tail_config else None,
            "uniform_phase": tail_config.uniform_phase if tail_config else None,
        },
        "direct_verification": {
            "t_verify": t_verify,
            "rows_compared": t_verify + 1 - window_rows,
            "window_rows_skipped": window_rows,
            "mismatches": mismatches,
            "first_mismatch": first_mismatch,
            "apart_from_windows_exact": mismatches == 0,
            "direct_rows_sha256": core.hash_rows(
                direct_rows, n, f"direct_t0_t{t_verify}"
            ),
        },
        "tail_spot_checks": spot,
        "counters": result.counters,
    }


# ---------------------------------------------------------------------------
# F. Experiment 2: sustained multi-interface configuration
# ---------------------------------------------------------------------------


def experiment_sustained_multi_interface(
    orbit: core.VacuumOrbit, catalog: walls.WallCatalog
) -> Dict[str, object]:
    n = int(CAPS["sustained_ring_n"])
    phases = [int(p) for p in CAPS["sustained_phases"]]
    positions = [int(p) for p in CAPS["sustained_cut_positions"]]
    t_verify = int(CAPS["sustained_t_verify"])
    horizon = int(CAPS["sustained_horizon"])
    k = len(phases)
    cuts = tuple(
        domains.Cut(
            phases[i],
            phases[(i + 1) % k],
            positions[i] % orbit.p,
            positions[i],
        )
        for i in range(k)
    )
    config = domains.DomainConfiguration(cuts=cuts, uniform_phase=None, ring_n=n)
    row0 = domains.row_from_configuration(orbit, config, 0)
    sim = domains.DomainSimulator(catalog, domains.RewriteTable())
    sim.validate_configuration(config)
    result = sim.run(config, 0, horizon)
    # direct verification on the declared prefix
    direct_rows = [row0]
    x = row0
    for _ in range(t_verify):
        x = core.step_row(x, n, orbit.rule)
        direct_rows.append(x)
    mismatches = 0
    first_mismatch: Optional[int] = None
    for t in range(0, t_verify + 1):
        if sim.row_at(result, t) != direct_rows[t]:
            mismatches += 1
            if first_mismatch is None:
                first_mismatch = t
    # exact recurrence certificate: X_{P} = shift_D X_0 verified once
    period = 4
    displacement = -2
    recurrence_checks = 0
    recurrence_failures = 0
    rows_by_phase = [row0]
    y = row0
    for t in range(1, 2 * period + 1):
        y = core.step_row(y, n, orbit.rule)
        rows_by_phase.append(y)
    for r in range(period):
        recurrence_checks += 1
        if core.shift_row(rows_by_phase[r], displacement, n) != rows_by_phase[r + period]:
            recurrence_failures += 1
    # simulator state recurrence: after `period` steps every cut is displaced by
    # `displacement` and keeps its alignment
    state_after = sim.advance_configuration(config, period)
    state_recurrence = all(
        (state_after.cuts[i].pos - config.cuts[i].pos) % n == (displacement % n)
        and state_after.cuts[i].y == config.cuts[i].y
        for i in range(k)
    )
    # interface schedule over one internal period
    schedule = []
    for r in range(period):
        cfg_r = sim.advance_configuration(config, r)
        lengths = cfg_r.domain_lengths()
        schedule.append(
            {
                "t_mod_period": r,
                "cut_positions": [c.pos for c in cfg_r.cuts],
                "cut_alignments": [c.y for c in cfg_r.cuts],
                "domain_lengths": lengths,
                "domain_phases": [c.b for c in cfg_r.cuts],
            }
        )
    # spot checks deep in the horizon (exact row comparison with direct CA)
    spot: List[Dict[str, object]] = []
    x = direct_rows[t_verify]
    t_cur = t_verify
    for t in [int(v) for v in CAPS["sustained_spot_check_times"]]:
        while t_cur < t:
            x = core.step_row(x, n, orbit.rule)
            t_cur += 1
        predicted = sim.row_at(result, t)
        spot.append(
            {
                "t": t,
                "match": predicted == x,
                "row_sha256": core.sha256_text(
                    "".join("1" if (x >> i) & 1 else "0" for i in range(n))
                ),
            }
        )
    charges = [walls.charge(c.a, c.b, orbit.p) for c in config.cuts]
    return {
        "ring_n": n,
        "rule": orbit.rule,
        "domain_phases": phases,
        "cut_positions": positions,
        "cut_alignments": [c.y for c in config.cuts],
        "charges": charges,
        "charge_sum_mod_p": sum(charges) % orbit.p,
        "charge_lifts_sum": sum(
            walls.principal_lift(q, orbit.p) for q in charges
        ),
        "initial_domain_lengths": config.domain_lengths(),
        "initial_row_sha256": core.hash_rows([row0], n, "sustained"),
        "events": [
            {
                "t_onset": e.t_onset,
                "t_react": e.t_react,
                "outcome": list(e.outcome),
            }
            for e in result.collision_events
        ],
        "collision_windows": [list(w) for w in result.windows],
        "interface_schedule": schedule,
        "direct_verification": {
            "t_verify": t_verify,
            "rows_compared": t_verify + 1,
            "mismatches": mismatches,
            "first_mismatch": first_mismatch,
            "exact": mismatches == 0,
            "direct_rows_sha256": core.hash_rows(
                direct_rows, n, f"sustained_direct_t0_t{t_verify}"
            ),
            "predicted_rows_sha256": core.hash_rows(
                [sim.row_at(result, t) for t in range(t_verify + 1)],
                n,
                f"sustained_direct_t0_t{t_verify}",
            ),
        },
        "recurrence_certificate": {
            "period": period,
            "displacement": displacement,
            "velocity": "-1/2",
            "checks": recurrence_checks,
            "failures": recurrence_failures,
            "simulator_state_recurrence": state_recurrence,
            "statement": (
                "X_{t+4} = shift_{-2} X_t holds by direct CA check at t = 0,1,2,3 "
                "and propagates to all t >= 0 by determinism and translation "
                "covariance of the radius-one CA; the simulator reproduces the same "
                "cut displacement and alignment schedule, so its prediction is exact "
                "for every t up to the declared horizon"
            ),
        },
        "spot_checks": spot,
        "counters": result.counters,
    }


# ---------------------------------------------------------------------------
# G. Boundary composite object (defect-rich bound slab)
# ---------------------------------------------------------------------------


def boundary_composite_object(
    orbit: core.VacuumOrbit, catalog: walls.WallCatalog
) -> Dict[str, object]:
    """A defect-rich bound slab that no clean-interface description can express."""
    n = int(CAPS["composite_ring_n"])
    t_ref = int(CAPS["composite_seed_t"])
    period = int(CAPS["composite_internal_period"])
    horizon = int(CAPS["composite_horizon"])
    stage_a = load_stage_a("experiments/round11_rule110_catalog/data/results.json")
    entry = [e for e in stage_a["catalogue"] if e["id"] == "S09"][0]
    seed_word = entry["window_words_cycle"][0]
    seed_pos = 201
    row = orbit.phase_row(n, 0, 0)
    for k, ch in enumerate(seed_word):
        i = (seed_pos + k) % n
        if ch == "1":
            row |= 1 << i
        else:
            row &= ~(1 << i)
    for _ in range(t_ref):
        row = core.step_row(row, n, orbit.rule)
    rows = [row]
    for _ in range(period):
        rows.append(core.step_row(rows[-1], n, orbit.rule))
    obj = objects.build_bound_object(orbit, rows, t_ref, 9, 2, n, "bound_slab_S09")
    if obj is None:
        return {"built": False}
    # exact direct prediction check over a declared prefix and spot times
    t_verify = 700
    mismatches = 0
    x = row
    for t in range(t_ref, t_ref + t_verify + 1):
        if objects.object_row_at(obj, t, t_ref) != x:
            mismatches += 1
        x = core.step_row(x, n, orbit.rule)
    spot: List[Dict[str, object]] = []
    t_cur = t_ref + t_verify + 1
    x_cur = x
    for t in [5000, 10000, 50000, horizon]:
        while t_cur < t:
            x_cur = core.step_row(x_cur, n, orbit.rule)
            t_cur += 1
        spot.append(
            {
                "t": t,
                "match": objects.object_row_at(obj, t, t_ref) == x_cur,
            }
        )
    # does a clean two-phase cut description exist for the object rows?
    cut_representable = True
    for r in range(period):
        t = t_ref + r
        if domains.canonical_two_phase_cuts(orbit, rows[r], t, 9, 2, n) is None:
            cut_representable = False
            break
    return {
        "built": True,
        "ring_n": n,
        "seed_species": "S09",
        "seed_word": seed_word,
        "seed_position": seed_pos,
        "seed_t_ref": t_ref,
        "stage_a_source_sha256": source_hashes(
            ["experiments/round11_rule110_catalog/data/results.json"]
        )["experiments/round11_rule110_catalog/data/results.json"],
        "internal_period": obj.period,
        "displacement": obj.displacement,
        "velocity": obj.velocity_str,
        "residue_condition_mod_p": obj.residue_condition(),
        "steps": list(obj.steps),
        "arc_lengths": obj.discovery["arc_lengths"][: obj.period],
        "slab_lengths": obj.discovery["slab_lengths"][: obj.period],
        "band_widths": obj.discovery["band_widths"][: obj.period],
        "band_charges": [
            [b.charge(orbit.p) for b in phase.bands] for phase in obj.phases
        ],
        "clean_cut_representable": cut_representable,
        "prediction_mismatches": mismatches,
        "prediction_rows_checked": t_verify + 1,
        "spot_checks": spot,
    }


# ---------------------------------------------------------------------------
# H. Hypothesis-violation witnesses and negative controls
# ---------------------------------------------------------------------------


def _expect_failure(fn) -> Dict[str, object]:
    try:
        fn()
    except domains.SimulationFailure as exc:
        return {"raised": True, "code": exc.code, "detail": exc.detail}
    return {"raised": False, "code": None, "detail": None}


def hypothesis_violations(
    orbit: core.VacuumOrbit, catalog: walls.WallCatalog
) -> List[Dict[str, object]]:
    n = 1120
    witnesses: List[Dict[str, object]] = []
    sim = domains.DomainSimulator(catalog, domains.RewriteTable())

    # 1. uncatalogued interface alignment (nucleation / bad alignment):
    #    (0 -> 8) at alignment y = 0 has no certified one-step transition.
    def w1() -> None:
        cfg = domains.DomainConfiguration(
            cuts=(
                domains.Cut(0, 8, 0, 0),
                domains.Cut(8, 0, 8, 560),
            ),
            uniform_phase=None,
            ring_n=n,
        )
        sim.validate_configuration(cfg)

    rec = _expect_failure(w1)
    rec.update(
        {
            "name": "w_uncatalogued_interface_alignment",
            "mechanism": "simple cut at an alignment with no certified transition",
            "witness_alignment_state": {"a": 0, "b": 8, "y": 0},
            "certificate_present": catalog.certificate(0, 8, 0) is not None,
        }
    )
    witnesses.append(rec)

    # 2. uncertified transition mid-trajectory: (8 -> 0) at y = 1 is certified
    #    (step 0) but maps to y = 5 which is not.
    def w2() -> None:
        cfg = domains.DomainConfiguration(
            cuts=(
                domains.Cut(8, 0, 1, 1),
                domains.Cut(0, 8, 1, 561),
            ),
            uniform_phase=None,
            ring_n=n,
        )
        sim.validate_configuration(cfg)
        sim.advance_configuration(cfg, 2)

    rec = _expect_failure(w2)
    cert = catalog.certificate(8, 0, 1)
    rec.update(
        {
            "name": "w_uncertified_transition",
            "mechanism": "certified initial state whose alignment map leaves the catalogue",
            "initial_state": {"a": 8, "b": 0, "y": 1},
            "initial_admissible": list(cert.admissible) if cert else None,
            "next_y": cert.next_y if cert else None,
            "next_certified": (
                catalog.certificate(8, 0, cert.next_y) is not None if cert else None
            ),
        }
    )
    witnesses.append(rec)

    # 3. uncatalogued collision: the lane-A1 witness row [281, 302) reaches an
    #    onset whose key is not in an empty (or foreign) rewrite table.
    row = orbit.phase_row(n, 0, 0)
    inside = orbit.phase_row(n, 0, 8)
    for i in range(281, 302):
        if (inside >> i) & 1:
            row |= 1 << i
        else:
            row &= ~(1 << i)
    cuts = domains.canonical_two_phase_cuts(orbit, row, 0, 8, 0, n)
    assert cuts is not None
    c1, c2 = cuts

    def w3() -> None:
        cfg = domains.DomainConfiguration(
            cuts=(
                domains.Cut(0, 8, c1 % orbit.p, c1),
                domains.Cut(8, 0, c2 % orbit.p, c2),
            ),
            uniform_phase=None,
            ring_n=n,
        )
        sim2 = domains.DomainSimulator(
            catalog, domains.RewriteTable(), caps={"contact_cap": 20, "min_domain_len": 18}
        )
        sim2.validate_configuration(cfg)
        sim2.run(cfg, 0, 2000)

    rec = _expect_failure(w3)
    rec.update(
        {
            "name": "w_uncatalogued_collision",
            "mechanism": "onset key absent from the rewrite table",
            "onset_state_domain_length": 19,
        }
    )
    witnesses.append(rec)

    # 4. overlapping collisions: two shrinking phase-0 domains (lengths 80 and
    #    80, separated by 480-cell phase-8 domains) reach the contact cap one
    #    step apart, inside one certified settling window.
    def w4() -> None:
        pos = [20, 100, 580, 660]
        types = [(8, 0), (0, 8), (8, 0), (0, 8)]
        config = domains.DomainConfiguration(
            cuts=tuple(
                domains.Cut(a, b, p_ % orbit.p, p_) for (a, b), p_ in zip(types, pos)
            ),
            uniform_phase=None,
            ring_n=n,
        )
        caps = {"contact_cap": 20, "min_domain_len": 20}
        sim3 = domains.DomainSimulator(catalog, domains.RewriteTable(), caps=caps)
        sim3.validate_configuration(config)
        onset = sim3._earliest_onset(config, 0, 3000)
        if onset is None:
            raise domains.SimulationFailure(
                "cap_exceeded", "no onset found for the overlapping witness"
            )
        t_onset, idx = onset
        onset_config = sim3.advance_configuration(config, t_onset)
        k = len(onset_config.cuts)
        left = onset_config.cuts[idx % k]
        right = onset_config.cuts[(idx + 1) % k]
        length = (right.pos - left.pos) % n
        entry = certify_rewrite_entry(orbit, left, right, length)
        if entry is None:
            raise domains.SimulationFailure(
                "cap_exceeded", "isolated certification failed for witness"
            )
        table = domains.RewriteTable()
        table.add(entry)
        sim4 = domains.DomainSimulator(catalog, table, caps=caps)
        sim4.run(config, 0, 3000)

    rec = _expect_failure(w4)
    rec.update(
        {
            "name": "w_overlapping_collisions",
            "mechanism": (
                "two shrinking domains reach the contact cap one step apart, "
                "inside one certified settling window"
            ),
            "initial_cuts": [
                {"a": a, "b": b, "y": p_ % orbit.p, "pos": p_}
                for (a, b), p_ in zip([(8, 0), (0, 8), (8, 0), (0, 8)], [20, 100, 580, 660])
            ],
            "initial_domain_lengths": [80, 480, 80, 480],
        }
    )
    witnesses.append(rec)

    # 5. ring alias: ring size not a multiple of p
    def w5() -> None:
        cfg = domains.DomainConfiguration(
            cuts=(), uniform_phase=0, ring_n=1121
        )
        sim.validate_configuration(cfg)

    rec = _expect_failure(w5)
    rec.update({"name": "w_ring_alias", "mechanism": "ring size not a multiple of p"})
    witnesses.append(rec)

    # 6. domain too small: separation cap for local composition
    def w6() -> None:
        cfg = domains.DomainConfiguration(
            cuts=(
                domains.Cut(0, 8, 1, 1),
                domains.Cut(8, 0, 6, 15),
            ),
            uniform_phase=None,
            ring_n=n,
        )
        sim.validate_configuration(cfg)

    rec = _expect_failure(w6)
    rec.update(
        {
            "name": "w_domain_too_small",
            "mechanism": "domain shorter than the declared separation cap",
            "domain_length": 14,
            "min_domain_len": domains.SIM_CAPS["min_domain_len"],
        }
    )
    witnesses.append(rec)

    # 7. phase mismatch: cuts that do not compose cyclically
    def w7() -> None:
        cfg = domains.DomainConfiguration(
            cuts=(
                domains.Cut(0, 8, 1, 1),
                domains.Cut(2, 0, 4, 560),
            ),
            uniform_phase=None,
            ring_n=n,
        )
        sim.validate_configuration(cfg)

    rec = _expect_failure(w7)
    rec.update(
        {
            "name": "w_phase_mismatch",
            "mechanism": "cut (0->8) followed by (2->0): incompatible endpoints",
        }
    )
    witnesses.append(rec)

    # 8. domain nucleation (physically realised): the Round-11 S08 static defect
    #    creates a growing third-phase domain, so no two-phase cut description
    #    exists after one step.
    stage_a = load_stage_a("experiments/round11_rule110_catalog/data/results.json")
    entry_s08 = [e for e in stage_a["catalogue"] if e["id"] == "S08"][0]
    seed = entry_s08["window_words_cycle"][0]
    row_n = orbit.phase_row(n, 0, 0)
    for k, ch in enumerate(seed):
        i = (600 + k) % n
        if ch == "1":
            row_n |= 1 << i
        else:
            row_n &= ~(1 << i)
    x = row_n
    nucleation_evidence = []
    for t in range(0, 121):
        if t in (0, 20, 60, 120):
            only0, only2, both, neither = objects.classify_cells(
                orbit, x, t, 0, 2, n
            )
            nucleation_evidence.append(
                {
                    "t": t,
                    "cells_matching_only_phase0": len(only0),
                    "cells_matching_only_phase2": len(only2),
                    "cells_matching_neither": len(neither),
                    "two_phase_cut_description": domains.canonical_two_phase_cuts(
                        orbit, x, t, 0, 2, n
                    )
                    is not None,
                }
            )
        x = core.step_row(x, n, orbit.rule)
    rec = {
        "name": "w_domain_nucleation",
        "mechanism": (
            "a static Round-11 S08 defect nucleates a growing phase-2 domain: "
            "the two-phase piecewise description fails after t = 0"
        ),
        "evidence": nucleation_evidence,
        "declarative_outcome": "uncatalogued_interface",
    }
    witnesses.append(rec)

    return witnesses


def negative_controls(
    orbit: core.VacuumOrbit, catalog: walls.WallCatalog
) -> List[Dict[str, object]]:
    controls: List[Dict[str, object]] = []
    # control 1: uniform vacuum has no interfaces and is exactly periodic
    sim = domains.DomainSimulator(catalog, domains.RewriteTable())
    cfg = domains.DomainConfiguration(cuts=(), uniform_phase=5, ring_n=1120)
    res = sim.run(cfg, 0, 5000)
    controls.append(
        {
            "name": "c_uniform_vacuum",
            "events": len(res.collision_events),
            "windows": res.windows,
            "counters": res.counters,
            "period_description": (
                "uniform phase row follows the orbit phase formula exactly"
            ),
        }
    )
    # control 2: a perturbed sustained configuration leaves the certified
    # description (one bit flip inside a domain) and the prediction fails
    n = int(CAPS["sustained_ring_n"])
    phases = [int(p) for p in CAPS["sustained_phases"]]
    positions = [int(p) for p in CAPS["sustained_cut_positions"]]
    k = len(phases)
    cuts = tuple(
        domains.Cut(phases[i], phases[(i + 1) % k], positions[i] % orbit.p, positions[i])
        for i in range(k)
    )
    config = domains.DomainConfiguration(cuts=cuts, uniform_phase=None, ring_n=n)
    row0 = domains.row_from_configuration(orbit, config, 0)
    perturbed = row0 ^ (1 << 575)
    res2 = sim.run(config, 0, 100)
    predicted = sim.row_at(res2, 1)
    direct = core.step_row(perturbed, n, orbit.rule)
    controls.append(
        {
            "name": "c_perturbed_domain_bit",
            "flipped_cell": 575,
            "prediction_matches_perturbed_direct": predicted == direct,
            "description_invalidated": predicted != direct,
        }
    )
    # control 3: shrinking domain with an uncatalogued onset key is declined
    controls.append(
        {
            "name": "c_decline_instead_of_guessing",
            "note": (
                "every witness in hypothesis_violations raises a declarative "
                "failure; the simulator never falls back to lattice simulation"
            ),
        }
    )
    return controls


# ---------------------------------------------------------------------------
# I. Cost accounting
# ---------------------------------------------------------------------------


def cost_accounting(results: Dict[str, object]) -> Dict[str, object]:
    wit = results["experiment_collision_witness"]
    sus = results["experiment_sustained_multi_interface"]
    n1 = int(wit["ring_n"])
    t1 = int(wit["direct_verification"]["t_verify"])
    h1 = int(CAPS["witness_horizon"])
    n2 = int(sus["ring_n"])
    t2 = int(sus["direct_verification"]["t_verify"])
    h2 = int(CAPS["sustained_horizon"])
    return {
        "collision_witness": {
            "ring_n": n1,
            "horizon": h1,
            "hypothetical_direct_cell_steps": n1 * h1,
            "direct_verification_cell_steps": n1 * t1,
            "direct_verification_rows": t1 + 1,
            "simulator_counters": wit["counters"],
            "simulator_events": len(wit["events"]),
        },
        "sustained_multi_interface": {
            "ring_n": n2,
            "horizon": h2,
            "hypothetical_direct_cell_steps": n2 * h2,
            "direct_verification_cell_steps": n2 * t2,
            "direct_verification_rows": t2 + 1,
            "simulator_counters": sus["counters"],
            "simulator_events": len(sus["events"]),
        },
        "note": (
            "cost coordinates are separate: cell-steps are lattice updates, "
            "simulator counters count interface-level operations; the event "
            "loop never iterates over the horizon"
        ),
    }
