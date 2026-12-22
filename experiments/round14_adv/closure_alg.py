"""Fresh exact algebraic-organization analysis (fixed points, closed sets, cores)."""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple


def _reaction_masks(
    V: Sequence[str], experiments: Sequence[Dict[str, Any]], resolved_classes: Sequence[str]
) -> Tuple[List[Tuple[int, int]], int]:
    idx = {v: i for i, v in enumerate(V)}
    resolved = set(resolved_classes)
    out = set()
    rows = 0
    for e in experiments:
        if e.get("outcome_class") not in resolved:
            continue
        incoming = list(e.get("incoming_ids", []))
        outgoing = list(e.get("outgoing_ids", []))
        if sorted(incoming) == sorted(outgoing):
            continue
        if any(p not in idx for p in outgoing):
            continue
        im = 0
        for x in incoming:
            im |= 1 << idx[x]
        om = 0
        for x in outgoing:
            om |= 1 << idx[x]
        out.add((im, om))
        rows += 1
    return sorted(out), rows


def _prod(mask: int, impl: Sequence[Tuple[int, int]]) -> int:
    add = 0
    for im, om in impl:
        if mask & im == im:
            add |= om
    return add


def _closure(mask: int, impl: Sequence[Tuple[int, int]]) -> int:
    while True:
        nm = mask | _prod(mask, impl)
        if nm == mask:
            return mask
        mask = nm


def _next_closure(a: int, n: int, impl: Sequence[Tuple[int, int]]) -> Optional[int]:
    for i in range(n - 1, -1, -1):
        bit = 1 << i
        if a & bit:
            continue
        b = _closure((a & (bit - 1)) | bit, impl)
        if (b & (bit - 1)) & ~a == 0:
            return b
    return None


def analyze(
    V: Sequence[str],
    experiments: Sequence[Dict[str, Any]],
    resolved_classes: Sequence[str],
    max_closed: int = 30000,
) -> Dict[str, Any]:
    V = sorted(V)
    idx = {v: i for i, v in enumerate(V)}
    impl, resolved_rows = _reaction_masks(V, experiments, resolved_classes)
    full = (1 << len(V)) - 1
    S = full
    hist = [bin(S).count("1")]
    while True:
        P = _prod(S, impl)
        if P == S:
            break
        S = P
        hist.append(bin(S).count("1"))
    Gmask = S
    gidx = [i for i in range(len(V)) if (Gmask >> i) & 1]
    newidx = {old: k for k, old in enumerate(gidx)}
    implg = []
    for im, om in impl:
        if im & ~Gmask:
            continue
        nim = 0
        nom = 0
        for old in gidx:
            if (im >> old) & 1:
                nim |= 1 << newidx[old]
            if (om >> old) & 1:
                nom |= 1 << newidx[old]
        implg.append((nim, nom))
    implg = sorted(set(implg))
    n = len(gidx)
    cur = _closure(0, implg)
    closed = [cur]
    capped = False
    while True:
        nxt = _next_closure(cur, n, implg)
        if nxt is None or nxt == cur:
            break
        if len(closed) >= max_closed:
            capped = True
            break
        closed.append(nxt)
        cur = nxt
    orgs = []
    for X in closed:
        if X and _prod(X, implg) == X:
            members = sorted(V[gidx[k]] for k in range(n) if (X >> k) & 1)
            orgs.append(members)
    # inclusion-minimal organizations
    min_cores = []
    for o in orgs:
        so = set(o)
        if not any(set(other) < so for other in orgs):
            # internal experiment accounting
            class_counts: Counter = Counter()
            internal_resolved = 0
            internal_unresolved = 0
            escapes = []
            for e in experiments:
                inc = list(e.get("incoming_ids", []))
                if not inc or any(x not in so for x in inc):
                    continue
                oc = e.get("outcome_class")
                class_counts[oc] += 1
                if oc in set(resolved_classes):
                    internal_resolved += 1
                    outs = list(e.get("outgoing_ids", []))
                    if any(p not in so for p in outs):
                        escapes.append(e.get("experiment_id"))
                if oc in ("unresolved", "unresolved_cap"):
                    internal_unresolved += 1
            min_cores.append(
                {
                    "size": len(o),
                    "species_ids": o,
                    "internal_experiment_class_counts": dict(class_counts),
                    "internal_resolved_reactive_experiments": internal_resolved,
                    "internal_unresolved_experiments": internal_unresolved,
                    "closure_escape_count": len(escapes),
                    "robust_no_unresolved_internal_pairs": internal_unresolved == 0,
                }
            )
    min_cores.sort(key=lambda c: (c["size"], c["species_ids"]))
    return {
        "vocabulary_size": len(V),
        "reaction_mask_count": len(impl),
        "resolved_reactive_rows": resolved_rows,
        "descending_iteration_sizes": hist,
        "greatest_fixed_point_size": len(gidx),
        "greatest_fixed_point_ids": sorted(V[i] for i in gidx),
        "closed_sets_enumerated": len(closed),
        "closed_enumeration_capped": capped,
        "organizations": orgs,
        "organization_count": len(orgs),
        "organization_sizes": sorted(len(o) for o in orgs),
        "minimal_cores": min_cores,
    }
