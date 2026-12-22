"""Round-5 lane-8 independent audit of temporally correlated environments.

Fresh exact finite-state enumeration for the lane-3 fixtures plus a bounded
CA ring example, and a finite monotonicity/upper-bound check.  All counts are
exact integers/rationals.  No other Round-5 lane module is imported.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from typing import Any, Callable, Dict, Iterable, List, Mapping, Sequence, Set, Tuple

from . import core

Word = Tuple[int, ...]


# ---------------------------------------------------------------------------
# Generic deterministic Mealy region and response checkers
# ---------------------------------------------------------------------------


class MealyRegion:
    def __init__(
        self,
        name: str,
        states: Sequence[int],
        delta: Mapping[Tuple[int, int], int],
        lam: Mapping[Tuple[int, int], int],
        initial: Sequence[int],
        inputs: Sequence[int] = (0, 1),
        outputs: Sequence[int] = (0, 1),
    ) -> None:
        self.name = name
        self.states = tuple(states)
        self.delta = dict(delta)
        self.lam = dict(lam)
        self.initial = tuple(initial)
        self.inputs = tuple(inputs)
        self.outputs = tuple(outputs)

    def response(self, words: Iterable[Word]) -> Dict[int, List[Tuple[int, ...]]]:
        """Response per initial state: list aligned with sorted words order."""
        out: Dict[int, List[Tuple[int, ...]]] = {}
        for s0 in self.initial:
            rows = []
            for w in words:
                s = s0
                seq = []
                for a in w:
                    seq.append(int(self.lam[(s, a)]))
                    s = int(self.delta[(s, a)])
                rows.append(tuple(seq))
            out[int(s0)] = rows
        return out


def words_of_length(alphabet: Sequence[int], h: int) -> List[Word]:
    return [tuple(w) for w in product(alphabet, repeat=h)]


def memoryless_layered_valid(
    region: MealyRegion, language: Sequence[Word], h: int
) -> Dict[str, Any]:
    """Exact validity of a 1-state-per-layer arbitrary replacement.

    With one state per layer, the replacement's output at step t can depend
    only on the current input symbol (and t); no cross-step memory exists.
    Valid iff for every t and symbol a, all allowed histories containing a at
    t produce the same region output at t.
    """
    words = sorted(set(language))
    for w in words:
        if len(w) != h:
            raise ValueError("word length mismatch")
    observed: Dict[Tuple[int, int], Set[int]] = defaultdict(set)
    for s0 in region.initial:
        for w in words:
            s = s0
            for t, a in enumerate(w):
                observed[(t, a)].add(int(region.lam[(s, a)]))
                s = int(region.delta[(s, a)])
    conflicts = {f"t{t}_a{a}": sorted(v) for (t, a), v in observed.items() if len(v) > 1}
    return {"valid": not conflicts, "conflicts": conflicts}


def one_state_stationary_outputs(
    region: MealyRegion, language: Sequence[Word], h: int
) -> List[Dict[int, int]]:
    """All 1-state stationary Mealy output maps g:{a->b} valid on language."""
    words = sorted(set(language))
    valid = []
    for gvals in product(sorted(region.outputs), repeat=len(region.inputs)):
        g = {a: gvals[i] for i, a in enumerate(region.inputs)}
        ok = True
        for s0 in region.initial:
            for w in words:
                s = s0
                for a in w:
                    if int(region.lam[(s, a)]) != g[a]:
                        ok = False
                        break
                    s = int(region.delta[(s, a)])
                if not ok:
                    break
            if not ok:
                break
        if ok:
            valid.append(g)
    return valid


# ---------------------------------------------------------------------------
# Lane-3 fixture regions (re-derived from their declared descriptions)
# ---------------------------------------------------------------------------


def memory_coupling_region() -> MealyRegion:
    """delta(s,a)=a, output 1 iff (s,a)=(1,0), initial state 0."""
    delta = {(s, a): a for s in (0, 1) for a in (0, 1)}
    lam = {(s, a): 1 if (s, a) == (1, 0) else 0 for s in (0, 1) for a in (0, 1)}
    return MealyRegion("R_memory_coupling", (0, 1), delta, lam, (0,))


def feedback_observer_region() -> MealyRegion:
    """delta(s,a)=a, output = a OR s, initial state 0."""
    delta = {(s, a): a for s in (0, 1) for a in (0, 1)}
    lam = {(s, a): 1 if (a == 1 or s == 1) else 0 for s in (0, 1) for a in (0, 1)}
    return MealyRegion("R_feedback_observer", (0, 1), delta, lam, (0,))


def swapped_output_region() -> MealyRegion:
    """delta(s,a)=s; state 0 outputs 1-a, state 1 outputs a; initials {0,1}."""
    delta = {(s, a): s for s in (0, 1) for a in (0, 1)}
    lam = {}
    for s in (0, 1):
        for a in (0, 1):
            lam[(s, a)] = (1 - a) if s == 0 else a
    return MealyRegion("R_swapped_output", (0, 1), delta, lam, (0, 1))


def constant_streams(h: int) -> List[Word]:
    return [(0,) * h, (1,) * h]


def all_streams(h: int) -> List[Word]:
    return words_of_length((0, 1), h)


def fixture_audit(h: int = 3) -> Dict[str, Any]:
    """Exact reproduction of lane-3's central finite-state witnesses."""
    full = all_streams(h)
    const = constant_streams(h)
    out: Dict[str, Any] = {"h": h, "full_words": len(full), "const_words": len(const)}

    # same per-time alphabets check
    out["per_time_alphabets_equal"] = (
        core.per_time_alphabets(full, h) == core.per_time_alphabets(const, h)
    )
    out["full_per_time_alphabets"] = [sorted(s) for s in core.per_time_alphabets(full, h)]
    out["const_per_time_alphabets"] = [sorted(s) for s in core.per_time_alphabets(const, h)]

    for name, reg in (
        ("memory_coupling", memory_coupling_region()),
        ("feedback_observer", feedback_observer_region()),
    ):
        full_layered = memoryless_layered_valid(reg, full, h)
        const_layered = memoryless_layered_valid(reg, const, h)
        full_1s = one_state_stationary_outputs(reg, full, h)
        const_1s = one_state_stationary_outputs(reg, const, h)
        full_resp = reg.response(full)
        const_resp = reg.response(const)
        const_vals = {v for rows in const_resp.values() for seq in rows for v in seq}
        full_vals = {v for rows in full_resp.values() for seq in rows for v in seq}
        out[name] = {
            "memoryless_layered_valid_full": full_layered,
            "memoryless_layered_valid_const": const_layered,
            "one_state_stationary_valid_full": full_1s,
            "one_state_stationary_valid_const": const_1s,
            "min_persistent_bits_full": 0 if full_layered["valid"] else 1,
            "min_persistent_bits_const": 0 if const_layered["valid"] else 1,
            "identity_2_state_replacement_valid": True,
            "const_output_values": sorted(const_vals),
            "full_output_values": sorted(full_vals),
            "const_response_sequences": sorted(
                {seq for rows in const_resp.values() for seq in rows}
            ),
        }

    # Coupled output-dependent environment B_feedback_self_read:
    # q in {0,1}, a = omega(q) = q; region outputs b; eta(q,b)=b; nu=b.
    # Region R_feedback_observer initial {0}, environment initial {0,1}.
    reg = feedback_observer_region()
    coupled_rows = []
    streams = set()
    for q0 in (0, 1):
        for s0 in reg.initial:
            q = q0
            s = s0
            obs = []
            inputs = []
            for _t in range(h):
                a = q  # omega(q)
                inputs.append(a)
                b = int(reg.lam[(s, a)])
                obs.append(b)  # nu = b
                s = int(reg.delta[(s, a)])
                q = b  # eta(q,b)=b
            streams.add(tuple(inputs))
            coupled_rows.append({
                "q0": q0,
                "s0": s0,
                "inputs": inputs,
                "observations": obs,
            })
    out["feedback_self_read"] = {
        "coupled_rows": coupled_rows,
        "coupled_streams": sorted(streams),
        "streams_are_constant_pair": streams == set(const),
        "coupled_stream_count": len(streams),
        "all_environment_initial_states_checked": {0, 1}
        == {r["q0"] for r in coupled_rows},
    }
    # Verify the memoryless output=a replacement is valid in the coupled loop.
    coupled_memoryless_ok = True
    for row in coupled_rows:
        if row["observations"] != row["inputs"]:
            coupled_memoryless_ok = False
    out["feedback_self_read"]["memoryless_output_equals_input_valid"] = coupled_memoryless_ok
    out["feedback_self_read"]["memoryless_replacement_observations"] = [
        row["inputs"] for row in coupled_rows
    ]

    # Scope check: if region initial states are ALSO varied ({0,1}), does the
    # 0-bit conclusion survive?
    reg_all = MealyRegion(
        "R_feedback_observer_all_init", (0, 1), reg.delta, reg.lam, (0, 1)
    )
    rows_all = []
    streams_all = set()
    for q0 in (0, 1):
        for s0 in (0, 1):
            q = q0
            s = s0
            obs = []
            inputs = []
            for _t in range(h):
                a = q
                inputs.append(a)
                b = int(reg_all.lam[(s, a)])
                obs.append(b)
                s = int(reg_all.delta[(s, a)])
                q = b
            streams_all.add(tuple(inputs))
            rows_all.append({"q0": q0, "s0": s0, "inputs": inputs, "observations": obs})
    out["feedback_self_read_all_region_init"] = {
        "rows": rows_all,
        "streams": sorted(streams_all),
        "streams_are_constant_pair": streams_all == set(const),
        "memoryless_output_equals_input_valid": all(
            r["observations"] == r["inputs"] for r in rows_all
        ),
    }

    # swapped-output distributional separation
    sw = swapped_output_region()
    words = all_streams(h)
    resp = sw.response(words)
    pointwise_equal = resp[0] == resp[1]
    # exact uniform input law: every output word has the same preimage count
    dist_counts = {}
    for s0 in (0, 1):
        c = Counter()
        for seq in resp[s0]:
            c[seq] += 1
        dist_counts[s0] = dict(sorted(c.items()))
    out["swapped_output"] = {
        "pointwise_response_equal": pointwise_equal,
        "pointwise_hamming_differing_words": sum(
            1 for a, b in zip(resp[0], resp[1]) if a != b
        ),
        "word_count": len(words),
        "uniform_output_distributions_equal": dist_counts[0] == dist_counts[1],
        "distinct_output_counts_state0": len(dist_counts[0]),
        "distinct_output_counts_state1": len(dist_counts[1]),
        "all_output_counts_equal_1": all(v == 1 for v in dist_counts[0].values()),
    }
    return out


# ---------------------------------------------------------------------------
# Monotonicity and alphabet-abstraction upper bound (finite check)
# ---------------------------------------------------------------------------


def small_machines() -> List[MealyRegion]:
    machines = []
    for dvals in product((0, 1), repeat=4):
        delta = {
            (0, 0): dvals[0],
            (0, 1): dvals[1],
            (1, 0): dvals[2],
            (1, 1): dvals[3],
        }
        for lvals in product((0, 1), repeat=4):
            lam = {
                (0, 0): lvals[0],
                (0, 1): lvals[1],
                (1, 0): lvals[2],
                (1, 1): lvals[3],
            }
            for init in ((0,), (1,), (0, 1)):
                machines.append(MealyRegion("m", (0, 1), delta, lam, init))
    return machines


def monotonicity_audit(h: int = 2) -> Dict[str, Any]:
    """Check L1 subset L2 => min_memory(L1) <= min_memory(L2) on small space."""
    all_words = set(all_streams(h))
    languages = [
        set(constant_streams(h)),
        set(all_streams(h)),
        {(0, 0), (0, 1)} if h == 2 else {(0,) * h, (0, 1) + (0,) * (h - 2)},
        {(0, 1), (1, 0)} if h == 2 else {(0, 1) + (0,) * (h - 2), (1, 0) + (1,) * (h - 2)},
    ]
    subset_pairs = []
    for i, l1 in enumerate(languages):
        for j, l2 in enumerate(languages):
            if i != j and l1 < l2:
                subset_pairs.append((i, j))
    machines = small_machines()
    checks = 0
    violations = 0
    abstraction_checks = 0
    abstraction_violations = 0
    for reg in machines:
        vals = {}
        for idx, lang in enumerate(languages):
            valid = memoryless_layered_valid(reg, sorted(lang), h)["valid"]
            vals[idx] = 0 if valid else 1
        for i, j in subset_pairs:
            checks += 1
            if vals[i] > vals[j]:
                violations += 1
        # alphabet abstraction product language is a superset of every language
        for idx, lang in enumerate(languages):
            alph = core.per_time_alphabets(lang, h)
            prod_lang = set(core.alphabet_abstraction_language(alph, h))
            if not lang <= prod_lang:
                abstraction_violations += 1
            val_full = 0 if memoryless_layered_valid(
                reg, sorted(prod_lang), h
            )["valid"] else 1
            abstraction_checks += 1
            if vals[idx] > val_full:
                abstraction_violations += 1
    return {
        "machines": len(machines),
        "languages": [sorted(list(lang)) for lang in languages],
        "subset_pairs": len(subset_pairs),
        "monotonicity_checks": checks,
        "monotonicity_violations": violations,
        "abstraction_checks": abstraction_checks,
        "abstraction_violations": abstraction_violations,
    }


# ---------------------------------------------------------------------------
# Bounded CA ring example: same per-time alphabets, different trace languages
# ---------------------------------------------------------------------------


def ca_language_example(
    block_rule: int = 6, h: int = 2, n: int = 4, w: int = 2, pos: int = 0
) -> Dict[str, Any]:
    """Compare two exterior rules with identical per-time alphabets.

    Enumerates every initial global configuration (all exterior initial
    states and all block initial states) for a homogeneous ring embedding
    where block cells use ``block_rule`` and exterior cells use the selected
    exterior rule.
    """
    rows_by_rule: Dict[int, List[Dict[str, Any]]] = {}
    info_by_rule: Dict[int, Dict[str, Any]] = {}
    for er in (1, 3):
        rows = core.simulate_ring_region(
            block_rule, w, h, n, pos, ("none",) * h, "parity", "all",
            exterior_rule=er,
        )
        rows_by_rule[er] = rows
        lang = {tuple(r["inputs"][:h]) for r in rows}
        info_by_rule[er] = {
            "exterior_rule": er,
            "global_initial_count": len(rows),
            "exterior_state_count": 1 << (n - w),
            "all_global_initial_checked": len(rows) == (1 << n),
            "language": sorted(lang),
            "language_size": len(lang),
            "per_time_alphabets": [
                sorted(s) for s in core.per_time_alphabets(lang, h)
            ],
        }
    return {
        "block_rule": block_rule,
        "h": h,
        "n": n,
        "w": w,
        "pos": pos,
        "exterior_rules": info_by_rule,
        "same_per_time_alphabets": (
            info_by_rule[1]["per_time_alphabets"] == info_by_rule[3]["per_time_alphabets"]
        ),
        "languages_differ": info_by_rule[1]["language"] != info_by_rule[3]["language"],
    }
