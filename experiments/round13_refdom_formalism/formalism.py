"""Reference-free vacuum-phase, domain, interface and morphism formalism.

This module implements Round-13 lane A1 (`refdom-formalism`):

* vacuum phases and phase domains from a rule-derived :class:`BackgroundOrbit`,
* exact phase segmentation of a ring row into window-identified phase cores and
  interface bands,
* exact minimal cellwise piecewise-vacuum-phase chains over ``Z_p`` with
  interface charges in ``Q = phi_right - phi_left (mod p)`` and a declared
  principal lift in ``(-p/2, p/2]``,
* particles as morphisms ``A --p--> B`` between vacuum phases, composition for
  compatible endpoints ``A -> B`` and ``B -> C``, a small collision rewrite
  grammar with charge-balance checks, and gauge/equivalence declarations
  (translation, temporal phase, background phase; reflection only when it is a
  declared symmetry of the rule).

All arithmetic is exact integer/rational/boolean arithmetic.  Bounded scans are
explicitly capped and never imply unbounded or asymptotic statements.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from typing import Dict, List, Optional, Sequence, Tuple

from . import core


# ---------------------------------------------------------------------------
# Declared caps and conventions
# ---------------------------------------------------------------------------

FORMALISM_CAPS = {
    "background_p_max": 14,
    "witness_ring_size": 1120,
    "witness_horizon": 420,
    "witness_interval": [281, 302],
    "witness_lookup_shift": 6,
    "phase_window_radius": 7,
    "wall_cap_simple": 4,
    "wall_cap_bounded": 8,
    "reclassification_time": 220,
    "phase_core_min_primary": 1,
}


# ---------------------------------------------------------------------------
# Phases, lifts, morphisms and composition
# ---------------------------------------------------------------------------


def principal_lift(delta: int, p: int) -> int:
    """Declared phase-coordinate lift of ``delta mod p`` in ``(-p/2, p/2]``."""
    d = delta % p
    if d > p // 2:
        d -= p
    return d


@dataclass(frozen=True)
class Morphism:
    """A particle/interface morphism ``source_phase -> target_phase``.

    ``charge_lift`` is the declared integer phase-coordinate lift of the charge
    ``Q = target_phase - source_phase (mod p)``; it must be congruent to ``Q``
    modulo ``p``.  Velocities are exact rationals when declared and are not
    composed automatically unless supplied by a declared rewrite rule.
    """

    label: str
    source_phase: int
    target_phase: int
    p: int
    charge_lift: int
    velocity: Optional[Fraction] = None
    profile: Optional[str] = None
    provenance: Tuple[str, ...] = ()

    @property
    def charge_mod(self) -> int:
        return (self.target_phase - self.source_phase) % self.p

    def validate(self) -> bool:
        return (self.charge_lift - self.charge_mod) % self.p == 0


def make_morphism(
    label: str,
    source_phase: int,
    target_phase: int,
    p: int,
    charge_lift: Optional[int] = None,
    velocity: Optional[Fraction] = None,
    profile: Optional[str] = None,
) -> Morphism:
    """Create a morphism with a declared principal lift by default."""
    q = (target_phase - source_phase) % p
    lift = principal_lift(q, p) if charge_lift is None else int(charge_lift)
    m = Morphism(
        label=label,
        source_phase=source_phase % p,
        target_phase=target_phase % p,
        p=p,
        charge_lift=lift,
        velocity=velocity,
        profile=profile,
        provenance=(label,),
    )
    if not m.validate():
        raise ValueError(f"inconsistent charge lift for morphism {label}")
    return m


def compose_morphisms(first: Morphism, second: Morphism) -> Morphism:
    """Composition ``first : A -> B`` followed by ``second : B -> C``.

    Endpoint compatibility requires ``first.p == second.p`` and
    ``first.target_phase == second.source_phase``.  The composite charge is
    the sum modulo ``p``; lifted charges add exactly.
    """
    if first.p != second.p:
        raise ValueError("cannot compose morphisms over different background periods")
    if first.target_phase != second.source_phase:
        raise ValueError(
            "incompatible morphism endpoints: "
            f"{first.target_phase} != {second.source_phase}"
        )
    if not (first.validate() and second.validate()):
        raise ValueError("invalid morphism lift")
    lift = first.charge_lift + second.charge_lift
    return Morphism(
        label=f"({first.label};{second.label})",
        source_phase=first.source_phase,
        target_phase=second.target_phase,
        p=first.p,
        charge_lift=lift,
        velocity=None,
        profile=None,
        provenance=tuple(first.provenance) + tuple(second.provenance),
    )


def check_chain_charges(phases: Sequence[int], p: int) -> Dict[str, object]:
    """Cyclic domain-phase chain charges, lift, winding and balance check.

    ``phases`` is a cyclic sequence of phases around the ring (no repeated
    endpoint).  Returns the interface charges in ``Z_p``, their declared
    principal lifts, the exact winding ``sum(lifts) / p`` and a boolean balance
    certificate ``sum(Q) == 0 (mod p)`` plus ``sum(lifts) == winding * p``.
    """
    m = len(phases)
    if m == 0:
        return {
            "interfaces": [],
            "charge_sum_mod_p": 0,
            "lift_sum": 0,
            "winding": 0,
            "charge_balance_mod_p": True,
            "lift_balance_exact": True,
        }
    interfaces = []
    q_sum = 0
    lift_sum = 0
    for k in range(m):
        a = phases[k] % p
        b = phases[(k + 1) % m] % p
        q = (b - a) % p
        lift = principal_lift(q, p)
        interfaces.append(
            {
                "from_phase": a,
                "to_phase": b,
                "charge_mod_p": q,
                "charge_lift": lift,
            }
        )
        q_sum += q
        lift_sum += lift
    return {
        "interfaces": interfaces,
        "charge_sum_mod_p": q_sum % p,
        "lift_sum": lift_sum,
        "winding": lift_sum // p if lift_sum % p == 0 else None,
        "charge_balance_mod_p": q_sum % p == 0,
        "lift_balance_exact": lift_sum % p == 0,
    }


@dataclass(frozen=True)
class RewriteRule:
    """Declared collision rewrite rule on endpoint pairs with charge balance.

    ``reactants`` and ``products`` are tuples of ``(source_phase, target_phase)``
    endpoint pairs.  Reactants must form a composable chain (each target equals
    the next source); products must form a composable chain from the first
    reactant source to the last reactant target.  ``empty_products`` allows a
    closed loop with matching endpoints and zero net charge to annihilate.
    """

    name: str
    p: int
    reactants: Tuple[Tuple[int, int], ...]
    products: Tuple[Tuple[int, int], ...]

    def charges(self) -> Tuple[int, int]:
        def _sum_chain(pairs: Sequence[Tuple[int, int]]) -> int:
            s = 0
            for a, b in pairs:
                s += (b - a) % self.p
            return s % self.p

        return _sum_chain(self.reactants), _sum_chain(self.products)

    def endpoints_compatible(self) -> bool:
        def _chain_composable(pairs: Sequence[Tuple[int, int]]) -> bool:
            for k in range(len(pairs) - 1):
                if pairs[k][1] != pairs[k + 1][0]:
                    return False
            return True

        if not _chain_composable(self.reactants):
            return False
        if not _chain_composable(self.products):
            return False
        if not self.reactants:
            return False
        if not self.products:
            # empty product is a closed loop iff endpoints match and net charge 0
            a, b = self.reactants[0][0], self.reactants[-1][1]
            return a == b and self.charges()[0] == 0
        return (
            self.reactants[0][0] == self.products[0][0]
            and self.reactants[-1][1] == self.products[-1][1]
        )

    def charge_balanced(self) -> bool:
        return self.charges()[0] == self.charges()[1]

    def valid(self) -> bool:
        return self.endpoints_compatible() and self.charge_balanced()


# ---------------------------------------------------------------------------
# Phase segmentation: window-identified phase cores and interface sets
# ---------------------------------------------------------------------------


@dataclass
class PhaseDomain:
    """A maximal window-identified phase core (cyclic interval)."""

    phase: int
    start: int
    end: int
    length: int


@dataclass
class InterfaceBand:
    """A gap between consecutive phase cores, with its morphism charge."""

    left_phase: int
    right_phase: int
    start: int
    length: int
    kind: str
    foreign_cells: int
    charge_mod_p: int
    charge_lift: int
    not_right_indices: Tuple[int, ...] = ()
    not_left_indices: Tuple[int, ...] = ()


@dataclass
class PhaseSegmentation:
    time: int
    window_radius: int
    cores: List[PhaseDomain]
    interfaces: List[InterfaceBand]
    matched: List[int]
    unmatched_cells: int
    all_cells_window_identified: bool


@lru_cache(maxsize=None)
def _window_offsets(n: int, radius: int, p: int) -> Tuple[int, ...]:
    """Offsets of a length-``p`` window centered by ``radius``."""
    del n
    return tuple(range(-radius, radius + (p - 2 * radius)))


def _dilate_diff_to_bad(diff: int, n: int, offsets: Sequence[int]) -> int:
    """Return ``bad`` with bit i set iff ``diff`` has any bit i+o, o offsets."""
    bad = 0
    for o in offsets:
        # shift_row(diff, -o)[i] = diff[(i + o) mod n]
        bad |= core.shift_row(diff, -o, n)
    return bad


def phase_core_segmentation(
    orbit: core.BackgroundOrbit,
    x: int,
    n: int,
    t: int,
    radius: Optional[int] = None,
) -> PhaseSegmentation:
    """Exact phase segmentation of a ring row at time ``t``.

    A cell is assigned phase ``phi`` iff the length-``p`` window centered on it
    matches the phase-``phi`` background exactly; otherwise it is an interface
    cell (``-1``).  Because the background has minimal period ``p``, a full
    period window identifies at most one phase.  Maximal cyclic runs of assigned
    cells are phase cores; the cyclic gaps between them are interface bands.
    """
    p = orbit.p
    if radius is None:
        radius = FORMALISM_CAPS["phase_window_radius"]
    offsets = _window_offsets(n, radius, p)
    full = (1 << n) - 1
    bgs = [orbit.phase_background_row(n, t, phi) for phi in range(p)]
    good_masks: List[int] = []
    for phi in range(p):
        diff = x ^ bgs[phi]
        bad = _dilate_diff_to_bad(diff, n, offsets)
        good_masks.append(full & ~bad)
    # Unique assignment (masks are disjoint for a minimal-period background).
    matched = [-1] * n
    for i in range(n):
        found = -1
        for phi in range(p):
            if (good_masks[phi] >> i) & 1:
                found = phi
                break
        matched[i] = found
    unmatched = sum(1 for v in matched if v < 0)
    # maximal cyclic runs
    cores: List[PhaseDomain] = []
    if unmatched == 0 and len(set(matched)) == 1:
        cores = [PhaseDomain(matched[0], 0, n - 1, n)]
    else:
        # start scanning at an unmatched cell if one exists, else at a phase
        # transition, to avoid splitting a wrapping run
        start = 0
        if unmatched > 0:
            start = next(i for i in range(n) if matched[i] < 0)
        else:
            for i in range(n):
                if matched[i] != matched[(i - 1) % n]:
                    start = i
                    break
        i = 0
        while i < n:
            idx = (start + i) % n
            v = matched[idx]
            if v < 0:
                i += 1
                continue
            j = i + 1
            while j < n and matched[(start + j) % n] == v:
                j += 1
            st = idx
            en = (start + j - 1) % n
            cores.append(PhaseDomain(v, st, en, j - i))
            i = j
    # sort cores by start index for deterministic output
    cores.sort(key=lambda c: c.start)
    interfaces: List[InterfaceBand] = []
    if len(cores) == 1:
        c = cores[0]
        gap_len = (c.start - c.end - 1) % n
        if gap_len > 0:
            interfaces.append(
                _classify_interface(
                    orbit, x, n, t, c.end + 1 if c.end + 1 < n else 0, gap_len,
                    c.phase, c.phase
                )
            )
    elif len(cores) > 1:
        m = len(cores)
        for k in range(m):
            a = cores[k]
            b = cores[(k + 1) % m]
            gap_len = (b.start - a.end - 1) % n
            gs = (a.end + 1) % n
            interfaces.append(
                _classify_interface(orbit, x, n, t, gs, gap_len, a.phase, b.phase)
            )
    return PhaseSegmentation(
        time=t,
        window_radius=radius,
        cores=cores,
        interfaces=interfaces,
        matched=matched,
        unmatched_cells=unmatched,
        all_cells_window_identified=(unmatched == 0),
    )


def _classify_interface(
    orbit: core.BackgroundOrbit,
    x: int,
    n: int,
    t: int,
    start: int,
    length: int,
    left_phase: int,
    right_phase: int,
) -> InterfaceBand:
    p = orbit.p
    q = (right_phase - left_phase) % p
    lift = principal_lift(q, p)
    if length == 0:
        return InterfaceBand(
            left_phase, right_phase, start, 0, "zero", 0, q, lift
        )
    bg_l = orbit.phase_background_row(n, t, left_phase)
    bg_r = orbit.phase_background_row(n, t, right_phase)
    foreign = 0
    not_right: List[int] = []
    not_left: List[int] = []
    for k in range(length):
        i = (start + k) % n
        v = (x >> i) & 1
        ok_l = ((bg_l >> i) & 1) == v
        ok_r = ((bg_r >> i) & 1) == v
        if not ok_l and not ok_r:
            foreign += 1
        else:
            if not ok_r:
                not_right.append(k)
            if not ok_l:
                not_left.append(k)
    if foreign > 0:
        kind = "third_phase_or_defect"
    elif not_right and not_left and max(not_right) >= min(not_left):
        kind = "nonmonotone_two_phase"
    else:
        kind = "simple"
    return InterfaceBand(
        left_phase=left_phase,
        right_phase=right_phase,
        start=start,
        length=length,
        kind=kind,
        foreign_cells=foreign,
        charge_mod_p=q,
        charge_lift=lift,
        not_right_indices=tuple(not_right),
        not_left_indices=tuple(not_left),
    )


# ---------------------------------------------------------------------------
# Exact minimal cellwise piecewise-vacuum-phase chain
# ---------------------------------------------------------------------------


@dataclass
class PhaseChain:
    """Exact minimal piecewise-vacuum-phase segmentation of a ring row."""

    time: int
    wall_count: int
    segments: List[Tuple[int, int, int, int]]  # (start,end,length,phase)
    phase_sequence: List[int]
    charges: Dict[str, object]


def minimal_phase_chain_segmentation(
    orbit: core.BackgroundOrbit,
    x: int,
    n: int,
    t: int,
    min_nonzero_domain_length: int = 1,
) -> PhaseChain:
    """Exact minimum-wall cellwise piecewise-vacuum-phase segmentation.

    Every cell of the ring is assigned a phase ``phi`` from the declared orbit;
    the objective is the minimum number of cyclic phase transitions (domain
    walls) under the declared outer-hull gauge: outside the bounding hull
    ``[min D_t, max D_t]`` of ``D_t = {i : x[i] != B_t[i]}`` the row is fixed
    to ether phase 0, while inside the hull every cell may take any declared
    vacuum phase that matches its bit.  Every non-zero phase segment must have
    length at least ``min_nonzero_domain_length`` (phase-0 gaps are
    unrestricted).

    The DP is exact over the finite ring and returns one deterministic
    minimizer (ties resolved by smallest final phase and predecessor order).
    """
    p = orbit.p
    b0 = orbit.phase_background_row(n, t, 0)
    diff = x ^ b0
    support = [i for i in range(n) if (diff >> i) & 1]
    if not support:
        return PhaseChain(
            time=t,
            wall_count=0,
            segments=[(0, n - 1, n, 0)],
            phase_sequence=[0],
            charges=check_chain_charges([0], p),
        )
    a, b = support[0], support[-1]
    bgs = [orbit.phase_background_row(n, t, phi) for phi in range(p)]
    # endmax[phi][i] = exclusive maximum j such that x[a..] matches phase phi
    # on [i, j) within [a, b+1].
    endmax = [[a] * (b + 1) for _ in range(p)]
    for phi in range(p):
        row = bgs[phi]
        run = 0
        for i in range(b, a - 1, -1):
            if ((x ^ row) >> i) & 1:
                run = 0
                endmax[phi][i] = i
            else:
                run += 1
                endmax[phi][i] = i + run
    INF = 10**9
    f = [[INF] * p for _ in range(b + 2)]
    par: List[List[Optional[Tuple[int, int]]]] = [
        [None] * p for _ in range(b + 2)
    ]
    # First segment starting at a.
    for phi in range(p):
        maxj = endmax[phi][a] if a <= b else a
        if phi == 0:
            for j in range(a + 1, maxj + 1):
                if 0 < f[j][phi]:
                    f[j][phi] = 0
                    par[j][phi] = (a, 0)
        else:
            jmin = a + min_nonzero_domain_length
            for j in range(jmin, maxj + 1):
                if 1 < f[j][phi]:
                    f[j][phi] = 1
                    par[j][phi] = (a, 0)
    # Transitions between segments of different phases.
    for i in range(a + 1, b + 1):
        for prev in range(p):
            base = f[i][prev]
            if base >= INF:
                continue
            for phi in range(p):
                if phi == prev:
                    continue
                maxj = endmax[phi][i]
                jmin = i + 1 if phi == 0 else i + min_nonzero_domain_length
                if jmin > maxj:
                    continue
                val = base + 1
                for j in range(jmin, maxj + 1):
                    if val < f[j][phi]:
                        f[j][phi] = val
                        par[j][phi] = (i, prev)
    # Close the chain back to outer phase 0 at b+1.
    best = INF
    best_phi = 0
    for phi in range(p):
        base = f[b + 1][phi]
        if base >= INF:
            continue
        total = base + (1 if phi != 0 else 0)
        if total < best:
            best = total
            best_phi = phi
    if best >= INF:
        raise RuntimeError("no valid phase chain inside declared caps")
    # Reconstruct inner segments.
    inner: List[Tuple[int, int, int, int]] = []
    j = b + 1
    phi = best_phi
    while j > a:
        prev_info = par[j][phi]
        if prev_info is None:
            raise RuntimeError("broken DP predecessor")
        i_prev, prev_phi = prev_info
        inner.append((i_prev, j - 1, j - i_prev, phi))
        j = i_prev
        phi = prev_phi
    inner.reverse()
    # Rebuild cyclic segment list including the wrapping outer phase-0 segment.
    full: List[Tuple[int, int, int, int]] = []
    if inner and inner[0][0] > 0:
        full.append((0, inner[0][0] - 1, inner[0][0], 0))
    full.extend(inner)
    if inner and inner[-1][1] < n - 1:
        tail_len = n - 1 - inner[-1][1]
        full.append((inner[-1][1] + 1, n - 1, tail_len, 0))
    if not full:
        full = [(0, n - 1, n, 0)]
    if (
        len(full) > 1
        and full[0][3] == 0
        and full[-1][3] == 0
        and full[0][0] == 0
        and full[-1][1] == n - 1
    ):
        full[0] = (full[-1][0], full[0][1], full[-1][2] + full[0][2], 0)
        full.pop()
    # Normalize cyclic order so the wrapping outer phase-0 segment is first.
    zero_indices = [k for k, seg in enumerate(full) if seg[3] == 0]
    if zero_indices:
        # choose the largest phase-0 segment (wrapping outer background)
        outer = max(zero_indices, key=lambda k: full[k][2])
        full = full[outer:] + full[:outer]
    # Merge adjacent duplicates defensively (phases strictly alternate by DP).
    merged: List[Tuple[int, int, int, int]] = []
    for seg in full:
        if merged and merged[-1][3] == seg[3]:
            merged[-1] = (
                merged[-1][0],
                seg[1],
                merged[-1][2] + seg[2],
                seg[3],
            )
        else:
            merged.append(seg)
    wall_count = len(merged) if len(merged) > 1 else 0
    phase_sequence = [seg[3] for seg in merged]
    charges = check_chain_charges(phase_sequence, p)
    return PhaseChain(
        time=t,
        wall_count=wall_count,
        segments=merged,
        phase_sequence=phase_sequence,
        charges=charges,
    )


# ---------------------------------------------------------------------------
# Gauge / equivalence declarations
# ---------------------------------------------------------------------------


def gauge_transform_phase(phi: int, p: int, spatial_shift: int, temporal_steps: int,
                          signed_shift_s: int) -> int:
    """Declared gauge action on a domain phase coordinate.

    Spatial translation right by ``spatial_shift`` adds ``spatial_shift`` to
    every domain phase; a temporal origin shift by ``temporal_steps`` adds
    ``signed_shift_s * temporal_steps`` to every domain phase.  Charges
    ``phi_right - phi_left`` are invariant under both.
    """
    return (phi + spatial_shift + signed_shift_s * temporal_steps) % p


def canonical_morphism_key(m: Morphism, orbit: core.BackgroundOrbit) -> Dict[str, object]:
    """Gauge-invariant canonical key of a declared morphism.

    Translation and temporal-origin gauges are used to fix the source phase to
    0; reflection is **not** quotiented (Rule 110 is not reflection symmetric).
    """
    source = m.source_phase % orbit.p
    target = (m.target_phase - source) % orbit.p
    return {
        "orbit_p": orbit.p,
        "source_phase_gauge_fixed": 0,
        "target_phase_gauge_fixed": target,
        "charge_mod_p": m.charge_mod,
        "charge_lift": principal_lift(m.charge_mod, orbit.p),
        "velocity": None if m.velocity is None else str(m.velocity),
        "profile": m.profile,
    }


def gauge_invariance_check(orbit: core.BackgroundOrbit) -> Dict[str, object]:
    """Small exact checks that charges and phase differences are gauge invariant."""
    p = orbit.p
    phases = [0, (2 * p) // 7 % p, (-3) % p, (p // 2) % p]
    base = check_chain_charges(phases, p)
    q0 = [x["charge_mod_p"] for x in base["interfaces"]]
    ok_spatial = True
    ok_temporal = True
    for shift in range(p):
        shifted = [(phi + shift) % p for phi in phases]
        qs = [x["charge_mod_p"] for x in check_chain_charges(shifted, p)["interfaces"]]
        if qs != q0:
            ok_spatial = False
    for tau in range(1, orbit.L + 1):
        shifted = [
            gauge_transform_phase(phi, p, 0, tau, orbit.s_signed)
            for phi in phases
        ]
        qs = [x["charge_mod_p"] for x in check_chain_charges(shifted, p)["interfaces"]]
        if qs != q0:
            ok_temporal = False
    return {
        "spatial_translation_charge_invariant": ok_spatial,
        "temporal_origin_charge_invariant": ok_temporal,
        "reflection_quotiented": False,
        "rule_reflection_symmetric": core.rule_reflection_symmetric(orbit.rule),
        "orbit_reflection_invariant": core.orbit_reflection_invariant(orbit),
    }


# ---------------------------------------------------------------------------
# Declared rewrite grammar
# ---------------------------------------------------------------------------


def declared_rewrite_rules(p: int) -> List[RewriteRule]:
    """A small declared collision rewrite grammar over phase endpoint pairs."""
    return [
        RewriteRule(
            name="compose_pair",
            p=p,
            reactants=((0, 8), (8, 0)),
            products=((0, 0),),
        ),
        RewriteRule(
            name="split_pair_witness_charges",
            p=p,
            reactants=((0, 0),),
            products=((0, 8), (8, 0)),
        ),
        RewriteRule(
            name="annihilate_closed_loop",
            p=p,
            reactants=((0, 8), (8, 0)),
            products=(),
        ),
        RewriteRule(
            name="incompatible_endpoint_negative_control",
            p=p,
            reactants=((0, 8), (7, 0)),
            products=((0, 0),),
        ),
    ]


def rewrite_grammar_checks(orbit: core.BackgroundOrbit) -> Dict[str, object]:
    """Exact endpoint-compatibility and charge-balance checks for declared rules."""
    p = orbit.p
    rules = declared_rewrite_rules(p)
    out = []
    for rule in rules:
        out.append(
            {
                "name": rule.name,
                "endpoints_compatible": rule.endpoints_compatible(),
                "charge_balanced": rule.charge_balanced(),
                "valid": rule.valid(),
                "reactant_charge_mod_p": rule.charges()[0],
                "product_charge_mod_p": rule.charges()[1],
            }
        )
    return {
        "rules": out,
        "all_non_negative_valid": all(
            r["valid"] for r in out if "negative_control" not in r["name"]
        ),
        "negative_control_invalid": not [
            r for r in out if "negative_control" in r["name"]
        ][0]["valid"],
    }


# ---------------------------------------------------------------------------
# Reference-free evaluation of a row (domain/interface/morphism description)
# ---------------------------------------------------------------------------


def summarize_segmentation(seg: PhaseSegmentation, p: int) -> Dict[str, object]:
    """Exact summary of a :class:`PhaseSegmentation`."""
    nonzero_cores = [c for c in seg.cores if c.phase != 0]
    gap_kind_counts: Dict[str, int] = {}
    for iface in seg.interfaces:
        gap_kind_counts[iface.kind] = gap_kind_counts.get(iface.kind, 0) + 1
    return {
        "time": seg.time,
        "window_radius": seg.window_radius,
        "core_count": len(seg.cores),
        "nonzero_core_count": len(nonzero_cores),
        "nonzero_core_phases": [c.phase for c in nonzero_cores],
        "nonzero_core_lengths": [c.length for c in nonzero_cores],
        "cores": [
            {
                "phase": c.phase,
                "start": c.start,
                "end": c.end,
                "length": c.length,
            }
            for c in seg.cores
        ],
        "interface_count": len(seg.interfaces),
        "interface_kind_counts": dict(sorted(gap_kind_counts.items())),
        "interfaces": [
            {
                "left_phase": i.left_phase,
                "right_phase": i.right_phase,
                "start": i.start,
                "length": i.length,
                "kind": i.kind,
                "foreign_cells": i.foreign_cells,
                "charge_mod_p": i.charge_mod_p,
                "charge_lift": i.charge_lift,
            }
            for i in seg.interfaces
        ],
        "all_interfaces_simple": bool(seg.interfaces)
        and all(i.kind == "simple" for i in seg.interfaces),
        "unmatched_cells": seg.unmatched_cells,
        "all_cells_window_identified": seg.all_cells_window_identified,
        "charge_balance_mod_p": sum(
            (i.right_phase - i.left_phase) % p for i in seg.interfaces
        )
        % p
        == 0,
    }


# ---------------------------------------------------------------------------
# Axiom/assumption census and small exact model checks
# ---------------------------------------------------------------------------


def assumption_census(orbit: core.BackgroundOrbit) -> List[Dict[str, str]]:
    """Declared axioms, hypotheses, caps and gauge choices of this lane."""
    return [
        {
            "id": "A1-rule",
            "declared": "ECA f_R(l,c,h)=(R>>(4*l+2*c+h))&1; ring cell i bit i, cell 0 leftmost, neighbours i-1,i+1 mod N",
            "scope": "all definitions and certificates",
        },
        {
            "id": "A2-boundary",
            "declared": "finite periodic ring of declared size N; witness N=1120=80*14; reclassification N=980=70*14",
            "scope": "no open/zero-padded line claims",
        },
        {
            "id": "A3-background",
            "declared": (
                "vacuum orbits are rule-derived pure-shift periodic words with "
                f"minimal spatial period p <= {FORMALISM_CAPS['background_p_max']} "
                "and F_R(w)=shift_s(w); selected orbit is maximal-p pure-shift; "
                f"derived ether word={orbit.word!r}, p={orbit.p}, raw s={orbit.s_raw}, "
                f"signed s={orbit.s_signed}, L={orbit.L}"
            ),
            "scope": "non-pure-shift temporal cycles are outside this lane's census",
        },
        {
            "id": "A4-phase-coordinate",
            "declared": "phase phi in Z_p: X_t[i] = w[(i - s t - phi) mod p]; phase displacement Q = phi_right - phi_left (mod p)",
            "scope": "declared spatial phase coordinate at fixed time origin",
        },
        {
            "id": "A5-lift",
            "declared": "principal phase-coordinate lift in (-p/2, p/2]; winding w=(sum lifts)/p is lift-dependent",
            "scope": "mod-p charge balance is invariant; lift/winding reported only with this declared lift",
        },
        {
            "id": "A6-gauge",
            "declared": "gauge group: global spatial translation and temporal origin shift act by adding the same constant to all domain phases; reflection is NOT quotiented for Rule 110",
            "scope": "Rule-110 reflection asymmetry verified exactly; no left-right identification",
        },
        {
            "id": "A7-segmentation",
            "declared": (
                f"window radius {FORMALISM_CAPS['phase_window_radius']} (window length p for p=14); "
                "phase cores are maximal runs of uniquely window-identified phases; "
                "interface bands are gaps between consecutive cores"
            ),
            "scope": "declared window cap; interface band width depends on window radius",
        },
        {
            "id": "A8-wall-chain",
            "declared": (
                "minimal cellwise piecewise-phase chain under outer-hull gauge: "
                "phase 0 fixed outside [min D_t, max D_t], any matching declared "
                f"phase allowed inside; declared caps wall_cap_simple={FORMALISM_CAPS['wall_cap_simple']} "
                f"and wall_cap_bounded={FORMALISM_CAPS['wall_cap_bounded']}"
            ),
            "scope": "exact finite-ring optimum for the declared outer-hull model; caps are declared model bounds",
        },
        {
            "id": "A9-morphism",
            "declared": "particles are morphisms A --p--> B with endpoint-compatible composition; charge adds mod p and lifts add exactly; rewrite grammar checked for charge balance",
            "scope": "no claim that the declared finite rewrite grammar is complete",
        },
        {
            "id": "A10-scope",
            "declared": "Round-13 lane A1 scoping/model milestone: no closure theorem, asymptotic classification, or physical/energy interpretation claimed",
            "scope": "bounded finite exact evidence only",
        },
    ]


def run_small_checks(orbit: core.BackgroundOrbit) -> Dict[str, object]:
    """Exact small checks: canonicalization, gauge, composition, charge balance."""
    p = orbit.p
    n = 4 * p
    checks: Dict[str, object] = {}
    # 1. canonicalization
    canon, offset = core.canonical_rotation(orbit.word)
    checks["canonical_word_is_minimal_rotation"] = canon == orbit.word
    checks["canonical_rotation_offset"] = offset
    checks["word_minimal_period"] = core.minimal_period_word(orbit.word) == p
    checks["background_shift_identity"] = (
        core.int_from_word(core.shift_word(orbit.word, orbit.s_raw))
        == core.step_row(core.int_from_word(orbit.word), p, orbit.rule)
    )
    checks["signed_shift_in_range"] = -p // 2 < orbit.s_signed <= p // 2
    checks["temporal_period_formula"] = orbit.L * core.gcd(orbit.s_raw, p) == p
    # 2. phase formula recurrence on a small ring for several phases/times
    phase_failures = 0
    for phi in range(p):
        row = orbit.phase_background_row(n, 0, phi)
        for t in range(1, 7):
            row = core.step_row(row, n, orbit.rule)
            if row != orbit.phase_background_row(n, t, phi):
                phase_failures += 1
    checks["phase_formula_recurrence_failures"] = phase_failures
    checks["phase_formula_recurrence_ok"] = phase_failures == 0
    # 3. segmentation invariance under spatial translation and charge invariance
    b0 = orbit.phase_background_row(n, 0, 0)
    b_in = orbit.phase_background_row(n, 0, 2)
    mask = interval_mask_small(12, 42, n)
    row = (b0 & ~mask) | (b_in & mask)
    seg0 = phase_core_segmentation(orbit, row, n, 0, radius=min(FORMALISM_CAPS["phase_window_radius"], p // 2))
    base_phases = [c.phase for c in seg0.cores]
    base_charges = [i.charge_mod_p for i in seg0.interfaces]
    trans_ok = True
    for k in range(p):
        shifted = core.shift_row(row, k, n)
        seg_k = phase_core_segmentation(orbit, shifted, n, 0, radius=min(FORMALISM_CAPS["phase_window_radius"], p // 2))
        phases_k = [c.phase for c in seg_k.cores]
        charges_k = [i.charge_mod_p for i in seg_k.interfaces]
        want_phases = [(ph + k) % p for ph in base_phases]
        if sorted(phases_k) != sorted(want_phases) or sorted(charges_k) != sorted(base_charges):
            trans_ok = False
    checks["segmentation_translation_covariant"] = trans_ok
    checks["segmentation_charge_invariant"] = (
        sum(i.charge_mod_p for i in seg0.interfaces) % p == 0
    )
    checks["segmentation_has_two_cores"] = len(seg0.cores) == 2
    # 4. morphism composition / endpoint compatibility / associativity-like checks
    m1 = make_morphism("a", 0, 8, p)
    m2 = make_morphism("b", 8, 5, p)
    m3 = make_morphism("c", 5, 0, p)
    comp12 = compose_morphisms(m1, m2)
    comp23 = compose_morphisms(m2, m3)
    left_assoc = compose_morphisms(compose_morphisms(m1, m2), m3)
    right_assoc = compose_morphisms(m1, compose_morphisms(m2, m3))
    checks["composition_closure"] = (
        comp12.source_phase == 0 and comp12.target_phase == 5
    ) and (left_assoc.source_phase == 0 and left_assoc.target_phase == 0)
    checks["composition_charge_additive"] = (
        comp12.charge_mod == (m1.charge_mod + m2.charge_mod) % p
        and left_assoc.charge_mod
        == (m1.charge_mod + m2.charge_mod + m3.charge_mod) % p
    )
    checks["composition_lift_additive"] = (
        left_assoc.charge_lift == m1.charge_lift + m2.charge_lift + m3.charge_lift
        and right_assoc.charge_lift == left_assoc.charge_lift
    )
    checks["composition_associative_on_charges"] = (
        left_assoc.charge_mod == right_assoc.charge_mod
        and left_assoc.source_phase == right_assoc.source_phase
        and left_assoc.target_phase == right_assoc.target_phase
    )
    incompatible_rejected = False
    try:
        compose_morphisms(make_morphism("x", 0, 3, p), make_morphism("y", 4, 0, p))
    except ValueError:
        incompatible_rejected = True
    checks["incompatible_endpoints_rejected"] = incompatible_rejected
    # 5. charge balance on witness-like declared morphisms and grammar
    wl = make_morphism("w_left", 0, 8, p, velocity=Fraction(-1, 2))
    wr = make_morphism("w_right", 8, 0, p, velocity=Fraction(2, 3))
    closed = compose_morphisms(wl, wr)
    checks["witness_charge_balance_mod_p"] = (
        wl.charge_mod + wr.charge_mod
    ) % p == 0
    checks["witness_charge_lifts_sum_zero"] = wl.charge_lift + wr.charge_lift == 0
    checks["witness_charge_values"] = sorted([wl.charge_mod, wr.charge_mod]) == [6, 8]
    checks["witness_composite_closed_loop"] = (
        closed.source_phase == closed.target_phase and closed.charge_mod == 0
    )
    grammar = rewrite_grammar_checks(orbit)
    checks["rewrite_grammar_all_non_negative_valid"] = grammar["all_non_negative_valid"]
    checks["rewrite_grammar_negative_control_invalid"] = grammar[
        "negative_control_invalid"
    ]
    # 6. reflection declaration
    checks["rule_reflection_symmetric"] = core.rule_reflection_symmetric(orbit.rule)
    checks["orbit_reflection_invariant"] = core.orbit_reflection_invariant(orbit)
    checks["reflection_quotiented"] = False
    gauge = gauge_invariance_check(orbit)
    checks["gauge_invariance"] = gauge
    return checks


def interval_mask_small(start: int, end: int, n: int) -> int:
    """Bitmask for a non-wrapping half-open interval ``[start, end)``."""
    if end <= start:
        raise ValueError("expected non-wrapping interval")
    return ((1 << (end - start)) - 1) << start


def morphism_from_interface_band(
    band: InterfaceBand, p: int, label: Optional[str] = None
) -> Morphism:
    """Convert an extracted interface band into an explicit particle morphism."""
    name = label if label is not None else f"interface_{band.left_phase}_to_{band.right_phase}"
    profile = f"kind={band.kind};length={band.length};foreign={band.foreign_cells}"
    return make_morphism(
        label=name,
        source_phase=band.left_phase,
        target_phase=band.right_phase,
        p=p,
        charge_lift=band.charge_lift,
        profile=profile,
    )


def morphisms_from_segmentation(
    seg: PhaseSegmentation, p: int
) -> List[Morphism]:
    """Deterministic list of interface morphisms for a phase segmentation."""
    return [
        morphism_from_interface_band(band, p, label=f"interface_k{k}")
        for k, band in enumerate(seg.interfaces)
    ]


def segment_spacetime_patch(
    orbit: core.BackgroundOrbit,
    rows: Sequence[int],
    t0: int,
    n: int,
    radius: Optional[int] = None,
    stride: int = 1,
) -> List[PhaseSegmentation]:
    """Phase-segment a spacetime patch ``rows[k]`` at time ``t0 + k*stride``."""
    out: List[PhaseSegmentation] = []
    for k in range(0, len(rows), stride):
        out.append(
            phase_core_segmentation(orbit, rows[k], n, t0 + k * stride, radius)
        )
    return out
