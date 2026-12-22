"""Frame-optimized search over linear ring/open systems.

A certified price gap between rule A and rule B at scale t means
    min_frame U(A) < min_frame L(B),
where L/U are certified lower/upper bounds on log2 tensor rank after
optimizing over all dihedral output frames.  Then the optimized price P*
satisfies P*_A <= min_frame U(A) < min_frame L(B) <= P*_B.

Factorization is classified from the original (unshifted) dependency graph:
connected bipartite support graph of 2N vertices; repeated size-6 components
correspond to t independent three-cell triples.
"""

from experiments.frames.gf2 import (
    AFFINE_RULES,
    dependency_components,
    factorization_class,
    open_matrix_from_rule,
    ring_matrix_from_rule,
)
from experiments.frames.frames import enumerate_frames, summarize_frames

# Representative linear rules (plus their affine complements have identical
# linear parts and therefore identical frame/cut profiles).
REPRESENTATIVE_RULES = (0, 60, 90, 102, 150, 170, 204, 240)


def analyze_map(F, t, open_chain=False):
    n = len(F)
    components = dependency_components(F, n)
    rows = enumerate_frames(F, t)
    summary = summarize_frames(rows)
    return {
        "t": t,
        "N": n,
        "kind": "open" if open_chain else "ring",
        "components": components,
        "factorization": factorization_class(components, n),
        "summary": summary,
        "num_frames": len(rows),
    }


def analyze_ring_rule(rule, t):
    n = 3 * t
    F = ring_matrix_from_rule(rule, n, steps=t)
    return analyze_map(F, t, open_chain=False)


def analyze_open_rule(rule, t):
    n = 3 * t
    F = open_matrix_from_rule(rule, n, steps=t)
    return analyze_map(F, t, open_chain=True)


def certified_gaps(results, connected_only=True, tol=1e-9):
    """results: dict rule -> analysis dict.  Returns ordered cheaper pairs."""
    rules = sorted(results)
    gaps = []
    for a in rules:
        for b in rules:
            if a == b:
                continue
            ra = results[a]
            rb = results[b]
            if connected_only:
                if ra["factorization"] != "connected" or rb["factorization"] != "connected":
                    continue
            ua = ra["summary"]["min_price_U"]
            lb = rb["summary"]["min_price_L"]
            if ua < lb - tol:
                gaps.append(
                    {
                        "cheaper": a,
                        "expensive": b,
                        "cheaper_min_U": ua,
                        "expensive_min_L": lb,
                        "gap_lower_bound": lb - ua,
                        "cheaper_factorization": ra["factorization"],
                        "expensive_factorization": rb["factorization"],
                    }
                )
    return gaps


def scan_ring_rules(t, rules=REPRESENTATIVE_RULES):
    return {rule: analyze_ring_rule(rule, t) for rule in rules}


def scan_open_rules(t, rules=REPRESENTATIVE_RULES):
    return {rule: analyze_open_rule(rule, t) for rule in rules}


def affine_rules_all():
    return [rule for rule, _coeffs in AFFINE_RULES]
