"""Independent direct lattice CA evolution used only for verification.

This module exists solely to (a) construct the declared initial row from a
particle configuration, (b) evolve it directly on the ring for the trace checker
and reaction-settling certificates.  The event-driven simulator never imports or
calls anything from this module.
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from . import core
from .catalog import Background, Dataset


def background_rows(background: Background, n: int, horizon: int) -> List[int]:
    if n % background.p:
        raise ValueError("ring size must be a multiple of background period")
    return [background.row_int(t, n) for t in range(horizon + 1)]


def initial_row_from_particles(
    dataset: Dataset,
    n: int,
    initial_particles: Sequence[Dict[str, object]],
) -> int:
    base = dataset.background.row_int(0, n)
    defect = 0
    for row in initial_particles:
        sid = str(row["species_id"])
        if sid not in dataset.species:
            raise ValueError(f"unknown species {sid!r}")
        sp = dataset.species[sid]
        phase = int(row["phase"])
        anchor = int(row["lab_anchor"]) % n
        defect ^= core.template_mask(sp.shapes, phase, anchor, n)
    return base ^ defect


def defect_row_from_particles(
    dataset: Dataset,
    n: int,
    t: int,
    particles: Sequence[Tuple[str, int, int]],
) -> Tuple[int, int]:
    """Return ``(defect_mask_lab, overlap_flag)`` from ``(species, phase, lab_anchor)``."""
    defect = 0
    covered = 0
    overlap = 0
    for sid, phase, anchor in particles:
        sp = dataset.species[sid]
        mask = core.template_mask(sp.shapes, phase, anchor % n, n)
        overlap |= covered & mask
        covered |= mask
        defect ^= mask
    return defect, overlap


def evolve_direct(
    dataset: Dataset,
    n: int,
    horizon: int,
    initial_particles: Sequence[Dict[str, object]],
    tag: str = "trace",
) -> Dict[str, object]:
    """Direct exact ring evolution from a declared particle configuration."""
    rule = dataset.rule
    background = dataset.background
    bg_rows = background_rows(background, n, horizon)
    initial = initial_row_from_particles(dataset, n, initial_particles)
    rows = [initial]
    cur = initial
    for _ in range(horizon):
        cur = core.step_ring(cur, rule, n)
        rows.append(cur)
    defects = [rows[t] ^ bg_rows[t] for t in range(horizon + 1)]
    header = (
        f"round11_simulator;rule={rule};p={background.p};L={background.L};"
        f"N={n};T={horizon};bg={','.join(background.words)};tag={tag}"
    )
    return {
        "rows": rows,
        "defects": defects,
        "background_rows": bg_rows,
        "initial_row": initial,
        "horizon": horizon,
        "n": n,
        "row_sha256": [core.sha256_text(core.int_to_word(x, n)) for x in rows],
        "spacetime_sha256": core.hash_rows(rows, n, header),
        "defect_spacetime_sha256": core.hash_rows(defects, n, header + ";defect"),
        "header": header,
    }


def step_frame_row(dataset: Dataset, y: int, n: int) -> int:
    """One step in the simulator's frame coordinates (pure-shift or lab)."""
    nxt = core.step_ring(y, dataset.rule, n)
    if dataset.background.pure_shift:
        s = dataset.background.shift_s
        assert s is not None
        return core.shift_int(nxt, -s, n)
    return nxt


def evolve_frame_direct(
    dataset: Dataset,
    n: int,
    horizon: int,
    initial_particles_at_t0: Sequence[Dict[str, object]],
    tag: str = "frame",
) -> Dict[str, object]:
    """Direct evolution in frame coordinates from a time-0 particle config.

    For pure-shift backgrounds this evolves ``G(y) = shift_{-s} F(y)`` on the
    fixed background ``B_0``; for general temporal cycles it evolves the lab
    rule on the periodic background cycle.
    """
    background = dataset.background
    p = background.p
    # Build initial row in frame coordinates at time 0.
    base = background.row_int(0, n)
    defect = 0
    for row in initial_particles_at_t0:
        sp = dataset.species[str(row["species_id"])]
        defect ^= core.template_mask(sp.shapes, int(row["phase"]), int(row["anchor"]) % n, n)
    cur = base ^ defect
    rows = [cur]
    for _ in range(horizon):
        cur = step_frame_row(dataset, cur, n)
        rows.append(cur)
    if background.pure_shift:
        bg_rows = [base] * (horizon + 1)
    else:
        bg_rows = [background.row_int(t, n) for t in range(horizon + 1)]
    defects = [rows[t] ^ bg_rows[t] for t in range(horizon + 1)]
    header = (
        f"round11_simulator_frame;rule={dataset.rule};p={background.p};L={background.L};"
        f"N={n};T={horizon};bg={','.join(background.words)};tag={tag}"
    )
    return {
        "rows": rows,
        "defects": defects,
        "background_rows": bg_rows,
        "spacetime_sha256": core.hash_rows(rows, n, header),
        "defect_spacetime_sha256": core.hash_rows(defects, n, header + ";defect"),
        "header": header,
    }
