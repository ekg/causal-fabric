"""Composite bound objects with a declared internal cycle.

A **composite bound object** is a domain structure whose description is
invariant in a *co-moving frame*: it translates rigidly with an exact integer
displacement schedule of period ``q`` (total displacement ``D``) and carries a
periodic internal schedule of interface bands and domain lengths.  The residue
condition

    D - s*q == 0 (mod p)

guarantees that the background content relative to the object anchor is a
function of the internal phase ``r = t mod q`` only, so the description is
finite and time-independent.

Structure of a declared object
------------------------------
For each internal phase ``r`` the object is described by an **arc**: a cyclic
interval ``[anchor, anchor + arc_len)`` together with its exact bit word, plus
the declared sea vacuum phase outside the arc.  Inside the arc the row splits
into two **interface bands** at the ends and a **slab domain** in the middle:

* every slab cell matches the slab-phase background,
* every band cell is stored literally as grid bits (the band is the cyclic hull
  of the cells of the arc that do not match the slab-phase background),
* every cell outside the arc matches the sea-phase background.

The description is verified cell by cell at extraction time.  Row prediction
uses only this table (no lattice update).

The object used for the sustained experiment is a phase-``9`` slab between two
defect-rich interface bands in a phase-``2`` sea, translating at ``-4/15``
cells/step with internal period 30.  Its interfaces are *not* simple
two-phase piecewise cuts (bands carry cells matching neither adjacent phase
background), which is exactly why it can persist: the clean-interface catalogue
of :mod:`walls` proves that every certified simple cut moves at ``-1/2``
(charge 8) or ``+2/3`` (charge 6/12), so no pair of simple cuts can form a
bound slab.

Arithmetic: exact integers and SHA-256 over declared serialisations.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

# Declared clustering gap (cells) separating the two interface bands.
BAND_CLUSTER_GAP = 16


@dataclass(frozen=True)
class InterfaceBand:
    """One defect-rich interface band inside the object."""

    offset: int          # start offset (cells) relative to the object anchor
    width: int
    template: str        # exact bit string, cell order left to right
    left_phase: int
    right_phase: int

    def charge(self, p: int) -> int:
        return (self.right_phase - self.left_phase) % p


@dataclass(frozen=True)
class ObjectPhase:
    """Declared structure of the object at internal phase ``r``."""

    r: int
    anchor: int
    anchor_alignment: int      # (anchor - s*t) mod p in the co-moving frame
    arc_length: int
    arc_word: str
    slab_phase: int
    sea_phase: int
    slab_length: int
    bands: Tuple[InterfaceBand, ...]


@dataclass(frozen=True)
class BoundObject:
    """A declared composite bound object with an exact internal schedule."""

    name: str
    rule: int
    orbit: core.VacuumOrbit
    ring_n: int
    period: int
    displacement: int
    steps: Tuple[int, ...]
    phases: Tuple[ObjectPhase, ...]
    discovery: Dict[str, object]

    @property
    def velocity_str(self) -> str:
        g = gcd(abs(self.displacement), self.period) or 1
        return f"{self.displacement // g}/{self.period // g}"

    def residue_condition(self) -> int:
        """``D - s*q (mod p)``; zero for a co-moving description."""
        return (self.displacement - self.orbit.s_raw * self.period) % self.orbit.p

    def anchor_at(self, t_absolute: int, t_ref: int) -> int:
        """Anchor position at absolute time ``t_absolute`` (phase 0 at ``t_ref``)."""
        delta = t_absolute - t_ref
        if delta < 0:
            raise ValueError("t before the reference time is not declared")
        k, r = divmod(delta, self.period)
        return (self.phases[0].anchor + sum(self.steps[:r]) + k * self.displacement) % self.ring_n

    def phase_at(self, t_absolute: int, t_ref: int) -> Tuple[ObjectPhase, int]:
        delta = t_absolute - t_ref
        if delta < 0:
            raise ValueError("t before the reference time is not declared")
        k, r = divmod(delta, self.period)
        return self.phases[r], k


# ---------------------------------------------------------------------------
# Exact helpers
# ---------------------------------------------------------------------------


def _cyclic_range(start: int, stop: int, n: int) -> List[int]:
    """Cells ``start, start+1, ..., stop-1`` (mod ``n``); empty if equal."""
    out = []
    cur = start % n
    while cur != stop % n:
        out.append(cur)
        cur = (cur + 1) % n
    return out


def _cyclic_hull(cells: Sequence[int], n: int) -> List[int]:
    """Smallest cyclic interval containing ``cells``.

    Complement of the largest cyclic gap between consecutive cells; requires a
    unique largest gap to be unambiguous (checked by the caller through the
    domain-size run).
    """
    pts = sorted(set(cells))
    if not pts:
        return []
    if len(pts) == 1:
        return [pts[0]]
    gaps = []
    for k in range(len(pts)):
        nxt = pts[(k + 1) % len(pts)]
        gaps.append(((nxt - pts[k]) % n, k))
    gaps.sort()
    _, k = gaps[-1]
    start = pts[(k + 1) % len(pts)]
    stop = pts[k]
    return _cyclic_range(start, (stop + 1) % n, n)


def _cyclic_clusters(
    cells: Sequence[int], n: int, gap: int = BAND_CLUSTER_GAP
) -> List[List[int]]:
    """Group cell indices into cyclic clusters separated by more than ``gap``."""
    if not cells:
        return []
    pts = sorted(cells)
    clusters: List[List[int]] = [[pts[0]]]
    for i in pts[1:]:
        if (i - clusters[-1][-1]) % n <= gap:
            clusters[-1].append(i)
        else:
            clusters.append([i])
    if len(clusters) > 1 and (clusters[0][0] + n - clusters[-1][-1]) % n <= gap:
        clusters[0] = clusters[-1] + clusters[0]
        clusters.pop()
    return clusters


def classify_cells(
    orbit: core.VacuumOrbit, row: int, t: int, a: int, b: int, n: int
) -> Tuple[List[int], List[int], List[int], List[int]]:
    """Split ring cells by compatibility with the phase-``a``/``b`` backgrounds.

    Returns ``(only_a, only_b, both, neither)`` cell index lists.
    """
    bg_a = orbit.phase_row(n, t, a)
    bg_b = orbit.phase_row(n, t, b)
    only_a: List[int] = []
    only_b: List[int] = []
    both: List[int] = []
    neither: List[int] = []
    for i in range(n):
        bit = (row >> i) & 1
        ma = bit == ((bg_a >> i) & 1)
        mb = bit == ((bg_b >> i) & 1)
        if ma and mb:
            both.append(i)
        elif ma:
            only_a.append(i)
        elif mb:
            only_b.append(i)
        else:
            neither.append(i)
    return only_a, only_b, both, neither


# ---------------------------------------------------------------------------
# Extraction
# ---------------------------------------------------------------------------


def extract_object_description(
    orbit: core.VacuumOrbit,
    rows: Sequence[int],
    t_ref: int,
    slab_phase: int,
    sea_phase: int,
    n: int,
) -> Dict[str, object]:
    """Extract the arc/band/slab description of a rigid composite object.

    ``rows[r]`` is the direct row at time ``t_ref + r`` for ``r = 0..q`` (one
    full period plus the closing row, which verifies rigidity).  Declared
    extraction algorithm (exact, deterministic):

    1. the **arc** is the cyclic hull of the cells whose bit differs from the
       sea-phase background at time ``t``; the anchor is the first arc cell;
       every cell outside the arc must match the sea background exactly;
    2. inside the arc, cells that do not match the slab-phase background are
       the band cells; they must form exactly two clusters (declared gap
       ``BAND_CLUSTER_GAP``), one at each end of the arc;
    3. each band is the cyclic hull of its cluster and carries the literal grid
       bits of the row; the slab domain is the arc interval between the bands
       and every one of its cells must match the slab-phase background.
    """
    period = len(rows) - 1
    if period < 1:
        return {"ok": False, "reason": "empty_discovery_block"}
    anchors: List[int] = []
    descriptions: List[Dict[str, object]] = []
    for r, row in enumerate(rows):
        t = t_ref + r
        bg_sea = orbit.phase_row(n, t, sea_phase)
        bg_slab = orbit.phase_row(n, t, slab_phase)
        defects = [i for i in range(n) if ((row >> i) & 1) != ((bg_sea >> i) & 1)]
        if not defects:
            return {"ok": False, "reason": "no_defect_cells", "r": r}
        arc = _cyclic_hull(defects, n)
        arc_set = set(arc)
        for i in range(n):
            if i not in arc_set and ((row >> i) & 1) != ((bg_sea >> i) & 1):
                return {"ok": False, "reason": "outside_arc_mismatch", "r": r, "cell": i}
        band_cells = [
            i for i in arc if ((row >> i) & 1) != ((bg_slab >> i) & 1)
        ]
        clusters = _cyclic_clusters(band_cells, n)
        if len(clusters) != 2:
            return {
                "ok": False,
                "reason": "band_cluster_count",
                "r": r,
                "clusters": len(clusters),
            }
        clusters.sort(key=lambda c: c[0])
        pre = _cyclic_hull(clusters[0], n)
        post = _cyclic_hull(clusters[1], n)
        if pre[0] > post[0]:
            pre, post = post, pre
        pre_set, post_set = set(pre), set(post)
        if pre_set & post_set:
            return {"ok": False, "reason": "overlapping_bands", "r": r}
        slab_cells = [i for i in arc if i not in pre_set and i not in post_set]
        for i in slab_cells:
            if ((row >> i) & 1) != ((bg_slab >> i) & 1):
                return {"ok": False, "reason": "slab_mismatch", "r": r, "cell": i}
        covered = set(slab_cells) | pre_set | post_set
        if covered != arc_set:
            return {"ok": False, "reason": "partition_error", "r": r}
        bands = []
        pre_offset = (pre[0] - arc[0]) % n
        if pre_offset > n // 2:
            pre_offset -= n
        post_offset = post[0] - arc[0]
        for cells, offset, (lp, rp) in (
            (pre, pre_offset, (sea_phase, slab_phase)),
            (post, post_offset, (slab_phase, sea_phase)),
        ):
            bits = "".join("1" if (row >> i) & 1 else "0" for i in cells)
            bands.append(
                {
                    "offset": offset,
                    "width": len(cells),
                    "template": bits,
                    "left_phase": lp,
                    "right_phase": rp,
                    "absolute_start": cells[0],
                }
            )
        descriptions.append(
            {
                "r": r,
                "anchor": arc[0],
                "arc_length": len(arc),
                "arc_word": "".join("1" if (row >> i) & 1 else "0" for i in arc),
                "slab_length": len(slab_cells),
                "slab_interval_length": (post[0] - (pre[-1] + 1)) % n,
                "bands": bands,
                "anchor_alignment": (arc[0] - orbit.s_raw * t) % orbit.p,
            }
        )
        anchors.append(arc[0])
    steps = [anchors[r + 1] - anchors[r] for r in range(period)]
    displacement = anchors[period] - anchors[0]
    return {
        "ok": True,
        "period": period,
        "anchors": anchors,
        "descriptions": descriptions,
        "steps": steps,
        "displacement": displacement,
        "closing_anchor_matches": anchors[period] % n
        == (anchors[0] + displacement) % n,
    }


def build_bound_object(
    orbit: core.VacuumOrbit,
    rows: Sequence[int],
    t_ref: int,
    slab_phase: int,
    sea_phase: int,
    n: int,
    name: str = "bound_slab",
) -> Optional[BoundObject]:
    """Build a :class:`BoundObject` from a one-period-plus-closing discovery block."""
    desc = extract_object_description(
        orbit, rows, t_ref, slab_phase, sea_phase, n
    )
    if not desc.get("ok"):
        return None
    period = int(desc["period"])
    steps = tuple(int(s) for s in desc["steps"])
    phases: List[ObjectPhase] = []
    for d in desc["descriptions"]:
        bands = tuple(
            InterfaceBand(
                offset=int(b["offset"]),
                width=int(b["width"]),
                template=str(b["template"]),
                left_phase=int(b["left_phase"]),
                right_phase=int(b["right_phase"]),
            )
            for b in d["bands"]
        )
        phases.append(
            ObjectPhase(
                r=int(d["r"]),
                anchor=int(d["anchor"]),
                anchor_alignment=int(d["anchor_alignment"]),
                arc_length=int(d["arc_length"]),
                arc_word=str(d["arc_word"]),
                slab_phase=slab_phase,
                sea_phase=sea_phase,
                slab_length=int(d["slab_length"]),
                bands=bands,
            )
        )
    return BoundObject(
        name=name,
        rule=orbit.rule,
        orbit=orbit,
        ring_n=n,
        period=period,
        displacement=int(desc["displacement"]),
        steps=steps,
        phases=tuple(phases),
        discovery={
            "t_ref": t_ref,
            "period": period,
            "displacement": int(desc["displacement"]),
            "steps": list(steps),
            "anchor_alignments": [p.anchor_alignment for p in phases],
            "arc_lengths": [p.arc_length for p in phases],
            "slab_lengths": [p.slab_length for p in phases],
            "band_widths": [[b.width for b in p.bands] for p in phases],
        },
    )


def object_row_at(obj: BoundObject, t_absolute: int, t_ref: int) -> int:
    """Exact full-row prediction from the declared object description.

    Uses only the declared arc word, band templates, domain phases and the
    exact displacement schedule: no lattice update is performed.
    """
    phase, _k = obj.phase_at(t_absolute, t_ref)
    orbit = obj.orbit
    n = obj.ring_n
    anchor = obj.anchor_at(t_absolute, t_ref)
    row = orbit.phase_row(n, t_absolute, phase.sea_phase)
    for k, ch in enumerate(phase.arc_word):
        cell = (anchor + k) % n
        if ch == "1":
            row |= 1 << cell
        else:
            row &= ~(1 << cell)
    return row
