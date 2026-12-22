"""Bounded exact search for local projections of small nonlinear tensors.

Scope warning: we only search coordinate projections (subsets of local basis
states) onto small known resources, plus block-product restrictions to two
copies obtained from a single-copy witness.  A failed search over this finite
family does not prove that no local restriction exists, nor does it assign a
price to a nonlinear tensor from a wire picture.  A successful restriction
T -> U is a valid witness that P(T) >= P(U) for any monotone price P that is
defined on T, conditional on P being a valid monotone functional there.
"""

from fractions import Fraction
from itertools import combinations, product
from typing import Dict

from .tensors import Tensor3, apply_local_maps, flattening_rank_q, rule_tensor, tensor_product

LOCAL_BASIS = [(0, 0), (0, 1), (1, 0), (1, 1)]
NONLINEAR_RULES = [30, 45, 105, 110]
CONTROL_RULES = [90, 102, 150, 170, 204, 0]


def _project(T: Tensor3, subsets) -> Tensor3:
    return {
        k: v for k, v in T.items()
        if all(k[p] in subsets[p] for p in range(3))
    }


def _multiplicity_ok(sub: Tensor3) -> bool:
    vals = set(sub.values())
    return len(vals) == 1 and next(iter(vals)) != 0


def classify_support(sub: Tensor3):
    """Classify a small projected graph subtensor if it exactly matches a resource.

    Returns (name, metadata) or None.  Coefficients must be uniform (graph
    tensors have coefficient 1 on every support entry).
    """
    if not sub or not _multiplicity_ok(sub):
        return None
    entries = sorted(sub.keys())
    support_size = len(entries)
    counts = tuple(len({e[p] for e in entries}) for p in range(3))

    if support_size == 2:
        e0, e1 = entries
        diff = tuple(e0[p] != e1[p] for p in range(3))
        if all(diff):
            return ("GHZ", {"support": entries, "pattern": "2-term diagonal"})
        if sum(diff) == 2:
            pair = tuple(p for p in range(3) if diff[p])
            name = "EPR_" + "".join("ABC"[p] for p in pair)
            return (name, {"support": entries, "party_pair": pair})
        if sum(diff) == 1:
            return ("RAW_SUM_product_axis", {"support": entries})
        return None

    if support_size == 3 and counts == (2, 2, 2):
        # W up to local relabeling: some choice of baseline value per party makes
        # the three entries have exactly one party different from baseline.
        for base in product(*[sorted({e[p] for e in entries}) for p in range(3)]):
            rel = []
            for e in entries:
                w = tuple(1 if e[p] != base[p] else 0 for p in range(3))
                rel.append(w)
            if sorted(rel) == [(0, 0, 1), (0, 1, 0), (1, 0, 0)]:
                return ("W", {"support": entries, "baseline": base})
        return None

    if support_size == 4 and counts == (4, 4, 4):
        # Four terms with four distinct local labels per party are locally
        # relabellable to diag_4 = two GHZ bits.
        return ("diag_4", {"support": entries, "pattern": "4-term locally diagonal"})

    return None


def search_single_copy(T: Tensor3) -> Dict[str, dict]:
    """Exhaustive coordinate projections onto all nonempty local subsets.

    Local basis has four states; 15^3 = 3375 projections are examined.
    Returns first witness for each resource class found.
    """
    found: Dict[str, dict] = {}
    subsets_by_party = [
        [frozenset(c) for r in range(1, len(LOCAL_BASIS) + 1)
         for c in combinations(LOCAL_BASIS, r)]
        for _ in range(3)
    ]
    for S0 in subsets_by_party[0]:
        for S1 in subsets_by_party[1]:
            for S2 in subsets_by_party[2]:
                sub = _project(T, (S0, S1, S2))
                cls = classify_support(sub)
                if cls is not None:
                    name, meta = cls
                    if name not in found:
                        found[name] = {
                            "subsets": (tuple(sorted(S0)), tuple(sorted(S1)), tuple(sorted(S2))),
                            "metadata": meta,
                            "support_size": len(sub),
                        }
    return found


def build_projection_maps(witness: dict):
    """Build local linear maps from a GHZ coordinate-projection witness.

    The two support terms are mapped to |000> and |111> consistently at every
    party, so the image is the canonical GHZ tensor (not merely locally
    equivalent to it).
    """
    support = witness["metadata"]["support"]
    if len(support) != 2:
        raise ValueError("build_projection_maps currently expects a 2-term GHZ witness")
    e0, e1 = support
    maps = []
    for p in range(3):
        m = {e0[p]: {0: Fraction(1)}, e1[p]: {1: Fraction(1)}}
        maps.append(m)
    return maps


def two_copy_block_restriction(rule: int, single_found: Dict[str, dict]) -> dict:
    """Block restriction across two copies.

    If T -> GHZ via local maps P, then T x T -> GHZ x GHZ = diag_4 via P x P.
    Otherwise record rank-1 obstruction when all flattening ranks are 1.
    """
    if "GHZ" in single_found:
        T = rule_tensor(3, rule, 1, group_size=1)
        T2 = tensor_product(T, T)
        # P x P: local state (s1,s2) -> (i1,i2) where s_i is mapped to i_i.
        pmaps = build_projection_maps(single_found["GHZ"])
        block_maps = []
        for p in range(3):
            m = {}
            for s1, out1 in pmaps[p].items():
                for s2, out2 in pmaps[p].items():
                    i1 = next(iter(out1))
                    i2 = next(iter(out2))
                    m[(s1, s2)] = {(i1, i2): Fraction(1)}
            block_maps.append(m)
        out = apply_local_maps(T2, block_maps)
        expected = {
            ((q1, q2), (q1, q2), (q1, q2)): Fraction(1)
            for q1 in (0, 1) for q2 in (0, 1)
        }
        return {
            "block_two_copy_resource": "diag_4 (=2 GHZ bits)",
            "block_two_copy_verified": out == expected,
            "tripod_price_lower_bound_two_copies": Fraction(16, 3),
            "euclidean_price_lower_bound_two_copies": Fraction(6),
            "per_copy_rate_tripod": Fraction(8, 3),
        }
    T = rule_tensor(3, rule, 1, group_size=1)
    ranks = [flattening_rank_q(T, p) for p in range(3)]
    rank1 = all(r == 1 for r in ranks)
    return {
        "block_two_copy_resource": None,
        "block_two_copy_verified": False,
        "flattening_ranks": ranks,
        "rank_one_product_tensor": rank1,
        "no_entangled_resource_restriction_any_copy": rank1,
        "reason": (
            "all flattening ranks are 1, so T is a product tensor (rank 1); "
            "tensor powers stay rank 1, while GHZ/EPR/W/diag_4 all have rank >= 2"
        ) if rank1 else "no GHZ cut witness in bounded single-copy search; block product not attempted",
    }


def run_search_table(rules=None) -> Dict[int, dict]:
    if rules is None:
        rules = NONLINEAR_RULES + CONTROL_RULES
    table = {}
    for rule in rules:
        T = rule_tensor(3, rule, 1, group_size=1)
        found = search_single_copy(T)
        block = two_copy_block_restriction(rule, found)
        table[rule] = {
            "support_size": len(T),
            "flattening_ranks": [flattening_rank_q(T, p) for p in range(3)],
            "single_copy_resources": found,
            "block": block,
        }
    return table
