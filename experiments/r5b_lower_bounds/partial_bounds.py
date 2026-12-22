"""Exact partial-observation/don't-care separations between C_arb and C_quot.

These witnesses are imported from the Round-4 lanes
(``experiments.context4_partial`` and ``experiments.context4_ca_partial``) and
recorded here only as exact hierarchy separations: arbitrary-replacement bits
can be strictly smaller than quotient-of-source bits, and the gap arises from
hidden outputs/don't-care or coupled partial observation rather than from a
new communication/rank principle.
"""

from __future__ import annotations

from typing import Any

from experiments.context4_ca_partial.replacement import rule6_witness
from experiments.context4_partial.witnesses import (
    two_state_hidden_output_fixture,
    witness_3state,
)


def partial_separation_report() -> dict[str, Any]:
    hidden = two_state_hidden_output_fixture()
    s3 = witness_3state()
    rule6 = rule6_witness()

    hidden_report = {
        "name": "two_state_hidden_output",
        "region_states": len(hidden["region"].states),
        "min_closed_cover_states": hidden["min_closed_cover"]["states"],
        "min_closed_cover_bits": hidden["min_closed_cover"]["bits"],
        "min_partition_quotient_states": hidden["min_partition_quotient"]["states"],
        "min_partition_quotient_bits": hidden["min_partition_quotient"]["bits"],
        "min_quotient_of_region_states": hidden["min_quotient_of_region"]["states"],
        "min_quotient_of_region_bits": hidden["min_quotient_of_region"]["bits"],
        "context_replacement_ok": hidden["context_replacement"]["ok"],
        "context_replacement_reachable_states": hidden[
            "context_replacement"
        ]["reachable_states"],
        "strict_arbitrary_beats_quotient_bits": (
            hidden["min_closed_cover"]["bits"]
            < hidden["min_quotient_of_region"]["bits"]
        ),
    }

    s3_report = {
        "name": "three_state_nonpartition_S3",
        "region_states": len(s3["region"].states),
        "min_closed_cover_states": s3["min_closed_cover"]["min_states"],
        "min_closed_cover_bits": s3["min_closed_cover"]["min_bits"],
        "min_partition_quotient_states": s3["min_partition_quotient"]["min_states"],
        "min_partition_quotient_bits": s3["min_partition_quotient"]["min_bits"],
        "min_quotient_of_region_states": s3["min_quotient_of_region"][
            "min_reachable_states"
        ],
        "min_quotient_of_region_bits": s3["min_quotient_of_region"]["min_bits"],
        "closed_cover": [
            [list(block) for block in cover]
            for cover in s3["min_closed_cover"]["covers"]
        ],
        "context_replacement_ok": s3["context_replacement"]["ok"],
        "context_replacement_reachable_states": s3["context_replacement"][
            "reachable_replacement_states"
        ],
        "context_replacement_bits": s3["context_replacement"]["persistent_bits"],
        "strict_arbitrary_beats_quotient_bits": (
            s3["min_closed_cover"]["min_bits"]
            < s3["min_quotient_of_region"]["min_bits"]
        ),
        "strict_cover_beats_partition": s3["strict_cover_beats_partition"],
    }

    rollout = rule6["coupled_replacement"]["rollout_check"]
    rule6_report = {
        "name": "rule6_ring4_all_none_parity",
        "rule": rule6["rule"],
        "w": rule6["w"],
        "h": rule6["h"],
        "N": rule6["N"],
        "reachable_state_counts": rule6["reachable_state_counts"],
        "quotient_class_counts": rule6["quotient"]["class_counts"],
        "quotient_bits": rule6["quotient"]["persistent_bits"],
        "coupled_replacement_class_counts": rule6["coupled_replacement"][
            "class_counts"
        ],
        "coupled_replacement_bits": rule6["coupled_replacement"]["persistent_bits"],
        "coupled_replacement_valid": bool(rollout.get("ok")),
        "strict_arbitrary_beats_quotient_bits": (
            rule6["coupled_replacement"]["persistent_bits"]
            < rule6["quotient"]["persistent_bits"]
        ),
    }

    return {
        "two_state_hidden_output": hidden_report,
        "three_state_nonpartition_S3": s3_report,
        "rule6_coupled_ring": rule6_report,
        "all_strict_separations": all(
            item["strict_arbitrary_beats_quotient_bits"]
            for item in (hidden_report, s3_report, rule6_report)
        ),
    }
