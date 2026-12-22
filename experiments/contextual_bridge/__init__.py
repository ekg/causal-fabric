"""Lane 9: cross-model contextual bridge and exact linear-systems characterization."""

from .linear_bridge import (
    affine_coset_partition_check,
    backward_context_quotient,
    build_linear_machine,
    classical_hankel_matrix,
    compare_linear_quotient_and_rank,
    contextual_hankel_matrix,
    contextual_rank_profile,
    full_observability_rows,
    ordinary_observability_rank,
    restricted_observability_rank,
)

__all__ = [
    "affine_coset_partition_check",
    "backward_context_quotient",
    "build_linear_machine",
    "classical_hankel_matrix",
    "compare_linear_quotient_and_rank",
    "contextual_hankel_matrix",
    "contextual_rank_profile",
    "full_observability_rows",
    "ordinary_observability_rank",
    "restricted_observability_rank",
]
