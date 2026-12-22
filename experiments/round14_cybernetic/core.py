"""Round-14 lane B4 (``cybernetic``) exact core.

Own exact code (stdlib only) for:
- elementary cellular automaton (ECA) primitives, backgrounds/defects,
  reflection conjugation, exact finite-state orbit/cycle analysis;
- finite closure semantics (species/reaction language ``Phi``) exposing the
  closure-kind predicates ``NONEMPTY, FIX, ESC, UNRESOLVED, FIN`` and the
  organizational algebraic predicate ``ALG``;
- exact evaluators for the operational base predicates
  ``REAL, PERSIST, PERTURB_RECOVER, REPAIR, RECRUIT, REPRODUCE``;
- derived organizational/closure predicates and the finite truth-table engine.

Canonical conventions (identical to ROUND14_BRIEF):
- ECA rule ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1``.
- Ring: cell ``i`` is bit ``i``, cell 0 leftmost; neighbours ``(i-1) mod N``
  and ``(i+1) mod N``; line cells ``0..n-1`` with zero padding outside.
- Shift: ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right for s > 0).
- Pure-shift background: minimal period p word ``w`` with
  ``F_R(w) = shift_s(w)``; temporal period ``L = p / gcd(p, s)``; row
  ``B_t[i] = w[(i - s*t) mod p]``.
- Defect: ``D_t = X_t XOR B_t`` relative to the declared background phase.

All arithmetic is exact integer/Boolean/finite-set/multiset arithmetic plus
SHA-256 over deterministic ASCII JSON.  No floating point, RNG or wall clock.
Every finite enumeration declares its caps and bounded checks never prove
unbounded/asymptotic claims.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from math import ceil, gcd
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Hashing / canonical JSON
# ---------------------------------------------------------------------------


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_json(obj: Any) -> str:
    return sha256_text(canonical_json(obj))


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# ECA primitives
# ---------------------------------------------------------------------------


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def word_to_int(word: str) -> int:
    value = 0
    for i, ch in enumerate(word):
        if ch == "1":
            value |= 1 << i
    return value


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def popcount(x: int) -> int:
    return bin(x).count("1")


def occupied(x: int, n: int) -> List[int]:
    return [i for i in range(n) if (x >> i) & 1]


def ring_step_naive(x: int, rule: int, n: int) -> int:
    out = 0
    for i in range(n):
        left = (x >> ((i - 1) % n)) & 1
        center = (x >> i) & 1
        right = (x >> ((i + 1) % n)) & 1
        if rule_output(rule, left, center, right):
            out |= 1 << i
    return out


def ring_step(x: int, rule: int, n: int) -> int:
    """Bitwise ring step used as the compiled/fast simulator."""
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    out = 0
    for i in range(n):
        idx = (((left >> i) & 1) << 2) | (((x >> i) & 1) << 1) | ((right >> i) & 1)
        out |= ((rule >> idx) & 1) << i
    return out


def line_step(x: int, rule: int, n: int) -> int:
    """Open line cells 0..n-1 with zero padding outside."""
    out = 0
    for i in range(n):
        left = (x >> (i - 1)) & 1 if i > 0 else 0
        center = (x >> i) & 1
        right = (x >> (i + 1)) & 1 if i + 1 < n else 0
        if rule_output(rule, left, center, right):
            out |= 1 << i
    return out


def shift_phase(x: int, s: int, n: int) -> int:
    """``shift_s(x)[i] = x[(i - s) mod n]``."""
    s %= n
    if s == 0:
        return x
    out = 0
    for i in range(n):
        out |= ((x >> ((i - s) % n)) & 1) << i
    return out


def reflect_state(x: int, n: int) -> int:
    """Mirror ring/line: bit i -> bit n-1-i."""
    out = 0
    for i in range(n):
        if (x >> i) & 1:
            out |= 1 << (n - 1 - i)
    return out


def reflected_rule(rule: int) -> int:
    """Rule R' with ``f_{R'}(l,c,h) = f_R(h,c,l)`` (left-right mirror)."""
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if rule_output(rule, h, c, l):
                    out |= 1 << (4 * l + 2 * c + h)
    return out


def pure_shift_background(rule: int, word: str) -> Dict[str, Any]:
    """Certify ``F_R(word) = shift_s(word)`` on the periodic word of period p."""
    p = len(word)
    base = word_to_int(word)
    image = ring_step(base, rule, p)
    shifts = [s for s in range(p) if image == shift_phase(base, s, p)]
    if not shifts:
        return {
            "rule": rule,
            "word": word,
            "p": p,
            "image_word": int_to_word(image, p),
            "pure_shift": False,
            "shifts_found": [],
            "shift_s_raw": None,
            "shift_s_signed": None,
            "temporal_period": None,
        }
    s = shifts[0]
    signed = s if s <= p // 2 else s - p
    return {
        "rule": rule,
        "word": word,
        "p": p,
        "image_word": int_to_word(image, p),
        "pure_shift": True,
        "shifts_found": shifts,
        "shift_s_raw": s,
        "shift_s_signed": signed,
        "temporal_period": p // gcd(p, s) if s else 1,
    }


def ring_width_for_period(p: int, width_min: int = 12) -> int:
    return max(1, int(ceil(width_min / p))) * p


def background_row(word: str, s: int, t: int, n: int) -> int:
    p = len(word)
    if n % p != 0:
        raise ValueError("ring width must be a multiple of background period")
    return sum((1 if word[(i - s * t) % p] == "1" else 0) << i for i in range(n))


def defect_row(x: int, word: str, s: int, t: int, n: int) -> int:
    return x ^ background_row(word, s, t, n)


def defect_runs(d: int, n: int) -> List[Tuple[int, str]]:
    """Maximal contiguous defect runs ``(start, word)`` on the ring.

    The all-ones row is a single run starting at 0.  Otherwise runs are split
    at zero cells (ring rotation invariant multiset up to order/start anchor).
    """
    bits = [(d >> i) & 1 for i in range(n)]
    if not any(bits):
        return []
    if all(bits):
        return [(0, "1" * n)]
    zero = bits.index(0)
    runs: List[Tuple[int, str]] = []
    i = (zero + 1) % n
    visited = 0
    while visited < n:
        if bits[i]:
            start = i
            chars = []
            while bits[i] and visited < n:
                chars.append("1")
                i = (i + 1) % n
                visited += 1
            runs.append((start, "".join(chars)))
        else:
            i = (i + 1) % n
            visited += 1
    return runs


def orbit_cycle(
    initial_state: int,
    rule: int,
    n: int,
    temporal_period: int = 1,
    cap: int = 200000,
) -> Dict[str, Any]:
    """Exact finite-state orbit/cycle certificate on ``(state, t mod L)``."""
    seen: Dict[Tuple[int, int], int] = {}
    sequence: List[Tuple[int, int]] = []
    x = initial_state
    phase = 0
    t = 0
    while (x, phase) not in seen and t < cap:
        seen[(x, phase)] = t
        sequence.append((x, phase))
        x = ring_step(x, rule, n)
        phase = (phase + 1) % temporal_period
        t += 1
    closed = (x, phase) in seen
    return {
        "closed": closed,
        "transient": seen[(x, phase)] if closed else None,
        "period": (t - seen[(x, phase)]) if closed else None,
        "orbit_length": len(sequence),
        "cap": cap,
        "sequence": sequence,
    }


# ---------------------------------------------------------------------------
# Finite closure semantics
# ---------------------------------------------------------------------------

OUTCOME_CLASSES = (
    "annihilation",
    "resolved_known",
    "emergent_resolved",
    "unresolved",
    "foreign",
    "cap_escape",
)

CLOSURE_MODEL_KEYS = (
    "id",
    "registry",
    "widths",
    "initial_species",
    "required_structures",
    "required_reactions",
    "reactions",
    "caps",
)


def _species_width(species: str, widths: Dict[str, int]) -> int:
    return int(widths[species]) if species in widths else len(species)


def closure_run(model: Dict[str, Any]) -> Dict[str, Any]:
    """Run one declared finite closure language model.

    Model fields: ``initial_species``, ``registry``, ``widths``, ``reactions``
    (each ``{id, reactants, kind, products?, witness?}`` with kind in
    ``resolved|unresolved|foreign|cap_escape``), ``required_structures``,
    ``required_reactions`` and caps ``max_species, max_width, max_products,
    max_rounds``.

    Semantics: synchronous, inflationary, atomic outcome exclusion.  A round
    with no new species is a capped fixed point (``FIX``).  Escape outcomes
    (``foreign``/``cap_escape``) are recorded in every round including a fixed
    round, so a width/species-truncated fixed point can have ``FIX=true`` and
    ``ESC=true`` simultaneously and is *not* ``FIN``.
    """
    caps = model["caps"]
    max_rounds = int(caps["max_rounds"])
    max_species = int(caps["max_species"])
    max_width = int(caps["max_width"])
    max_products = int(caps["max_products"])
    registry = list(model.get("registry", []))
    widths = {str(k): int(v) for k, v in model.get("widths", {}).items()}
    reactions = list(model.get("reactions", []))

    S = sorted(set(model.get("initial_species", [])))
    initial = list(S)
    rounds: List[Dict[str, Any]] = []
    fixed = False
    unresolved_count = 0
    foreign_count = 0
    cap_escape_count = 0

    for r in range(1, max_rounds + 1):
        before = list(S)
        active = [rx for rx in reactions if all(sp in S for sp in rx["reactants"])]
        new_species: set = set()
        outcomes: List[Dict[str, Any]] = []
        for rx in active:
            kind = rx.get("kind", "resolved")
            rid = rx["id"]
            if kind == "unresolved":
                unresolved_count += 1
                outcomes.append({"reaction": rid, "status": "unresolved"})
                continue
            if kind == "foreign":
                foreign_count += 1
                outcomes.append(
                    {
                        "reaction": rid,
                        "status": "foreign",
                        "witness": rx.get("witness", {"product": rx.get("products", [])}),
                    }
                )
                continue
            if kind == "cap_escape":
                cap_escape_count += 1
                outcomes.append(
                    {
                        "reaction": rid,
                        "status": "cap_escape",
                        "witness": rx.get("witness", {"products": rx.get("products", [])}),
                    }
                )
                continue
            products = list(rx.get("products", []))
            status = "resolved"
            reason = None
            witness = None
            if len(products) > max_products:
                status = "cap_escape"
                reason = "max_products"
                witness = {"reaction": rid, "products": products, "cap": max_products}
            else:
                for sp in products:
                    if sp not in registry:
                        status = "foreign"
                        reason = "product_outside_registry"
                        witness = {"reaction": rid, "species": sp}
                        break
                    if _species_width(sp, widths) > max_width:
                        status = "cap_escape"
                        reason = "max_species_width"
                        witness = {
                            "reaction": rid,
                            "species": sp,
                            "width": _species_width(sp, widths),
                            "cap": max_width,
                        }
                        break
                if status == "resolved":
                    merged = set(S) | set(products)
                    if len(merged) > max_species:
                        status = "cap_escape"
                        reason = "max_species"
                        witness = {"reaction": rid, "size": len(merged), "cap": max_species}
            if status == "cap_escape":
                cap_escape_count += 1
                outcomes.append(
                    {"reaction": rid, "status": status, "reason": reason, "witness": witness}
                )
                continue
            if status == "foreign":
                foreign_count += 1
                outcomes.append(
                    {"reaction": rid, "status": status, "reason": reason, "witness": witness}
                )
                continue
            if not products:
                oclass = "annihilation"
            elif any(sp not in S for sp in products):
                oclass = "emergent_resolved"
            else:
                oclass = "resolved_known"
            new_species.update(sp for sp in products if sp not in S)
            outcomes.append(
                {
                    "reaction": rid,
                    "status": oclass,
                    "products": products,
                }
            )
        new_sorted = sorted(new_species - set(S))
        S = sorted(set(S) | set(new_sorted))
        fixed_round = len(new_sorted) == 0
        rounds.append(
            {
                "round": r,
                "before": before,
                "new": new_sorted,
                "after": list(S),
                "outcomes": outcomes,
                "fixed_round": fixed_round,
            }
        )
        if fixed_round:
            fixed = True
            break

    final = list(S)
    # Algebraic organizational closure on required structures / reactions.
    required_structures = list(model.get("required_structures", []))
    required_reactions = list(model.get("required_reactions", []))
    generated: Dict[str, List[str]] = {}
    for sp in final:
        producers = []
        for rx in reactions:
            if rx.get("kind", "resolved") != "resolved":
                continue
            if sp not in rx.get("products", []):
                continue
            if all(r in final for r in rx["reactants"]):
                producers.append(rx["id"])
        generated[sp] = producers
    product_closed = True
    closed_witness = []
    for rx in required_reactions:
        if all(r in final for r in rx["reactants"]):
            missing = [p for p in rx.get("products", []) if p not in final]
            if missing:
                product_closed = False
                closed_witness.append({"reaction": rx["id"], "missing": missing})
    alg = (
        bool(required_structures)
        and all(sp in final and generated.get(sp) for sp in required_structures)
        and product_closed
    )
    nonempty = len(initial) > 0
    escape = (foreign_count + cap_escape_count) > 0
    unresolved = unresolved_count > 0
    finite = fixed and not escape and not unresolved
    return {
        "id": model.get("id"),
        "initial_species": initial,
        "final_species": final,
        "final_count": len(final),
        "rounds": rounds,
        "rounds_run": len(rounds),
        "fixed_point_within_caps": fixed,
        "escaped": escape,
        "escape_counts": {
            "foreign": foreign_count,
            "cap_escape": cap_escape_count,
        },
        "unresolved_count": unresolved_count,
        "product_closed_on_required_reactions": product_closed,
        "required_reaction_violations": closed_witness,
        "generated_producers": generated,
        "flags": {
            "NONEMPTY": nonempty,
            "FIX": fixed,
            "ESC": escape,
            "UNRESOLVED": unresolved,
            "FIN": finite,
            "ALG": alg,
        },
        "caps": dict(caps),
    }


def grammar_closure(
    elementary: Sequence[str],
    max_width: int,
    max_rounds: int,
    max_species: Optional[int] = None,
    required_structures: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Syntactic concatenation closure ``P_{n+1} = P_n U {ab : |ab| <= W}``.

    Ordered pair concatenation; pairs whose concatenation exceeds ``max_width``
    are counted as width-cap escapes rather than inserted (so a width-truncated
    fixed point has ``FIX`` and ``ESC`` both true).  If ``max_species`` is set,
    a round whose products would exceed the species cap is recorded as a
    species-cap escape and no new species are added in that round (atomic
    exclusion).  Elementary words are declared rule-derived nuclei.
    """
    S = sorted(set(elementary))
    initial = list(S)
    required = list(required_structures or [])
    rounds: List[Dict[str, Any]] = []
    fixed = False
    width_escapes = 0
    species_escapes = 0
    for r in range(1, int(max_rounds) + 1):
        products: set = set()
        round_width_escapes = 0
        for a in sorted(S):
            for b in sorted(S):
                if len(a) + len(b) <= max_width:
                    products.add(a + b)
                else:
                    round_width_escapes += 1
        width_escapes += round_width_escapes
        new = sorted(products - set(S))
        skipped: List[str] = []
        if max_species is not None and len(set(S) | set(new)) > int(max_species):
            species_escapes += 1
            skipped = new
            new = []
        if new:
            S = sorted(set(S) | set(new))
        fixed_round = len(new) == 0
        rounds.append(
            {
                "round": r,
                "before_count": len(S) - len(new),
                "products": len(products),
                "new": new,
                "new_count": len(new),
                "after": list(S),
                "width_cap_escapes": round_width_escapes,
                "species_cap_escape_new_skipped": skipped,
                "fixed_round": fixed_round,
            }
        )
        if fixed_round:
            fixed = True
            break
    final = list(S)
    escape = (width_escapes + species_escapes) > 0
    nonempty = len(initial) > 0
    generated = [
        sp
        for sp in final
        if sp in initial
        or any(
            a + b == sp and len(a) + len(b) <= max_width
            for a in final
            for b in final
        )
    ]
    alg = bool(required) and all(sp in final and sp in generated for sp in required)
    return {
        "initial_species": initial,
        "final_species": final,
        "final_count": len(final),
        "rounds": rounds,
        "rounds_run": len(rounds),
        "fixed_point_within_caps": fixed,
        "escaped": escape,
        "escape_counts": {
            "width_cap_pairs": width_escapes,
            "species_cap_rounds": species_escapes,
        },
        "flags": {
            "NONEMPTY": nonempty,
            "FIX": fixed,
            "ESC": escape,
            "UNRESOLVED": False,
            "FIN": fixed and not escape,
            "ALG": alg,
        },
        "caps": {
            "max_width": int(max_width),
            "max_rounds": int(max_rounds),
            "max_species": None if max_species is None else int(max_species),
        },
    }


# ---------------------------------------------------------------------------
# Base / derived predicates
# ---------------------------------------------------------------------------

BASE_PREDICATES = (
    "NONEMPTY",
    "FIX",
    "ESC",
    "UNRESOLVED",
    "FIN",
    "ALG",
    "REAL",
    "PERSIST",
    "PERTURB_RECOVER",
    "REPAIR",
    "RECRUIT",
    "REPRODUCE",
)

DERIVED_PREDICATES: Tuple[Tuple[str, str, Callable[[Dict[str, bool]], bool]], ...] = (
    ("VACUOUS", "not NONEMPTY and not REAL", lambda b: (not b["NONEMPTY"]) and (not b["REAL"])),
    (
        "ALG_ONLY",
        "NONEMPTY and not (REAL and PERSIST)",
        lambda b: b["NONEMPTY"] and not (b["REAL"] and b["PERSIST"]),
    ),
    ("DYNAMICAL_CLOSED", "REAL and PERSIST", lambda b: b["REAL"] and b["PERSIST"]),
    ("ORG_UNIT", "ALG and REAL", lambda b: b["ALG"] and b["REAL"]),
    (
        "SELF_MAINTAINING",
        "PERSIST and PERTURB_RECOVER and REPAIR",
        lambda b: b["PERSIST"] and b["PERTURB_RECOVER"] and b["REPAIR"],
    ),
    (
        "MAINTAIN",
        "PERSIST and ALG and REAL and PERTURB_RECOVER and REPAIR",
        lambda b: b["PERSIST"] and b["ALG"] and b["REAL"] and b["PERTURB_RECOVER"] and b["REPAIR"],
    ),
    (
        "ORG_CLOSURE",
        "FIN and ALG and REAL and PERSIST and PERTURB_RECOVER and REPAIR",
        lambda b: b["FIN"]
        and b["ALG"]
        and b["REAL"]
        and b["PERSIST"]
        and b["PERTURB_RECOVER"]
        and b["REPAIR"],
    ),
    (
        "RECRUIT_MAINTAINED",
        "MAINTAIN and RECRUIT",
        lambda b: b["PERSIST"]
        and b["ALG"]
        and b["REAL"]
        and b["PERTURB_RECOVER"]
        and b["REPAIR"]
        and b["RECRUIT"],
    ),
    (
        "REPRODUCE_MAINTAINED",
        "MAINTAIN and REPRODUCE",
        lambda b: b["PERSIST"]
        and b["ALG"]
        and b["REAL"]
        and b["PERTURB_RECOVER"]
        and b["REPAIR"]
        and b["REPRODUCE"],
    ),
)


def derive_predicates(base: Dict[str, bool]) -> Dict[str, bool]:
    out = {k: bool(base[k]) for k in BASE_PREDICATES}
    for name, _formula, fn in DERIVED_PREDICATES:
        out[name] = bool(fn(out))
    return out


def _all_atoms() -> List[str]:
    return list(BASE_PREDICATES) + [name for name, _f, _fn in DERIVED_PREDICATES]


# Definitional semantic constraints (derived from operational definitions):
AXIOMS: Tuple[Tuple[str, Callable[[Dict[str, bool]], bool]], ...] = (
    ("FIN -> FIX", lambda b: (not b["FIN"]) or b["FIX"]),
    ("FIN -> not ESC", lambda b: (not b["FIN"]) or (not b["ESC"])),
    ("FIN -> not UNRESOLVED", lambda b: (not b["FIN"]) or (not b["UNRESOLVED"])),
    ("ALG -> NONEMPTY", lambda b: (not b["ALG"]) or b["NONEMPTY"]),
)


def enumeration_models() -> List[Dict[str, bool]]:
    """All 2^12 base assignments satisfying declared definitional axioms."""
    models = []
    n = len(BASE_PREDICATES)
    for bits in range(1 << n):
        b = {name: bool((bits >> i) & 1) for i, name in enumerate(BASE_PREDICATES)}
        if all(rule_fn(b) for _name, rule_fn in AXIOMS):
            models.append(b)
    return models


def truth_table() -> Dict[str, Any]:
    """Exact implication enumeration over constrained finite truth assignments."""
    models = enumeration_models()
    enums = []
    for b in models:
        full = derive_predicates(b)
        enums.append(full)
    atoms = _all_atoms()
    implications = []
    non_implications = []
    for lhs in atoms:
        for rhs in atoms:
            if lhs == rhs:
                continue
            counter = None
            for full in enums:
                if full[lhs] and not full[rhs]:
                    counter = {
                        "true_base": [k for k in BASE_PREDICATES if full[k]],
                        "true_derived": [k for k in atoms if k not in BASE_PREDICATES and full[k]],
                    }
                    break
            if counter is None:
                implications.append({"lhs": lhs, "rhs": rhs, "models_checked": len(enums)})
            else:
                non_implications.append({"lhs": lhs, "rhs": rhs, "countermodel": counter})
    return {
        "base_predicates": list(BASE_PREDICATES),
        "derived_predicates": [
            {"name": name, "formula": formula} for name, formula, _fn in DERIVED_PREDICATES
        ],
        "axioms": [name for name, _fn in AXIOMS],
        "models_total_unconstrained": 1 << len(BASE_PREDICATES),
        "models_after_axioms": len(enums),
        "atoms": atoms,
        "ordered_pairs_checked": len(atoms) * (len(atoms) - 1),
        "implications": implications,
        "implication_count": len(implications),
        "non_implications": non_implications,
        "non_implication_count": len(non_implications),
        "note": (
            "truth-functional implications over the declared Boolean semantics; "
            "operational CA/synthetic witnesses for headline invalid implications "
            "are verified separately in the concrete model suite"
        ),
    }


# ---------------------------------------------------------------------------
# Exact CA model evaluation (REAL / PERSIST / PERTURB_RECOVER / REPAIR /
# RECRUIT / REPRODUCE)
# ---------------------------------------------------------------------------


def class_membership(
    spec: Dict[str, Any],
    state: int,
    t: int,
    n: int,
    background_word: Optional[str],
    background_shift: Optional[int],
) -> bool:
    """Evaluate a declared observation/organization-class predicate exactly."""
    kind = spec["kind"]
    if kind == "exact_row_equals":
        return state == int(spec["row"])
    if background_word is None:
        raise ValueError("defect-based class requires a declared background")
    d = defect_row(state, background_word, int(background_shift), t, n)
    count = popcount(d)
    if kind == "defect_count_equals":
        return count == int(spec["value"])
    if kind == "defect_count_at_most":
        return count <= int(spec["value"])
    if kind == "defect_count_in_set":
        return count in set(int(v) for v in spec["values"])
    if kind == "defect_in_window":
        lo, hi = int(spec["lo"]), int(spec["hi"])
        return any(lo <= pos < hi for pos in occupied(d, n))
    raise ValueError(f"unknown class spec kind: {kind}")


def _event_states(model: Dict[str, Any], cells: Sequence[int], horizon: int) -> Dict[str, Any]:
    n = int(model["n"])
    rule = int(model["rule"])
    initial = int(model["initial_row"])
    mask = 0
    for cell in cells:
        mask |= 1 << (int(cell) % n)
    state = initial ^ mask
    check = (state ^ initial) == mask
    rows = []
    x = state
    for _t in range(horizon + 1):
        rows.append(x)
        x = ring_step(x, rule, n)
    return {"mask": mask, "state": state, "mask_verified": check, "rows": rows}


def _recovery_check(
    model: Dict[str, Any],
    events: Sequence[Dict[str, Any]],
    target_spec: Dict[str, Any],
    T: int,
    horizon: int,
) -> Dict[str, Any]:
    n = int(model["n"])
    bg = model.get("background")
    word = bg["word"] if bg else None
    s = bg["shift_s_raw"] if bg else None
    details = []
    for ev in events:
        data = _event_states(model, ev["cells"], horizon)
        members = [
            class_membership(target_spec, data["rows"][t], t, n, word, s)
            for t in range(horizon + 1)
        ]
        recovery_time = None
        for t in range(1, min(T, horizon) + 1):
            if all(members[k] for k in range(t, horizon + 1)):
                recovery_time = t
                break
        details.append(
            {
                "id": ev["id"],
                "cells": [int(c) % n for c in ev["cells"]],
                "mask_verified": data["mask_verified"],
                "recovered": recovery_time is not None,
                "recovery_time": recovery_time,
                "class_trace": [int(b) for b in members],
                "final_state": data["rows"][-1],
                "final_in_class": members[-1],
            }
        )
    passed = len(events) > 0 and all(d["recovered"] and d["mask_verified"] for d in details)
    return {
        "passed": passed,
        "events": len(details),
        "recovered": sum(1 for d in details if d["recovered"]),
        "T": int(T),
        "horizon": int(horizon),
        "nonempty_event_set": len(events) > 0,
        "details": details,
    }


def _realization_check(model: Dict[str, Any]) -> Dict[str, Any]:
    """Exact one-step reaction realization check against the declared witness."""
    n = int(model["n"])
    rule = int(model["rule"])
    initial = int(model["initial_row"])
    bg = model.get("background")
    if bg is None:
        return {"realized": False, "reason": "no_background_declared", "checks": {}}
    word, s = bg["word"], int(bg["shift_s_raw"])
    d0 = defect_row(initial, word, s, 0, n)
    x1 = ring_step(initial, rule, n)
    d1 = defect_row(x1, word, s, 1, n)
    rx = model.get("realization")
    if rx is None:
        return {"realized": False, "reason": "no_realization_record", "checks": {}}
    reactant_mask = 0
    reactant_overlap = False
    reactant_species = []
    for species, cells in rx.get("reactant_placements", []):
        reactant_species.append(species)
        for cell in cells:
            bit = 1 << (int(cell) % n)
            if reactant_mask & bit:
                reactant_overlap = True
            reactant_mask |= bit
    product_mask = 0
    product_overlap = False
    for _species, cells in rx.get("product_placements", []):
        for cell in cells:
            bit = 1 << (int(cell) % n)
            if product_mask & bit:
                product_overlap = True
            product_mask |= bit
    product_multiset = list(rx.get("product_multiset", []))
    vocabulary = set(model.get("vocabulary", []))
    vocab_ok = all(sp in vocabulary for sp in product_multiset)
    nonempty_products = len(product_multiset) > 0
    structure_coverage = True
    required_species = model.get("required_structure_species", [])
    if required_species:
        structure_coverage = all(
            (sp in product_multiset) or (sp in reactant_species)
            for sp in required_species
        )
    checks = {
        "reactant_mask_equals_D0": reactant_mask == d0,
        "reactant_overlap_free": not reactant_overlap,
        "product_mask_equals_D1": product_mask == d1,
        "product_overlap_free": not product_overlap,
        "product_multiset_nonempty": nonempty_products,
        "product_species_in_vocabulary": vocab_ok,
        "required_structure_covered": structure_coverage,
    }
    realized = all(checks.values())
    return {
        "realized": realized,
        "reason": None if realized else "failed_checks",
        "checks": checks,
        "D0": int_to_word(d0, n),
        "D1": int_to_word(d1, n),
        "product_multiset": product_multiset,
        "vocabulary_size": len(vocabulary),
        "declared_reaction": rx.get("reaction_id"),
    }


def viability(event: Dict[str, Any], required_structures: Sequence[str]) -> bool:
    if not event.get("alive", False):
        return False
    have = Counter(event.get("structures", []))
    need = Counter(required_structures)
    return all(have[k] >= v for k, v in need.items())


def reproduction_check(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Exact copy-trace reachability/heredity checker.

    Conditions (all required, non-vacuous):
    S1 single viable parent at t=0 with no parent;
    S2 at some t1 >= 1 at least ``min_viable_copies`` viable descendants of the
       parent exist (lineage chain);
    S3 some descendant introduces a mark change allowed by
       ``allowed_variation[parent_mark]``;
    S4 some viable descendant of the variant entity (later time) carries the
       variant mark (inheritance).
    """
    trace = list(spec.get("trace", []))
    req = list(spec.get("required_structures", []))
    allowed = spec.get("allowed_variation", {})
    min_copies = int(spec.get("min_viable_copies", 2))
    by_id = {e["id"]: e for e in trace}
    times = sorted(set(int(e["t"]) for e in trace))

    def lineage_to_root(eid: str, root_id: str) -> bool:
        seen = set()
        cur = by_id.get(eid)
        while cur is not None and cur["id"] not in seen:
            if cur["id"] == root_id:
                return True
            seen.add(cur["id"])
            parent = cur.get("parent")
            if parent is None:
                return False
            cur = by_id.get(parent)
        return False

    t0_entities = [e for e in trace if int(e["t"]) == 0]
    t0_viable = [e for e in t0_entities if viability(e, req)]
    single_parent = (
        len(t0_entities) == 1
        and len(t0_viable) == 1
        and t0_viable[0].get("parent") is None
    )
    parent = t0_viable[0] if t0_viable else None
    descendants = []
    if parent is not None:
        for e in trace:
            if e["id"] == parent["id"]:
                continue
            if int(e["t"]) >= 1 and lineage_to_root(e["id"], parent["id"]):
                descendants.append(e)
    viable_desc = [e for e in descendants if viability(e, req)]
    copies_ok = False
    copies_witness = None
    if parent is not None and min_copies >= 2:
        for t1 in times:
            if t1 < 1:
                continue
            count = sum(1 for e in viable_desc if int(e["t"]) <= t1)
            if count >= min_copies:
                copies_ok = True
                copies_witness = {"t1": t1, "viable_descendants": count}
                break
    variation_introduced = False
    variation_entity = None
    if parent is not None:
        pm = parent.get("mark")
        allowed_marks = set(allowed.get(pm, []))
        for e in descendants:
            if e.get("mark") != pm and e.get("mark") in allowed_marks:
                variation_introduced = True
                variation_entity = e
                break
    variation_inherited = False
    inherited_witness = None
    if variation_entity is not None:
        for e in viable_desc:
            if int(e["t"]) > int(variation_entity["t"]) and e.get("mark") == variation_entity.get("mark"):
                if lineage_to_root(e["id"], variation_entity["id"]):
                    variation_inherited = True
                    inherited_witness = {
                        "variant_entity": variation_entity["id"],
                        "variant_mark": variation_entity.get("mark"),
                        "inheriting_entity": e["id"],
                        "inheriting_time": int(e["t"]),
                    }
                    break
    conditions = {
        "single_viable_parent": single_parent,
        "min_viable_copies": copies_ok,
        "variation_introduced": variation_introduced,
        "variation_inherited": variation_inherited,
    }
    return {
        "reproduce": all(conditions.values()),
        "conditions": conditions,
        "min_viable_copies": min_copies,
        "copies_witness": copies_witness,
        "variation_witness": (
            {"entity": variation_entity["id"], "mark": variation_entity.get("mark")}
            if variation_entity
            else None
        ),
        "inheritance_witness": inherited_witness,
        "trace_entities": len(trace),
        "descendants": len(descendants),
        "viable_descendants": len(viable_desc),
    }


def multiset_recruitment_check(spec: Dict[str, Any]) -> Dict[str, Any]:
    """Exact multiset uptake accounting for abstract RECRUIT models."""
    requirements = list(spec.get("requirements", []))
    uptake = list(spec.get("uptake_reactions", []))
    resources = set(spec.get("resources", []))
    internal = set(spec.get("internal_vocabulary", []))
    environment = set(spec.get("environment_vocabulary", []))
    allowed = internal | environment
    require_realization = bool(spec.get("require_realization", False))
    realization_ok = bool(spec.get("realization_ok", False))
    details = []
    for req in requirements:
        comp = req["component"]
        need_net = int(req.get("min_net_production", 1))
        found = None
        reasons = []
        for rx in uptake:
            reactants = Counter(rx.get("reactants", []))
            products = Counter(rx.get("products", []))
            unknown = sorted((set(reactants) | set(products)) - allowed)
            consumes_resource = sum(reactants[r] for r in resources) >= 1
            net = products[comp] - reactants[comp]
            ok = (not unknown) and consumes_resource and net >= need_net
            if require_realization and not realization_ok:
                ok = False
            if ok:
                found = {
                    "reaction": rx.get("id"),
                    "unknown_species": unknown,
                    "resource_consumed": {r: reactants[r] for r in sorted(resources)},
                    "net_component_production": net,
                }
                break
            reasons.append(
                {
                    "reaction": rx.get("id"),
                    "unknown_species": unknown,
                    "resource_consumed": consumes_resource,
                    "net_component_production": net,
                }
            )
        details.append(
            {
                "component": comp,
                "satisfied": found is not None,
                "witness": found,
                "rejected_candidates": reasons,
            }
        )
    passed = len(requirements) > 0 and all(d["satisfied"] for d in details)
    return {
        "passed": passed,
        "requirements": len(requirements),
        "satisfied": sum(1 for d in details if d["satisfied"]),
        "nonempty_requirement_set": len(requirements) > 0,
        "require_realization": require_realization,
        "realization_ok": realization_ok,
        "details": details,
    }


def evaluate_ca_organization(model: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluate all base predicates on a declared exact CA organization model."""
    n = int(model["n"])
    rule = int(model["rule"])
    initial = int(model["initial_row"])
    horizon = int(model["horizon"])
    caps = model["caps"]
    bg = model.get("background")
    word = bg["word"] if bg else None
    shift_s = int(bg["shift_s_raw"]) if bg else None
    temporal_period = int(bg["temporal_period"]) if bg else 1
    org_spec = model["organization_class"]
    target_spec = model.get("repair_target_class", org_spec)

    rows = []
    x = initial
    for _t in range(horizon + 1):
        rows.append(x)
        x = ring_step(x, rule, n)
    defects = [
        defect_row(rows[t], word, shift_s, t, n) if word is not None else rows[t]
        for t in range(horizon + 1)
    ]
    defect_counts = [popcount(d) for d in defects]
    members = [
        class_membership(org_spec, rows[t], t, n, word, shift_s)
        for t in range(horizon + 1)
    ]
    persist = all(members)

    cycle = orbit_cycle(initial, rule, n, temporal_period, int(caps.get("cycle_cap", 200000)))
    cycle_members = [
        class_membership(org_spec, st, ph, n, word, shift_s)
        for st, ph in cycle["sequence"]
    ] if word is not None or org_spec.get("kind") == "exact_row_equals" else []
    # class_membership for exact_row ignores background; defect row not needed.
    all_time_certified = bool(cycle["closed"]) and persist and all(cycle_members)

    closure_flags = model.get("closure_flags")
    if closure_flags is None:
        raise ValueError("model must carry closure_flags from closure_run/grammar_closure")

    realization = _realization_check(model)

    perturbations = model.get("perturbations", [])
    perturb = _recovery_check(
        model,
        perturbations,
        org_spec,
        int(caps.get("recover_T", 8)),
        int(caps.get("recover_horizon", 32)),
    )
    damages = model.get("damages", [])
    repair = _recovery_check(
        model,
        damages,
        target_spec,
        int(caps.get("repair_T", 8)),
        int(caps.get("repair_horizon", 32)),
    )

    # Recruitment: CA spatial witness if declared, otherwise abstract multiset.
    recruit_ca_events = model.get("recruitments")
    if recruit_ca_events is not None:
        recruit = _recovery_check(
            model,
            recruit_ca_events,
            org_spec,
            int(caps.get("recruit_T", 8)),
            int(caps.get("recruit_horizon", 32)),
        )
        recruit["mode"] = "spatial_trajectory"
    else:
        recruit = multiset_recruitment_check(model.get("recruitment", {}))
        recruit["mode"] = "multiset_accounting"

    # Reproduction: declared copy trace; else declared single-entity CA trace
    # with no heritable mark channel (variation impossible by declaration).
    if "reproduction" in model:
        repro = reproduction_check(model["reproduction"])
        repro["mode"] = "declared_copy_trace"
    else:
        required_species = list(model.get("required_structure_species", []))
        trace = [
            {
                "t": 0,
                "id": "seed",
                "parent": None,
                "mark": "m0",
                "alive": True,
                "structures": required_species,
            }
        ]
        repro = reproduction_check(
            {
                "trace": trace,
                "required_structures": required_species,
                "allowed_variation": {"m0": []},
                "min_viable_copies": int(caps.get("reproduction_min_copies", 2)),
            }
        )
        repro["mode"] = "ca_single_entity_no_mark_channel"
        repro["max_defect_copies_observed"] = max(defect_counts) if defect_counts else 0
        repro["copy_observed"] = any(c >= 2 for c in defect_counts)

    base = {
        "NONEMPTY": bool(closure_flags["NONEMPTY"]),
        "FIX": bool(closure_flags["FIX"]),
        "ESC": bool(closure_flags["ESC"]),
        "UNRESOLVED": bool(closure_flags["UNRESOLVED"]),
        "FIN": bool(closure_flags["FIN"]),
        "ALG": bool(closure_flags["ALG"]),
        "REAL": bool(realization["realized"]),
        "PERSIST": bool(persist),
        "PERTURB_RECOVER": bool(perturb["passed"]),
        "REPAIR": bool(repair["passed"]),
        "RECRUIT": bool(recruit["passed"]),
        "REPRODUCE": bool(repro["reproduce"]),
    }
    return {
        "id": model.get("id"),
        "description": model.get("description"),
        "rule": rule,
        "n": n,
        "geometry": model.get("geometry", "ring"),
        "background": bg,
        "initial_row": initial,
        "initial_word": int_to_word(initial, n),
        "horizon": horizon,
        "defect_counts": defect_counts,
        "class_trace": [int(b) for b in members],
        "final_in_class": members[-1],
        "cycle": {
            "closed": cycle["closed"],
            "transient": cycle["transient"],
            "period": cycle["period"],
            "orbit_length": cycle["orbit_length"],
            "cap": cycle["cap"],
            "cycle_all_in_class": all(cycle_members) if cycle_members else False,
        },
        "all_time_persistence_certified": all_time_certified,
        "predicates": base,
        "derived": {
            k: v
            for k, v in derive_predicates(base).items()
            if k not in BASE_PREDICATES
        },
        "details": {
            "realization": realization,
            "perturbation_recovery": perturb,
            "repair": repair,
            "recruitment": recruit,
            "reproduction": repro,
            "closure_caps": closure_flags.get("caps"),
        },
    }
