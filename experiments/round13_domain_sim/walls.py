"""Interface (domain-wall) / morphism catalogue for the domain-aware simulator.

Round-13 lane B1.  An **interface** is a maximal cell cut separating two vacuum
phases ``a`` (left, smaller cell index) and ``b`` (right) on the ring.  A
"simple two-phase piecewise row" with a single cut at cell ``c`` is the row

    x[i] = w[(i - s*t - a) mod p]   for i <  c
    x[i] = w[(i - s*t - b) mod p]   for i >= c

``y = (c - s*t) mod p`` is the *alignment* (ether-frame residue) of the cut.
The row content near the cut is fully determined by ``(a, b, y)``, which makes a
*local* one-step certificate possible (``PATCH_RADIUS`` cells, ``DISPLACEMENT_CAP``
candidate steps).

One-step interface certificate
-----------------------------
For declared ``(a, b, y)`` and candidate displacement ``d`` the certificate
holds iff the exact CA image of the patch ``(a, b, y, cut at 0)`` on the inner
window ``[-R+1, R-2]`` equals the patch ``(a, b, cut at d)`` at time ``t+1``,
i.e. with phase-dependent background content ``w[(j + y - s - phi) mod p]``.
A certified ``d`` is an admissible displacement: the row image is exactly the
piecewise row with the cut moved by ``d``.  Several ``d`` may certify for one
``y`` (moving the cut inside the window where both phase backgrounds agree
leaves the row unchanged); the catalogue therefore declares the deterministic
canonical choice ``canonical_d = min(admissible)``.  All certified ``d`` are
admissible, so *row* prediction is unambiguous even where the *cut position* is
not.

Kinematics.  ``y -> (y + canonical_d - s) mod p`` is a deterministic map on
``Z_p``; its cycles give exact periods ``q`` and displacements ``D`` with the
ether-frame residue condition ``D - s*q = 0 (mod p)`` (automatic, since the
cycle returns to its starting ``y``).  ``D/q`` is the declared rational
interface velocity.

Phase-displacement charge.  ``Q(a, b) = (b - a) mod p`` with declared principal
lift in ``(-p/2, p/2]``; ``Q`` is invariant under the gauge group (global
spatial translation, temporal-origin shift).  Morphism composition
``(a -> b) then (b -> c) = (a -> c)`` is defined only for matching middle phases
and adds charges exactly (mod ``p``).
"""

from __future__ import annotations

from dataclasses import dataclass
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

# Declared caps (every search in this lane states its finite caps).
PATCH_RADIUS = 20
DISPLACEMENT_CAP = 3


def principal_lift(delta: int, p: int) -> int:
    """Principal lift of ``delta mod p`` in ``(-p/2, p/2]``."""
    r = delta % p
    return r - p if r > p // 2 else r


# ---------------------------------------------------------------------------
# Local patch and one-step certificate
# ---------------------------------------------------------------------------


def cut_patch_bits(
    orbit: core.VacuumOrbit, a: int, b: int, y: int, cut: int, radius: int = PATCH_RADIUS
) -> List[int]:
    """Patch bits on offsets ``j in [-radius, radius)`` around a cut at 0.

    Phase ``a`` on ``j < cut``, phase ``b`` on ``j >= cut``; ``y`` is the
    alignment ``(c - s*t) mod p`` of the cut at cell ``c``.
    """
    p = orbit.p
    w = orbit.word
    out = []
    for j in range(-radius, radius):
        phi = a if j < cut else b
        out.append(1 if w[(j + y - phi) % p] == "1" else 0)
    return out


def step_patch_bits(bits: Sequence[int], rule: int) -> List[int]:
    """Exact CA image of a patch on its inner window ``[-R+1, R-2]``."""
    return [
        core.rule_bit(rule, bits[k - 1], bits[k], bits[k + 1])
        for k in range(1, len(bits) - 1)
    ]


@dataclass(frozen=True)
class AlignmentCertificate:
    """Certified one-step data for the interface state ``(a, b, y)``."""

    a: int
    b: int
    y: int
    admissible: Tuple[int, ...]
    canonical_d: int
    next_y: int
    checks: int

    @property
    def ambiguous_cut(self) -> bool:
        """True iff more than one displacement certifies (cut not unique)."""
        return len(self.admissible) > 1


def align_certificate(
    orbit: core.VacuumOrbit,
    a: int,
    b: int,
    y: int,
    radius: int = PATCH_RADIUS,
    displacement_cap: int = DISPLACEMENT_CAP,
) -> Optional[AlignmentCertificate]:
    """Exact local one-step certificate for the interface state ``(a, b, y)``."""
    if a == b:
        raise ValueError("interface requires distinct phases")
    p = orbit.p
    s = orbit.s_raw
    image = step_patch_bits(cut_patch_bits(orbit, a, b, y, 0, radius), orbit.rule)
    admissible = []
    for d in range(-displacement_cap, displacement_cap + 1):
        expected = cut_patch_bits(orbit, a, b, (y - s) % p, d, radius)[1:-1]
        if expected == image:
            admissible.append(d)
    if not admissible:
        return None
    d0 = min(admissible)
    return AlignmentCertificate(
        a=a,
        b=b,
        y=y,
        admissible=tuple(admissible),
        canonical_d=d0,
        next_y=(y + d0 - s) % p,
        checks=2 * radius - 2,
    )


@dataclass(frozen=True)
class WallCycle:
    """A cycle of the deterministic alignment map with exact kinematics."""

    a: int
    b: int
    ys: Tuple[int, ...]
    steps: Tuple[int, ...]
    period: int
    displacement: int
    velocity_num: int
    velocity_den: int
    charge: int
    charge_lift: int

    @property
    def velocity_str(self) -> str:
        return f"{self.velocity_num}/{self.velocity_den}"


class WallCatalog:
    """Certified interface catalogue for one vacuum orbit."""

    def __init__(
        self,
        orbit: core.VacuumOrbit,
        radius: int = PATCH_RADIUS,
        displacement_cap: int = DISPLACEMENT_CAP,
    ) -> None:
        self.orbit = orbit
        self.radius = radius
        self.displacement_cap = displacement_cap
        self.certificates: Dict[Tuple[int, int, int], AlignmentCertificate] = {}
        self.cycles: Dict[Tuple[int, int], List[WallCycle]] = {}
        self._build()

    # -- construction -------------------------------------------------------

    def _build(self) -> None:
        p = self.orbit.p
        for a in range(p):
            for b in range(p):
                if a == b:
                    continue
                for y in range(p):
                    cert = align_certificate(
                        self.orbit, a, b, y, self.radius, self.displacement_cap
                    )
                    if cert is not None:
                        self.certificates[(a, b, y)] = cert
                cyc = self._cycles_of(a, b)
                if cyc:
                    self.cycles[(a, b)] = cyc

    def _step_map(self, a: int, b: int) -> Dict[int, Optional[int]]:
        p = self.orbit.p
        out: Dict[int, Optional[int]] = {}
        for y in range(p):
            cert = self.certificates.get((a, b, y))
            out[y] = None if cert is None else cert.next_y
        return out

    def _cycles_of(self, a: int, b: int) -> List[WallCycle]:
        p = self.orbit.p
        step = self._step_map(a, b)
        cycles: List[WallCycle] = []
        seen_keys = set()
        for y0 in range(p):
            path: List[int] = []
            index: Dict[int, int] = {}
            cur: Optional[int] = y0
            while cur is not None and cur not in index:
                index[cur] = len(path)
                path.append(cur)
                cur = step[cur]
            if cur is None or cur not in index:
                continue
            ys = tuple(path[index[cur]:])
            if ys in seen_keys:
                continue
            seen_keys.add(ys)
            steps = tuple(
                self.certificates[(a, b, y)].canonical_d for y in ys  # type: ignore[index]
            )
            q = len(ys)
            D = sum(steps)
            g = gcd(abs(D), q) or 1
            charge = (b - a) % p
            cycles.append(
                WallCycle(
                    a=a,
                    b=b,
                    ys=ys,
                    steps=steps,
                    period=q,
                    displacement=D,
                    velocity_num=D // g,
                    velocity_den=q // g,
                    charge=charge,
                    charge_lift=principal_lift(charge, p),
                )
            )
        cycles.sort(key=lambda c: (c.period, c.displacement, c.ys))
        return cycles

    # -- queries ------------------------------------------------------------

    def certificate(self, a: int, b: int, y: int) -> Optional[AlignmentCertificate]:
        return self.certificates.get((a, b, y))

    def canonical_d(self, a: int, b: int, y: int) -> Optional[int]:
        cert = self.certificates.get((a, b, y))
        return None if cert is None else cert.canonical_d

    def step(self, a: int, b: int, y: int) -> Optional[Tuple[int, int]]:
        """Canonical one-step transition; ``None`` if ``(a, b, y)`` is uncertified."""
        cert = self.certificates.get((a, b, y))
        if cert is None:
            return None
        return cert.canonical_d, cert.next_y

    def advance(
        self, a: int, b: int, y: int, steps: int
    ) -> Optional[Tuple[int, int]]:
        """Exact canonical advance of ``steps`` time steps.

        Returns ``(total_displacement, y_after)`` or ``None`` when the
        trajectory meets an uncertified alignment within the steps.
        """
        pos = 0
        cur = y
        for _ in range(steps):
            nxt = self.step(a, b, cur)
            if nxt is None:
                return None
            pos += nxt[0]
            cur = nxt[1]
        return pos, cur

    def eventual_velocity(self, a: int, b: int, y: int) -> Optional[Dict[str, object]]:
        """Velocity class reached from ``(a, b, y)`` (following the map)."""
        seen: Dict[int, int] = {}
        path: List[int] = []
        cur: Optional[int] = y
        while cur is not None and cur not in seen:
            seen[cur] = len(path)
            path.append(cur)
            cur = self.step(a, b, cur)[1] if self.step(a, b, cur) else None
        if cur is None:
            return None
        ys = tuple(path[seen[cur]:])
        for cyc in self.cycles.get((a, b), []):
            if cyc.ys == ys:
                return {
                    "velocity": cyc.velocity_str,
                    "period": cyc.period,
                    "displacement": cyc.displacement,
                    "transient_steps": seen[cur],
                    "cycle_ys": list(ys),
                }
        return None

    def velocity_summary(self) -> Dict[str, object]:
        velocities: Dict[str, List[str]] = {}
        charges_by_velocity: Dict[str, List[int]] = {}
        for (a, b), cycles in sorted(self.cycles.items()):
            for cyc in cycles:
                velocities.setdefault(cyc.velocity_str, []).append(
                    f"({a}->{b})"
                )
                charges_by_velocity.setdefault(cyc.velocity_str, []).append(cyc.charge)
        return {
            "certified_states": len(self.certificates),
            "pairs_with_cycles": len(self.cycles),
            "velocity_classes": {
                k: {
                    "interface_count": len(v),
                    "charges": sorted(set(charges_by_velocity[k])),
                }
                for k, v in sorted(velocities.items())
            },
        }


# ---------------------------------------------------------------------------
# Charge, composition and the declared rewrite grammar
# ---------------------------------------------------------------------------


def charge(a: int, b: int, p: int) -> int:
    """Phase-displacement charge ``Q = (b - a) mod p``."""
    return (b - a) % p


def compose(a: int, b: int, c: int, p: int) -> Dict[str, object]:
    """Morphism composition ``(a -> b) then (b -> c) = (a -> c)``.

    Raises ``ValueError`` when the middle phase does not match.
    """
    if not (0 <= a < p and 0 <= b < p and 0 <= c < p):
        raise ValueError("phases must lie in Z_p")
    q1 = charge(a, b, p)
    q2 = charge(b, c, p)
    q_total = charge(a, c, p)
    return {
        "source": a,
        "target": c,
        "charge_left": q1,
        "charge_right": q2,
        "charge_sum_mod_p": (q1 + q2) % p,
        "charge_composed": q_total,
        "charge_additive": (q1 + q2) % p == q_total,
        "lift_sum": principal_lift(q1, p) + principal_lift(q2, p),
        "lift_composed": principal_lift(q_total, p),
    }


def compose_interfaces(
    left: Tuple[int, int], right: Tuple[int, int], p: int
) -> Dict[str, object]:
    """Compose two interface types ``(a, b)`` and ``(b, c)``."""
    a, b = left
    b2, c = right
    if b != b2:
        raise ValueError(f"incompatible interface endpoints: {left} then {right}")
    out = compose(a, b, c, p)
    out["left"] = left
    out["right"] = right
    out["closed_loop"] = a == c
    return out


def interface_signature(catalog: WallCatalog) -> Dict[str, object]:
    """Exact catalogue statistics used in the results file."""
    p = catalog.orbit.p
    charges: Dict[int, int] = {}
    for (a, b, y), cert in catalog.certificates.items():
        charges[(b - a) % p] = charges.get((b - a) % p, 0) + 1
    multi = sum(1 for c in catalog.certificates.values() if c.ambiguous_cut)
    return {
        "certified_states": len(catalog.certificates),
        "ambiguous_cut_states": multi,
        "charge_state_counts": {str(k): v for k, v in sorted(charges.items())},
        "velocity_summary": catalog.velocity_summary(),
    }
