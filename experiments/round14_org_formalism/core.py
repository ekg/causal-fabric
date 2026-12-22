"""Exact reference core for Round-14 lane A1 (``org_formalism``).

This module formalizes the operational data model shared by later Round-14
lanes.  It keeps three closure notions strictly separate:

* **Algebraic closure** of a finite species/reaction language state under an
  inflationary synchronous update operator ``Phi``.
* **Dynamical closure**: an exact finite spacetime realization witness under
  the project ECA convention, with direct microscopic evolution, deterministic
  hashes, and an optional event/interface checkpoint certificate.
* **Organizational closure / self-maintenance**: a declared organization
  ``O`` (persistent structures, reaction set, environment boundary/interface,
  caps, gauge, readout) together with exact operational predicates
  ``PERSIST``, ``ALG``, ``REAL``, ``PERTURB_RECOVER``, ``REPAIR``,
  ``RECRUIT``, ``REPRODUCE`` and the declared composition ``MAINTAIN``.

All arithmetic is exact integer / Boolean / finite-set / multiset arithmetic;
all hashing is SHA-256 over deterministic ASCII JSON.  No floating point, RNG,
wall-clock or unordered-iteration dependence occurs in this module.

Canonical conventions (project ``context.md`` / ``ROUND14_BRIEF.md``):

* ECA rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``.
* Ring: cell ``i`` is bit ``i``; cell 0 is leftmost; neighbours are
  ``(i-1) mod N`` and ``(i+1) mod N``.
* Line: cell ``i`` is bit ``i`` of a declared width window; outside cells carry
  declared background/boundary bits (zero padding is the zero background).
* Shift: ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right for
  ``s > 0``).
* Pure-shift background: word ``w`` of minimal period ``p`` with
  ``F_R(w) = shift_s(w)``; temporal period ``L = p / gcd(p, s)`` and
  ``F_R^t(w)[i] = w[(i - s*t - phi) mod p]`` for declared phase ``phi``.
* Defect relative to a declared background phase: ``D_t = X_t XOR B_t``.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from itertools import product
from math import gcd
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# Declared vocabularies (machine-readable formalism summary uses these)
# ---------------------------------------------------------------------------

CONVENTIONS: Dict[str, str] = {
    "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
    "ring": "cell i is bit i of an integer; cell 0 leftmost; neighbours (i-1) mod N and (i+1) mod N",
    "line": "cell i is bit i of an integer; positions 0..n-1; outside cells carry declared background/boundary bits",
    "shift": "shift_s(w)[i] = w[(i - s) mod p]; pattern moves right for s > 0",
    "background": "word w minimal period p with F_R(w)=shift_s(w); L=p/gcd(p,s); F_R^t(w)[i]=w[(i - s*t - phi) mod p]",
    "defect": "D_t = X_t XOR B_t relative to declared background phase",
    "exactness": "exact integer/Boolean/finite-set/multiset arithmetic and SHA-256 over ASCII JSON; no floating point/RNG/wall clock",
}

OUTCOME_CLASSES: Tuple[str, ...] = (
    "annihilation",
    "resolved_known",
    "non_colliding",
    "emergent_resolved",
    "unresolved",
    "foreign",
    "cap_escape",
)

CLOSURE_MODALITIES: Dict[str, str] = {
    "strong_closure": "non-empty species present; Phi fixed point; every declared/probed key resolved inside S; no unresolved/foreign/cap_escape outcome",
    "weak_closure": "non-empty species present; Phi fixed point; no foreign/cap_escape outcome; unresolved outcomes permitted and reported",
    "round_fixed_point": "Phi(L) == L: one complete round adds no new species",
    "cap_escape": "some declared product expands outside declared finite caps (width/species/product budget) with exact witness",
    "unresolved": "some probed reaction key has no resolved outcome (uncatalogued or explicitly unresolved/realize-hook rejected)",
    "foreign": "some outcome contains a product outside the declared species vocabulary with exact witness",
    "hierarchy_bounded": "no fixed point within declared max_rounds; each round adds at least one species (bounded evidence only)",
    "vacuous": "no species present in the declared language state",
    "non_closure": "foreign or cap_escape witness (the declared language family is not closed)",
}

#: Declared predicate names and formulas used by the finite truth-table checker.
BASE_PREDICATES: Tuple[str, ...] = (
    "PERSIST",
    "ALG",
    "REAL",
    "PERTURB_RECOVER",
    "REPAIR",
    "RECRUIT",
    "REPRODUCE",
)
DERIVED_PREDICATES: Tuple[Tuple[str, str], ...] = (
    ("ORG_UNIT", "ALG and REAL"),
    ("MAINTAIN", "PERSIST and ALG and REAL and PERTURB_RECOVER and REPAIR"),
)
PREDICATE_NAMES: Tuple[str, ...] = BASE_PREDICATES + tuple(n for n, _ in DERIVED_PREDICATES)
MAINTAIN_REQUIRED: Tuple[str, ...] = (
    "PERSIST",
    "ALG",
    "REAL",
    "PERTURB_RECOVER",
    "REPAIR",
)


# ---------------------------------------------------------------------------
# Hashing helpers
# ---------------------------------------------------------------------------


def canonical_json(obj: Any) -> str:
    """Deterministic ASCII JSON (sorted keys, compact separators)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_json(obj: Any) -> str:
    return sha256_text(canonical_json(obj))


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def to_jsonable(obj: Any) -> Any:
    """Recursively convert tuples/sets and tuple keys into deterministic JSON."""
    if isinstance(obj, dict):
        out: Dict[str, Any] = {}
        for key, value in obj.items():
            if isinstance(key, str):
                jkey = key
            elif isinstance(key, tuple):
                jkey = key_to_string(key)
            else:
                jkey = str(key)
            out[jkey] = to_jsonable(value)
        return out
    if isinstance(obj, (list, tuple)):
        return [to_jsonable(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted((to_jsonable(v) for v in obj), key=lambda x: canonical_json(x))
    if obj is None or isinstance(obj, (str, int, bool)):
        return obj
    raise TypeError(f"object of type {type(obj).__name__} is not JSON-serializable here")


# ---------------------------------------------------------------------------
# Exact ECA, word and background primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, centre: int, right: int) -> int:
    if not 0 <= int(rule) <= 255:
        raise ValueError(f"ECA rule must be 0..255, got {rule}")
    for bit in (left, centre, right):
        if bit not in (0, 1):
            raise ValueError("binary CA symbols must be 0 or 1")
    return (int(rule) >> (4 * int(left) + 2 * int(centre) + int(right))) & 1


def word_to_int(word: str) -> int:
    if not word:
        raise ValueError("empty word")
    out = 0
    for i, ch in enumerate(word):
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            out |= 1 << i
    return out


def int_to_word(x: int, n: int) -> str:
    if n <= 0:
        raise ValueError("width must be positive")
    if x < 0 or x >> n:
        raise ValueError("integer has bits outside requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def rotate_word(word: str, shift: int) -> str:
    """Cyclic word rotation ``rotate_word(w,s)[i] = w[(i-s) mod n]``."""
    n = len(word)
    if n == 0:
        raise ValueError("empty word")
    shift %= n
    return "".join(word[(i - shift) % n] for i in range(n))


def rotate_int(x: int, shift: int, n: int) -> int:
    return word_to_int(rotate_word(int_to_word(x, n), shift))


def minimal_spatial_period(word: str) -> int:
    n = len(word)
    for d in range(1, n + 1):
        if n % d == 0 and all(word[i] == word[i % d] for i in range(n)):
            return d
    return n


def canonical_rotation_word(word: str) -> str:
    return min(word[i:] + word[:i] for i in range(len(word)))


def background_bit(word: str, shift: int, phase: int, t: int, i: int) -> int:
    p = len(word)
    if p == 0:
        raise ValueError("background word must be non-empty")
    return 1 if word[(i - shift * t - phase) % p] == "1" else 0


def background_row_word(word: str, shift: int, phase: int, t: int, n: int) -> str:
    return "".join(str(background_bit(word, shift, phase, t, i)) for i in range(n))


def ring_step_int(x: int, rule: int, n: int) -> int:
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    if x < 0 or x >> n:
        raise ValueError("row has bits outside ring")
    out = 0
    for i in range(n):
        b = rule_bit(
            rule,
            (x >> ((i - 1) % n)) & 1,
            (x >> i) & 1,
            (x >> ((i + 1) % n)) & 1,
        )
        if b:
            out |= 1 << i
    return out & mask


def line_step_int(
    x: int, rule: int, width: int, left_bit: int = 0, right_bit: int = 0
) -> int:
    if width <= 0:
        raise ValueError("line width must be positive")
    if x < 0 or x >> width:
        raise ValueError("row has bits outside line window")
    out = 0
    for i in range(width):
        l = (x >> (i - 1)) & 1 if i > 0 else left_bit
        c = (x >> i) & 1
        h = (x >> (i + 1)) & 1 if i + 1 < width else right_bit
        if rule_bit(rule, l, c, h):
            out |= 1 << i
    return out


def ring_step_word(word: str, rule: int) -> str:
    return int_to_word(ring_step_int(word_to_int(word), rule, len(word)), len(word))


def line_step_word(
    word: str, rule: int, left_bit: int = 0, right_bit: int = 0
) -> str:
    return int_to_word(
        line_step_int(word_to_int(word), rule, len(word), left_bit, right_bit),
        len(word),
    )


# ---------------------------------------------------------------------------
# Algebraic closure: language state and inflationary operator Phi
# ---------------------------------------------------------------------------


def _normalize_outcome_spec(spec: Any) -> Tuple[str, Tuple[str, ...], str]:
    """Return ``(kind, products, reason)`` with kind in products/unresolved/foreign."""
    if spec is None:
        return ("unresolved", (), "missing_outcome")
    if isinstance(spec, str):
        if spec == "unresolved":
            return ("unresolved", (), "explicit_unresolved")
        if spec == "foreign":
            return ("foreign", (), "explicit_foreign")
        return ("products", (spec,), "single_species_shorthand")
    if isinstance(spec, dict):
        kind = spec.get("kind", spec.get("status", "products"))
        reason = str(spec.get("reason", ""))
        if kind == "unresolved":
            return ("unresolved", (), reason or "explicit_unresolved")
        if kind == "foreign":
            products = tuple(spec.get("products", ()))
            return ("foreign", products, reason or "explicit_foreign")
        if kind in ("products", "resolved", "annihilation", "outcome"):
            products = tuple(spec.get("products", ()))
            return ("products", products, reason)
        raise ValueError(f"unknown outcome kind {kind!r}")
    if isinstance(spec, (list, tuple)):
        return ("products", tuple(spec), "")
    raise ValueError(f"unsupported outcome spec {spec!r}")


def canonical_outcome_spec(spec: Any) -> Dict[str, Any]:
    kind, products, reason = _normalize_outcome_spec(spec)
    return {"kind": kind, "products": list(products), "reason": reason}


def key_to_string(key: Sequence[str]) -> str:
    return "+".join(str(x) for x in key)


def string_to_key(text: str) -> Tuple[str, ...]:
    if text == "":
        return ()
    return tuple(text.split("+"))


def language_state_to_dict(state: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministic JSON-able view of a language state (for hashing/output)."""
    species = state.get("species", {})
    registry = state.get("registry", species)
    table = state.get("reaction_table", {})
    out: Dict[str, Any] = {
        "species": {sid: dict(species[sid]) for sid in sorted(species)},
        "registry": {sid: dict(registry[sid]) for sid in sorted(registry)},
        "reaction_table": {
            key_to_string(k): canonical_outcome_spec(table[k])
            for k in sorted(table, key=lambda k: tuple(k))
        },
        "collision_arity": int(state.get("collision_arity", 2)),
        "collision_mode": str(state.get("collision_mode", "all_keys")),
        "declared_keys": [key_to_string(k) for k in sorted(state.get("declared_keys", []))],
        "caps": {str(k): state.get("caps", {})[k] for k in sorted(state.get("caps", {}))},
    }
    return out


def language_state_hash(state: Dict[str, Any]) -> str:
    return sha256_json(language_state_to_dict(state))


def probe_keys(state: Dict[str, Any]) -> List[Tuple[str, ...]]:
    """Declared/probed reaction keys for one ``Phi`` collision phase."""
    mode = state.get("collision_mode", "all_keys")
    table = state.get("reaction_table", {})
    if mode == "declared_keys":
        keys = state.get("declared_keys")
        if keys is None:
            keys = list(table.keys())
        return sorted({tuple(k) for k in keys}, key=lambda k: tuple(k))
    if mode == "all_keys":
        arity = int(state.get("collision_arity", 2))
        species = sorted(state.get("species", {}))
        return list(product(species, repeat=arity))
    raise ValueError(f"unknown collision_mode {mode!r}")


def phi_step(
    state: Dict[str, Any],
    discover_hook: Optional[Callable[[Dict[str, Any]], Dict[str, Dict[str, Any]]]] = None,
    realize_hook: Optional[Callable[[str], bool]] = None,
) -> Dict[str, Any]:
    """One synchronous inflationary algebraic-closure round.

    Phase order is recorded explicitly: ``discover -> collide -> extend ->
    realize -> minimize``.  Outcome semantics are atomic: an outcome containing
    any foreign or cap-escaping product is excluded from extension as a whole
    and recorded with an exact witness.  ``realize_hook`` defaults to ``None``
    (identity), so algebraic closure is independent of spatial realizability by
    default; a declared hook that rejects a species classifies that outcome as
    ``unresolved`` with reason ``realize_hook_rejected``.
    """
    registry = {k: dict(v) for k, v in state.get("registry", state["species"]).items()}
    species_before = {k: dict(v) for k, v in state["species"].items()}
    table = {tuple(k): v for k, v in state.get("reaction_table", {}).items()}
    caps = dict(state.get("caps", {}))
    max_width = caps.get("max_species_width")
    max_species = caps.get("max_species")
    max_products = caps.get("max_products_per_reaction")

    state_hash_before = language_state_hash(state)

    # Phase 1: discover (declared optional hook; candidates must be registered)
    discovered: Dict[str, Dict[str, Any]] = {}
    discover_record = {"hook_declared": discover_hook is not None, "added": [], "rejected": []}
    if discover_hook is not None:
        candidates = discover_hook(state)
        for sid in sorted(candidates or {}):
            spec = dict(candidates[sid])
            if sid in species_before:
                continue
            width = spec.get("width", 0)
            if max_width is not None and width > max_width:
                discover_record["rejected"].append(
                    {"species": sid, "reason": "max_species_width", "width": width}
                )
                continue
            if max_species is not None and len(species_before) + len(discovered) + 1 > max_species:
                discover_record["rejected"].append(
                    {"species": sid, "reason": "max_species"}
                )
                continue
            registry.setdefault(sid, dict(spec))
            discovered[sid] = dict(spec)
            discover_record["added"].append(sid)

    current_species_ids: Set[str] = set(species_before) | set(discovered)
    keys = probe_keys({**state, "species": {**species_before, **discovered}})
    # Declared keys referencing species not yet present are not active this round.
    active_keys = [k for k in keys if all(sp in current_species_ids for sp in k)]
    inactive_keys = [k for k in keys if k not in active_keys]

    new_species: Dict[str, Dict[str, Any]] = {}
    outcome_records: List[Dict[str, Any]] = []
    outcome_counts: Counter = Counter()
    cap_escape_witnesses: List[Dict[str, Any]] = []
    foreign_witnesses: List[Dict[str, Any]] = []
    unresolved_keys: List[Dict[str, Any]] = []
    realize_rejected: List[Dict[str, Any]] = []
    provenance_edges: List[Dict[str, Any]] = []

    for key in active_keys:
        key = tuple(key)
        spec = table.get(key, None)
        hint, products, reason = _normalize_outcome_spec(spec)
        record: Dict[str, Any] = {
            "key": list(key),
            "key_string": key_to_string(key),
            "raw_kind": hint,
            "products": list(products),
            "reason": reason,
        }
        if hint == "unresolved":
            cls = "unresolved"
            record["outcome_class"] = cls
            unresolved_keys.append({"key": list(key), "key_string": key_to_string(key), "reason": reason})
        elif hint == "foreign":
            cls = "foreign"
            record["outcome_class"] = cls
            witness = {
                "key": list(key),
                "key_string": key_to_string(key),
                "products": list(products),
                "reason": reason or "explicit_foreign",
            }
            foreign_witnesses.append(witness)
            record["witness"] = witness
        elif len(products) == 0:
            cls = "annihilation"
            record["outcome_class"] = cls
        else:
            foreign_products = [p for p in products if p not in registry]
            cap_issues: List[Dict[str, Any]] = []
            if len(products) > (max_products if max_products is not None else len(products)):
                cap_issues.append({"issue": "max_products_per_reaction", "value": len(products), "cap": max_products})
            for p in products:
                if p in registry:
                    w = registry[p].get("width", 0)
                    if max_width is not None and w > max_width:
                        cap_issues.append(
                            {"issue": "max_species_width", "species": p, "width": w, "cap": max_width}
                        )
            new_products = sorted({p for p in products if p in registry and p not in current_species_ids})
            if max_species is not None and len(current_species_ids) + len(new_species) + len(new_products) > max_species:
                cap_issues.append(
                    {
                        "issue": "max_species",
                        "current": len(current_species_ids),
                        "new_in_outcome": len(new_products),
                        "new_so_far": len(new_species),
                        "cap": max_species,
                    }
                )
            if foreign_products:
                cls = "foreign"
                witness = {
                    "key": list(key),
                    "key_string": key_to_string(key),
                    "foreign_products": foreign_products,
                    "products": list(products),
                }
                foreign_witnesses.append(witness)
                record["witness"] = witness
            elif cap_issues:
                cls = "cap_escape"
                witness = {
                    "key": list(key),
                    "key_string": key_to_string(key),
                    "products": list(products),
                    "issues": cap_issues,
                }
                cap_escape_witnesses.append(witness)
                record["witness"] = witness
            else:
                rejected = []
                if realize_hook is not None:
                    for p in sorted(set(products)):
                        if not realize_hook(p):
                            rejected.append(p)
                if rejected:
                    cls = "unresolved"
                    info = {
                        "key": list(key),
                        "key_string": key_to_string(key),
                        "reason": "realize_hook_rejected",
                        "rejected_species": rejected,
                    }
                    realize_rejected.append(info)
                    unresolved_keys.append(info)
                    record["witness"] = info
                else:
                    if new_products:
                        cls = "emergent_resolved"
                        for p in new_products:
                            new_species[p] = dict(registry[p])
                            edge = {
                                "round": int(state.get("round", 0)) + 1,
                                "key_string": key_to_string(key),
                                "product": p,
                                "provenance": "declared_reaction_table",
                            }
                            provenance_edges.append(edge)
                    else:
                        cls = "resolved_known"
            record["outcome_class"] = cls
        outcome_counts[cls] += 1
        outcome_records.append(record)

    # Phase 5: minimize (canonical dedup only; default never removes a species)
    minimize_record = {"duplicates_removed": [], "removed": []}
    species_after = {**species_before, **discovered, **new_species}
    inflationary_ok = set(species_before).issubset(set(species_after))
    changed = bool(discovered or new_species)

    new_state: Dict[str, Any] = {
        "species": species_after,
        "registry": registry,
        "reaction_table": table,
        "collision_arity": int(state.get("collision_arity", 2)),
        "collision_mode": str(state.get("collision_mode", "all_keys")),
        "declared_keys": list(state.get("declared_keys", [])),
        "caps": caps,
        "round": int(state.get("round", 0)) + 1,
        "provenance": list(state.get("provenance", [])) + provenance_edges,
    }
    state_hash_after = language_state_hash(new_state)
    return {
        "state_before": state,
        "state_after": new_state,
        "round": int(state.get("round", 0)) + 1,
        "keys_probed": [list(k) for k in active_keys],
        "inactive_declared_keys": [list(k) for k in inactive_keys],
        "phase_records": {
            "discover": discover_record,
            "collide": {"keys_probed": len(active_keys), "outcome_records": outcome_records},
            "extend": {
                "new_species": sorted(new_species),
                "new_species_count": len(new_species),
            },
            "realize": {
                "hook_declared": realize_hook is not None,
                "rejected": realize_rejected,
            },
            "minimize": minimize_record,
        },
        "outcome_records": outcome_records,
        "outcome_counts": dict(sorted(outcome_counts.items())),
        "new_species": sorted(new_species),
        "cap_escape_witnesses": cap_escape_witnesses,
        "foreign_witnesses": foreign_witnesses,
        "unresolved_keys": unresolved_keys,
        "provenance_edges": provenance_edges,
        "inflationary_ok": inflationary_ok,
        "changed": changed,
        "state_hash_before": state_hash_before,
        "state_hash_after": state_hash_after,
    }


def evaluate_closure_modalities(
    final_step: Dict[str, Any], stop_reason: str, final_species: Sequence[str]
) -> Dict[str, Any]:
    """Evaluate declared closure modalities from the final round record."""
    species_present = len(final_species) > 0
    has_cap_escape = bool(final_step["cap_escape_witnesses"])
    has_foreign = bool(final_step["foreign_witnesses"])
    has_unresolved = bool(final_step["unresolved_keys"])
    round_fixed_point = stop_reason == "fixed_point"
    vacuous = not species_present
    weak_closure = species_present and round_fixed_point and not has_cap_escape and not has_foreign
    strong_closure = weak_closure and not has_unresolved
    hierarchy_bounded = (not vacuous) and (not round_fixed_point)
    if vacuous:
        verdict = "vacuous"
    elif has_cap_escape:
        verdict = "cap_escape_non_closure"
    elif has_foreign:
        verdict = "foreign_non_closure"
    elif hierarchy_bounded:
        verdict = "hierarchy_bounded"
    elif strong_closure:
        verdict = "strong_closure"
    elif weak_closure:
        verdict = "weak_closure_unresolved"
    else:
        verdict = "round_fixed_point_only"
    return {
        "species_present": species_present,
        "strong_closure": strong_closure,
        "weak_closure": weak_closure,
        "round_fixed_point": round_fixed_point,
        "cap_escape": has_cap_escape,
        "unresolved": has_unresolved,
        "foreign": has_foreign,
        "hierarchy_bounded": hierarchy_bounded,
        "non_closure": has_cap_escape or has_foreign,
        "vacuous": vacuous,
        "closure_verdict": verdict,
    }


def phi_iterate(
    state: Dict[str, Any],
    max_rounds: int,
    discover_hook: Optional[Callable[[Dict[str, Any]], Dict[str, Dict[str, Any]]]] = None,
    realize_hook: Optional[Callable[[str], bool]] = None,
) -> Dict[str, Any]:
    """Iterate ``Phi`` to a declared fixed point or ``max_rounds`` cap."""
    if max_rounds < 1:
        raise ValueError("max_rounds must be >= 1")
    current = state
    steps: List[Dict[str, Any]] = []
    stop_reason = "max_rounds"
    for _ in range(max_rounds):
        step = phi_step(current, discover_hook=discover_hook, realize_hook=realize_hook)
        steps.append(step)
        current = step["state_after"]
        if not step["changed"]:
            stop_reason = "fixed_point"
            break
    final_step = steps[-1]
    final_species = sorted(current["species"])
    modalities = evaluate_closure_modalities(final_step, stop_reason, final_species)
    strict_rounds = sum(1 for s in steps if s["new_species"])
    return {
        "initial_species": sorted(state["species"]),
        "final_species": final_species,
        "final_state": current,
        "orbit_species": [sorted(s["state_before"]["species"]) for s in steps] + [final_species],
        "steps": steps,
        "rounds_run": len(steps),
        "strict_rounds": strict_rounds,
        "stop_reason": stop_reason,
        "modalities": modalities,
        "inflationary_all_rounds": all(s["inflationary_ok"] for s in steps),
        "deterministic_state_hashes": [s["state_hash_after"] for s in steps],
    }


def orbit_report_to_json(report: Dict[str, Any]) -> Dict[str, Any]:
    """Strip in-memory state objects from an orbit report for JSON output."""
    return {
        "initial_species": report["initial_species"],
        "final_species": report["final_species"],
        "final_species_registry": {
            sid: report["final_state"]["species"][sid] for sid in report["final_species"]
        },
        "orbit_species": report["orbit_species"],
        "rounds_run": report["rounds_run"],
        "strict_rounds": report["strict_rounds"],
        "stop_reason": report["stop_reason"],
        "modalities": report["modalities"],
        "inflationary_all_rounds": report["inflationary_all_rounds"],
        "deterministic_state_hashes": report["deterministic_state_hashes"],
        "rounds": [
            {
                "round": s["round"],
                "keys_probed": s["keys_probed"],
                "outcome_counts": s["outcome_counts"],
                "new_species": s["new_species"],
                "cap_escape_witnesses": s["cap_escape_witnesses"],
                "foreign_witnesses": s["foreign_witnesses"],
                "unresolved_keys": s["unresolved_keys"],
                "realize": s["phase_records"]["realize"],
                "discover": s["phase_records"]["discover"],
                "minimize": s["phase_records"]["minimize"],
                "inflationary_ok": s["inflationary_ok"],
                "changed": s["changed"],
                "state_hash_before": s["state_hash_before"],
                "state_hash_after": s["state_hash_after"],
            }
            for s in report["steps"]
        ],
    }


# ---------------------------------------------------------------------------
# Dynamical closure: spacetime realization witness
# ---------------------------------------------------------------------------


def _window_indices(window: Dict[str, Any], n: int) -> List[int]:
    mode = window.get("mode", "full")
    if mode == "full":
        return list(range(n))
    if mode == "interval":
        lo = int(window["lo"])
        hi = int(window["hi"])
        if not (0 <= lo < hi <= n):
            raise ValueError(f"invalid observation window {window!r} for n={n}")
        return list(range(lo, hi))
    raise ValueError(f"unknown window mode {mode!r}")


def evolve_witness(witness: Dict[str, Any]) -> Dict[str, Any]:
    """Exact direct microscopic evolution of a declared spacetime witness."""
    rule = int(witness["rule"])
    geometry = witness["geometry"]
    n = int(witness["n"])
    background = witness["background"]
    bg_word = str(background["word"])
    bg_shift = int(background.get("shift", 0))
    bg_phase = int(background.get("phase", 0))
    initial_word = str(witness["initial_word"])
    horizon = int(witness["horizon"])
    if len(initial_word) != n:
        raise ValueError("initial_word length must equal n")
    if horizon < 0:
        raise ValueError("horizon must be non-negative")
    p = len(bg_word)
    if p == 0:
        raise ValueError("background word must be non-empty")

    rows: List[str] = [initial_word]
    background_rows: List[str] = [background_row_word(bg_word, bg_shift, bg_phase, 0, n)]
    x = word_to_int(initial_word)
    for t in range(horizon):
        if geometry == "ring":
            x = ring_step_int(x, rule, n)
        elif geometry == "line":
            left = background_bit(bg_word, bg_shift, bg_phase, t, -1)
            right = background_bit(bg_word, bg_shift, bg_phase, t, n)
            x = line_step_int(x, rule, n, left, right)
        else:
            raise ValueError(f"unknown geometry {geometry!r}")
        rows.append(int_to_word(x, n))
        background_rows.append(background_row_word(bg_word, bg_shift, bg_phase, t + 1, n))

    row_sha256 = [sha256_text(r) for r in rows]
    defect_positions: List[List[int]] = []
    for rw, bw in zip(rows, background_rows):
        defect_positions.append([i for i in range(n) if rw[i] != bw[i]])
    payload = {
        "rule": rule,
        "geometry": geometry,
        "n": n,
        "background": {
            "word": bg_word,
            "period": minimal_spatial_period(bg_word),
            "shift": bg_shift,
            "phase": bg_phase,
        },
        "initial_word": initial_word,
        "horizon": horizon,
        "rows": rows,
    }
    trajectory_sha256 = sha256_json(payload)
    return {
        "rule": rule,
        "geometry": geometry,
        "n": n,
        "background": payload["background"],
        "initial_word": initial_word,
        "horizon": horizon,
        "rows": rows,
        "background_rows": background_rows,
        "row_sha256": row_sha256,
        "initial_sha256": row_sha256[0],
        "final_sha256": row_sha256[-1],
        "trajectory_sha256": trajectory_sha256,
        "payload": payload,
        "defect_positions_by_time": defect_positions,
    }


def verify_witness(witness: Dict[str, Any]) -> Dict[str, Any]:
    """Verify stored hashes and optional event/interface certificate."""
    evolution = evolve_witness(witness)
    stored = witness.get("hashes", {})
    checks = 0
    mismatches: List[Dict[str, Any]] = []
    fields = (
        "trajectory_sha256",
        "initial_sha256",
        "final_sha256",
        "row_sha256",
    )
    for field in fields:
        if field in stored:
            checks += 1
            actual = evolution[field]
            if stored[field] != actual:
                mismatches.append({"field": field, "stored": stored[field], "actual": actual})
    event = witness.get("event_certificate")
    event_result: Dict[str, Any] = {"present": event is not None, "verified": False}
    if event is not None:
        checkpoints = event.get("checkpoints", [])
        events = event.get("events", [])
        ev_mismatches: List[Dict[str, Any]] = []
        ev_checks = 0
        for cp in checkpoints:
            t = int(cp["t"])
            ev_checks += 1
            if not (0 <= t <= evolution["horizon"]):
                ev_mismatches.append({"t": t, "issue": "checkpoint_outside_horizon"})
                continue
            if evolution["rows"][t] != cp["row_word"]:
                ev_mismatches.append(
                    {
                        "t": t,
                        "expected": cp["row_word"],
                        "actual": evolution["rows"][t],
                    }
                )
        covers_start = any(int(cp["t"]) == 0 for cp in checkpoints)
        covers_horizon = any(int(cp["t"]) == evolution["horizon"] for cp in checkpoints)
        event_verified = (
            bool(events)
            and ev_checks > 0
            and not ev_mismatches
            and covers_start
            and covers_horizon
        )
        event_result = {
            "present": True,
            "method": event.get("method", "event_interface_checkpoints"),
            "events_declared": len(events),
            "checkpoints": ev_checks,
            "mismatches": ev_mismatches,
            "covers_start": covers_start,
            "covers_horizon": covers_horizon,
            "verified": event_verified,
        }
    verified = not mismatches
    return {
        "verified": verified,
        "hash_checks": checks,
        "hash_mismatches": mismatches,
        "stored_hash_fields_present": checks > 0,
        "event_certificate": event_result,
        "evolution": evolution,
    }


def attach_witness_hashes(witness: Dict[str, Any]) -> Dict[str, Any]:
    """Return a copy of ``witness`` with exact computed hashes attached."""
    evolution = evolve_witness(witness)
    out = dict(witness)
    out["hashes"] = {
        "trajectory_sha256": evolution["trajectory_sha256"],
        "initial_sha256": evolution["initial_sha256"],
        "final_sha256": evolution["final_sha256"],
        "row_sha256": evolution["row_sha256"],
    }
    return out


def observations_from_evolution(
    evolution: Dict[str, Any], window: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """Canonical observation records at every declared time ``0..horizon``."""
    n = evolution["n"]
    if window is None:
        window = {"mode": "full"}
    indices = _window_indices(window, n)
    records: List[Dict[str, Any]] = []
    for t, row in enumerate(evolution["rows"]):
        bg = evolution["background_rows"][t]
        window_word = "".join(row[i] for i in indices)
        ones_in_window = window_word.count("1")
        defect_positions = [i for i in indices if row[i] != bg[i]]
        records.append(
            {
                "t": t,
                "row_word": row,
                "background_word": bg,
                "window": window,
                "window_word": window_word,
                "ones_in_window": ones_in_window,
                "full_ones": row.count("1"),
                "defect_positions": defect_positions,
                "defect_count": len(defect_positions),
            }
        )
    return records


def in_class(observation: Dict[str, Any], spec: Dict[str, Any]) -> bool:
    """Evaluate a declared observation/readout class predicate exactly."""
    kind = spec.get("kind")
    if kind == "ones_count_equals":
        return observation["ones_in_window"] == int(spec["value"])
    if kind == "exact_row_equals":
        return observation["row_word"] == spec["word"]
    if kind == "window_equals":
        return observation["window_word"] == spec["word"]
    if kind == "at_most_defects":
        return observation["defect_count"] <= int(spec["value"])
    if kind == "defect_set_equals":
        return sorted(observation["defect_positions"]) == sorted(spec["positions"])
    if kind == "always":
        return True
    if kind == "never":
        return False
    raise ValueError(f"unknown class spec {spec!r}")


def observations_all_in_class(
    observations: Sequence[Dict[str, Any]], spec: Dict[str, Any]
) -> Dict[str, Any]:
    failures = []
    for obs in observations:
        if not in_class(obs, spec):
            failures.append(obs["t"])
    return {
        "truth": len(failures) == 0 and len(observations) > 0,
        "checked_times": len(observations),
        "failure_times": failures,
        "first_failure_t": failures[0] if failures else None,
        "class_spec": spec,
    }


def verify_pure_shift_background(
    rule: int,
    word: str,
    shift: int,
    phase: int,
    geometry: str,
    n: int,
    time_checks: int,
) -> Dict[str, Any]:
    """Exact check ``F_R(B_t) = B_{t+1}`` on the declared geometry."""
    p = len(word)
    checks = 0
    mismatches = 0
    for t in range(time_checks):
        b_t = background_row_word(word, shift, phase, t, n)
        b_next = background_row_word(word, shift, phase, t + 1, n)
        if geometry == "ring":
            got = ring_step_word(b_t, rule)
        else:
            left = background_bit(word, shift, phase, t, -1)
            right = background_bit(word, shift, phase, t, n)
            got = line_step_word(b_t, rule, left, right)
        checks += 1
        if got != b_next:
            mismatches += 1
    period = minimal_spatial_period(word)
    temporal_period = period // gcd(period, shift % period) if period else 0
    return {
        "rule": rule,
        "word": word,
        "minimal_period": period,
        "shift_raw": shift,
        "shift_mod_p": shift % p,
        "phase": phase,
        "temporal_period_L": temporal_period,
        "geometry": geometry,
        "n": n,
        "time_checks": checks,
        "mismatches": mismatches,
        "pure_shift_verified": mismatches == 0,
    }


# ---------------------------------------------------------------------------
# Exact relation between abstract reactions and realized configurations
# ---------------------------------------------------------------------------


def defect_set_at_time(
    evolution: Dict[str, Any], t: int, window: Optional[Dict[str, Any]] = None
) -> Set[int]:
    if window is None:
        window = {"mode": "full"}
    indices = _window_indices(window, evolution["n"])
    return set(i for i in indices if evolution["rows"][t][i] != evolution["background_rows"][t][i])


def decode_defect_multiset(
    defect_positions: Iterable[int],
    embeddings: Dict[str, Sequence[int]],
    candidate_species: Sequence[str],
    anchor_range: Dict[str, int],
    allowed_positions: Set[int],
    max_solutions: int = 100,
) -> Dict[str, Any]:
    """Exact bounded tiling of a defect mask by declared species shapes.

    A species is represented by a tuple of integer offsets relative to an
    anchor.  Placements must be pairwise disjoint and contained in
    ``allowed_positions``.  The decoder returns all distinct product multisets
    found up to ``max_solutions``; it is exact within the declared caps.
    """
    remaining_all = frozenset(defect_positions)
    anchors = list(range(int(anchor_range["lo"]), int(anchor_range["hi"]) + 1))
    candidates = sorted(candidate_species)
    placements: Dict[Tuple[str, int], frozenset] = {}
    for sid in candidates:
        if sid not in embeddings:
            continue
        shape = tuple(int(o) for o in embeddings[sid])
        if not shape:
            continue
        for a in anchors:
            cells = frozenset(a + o for o in shape)
            if cells and cells <= allowed_positions:
                placements[(sid, a)] = cells

    solutions: Set[Tuple[str, ...]] = set()
    truncated = False
    explored = 0

    def recurse(remaining: frozenset, multiset: List[str]) -> None:
        nonlocal truncated, explored
        if truncated:
            return
        if not remaining:
            solutions.add(tuple(sorted(multiset)))
            if len(solutions) >= max_solutions:
                truncated = True
            return
        if len(multiset) > max_solutions:
            truncated = True
            return
        p = min(remaining)
        for sid in candidates:
            for a in anchors:
                cells = placements.get((sid, a))
                if cells is None:
                    continue
                if p not in cells:
                    continue
                if not cells <= remaining:
                    continue
                explored += 1
                recurse(remaining - cells, multiset + [sid])
                if truncated:
                    return

    if not remaining_all:
        solutions.add(())
        return {
            "defect_positions": [],
            "solutions": [[]],
            "unique_solution": True,
            "truncated": False,
            "explored": 0,
            "candidate_species": candidates,
            "anchor_range": anchor_range,
        }
    recurse(remaining_all, [])
    sorted_solutions = [list(s) for s in sorted(solutions)]
    return {
        "defect_positions": sorted(remaining_all),
        "solutions": sorted_solutions,
        "unique_solution": len(sorted_solutions) == 1,
        "truncated": truncated,
        "explored": explored,
        "candidate_species": candidates,
        "anchor_range": anchor_range,
    }


def _multiset_tuple(values: Iterable[str]) -> Tuple[str, ...]:
    return tuple(sorted(values))


def verify_reaction_realization(
    witness: Dict[str, Any],
    reaction: Dict[str, Any],
    mapping: Dict[str, Any],
    embeddings: Dict[str, Sequence[int]],
    registry_species: Sequence[str],
) -> Dict[str, Any]:
    """Verify an exact abstract-reaction-to-spacetime realization record.

    Checks (i) declared reactant placements reconstruct the witness initial
    defect mask exactly, (ii) witness hashes verify, (iii) the exact direct
    evolution at the mapping horizon is tiled by declared species shapes into
    the reaction product multiset.  All checks are exact within declared caps.
    """
    verification = verify_witness(witness)
    evolution = verification["evolution"]
    n = evolution["n"]
    window = mapping.get("observation_window", {"mode": "full"})
    allowed = set(_window_indices(window, n))

    # (i) Reactant placement reconstruction of the initial defect mask.
    initial_defects = defect_set_at_time(evolution, 0, window)
    expected_initial: Set[int] = set()
    placements_record = []
    overlap_violations = []
    for placement in mapping.get("reactant_placements", []):
        sid = placement["species"]
        anchor = int(placement["anchor"])
        if sid not in embeddings:
            overlap_violations.append({"issue": "unknown_species", "species": sid})
            continue
        cells = {anchor + int(o) for o in embeddings[sid]}
        if expected_initial & cells:
            overlap_violations.append({"issue": "overlapping_reactant_placement", "species": sid, "anchor": anchor})
        expected_initial |= cells
        placements_record.append({"species": sid, "anchor": anchor, "cells": sorted(cells)})
    initial_match = (not overlap_violations) and (expected_initial == initial_defects)

    horizon_time = int(mapping.get("time", evolution["horizon"]))
    observed_defects = defect_set_at_time(evolution, horizon_time, window)
    candidate_species = sorted(
        set(mapping.get("decode_species", reaction["products"]))
        | set(registry_species)
    )
    anchor_range = mapping.get("anchor_range", {"lo": 0, "hi": n - 1})
    decoded = decode_defect_multiset(
        observed_defects,
        embeddings,
        candidate_species,
        anchor_range,
        allowed,
        max_solutions=int(mapping.get("max_solutions", 100)),
    )
    expected_products = sorted(reaction.get("products", []))
    matched = any(sol == expected_products for sol in decoded["solutions"])
    cap_ok = not decoded["truncated"]
    realized = bool(verification["verified"] and initial_match and matched and cap_ok)
    return {
        "reaction_id": reaction.get("id"),
        "witness_trajectory_sha256": evolution["trajectory_sha256"],
        "hashes_verified": verification["verified"],
        "hash_checks": verification["hash_checks"],
        "hash_mismatches": verification["hash_mismatches"],
        "event_certificate": verification["event_certificate"],
        "time": horizon_time,
        "window": window,
        "reactant_placements": placements_record,
        "expected_initial_defects": sorted(expected_initial),
        "observed_initial_defects": sorted(initial_defects),
        "placement_violations": overlap_violations,
        "initial_reconstruction_match": initial_match,
        "observed_defect_positions": sorted(observed_defects),
        "expected_products": expected_products,
        "decoded_solutions": decoded["solutions"],
        "decode_truncated": decoded["truncated"],
        "decode_explored": decoded["explored"],
        "product_multiset_match": matched,
        "realized": realized,
        "gauge": "product multiset is translation-invariant; observed anchors are recorded in decoded solutions",
    }


def verify_structure_realization(
    witness: Dict[str, Any],
    species: str,
    embeddings: Dict[str, Sequence[int]],
    anchor_range: Dict[str, int],
    time: int = 0,
    observation_window: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Verify that a declared structure instance is present in a witness."""
    verification = verify_witness(witness)
    evolution = verification["evolution"]
    if observation_window is None:
        observation_window = {"mode": "full"}
    allowed = set(_window_indices(observation_window, evolution["n"]))
    defects = defect_set_at_time(evolution, time, observation_window)
    decoded = decode_defect_multiset(
        defects, embeddings, [species], anchor_range, allowed, max_solutions=100
    )
    matched = any(sol == [species] for sol in decoded["solutions"])
    return {
        "species": species,
        "time": time,
        "hashes_verified": verification["verified"],
        "observed_defects": sorted(defects),
        "decoded_solutions": decoded["solutions"],
        "decode_truncated": decoded["truncated"],
        "verified": bool(verification["verified"] and matched and not decoded["truncated"]),
    }


# ---------------------------------------------------------------------------
# Organizational closure: organization schema and exact predicates
# ---------------------------------------------------------------------------


def empty_predicate_result(name: str, reason: str) -> Dict[str, Any]:
    return {"predicate": name, "truth": False, "evaluated": False, "reason": reason}


def _normalize_reaction_table(org: Dict[str, Any]) -> Dict[Tuple[str, ...], Any]:
    return {tuple(k): v for k, v in org.get("language", {}).get("reaction_table", {}).items()}


def pred_alg(org: Dict[str, Any], orbit_report: Dict[str, Any]) -> Dict[str, Any]:
    """ALG: algebraic closure and self-generation of declared organization species."""
    required = list(org.get("structures", []))
    final_species = set(orbit_report["final_species"])
    required_present = bool(required) and set(required).issubset(final_species)
    modalities = orbit_report["modalities"]
    fixed = bool(modalities["round_fixed_point"])
    clean = not modalities["cap_escape"] and not modalities["foreign"] and not modalities["unresolved"]
    table = _normalize_reaction_table(org)
    closed_violations: List[Dict[str, Any]] = []
    for key in sorted(table, key=lambda k: tuple(k)):
        if not all(sp in final_species for sp in key):
            continue
        hint, products, reason = _normalize_outcome_spec(table[key])
        if hint != "products":
            closed_violations.append({"key": list(key), "issue": hint, "reason": reason})
            continue
        for p in products:
            if p not in final_species:
                closed_violations.append({"key": list(key), "issue": "product_outside", "product": p})
    self_generation: Dict[str, List[Dict[str, Any]]] = {}
    for x in required:
        witnesses = []
        for key in sorted(table, key=lambda k: tuple(k)):
            if not all(sp in final_species for sp in key):
                continue
            hint, products, _ = _normalize_outcome_spec(table[key])
            if hint == "products" and x in products:
                witnesses.append({"reaction_key": list(key), "products": list(products)})
        self_generation[x] = witnesses
    all_self_generated = bool(required) and all(len(self_generation[x]) > 0 for x in required)
    truth = bool(required_present and fixed and clean and not closed_violations and all_self_generated)
    return {
        "predicate": "ALG",
        "truth": truth,
        "evaluated": True,
        "required_structures": required,
        "final_species": sorted(final_species),
        "required_present": required_present,
        "fixed_point": fixed,
        "no_unresolved_foreign_cap_escape": clean,
        "product_closed": not closed_violations,
        "closed_violations": closed_violations,
        "self_generation": self_generation,
        "all_self_generated": all_self_generated,
        "orbit_modalities": modalities,
        "definition_note": "self-generation admits declared self-loop reactions; it is a weak algebraic closure, not a RAF/autocatalytic strength claim",
    }


def pred_real(
    org: Dict[str, Any],
    realization_records: Sequence[Dict[str, Any]],
    structure_records: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """REAL: every required reaction and structure has an exact spacetime witness."""
    required_reactions = list(org.get("reactions", []))
    required_ids = [r["id"] for r in required_reactions]
    by_reaction: Dict[str, List[Dict[str, Any]]] = {rid: [] for rid in required_ids}
    valid_union_species: Set[str] = set()
    for rec in realization_records:
        rid = rec.get("reaction_id")
        if rid in by_reaction:
            by_reaction[rid].append(rec)
        if rec.get("realized"):
            # Recover the reaction products/reactants from the org declaration.
            for r in required_reactions:
                if r["id"] == rid:
                    valid_union_species.update(r.get("reactants", []))
                    valid_union_species.update(r.get("products", []))
    per_reaction = []
    all_reactions_realized = bool(required_ids)
    for rid in required_ids:
        valid = [r for r in by_reaction[rid] if r.get("realized") is True]
        if not valid:
            all_reactions_realized = False
        per_reaction.append(
            {
                "reaction_id": rid,
                "records": len(by_reaction[rid]),
                "valid_realizations": len(valid),
                "realized": bool(valid),
            }
        )
    structure_verified: Dict[str, bool] = {}
    for rec in structure_records or []:
        sid = rec.get("species")
        if rec.get("verified") is True:
            structure_verified[sid] = True
    structure_coverage = {}
    for sid in org.get("structures", []):
        covered = sid in valid_union_species or structure_verified.get(sid, False)
        structure_coverage[sid] = covered
    all_structures_covered = bool(org.get("structures")) and all(structure_coverage.values())
    if required_ids:
        truth = bool(all_reactions_realized and all_structures_covered)
    else:
        truth = bool(org.get("structures")) and all_structures_covered
    return {
        "predicate": "REAL",
        "truth": truth,
        "evaluated": True,
        "required_reactions": required_ids,
        "required_reactions_realized": all_reactions_realized,
        "per_reaction": per_reaction,
        "structure_coverage": structure_coverage,
        "all_structures_covered": all_structures_covered,
        "definition_note": "REAL requires exact realized reaction records and coverage of every declared required structure",
    }


def pred_persist(
    org: Dict[str, Any],
    witness: Dict[str, Any],
    observations: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """PERSIST: unperturbed exact trajectory stays in the declared organization class."""
    verification = verify_witness(witness)
    evolution = verification["evolution"]
    horizon_ok = (
        len(observations) == evolution["horizon"] + 1
        and [obs["t"] for obs in observations] == list(range(evolution["horizon"] + 1))
    )
    class_eval = observations_all_in_class(observations, org["organization_class"])
    truth = bool(verification["verified"] and horizon_ok and class_eval["truth"])
    return {
        "predicate": "PERSIST",
        "truth": truth,
        "evaluated": True,
        "witness_hashes_verified": verification["verified"],
        "event_certificate": verification["event_certificate"],
        "horizon": evolution["horizon"],
        "observations_cover_horizon": horizon_ok,
        "class_evaluation": class_eval,
    }


def _verify_perturbation_witness(
    base_witness: Dict[str, Any],
    pattern: Dict[str, Any],
    record: Dict[str, Any],
) -> Dict[str, Any]:
    """Verify that a perturbation/damage witness is base XOR declared cells."""
    witness = record.get("witness")
    if witness is None:
        return {"verified": False, "issues": [{"issue": "missing_witness"}]}
    issues: List[Dict[str, Any]] = []
    base_word = base_witness["initial_word"]
    expected_bits = [1 if ch == "1" else 0 for ch in base_word]
    for cell in pattern.get("perturbed_cells", []):
        if not 0 <= int(cell) < len(expected_bits):
            issues.append({"issue": "cell_out_of_range", "cell": cell})
            continue
        expected_bits[int(cell)] ^= 1
    expected_word = "".join(str(b) for b in expected_bits)
    if str(witness.get("initial_word")) != expected_word:
        issues.append(
            {
                "issue": "initial_word_must_equal_base_xor_cells",
                "expected": expected_word,
                "actual": witness.get("initial_word"),
            }
        )
    for field in ("rule", "geometry", "n"):
        if witness.get(field) != base_witness.get(field):
            issues.append({"issue": f"mismatched_{field}", "expected": base_witness.get(field), "actual": witness.get(field)})
    if witness.get("background") != base_witness.get("background"):
        issues.append({"issue": "mismatched_background"})
    verification = verify_witness(witness)
    if not verification["verified"]:
        issues.append({"issue": "witness_hash_verification_failed"})
    return {
        "verified": not issues,
        "issues": issues,
        "hash_verified": verification["verified"],
        "evolution": verification["evolution"],
    }


def pred_perturb_recover(
    org: Dict[str, Any],
    base_witness: Dict[str, Any],
    perturbation_records: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """PERTURB_RECOVER: every declared perturbation returns and stays in class."""
    caps = org.get("caps", {})
    recover_horizon = int(caps.get("recover_horizon", base_witness["horizon"]))
    recover_T = int(caps.get("recover_T", recover_horizon))
    perturbations = list(org.get("perturbations", []))
    by_id = {rec["id"]: rec for rec in perturbation_records}
    per_perturbation: List[Dict[str, Any]] = []
    all_success = bool(perturbations)
    for pattern in perturbations:
        pid = pattern["id"]
        rec = by_id.get(pid)
        if rec is None:
            all_success = False
            per_perturbation.append({"id": pid, "success": False, "reason": "no_record"})
            continue
        check = _verify_perturbation_witness(base_witness, pattern, rec)
        ev = check.get("evolution")
        details: Dict[str, Any] = {
            "id": pid,
            "perturbed_cells": list(pattern.get("perturbed_cells", [])),
            "witness_verified": check["verified"],
            "issues": check["issues"],
        }
        if not check["verified"] or ev is None:
            all_success = False
            details.update({"success": False, "reason": "witness_verification_failed"})
            per_perturbation.append(details)
            continue
        horizon_ok = ev["horizon"] == recover_horizon
        observations = rec.get("observations")
        if observations is None:
            observations = observations_from_evolution(ev, rec.get("window", {"mode": "full"}))
        horizon_covered = (
            len(observations) == ev["horizon"] + 1
            and [o["t"] for o in observations] == list(range(ev["horizon"] + 1))
        )
        class_results = [in_class(obs, org["organization_class"]) for obs in observations]
        first_return = next((obs["t"] for obs, ok in zip(observations, class_results) if obs["t"] >= 1 and ok), None)
        returned_by_T = first_return is not None and first_return <= recover_T
        retained = False
        if first_return is not None:
            retained = all(
                ok for obs, ok in zip(observations, class_results) if obs["t"] >= first_return
            )
        success = bool(horizon_ok and horizon_covered and returned_by_T and retained)
        if not success:
            all_success = False
        details.update(
            {
                "horizon": ev["horizon"],
                "recover_horizon": recover_horizon,
                "recover_T": recover_T,
                "horizon_ok": horizon_ok,
                "horizon_covered": horizon_covered,
                "first_return_t": first_return,
                "returned_by_T": returned_by_T,
                "retained_in_class": retained,
                "success": success,
                "trajectory_sha256": ev["trajectory_sha256"],
            }
        )
        per_perturbation.append(details)
    return {
        "predicate": "PERTURB_RECOVER",
        "truth": bool(all_success),
        "evaluated": True,
        "perturbations_declared": len(perturbations),
        "recover_horizon": recover_horizon,
        "recover_T": recover_T,
        "organization_class": org["organization_class"],
        "per_perturbation": per_perturbation,
    }


def pred_repair(
    org: Dict[str, Any],
    base_witness: Dict[str, Any],
    damage_records: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """REPAIR: every declared damage pattern regenerates the declared target class."""
    caps = org.get("caps", {})
    repair_horizon = int(caps.get("repair_horizon", base_witness["horizon"]))
    repair_T = int(caps.get("repair_T", repair_horizon))
    target_class = org.get("repair_target_class", org["organization_class"])
    damages = list(org.get("damages", []))
    by_id = {rec["id"]: rec for rec in damage_records}
    per_damage: List[Dict[str, Any]] = []
    all_success = bool(damages)
    for pattern in damages:
        did = pattern["id"]
        rec = by_id.get(did)
        if rec is None:
            all_success = False
            per_damage.append({"id": did, "success": False, "reason": "no_record"})
            continue
        check = _verify_perturbation_witness(base_witness, pattern, rec)
        ev = check.get("evolution")
        details: Dict[str, Any] = {
            "id": did,
            "damaged_cells": list(pattern.get("perturbed_cells", [])),
            "witness_verified": check["verified"],
            "issues": check["issues"],
        }
        if not check["verified"] or ev is None:
            all_success = False
            details.update({"success": False, "reason": "witness_verification_failed"})
            per_damage.append(details)
            continue
        horizon_ok = ev["horizon"] == repair_horizon
        observations = rec.get("observations")
        if observations is None:
            observations = observations_from_evolution(ev, rec.get("window", {"mode": "full"}))
        horizon_covered = (
            len(observations) == ev["horizon"] + 1
            and [o["t"] for o in observations] == list(range(ev["horizon"] + 1))
        )
        class_results = [in_class(obs, target_class) for obs in observations]
        first_repair = next((obs["t"] for obs, ok in zip(observations, class_results) if obs["t"] >= 1 and ok), None)
        repaired_by_T = first_repair is not None and first_repair <= repair_T
        retained = False
        if first_repair is not None:
            retained = all(ok for obs, ok in zip(observations, class_results) if obs["t"] >= first_repair)
        success = bool(horizon_ok and horizon_covered and repaired_by_T and retained)
        if not success:
            all_success = False
        details.update(
            {
                "horizon": ev["horizon"],
                "repair_horizon": repair_horizon,
                "repair_T": repair_T,
                "horizon_ok": horizon_ok,
                "horizon_covered": horizon_covered,
                "first_repair_t": first_repair,
                "repaired_by_T": repaired_by_T,
                "retained_in_target_class": retained,
                "success": success,
                "trajectory_sha256": ev["trajectory_sha256"],
            }
        )
        per_damage.append(details)
    return {
        "predicate": "REPAIR",
        "truth": bool(all_success),
        "evaluated": True,
        "damages_declared": len(damages),
        "repair_horizon": repair_horizon,
        "repair_T": repair_T,
        "repair_target_class": target_class,
        "per_damage": per_damage,
    }


def pred_recruit(
    org: Dict[str, Any],
    recruitment_records: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """RECRUIT: declared exogenous resources consumed into required components.

    Uptake reactions live in the declared environment interface
    (``org["uptake_reactions"]``) separately from the internal algebraic
    language.  A requirement is satisfied when an exact multiset uptake record
    consumes at least one declared exogenous resource and strictly increases
    the count of the required component, with all species in the declared
    internal/environment vocabulary.  Spatial realization is checked only when
    the requirement declares ``require_realization = True``.
    """
    requirements = list(org.get("recruitment_requirements", []))
    environment = org.get("environment", {})
    env_resources = set(environment.get("resources", []))
    internal = set(org.get("structures", []))
    uptake_reactions = list(org.get("uptake_reactions", []))
    realization_by_req = {
        rec["requirement_id"]: rec for rec in (recruitment_records or []) if "requirement_id" in rec
    }
    per_requirement: List[Dict[str, Any]] = []
    all_success = bool(requirements)
    for req in requirements:
        rid = req["id"]
        component = req["component"]
        req_exogenous = list(req.get("exogenous_resources", []))
        require_realization = bool(req.get("require_realization", False))
        issues: List[Dict[str, Any]] = []
        matches: List[Dict[str, Any]] = []
        if not set(req_exogenous).issubset(env_resources):
            issues.append({"issue": "requirement_resource_not_in_environment", "exogenous": req_exogenous})
        allowed_species = internal | env_resources
        for reaction in uptake_reactions:
            in_counts = Counter(reaction.get("reactants", []))
            out_counts = Counter(reaction.get("products", []))
            undeclared = sorted((set(in_counts) | set(out_counts)) - allowed_species)
            if undeclared:
                issues.append({"issue": "undeclared_species_in_uptake", "reaction": reaction.get("id"), "species": undeclared})
                continue
            consumed_env = sorted(
                r for r in env_resources if in_counts.get(r, 0) > out_counts.get(r, 0)
            )
            component_gain = out_counts.get(component, 0) - in_counts.get(component, 0)
            if component not in out_counts:
                continue
            if component_gain <= 0:
                continue
            if not any(r in req_exogenous for r in consumed_env):
                continue
            realization_ok = True
            realization_note = "not_required"
            if require_realization:
                rec = realization_by_req.get(rid, {})
                realization_ok = bool(rec.get("realized", False))
                realization_note = "required"
            if realization_ok:
                matches.append(
                    {
                        "reaction_id": reaction.get("id"),
                        "reactants": list(reaction.get("reactants", [])),
                        "products": list(reaction.get("products", [])),
                        "consumed_environment_resources": consumed_env,
                        "component_net_gain": component_gain,
                        "realization_required": require_realization,
                        "realization_status": realization_note,
                    }
                )
        success = bool(matches) and not issues
        if not success:
            all_success = False
        per_requirement.append(
            {
                "id": rid,
                "component": component,
                "exogenous_resources": req_exogenous,
                "require_realization": require_realization,
                "issues": issues,
                "matching_uptake_reactions": matches,
                "success": success,
            }
        )
    return {
        "predicate": "RECRUIT",
        "truth": bool(all_success),
        "evaluated": True,
        "requirements_declared": len(requirements),
        "environment_resources": sorted(env_resources),
        "internal_structures": sorted(internal),
        "per_requirement": per_requirement,
        "separate_from_internal_alg": True,
    }


def check_reproduction(
    schema: Dict[str, Any], trace: Sequence[Dict[str, Any]]
) -> Dict[str, Any]:
    """Exact bounded reproduction-with-heritable-variation trace checker.

    Requirements: exactly one viable parent copy at step 0; at some later step
    at least ``min_viable_copies`` viable copies exist with at least
    ``min_viable_copies - 1`` descendants of the parent; an allowed variation
    edge changes a heritable mark from parent to child; and a later descendant
    of the variant copy inherits the variant mark.  Mere duplication
    (identical marks) or non-inherited variation does not satisfy REPRODUCE.
    """
    spec = dict(schema)
    max_steps = int(spec.get("max_steps", 0))
    max_copies = int(spec.get("max_copies", 0))
    min_viable = int(spec.get("min_viable_copies", 2))
    required = list(spec.get("required_structures", []))
    allowed_marks = list(spec.get("allowed_marks", []))
    variation_relation = {tuple(edge) for edge in spec.get("variation_relation", [])}
    mark_key = spec.get("mark_key", "mark")

    issues: List[Dict[str, Any]] = []
    copy_records: Dict[str, Dict[str, Any]] = {}
    born_step: Dict[str, int] = {}
    parent_of: Dict[str, Optional[str]] = {}
    if len(trace) > max_steps + 1:
        issues.append({"issue": "trace_exceeds_max_steps", "steps": len(trace) - 1, "max_steps": max_steps})

    def viable(copy: Dict[str, Any]) -> bool:
        if not copy.get("alive", False):
            return False
        counts = Counter(copy.get("structures", []))
        return all(counts.get(s, 0) >= required.count(s) for s in set(required))

    step_summaries: List[Dict[str, Any]] = []
    for step_index, step in enumerate(trace):
        t = int(step.get("step", -1))
        if t != step_index:
            issues.append({"issue": "non_consecutive_step", "index": step_index, "step": t})
        copies = list(step.get("copies", []))
        if len(copies) > max_copies:
            issues.append({"issue": "max_copies_exceeded", "step": t, "copies": len(copies), "max_copies": max_copies})
        viable_ids = []
        for copy in copies:
            cid = copy["id"]
            mark = copy.get(mark_key)
            if mark not in allowed_marks:
                issues.append({"issue": "mark_not_allowed", "id": cid, "mark": mark})
            parent = copy.get("parent")
            if cid in copy_records:
                prior = copy_records[cid]
                if prior.get(mark_key) != mark or prior.get("parent") != parent:
                    issues.append({"issue": "copy_record_conflict", "id": cid, "step": t})
                if viable(copy):
                    viable_ids.append(cid)
                continue
            if parent is not None:
                if parent not in copy_records:
                    issues.append({"issue": "parent_missing_or_not_earlier", "id": cid, "parent": parent, "step": t})
                elif born_step.get(parent, 99) >= t:
                    issues.append({"issue": "parent_not_from_earlier_step", "id": cid, "parent": parent, "step": t})
            copy_records[cid] = dict(copy)
            born_step[cid] = t
            parent_of[cid] = parent
            if viable(copy):
                viable_ids.append(cid)
        step_summaries.append({"step": t, "copy_count": len(copies), "viable_ids": viable_ids})

    def is_descendant(cid: str, ancestor: str) -> bool:
        cur = parent_of.get(cid)
        while cur is not None:
            if cur == ancestor:
                return True
            cur = parent_of.get(cur)
        return False

    def depth(cid: str) -> int:
        d = 0
        cur = parent_of.get(cid)
        while cur is not None:
            d += 1
            cur = parent_of.get(cur)
        return d

    initial_viable = step_summaries[0]["viable_ids"] if step_summaries else []
    parent_id = initial_viable[0] if len(initial_viable) == 1 else None
    if len(initial_viable) != 1:
        issues.append({"issue": "initial_parent_count_not_one", "initial_viable": initial_viable})

    copy_detected = False
    copy_witness: Dict[str, Any] = {}
    if parent_id is not None:
        for summary in step_summaries[1:]:
            viable_ids = summary["viable_ids"]
            descendants = [cid for cid in viable_ids if cid != parent_id and is_descendant(cid, parent_id)]
            if len(viable_ids) >= min_viable and len(descendants) >= min_viable - 1:
                copy_detected = True
                copy_witness = {
                    "step": summary["step"],
                    "viable_copies": sorted(viable_ids),
                    "descendants_of_parent": sorted(descendants),
                }
                break

    variation_edges: List[Dict[str, Any]] = []
    for cid, copy in copy_records.items():
        parent = parent_of.get(cid)
        if parent is None or parent not in copy_records:
            continue
        pmark = copy_records[parent].get(mark_key)
        cmark = copy.get(mark_key)
        if cmark != pmark and (pmark, cmark) in variation_relation:
            variation_edges.append(
                {
                    "parent": parent,
                    "child": cid,
                    "parent_mark": pmark,
                    "child_mark": cmark,
                    "child_step": born_step[cid],
                }
            )
    variation_introduced = bool(variation_edges)
    inherited_witnesses: List[Dict[str, Any]] = []
    for edge in variation_edges:
        child = edge["child"]
        target_mark = edge["child_mark"]
        for dcid, dcopy in copy_records.items():
            if dcid == child:
                continue
            if not is_descendant(dcid, child):
                continue
            if dcopy.get(mark_key) != target_mark:
                continue
            if not viable(dcopy):
                continue
            if born_step[dcid] <= edge["child_step"]:
                continue
            inherited_witnesses.append(
                {
                    "variation_origin": child,
                    "inheriting_descendant": dcid,
                    "mark": target_mark,
                    "depth_from_origin": depth(dcid) - depth(child),
                    "step": born_step[dcid],
                }
            )
    variation_inherited = bool(inherited_witnesses)
    reproduce = bool(not issues and copy_detected and variation_introduced and variation_inherited)
    return {
        "COPY": copy_detected,
        "VARIATION_INTRODUCED": variation_introduced,
        "VARIATION_INHERITED": variation_inherited,
        "REPRODUCE": reproduce,
        "issues": issues,
        "initial_parent_id": parent_id,
        "min_viable_copies": min_viable,
        "max_steps": max_steps,
        "max_copies": max_copies,
        "copy_witness": copy_witness,
        "variation_edges": variation_edges,
        "inheritance_witnesses": inherited_witnesses,
        "steps": step_summaries,
        "required_structures": required,
        "allowed_marks": allowed_marks,
        "variation_relation": [list(e) for e in sorted(variation_relation)],
        "definition_note": "COPY alone (identical viable copies, e.g. Rule-90 single-cell duplication) is not REPRODUCE; inherited variation is required",
    }


def pred_reproduce(org: Dict[str, Any], trace: Optional[Sequence[Dict[str, Any]]]) -> Dict[str, Any]:
    schema = org.get("reproduction_schema")
    if schema is None:
        result = empty_predicate_result("REPRODUCE", "no_reproduction_schema_declared")
        return result
    if trace is None:
        result = empty_predicate_result("REPRODUCE", "no_reproduction_trace")
        result["evaluated"] = True
        return result
    checked = check_reproduction(schema, trace)
    return {
        "predicate": "REPRODUCE",
        "truth": bool(checked["REPRODUCE"]),
        "evaluated": True,
        "check": checked,
    }


def compose_maintain(predicate_results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Declared composition MAINTAIN and derived bridge predicate ORG_UNIT."""
    missing = [name for name in MAINTAIN_REQUIRED if name not in predicate_results]
    component_truths = {
        name: bool(predicate_results.get(name, {}).get("truth", False))
        for name in MAINTAIN_REQUIRED
    }
    org_unit = bool(component_truths["ALG"] and component_truths["REAL"])
    maintain = bool(not missing and all(component_truths[name] for name in MAINTAIN_REQUIRED))
    return {
        "ORG_UNIT": org_unit,
        "ORG_UNIT_formula": "ALG and REAL",
        "MAINTAIN": maintain,
        "MAINTAIN_formula": "PERSIST and ALG and REAL and PERTURB_RECOVER and REPAIR",
        "required_predicates": list(MAINTAIN_REQUIRED),
        "component_truths": component_truths,
        "missing_predicates": missing,
        "excluded_from_maintain": ["RECRUIT", "REPRODUCE"],
    }


def evaluate_organization_predicates(
    org: Dict[str, Any], evidence: Dict[str, Any], max_rounds: int = 8
) -> Dict[str, Any]:
    """Evaluate all declared predicates for one organization record.

    ``evidence`` keys (all optional): ``language`` override, ``orbit_report``,
    ``realization_records``, ``structure_records``, ``base_witness``,
    ``perturbation_records``, ``damage_records``, ``recruitment_records``,
    ``reproduction_trace``.
    """
    predicates: Dict[str, Dict[str, Any]] = {}
    language = evidence.get("language", org.get("language"))
    if language is not None:
        orbit = evidence.get("orbit_report")
        if orbit is None:
            orbit = phi_iterate(language, max_rounds=max_rounds)
        predicates["ALG"] = pred_alg(org, orbit)
        orbit_summary = orbit_report_to_json(orbit)
    else:
        predicates["ALG"] = empty_predicate_result("ALG", "no_language_state_declared")
        orbit_summary = None

    realization_records = evidence.get("realization_records", [])
    structure_records = evidence.get("structure_records", [])
    if realization_records or structure_records:
        predicates["REAL"] = pred_real(org, realization_records, structure_records)
    else:
        predicates["REAL"] = empty_predicate_result("REAL", "no_realization_records")

    base_witness = evidence.get("base_witness")
    observations = evidence.get("observations")
    if base_witness is not None:
        if observations is None:
            evolution = evolve_witness(base_witness)
            observations = observations_from_evolution(
                evolution, base_witness.get("observation_window", {"mode": "full"})
            )
        predicates["PERSIST"] = pred_persist(org, base_witness, observations)
        predicates["PERTURB_RECOVER"] = pred_perturb_recover(
            org, base_witness, evidence.get("perturbation_records", [])
        )
        predicates["REPAIR"] = pred_repair(
            org, base_witness, evidence.get("damage_records", [])
        )
    else:
        predicates["PERSIST"] = empty_predicate_result("PERSIST", "no_base_witness_declared")
        predicates["PERTURB_RECOVER"] = empty_predicate_result(
            "PERTURB_RECOVER", "no_base_witness_declared"
        )
        predicates["REPAIR"] = empty_predicate_result("REPAIR", "no_base_witness_declared")

    if org.get("recruitment_requirements") and org.get("uptake_reactions"):
        predicates["RECRUIT"] = pred_recruit(org, evidence.get("recruitment_records"))
    else:
        predicates["RECRUIT"] = empty_predicate_result(
            "RECRUIT", "no_recruitment_schema_declared"
        )

    predicates["REPRODUCE"] = pred_reproduce(org, evidence.get("reproduction_trace"))
    composition = compose_maintain(predicates)
    return {
        "organization_id": org.get("id"),
        "predicates": predicates,
        "derived": composition,
        "orbit_summary": orbit_summary,
        "predicate_vector": {
            **{name: bool(predicates[name]["truth"]) for name in BASE_PREDICATES},
            "ORG_UNIT": composition["ORG_UNIT"],
            "MAINTAIN": composition["MAINTAIN"],
        },
    }


# ---------------------------------------------------------------------------
# Finite truth-table checker for predicate implications
# ---------------------------------------------------------------------------


def _eval_formula(formula: str, env: Dict[str, bool]) -> bool:
    """Safe evaluation of declared Boolean formulas over predicate names."""
    allowed = dict(env)
    return bool(eval(formula, {"__builtins__": {}}, allowed))  # noqa: S307 - fixed lane literals


def build_truth_table(headline_ledger: Optional[Sequence[Tuple[str, str]]] = None) -> Dict[str, Any]:
    """Exhaustive truth-table check over all ``2**7 = 128`` base assignments."""
    base_models: List[Dict[str, bool]] = []
    for bits in product((False, True), repeat=len(BASE_PREDICATES)):
        base = dict(zip(BASE_PREDICATES, bits))
        full = dict(base)
        full["ORG_UNIT"] = bool(full["ALG"] and full["REAL"])
        full["MAINTAIN"] = bool(
            full["PERSIST"]
            and full["ALG"]
            and full["REAL"]
            and full["PERTURB_RECOVER"]
            and full["REPAIR"]
        )
        base_models.append(full)
    implications: List[List[str]] = []
    non_implications: List[Dict[str, Any]] = []
    for a in PREDICATE_NAMES:
        for b in PREDICATE_NAMES:
            if a == b:
                continue
            counter = next((m for m in base_models if m[a] and not m[b]), None)
            if counter is None:
                implications.append([a, b])
            else:
                non_implications.append(
                    {
                        "claim": f"{a} => {b}",
                        "countermodel": {k: bool(counter[k]) for k in sorted(counter)},
                    }
                )
    ledger_entries: List[Dict[str, Any]] = []
    for lhs, rhs in headline_ledger or []:
        valid = True
        countermodel = None
        for model in base_models:
            if _eval_formula(lhs, model) and not _eval_formula(rhs, model):
                valid = False
                countermodel = {k: bool(model[k]) for k in sorted(model)}
                break
        ledger_entries.append(
            {
                "implication": f"{lhs} => {rhs}",
                "lhs": lhs,
                "rhs": rhs,
                "valid": valid,
                "countermodel": countermodel,
            }
        )
    return {
        "base_predicates": list(BASE_PREDICATES),
        "derived_predicates": [[name, formula] for name, formula in DERIVED_PREDICATES],
        "models_total": len(base_models),
        "models": base_models,
        "implications": sorted(implications),
        "implication_count": len(implications),
        "non_implications": non_implications,
        "non_implication_count": len(non_implications),
        "headline_ledger": ledger_entries,
        "note": (
            "Truth-table implications are definitional Boolean facts over declared "
            "predicate formulas; concrete synthetic cases supply independent "
            "counterexamples for every invalid headline implication."
        ),
    }
