#!/usr/bin/env python3
"""Shared exact verification core for Spontaneous Organization Round 2 lanes A-H.

Pure standard library.  This module defines:

* exact arithmetic and canonical JSON hashing helpers (int / Fraction only for
  load-bearing finite quantities; floats are detected and rejected);
* a minimal formalism-neutral finite labelled transition system (LTS) checker
  for exact reachability, terminal SCCs, uniform-enabled-event finite-horizon
  laws, absorption/extinction statistics, local causal-history trace classes,
  and the unsound "vacuously commuting" relation warned about in Round 1;
* exact symbolic log2 entropy / total-correlation terms;
* schema validators for prereg.json, claims.tsv, manifest.json, controls.json,
  roles.json, benchmarks.json, visualizations/metadata.json, commitment logs,
  and lane directories;
* the canonical Round-2 shared benchmark registry and lane subsets.

No primitive global clock, metric, lattice, topology or probability measure is
assumed anywhere here.  Event counts are costs, not clock ticks.  Any process
measure is a declared specialization belonging to a lane.

Run ``python3 verification_core.py selftest`` for an in-memory verification of
the exact semantics and schema gates.  Run ``python3 verification_core.py
validate <lane_dir>`` to validate a lane's protocol artifacts.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Set, Tuple

SCHEMA_CORE = "spontaneous_organization_round2_verification_core_v1"
SCHEMA_PREREG = "spontaneous_organization_round2_prereg_v1"
SCHEMA_MANIFEST = "spontaneous_organization_round2_manifest_v1"
SCHEMA_CLAIMS = "spontaneous_organization_round2_claims_tsv_v1"
SCHEMA_CONTROLS = "spontaneous_organization_round2_controls_v1"
SCHEMA_ROLES = "spontaneous_organization_round2_roles_v1"
SCHEMA_BENCHMARKS = "spontaneous_organization_round2_benchmarks_v1"
SCHEMA_VIS = "spontaneous_organization_round2_visualizations_v1"
SCHEMA_TRAJECTORIES = "spontaneous_organization_round2_trajectories_v1"

ROOT = Path(__file__).resolve().parents[4]
HEX64 = re.compile(r"^[0-9a-f]{64}$")
EXACT_STR = re.compile(r"^[+-]?\d+(?:/[+-]?\d+)?$")

CLAIM_COLUMNS = (
    "id",
    "status",
    "claim",
    "evidence",
    "provenance",
    "scope",
    "caveats",
    "owner",
    "stage",
)
CLAIM_STATUSES = {
    "theorem",
    "counterexample",
    "empirical",
    "calibration",
    "protocol",
    "refuted",
    "open",
    "conjecture",
}
SCOPE_PREFIXES = (
    "finite",
    "asymptotic",
    "infinite",
    "calibration",
    "protocol",
    "meta",
    "open",
)

SEPARATION_LEVELS = {
    "full_three_role_blinded",
    "partial_two_role_unblinded",
    "single_worker_unblinded",
    "theory_no_empirical_run",
}
CONTROL_STATUSES = {"run", "not_applicable", "boundary", "refuted"}
BENCHMARK_STATUSES = {"reproduced", "refuted_boundary", "not_applicable"}

COMMON_CONTROL_CLASSES = (
    "static_persistence",
    "noisy_nongenerative",
    "extinction_death",
    "supplied_structure_calibration",
    "planner_or_scheduler_advantage",
    "matched_budget_control",
    "site_or_label_permutation",
    "structure_ablation",
)

LANE_REQUIRED_CONTROLS: Dict[str, Tuple[str, ...]] = {
    "A": (
        "absorbing_extinction_class_witness",
        "quasi_stationary_conditioning_declared",
        "finite_size_control",
    ),
    "B": (
        "fixed_vs_adaptive_connectivity_matched_cost",
        "low_diameter_control",
        "supplied_vs_generated_connectivity",
    ),
    "C": (
        "strong_null_model_shuffled_rules_or_labels",
        "held_out_prediction_commitment",
        "symmetry_equivariance",
    ),
    "D": (
        "vital_cut_or_structure_ablation",
        "incidental_correlation_control",
        "success_predicate_leak_check",
    ),
    "E": (
        "causal_history_vs_linearization",
        "scheduler_or_selection_budget_control",
        "initial_condition_vs_internal_structure",
    ),
    "F": (
        "finite_size_control",
        "process_measure_sensitivity",
        "finite_vs_infinite_scope_boundary",
    ),
    "G": (
        "representation_or_relabel_invariance",
        "coarse_graining_sensitivity",
        "single_scalar_counterexample",
    ),
    "H": (
        "competing_formalism_benchmark",
        "degenerate_definition_negative",
        "axiom_declaration",
    ),
}

# ---------------------------------------------------------------------------
# Exact arithmetic, canonical JSON, hashing
# ---------------------------------------------------------------------------


class ProtocolError(ValueError):
    """Raised on a protocol/schema violation."""


def is_exact_number(x: Any) -> bool:
    return isinstance(x, (int, Fraction)) and not isinstance(x, bool)


def parse_exact(value: Any) -> Fraction:
    """Parse an int, reduced rational string ``"p/q"`` or Fraction exactly."""
    if isinstance(value, bool):
        raise ProtocolError("bool is not an exact number")
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, str):
        s = value.strip()
        if not EXACT_STR.match(s):
            raise ProtocolError(f"not an exact integer/rational string: {value!r}")
        if "/" in s:
            num, den = s.split("/")
            if int(den) == 0:
                raise ProtocolError(f"zero denominator in {value!r}")
            return Fraction(int(num), int(den))
        return Fraction(int(s))
    raise ProtocolError(f"unsupported exact value type {type(value).__name__}")


def exact_str(value: Any) -> str:
    f = parse_exact(value)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def canonical_json(obj: Any) -> str:
    """Deterministic JSON with exact Fraction encoding; no silent floats."""

    def conv(x: Any) -> Any:
        if isinstance(x, bool) or x is None or isinstance(x, str):
            return x
        if isinstance(x, int):
            return x
        if isinstance(x, Fraction):
            return {"exact_fraction": exact_str(x)}
        if isinstance(x, float):
            return {"float_repr": repr(x)}
        if isinstance(x, (list, tuple)):
            return [conv(v) for v in x]
        if isinstance(x, dict):
            out: Dict[str, Any] = {}
            for k, v in x.items():
                if not isinstance(k, str):
                    raise ProtocolError("canonical_json requires string dict keys")
                out[k] = conv(v)
            return out
        if isinstance(x, (set, frozenset)):
            vals = [conv(v) for v in x]
            return sorted(vals, key=lambda z: json.dumps(z, sort_keys=True))
        raise ProtocolError(f"cannot canonicalise {type(x).__name__}")

    return json.dumps(conv(obj), sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def canonical_digest(obj: Any) -> str:
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def check_no_float(obj: Any, path: str = "$") -> List[str]:
    """Return JSON paths of all native floats (rejected in load-bearing data)."""
    found: List[str] = []
    if isinstance(obj, float):
        found.append(path)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            found.extend(check_no_float(v, f"{path}.{k}"))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            found.extend(check_no_float(v, f"{path}[{i}]"))
    return found


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def artifact_record(path: Path, root: Optional[Path] = None) -> Dict[str, Any]:
    path = path.resolve()
    base = (root or ROOT).resolve()
    try:
        shown = str(path.relative_to(base))
    except ValueError:
        shown = str(path)
    data = path.read_bytes()
    return {"path": shown, "bytes": len(data), "sha256": sha256_bytes(data)}


def log2_terms_approx(terms: Mapping[int, Fraction]) -> float:
    """Diagnostic-only float evaluation; never use as claim evidence."""
    return sum(float(c) * math.log2(k) for k, c in terms.items())


# ---------------------------------------------------------------------------
# Exact symbolic entropy / total correlation (log2 terms with integer bases)
# ---------------------------------------------------------------------------


def _prime_factors(n: int) -> Dict[int, int]:
    """Prime factorisation of an integer n >= 2 (trial division; small n)."""
    if n < 2:
        raise ProtocolError("prime factorisation requires integer >= 2")
    out: Dict[int, int] = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            out[d] = out.get(d, 0) + 1
            n //= d
        d = 3 if d == 2 else d + 2
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def _canonicalise_log_terms(raw: Mapping[int, Fraction]) -> Dict[int, Fraction]:
    """Merge composite bases into primes so equal expressions compare equal."""
    out: Dict[int, Fraction] = defaultdict(Fraction)
    for base, coeff in raw.items():
        if not isinstance(base, int) or base < 2:
            raise ProtocolError("log2 term base must be integer >= 2")
        c = parse_exact(coeff)
        if c == 0:
            continue
        for prime, exp in _prime_factors(base).items():
            out[prime] += c * exp
    return {k: c for k, c in sorted(out.items()) if c != 0}


def entropy_log2_terms(weights: Sequence[Fraction]) -> Dict[int, Fraction]:
    """Exact symbolic Shannon entropy in bits as {prime_base: Fraction coeff}.

    H = sum coeff[p] * log2(p) over primes p (log2(2)=1 absorbs rational
    constants).  Composite log bases are factored into primes so structurally
    equal expressions have equal dicts.  Terms of coefficient 0 are omitted.
    Distribution must sum to 1 exactly.
    """
    probs = [parse_exact(w) for w in weights]
    if not probs:
        raise ProtocolError("empty probability vector")
    if any(p < 0 for p in probs):
        raise ProtocolError("negative probability")
    if sum(probs, Fraction(0)) != 1:
        raise ProtocolError(f"probabilities do not sum to 1: {sum(probs)}")
    terms: Dict[int, Fraction] = defaultdict(Fraction)
    for p in probs:
        if p == 0:
            continue
        num, den = p.numerator, p.denominator
        # -p log2(p) = (num/den) log2(den) - (num/den) log2(num)
        if den > 1:
            terms[den] += Fraction(num, den)
        if num > 1:
            terms[num] -= Fraction(num, den)
    return _canonicalise_log_terms(terms)


def combine_log2_terms(*term_dicts: Mapping[int, Fraction]) -> Dict[int, Fraction]:
    raw: Dict[int, Fraction] = defaultdict(Fraction)
    for d in term_dicts:
        for k, c in d.items():
            if not isinstance(k, int) or k < 2:
                raise ProtocolError("log2 term base must be integer >= 2")
            raw[k] += parse_exact(c)
    return _canonicalise_log_terms(raw)


def format_log2_terms(terms: Mapping[int, Fraction]) -> str:
    if not terms:
        return "0"
    parts: List[str] = []
    for k in sorted(terms):
        c = parse_exact(terms[k])
        if c == 0:
            continue
        sign = "+" if parts and c > 0 else "-" if parts else ""
        mag = abs(c)
        c_s = str(mag.numerator) if mag.denominator == 1 else f"{mag.numerator}/{mag.denominator}"
        parts.append(f"{sign}{c_s}*log2({k})")
    return " ".join(parts) if parts else "0"


def total_correlation_log2_terms(
    joint: Mapping[Tuple[Any, ...], Fraction]
) -> Dict[int, Fraction]:
    """Exact symbolic total correlation TC = sum_i H(X_i) - H(X)."""
    if not joint:
        raise ProtocolError("empty joint distribution")
    key0 = next(iter(joint))
    if not isinstance(key0, tuple):
        raise ProtocolError("joint keys must be tuples")
    arity = len(key0)
    weights = [parse_exact(v) for v in joint.values()]
    if sum(weights, Fraction(0)) != 1:
        raise ProtocolError("joint probabilities do not sum to 1")
    h_joint = entropy_log2_terms(weights)
    marginals: List[Dict[Any, Fraction]] = [defaultdict(Fraction) for _ in range(arity)]
    for key, w in joint.items():
        fw = parse_exact(w)
        if len(key) != arity:
            raise ProtocolError("inconsistent tuple arity")
        for i, val in enumerate(key):
            marginals[i][val] += fw
    h_marginals: List[Dict[int, Fraction]] = []
    for m in marginals:
        h_marginals.append(entropy_log2_terms(list(m.values())))
    all_terms: List[Mapping[int, Fraction]] = list(h_marginals) + [
        {k: -v for k, v in h_joint.items()}
    ]
    return combine_log2_terms(*all_terms)


# ---------------------------------------------------------------------------
# Minimal finite labelled transition system checker (no clocks, no measures
# assumed beyond a declared uniform-enabled-event law where explicitly used)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class FiniteLTS:
    """Finite labelled transition system with explicit enabled transitions.

    ``transitions[state][action] = successor`` only for enabled transitions.
    State keys are canonical strings (e.g. ``"0"``, ``"A00"``).
    """

    actions: Tuple[str, ...]
    state_keys: Tuple[str, ...]
    initial: str
    transitions: Mapping[str, Mapping[str, str]]
    reads: Mapping[str, Tuple[Any, ...]] = field(default_factory=dict)
    writes: Mapping[str, Any] = field(default_factory=dict)
    meta: Mapping[str, Any] = field(default_factory=dict)

    def enabled(self, state: str) -> Tuple[str, ...]:
        return tuple(a for a in self.actions if a in self.transitions.get(state, {}))

    def succ(self, state: str, action: str) -> Optional[str]:
        return self.transitions.get(state, {}).get(action)


def reachable_states(
    lts: FiniteLTS, start: Optional[str] = None, actions: Optional[Sequence[str]] = None
) -> Set[str]:
    s0 = lts.initial if start is None else start
    acts = tuple(actions) if actions is not None else lts.actions
    seen = {s0}
    stack = [s0]
    while stack:
        s = stack.pop()
        for a in acts:
            nxt = lts.succ(s, a)
            if nxt is not None and nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


def bfs_shortest_path(
    lts: FiniteLTS,
    start: str,
    targets: Set[str],
    actions: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Exact BFS over event words (cost = number of events)."""
    acts = tuple(actions) if actions is not None else lts.actions
    if start in targets:
        return {"reachable": True, "min_events": 0, "witness": []}
    prev: Dict[str, Tuple[Optional[str], Optional[str]]] = {start: (None, None)}
    dist = {start: 0}
    queue = [start]
    head = 0
    while head < len(queue):
        s = queue[head]
        head += 1
        for a in acts:
            nxt = lts.succ(s, a)
            if nxt is None or nxt in prev:
                continue
            prev[nxt] = (s, a)
            dist[nxt] = dist[s] + 1
            if nxt in targets:
                word: List[str] = []
                cur = nxt
                while prev[cur][0] is not None:
                    p, act = prev[cur]
                    assert p is not None and act is not None
                    word.append(act)
                    cur = p
                return {
                    "reachable": True,
                    "min_events": dist[nxt],
                    "witness": list(reversed(word)),
                }
            queue.append(nxt)
    return {"reachable": False, "min_events": None, "witness": None}


def _tarjan_scc(nodes: Sequence[str], adj: Mapping[str, Sequence[str]]) -> List[Tuple[str, ...]]:
    index = 0
    indices: Dict[str, int] = {}
    low: Dict[str, int] = {}
    stack: List[str] = []
    on_stack: Set[str] = set()
    out: List[Tuple[str, ...]] = []

    def strongconnect(v: str) -> None:
        nonlocal index
        indices[v] = low[v] = index
        index += 1
        stack.append(v)
        on_stack.add(v)
        for w in adj.get(v, ()):
            if w not in indices:
                strongconnect(w)
                low[v] = min(low[v], low[w])
            elif w in on_stack:
                low[v] = min(low[v], indices[w])
        if low[v] == indices[v]:
            comp: List[str] = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == v:
                    break
            out.append(tuple(sorted(comp)))

    for v in sorted(nodes):
        if v not in indices:
            strongconnect(v)
    return sorted(out, key=lambda c: (c[0], len(c)))


def terminal_sccs(
    lts: FiniteLTS,
    start: Optional[str] = None,
    actions: Optional[Sequence[str]] = None,
) -> List[Tuple[str, ...]]:
    """Bottom SCCs of the reachable transition graph (no outgoing transition)."""
    acts = tuple(actions) if actions is not None else lts.actions
    nodes = sorted(reachable_states(lts, start, acts))
    adj: Dict[str, List[str]] = {}
    for s in nodes:
        succs = sorted({lts.succ(s, a) for a in acts if lts.succ(s, a) is not None})
        adj[s] = [t for t in succs if t in nodes]
    comps = _tarjan_scc(nodes, adj)
    comp_of: Dict[str, int] = {}
    for i, c in enumerate(comps):
        for s in c:
            comp_of[s] = i
    bottom: List[Tuple[str, ...]] = []
    for i, c in enumerate(comps):
        exits = any(comp_of[t] != i for s in c for t in adj.get(s, ()))
        if not exits:
            bottom.append(c)
    return sorted(bottom, key=lambda c: (len(c), c[0]))


def uniform_enabled_event_distribution(
    lts: FiniteLTS,
    start: Optional[str] = None,
    horizon: int = 0,
    actions: Optional[Sequence[str]] = None,
) -> Dict[str, Fraction]:
    """Exact finite-horizon state law: uniformly choose an enabled event each step.

    If no event is enabled, the state is terminal and its mass stays put.
    This is a declared scheduler law, not a derived probability measure.
    """
    if horizon < 0:
        raise ProtocolError("horizon must be >= 0")
    s0 = lts.initial if start is None else start
    acts = tuple(actions) if actions is not None else lts.actions
    dist: Dict[str, Fraction] = {s0: Fraction(1)}
    for _ in range(horizon):
        nxt_dist: Dict[str, Fraction] = defaultdict(Fraction)
        for s, mass in dist.items():
            enabled = tuple(a for a in acts if lts.succ(s, a) is not None)
            if not enabled:
                nxt_dist[s] += mass
                continue
            share = mass / len(enabled)
            for a in enabled:
                t = lts.succ(s, a)
                assert t is not None
                nxt_dist[t] += share
        dist = {k: v for k, v in sorted(nxt_dist.items()) if v != 0}
    return dist


def uniform_word_endpoint_distribution(
    lts: FiniteLTS,
    start: Optional[str] = None,
    horizon: int = 0,
    actions: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Exact word-uniform law over fully enabled event words of fixed length.

    Stops enumerating branches that hit a disabled event.  Returns legal word
    count and endpoint counts/probabilities (exact Fractions).
    """
    if horizon < 0:
        raise ProtocolError("horizon must be >= 0")
    s0 = lts.initial if start is None else start
    acts = tuple(actions) if actions is not None else lts.actions
    frontier: Dict[str, int] = {s0: 1}
    for _ in range(horizon):
        nxt: Dict[str, int] = defaultdict(int)
        for s, count in frontier.items():
            for a in acts:
                t = lts.succ(s, a)
                if t is not None:
                    nxt[t] += count
        frontier = dict(nxt)
    total = sum(frontier.values())
    probs = {
        s: (Fraction(c, total) if total else Fraction(0))
        for s, c in sorted(frontier.items())
    }
    return {"horizon": horizon, "legal_word_count": total, "endpoint_counts": frontier, "endpoint_probs": probs}


def absorption_statistics(
    lts: FiniteLTS,
    start: Optional[str] = None,
    target_states: Optional[Set[str]] = None,
    max_horizon: int = 6,
    actions: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Exact absorption probability / expected hitting time for a target set.

    Declares the uniform-enabled-event law.  Returns exact Fractions encoded as
    strings.  Expected hitting time is None when absorption is not a.s. or the
    linear system is singular (infinite expectation / recurrent non-target
    class).
    """
    s0 = lts.initial if start is None else start
    acts = tuple(actions) if actions is not None else lts.actions
    targets = set(target_states or set())
    reach = reachable_states(lts, s0, acts)

    def succs(s: str) -> List[str]:
        # Keep one entry per enabled event (duplicates matter: uniform choice
        # is over enabled events, not over distinct successor states).
        return [t for a in acts for t in [lts.succ(s, a)] if t is not None]

    # backward reachability to targets
    rev: Dict[str, Set[str]] = {s: set() for s in reach}
    for s in reach:
        for t in succs(s):
            if t in rev:
                rev[t].add(s)
    can_reach: Set[str] = set(targets & reach)
    stack = list(can_reach)
    while stack:
        v = stack.pop()
        for p in rev.get(v, ()):
            if p not in can_reach:
                can_reach.add(p)
                stack.append(p)

    unknown = sorted(s for s in reach if s not in targets and s in can_reach)
    idx = {s: i for i, s in enumerate(unknown)}
    # absorption probability equations
    if unknown:
        A: List[List[Fraction]] = []
        b: List[Fraction] = []
        for s in unknown:
            row = [Fraction(0)] * len(unknown)
            row[idx[s]] = Fraction(1)
            ns = succs(s)
            k = len(ns)
            rhs = Fraction(0)
            for t in ns:
                if t in targets:
                    rhs += Fraction(1, k)
                elif t in idx:
                    row[idx[t]] -= Fraction(1, k)
                # else cannot reach target -> contributes 0
            A.append(row)
            b.append(rhs)
        sol = _exact_linear_solve(A, b)
        if sol is None:
            p_abs = None
        else:
            p_abs = Fraction(1) if s0 in targets else (sol[idx[s0]] if s0 in idx else Fraction(0))
    else:
        p_abs = Fraction(1) if s0 in targets else Fraction(0)

    expected: Optional[Fraction] = None
    if p_abs == Fraction(1):
        unknown2 = sorted(s for s in reach if s not in targets)
        if s0 in targets:
            expected = Fraction(0)
        elif unknown2:
            idx2 = {s: i for i, s in enumerate(unknown2)}
            A = []
            b = []
            for s in unknown2:
                row = [Fraction(0)] * len(unknown2)
                row[idx2[s]] = Fraction(1)
                ns = succs(s)
                k = len(ns)
                if k == 0:
                    # terminal non-target: infinite hitting time
                    A = []
                    break
                rhs = Fraction(1)
                for t in ns:
                    if t in idx2:
                        row[idx2[t]] -= Fraction(1, k)
                A.append(row)
                b.append(rhs)
            if A:
                sol = _exact_linear_solve(A, b)
                if sol is not None:
                    expected = sol[idx2[s0]]

    # killed survival distribution: P(not yet hit target at t)
    dist: Dict[str, Fraction] = {s0: Fraction(1)}
    survival: List[Fraction] = []
    for t in range(max_horizon + 1):
        alive = sum((m for s, m in dist.items() if s not in targets), Fraction(0))
        survival.append(alive)
        if t == max_horizon:
            break
        nxt: Dict[str, Fraction] = defaultdict(Fraction)
        for s, mass in dist.items():
            if s in targets:
                continue
            ns = succs(s)
            if not ns:
                # terminal failure counts as alive/not absorbed at target
                nxt[s] += mass
                continue
            for u in ns:
                if u not in targets:
                    nxt[u] += mass / len(ns)
        dist = dict(nxt)

    return {
        "n_reachable": len(reach),
        "target_count_in_reachable": len(targets & reach),
        "absorption_probability": None if p_abs is None else exact_str(p_abs),
        "expected_hitting_time": None if expected is None else exact_str(expected),
        "survival_probability_0_to_H": [exact_str(x) for x in survival],
    }


def _exact_linear_solve(A: List[List[Fraction]], b: List[Fraction]) -> Optional[List[Fraction]]:
    n = len(A)
    if n == 0:
        return []
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            return None
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [x / pv for x in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [M[r][c] - f * M[col][c] for c in range(n + 1)]
    return [M[i][n] for i in range(n)]


# ---------------------------------------------------------------------------
# Causal-history / linearization checker
# ---------------------------------------------------------------------------


def local_two_step_independent(lts: FiniteLTS, state: str, a: str, b: str) -> bool:
    """Sound local independence of consecutive distinct events a then b at state.

    Requires both orders enabled and producing the same endpoint (diamond).
    This avoids the vacuity of the Round-1 global commutation relation.
    """
    if a == b:
        return False
    sa = lts.succ(state, a)
    if sa is None:
        return False
    sb = lts.succ(state, b)
    if sb is None:
        return False
    sab = lts.succ(sa, b)
    sba = lts.succ(sb, a)
    return sab is not None and sba is not None and sab == sba


def trace_classes(
    lts: FiniteLTS,
    start: Optional[str] = None,
    length: int = 0,
    actions: Optional[Sequence[str]] = None,
    max_words: int = 100000,
) -> Dict[str, Any]:
    """Exact causal-history classes of legal length-L words under local diamonds.

    Enumerates legal event words, then connects words differing by a swap of
    adjacent occurrences that are independent at the actual prefix state.  No
    global clock or linearization weighting is assumed.
    """
    s0 = lts.initial if start is None else start
    acts = tuple(actions) if actions is not None else lts.actions
    words: List[Tuple[str, ...]] = []

    def dfs(state: str, prefix: Tuple[str, ...]) -> None:
        if len(words) > max_words:
            raise ProtocolError("trace_classes word cap exceeded")
        if len(prefix) == length:
            words.append(prefix)
            return
        for a in acts:
            nxt = lts.succ(state, a)
            if nxt is not None:
                dfs(nxt, prefix + (a,))

    dfs(s0, ())
    word_index = {w: i for i, w in enumerate(words)}
    parent = list(range(len(words)))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x: int, y: int) -> None:
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[max(rx, ry)] = min(rx, ry)

    for w in words:
        i = word_index[w]
        state = s0
        prefix_state: List[str] = [s0]
        for a in w:
            nxt = lts.succ(state, a)
            assert nxt is not None
            state = nxt
            prefix_state.append(state)
        for k in range(length - 1):
            a, b = w[k], w[k + 1]
            if local_two_step_independent(lts, prefix_state[k], a, b):
                swapped = w[:k] + (b, a) + w[k + 2 :]
                j = word_index.get(swapped)
                if j is not None:
                    union(i, j)
    classes: Dict[int, List[Tuple[str, ...]]] = defaultdict(list)
    for i, w in enumerate(words):
        classes[find(i)].append(w)
    sizes = sorted((len(v) for v in classes.values()), reverse=True)
    return {
        "length": length,
        "legal_word_count": len(words),
        "trace_class_count": len(classes),
        "class_sizes_desc": sizes,
        "classes": sorted(
            [sorted(v) for v in classes.values()], key=lambda c: (-len(c), c[0] if c else ())
        ),
    }


def naive_global_commutation_report(
    lts: FiniteLTS,
    start: Optional[str] = None,
    actions: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Report the unsound global relation: commute at every co-enabled state.

    A pair with no co-enabled reachable state is vacuously classified as
    independent by that definition; we flag such pairs and one-way enabling
    witnesses.  This is the Round-1 B2 blocker made executable.
    """
    s0 = lts.initial if start is None else start
    acts = sorted(tuple(actions) if actions is not None else lts.actions)
    reach = sorted(reachable_states(lts, s0, acts))
    vacuous: List[List[str]] = []
    one_way: List[Dict[str, Any]] = []
    violators: List[Dict[str, Any]] = []
    for i in range(len(acts)):
        for j in range(i + 1, len(acts)):
            a, b = acts[i], acts[j]
            co = [s for s in reach if lts.succ(s, a) is not None and lts.succ(s, b) is not None]
            if not co:
                vacuous.append([a, b])
            bad = []
            for s in co:
                sa = lts.succ(s, a)
                sb = lts.succ(s, b)
                assert sa is not None and sb is not None
                sab = lts.succ(sa, b)
                sba = lts.succ(sb, a)
                if sab is None or sba is None or sab != sba:
                    bad.append(s)
            if bad:
                violators.append({"pair": [a, b], "states": bad[:5]})
            en_ab = [
                s
                for s in reach
                if lts.succ(s, a) is not None
                and lts.succ(s, b) is None
                and lts.succ(lts.succ(s, a), b) is not None  # type: ignore[arg-type]
            ]
            en_ba = [
                s
                for s in reach
                if lts.succ(s, b) is not None
                and lts.succ(s, a) is None
                and lts.succ(lts.succ(s, b), a) is not None  # type: ignore[arg-type]
            ]
            if en_ab or en_ba:
                one_way.append(
                    {
                        "pair": [a, b],
                        "a_enables_b_states": en_ab[:5],
                        "b_enables_a_states": en_ba[:5],
                    }
                )
    return {
        "reachable_state_count": len(reach),
        "vacuous_pairs": vacuous,
        "commutation_violations": violators,
        "one_way_enabling": one_way,
        "unsound_if_vacuous_treated_independent": bool(vacuous and (one_way or violators)),
    }


def permutation_equivariance_report(
    lts: FiniteLTS,
    permute_state: Mapping[str, str],
    permute_action: Mapping[str, str],
) -> Dict[str, Any]:
    """Check an explicit group action (bijections on states and actions)."""
    errors: List[str] = []
    state_keys = set(lts.state_keys)
    if set(permute_state) != state_keys or set(permute_state.values()) != state_keys:
        errors.append("state permutation is not a bijection on state_keys")
    if set(permute_action) != set(lts.actions) or set(permute_action.values()) != set(lts.actions):
        errors.append("action permutation is not a bijection on actions")
    if not errors:
        for s in lts.state_keys:
            ps = permute_state[s]
            for a in lts.actions:
                pa = permute_action[a]
                t = lts.succ(s, a)
                pt = lts.succ(ps, pa)
                if t is None:
                    if pt is not None:
                        errors.append(f"disabled {a}@{s} maps to enabled {pa}@{ps}")
                else:
                    if pt != permute_state.get(t):
                        errors.append(f"transition mismatch {a}@{s}->{t}")
    return {"ok": not errors, "errors": errors[:20]}


# ---------------------------------------------------------------------------
# Canonical micro-benchmarks used by selftest and benchmark registry
# ---------------------------------------------------------------------------


def make_sb0_lts() -> FiniteLTS:
    """SB0: one site, alphabet {0,1,2}; a:0->1, b:1->2."""
    return FiniteLTS(
        actions=("a", "b"),
        state_keys=("0", "1", "2"),
        initial="0",
        transitions={"0": {"a": "1"}, "1": {"b": "2"}, "2": {}},
        reads={"a": (0,), "b": (0,)},
        writes={"a": 0, "b": 0},
        meta={
            "benchmark_id": "SB0_enabling_vacuity",
            "description": "one-site chain a:0->1, b:1->2; ab legal, ba illegal",
        },
    )


def make_independent_two_site_lts() -> FiniteLTS:
    """Two independent one-site writes: a sets site0 0->1, b sets site1 0->1."""
    actions = ("a", "b")
    states = ["00", "10", "01", "11"]
    trans: Dict[str, Dict[str, str]] = {}
    for s in states:
        row: Dict[str, str] = {}
        if s[0] == "0":
            row["a"] = "1" + s[1]
        if s[1] == "0":
            row["b"] = s[0] + "1"
        trans[s] = row
    return FiniteLTS(
        actions=actions,
        state_keys=tuple(states),
        initial="00",
        transitions=trans,
        reads={"a": (0,), "b": (1,)},
        writes={"a": 0, "b": 1},
        meta={"description": "two commuting independent one-site writes"},
    )


def make_sb4_h1_lts(n: int, nucleate: bool = False) -> FiniteLTS:
    """SB4: rootless homogeneous two-role turnover world H1.

    Alphabet {0, A, B}; ordered-pair ``produce_opposite(i,j)`` reads i,j and
    writes i (if i=0 and j is a role, write the opposite role); one-site
    ``decay(i)`` turns A/B to 0; optional external ``nucleate_A/B(i)``.
    State keys are strings of length n.
    """
    if n < 1:
        raise ProtocolError("n must be >= 1")
    states = ["".join(p) for p in _product("0AB", n)]
    actions: List[str] = []
    trans: Dict[str, Dict[str, str]] = {}
    writes: Dict[str, int] = {}
    reads: Dict[str, Tuple[int, ...]] = {}
    for i in range(n):
        actions.append(f"decay_{i}")
        writes[f"decay_{i}"] = i
        reads[f"decay_{i}"] = (i,)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            name = f"produce_opposite_{i}_{j}"
            actions.append(name)
            writes[name] = i
            reads[name] = (i, j)
    if nucleate:
        for i in range(n):
            for t in ("A", "B"):
                name = f"nucleate_{t}_{i}"
                actions.append(name)
                writes[name] = i
                reads[name] = (i,)
    for s in states:
        row: Dict[str, str] = {}
        for i in range(n):
            if s[i] in ("A", "B"):
                row[f"decay_{i}"] = s[:i] + "0" + s[i + 1 :]
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                if s[i] == "0" and s[j] in ("A", "B"):
                    opp = "B" if s[j] == "A" else "A"
                    row[f"produce_opposite_{i}_{j}"] = s[:i] + opp + s[i + 1 :]
        if nucleate:
            for i in range(n):
                if s[i] == "0":
                    for t in ("A", "B"):
                        row[f"nucleate_{t}_{i}"] = s[:i] + t + s[i + 1 :]
        trans[s] = row
    return FiniteLTS(
        actions=tuple(actions),
        state_keys=tuple(states),
        initial="A" + "0" * (n - 1),
        transitions=trans,
        reads=reads,
        writes=writes,
        meta={"benchmark_id": "SB4_h1_two_role_turnover", "n": n, "nucleate": nucleate},
    )


def _product(alphabet: str, n: int) -> Iterable[Tuple[str, ...]]:
    if n == 0:
        yield ()
        return
    for tail in _product(alphabet, n - 1):
        for c in alphabet:
            yield (c,) + tail


# ---------------------------------------------------------------------------
# Shared benchmark registry (calibration/instrument comparators only)
# ---------------------------------------------------------------------------

SHARED_BENCHMARKS: Dict[str, Dict[str, Any]] = {
    "SB0_enabling_vacuity": {
        "title": "Enabling vacuity / linearization soundness micro-world",
        "world": (
            "One site, alphabet {0,1,2}; a enabled iff state=0 writes 1; "
            "b enabled iff state=1 writes 2; initial 0."
        ),
        "reference": {
            "ab_legal": True,
            "ba_legal": False,
            "naive_global_relation_vacuous_pair": ["a", "b"],
            "local_independence_at_0": False,
            "trace_class_count_length_2": 1,
        },
        "applicable_lanes": ["E", "H", "G"],
        "note": "Not discovery evidence; instrument test for causal-history definitions.",
    },
    "SB1_stage1_path6_cycle6": {
        "title": "Stage-1 path6/cycle6 generational world exact scheduler counts",
        "world": (
            "Stage-1 one-site-write intact generational world on path6/cycle6 "
            "(autonomy_core.py; generational_goal: scaffold>=3, role>=2, and an "
            "alternating SCAFFOLD-ROLE-SCAFFOLD-ROLE simple chain length 4)."
        ),
        "reference": {
            "path6_min_events_to_goal": 5,
            "path6_L5_goal_over_legal_words": "10/80",
            "path6_L5_uniform_enabled_event_goal_probability": "1/8",
            "path6_L6_goal_over_legal_words": "35/160",
            "path6_L6_uniform_enabled_event_goal_probability": "7/32",
            "path6_L6_terminal_words": 160,
            "cycle6_min_events_to_goal": 5,
            "cycle6_L5_goal_over_legal_words": "26/256",
            "cycle6_L5_uniform_enabled_event_goal_probability": "13/128",
            "cycle6_L6_word_uniform_goal_probability": "53/156",
            "cycle6_L6_uniform_enabled_event_goal_probability": "11/32",
        },
        "applicable_lanes": ["A", "E", "F", "H"],
        "note": "Round-1 calibration; do not cite as spontaneous discovery.",
    },
    "SB2_c_ring_repair": {
        "title": "Symmetric pair-register repair/ablation benchmark (C world)",
        "world": (
            "Lane-C symmetric local-event world with generated E(s) subset of "
            "declared potential pairs P in {K4,C4,P4,2K2}, n=4, L=2; damaged "
            "state active nodes {0,1} with all edge lifetimes 0; constructive "
            "goal closed_collective. S_cycle is 4-ring, all nodes active, all 4 "
            "edges lifetime 2."
        ),
        "reference": {
            "constructive_repair_min_K4": 3,
            "constructive_repair_min_C4": 5,
            "constructive_repair_min_P4": None,
            "constructive_repair_min_2K2": None,
            "all_actions_including_decay_min_all_four": 3,
            "S_cycle_single_active_site_decays_exact_restore": "8/8",
            "S_cycle_single_active_site_decay_cost_1_count": 8,
            "S_cycle_burst_goal_unrecoverable": {
                "k=1": "0/8",
                "k=2": "0/28",
                "k=3": "0/56",
                "k=4": "1/70",
                "k=8": "1/1",
            },
        },
        "applicable_lanes": ["A", "B", "D", "H"],
        "note": "Generated connectivity vs supplied potential; not discovery evidence.",
    },
    "SB3_geometry_profile_pair": {
        "title": "Behavioural profile separation: Q4/torus vs circulant (n=16)",
        "world": (
            "Behaviourally derived directed influence graph E_beh of the Lane-D "
            "uniform rule family on supplied topologies: torus4x4 ~ cube_Q4 ~ "
            "K2^4 (Gray bijection) versus circulant16(1,2), both n=16, "
            "4-regular, 32 undirected edges, diameter 4, vertex/edge "
            "connectivity 4. Low-diameter controls star64 (diam 2), complete64 "
            "(diam 1)."
        ),
        "reference": {
            "Q4_torus_isomorphic": True,
            "Q4_torus_ball_means_k1_k2_k3": [5, 11, 15],
            "Q4_torus_min_boundary_VE_m8": [6, 8],
            "circulant16_1_2_ball_means_k1_k2_k3": [5, 9, 13],
            "circulant16_1_2_min_boundary_VE_m8": [4, 6],
            "star64_diameter": 2,
            "complete64_diameter": 1,
        },
        "applicable_lanes": ["B", "D", "G", "H"],
        "note": "Exact finite profile; no emergent-dimension claim.",
    },
    "SB4_h1_two_role_turnover": {
        "title": "Rootless homogeneous two-role turnover world H1",
        "world": (
            "n interchangeable sites, alphabet {0,A,B}; for distinct i,j, "
            "produce_opposite(i,j) reads sites i,j and writes i: if x_i=0 and "
            "x_j in {A,B}, write the opposite role of x_j; decay(i) maps A/B->0. "
            "Optional external nucleate_A/B(i) is unguarded and excluded at "
            "epsilon=0. Goal predicates AnyRole, TwoRoles. Initial calibration "
            "state is A0...0 unless stated."
        ),
        "reference": {
            "n=2_uniform_enabled_event_absorption_probability": "1",
            "n=2_expected_extinction_time_events": "3",
            "n=2_survival_H0_to_H6": ["1", "1/2", "1/2", "1/4", "1/4", "1/8", "1/8"],
            "n=3_uniform_enabled_event_absorption_probability": "1",
            "n=3_expected_extinction_time_events": "9",
            "n=3_survival_H0_to_H6": ["1", "2/3", "2/3", "5/9", "5/9", "25/54", "25/54"],
            "n=4_uniform_enabled_event_absorption_probability": "1",
            "n=4_expected_extinction_time_events": "31",
            "n=4_survival_H0_to_H6": ["1", "3/4", "3/4", "11/16", "11/16", "125/192", "125/192"],
            "guarded_all_zero_to_role_reachable": False,
            "guarded_both_roles_plus_vacancy_single_role_decay_restore_cost": 1,
            "guarded_single_role_decay_total_loss_unrecoverable": True,
            "guarded_total_role_loss_unrecoverable": True,
        },
        "applicable_lanes": ["A", "C", "D", "E", "F", "H"],
        "note": (
            "Absorption values verified in verification_core selftest under the "
            "declared uniform-enabled-event law; finite-n exact, no asymptotic claim."
        ),
    },
    "SB5_representation_tc": {
        "title": "Exact representation / total-correlation benchmark",
        "world": (
            "Exact rational joint distributions: L-shape uniform on "
            "{(0,0),(1,0),(0,1)}; product [[1/3,1/3],[1/6,1/6]]; non-product "
            "[[2/5,1/10],[1/10,2/5]]; parity uniform on {(0,0),(1,1)}."
        ),
        "reference": {
            "L_shape_H_joint_terms": {"3": "1"},
            "L_shape_sum_marginal_H_terms": {"3": "2", "2": "-4/3"},
            "L_shape_TC_terms": {"3": "1", "2": "-4/3"},
            "L_shape_log2_box_over_support_terms": {"2": "1", "3": "-1"},
            "L_shape_gap_positive_integer_certificate": "3^6=729 < 2^10=1024",
            "product_TC_terms": {},
            "non_product_TC_terms": {"2": "13/5", "5": "-1"},
            "parity_TC_terms": {"2": "1"},
        },
        "applicable_lanes": ["D", "E", "G", "H"],
        "note": "Exact symbolic log2 terms; decimal approximations are diagnostic only.",
    },
}

LANE_BENCHMARK_SUBSETS: Dict[str, Tuple[str, ...]] = {
    "A": ("SB1_stage1_path6_cycle6", "SB2_c_ring_repair", "SB4_h1_two_role_turnover"),
    "B": ("SB2_c_ring_repair", "SB3_geometry_profile_pair", "SB4_h1_two_role_turnover"),
    "C": ("SB4_h1_two_role_turnover",),
    "D": ("SB2_c_ring_repair", "SB3_geometry_profile_pair", "SB4_h1_two_role_turnover"),
    "E": ("SB0_enabling_vacuity", "SB1_stage1_path6_cycle6", "SB4_h1_two_role_turnover"),
    "F": ("SB1_stage1_path6_cycle6", "SB4_h1_two_role_turnover"),
    "G": ("SB0_enabling_vacuity", "SB3_geometry_profile_pair", "SB5_representation_tc"),
    "H": (
        "SB0_enabling_vacuity",
        "SB2_c_ring_repair",
        "SB3_geometry_profile_pair",
        "SB4_h1_two_role_turnover",
        "SB5_representation_tc",
    ),
}


# ---------------------------------------------------------------------------
# Schema validation helpers (data-level and file-level)
# ---------------------------------------------------------------------------


def _nonempty(x: Any) -> bool:
    if isinstance(x, str):
        return bool(x.strip())
    if isinstance(x, (list, tuple, dict, set)):
        return len(x) > 0
    return x is not None


def lane_letter(lane: Any) -> Optional[str]:
    if not isinstance(lane, str) or not lane.strip():
        return None
    m = re.search(r"(?:^|[^A-Za-z])([A-H])(?:[^A-Za-z]|$)", lane.strip())
    if m:
        return m.group(1)
    c = lane.strip()[0].upper()
    return c if c in LANE_REQUIRED_CONTROLS else None


def validate_prereg_data(data: Any, *, strict: bool = True) -> List[str]:
    errors: List[str] = []
    warnings: List[str] = []
    if not isinstance(data, dict):
        return ["prereg must be a JSON object"]
    required = [
        "schema",
        "lane",
        "status",
        "written_before_run",
        "date_utc",
        "question",
        "orientation",
        "levels_addressed",
        "world_class",
        "process_measure",
        "global_clock_assumed",
        "global_measure_assumed",
        "operational_measures",
        "decision_rule",
        "controls",
        "negative_examples",
        "symmetry_accounting",
        "supplied_vs_generated_connectivity",
        "finite_vs_asymptotic_scope",
        "exact_arithmetic_policy",
        "roles",
        "trajectory_visualization_plan",
        "shared_benchmarks",
        "amendment_policy",
    ]
    for k in required:
        if k not in data:
            errors.append(f"prereg missing required key {k!r}")
        elif not _nonempty(data[k]):
            errors.append(f"prereg key {k!r} must be nonempty")
    if "orientation" in data:
        ori = data["orientation"]
        if isinstance(ori, dict):
            for k in (
                "conceptual_question",
                "alternatives_assumptions",
                "advance_boundary_failure",
                "avoiding_count_progress",
                "unresolved_redirection",
            ):
                if not _nonempty(ori.get(k)):
                    errors.append(f"prereg.orientation missing/nonempty {k!r}")
        else:
            errors.append("prereg.orientation must be an object with the five AGENTS.md fields")
    if data.get("global_clock_assumed") is not False:
        if data.get("global_clock_assumed") is True:
            if not _nonempty(data.get("specialization_justification")):
                errors.append(
                    "global_clock_assumed true requires specialization_justification"
                )
        else:
            errors.append("global_clock_assumed must be boolean")
    if data.get("global_measure_assumed") is not False:
        if data.get("global_measure_assumed") is True:
            if not _nonempty(data.get("measure_law")) or not _nonempty(
                data.get("measure_justification")
            ):
                errors.append(
                    "global_measure_assumed true requires measure_law and measure_justification"
                )
        else:
            errors.append("global_measure_assumed must be boolean")
    if "process_measure" in data and not _nonempty(data.get("process_measure")):
        errors.append("process_measure must declare temporal/process assumptions")
    om = data.get("operational_measures")
    if isinstance(om, list):
        if not om:
            errors.append("operational_measures must list at least one measure")
        for i, m in enumerate(om):
            if not isinstance(m, dict):
                errors.append(f"operational_measures[{i}] must be an object")
                continue
            for k in ("name", "interface", "estimator", "horizon"):
                if not _nonempty(m.get(k)):
                    errors.append(f"operational_measures[{i}] missing {k!r}")
    elif isinstance(om, dict):
        if not om:
            errors.append("operational_measures must be nonempty")
    elif om is not None:
        errors.append("operational_measures must be list or object")
    # finite/asymptotic declaration
    if _nonempty(data.get("finite_vs_asymptotic_scope")):
        pass
    # exact arithmetic
    eap = data.get("exact_arithmetic_policy")
    if isinstance(eap, str) and not re.search(r"fraction|exact|rational", eap, re.I):
        errors.append("exact_arithmetic_policy must state exact/Fraction policy")
    elif isinstance(eap, dict):
        for k in ("finite_arithmetic", "float_policy"):
            if not _nonempty(eap.get(k)):
                errors.append(f"exact_arithmetic_policy missing {k!r}")
    # controls and negative examples minimal
    controls = data.get("controls")
    if isinstance(controls, list):
        if not controls:
            errors.append("controls list cannot be empty")
    elif isinstance(controls, dict):
        if not controls:
            errors.append("controls object cannot be empty")
    ne = data.get("negative_examples")
    if isinstance(ne, list):
        if len(ne) < 4:
            warnings.append(
                "prereg negative_examples has fewer than 4 entries; protocol requires "
                "static/noisy/extinction/supplied-structure/planner-low-prob controls"
            )
    # benchmarks
    bm = data.get("shared_benchmarks")
    if isinstance(bm, list) and bm:
        for b in bm:
            bid = b.get("id") if isinstance(b, dict) else b
            if bid not in SHARED_BENCHMARKS:
                errors.append(f"unknown shared benchmark id {bid!r}")
    elif bm == []:
        if not _nonempty(data.get("benchmark_waiver")):
            errors.append("empty shared_benchmarks requires benchmark_waiver")
    elif bm is not None:
        errors.append("shared_benchmarks must be a list")
    if "schema" in data and data["schema"] != SCHEMA_PREREG:
        warnings.append(
            f"prereg schema {data['schema']!r} differs from expected {SCHEMA_PREREG!r}"
        )
    floats = check_no_float(data)
    if floats:
        warnings.append(
            "prereg contains native floats at "
            + ", ".join(floats[:5])
            + "; document tolerance/justification or use exact rationals"
        )
    if strict:
        return errors + [f"WARNING: {w}" for w in warnings]
    return errors + [f"WARNING: {w}" for w in warnings]


def _split_header_line(line: str) -> List[str]:
    return next(csv.reader([line], delimiter="\t"))


def validate_claims_text(text: str) -> List[str]:
    errors: List[str] = []
    rows = list(csv.reader(io.StringIO(text), delimiter="\t"))
    rows = [r for r in rows if any(cell.strip() for cell in r)]
    if not rows:
        return ["claims.tsv is empty"]
    header = [h.strip() for h in rows[0]]
    for col in CLAIM_COLUMNS:
        if col not in header:
            errors.append(f"claims.tsv missing column {col!r}")
    if errors:
        return errors
    idx = {name: header.index(name) for name in CLAIM_COLUMNS}
    seen: Set[str] = set()
    for line_no, row in enumerate(rows[1:], start=2):
        if len(row) < len(header):
            errors.append(f"claims.tsv line {line_no}: fewer columns than header")
            continue
        rec = {name: row[idx[name]].strip() for name in CLAIM_COLUMNS}
        cid = rec["id"]
        if not cid:
            errors.append(f"claims.tsv line {line_no}: empty id")
        if cid in seen:
            errors.append(f"claims.tsv line {line_no}: duplicate id {cid}")
        seen.add(cid)
        status = rec["status"]
        if status not in CLAIM_STATUSES:
            errors.append(f"claims.tsv {cid}: invalid status {status!r}")
        scope = rec["scope"]
        pref = scope.split(":")[0].split()[0].lower() if scope else ""
        if not any(scope.lower().startswith(p) for p in SCOPE_PREFIXES):
            errors.append(
                f"claims.tsv {cid}: scope must start with one of {SCOPE_PREFIXES}"
            )
        for k in ("claim", "evidence", "provenance", "owner", "stage"):
            if not rec[k]:
                errors.append(f"claims.tsv {cid}: empty {k}")
        if status == "empirical" and not scope.lower().startswith("finite"):
            errors.append(f"claims.tsv {cid}: empirical claim must have finite scope")
        if status == "conjecture" and not (
            scope.lower().startswith("asymptotic")
            or scope.lower().startswith("infinite")
            or scope.lower().startswith("open")
        ):
            errors.append(
                f"claims.tsv {cid}: conjecture must have asymptotic/infinite/open scope"
            )
        if status == "calibration":
            if "discovery" in rec["claim"].lower() and "not discovery" not in rec[
                "claim"
            ].lower():
                errors.append(
                    f"claims.tsv {cid}: calibration claim cannot assert discovery"
                )
        if status == "theorem":
            ev = (rec["evidence"] + " " + rec["provenance"]).lower()
            if not re.search(r"lean|proof|theorem|verifier|exact", ev):
                errors.append(
                    f"claims.tsv {cid}: theorem evidence must cite proof/Lean/exact verifier"
                )
        if status in ("theorem", "counterexample", "empirical") and not rec["caveats"]:
            warnings_note = f"claims.tsv {cid}: empty caveats for load-bearing status"
            errors.append(warnings_note)
    return errors


def validate_controls_data(data: Any) -> List[str]:
    errors: List[str] = []
    if not isinstance(data, dict):
        return ["controls.json must be an object"]
    for k in ("schema", "lane", "entries"):
        if k not in data:
            errors.append(f"controls.json missing {k!r}")
    entries = data.get("entries")
    if not isinstance(entries, list) or not entries:
        return errors + ["controls.json entries must be a nonempty list"]
    seen: Dict[str, str] = {}
    for i, e in enumerate(entries):
        if not isinstance(e, dict):
            errors.append(f"controls[{i}] not object")
            continue
        cls = e.get("class")
        if not cls:
            errors.append(f"controls[{i}] missing class")
            continue
        if cls in seen:
            errors.append(f"controls duplicate class {cls!r}")
        status = e.get("status")
        seen[cls] = status if isinstance(status, str) else ""
        if status not in CONTROL_STATUSES:
            errors.append(f"controls {cls}: invalid status {status!r}")
        if status in ("run", "boundary", "refuted"):
            for k in ("evidence", "outcome"):
                if not _nonempty(e.get(k)):
                    errors.append(f"controls {cls}: {k} required for status {status}")
        if status == "not_applicable" and not (
            _nonempty(e.get("reason")) or _nonempty(e.get("notes"))
        ):
            errors.append(f"controls {cls}: not_applicable requires reason")
    letter = lane_letter(data.get("lane"))
    required = list(COMMON_CONTROL_CLASSES)
    if letter:
        required += list(LANE_REQUIRED_CONTROLS[letter])
    for cls in required:
        if cls not in seen:
            errors.append(f"controls missing required class {cls!r}")
    return errors


def validate_roles_data(data: Any) -> List[str]:
    errors: List[str] = []
    if not isinstance(data, dict):
        return ["roles.json must be an object"]
    required = (
        "schema",
        "lane",
        "separation_level",
        "generator",
        "observer_measurement",
        "evaluator",
        "blinded",
        "prediction_commitment_before_reveal",
        "discovery_claims",
        "shared_rng",
        "leakage_checks",
    )
    for k in required:
        if k not in data:
            errors.append(f"roles.json missing {k!r}")
    for k in ("generator", "observer_measurement", "evaluator"):
        if not _nonempty(data.get(k)):
            errors.append(f"roles.json {k!r} must be nonempty")
    level = data.get("separation_level")
    if level not in SEPARATION_LEVELS:
        errors.append(f"invalid separation_level {level!r}")
    if not isinstance(data.get("blinded"), bool):
        errors.append("roles.blinded must be boolean")
    if not isinstance(data.get("shared_rng"), bool):
        errors.append("roles.shared_rng must be boolean")
    if data.get("shared_rng") is True:
        errors.append("shared_rng must be false; roles cannot share mutable RNG state")
    checks = data.get("leakage_checks")
    if not isinstance(checks, list) or not checks:
        errors.append("roles.leakage_checks must be a nonempty list")
    else:
        for i, c in enumerate(checks):
            if isinstance(c, dict):
                if not _nonempty(c.get("check")) or not _nonempty(c.get("result")):
                    errors.append(f"leakage_checks[{i}] needs check and result")
                if c.get("result") not in ("pass", "fail", "not_applicable"):
                    errors.append(f"leakage_checks[{i}] invalid result")
            elif not isinstance(c, str) or not c.strip():
                errors.append(f"leakage_checks[{i}] must be nonempty string/object")
    if data.get("discovery_claims") is True:
        if level != "full_three_role_blinded":
            errors.append(
                "discovery_claims true requires separation_level full_three_role_blinded"
            )
        if data.get("blinded") is not True:
            errors.append("discovery_claims true requires blinded true")
        if data.get("prediction_commitment_before_reveal") is not True:
            errors.append(
                "discovery_claims true requires predictions committed before reveal"
            )
    if level == "theory_no_empirical_run" and data.get("discovery_claims") is True:
        errors.append("theory_no_empirical_run cannot carry discovery claims")
    return errors


def validate_benchmarks_data(data: Any) -> List[str]:
    errors: List[str] = []
    if not isinstance(data, dict):
        return ["benchmarks.json must be an object"]
    for k in ("schema", "lane", "entries"):
        if k not in data:
            errors.append(f"benchmarks.json missing {k!r}")
    entries = data.get("entries")
    if not isinstance(entries, list):
        return errors + ["benchmarks.json entries must be a list"]
    seen: Set[str] = set()
    for i, e in enumerate(entries):
        if not isinstance(e, dict):
            errors.append(f"benchmarks[{i}] not object")
            continue
        bid = e.get("benchmark_id")
        if bid not in SHARED_BENCHMARKS:
            errors.append(f"benchmarks[{i}] unknown benchmark_id {bid!r}")
        if bid in seen:
            errors.append(f"benchmarks duplicate {bid!r}")
        seen.add(bid)
        status = e.get("status")
        if status not in BENCHMARK_STATUSES:
            errors.append(f"benchmark {bid}: invalid status {status!r}")
        if status == "not_applicable":
            if not (_nonempty(e.get("notes")) or _nonempty(e.get("reason"))):
                errors.append(f"benchmark {bid}: not_applicable requires notes/reason")
        else:
            er = e.get("exact_results")
            if not isinstance(er, dict) or not er:
                errors.append(f"benchmark {bid}: exact_results must be nonempty object")
            else:
                floats = check_no_float(er)
                if floats:
                    errors.append(
                        f"benchmark {bid}: native float in exact_results at {floats[:5]}"
                    )
            if status == "refuted_boundary" and not _nonempty(e.get("notes")):
                errors.append(f"benchmark {bid}: refuted_boundary requires notes")
    letter = lane_letter(data.get("lane"))
    if letter:
        for bid in LANE_BENCHMARK_SUBSETS[letter]:
            if bid not in seen:
                errors.append(
                    f"benchmarks missing required Round-2 benchmark {bid!r} for lane {letter}"
                )
    return errors


def check_svg_accessibility(svg_text: str) -> List[str]:
    errors: List[str] = []
    if not re.search(r"role\s*=\s*['\"]img['\"]", svg_text):
        errors.append('SVG missing role="img"')
    if not re.search(r"<title[\s>]", svg_text, re.I):
        errors.append("SVG missing <title>")
    if not re.search(r"<desc[\s>]", svg_text, re.I):
        errors.append("SVG missing <desc>")
    if re.search(r"<script[\s>]", svg_text, re.I):
        errors.append("SVG must not contain scripts")
    return errors


def validate_visualizations_data(
    data: Any, lane_dir: Optional[Path] = None, repo_root: Path = ROOT
) -> List[str]:
    errors: List[str] = []
    if not isinstance(data, dict):
        return ["visualizations metadata must be object"]
    figs = data.get("figures")
    if not isinstance(figs, list) or not figs:
        return ["visualizations metadata requires nonempty figures list"]
    for i, f in enumerate(figs):
        if not isinstance(f, dict):
            errors.append(f"figures[{i}] not object")
            continue
        for k in ("path", "sha256", "figure_role", "title", "description", "semantics"):
            if not _nonempty(f.get(k)):
                errors.append(f"figures[{i}] missing {k!r}")
        sha = f.get("sha256")
        if sha and not HEX64.match(str(sha)):
            errors.append(f"figures[{i}] sha256 malformed")
        if lane_dir is not None and f.get("path"):
            cands = [lane_dir / f["path"], repo_root / f["path"]]
            fp = next((p for p in cands if p.exists()), None)
            if fp is None:
                errors.append(f"figures[{i}] path does not exist: {f['path']}")
            else:
                raw = fp.read_bytes()
                if sha and sha256_bytes(raw) != sha:
                    errors.append(f"figures[{i}] sha256 mismatch")
                if fp.suffix.lower() == ".svg":
                    errors.extend(
                        f"figures[{i}] " + e for e in check_svg_accessibility(
                            raw.decode("utf-8", errors="replace")
                        )
                    )
        raw_sources = f.get("raw_sources")
        if raw_sources:
            if not isinstance(raw_sources, list):
                errors.append(f"figures[{i}] raw_sources must be list")
            else:
                for rs in raw_sources:
                    if not isinstance(rs, dict):
                        errors.append(f"figures[{i}] raw_sources entry not object")
                        continue
                    if not _nonempty(rs.get("path")) or not _nonempty(rs.get("sha256")):
                        errors.append(f"figures[{i}] raw source needs path and sha256")
                    elif lane_dir is not None:
                        cands = [lane_dir / rs["path"], repo_root / rs["path"]]
                        fp = next((p for p in cands if p.exists()), None)
                        if fp is None:
                            errors.append(
                                f"figures[{i}] raw source missing: {rs['path']}"
                            )
                        elif sha256_bytes(fp.read_bytes()) != rs["sha256"]:
                            errors.append(
                                f"figures[{i}] raw source sha mismatch: {rs['path']}"
                            )
    return errors


def validate_trajectories_data(data: Any) -> List[str]:
    """Validate trajectories/index.json.

    Expected: {"schema", "lane", "required_roles": [...], "records":[
      {"trajectory_id","path", "sha256", "covers":[...], "outcome_label",
       "selection_rule"} ...]}.
    If records contain inline records they must include initial_state,
    event_word, state_sequence, observation_trace.
    """
    errors: List[str] = []
    if not isinstance(data, dict):
        return ["trajectories index must be object"]
    for k in ("schema", "lane", "records"):
        if k not in data:
            errors.append(f"trajectories index missing {k!r}")
    records = data.get("records")
    if not isinstance(records, list):
        return errors + ["trajectories.records must be list"]
    required_roles = data.get("required_roles", ["formation", "failure"])
    if not isinstance(required_roles, list):
        errors.append("trajectories.required_roles must be list")
        required_roles = []
    covered: Set[str] = set()
    outcomes: Set[str] = set()
    for i, r in enumerate(records):
        if not isinstance(r, dict):
            errors.append(f"trajectory record {i} not object")
            continue
        for k in ("trajectory_id", "covers", "outcome_label", "selection_rule"):
            if not _nonempty(r.get(k)):
                errors.append(f"trajectory record {i} missing {k!r}")
        covers = r.get("covers")
        if isinstance(covers, list):
            covered.update(str(c) for c in covers)
        outcomes.add(str(r.get("outcome_label", "")).lower())
        if r.get("selection_rule") in ("successes_only", "best_only"):
            errors.append(f"trajectory record {i}: success-only selection is forbidden")
        if "state_sequence" in r:
            seq = r.get("state_sequence")
            word = r.get("event_word")
            if not isinstance(seq, list) or not isinstance(word, list):
                errors.append(f"trajectory record {i}: state_sequence/event_word must be lists")
            elif len(seq) != len(word) + 1:
                errors.append(
                    f"trajectory record {i}: len(state_sequence) != len(event_word)+1"
                )
            for k in ("initial_state", "observation_trace"):
                if k not in r:
                    errors.append(f"trajectory record {i} missing {k!r}")
            floats = check_no_float(seq)
            if floats:
                errors.append(f"trajectory record {i}: native float in state_sequence")
    for role in required_roles:
        if role not in covered and not any(role in s for s in covered):
            errors.append(f"trajectories do not cover required role {role!r}")
    if records and all(o in ("success", "formation", "recovery", "pass") for o in outcomes):
        errors.append("trajectories retain only successes; failures must be retained")
    return errors


def validate_commitment_log(path: Path, lane_dir: Optional[Path] = None) -> List[str]:
    errors: List[str] = []
    if not path.exists():
        return [f"commitment log missing: {path}"]
    allowed_kinds = {
        "prereg",
        "measurement_spec",
        "prediction",
        "score_script",
        "truth_reveal",
        "world_card",
    }
    seen_seq: List[int] = []
    reveal_seq: Optional[int] = None
    last_prediction_seq: Optional[int] = None
    prereg_seq: Optional[int] = None
    score_script_seq: Optional[int] = None
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"commitment log line {line_no}: invalid JSON ({exc})")
            continue
        if not isinstance(rec, dict):
            errors.append(f"commitment log line {line_no}: not object")
            continue
        for k in ("seq", "role", "artifact_kind", "path", "sha256"):
            if k not in rec:
                errors.append(f"commitment line {line_no}: missing {k!r}")
        if not isinstance(rec.get("seq"), int):
            errors.append(f"commitment line {line_no}: seq must be int")
        else:
            seen_seq.append(rec["seq"])
        if rec.get("artifact_kind") not in allowed_kinds:
            errors.append(f"commitment line {line_no}: invalid artifact_kind")
        if rec.get("sha256") and not HEX64.match(str(rec["sha256"])):
            errors.append(f"commitment line {line_no}: malformed sha256")
        p = rec.get("path")
        if isinstance(p, str):
            cands = []
            if lane_dir is not None:
                cands.append(lane_dir / p)
            cands.append(ROOT / p)
            fp = next((x for x in cands if x.exists()), None)
            if fp is None:
                errors.append(f"commitment line {line_no}: artifact missing {p}")
            elif rec.get("sha256") and sha256_bytes(fp.read_bytes()) != rec["sha256"]:
                errors.append(f"commitment line {line_no}: artifact sha mismatch {p}")
        if rec.get("artifact_kind") == "truth_reveal" and reveal_seq is None:
            reveal_seq = rec.get("seq")
        if rec.get("artifact_kind") == "prereg" and prereg_seq is None:
            prereg_seq = rec.get("seq")
        if rec.get("artifact_kind") == "score_script" and score_script_seq is None:
            score_script_seq = rec.get("seq")
        if rec.get("artifact_kind") == "prediction" and isinstance(rec.get("seq"), int):
            last_prediction_seq = rec["seq"]
    if seen_seq != sorted(seen_seq) or len(set(seen_seq)) != len(seen_seq):
        errors.append("commitment log seq values must be strictly increasing unique ints")
    if reveal_seq is not None and last_prediction_seq is not None:
        if last_prediction_seq >= reveal_seq:
            errors.append("prediction committed at/after truth reveal")
    if prereg_seq is not None and last_prediction_seq is not None:
        if prereg_seq >= last_prediction_seq:
            errors.append("prereg committed at/after prediction")
    if score_script_seq is not None and reveal_seq is not None:
        if score_script_seq >= reveal_seq:
            errors.append("score script committed at/after truth reveal")
    return errors


def validate_manifest_data(
    data: Any, manifest_path: Optional[Path] = None, repo_root: Path = ROOT
) -> List[str]:
    errors: List[str] = []
    if not isinstance(data, dict):
        return ["manifest must be a JSON object"]
    required = (
        "schema",
        "lane",
        "status",
        "governing_docs",
        "artifacts",
        "commands",
        "claims",
        "prereg",
        "evidence_record",
        "dispositions",
        "no_staged_files",
        "physical_lifts",
    )
    for k in required:
        if k not in data:
            errors.append(f"manifest missing {k!r}")
    if data.get("no_staged_files") is not True:
        errors.append("manifest.no_staged_files must be true")
    if data.get("physical_lifts") not in (False, None):
        if data.get("physical_lifts") is True and not _nonempty(
            data.get("physical_lift_axioms")
        ):
            errors.append("physical_lifts true requires explicit physical_lift_axioms")
    cmds = data.get("commands")
    if not isinstance(cmds, list) or not cmds:
        errors.append("manifest.commands must be a nonempty list")
    else:
        for i, c in enumerate(cmds):
            if not isinstance(c, dict):
                errors.append(f"commands[{i}] not object")
                continue
            for k in ("command", "result", "summary"):
                if not _nonempty(c.get(k)):
                    errors.append(f"commands[{i}] missing {k!r}")
            if c.get("result") not in ("passed", "failed", "not-run"):
                errors.append(f"commands[{i}] invalid result {c.get('result')!r}")
    arts = data.get("artifacts")
    if not isinstance(arts, list) or not arts:
        errors.append("manifest.artifacts must be nonempty list")
        return errors
    lane_dir = manifest_path.parent if manifest_path is not None else None
    listed: Set[str] = set()
    for i, a in enumerate(arts):
        if not isinstance(a, dict):
            errors.append(f"artifacts[{i}] not object")
            continue
        p = a.get("path")
        if not _nonempty(p):
            errors.append(f"artifacts[{i}] missing path")
            continue
        if p in listed:
            errors.append(f"duplicate artifact path {p}")
        listed.add(p)
        if ".pytest_cache" in p or "__pycache__" in p:
            errors.append(f"cache artifact not allowed in manifest: {p}")
        sha = a.get("sha256")
        if not isinstance(sha, str) or not HEX64.match(sha):
            errors.append(f"artifact {p}: malformed sha256")
        b = a.get("bytes")
        if not isinstance(b, int) or b < 0:
            errors.append(f"artifact {p}: bytes must be nonnegative int")
        if manifest_path is not None:
            # skip self if somehow listed
            self_cands = [repo_root / p]
            if lane_dir is not None:
                self_cands.append(lane_dir / p)
            try:
                if any(x.resolve() == manifest_path.resolve() for x in self_cands):
                    errors.append("manifest must exclude its own hash")
                    continue
            except (OSError, ValueError):
                pass
            cands = []
            if lane_dir is not None:
                cands.append(lane_dir / p)
            cands.append(repo_root / p)
            fp = next((x for x in cands if x.exists()), None)
            if fp is None:
                errors.append(f"artifact missing on disk: {p}")
                continue
            raw = fp.read_bytes()
            if sha and sha256_bytes(raw) != sha:
                errors.append(f"artifact sha mismatch: {p}")
            if isinstance(b, int) and len(raw) != b:
                errors.append(f"artifact byte mismatch: {p} ({len(raw)} != {b})")
    # references
    if manifest_path is not None:
        for refk in ("claims", "prereg", "evidence_record", "dispositions"):
            ref = data.get(refk)
            if isinstance(ref, str):
                cands = []
                if lane_dir is not None:
                    cands.append(lane_dir / ref)
                cands.append(repo_root / ref)
                if not any(x.exists() for x in cands):
                    errors.append(f"manifest {refk} path missing: {ref}")
        prereg_ref = data.get("prereg")
        if isinstance(prereg_ref, dict) and _nonempty(prereg_ref.get("file")):
            pf = prereg_ref["file"]
            cands = []
            if lane_dir is not None:
                cands.append(lane_dir / pf)
            cands.append(repo_root / pf)
            fp = next((x for x in cands if x.exists()), None)
            if fp is None:
                errors.append(f"manifest prereg file missing: {pf}")
            elif prereg_ref.get("sha256") and sha256_bytes(fp.read_bytes()) != prereg_ref["sha256"]:
                errors.append("manifest prereg sha256 mismatch")
    if data.get("schema") and data["schema"] != SCHEMA_MANIFEST:
        # warning-level only
        pass
    return errors


# ---------------------------------------------------------------------------
# Lane directory validation
# ---------------------------------------------------------------------------


def validate_lane_dir(
    lane_dir: Path, repo_root: Path = ROOT, *, require_all: bool = True
) -> Dict[str, Any]:
    lane_dir = Path(lane_dir).resolve()
    errors: List[str] = []
    warnings: List[str] = []
    checked: List[str] = []
    if not lane_dir.is_dir():
        return {"ok": False, "errors": [f"lane dir not found: {lane_dir}"], "warnings": [], "checked": []}

    def load_json(rel: str) -> Any:
        p = lane_dir / rel
        checked.append(rel)
        if not p.exists():
            errors.append(f"missing required artifact {rel}")
            return None
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{rel}: invalid JSON ({exc})")
            return None

    prereg = load_json("prereg.json")
    if prereg is not None:
        for e in validate_prereg_data(prereg):
            (warnings if e.startswith("WARNING:") else errors).append(e)
    claims_path = lane_dir / "claims.tsv"
    checked.append("claims.tsv")
    if not claims_path.exists():
        errors.append("missing required artifact claims.tsv")
    else:
        for e in validate_claims_text(claims_path.read_text(encoding="utf-8")):
            errors.append(e)
    for md in ("evidence_record.md", "dispositions.md"):
        checked.append(md)
        p = lane_dir / md
        if not p.exists():
            errors.append(f"missing required artifact {md}")
        elif p.stat().st_size == 0:
            errors.append(f"{md} is empty")
    controls = load_json("controls.json")
    if controls is not None:
        errors.extend(validate_controls_data(controls))
    roles = load_json("roles.json")
    if roles is not None:
        errors.extend(validate_roles_data(roles))
    benchmarks = load_json("benchmarks.json")
    if benchmarks is not None:
        errors.extend(validate_benchmarks_data(benchmarks))
    manifest_path = lane_dir / "manifest.json"
    checked.append("manifest.json")
    if not manifest_path.exists():
        errors.append("missing required artifact manifest.json")
    else:
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            errors.extend(
                validate_manifest_data(manifest, manifest_path=manifest_path, repo_root=repo_root)
            )
        except json.JSONDecodeError as exc:
            errors.append(f"manifest.json: invalid JSON ({exc})")
    vis_path = lane_dir / "visualizations" / "metadata.json"
    if vis_path.exists():
        checked.append("visualizations/metadata.json")
        try:
            vis = json.loads(vis_path.read_text(encoding="utf-8"))
            errors.extend(
                validate_visualizations_data(vis, lane_dir=lane_dir, repo_root=repo_root)
            )
        except json.JSONDecodeError as exc:
            errors.append(f"visualizations/metadata.json invalid JSON ({exc})")
    traj_path = lane_dir / "trajectories" / "index.json"
    if traj_path.exists():
        checked.append("trajectories/index.json")
        try:
            traj = json.loads(traj_path.read_text(encoding="utf-8"))
            errors.extend(validate_trajectories_data(traj))
        except json.JSONDecodeError as exc:
            errors.append(f"trajectories/index.json invalid JSON ({exc})")
    commit_path = lane_dir / "commitments.jsonl"
    if commit_path.exists():
        checked.append("commitments.jsonl")
        errors.extend(validate_commitment_log(commit_path, lane_dir=lane_dir))
    if require_all:
        if not vis_path.exists():
            warnings.append(
                "no visualizations/metadata.json: declare trajectory/visualization "
                "not_applicable in prereg/manifest if no morphodynamic figures"
            )
        if not traj_path.exists():
            warnings.append(
                "no trajectories/index.json: retain representative raw trajectories "
                "or declare not_applicable"
            )
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "checked": checked,
    }


# ---------------------------------------------------------------------------
# Selftest
# ---------------------------------------------------------------------------


def _selftest_check(cond: bool, name: str, checks: List[Dict[str, Any]], detail: str = "") -> None:
    checks.append({"name": name, "passed": bool(cond), "detail": detail})


def selftest() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    # exact arithmetic
    _selftest_check(parse_exact("6/8") == Fraction(3, 4), "parse/reduce exact rational", checks)
    try:
        parse_exact("0.25")
        _selftest_check(False, "reject decimal string", checks)
    except ProtocolError:
        _selftest_check(True, "reject decimal string", checks)
    _selftest_check(
        check_no_float({"a": 1, "b": [0.5]}) == ["$.b[0]"], "detect native float", checks
    )

    # SB0 vacuity
    sb0 = make_sb0_lts()
    words_res = uniform_word_endpoint_distribution(sb0, "0", 2)
    _selftest_check(
        words_res["legal_word_count"] == 1 and words_res["endpoint_counts"] == {"2": 1},
        "SB0 only ab legal length 2",
        checks,
    )
    tc = trace_classes(sb0, "0", 2)
    _selftest_check(
        tc["legal_word_count"] == 1 and tc["trace_class_count"] == 1,
        "SB0 trace count length 2",
        checks,
    )
    rep = naive_global_commutation_report(sb0, "0")
    _selftest_check(
        ["a", "b"] in rep["vacuous_pairs"] and rep["unsound_if_vacuous_treated_independent"],
        "SB0 naive global relation vacuity flagged",
        checks,
    )
    _selftest_check(
        not local_two_step_independent(sb0, "0", "a", "b"),
        "SB0 a,b not locally independent",
        checks,
    )

    # sound local independence on two commuting writes
    ind = make_independent_two_site_lts()
    ind_tc = trace_classes(ind, "00", 2)
    _selftest_check(
        ind_tc["legal_word_count"] == 2
        and ind_tc["trace_class_count"] == 1
        and ind_tc["class_sizes_desc"] == [2],
        "two commuting writes collapse to one trace class",
        checks,
        str(ind_tc),
    )
    _selftest_check(
        local_two_step_independent(ind, "00", "a", "b")
        and local_two_step_independent(ind, "00", "b", "a"),
        "two commuting writes locally independent",
        checks,
    )

    # SB4 H1 absorption exact values
    sb4_ref = SHARED_BENCHMARKS["SB4_h1_two_role_turnover"]["reference"]
    for n in (2, 3, 4):
        lts = make_sb4_h1_lts(n, nucleate=False)
        zeros = {"0" * n}
        stats = absorption_statistics(lts, lts.initial, zeros, max_horizon=6)
        ok = (
            stats["absorption_probability"] == "1"
            and stats["expected_hitting_time"] == sb4_ref[f"n={n}_expected_extinction_time_events"]
            and stats["survival_probability_0_to_H"] == sb4_ref[f"n={n}_survival_H0_to_H6"]
            and stats["n_reachable"] == {2: 4, 3: 25, 4: 79}[n]
        )
        _selftest_check(ok, f"SB4 H1 n={n} absorption/expected/survival", checks, str(stats))

    # SB4 H1 structural guardedness / repair checks (n=3)
    h1_3 = make_sb4_h1_lts(3, nucleate=False)
    all_zero = "000"
    two_role_targets = {
        s for s in h1_3.state_keys if "A" in s and "B" in s
    }
    reach_zero = reachable_states(h1_3, all_zero)
    _selftest_check(
        reach_zero == {all_zero}
        and all("A" not in s and "B" not in s for s in reach_zero),
        "SB4 guarded all-zero reaches no role",
        checks,
    )
    damaged_after_decay = h1_3.succ("AB0", "decay_0")
    assert damaged_after_decay is not None
    repair = bfs_shortest_path(h1_3, damaged_after_decay, two_role_targets)
    _selftest_check(
        repair["reachable"] and repair["min_events"] == 1,
        "SB4 both-roles-plus-vacancy single decay restores in 1 event",
        checks,
        str(repair),
    )
    _selftest_check(
        set(h1_3.enabled("AAA")) == {"decay_0", "decay_1", "decay_2"},
        "SB4 monochromatic full state has only decays, no guarded production",
        checks,
        str(h1_3.enabled("AAA")),
    )

    # SB5 exact TC terms
    l_shape = {(0, 0): Fraction(1, 3), (1, 0): Fraction(1, 3), (0, 1): Fraction(1, 3)}
    product = {
        (0, 0): Fraction(1, 3),
        (0, 1): Fraction(1, 3),
        (1, 0): Fraction(1, 6),
        (1, 1): Fraction(1, 6),
    }
    non_product = {
        (0, 0): Fraction(2, 5),
        (0, 1): Fraction(1, 10),
        (1, 0): Fraction(1, 10),
        (1, 1): Fraction(2, 5),
    }
    parity = {(0, 0): Fraction(1, 2), (1, 1): Fraction(1, 2)}
    tests = [
        ("L-shape TC", total_correlation_log2_terms(l_shape), {3: Fraction(1), 2: Fraction(-4, 3)}),
        ("product TC=0", total_correlation_log2_terms(product), {}),
        ("non-product TC", total_correlation_log2_terms(non_product), {2: Fraction(13, 5), 5: Fraction(-1)}),
        ("parity TC", total_correlation_log2_terms(parity), {2: Fraction(1)}),
    ]
    for name, got, want in tests:
        _selftest_check(got == want, f"SB5 {name}", checks, f"got {got}")
    # L-shape entropy decomposition
    h_joint = entropy_log2_terms(list(l_shape.values()))
    _selftest_check(h_joint == {3: Fraction(1)}, "SB5 L-shape H_joint=log2 3", checks)
    # L-shape gap sign certificate 3^6 < 2^10
    _selftest_check(3**6 == 729 < 1024 == 2**10, "SB5 L-shape gap integer certificate", checks)

    # schema validators: minimal valid prereg
    minimal_prereg = {
        "schema": SCHEMA_PREREG,
        "lane": "X_test",
        "status": "draft",
        "written_before_run": True,
        "date_utc": "2026-01-01",
        "question": "q",
        "orientation": {
            "conceptual_question": "c",
            "alternatives_assumptions": "a",
            "advance_boundary_failure": "b",
            "avoiding_count_progress": "n",
            "unresolved_redirection": "u",
        },
        "levels_addressed": ["legally reachable"],
        "world_class": "w",
        "process_measure": "event count only; no global clock",
        "global_clock_assumed": False,
        "global_measure_assumed": False,
        "operational_measures": [
            {
                "name": "m",
                "interface": "i",
                "estimator": "e",
                "horizon": "h",
            }
        ],
        "decision_rule": "exact match",
        "controls": {"static_persistence": "run"},
        "negative_examples": ["a", "b", "c", "d"],
        "symmetry_accounting": "none",
        "supplied_vs_generated_connectivity": "supplied labelled",
        "finite_vs_asymptotic_scope": "finite exact only",
        "exact_arithmetic_policy": "Fraction exact; no load-bearing floats",
        "roles": {"planned": "single worker unblinded"},
        "trajectory_visualization_plan": "none",
        "shared_benchmarks": ["SB0_enabling_vacuity"],
        "amendment_policy": "append-only",
    }
    _selftest_check(
        validate_prereg_data(minimal_prereg) == [],
        "minimal prereg schema accepted",
        checks,
        str(validate_prereg_data(minimal_prereg)),
    )
    bad_prereg = dict(minimal_prereg)
    bad_prereg["global_clock_assumed"] = True
    _selftest_check(
        any("specialization_justification" in e for e in validate_prereg_data(bad_prereg)),
        "global clock requires justification",
        checks,
    )

    claims_ok = (
        "id\tstatus\tclaim\tevidence\tprovenance\tscope\tcaveats\towner\tstage\n"
        "C1\tempirical\tx\tdata/r.json\tlane run\tfinite: exact n=3\tfinite only\tw\tround2\n"
    )
    _selftest_check(validate_claims_text(claims_ok) == [], "claims tsv accepted", checks,
                    str(validate_claims_text(claims_ok)))
    claims_bad = claims_ok.replace("finite: exact n=3", "asymptotic: extrapolated")
    _selftest_check(
        any("empirical claim must have finite scope" in e for e in validate_claims_text(claims_bad)),
        "empirical/asymptotic mismatch rejected",
        checks,
    )

    controls_ok = {
        "schema": SCHEMA_CONTROLS,
        "lane": "E_scheduler",
        "entries": [
            {
                "class": c,
                "status": "run",
                "evidence": "data/x.json",
                "outcome": "recorded",
            }
            for c in list(COMMON_CONTROL_CLASSES) + list(LANE_REQUIRED_CONTROLS["E"])
        ],
    }
    _selftest_check(validate_controls_data(controls_ok) == [], "controls schema accepted", checks,
                    str(validate_controls_data(controls_ok)))
    controls_bad = {"schema": SCHEMA_CONTROLS, "lane": "E_scheduler", "entries": []}
    _selftest_check(bool(validate_controls_data(controls_bad)), "empty controls rejected", checks)

    roles_ok = {
        "schema": SCHEMA_ROLES,
        "lane": "E_scheduler",
        "separation_level": "full_three_role_blinded",
        "generator": "g",
        "observer_measurement": "m",
        "evaluator": "e",
        "blinded": True,
        "prediction_commitment_before_reveal": True,
        "discovery_claims": True,
        "shared_rng": False,
        "leakage_checks": [{"check": "prediction_before_reveal", "result": "pass"}],
    }
    _selftest_check(validate_roles_data(roles_ok) == [], "roles schema accepted", checks,
                    str(validate_roles_data(roles_ok)))
    roles_bad = dict(roles_ok, separation_level="single_worker_unblinded")
    _selftest_check(bool(validate_roles_data(roles_bad)), "discovery without blinding rejected", checks)

    bench_ok = {
        "schema": SCHEMA_BENCHMARKS,
        "lane": "E_scheduler",
        "entries": [
            {"benchmark_id": b, "status": "not_applicable", "notes": "not in scope"}
            for b in LANE_BENCHMARK_SUBSETS["E"]
        ],
    }
    _selftest_check(validate_benchmarks_data(bench_ok) == [], "benchmarks schema accepted", checks,
                    str(validate_benchmarks_data(bench_ok)))
    bench_bad = {
        "schema": SCHEMA_BENCHMARKS,
        "lane": "E_scheduler",
        "entries": [
            {"benchmark_id": "SB0_enabling_vacuity", "status": "reproduced", "exact_results": {"x": 0.5}},
            {"benchmark_id": "SB1_stage1_path6_cycle6", "status": "not_applicable", "notes": "n"},
            {"benchmark_id": "SB4_h1_two_role_turnover", "status": "not_applicable", "notes": "n"},
        ],
    }
    _selftest_check(
        any("native float" in e for e in validate_benchmarks_data(bench_bad)),
        "native float in benchmark exact_results rejected",
        checks,
    )

    failed = [c for c in checks if not c["passed"]]
    return {
        "status": "PASS" if not failed else "FAIL",
        "n_checks": len(checks),
        "n_failed": len(failed),
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("selftest", help="run in-memory exact/schema selftest")
    p_val = sub.add_parser("validate", help="validate a Round-2 lane directory")
    p_val.add_argument("lane_dir")
    p_val.add_argument("--json", action="store_true")
    p_man = sub.add_parser("validate-manifest", help="validate a manifest file")
    p_man.add_argument("manifest")
    sub.add_parser("benchmarks", help="print canonical shared benchmark registry")
    p_dig = sub.add_parser("digest", help="print canonical JSON digest of a JSON file")
    p_dig.add_argument("path")
    args = parser.parse_args(argv)

    if args.cmd == "selftest":
        res = selftest()
        print(json.dumps(res, indent=2, sort_keys=True))
        return 0 if res["status"] == "PASS" else 1
    if args.cmd == "validate":
        res = validate_lane_dir(Path(args.lane_dir))
        print(json.dumps(res, indent=2, sort_keys=True))
        return 0 if res["ok"] else 1
    if args.cmd == "validate-manifest":
        mp = Path(args.manifest).resolve()
        try:
            data = json.loads(mp.read_text(encoding="utf-8"))
            errs = validate_manifest_data(data, manifest_path=mp, repo_root=ROOT)
        except json.JSONDecodeError as exc:
            data = None
            errs = [f"invalid JSON: {exc}"]
        print(json.dumps({"ok": not errs, "errors": errs}, indent=2, sort_keys=True))
        return 0 if not errs else 1
    if args.cmd == "benchmarks":
        print(json.dumps(SHARED_BENCHMARKS, indent=2, sort_keys=True))
        return 0
    if args.cmd == "digest":
        p = Path(args.path)
        data = json.loads(p.read_text(encoding="utf-8"))
        print(json.dumps({"path": str(p), "canonical_digest": canonical_digest(data)}, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
