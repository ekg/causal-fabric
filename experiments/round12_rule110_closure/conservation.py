"""Exact rational conservation nullspace over the declared resolved reaction subtable.

Lane ``rule110-closure``.  Equations are ``count_out - count_in = 0`` for every
resolved reaction entry whose incoming and outgoing species are in the declared
species set.  ``unresolved``, ``foreign`` and uncatalogued rows are excluded
and counted.  No microscopic conservation or physical interpretation is claimed:
the basis is proved only relative to the declared resolved reaction subtable.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Optional, Sequence

from . import core

RESOLVED_KINDS = (
    "annihilation",
    "resolved_known",
    "non_colliding",
    "emergent_resolved",
)


def rational_nullspace(rows: Sequence[Sequence[Fraction]], n_vars: int) -> Dict:
    mat = [[Fraction(x) for x in row] for row in rows]
    for row in mat:
        if len(row) != n_vars:
            raise ValueError("row width must equal n_vars")
    n_rows = len(mat)
    pivot_cols: List[int] = []
    r = 0
    for c in range(n_vars):
        piv = None
        for i in range(r, n_rows):
            if mat[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        pv = mat[r][c]
        mat[r] = [x / pv for x in mat[r]]
        for i in range(n_rows):
            if i != r and mat[i][c] != 0:
                factor = mat[i][c]
                mat[i] = [a - factor * b for a, b in zip(mat[i], mat[r])]
        pivot_cols.append(c)
        r += 1
    free_cols = [c for c in range(n_vars) if c not in pivot_cols]
    basis: List[List[Fraction]] = []
    for f in free_cols:
        vec = [Fraction(0) for _ in range(n_vars)]
        vec[f] = Fraction(1)
        for i, pcol in enumerate(pivot_cols):
            vec[pcol] = -mat[i][f]
        basis.append(vec)
    checks = 0
    failures = 0
    for row in rows:
        for vec in basis:
            checks += 1
            if sum(Fraction(a) * b for a, b in zip(row, vec)) != 0:
                failures += 1
    def fmt(fr: Fraction) -> str:
        return f"{fr.numerator}/{fr.denominator}"

    return {
        "rank": len(pivot_cols),
        "nullity": len(free_cols),
        "pivot_variables": list(pivot_cols),
        "free_variables": list(free_cols),
        "basis_vectors": [[fmt(x) for x in vec] for vec in basis],
        "verification": {"checks": checks, "failures": failures},
    }


def compute_conservation_basis(
    reaction_table: Dict[str, Dict],
    species_ids: Sequence[str],
    caps: Optional[Dict] = None,
) -> Dict:
    ids = sorted(species_ids)
    idx = {sid: i for i, sid in enumerate(ids)}
    rows: List[List[Fraction]] = []
    excluded_unresolved = 0
    excluded_foreign = 0
    excluded_uncatalogued = 0
    considered = 0
    for key_str in sorted(reaction_table):
        entry = reaction_table[key_str]
        kind = entry["outcome_kind"]
        if kind == "unresolved":
            excluded_unresolved += 1
            continue
        if kind == "foreign":
            excluded_foreign += 1
            continue
        if kind not in RESOLVED_KINDS:
            raise ValueError(f"unknown outcome_kind {kind!r}")
        outgoing = list(entry.get("outgoing_species", []))
        incoming = list(entry.get("incoming", []))
        if any(sid not in idx for sid in outgoing) or any(
            sid not in idx for sid in incoming
        ):
            excluded_uncatalogued += 1
            continue
        vec = [Fraction(0) for _ in ids]
        for sid in incoming:
            vec[idx[sid]] -= 1
        for sid in outgoing:
            vec[idx[sid]] += 1
        rows.append(vec)
        considered += 1
    ns = rational_nullspace(rows, len(ids))
    integral = all(x.endswith("/1") for vec in ns["basis_vectors"] for x in vec)
    out = {
        "field": "Q_exact_rational",
        "variables": ids,
        "equations": len(rows),
        "rows_considered": considered,
        "rank": ns["rank"],
        "nullity": ns["nullity"],
        "pivot_variables": ns["pivot_variables"],
        "free_variables": ns["free_variables"],
        "basis_vectors": ns["basis_vectors"],
        "basis_integral": integral,
        "verification": ns["verification"],
        "excluded": {
            "unresolved": excluded_unresolved,
            "foreign": excluded_foreign,
            "uncatalogued": excluded_uncatalogued,
        },
        "scope": (
            "proved relative to the declared resolved reaction subtable only; "
            "excluded unresolved/foreign rows are not tested"
        ),
    }
    if integral:
        out["basis_vectors_integer"] = [
            [int(x.split("/")[0]) for x in vec] for vec in ns["basis_vectors"]
        ]
    if caps is not None:
        out["caps_sha256"] = core.sha256_json(caps)
    return out
