"""Round-13 lane A3 (closure-chemistry): vocabulary closure and product chemistry.

This module implements the iterated closure operator

    P_{n+1} = P_n  union  union_{a,b in P_n} Products(a,b)  union  P3(P_n)

generalised from localised particles to vacuum-phase morphisms
(``A -> B`` domain interfaces, charge ``Q = B - A mod p``) and declared
three-body / interface interactions.  All product experiments run on finite
lines with exact vacuum boundary conditions (see ``core``) and are classified
by an exact piecewise-domain plus defect-template analysis:

* ``annihilation``      : outgoing morphism multiset is empty;
* ``emergent_known``    : outgoing molecules all match known vocabulary;
* ``emergent_new``      : outgoing molecules contain a newly certified molecule;
* ``composite_bound``   : like ``emergent_new`` with new width > max input width;
* ``domain_interface``  : outcome carries persistent vacuum-phase domains /
                          interface morphisms (known or new);
* ``unresolved``        : residual or chain cannot be certified within caps;
* ``foreign``           : configuration leaves declared window / caps.

Evidence is exact integer / boolean / rational arithmetic plus SHA-256 over
canonical serialisations.  Every cap is explicit in the caller's ``caps`` dict.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import core

# Default lane caps.  All searches are bounded by these numbers.
DEFAULT_CAPS = {
    # vacuum / background cap
    "background_p_max_primary": 14,
    "background_p_max_panel": 8,
    # discovery line
    "line_n": 320,
    "line_center": 160,
    "line_margin": 40,
    "discovery_horizon": 80,
    "discovery_t0_max": 15,
    "discovery_min_checks": 15,
    "molecule_seed_len_max": 6,
    "interface_seed_len_max": 2,
    # alignment search
    "align_horizon": 32,
    "align_min_checks": 12,
    # product experiments
    "product_n": 640,
    "product_center": 320,
    "product_margin": 60,
    "product_horizon": 220,
    "product_min_gap": 6,
    "product_q_max": 30,
    "product_min_checks": 12,
    "product_rigid_window": 60,
    "switch_penalty": 4,
    "min_domain_len": 8,
    "max_chain_interfaces": 5,
    "chain_window": 36,
    "chain_kinematics_min_checks": 12,
    "chain_min_domain_len": 4,
    "chain_cost_cap": 16,
    "chain_assign_radius": 24,
    "unknown_gap_split": 6,
    "width_cap": 40,
    "interface_width_cap": 20,
    # reinjection
    "reinject_n": 320,
    "reinject_center": 160,
    "reinject_margin": 40,
    "reinject_horizon": 80,
    "reinject_t0_max": 0,
    # q cap for raw discovery
    "q_max": 10,
    # closure loop
    "max_rounds": 3,
    "max_species": 48,
    "max_product_experiments_per_round": 900,
    "max_decompose_nodes": 4000,
    # reflection is not a declared symmetry of Rule 110 (Round 11 refuted it)
    "reflection_allowed": False,
}


# ---------------------------------------------------------------------------
# Registry of morphism species
# ---------------------------------------------------------------------------


class SpeciesRegistry:
    """Deterministic vocabulary of molecules and domain interfaces."""

    def __init__(self, rule: int, background: Dict, line: core.LineBackground):
        self.rule = rule
        self.background = background
        self.line = line
        self.species: List[Dict] = []
        self.key_to_idx: Dict[Tuple, int] = {}
        self.id_to_idx: Dict[str, int] = {}
        self.align_sets: List[Set[Tuple[int, int]]] = []
        self.origin: List[str] = []
        self.first_round: List[int] = []
        self.provenance: List[Optional[Dict]] = []

    def add_species(
        self,
        species: Dict,
        origin: str,
        round_index: int,
        provenance: Optional[Dict],
        align_horizon: int,
        align_min_checks: int,
        align_margin: int,
    ) -> int:
        key = core.species_canonical_key(species)
        if key in self.key_to_idx:
            idx = self.key_to_idx[key]
            if provenance is not None:
                self.provenance[idx].setdefault("additional_origins", []).append(provenance)
            return idx
        entry = core.register_species({}, self.rule, self.background, species)
        if entry["kind"] == "molecule":
            aligns = core.compute_molecule_alignments(
                entry, self.line, align_horizon, align_min_checks, align_margin
            )
        else:
            aligns = core.compute_interface_alignments(
                entry, self.line, align_horizon, align_min_checks, align_margin
            )
        entry["alignments"] = aligns
        entry["origin"] = origin
        entry["round_first_seen"] = round_index
        entry["provenance"] = provenance
        idx = len(self.species)
        self.species.append(entry)
        self.key_to_idx[key] = idx
        self.id_to_idx[entry["canonical_id"]] = idx
        self.align_sets.append({(int(u), int(a)) for u, a in aligns})
        self.origin.append(origin)
        self.first_round.append(round_index)
        self.provenance.append(provenance)
        return idx

    def molecule_indices(self) -> List[int]:
        return [i for i, sp in enumerate(self.species) if sp["kind"] == "molecule"]

    def interface_indices(self) -> List[int]:
        return [i for i, sp in enumerate(self.species) if sp["kind"] == "interface"]

    def summary(self) -> Dict:
        mols = self.molecule_indices()
        ifs = self.interface_indices()
        return {
            "species_total": len(self.species),
            "molecules": len(mols),
            "interfaces": len(ifs),
            "elementary": sum(1 for o in self.origin if o == "seed"),
            "composite": sum(1 for o in self.origin if o != "seed"),
            "max_molecule_width": max((self.species[i]["width"] for i in mols), default=0),
            "max_interface_width": max((self.species[i]["width"] for i in ifs), default=0),
            "interface_charges": sorted({self.species[i]["charge"] for i in ifs}),
            "molecule_velocities": sorted(
                {self.species[i]["reduced_velocity"]["string"] for i in mols}
            ),
            "interface_velocities": sorted(
                {self.species[i]["reduced_velocity"]["string"] for i in ifs}
            ),
        }


# ---------------------------------------------------------------------------
# Token layout: compose any sequence of molecules and interfaces on a line
# ---------------------------------------------------------------------------


def build_token_layout(
    line: core.LineBackground,
    tokens: Sequence[Dict],
    gap: int,
    margin: int,
) -> Dict:
    """Build an exact finite-line row for a declared sequence of morphisms.

    Each token has ``kind`` (``molecule`` or ``interface``), ``species`` (a
    registry species entry), ``u`` and ``a`` (a valid alignment temporal phase
    and anchor/cut residue).  Tokens are placed left to right in the given
    order.  An interface changes the cumulative vacuum phase by its charge; a
    molecule stays inside the current vacuum domain.  Placement residues follow
    the exact gauge relation

        interface cut residue = a + phi_left   (mod p)
        molecule anchor residue = a + phi      (mod p)

    where ``phi_left`` is the cumulative phase before the token and ``phi`` the
    phase of the containing domain.
    """
    p = line.p
    n = line.n
    center = line.center
    # Estimate span to centre the whole layout.
    widths = [max(1, int(tok["species"]["width"])) for tok in tokens]
    span = sum(widths) + gap * max(0, len(tokens) - 1)
    cursor = center - span // 2
    cum_phase = 0
    phases: List[int] = [0]
    interface_cuts: List[int] = []
    placed: List[Dict] = []
    defect_masks: List[Tuple[int, int]] = []
    for tok in tokens:
        species = tok["species"]
        kind = tok["kind"]
        if kind == "interface":
            if int(species["charge"]) % p == 0:
                raise ValueError("interface must have non-zero charge")
            res = (int(tok["a"]) + cum_phase) % p
            pos = _next_with_residue(cursor, res, p)
            mask = core.shape_mask(species["shape_cycle"][int(tok["u"])])
            defect_masks.append((pos, mask))
            interface_cuts.append(pos)
            placed.append(
                {
                    "kind": "interface",
                    "species_idx": tok.get("species_idx"),
                    "u": int(tok["u"]),
                    "a": int(tok["a"]),
                    "position": pos,
                    "left_phase": cum_phase,
                    "charge": int(species["charge"]),
                    "width": int(species["width"]),
                }
            )
            cum_phase = (cum_phase + int(species["charge"])) % p
            phases.append(cum_phase)
            cursor = pos + max(1, int(species["width"])) + gap
        elif kind == "molecule":
            res = (int(tok["a"]) + cum_phase) % p
            pos = _next_with_residue(cursor, res, p)
            mask = core.shape_mask(species["shape_cycle"][int(tok["u"])])
            defect_masks.append((pos, mask))
            placed.append(
                {
                    "kind": "molecule",
                    "species_idx": tok.get("species_idx"),
                    "u": int(tok["u"]),
                    "a": int(tok["a"]),
                    "position": pos,
                    "domain_phase": cum_phase,
                    "width": int(species["width"]),
                }
            )
            cursor = pos + max(1, int(species["width"])) + gap
        else:
            raise ValueError(f"unknown token kind {kind!r}")
    if not tokens:
        return {"row": line.phase_row_int(0), "total_charge": 0, "cuts": [], "placed": [], "phases": [0]}
    # Check margins.
    if interface_cuts and (min(interface_cuts) < margin or max(interface_cuts) > n - margin):
        return {
            "row": None,
            "total_charge": cum_phase,
            "cuts": interface_cuts,
            "placed": placed,
            "phases": phases,
            "layout_failure": "interface_cut_outside_margin",
        }
    for tok in placed:
        if tok["position"] < margin or tok["position"] > n - margin:
            return {
                "row": None,
                "total_charge": cum_phase,
                "cuts": interface_cuts,
                "placed": placed,
                "phases": phases,
                "layout_failure": "token_outside_margin",
            }
    full_cuts = [0] + interface_cuts + [n]
    row = line.piecewise_row(phases, full_cuts)
    for pos, mask in defect_masks:
        row ^= (mask << pos) & line.mask
    return {
        "row": row,
        "total_charge": cum_phase,
        "cuts": interface_cuts,
        "placed": placed,
        "phases": phases,
    }


def _next_with_residue(cursor: int, residue: int, p: int) -> int:
    pos = cursor + ((residue - cursor) % p)
    return pos


# ---------------------------------------------------------------------------
# Exact piecewise phase segmentation and fixed-sequence cut fitting
# ---------------------------------------------------------------------------


def segment_row_variational(
    line: core.LineBackground,
    x: int,
    t: int,
    left_phase_t: int,
    right_phase_t: int,
    margin: int,
    switch_penalty: int,
    min_domain_len: int,
) -> Optional[Dict]:
    """Variational phase segmentation of the interior of row ``x`` at time ``t``.

    Dynamic program over cells and absolute vacuum phases with a fixed switch
    penalty; start phase is forced to ``left_phase_t`` and end phase to
    ``right_phase_t``.  Interior runs shorter than ``min_domain_len`` are merged
    into the adjacent segment with lower mismatch cost.  Returns the phase
    sequence and final cuts from exact fixed-sequence DP.
    """
    p = line.p
    a = margin
    b = line.n - margin
    M = b - a
    if M <= 0:
        return None
    INF = 10 ** 9
    # Match cost table: cost[m][phi]
    cost = [[1] * p for _ in range(M)]
    for m in range(M):
        i = a + m
        bit = (x >> i) & 1
        row_costs = cost[m]
        for phi in range(p):
            if bit == line.phase_bit(phi, i):
                row_costs[phi] = 0
    # DP
    dp = [INF] * p
    dp[left_phase_t % p] = cost[0][left_phase_t % p]
    backs: List[List[int]] = [[-1] * p]
    for m in range(1, M):
        # min1, argmin1, min2 over dp
        min1 = INF
        arg1 = -1
        min2 = INF
        for phi in range(p):
            v = dp[phi]
            if v < min1:
                min2 = min1
                min1 = v
                arg1 = phi
            elif v < min2:
                min2 = v
        newdp = [INF] * p
        prevrow = [0] * p
        cm = cost[m]
        for phi in range(p):
            other = min2 if phi == arg1 else min1
            argother = -1
            if other < INF:
                # recover an argmin != phi if switching
                if phi != arg1 and arg1 >= 0:
                    argother = arg1
                else:
                    # find argmin among states != phi
                    best_o = INF
                    bo = -1
                    for psi in range(p):
                        if psi != phi and dp[psi] < best_o:
                            best_o = dp[psi]
                            bo = psi
                    argother = bo
            stay = dp[phi]
            switch = other + switch_penalty if other < INF else INF
            if stay <= switch:
                newdp[phi] = cm[phi] + stay
                prevrow[phi] = phi
            else:
                newdp[phi] = cm[phi] + switch
                prevrow[phi] = argother if argother >= 0 else phi
        dp = newdp
        backs.append(prevrow)
    end_phi = right_phase_t % p
    total_cost = dp[end_phi]
    if total_cost >= INF:
        return None
    # Backtrack cell phases
    cell_phases = [0] * M
    phi = end_phi
    for m in range(M - 1, -1, -1):
        cell_phases[m] = phi
        if m > 0:
            phi = backs[m][phi]
    # Compress into runs
    runs: List[List[int]] = []  # [length, phase]
    for ph in cell_phases:
        if runs and runs[-1][1] == ph:
            runs[-1][0] += 1
        else:
            runs.append([1, ph])
    # Merge interior short runs into the better adjacent neighbour
    changed = True
    while changed:
        changed = False
        for idx in range(1, len(runs) - 1):
            length, ph = runs[idx]
            if length >= min_domain_len:
                continue
            left_ph = runs[idx - 1][1]
            right_ph = runs[idx + 1][1]
            # compute mismatch cost of replacing this run by left/right phase
            start = a + sum(r[0] for r in runs[:idx])
            c_left = sum(
                cost[start - a + k][left_ph] for k in range(length)
            )
            c_right = sum(
                cost[start - a + k][right_ph] for k in range(length)
            )
            target = left_ph if c_left <= c_right else right_ph
            runs[idx - 1][0] += length
            del runs[idx]
            # merge with right if same
            if idx < len(runs) - 1 and runs[idx - 1][1] == runs[idx][1]:
                runs[idx - 1][0] += runs[idx][0]
                del runs[idx]
            changed = True
            break
    phases_seq = [r[1] for r in runs]
    # Collapse adjacent equal phases (possible after merges)
    merged: List[int] = []
    for ph in phases_seq:
        if merged and merged[-1] == ph:
            continue
        merged.append(ph)
    phases_seq = merged
    fit = fit_cuts_fixed(line, x, t, phases_seq, margin)
    if fit is None:
        return None
    return {
        "phases": phases_seq,
        "cuts": fit["cuts"],
        "cost": fit["cost"],
        "mismatch_mask": fit["mismatch_mask"],
        "variational_cost": total_cost,
    }


def fit_cuts_fixed(
    line: core.LineBackground,
    x: int,
    t: int,
    phases_abs: Sequence[int],
    margin: int,
) -> Optional[Dict]:
    """Exact minimal-mismatch cuts for a fixed absolute phase sequence.

    Uses prefix mismatch sums and a prefix-minimum DP so that fitting a
    ``k``-phase sequence over ``M`` interior cells is ``O(k M)``.
    """
    p = line.p
    k = len(phases_abs)
    if k == 0:
        return None
    a = margin
    b = line.n - margin
    M = b - a
    if M < k:
        return None
    prefs: List[List[int]] = []
    for ph in phases_abs:
        pref = [0] * (M + 1)
        for m in range(M):
            i = a + m
            bit = (x >> i) & 1
            pref[m + 1] = pref[m] + (0 if bit == line.phase_bit(ph, i) else 1)
        prefs.append(pref)
    INF = 10 ** 9
    dp = [INF] * (M + 1)
    dp[0] = 0
    backs: List[List[int]] = []
    for j in range(k):
        pref = prefs[j]
        ndp = [INF] * (M + 1)
        back = [-1] * (M + 1)
        best_val = INF
        best_i = -1
        for m in range(j + 1, M + 1):
            i = m - 1
            if dp[i] < INF:
                v = dp[i] - pref[i]
                if v < best_val:
                    best_val = v
                    best_i = i
            if best_i >= 0:
                ndp[m] = pref[m] + best_val
                back[m] = best_i
        dp = ndp
        backs.append(back)
    if dp[M] >= INF:
        return None
    cost = dp[M]
    # Reconstruct internal cuts
    cuts: List[int] = []
    m = M
    for j in range(k - 1, -1, -1):
        m = backs[j][m]
        if m < 0:
            return None
        if j > 0:
            cuts.append(a + m)
    cuts = cuts[::-1]
    full_cuts = [0] + cuts + [line.n]
    piece = line.piecewise_row(phases_abs, full_cuts)
    interior_mask = line.interior_mask(margin)
    mismatch = (x ^ piece) & interior_mask
    if mismatch.bit_count() != cost:
        # Exact consistency check; never silently continue on a mismatch.
        return None
    return {
        "cuts": cuts,
        "cost": cost,
        "mismatch_mask": mismatch,
        "full_cuts": full_cuts,
    }


# ---------------------------------------------------------------------------
# Outcome classification
# ---------------------------------------------------------------------------


def _element_multiset(indices: Sequence[int], registry: SpeciesRegistry) -> List[str]:
    return sorted(registry.species[i]["canonical_id"] for i in indices)


def _charge_sum(indices: Sequence[int], registry: SpeciesRegistry) -> int:
    return sum(int(registry.species[i]["charge"]) for i in indices) % registry.background["p"]


def _self_constructing_witness(
    incoming_indices: Sequence[int],
    outgoing_indices: Sequence[int],
    outgoing_new_indices: Sequence[int],
    registry: SpeciesRegistry,
) -> Optional[Dict]:
    """Detect a bounded self-construction / net-production witness.

    Declared witness: the outgoing multiset contains some incoming species with
    multiplicity strictly larger than its incoming multiplicity (a species is
    created in excess of its consumption), or the outgoing multiset strictly
    contains the incoming one with at least one extra non-vacuum object.
    """
    in_counts: Dict[int, int] = {}
    out_counts: Dict[int, int] = {}
    for i in incoming_indices:
        in_counts[i] = in_counts.get(i, 0) + 1
    for i in outgoing_indices:
        out_counts[i] = out_counts.get(i, 0) + 1
    increased = [
        registry.species[i]["canonical_id"]
        for i, c in out_counts.items()
        if in_counts.get(i, 0) > 0 and c > in_counts[i]
    ]
    if increased:
        return {
            "kind": "species_multiplied",
            "species_ids": sorted(increased),
            "incoming_counts": {registry.species[i]["canonical_id"]: c for i, c in in_counts.items()},
            "outgoing_counts": {registry.species[i]["canonical_id"]: c for i, c in out_counts.items()},
        }
    if len(outgoing_indices) > len(incoming_indices) and all(
        out_counts.get(i, 0) >= c for i, c in in_counts.items()
    ):
        return {
            "kind": "strict_superset_production",
            "incoming_counts": {registry.species[i]["canonical_id"]: c for i, c in in_counts.items()},
            "outgoing_counts": {registry.species[i]["canonical_id"]: c for i, c in out_counts.items()},
        }
    return None


def _certify_molecule_segment(
    seg_offsets: Sequence[int],
    anchor_abs: int,
    background_phase_t: int,
    background: Dict,
    rule: int,
    registry: SpeciesRegistry,
    caps: Dict,
    provenance: Dict,
    round_index: int,
) -> Optional[Dict]:
    """Re-inject an extracted localised molecule segment on a fresh line.

    The segment defect is placed at time 0 on a fresh line with phase-0 vacuum
    on both sides after translating absolute phases by ``-background_phase_t``.
    Returns ``{"known": idx, "new_sig": sig, "canonical_key": key}`` or None if
    the segment is not rigid within caps.
    """
    p = background["p"]
    fresh_line = core.LineBackground(
        rule, background, caps["reinject_n"], caps["reinject_center"]
    )
    mask = 0
    for off in seg_offsets:
        mask |= 1 << off
    residue = (anchor_abs - background_phase_t) % p
    anchor = core._place_anchor(fresh_line.center, residue, p)
    x = fresh_line.phase_row_int(0) ^ ((mask << anchor) & fresh_line.mask)
    rows = fresh_line.simulate(x, 0, 0, caps["reinject_horizon"])
    det = core.detect_rigid_line(
        rows,
        fresh_line.n,
        p,
        fresh_line.s,
        q_max=caps["product_q_max"],
        min_checks=caps["product_min_checks"],
        margin=caps["reinject_margin"],
        t0_max=caps["reinject_t0_max"],
    )
    if det is None:
        return None
    sig = core.molecule_signature(rows, det, fresh_line, 0, caps["reinject_margin"])
    if sig is None or sig["width"] > caps["width_cap"]:
        return None
    key = core.species_canonical_key(sig)
    if key in registry.key_to_idx:
        return {"known": registry.key_to_idx[key], "new_sig": None, "canonical_key": key}
    return {"known": None, "new_sig": sig, "canonical_key": key, "provenance": provenance}


def _certify_interface_boundary(
    offsets: Sequence[int],
    cut_abs: int,
    left_phase_abs: int,
    right_phase_abs: int,
    background: Dict,
    rule: int,
    registry: SpeciesRegistry,
    caps: Dict,
    provenance: Dict,
    round_index: int,
) -> Optional[Dict]:
    """Re-inject an extracted domain-interface boundary on a fresh line."""
    p = background["p"]
    delta = (right_phase_abs - left_phase_abs) % p
    if delta == 0:
        return None
    fresh_line = core.LineBackground(
        rule, background, caps["reinject_n"], caps["reinject_center"]
    )
    residue = (cut_abs - left_phase_abs) % p
    cut = core._place_anchor(fresh_line.center, residue, p)
    x = fresh_line.two_phase_row(0, delta, cut)
    for off in offsets:
        idx = cut + int(off)
        if idx < 0 or idx >= fresh_line.n:
            return None
        x ^= 1 << idx
    rows = fresh_line.simulate(x, 0, delta, caps["reinject_horizon"])
    det = core.detect_rigid_line(
        rows,
        fresh_line.n,
        p,
        fresh_line.s,
        q_max=caps["product_q_max"],
        min_checks=caps["product_min_checks"],
        margin=caps["reinject_margin"],
        t0_max=caps["reinject_t0_max"],
    )
    if det is None:
        return None
    sig = core.interface_signature(rows, det, fresh_line, delta, 0, caps["reinject_margin"])
    if sig is None or sig["width"] > caps["interface_width_cap"]:
        return None
    key = core.species_canonical_key(sig)
    if key in registry.key_to_idx:
        return {"known": registry.key_to_idx[key], "new_sig": None, "canonical_key": key}
    return {"known": None, "new_sig": sig, "canonical_key": key, "provenance": provenance}


def _classify_molecule_outcome(
    rows: List[int],
    line: core.LineBackground,
    registry: SpeciesRegistry,
    incoming_indices: Sequence[int],
    caps: Dict,
    T: int,
    margin: int,
    left_phase_T: int,
    provenance_base: Dict,
    round_index: int,
) -> Dict:
    p = line.p
    n = line.n
    interior_mask = line.interior_mask(margin)
    xT = rows[T]
    D_T = (xT ^ line.phase_row_int(left_phase_T)) & interior_mask
    if D_T == 0:
        return {
            "outcome_class": "annihilation",
            "outgoing_indices": [],
            "new_species_indices": [],
            "objects": [],
            "residual": {"defect_cells": 0},
        }
    cells = [i for i in range(margin, n - margin) if (D_T >> i) & 1]
    # Candidate matches of known molecule templates with exact alignment residue.
    matches_by_offset: Dict[int, List[Tuple[int, int, int, int, int]]] = {}
    for si in registry.molecule_indices():
        sp = registry.species[si]
        w = sp["width"]
        for u in range(sp["q"]):
            mask = core.shape_mask(sp["shape_cycle"][u])
            residues = {a for (uu, a) in registry.align_sets[si] if uu == u}
            if not residues:
                continue
            for o in cells:
                if (o - left_phase_T) % p not in residues:
                    continue
                if ((D_T >> o) & ((1 << w) - 1)) == mask:
                    matches_by_offset.setdefault(o, []).append((si, u, o, mask, w))
    gap_split = caps["unknown_gap_split"]
    max_nodes = caps["max_decompose_nodes"]
    width_cap = caps["width_cap"]
    nodes = [0]

    def peel(rem: int) -> Optional[List[Dict]]:
        nodes[0] += 1
        if nodes[0] > max_nodes:
            return None
        if rem == 0:
            return []
        o = core.first_set_bit(rem)
        cands = sorted(
            matches_by_offset.get(o, []),
            key=lambda t: (-t[3].bit_count(), t[0], t[1]),
        )
        for si, u, off, mask, w in cands:
            mm = mask << off
            if (mm & rem) == mm:
                sub = peel(rem & ~mm)
                if sub is not None:
                    return [{"type": "known", "species_idx": si, "u": u, "offset": off}] + sub
        # Try extracting an unknown localised segment starting at o.
        end = None
        limit = min(n - margin, o + width_cap + gap_split + 1)
        for j in range(o + 1, limit + 1):
            if j + gap_split <= n - margin and all(
                ((rem >> k) & 1) == 0 for k in range(j, j + gap_split)
            ):
                end = j
                break
        if end is None:
            if all(((rem >> k) & 1) == 0 for k in range(o + 1, n - margin)):
                end = n - margin
        if end is None:
            return None
        seg_mask = rem & (((1 << (end - o)) - 1) << o)
        if seg_mask == 0 or (end - o) > width_cap:
            return None
        offsets = [k - o for k in range(o, end) if (seg_mask >> k) & 1]
        sub = peel(rem & ~seg_mask)
        if sub is not None:
            return [
                {
                    "type": "unknown",
                    "offset": o,
                    "offsets": offsets,
                    "width": end - o,
                }
            ] + sub
        return None

    objects = peel(D_T)
    if objects is None:
        return {
            "outcome_class": "unresolved",
            "outgoing_indices": [],
            "new_species_indices": [],
            "objects": [],
            "residual": {
                "defect_cells": len(cells),
                "span": (max(cells) - min(cells) + 1) if cells else 0,
                "reason": "peel_failed",
            },
        }
    outgoing_indices: List[int] = []
    new_species_indices: List[int] = []
    certified_objects: List[Dict] = []
    pending_objects: List[Dict] = []
    for obj in objects:
        if obj["type"] == "known":
            pending_objects.append(
                {
                    "kind": "known",
                    "species_idx": obj["species_idx"],
                    "u": obj["u"],
                    "offset": obj["offset"],
                }
            )
        else:
            cert = _certify_molecule_segment(
                obj["offsets"],
                obj["offset"],
                left_phase_T,
                registry.background,
                registry.rule,
                registry,
                caps,
                {
                    **provenance_base,
                    "reinjection": "molecule_segment",
                    "segment_offsets": list(obj["offsets"]),
                },
                round_index,
            )
            if cert is None:
                return {
                    "outcome_class": "unresolved",
                    "outgoing_indices": [],
                    "new_species_indices": [],
                    "objects": certified_objects,
                    "residual": {
                        "defect_cells": len(cells),
                        "span": (max(cells) - min(cells) + 1) if cells else 0,
                        "reason": "unknown_segment_not_rigid",
                        "segment_width": obj["width"],
                    },
                }
            pending_objects.append(
                {
                    "kind": "cert",
                    "cert": cert,
                    "offset": obj["offset"],
                    "width": obj["width"],
                }
            )
    # All objects certified: commit any new species and build outgoing list.
    for pobj in pending_objects:
        if pobj["kind"] == "known":
            si = pobj["species_idx"]
            outgoing_indices.append(si)
            certified_objects.append(
                {
                    "kind": "molecule",
                    "species_id": registry.species[si]["canonical_id"],
                    "status": "known",
                    "offset": pobj["offset"],
                    "shape_phase": pobj["u"],
                }
            )
            continue
        cert = pobj["cert"]
        if cert["known"] is not None:
            si = cert["known"]
            outgoing_indices.append(si)
            certified_objects.append(
                {
                    "kind": "molecule",
                    "species_id": registry.species[si]["canonical_id"],
                    "status": "known",
                    "offset": pobj["offset"],
                }
            )
        else:
            si = registry.add_species(
                cert["new_sig"],
                origin="collision",
                round_index=round_index,
                provenance=cert.get("provenance", provenance_base),
                align_horizon=caps["align_horizon"],
                align_min_checks=caps["align_min_checks"],
                align_margin=caps["reinject_margin"],
            )
            outgoing_indices.append(si)
            new_species_indices.append(si)
            certified_objects.append(
                {
                    "kind": "molecule",
                    "species_id": registry.species[si]["canonical_id"],
                    "status": "new",
                    "offset": pobj["offset"],
                    "width": pobj["width"],
                }
            )
    # Classification
    incoming_widths = [registry.species[i]["width"] for i in incoming_indices]
    max_in_width = max(incoming_widths) if incoming_widths else 0
    new_widths = [registry.species[i]["width"] for i in new_species_indices]
    if not outgoing_indices:
        outcome_class = "annihilation"
    elif new_species_indices:
        if max(new_widths) > max_in_width:
            outcome_class = "composite_bound"
        else:
            outcome_class = "emergent_new"
    else:
        outcome_class = "emergent_known"
    witness = _self_constructing_witness(
        incoming_indices, outgoing_indices, new_species_indices, registry
    )
    return {
        "outcome_class": outcome_class,
        "outgoing_indices": outgoing_indices,
        "new_species_indices": new_species_indices,
        "objects": certified_objects,
        "residual": {"defect_cells": len(cells)},
        "self_constructing": witness,
    }


def _classify_chain_outcome(
    rows: List[int],
    line: core.LineBackground,
    registry: SpeciesRegistry,
    incoming_indices: Sequence[int],
    caps: Dict,
    T: int,
    margin: int,
    phases_T: Sequence[int],
    left_phase_T: int,
    right_phase_T: int,
    provenance_base: Dict,
    round_index: int,
) -> Dict:
    p = line.p
    s = line.s
    n = line.n
    rels = [(int(ph) - left_phase_T) % p for ph in phases_T]
    if rels[0] != 0:
        return {
            "outcome_class": "unresolved",
            "outgoing_indices": [],
            "new_species_indices": [],
            "objects": [],
            "residual": {"reason": "chain_phase_start_mismatch", "rels": rels},
        }
    k = len(rels) - 1
    if k < 1 or k > caps["max_chain_interfaces"]:
        return {
            "outcome_class": "unresolved",
            "outgoing_indices": [],
            "new_species_indices": [],
            "objects": [],
            "residual": {"reason": "chain_length_out_of_caps", "interfaces": k},
        }
    # The final relative phase must equal the incoming charge sum.
    incoming_charge = _charge_sum(incoming_indices, registry)
    if rels[-1] != incoming_charge:
        return {
            "outcome_class": "unresolved",
            "outgoing_indices": [],
            "new_species_indices": [],
            "objects": [],
            "residual": {
                "reason": "chain_total_charge_mismatch",
                "rels": rels,
                "incoming_charge": incoming_charge,
            },
        }
    chain_window = min(caps["chain_window"], T // 2)
    t_start = T - chain_window
    cuts_by_t: Dict[int, List[int]] = {}
    costs_by_t: Dict[int, int] = {}
    mismatches_by_t: Dict[int, int] = {}
    for t in range(t_start, T + 1):
        A_t = (s * t) % p
        phases_t = [(A_t + rel) % p for rel in rels]
        fit = fit_cuts_fixed(line, rows[t], t, phases_t, margin)
        if fit is None:
            return {
                "outcome_class": "unresolved",
                "outgoing_indices": [],
                "new_species_indices": [],
                "objects": [],
                "residual": {"reason": "chain_cut_fit_failed", "t": t},
            }
        if fit["cost"] > caps["chain_cost_cap"]:
            return {
                "outcome_class": "unresolved",
                "outgoing_indices": [],
                "new_species_indices": [],
                "objects": [],
                "residual": {
                    "reason": "chain_cost_above_cap",
                    "t": t,
                    "cost": fit["cost"],
                },
            }
        cuts = fit["cuts"]
        if len(cuts) != k:
            return {
                "outcome_class": "unresolved",
                "outgoing_indices": [],
                "new_species_indices": [],
                "objects": [],
                "residual": {"reason": "chain_cut_count", "t": t},
            }
        # Check domain lengths in the interior.
        bounds = [margin] + cuts + [n - margin]
        if any(bounds[j + 1] - bounds[j] < caps["chain_min_domain_len"] for j in range(k + 1)):
            # Middle domains may momentarily be small early in the window; use
            # only the final time as the hard requirement.
            if t == T:
                return {
                    "outcome_class": "unresolved",
                    "outgoing_indices": [],
                    "new_species_indices": [],
                    "objects": [],
                    "residual": {"reason": "chain_domain_too_short", "t": t},
                }
        cuts_by_t[t] = cuts
        costs_by_t[t] = fit["cost"]
        mismatches_by_t[t] = fit["mismatch_mask"]
    if T not in cuts_by_t:
        return {
            "outcome_class": "unresolved",
            "outgoing_indices": [],
            "new_species_indices": [],
            "objects": [],
            "residual": {"reason": "chain_no_final_fit"},
        }
    final_cuts = cuts_by_t[T]
    final_mismatch = mismatches_by_t[T]
    # Assign final mismatch cells to nearest cut (must be near a cut).
    mismatch_cells = [
        i for i in range(margin, n - margin) if (final_mismatch >> i) & 1
    ]
    assigned: List[List[int]] = [[] for _ in range(k)]
    for cell in mismatch_cells:
        j = min(range(k), key=lambda jj: abs(cell - final_cuts[jj]))
        if abs(cell - final_cuts[j]) > caps["chain_assign_radius"]:
            return {
                "outcome_class": "unresolved",
                "outgoing_indices": [],
                "new_species_indices": [],
                "objects": [],
                "residual": {"reason": "chain_mismatch_far_from_cuts", "cell": cell},
            }
        assigned[j].append(cell - final_cuts[j])
    outgoing_indices: List[int] = []
    new_species_indices: List[int] = []
    certified: List[Dict] = []
    pending_bounds: List[Dict] = []
    for j in range(k):
        left_phase = (left_phase_T + rels[j]) % p
        right_phase = (left_phase_T + rels[j + 1]) % p
        cert = _certify_interface_boundary(
            assigned[j],
            final_cuts[j],
            left_phase,
            right_phase,
            registry.background,
            registry.rule,
            registry,
            caps,
            {
                **provenance_base,
                "reinjection": "interface_boundary",
                "boundary_index": j,
                "support_offsets": sorted(assigned[j]),
            },
            round_index,
        )
        if cert is None:
            return {
                "outcome_class": "unresolved",
                "outgoing_indices": [],
                "new_species_indices": [],
                "objects": certified,
                "residual": {
                    "reason": "interface_boundary_not_rigid",
                    "boundary_index": j,
                    "delta": (right_phase - left_phase) % p,
                },
            }
        if cert["known"] is not None:
            q_sp = registry.species[cert["known"]]["q"]
            e_sp = registry.species[cert["known"]]["e"]
            species_id = registry.species[cert["known"]]["canonical_id"]
        else:
            q_sp = int(cert["new_sig"]["q"])
            e_sp = int(cert["new_sig"]["e"])
            species_id = None
        # Cross-check the certified species' kinematics on the observed cuts.
        valid_checks = 0
        max_valid_checks = 0
        available_checks = T - t_start - q_sp + 1
        kinematics_checked = available_checks > 0
        if kinematics_checked:
            for t in range(t_start, T - q_sp + 1):
                if t in cuts_by_t and (t + q_sp) in cuts_by_t:
                    if cuts_by_t[t + q_sp][j] - cuts_by_t[t][j] == e_sp:
                        valid_checks += 1
                        max_valid_checks = max(max_valid_checks, valid_checks)
                    else:
                        valid_checks = 0
            needed_checks = min(caps["chain_kinematics_min_checks"], available_checks)
        else:
            needed_checks = 0
        if max_valid_checks < needed_checks:
            return {
                "outcome_class": "unresolved",
                "outgoing_indices": [],
                "new_species_indices": [],
                "objects": certified,
                "residual": {
                    "reason": "interface_kinematics_mismatch",
                    "boundary_index": j,
                    "species_id": species_id,
                    "max_consecutive_checks": max_valid_checks,
                },
            }
        pending_bounds.append(
            {
                "cert": cert,
                "left_phase": left_phase,
                "right_phase": right_phase,
                "j": j,
                "kinematics_checked": kinematics_checked,
                "kinematics_checks": max_valid_checks,
            }
        )
    # All boundaries certified: commit any new interface species now.
    for pb in pending_bounds:
        cert = pb["cert"]
        j = pb["j"]
        if cert["known"] is not None:
            idx = cert["known"]
            status = "known"
        else:
            idx = registry.add_species(
                cert["new_sig"],
                origin="collision",
                round_index=round_index,
                provenance=cert.get("provenance", provenance_base),
                align_horizon=caps["align_horizon"],
                align_min_checks=caps["align_min_checks"],
                align_margin=caps["reinject_margin"],
            )
            new_species_indices.append(idx)
            status = "new"
        outgoing_indices.append(idx)
        certified.append(
            {
                "kind": "interface",
                "species_id": registry.species[idx]["canonical_id"],
                "status": status,
                "left_phase": pb["left_phase"],
                "right_phase": pb["right_phase"],
                "charge": (pb["right_phase"] - pb["left_phase"]) % p,
                "cut_at_T": final_cuts[j],
                "support_offsets_at_T": sorted(assigned[j]),
                "kinematics_checked": pb["kinematics_checked"],
                "kinematics_checks": pb["kinematics_checks"],
            }
        )
    witness = _self_constructing_witness(
        incoming_indices, outgoing_indices, new_species_indices, registry
    )
    return {
        "outcome_class": "domain_interface",
        "outgoing_indices": outgoing_indices,
        "new_species_indices": new_species_indices,
        "objects": certified,
        "residual": {
            "phases_relative": rels,
            "cuts_at_T": final_cuts,
            "chain_cost_max": max(costs_by_t.values()) if costs_by_t else None,
            "chain_cost_final": costs_by_t.get(T),
        },
        "self_constructing": witness,
    }


def classify_product_outcome(
    rows: List[int],
    line: core.LineBackground,
    registry: SpeciesRegistry,
    incoming_indices: Sequence[int],
    caps: Dict,
    T: int,
    margin: int,
    provenance_base: Dict,
    round_index: int,
) -> Dict:
    """Classify a completed finite-line product trajectory."""
    p = line.p
    s = line.s
    n = line.n
    left_phase_T = (s * T) % p
    right_phase_T = (left_phase_T + _charge_sum(incoming_indices, registry)) % p
    # Foreign / boundary checks: outer margin strips must track declared far phases.
    strip = margin
    for t in range(max(0, T - 6), T + 1):
        x = rows[t]
        At = (s * t) % p
        Bt = (At + _charge_sum(incoming_indices, registry)) % p
        left_ok = all(
            ((x >> i) & 1) == line.phase_bit(At, i) for i in range(0, strip)
        )
        right_ok = all(
            ((x >> i) & 1) == line.phase_bit(Bt, i) for i in range(n - strip, n)
        )
        if not (left_ok and right_ok):
            return {
                "outcome_class": "foreign",
                "outgoing_indices": [],
                "new_species_indices": [],
                "objects": [],
                "residual": {"reason": "boundary_strip_deviation", "t": t},
            }
    seg = segment_row_variational(
        line,
        rows[T],
        T,
        left_phase_T,
        right_phase_T,
        margin,
        caps["switch_penalty"],
        caps["min_domain_len"],
    )
    if seg is None:
        return {
            "outcome_class": "unresolved",
            "outgoing_indices": [],
            "new_species_indices": [],
            "objects": [],
            "residual": {"reason": "segmentation_failed"},
        }
    phases = seg["phases"]
    if len(phases) == 1:
        if left_phase_T != right_phase_T:
            return {
                "outcome_class": "unresolved",
                "outgoing_indices": [],
                "new_species_indices": [],
                "objects": [],
                "residual": {"reason": "single_phase_nonzero_net_charge"},
            }
        return _classify_molecule_outcome(
            rows,
            line,
            registry,
            incoming_indices,
            caps,
            T,
            margin,
            left_phase_T,
            provenance_base,
            round_index,
        )
    return _classify_chain_outcome(
        rows,
        line,
        registry,
        incoming_indices,
        caps,
        T,
        margin,
        phases,
        left_phase_T,
        right_phase_T,
        provenance_base,
        round_index,
    )


# ---------------------------------------------------------------------------
# Experiment construction and iteration
# ---------------------------------------------------------------------------


def canonical_alignment_for(registry: SpeciesRegistry, idx: int) -> Optional[Tuple[int, int]]:
    aligns = sorted(registry.align_sets[idx])
    if not aligns:
        return None
    return aligns[0]


def run_token_experiment(
    line: core.LineBackground,
    registry: SpeciesRegistry,
    tokens: Sequence[Dict],
    incoming_indices: Sequence[int],
    caps: Dict,
    T: int,
    margin: int,
    provenance_base: Dict,
    round_index: int,
) -> Optional[Dict]:
    layout = build_token_layout(line, tokens, caps["product_min_gap"], margin)
    if layout.get("row") is None:
        return {
            "outcome_class": "foreign",
            "outgoing_indices": [],
            "new_species_indices": [],
            "objects": [],
            "residual": {"reason": layout.get("layout_failure", "layout_failed")},
            "layout": layout,
            "collision_detected": None,
        }
    row = layout["row"]
    total_charge = layout["total_charge"]
    rows = line.simulate(row, 0, total_charge, T)
    outcome = classify_product_outcome(
        rows,
        line,
        registry,
        incoming_indices,
        caps,
        T,
        margin,
        provenance_base,
        round_index,
    )
    outcome["layout"] = {
        "total_charge": total_charge,
        "placed": layout["placed"],
        "cuts": layout["cuts"],
    }
    return outcome


def enumerate_molecule_molecule_experiments(
    registry: SpeciesRegistry,
) -> List[Dict]:
    """Approaching ordered molecule pairs with all valid alignments."""
    p = registry.background["p"]
    mols = registry.molecule_indices()
    exp: List[Dict] = []
    for ia in mols:
        va = Fraction(registry.species[ia]["e"], registry.species[ia]["q"])
        for ib in mols:
            if ia == ib:
                continue
            vb = Fraction(registry.species[ib]["e"], registry.species[ib]["q"])
            if not (va > vb):
                continue
            for (ua, aa) in sorted(registry.align_sets[ia]):
                for (ub, ab) in sorted(registry.align_sets[ib]):
                    exp.append(
                        {
                            "sector": "molecule_molecule",
                            "species_indices": [ia, ib],
                            "tokens": [
                                {
                                    "kind": "molecule",
                                    "species_idx": ia,
                                    "species": registry.species[ia],
                                    "u": ua,
                                    "a": aa,
                                },
                                {
                                    "kind": "molecule",
                                    "species_idx": ib,
                                    "species": registry.species[ib],
                                    "u": ub,
                                    "a": ab,
                                },
                            ],
                        }
                    )
    return exp


def enumerate_interface_interface_experiments(
    registry: SpeciesRegistry,
) -> List[Dict]:
    """Approaching composable interface pairs (canonical alignment per species)."""
    ifs = registry.interface_indices()
    exp: List[Dict] = []
    for ia in ifs:
        va = Fraction(registry.species[ia]["e"], registry.species[ia]["q"])
        for ib in ifs:
            vb = Fraction(registry.species[ib]["e"], registry.species[ib]["q"])
            if not (va > vb):
                continue
            align_a = canonical_alignment_for(registry, ia)
            align_b = canonical_alignment_for(registry, ib)
            if align_a is None or align_b is None:
                continue
            exp.append(
                {
                    "sector": "interface_interface",
                    "species_indices": [ia, ib],
                    "tokens": [
                        {
                            "kind": "interface",
                            "species_idx": ia,
                            "species": registry.species[ia],
                            "u": align_a[0],
                            "a": align_a[1],
                        },
                        {
                            "kind": "interface",
                            "species_idx": ib,
                            "species": registry.species[ib],
                            "u": align_b[0],
                            "a": align_b[1],
                        },
                    ],
                }
            )
    return exp


def enumerate_molecule_interface_experiments(
    registry: SpeciesRegistry,
    interface_width_limit: int = 0,
) -> List[Dict]:
    """Declared molecule + interface experiments for sharp interfaces.

    The molecule is placed on the side from which it approaches the interface
    in the lab frame:
        molecule velocity > interface velocity -> molecule on the left domain;
        molecule velocity < interface velocity -> molecule on the right domain.
    """
    mols = registry.molecule_indices()
    ifs = [
        i
        for i in registry.interface_indices()
        if registry.species[i]["width"] <= interface_width_limit
    ]
    exp: List[Dict] = []
    for im in mols:
        vm = Fraction(registry.species[im]["e"], registry.species[im]["q"])
        for ii in ifs:
            vi = Fraction(registry.species[ii]["e"], registry.species[ii]["q"])
            align_m = canonical_alignment_for(registry, im)
            align_i = canonical_alignment_for(registry, ii)
            if align_m is None or align_i is None:
                continue
            if vm > vi:
                tokens = [
                    {
                        "kind": "molecule",
                        "species_idx": im,
                        "species": registry.species[im],
                        "u": align_m[0],
                        "a": align_m[1],
                    },
                    {
                        "kind": "interface",
                        "species_idx": ii,
                        "species": registry.species[ii],
                        "u": align_i[0],
                        "a": align_i[1],
                    },
                ]
                side = "left"
            elif vm < vi:
                tokens = [
                    {
                        "kind": "interface",
                        "species_idx": ii,
                        "species": registry.species[ii],
                        "u": align_i[0],
                        "a": align_i[1],
                    },
                    {
                        "kind": "molecule",
                        "species_idx": im,
                        "species": registry.species[im],
                        "u": align_m[0],
                        "a": align_m[1],
                    },
                ]
                side = "right"
            else:
                continue
            exp.append(
                {
                    "sector": "molecule_interface",
                    "species_indices": [im, ii],
                    "molecule_side": side,
                    "tokens": tokens,
                }
            )
    return exp


def enumerate_three_body_experiments(registry: SpeciesRegistry) -> List[Dict]:
    """Declared bounded higher-order (three-body) probes.

    Includes:
    * approaching molecule triples sorted by decreasing velocity (one canonical
      alignment each), bounded by the caller's experiment cap;
    * three-interface chains over the first few interface species where at
      least one adjacent pair approaches.
    """
    exp: List[Dict] = []
    mols = registry.molecule_indices()
    sorted_mols = sorted(
        mols,
        key=lambda i: (
            -Fraction(registry.species[i]["e"], registry.species[i]["q"]),
            registry.species[i]["canonical_id"],
        ),
    )
    if len(sorted_mols) >= 3:
        align = {i: canonical_alignment_for(registry, i) for i in sorted_mols}
        # Deterministic bounded subset: up to 12 triples formed from sorted order.
        count = 0
        for ia_pos in range(len(sorted_mols)):
            for ib_pos in range(ia_pos + 1, len(sorted_mols)):
                for ic_pos in range(ib_pos + 1, len(sorted_mols)):
                    ids = [sorted_mols[ia_pos], sorted_mols[ib_pos], sorted_mols[ic_pos]]
                    if any(align[i] is None for i in ids):
                        continue
                    v_triple = [
                        Fraction(registry.species[i]["e"], registry.species[i]["q"])
                        for i in ids
                    ]
                    if not (v_triple[0] > v_triple[1] or v_triple[1] > v_triple[2]):
                        continue
                    tokens = [
                        {
                            "kind": "molecule",
                            "species_idx": i,
                            "species": registry.species[i],
                            "u": align[i][0],
                            "a": align[i][1],
                        }
                        for i in ids
                    ]
                    exp.append(
                        {
                            "sector": "three_body_molecules",
                            "species_indices": ids,
                            "tokens": tokens,
                        }
                    )
                    count += 1
                    if count >= 12:
                        break
                if count >= 12:
                    break
            if count >= 12:
                break
    ifs = registry.interface_indices()
    # Bounded subset: first up to 5 interfaces (deterministic registry order).
    if len(ifs) >= 3:
        subset = ifs[:5]
        align_i = {i: canonical_alignment_for(registry, i) for i in subset}
        count = 0
        for a_pos in range(len(subset)):
            for b_pos in range(len(subset)):
                for c_pos in range(len(subset)):
                    ids = [subset[a_pos], subset[b_pos], subset[c_pos]]
                    if any(align_i[i] is None for i in ids):
                        continue
                    va = Fraction(registry.species[ids[0]]["e"], registry.species[ids[0]]["q"])
                    vb = Fraction(registry.species[ids[1]]["e"], registry.species[ids[1]]["q"])
                    vc = Fraction(registry.species[ids[2]]["e"], registry.species[ids[2]]["q"])
                    if not (va > vb or vb > vc):
                        continue
                    tokens = [
                        {
                            "kind": "interface",
                            "species_idx": i,
                            "species": registry.species[i],
                            "u": align_i[i][0],
                            "a": align_i[i][1],
                        }
                        for i in ids
                    ]
                    exp.append(
                        {
                            "sector": "three_body_interfaces",
                            "species_indices": ids,
                            "tokens": tokens,
                        }
                    )
                    count += 1
                    if count >= 18:
                        break
                if count >= 18:
                    break
            if count >= 18:
                break
    return exp


# ---------------------------------------------------------------------------
# Exact rational / modular linear algebra for conservation nullspace
# ---------------------------------------------------------------------------


def rational_rank(rows: Sequence[Sequence[int]], n_cols: int) -> int:
    """Exact rank over the rationals of an integer matrix."""
    mat = [[Fraction(v) for v in row] for row in rows]
    rank = 0
    n_rows = len(mat)
    for col in range(n_cols):
        pivot = None
        for r in range(rank, n_rows):
            if mat[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        mat[rank], mat[pivot] = mat[pivot], mat[rank]
        pv = mat[rank][col]
        for c in range(col, n_cols):
            mat[rank][c] /= pv
        for r in range(n_rows):
            if r != rank and mat[r][col] != 0:
                factor = mat[r][col]
                for c in range(col, n_cols):
                    mat[r][c] -= factor * mat[rank][c]
        rank += 1
        if rank == n_rows:
            break
    return rank


def modular_rank(rows: Sequence[Sequence[int]], n_cols: int, mod: int) -> int:
    """Rank of an integer matrix over GF(mod), mod prime."""
    mat = [[v % mod for v in row] for row in rows]
    rank = 0
    n_rows = len(mat)
    for col in range(n_cols):
        pivot = None
        for r in range(rank, n_rows):
            if mat[r][col] % mod != 0:
                pivot = r
                break
        if pivot is None:
            continue
        mat[rank], mat[pivot] = mat[pivot], mat[rank]
        inv = pow(mat[rank][col] % mod, mod - 2, mod)
        for c in range(col, n_cols):
            mat[rank][c] = (mat[rank][c] * inv) % mod
        for r in range(n_rows):
            if r != rank and mat[r][col] % mod != 0:
                factor = mat[r][col] % mod
                for c in range(col, n_cols):
                    mat[r][c] = (mat[r][c] - factor * mat[rank][c]) % mod
        rank += 1
        if rank == n_rows:
            break
    return rank


def conservation_analysis(
    experiments: Sequence[Dict],
    registry: SpeciesRegistry,
) -> Dict:
    """Exact conservation nullspace for resolved reaction rows of a round."""
    p = registry.background["p"]
    species_ids = [sp["canonical_id"] for sp in registry.species]
    id_to_col = {sid: j for j, sid in enumerate(species_ids)}
    rows: List[List[int]] = []
    charge_failures = 0
    charge_checks = 0
    resolved_experiments = 0
    for exp in experiments:
        if exp["outcome_class"] in ("unresolved", "foreign"):
            continue
        incoming_ids = exp.get("incoming_ids", [])
        outgoing_ids = exp.get("outgoing_ids", [])
        row = [0] * len(species_ids)
        ok = True
        for sid in incoming_ids:
            if sid not in id_to_col:
                ok = False
                break
            row[id_to_col[sid]] -= 1
        if not ok:
            continue
        for sid in outgoing_ids:
            if sid not in id_to_col:
                ok = False
                break
            row[id_to_col[sid]] += 1
        if not ok:
            continue
        rows.append(row)
        resolved_experiments += 1
        # Charge conservation check.
        in_charge = exp.get("incoming_charge_sum", 0) % p
        out_charge = exp.get("outgoing_charge_sum", 0) % p
        charge_checks += 1
        if in_charge != out_charge:
            charge_failures += 1
    n = len(species_ids)
    rank_q = rational_rank(rows, n)
    nullity_q = n - rank_q
    rank_mod2 = modular_rank(rows, n, 2) if rows else 0
    nullity_mod2 = n - rank_mod2
    return {
        "species_columns": n,
        "resolved_rows": resolved_experiments,
        "rank_over_Q": rank_q,
        "nullity_over_Q": nullity_q,
        "rank_over_GF2": rank_mod2,
        "nullity_over_GF2": nullity_mod2,
        "charge_checks": charge_checks,
        "charge_conservation_failures": charge_failures,
    }


# ---------------------------------------------------------------------------
# Closure iteration driver
# ---------------------------------------------------------------------------


def run_closure_case(
    rule: int, caps: Dict, panel_role: str = "panel", include_experiments: bool = False
) -> Dict:
    """Execute bounded elementary discovery and iterated vocabulary closure."""
    p_max = (
        caps["background_p_max_primary"]
        if rule == 110
        else caps["background_p_max_panel"]
    )
    background = core.select_background(rule, p_max)
    # Discovery line uses the standard line caps.
    discovery_line = core.LineBackground(
        rule, background, caps["line_n"], caps["line_center"]
    )
    discovery = core.discover_elementary_species(rule, background, caps)
    registry = SpeciesRegistry(rule, background, discovery_line)

    # Round 0: elementary species.
    for sp in discovery["molecules"]:
        idx = registry.add_species(
            sp,
            origin="seed",
            round_index=0,
            provenance={"discovered_by": "molecule_seed_scan", "seed": sp.get("seed")},
            align_horizon=caps["align_horizon"],
            align_min_checks=caps["align_min_checks"],
            align_margin=caps["line_margin"],
        )
    for sp in discovery["interfaces"]:
        registry.add_species(
            sp,
            origin="seed",
            round_index=0,
            provenance={"discovered_by": "interface_seed_scan", "seed": sp.get("seed")},
            align_horizon=caps["align_horizon"],
            align_min_checks=caps["align_min_checks"],
            align_margin=caps["line_margin"],
        )
    round_summaries: List[Dict] = [registry.summary()]

    product_line = core.LineBackground(
        rule, background, caps["product_n"], caps["product_center"]
    )
    closure_status = "vacuous" if len(registry.species) == 0 else "capped_open"
    all_experiments: List[Dict] = []
    if len(registry.species) > 0:
        for round_index in range(1, caps["max_rounds"] + 1):
            proposals: List[Dict] = []
            proposals.extend(enumerate_molecule_molecule_experiments(registry))
            proposals.extend(enumerate_interface_interface_experiments(registry))
            proposals.extend(
                enumerate_molecule_interface_experiments(registry, interface_width_limit=0)
            )
            proposals.extend(enumerate_three_body_experiments(registry))
            if len(proposals) == 0:
                closure_status = "no_approaching_products_within_caps"
                break
            if len(registry.species) >= caps["max_species"]:
                closure_status = "species_cap_reached"
                break
            # Deterministic ordering and cap.
            all_proposals_count = len(proposals)
            cap_truncated = all_proposals_count > caps["max_product_experiments_per_round"]
            proposals = proposals[: caps["max_product_experiments_per_round"]]
            new_in_round: List[int] = []
            class_counts: Dict[str, int] = {}
            experiments_this_round: List[Dict] = []
            provenance_by_new: Dict[int, Dict] = {}
            for exp_index, proposal in enumerate(proposals):
                if len(registry.species) >= caps["max_species"]:
                    cap_truncated = True
                    break
                incoming_indices = proposal["species_indices"]
                incoming_ids = _element_multiset(incoming_indices, registry)
                provenance_base = {
                    "round": round_index,
                    "sector": proposal["sector"],
                    "proposal_index": exp_index,
                    "incoming_indices": list(incoming_indices),
                    "incoming_ids": incoming_ids,
                }
                outcome = run_token_experiment(
                    product_line,
                    registry,
                    proposal["tokens"],
                    incoming_indices,
                    caps,
                    caps["product_horizon"],
                    caps["product_margin"],
                    provenance_base,
                    round_index,
                )
                if outcome is None:
                    outcome = {
                        "outcome_class": "unresolved",
                        "outgoing_indices": [],
                        "new_species_indices": [],
                        "objects": [],
                        "residual": {"reason": "run_returned_none"},
                    }
                outcome_class = outcome["outcome_class"]
                class_counts[outcome_class] = class_counts.get(outcome_class, 0) + 1
                outgoing_indices = list(outcome.get("outgoing_indices", []))
                outgoing_ids = _element_multiset(outgoing_indices, registry)
                new_indices = list(outcome.get("new_species_indices", []))
                for idx in new_indices:
                    if idx not in provenance_by_new:
                        provenance_by_new[idx] = {
                            **provenance_base,
                            "producer_species_id": registry.species[idx]["canonical_id"],
                        }
                        new_in_round.append(idx)
                incoming_charge = _charge_sum(incoming_indices, registry)
                outgoing_charge = _charge_sum(outgoing_indices, registry)
                record = {
                    "experiment_id": f"R{rule}-round{round_index}-exp{exp_index:04d}",
                    "round": round_index,
                    "sector": proposal["sector"],
                    "incoming_ids": incoming_ids,
                    "incoming_charge_sum": incoming_charge,
                    "outgoing_ids": outgoing_ids,
                    "outgoing_charge_sum": outgoing_charge,
                    "outcome_class": outcome_class,
                    "objects": outcome.get("objects", []),
                    "residual": outcome.get("residual", {}),
                    "self_constructing": outcome.get("self_constructing"),
                    "alignment_pair": [
                        [proposal["tokens"][0].get("u"), proposal["tokens"][0].get("a")]
                    ]
                    + [
                        [t.get("u"), t.get("a")] for t in proposal["tokens"][1:]
                    ],
                }
                experiments_this_round.append(record)
                all_experiments.append(record)
            # Attach provenance to newly discovered species (first producer).
            for idx in new_in_round:
                prov = provenance_by_new[idx]
                registry.provenance[idx].update(
                    {
                        "producer_experiment": prov,
                    }
                )
                # Update species entry provenance copy.
                registry.species[idx]["provenance"] = registry.provenance[idx]
            conv = conservation_analysis(experiments_this_round, registry)
            # Declared bounded higher-order (three-body) audit: compare direct
            # three-body outgoing species against the union of outgoing species
            # from all resolved two-input experiments in the same round.
            pairwise_out_ids: Set[str] = set()
            for exp in experiments_this_round:
                if len(exp["incoming_ids"]) == 2 and exp["outcome_class"] not in (
                    "unresolved",
                    "foreign",
                ):
                    pairwise_out_ids.update(exp["outgoing_ids"])
            three_exps = [
                exp for exp in experiments_this_round if exp["sector"].startswith("three_body")
            ]
            three_resolved = [
                exp
                for exp in three_exps
                if exp["outcome_class"] not in ("unresolved", "foreign")
            ]
            three_witnesses = []
            for exp in three_resolved:
                novel = sorted(
                    set(o for o in exp["outgoing_ids"] if o not in pairwise_out_ids)
                )
                if novel:
                    three_witnesses.append(
                        {
                            "experiment_id": exp["experiment_id"],
                            "sector": exp["sector"],
                            "incoming_ids": exp["incoming_ids"],
                            "outgoing_ids": exp["outgoing_ids"],
                            "novel_out_ids": novel,
                            "outcome_class": exp["outcome_class"],
                        }
                    )
            three_body_audit = {
                "three_body_experiments": len(three_exps),
                "three_body_resolved": len(three_resolved),
                "pairwise_producible_species_ids": sorted(pairwise_out_ids),
                "three_body_novel_witness_count": len(three_witnesses),
                "three_body_novel_witnesses": three_witnesses[:12],
                "scope_note": (
                    "Bounded comparison to the union of resolved two-input outcomes "
                    "in the same round; not an associativity theorem."
                ),
            }
            # Parse-level checks/hashes.
            exp_digest = core.sha256_text(
                "\n".join(
                    f"{e['experiment_id']}:{e['sector']}:{e['outcome_class']}:"
                    f"{','.join(e['incoming_ids'])}->{','.join(e['outgoing_ids'])}"
                    for e in experiments_this_round
                )
            )
            round_summary = {
                "round": round_index,
                "proposals_total_before_cap": all_proposals_count,
                "experiments_run": len(experiments_this_round),
                "cap_truncated": cap_truncated,
                "outcome_class_counts": dict(sorted(class_counts.items())),
                "new_species_count": len(new_in_round),
                "new_species_ids": [
                    registry.species[i]["canonical_id"] for i in new_in_round
                ],
                "new_species_kinds": [
                    registry.species[i]["kind"] for i in new_in_round
                ],
                "new_species_widths": [registry.species[i]["width"] for i in new_in_round],
                "species_total_after_round": len(registry.species),
                "conservation": conv,
                "three_body_audit": three_body_audit,
                "experiments_sha256": exp_digest,
                "registry_summary": registry.summary(),
            }
            round_summaries.append(round_summary)
            # Closure verdict for this round.
            unresolved_foreign = class_counts.get("unresolved", 0) + class_counts.get(
                "foreign", 0
            )
            if len(experiments_this_round) == 0:
                closure_status = "no_approaching_products_within_caps"
                break
            if len(new_in_round) == 0:
                if cap_truncated:
                    closure_status = "partial_fixed_point_under_product_cap"
                elif unresolved_foreign == 0:
                    closure_status = "strong_closure"
                else:
                    closure_status = "weak_fixed_point"
                break
            if round_index == caps["max_rounds"]:
                closure_status = "capped_open"
    # Global species list (compact, deterministic)
    species_records = []
    for idx, sp in enumerate(registry.species):
        species_records.append(
            {
                "index": idx,
                "species_id": sp["canonical_id"],
                "kind": sp["kind"],
                "charge": sp["charge"],
                "q": sp["q"],
                "e": sp["e"],
                "reduced_velocity": sp["reduced_velocity"],
                "width": sp["width"],
                "defect_sizes": sp["defect_sizes"],
                "shape_cycle": sp["shape_cycle"],
                "alignments": sorted([list(a) for a in sp["alignments"]]),
                "origin": sp["origin"],
                "round_first_seen": sp["round_first_seen"],
                "provenance": sp["provenance"],
                "signature_sha256": sp["signature_sha256"],
            }
        )
    # Grammar vs molecule count
    elementary_ids = [sp["canonical_id"] for sp in registry.species if sp["origin"] == "seed"]
    composite_ids = [sp["canonical_id"] for sp in registry.species if sp["origin"] != "seed"]
    productive_rules = set()
    composite_id_set = set(composite_ids)
    for exp in all_experiments:
        if exp["outcome_class"] in ("unresolved", "foreign"):
            continue
        if any(oid in composite_id_set for oid in exp["outgoing_ids"]):
            productive_rules.add(
                (
                    tuple(sorted(exp["incoming_ids"])),
                    tuple(sorted(exp["outgoing_ids"])),
                )
            )
    generating_grammar_size = len(elementary_ids) + len(productive_rules)
    # Behaviour flags within caps (observed finite-round facts)
    productive_rounds = [
        rs for rs in round_summaries[1:] if rs.get("new_species_count", 0) > 0
    ]
    max_width_per_round = [
        max(rs.get("new_species_widths", [0])) if rs.get("new_species_widths") else 0
        for rs in productive_rounds
    ]
    hierarchy_observed = (
        len(max_width_per_round) >= 2
        and all(
            max_width_per_round[i] < max_width_per_round[i + 1]
            for i in range(len(max_width_per_round) - 1)
        )
    )
    final_round = round_summaries[-1] if round_summaries else {}
    final_counts = (
        final_round.get("outcome_class_counts", {})
        if isinstance(final_round, dict)
        else {}
    )
    final_total = sum(final_counts.values()) if final_counts else 0
    final_unresolved = final_counts.get("unresolved", 0) + final_counts.get("foreign", 0)
    breakdown_present = final_unresolved > 0
    breakdown_dominant = final_total > 0 and final_unresolved * 2 >= final_total
    self_constructing = [
        {
            "experiment_id": exp["experiment_id"],
            "witness": exp["self_constructing"],
        }
        for exp in all_experiments
        if exp.get("self_constructing")
    ]
    if closure_status == "vacuous":
        primary_class = "vacuous"
    elif closure_status == "no_approaching_products_within_caps":
        primary_class = "ballistic_no_approaching_products_within_caps"
    elif closure_status == "strong_closure":
        primary_class = "finite_closure"
    elif closure_status == "weak_fixed_point":
        primary_class = "weak_fixed_point_with_unresolved" if breakdown_present else "weak_fixed_point"
    elif closure_status == "partial_fixed_point_under_product_cap":
        primary_class = "partial_fixed_point_under_product_cap"
    elif hierarchy_observed:
        primary_class = "hierarchical_growth_within_caps"
    elif len(productive_rounds) >= 2:
        primary_class = "combinatorial_chemistry_within_caps"
    elif breakdown_dominant:
        primary_class = "particle_description_breakdown"
    else:
        primary_class = "capped_open"
    classification = {
        "primary_class_finite_round_observed": primary_class,
        "closure_status": closure_status,
        "finite_round_observed_flags": {
            "finite_closure_strong": closure_status == "strong_closure",
            "weak_fixed_point": closure_status == "weak_fixed_point",
            "partial_fixed_point_under_product_cap": closure_status
            == "partial_fixed_point_under_product_cap",
            "no_approaching_products": closure_status
            == "no_approaching_products_within_caps",
            "growing_species_repeated_rounds": len(productive_rounds) >= 2,
            "hierarchy_widths_strictly_increase": hierarchy_observed,
            "breakdown_present_final_round": breakdown_present,
            "breakdown_dominant_final_round": breakdown_dominant,
            "self_constructing_witness_found": bool(self_constructing),
            "product_cap_truncated_final_round": bool(
                final_round.get("cap_truncated", False)
            )
            if isinstance(final_round, dict)
            else False,
            "species_cap_reached": closure_status == "species_cap_reached",
        },
        "round_new_species_counts": [
            rs.get("new_species_count", 0) for rs in round_summaries[1:]
        ],
        "round_max_new_widths": max_width_per_round,
        "grammar_vs_molecule_count": {
            "elementary_species_count": len(elementary_ids),
            "composite_species_count": len(composite_ids),
            "species_total": len(registry.species),
            "distinct_productive_reaction_rules": len(productive_rules),
            "generating_grammar_size": generating_grammar_size,
        },
        "scope_note": (
            "All flags and the primary class are observed finite-round facts inside "
            "the declared caps; they are not asymptotic or theorem-level claims."
        ),
    }
    # Exemplar and optional full experiment records.
    exemplars: List[Dict] = []
    seen_classes: Dict[str, int] = {}
    for exp in all_experiments:
        cls = exp["outcome_class"]
        if seen_classes.get(cls, 0) < 2 or exp.get("self_constructing"):
            exemplars.append(exp)
            seen_classes[cls] = seen_classes.get(cls, 0) + 1
    all_three_audits = [rs.get("three_body_audit") for rs in round_summaries[1:] if rs.get("three_body_audit")]
    three_body_overall = {
        "three_body_experiments": sum(a["three_body_experiments"] for a in all_three_audits),
        "three_body_resolved": sum(a["three_body_resolved"] for a in all_three_audits),
        "three_body_novel_witness_count": sum(
            a["three_body_novel_witness_count"] for a in all_three_audits
        ),
        "three_body_novel_witnesses": [
            w
            for a in all_three_audits
            for w in a["three_body_novel_witnesses"]
        ][:16],
        "scope_note": (
            "Bounded comparison to the union of resolved two-input outcomes "
            "of the same round; not an associativity theorem."
        ),
    }
    result = {
        "rule": rule,
        "panel_role": panel_role,
        "background": {
            "word": background["word"],
            "p": background["p"],
            "s": background["s"],
            "L": background["L"],
            "signed_s": (
                background["s"]
                - background["p"]
                if 2 * background["s"] > background["p"]
                else background["s"]
            ),
            "p_max": p_max,
            "pure_shift_classes_within_p_max": background[
                "pure_shift_classes_within_p_max"
            ],
        },
        "discovery_stats": discovery["stats"],
        "registry_round_summaries": round_summaries,
        "species": species_records,
        "rounds": round_summaries[1:],
        "experiments_summary": {
            "total": len(all_experiments),
            "by_round": [
                {
                    "round": rs.get("round"),
                    "experiments_run": rs.get("experiments_run"),
                    "outcome_class_counts": rs.get("outcome_class_counts"),
                    "experiments_sha256": rs.get("experiments_sha256"),
                }
                for rs in round_summaries[1:]
            ],
        },
        "classification": classification,
        "self_constructing_witnesses": self_constructing,
        "final_registry_summary": registry.summary(),
        "three_body_audit": three_body_overall,
        "exemplar_experiments": exemplars,
    }
    if include_experiments:
        result["experiments"] = all_experiments
    return result
