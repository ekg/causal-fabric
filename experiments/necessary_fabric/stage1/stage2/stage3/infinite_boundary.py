"""Stage-3 bounded-counter indistinguishability boundary for infinite/unbounded families."""
from __future__ import annotations
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

STAGE1 = Path(__file__).resolve().parents[2]
if str(STAGE1) not in sys.path:
    sys.path.append(str(STAGE1))


def count_after(m: int, word_len: int) -> int:
    # Bounded counter W_m: one local increment action; state = min(steps,m)
    return min(word_len, m)


def output_trace(m: int, max_len: int) -> Tuple[bool, ...]:
    # Observer reads only 'at_bound' boolean (state==m) after each prefix incl 0
    return tuple(count_after(m, L) == m for L in range(max_len + 1))


def traces_equal_up_to(m: int, n: int, depth: int) -> bool:
    return output_trace(m, depth) == output_trace(n, depth)


def minimal_separating_length(m: int, n: int, max_depth: int = 100) -> Any:
    # Only one action (increment); every word of length L gives same prefix state,
    # so trace equality depends only on length.
    for L in range(0, max_depth + 1):
        if output_trace(m, L) != output_trace(n, L):
            return L
    return None


def build_study() -> Dict[str, Any]:
    pairs = []
    for B in range(1, 9):
        m = B + 1
        eq = traces_equal_up_to(m, m + 1, B)
        sep = minimal_separating_length(m, m + 1, max_depth=m + 2)
        pairs.append({
            "observer_depth_bound_B": B,
            "m": m,
            "m_plus_1": m + 1,
            "traces_equal_up_to_B": eq,
            "minimal_separating_word_length": sep,
            "separating_word_length_gt_B": sep is not None and sep > B,
            "witness_word": ["inc"] * sep if sep is not None else None,
        })
    return {
        "study": "bounded_counter_observation_indistinguishability",
        "counter_family": "W_m has one local site with value 0..m; event inc increments if <m else stays; observer reads at_bound=(value==m).",
        "pairs": pairs,
        "for_all_B_statement": "For every finite observation-depth bound B, W_{B+1} and W_{B+2} have identical at_bound traces for all words of length <=B; their minimal separating length is B+1 (witness inc repeated B+1 times). Therefore no uniform finite observation depth identifies arbitrary unbounded counter bound m.",
        "consequences": {
            "finite_state_vs_unbounded": "Finite-state exact algorithms do not identify arbitrary unbounded bounds from bounded observation; extra finiteness/compactness or access assumptions are required.",
            "all_n_resource_bound_scope": "Stage-1 Lean resource lower bounds quantify over arbitrary finite site count n and arbitrary site value type Q (including unbounded Nat values), so they apply to unbounded local values for finite sites; unbounded/infinite site sets remain open/scoped.",
            "no_global_clock": "Counter increments are events; depth B is an observation budget, not a primitive global time coordinate.",
        },
        "scope": "Exact deterministic single-counter family; not a claim about all infinite-state systems.",
    }
