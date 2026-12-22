"""Sufficiency check: free flow + total table => event-driven reproduction.

The lane's sufficiency theorem (``notes.md`` Theorem S, aligned with the
Round-11 reproduction theorem hypotheses H1-H6) says: within a declared
representation, if

  FIN  the species class is finite within caps,
  FF   exact free-flow certificates hold at every alignment,
  TOT  every declared interaction key resolves inside the species set,
  SEP  the coverage/separation hypotheses hold,

then the event-driven simulator (advance along the certified kinematics until
contact, apply the certified table row, repeat) reproduces the microscopic ring
evolution outside collision windows for every horizon.

This module checks each hypothesis *exactly* on the lane's own panel data and
checks the reproduction step directly: a certified table outcome is used to
predict the evolution for a declared number of steps *beyond* the probe horizon
and every predicted defect cell is compared with direct exact ring evolution.
All arithmetic is exact Boolean/integer; no floating point.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from . import core, criteria, discovery

RESOLVED = discovery.RESOLVED_STATUSES


def free_flow_summary(rule: int, caps: Dict[str, object], background: Optional[str] = None) -> Dict[str, object]:
    """Exact free-flow certificate checks over all discovered species of a rule."""

    result = discovery.closure_for_rule(rule, caps, background=background)
    certs = []
    checks = 0
    failures = 0
    for sp in result["species_records"]:
        cert = criteria.free_flow_certificate(sp, rule, caps)
        certs.append(cert)
        checks += int(cert["checks"])
        failures += int(cert["failures"])
    return {
        "rule": rule,
        "species_total": len(certs),
        "checks": checks,
        "failures": failures,
        "certificates": certs,
        "all_certified": failures == 0,
    }


def _pair_specs(
    species_a: Dict[str, object],
    species_b: Dict[str, object],
    bg: Dict[str, object],
    caps: Dict[str, object],
    separation: int,
    horizon: int,
) -> Dict[str, object]:
    p = int(bg["p"])
    n = p * ((int(caps["collision_ring_width_min"]) + p - 1) // p)
    sep = p * ((separation + p - 1) // p)
    centre = n // 2
    pos_a = centre - sep // 2
    _mask_a, anchor_a = core.instantiate_patch(
        [int(v) for v in species_a["patch0"]], int(species_a["residue0"]), pos_a, p, n
    )
    _mask_b, anchor_b = core.instantiate_patch(
        [int(v) for v in species_b["patch0"]], int(species_b["residue0"]), anchor_a + sep, p, n
    )
    return {
        "ring_width": n,
        "separation": sep,
        "anchor_a": anchor_a,
        "anchor_b": anchor_b,
        "horizon": horizon,
    }


def separation_holdout(
    rule: int, caps: Dict[str, object], ground: Optional[str] = None
) -> Dict[str, object]:
    """Hold-out check of the separation/coverage hypothesis ``SEP``.

    Every declared pair row is re-probed at a *changed* separation
    ``sep0 + 2p`` with the horizon shifted by ``2p / |v_b - v_a|`` so that the
    number of steps after the onset is the same.  A resolved row satisfies
    ``SEP`` iff the outcome class and the outgoing species multiset agree and the
    interaction time shifts by exactly the kinematic amount.
    """

    result = discovery.closure_for_rule(rule, caps, background=ground)
    species = result["species_records"]
    bg = result["primary_background"]
    if bg is None or not result["rounds"]:
        return {
            "rule": rule,
            "rows": [],
            "checks": 0,
            "failures": 0,
            "note": "no species or no collision rows within caps",
        }
    p = int(bg["p"])
    rows = result["rounds"][-1]["collision_rows"]
    by_id = {str(sp["id"]): sp for sp in species}
    out_rows = []
    checks = 0
    failures = 0
    for row in rows:
        sp_a = by_id[str(row["species_a"])]
        sp_b = by_id[str(row["species_b"])]
        v_rel = abs(int(sp_b["d"]) - int(sp_a["d"]))
        shift = 0
        if v_rel:
            if (2 * p) % v_rel:
                out_rows.append(
                    {
                        "key": [row["species_a"], row["species_b"]],
                        "skipped": "sep_shift_not_integral",
                    }
                )
                continue
            shift = (2 * p) // v_rel
        hz2 = int(caps["collision_horizon"]) + shift
        specs = _pair_specs(
            sp_a, sp_b, bg, caps, int(caps["collision_separation"]) + 2 * p, hz2
        )
        n = int(specs["ring_width"])
        precomp = {
            str(sp["id"]): discovery.isolated_trajectory(sp, rule, n, hz2) for sp in species
        }
        row2 = discovery.probe(
            rule,
            bg,
            [(sp_a, int(specs["anchor_a"])), (sp_b, int(specs["anchor_b"]))],
            species,
            precomp,
            n,
            hz2,
            caps,
        )
        checks += 1
        status_same = str(row2["status"]) == str(row["status"])
        out1 = sorted(
            str(o["species"]) for o in row.get("outgoing", []) if o.get("species")
        )
        out2 = sorted(
            str(o["species"]) for o in row2.get("outgoing", []) if o.get("species")
        )
        outgoing_same = out1 == out2
        t1 = row.get("interaction_time")
        t2 = row2.get("interaction_time")
        if t1 is None or t2 is None:
            interaction_same = t1 is None and t2 is None
            timed_shift = None
        else:
            timed_shift = int(t2) - int(t1)
            interaction_same = timed_shift == shift
        ok = status_same and outgoing_same and interaction_same
        if not ok:
            failures += 1
        out_rows.append(
            {
                "key": [row["species_a"], row["species_b"]],
                "status_declared": row["status"],
                "status_holdout": row2["status"],
                "outgoing_same": outgoing_same,
                "interaction_time_declared": t1,
                "interaction_time_holdout": t2,
                "expected_time_shift": shift,
                "observed_time_shift": timed_shift,
                "holdout_separation": specs["separation"],
                "holdout_horizon": hz2,
                "ok": ok,
            }
        )
    return {
        "rule": rule,
        "background": bg["word"],
        "rows": out_rows,
        "checks": checks,
        "failures": failures,
        "sep_holds_on_declared_keys": failures == 0,
    }


def event_driven_reproduction(
    rule: int,
    caps: Dict[str, object],
    extra_steps: int = 12,
    ground: Optional[str] = None,
) -> Dict[str, object]:
    """Predict evolution beyond the probe horizon from certified table rows.

    For every resolved declared pair row:

    * ``free_passthrough``: the whole trajectory is predicted as the XOR of the
      two species advanced along their certified kinematics;
    * ``annihilation``: the predicted defect is empty from the last tail time on;
    * ``emergent_resolved``: the predicted defect from the last tail time on is
      the XOR of the reported outgoing species at the recorded anchors advanced
      along their certified kinematics.

    Each predicted defect row is compared bit-for-bit with direct exact ring
    evolution for ``extra_steps`` steps beyond the probe horizon.
    """

    result = discovery.closure_for_rule(rule, caps, background=ground)
    species = result["species_records"]
    bg = result["primary_background"]
    if bg is None or not result["rounds"]:
        return {
            "rule": rule,
            "checks": 0,
            "failures": 0,
            "rows": [],
            "note": "no species or no collision rows within caps",
        }
    p = int(bg["p"])
    s = int(bg["s"])
    word = str(bg["word"])
    horizon = int(caps["collision_horizon"])
    rows = result["rounds"][-1]["collision_rows"]
    by_id = {str(sp["id"]): sp for sp in species}
    out_rows = []
    checks = 0
    failures = 0
    blocked = 0
    skipped_q_gt_1 = 0
    for row in rows:
        if str(row["status"]) not in RESOLVED:
            blocked += 1
            continue
        sp_a = by_id[str(row["species_a"])]
        sp_b = by_id[str(row["species_b"])]
        if int(sp_a["q"]) != 1 or int(sp_b["q"]) != 1:
            # declared restriction: the kinematic advance implemented here
            # covers single-phase (q = 1) species only
            skipped_q_gt_1 += 1
            continue
        specs = _pair_specs(
            sp_a, sp_b, bg, caps, int(caps["collision_separation"]), horizon
        )
        n = int(specs["ring_width"])
        b_rows = core.background_rows(word, p, s, n, horizon + extra_steps)
        anchor_a = int(specs["anchor_a"])
        anchor_b = int(specs["anchor_b"])
        mask_a, _ = core.instantiate_patch(
            [int(v) for v in sp_a["patch0"]], int(sp_a["residue0"]), anchor_a, p, n
        )
        mask_b, _ = core.instantiate_patch(
            [int(v) for v in sp_b["patch0"]], int(sp_b["residue0"]), anchor_b, p, n
        )
        x = b_rows[0] ^ mask_a ^ mask_b
        actual: List[int] = []
        for t in range(horizon + extra_steps + 1):
            actual.append(x ^ b_rows[t])
            if t < horizon + extra_steps:
                x = core.ring_step(x, rule, n)

        status = str(row["status"])
        row_checks = 0
        row_failures = 0
        if status == "free_passthrough":
            for t in range(horizon + extra_steps + 1):
                pred = 0
                for sp, anchor in ((sp_a, anchor_a), (sp_b, anchor_b)):
                    for off in sp["patch0"]:
                        pred ^= 1 << ((anchor + int(sp["d"]) * t + int(off)) % n)
                row_checks += 1
                if pred != actual[t]:
                    row_failures += 1
            start_time = 0
        else:
            last_tail = int(row["outgoing"][0]["last_tail_time"]) if row.get("outgoing") else horizon
            placements: List[Tuple[Dict[str, object], int]] = []
            if status == "emergent_resolved":
                for o in row["outgoing"]:
                    want = str(o["species"])
                    sp_out = by_id[want]
                    placements.append(
                        (sp_out, (anchor_a + int(o["offset_at_last_tail"])) % n)
                    )
            # annihilation => placements stays empty
            for t in range(last_tail, horizon + extra_steps + 1):
                pred = 0
                for sp_out, anchor_last in placements:
                    for off in sp_out["patch0"]:
                        pred ^= 1 << (
                            (anchor_last + int(sp_out["d"]) * (t - last_tail) + int(off)) % n
                        )
                row_checks += 1
                if pred != actual[t]:
                    row_failures += 1
            start_time = last_tail
        checks += row_checks
        failures += row_failures
        out_rows.append(
            {
                "key": [row["species_a"], row["species_b"]],
                "status": status,
                "prediction_start_time": start_time,
                "horizon": horizon,
                "extra_steps": extra_steps,
                "checks": row_checks,
                "failures": row_failures,
                "ok": row_failures == 0,
            }
        )
    return {
        "rule": rule,
        "background": bg["word"],
        "checks": checks,
        "failures": failures,
        "rows": out_rows,
        "blocked_unresolved_rows": blocked,
        "skipped_q_gt_1_rows": skipped_q_gt_1,
        "declared_restriction": "event-driven advance implemented for q = 1 species only",
        "all_resolved_rows_predicted": failures == 0,
    }
