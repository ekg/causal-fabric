"""Fresh partial-observation / don't-care semantics and exact solvers.

Two observation semantics are kept separate:

* **Time-indexed output schedule** (Round-6 style): finite deterministic Mealy
  source with maps ``mu_t: B -> O_t + {DC}`` for t < T.  ``DC`` is a free
  wildcard at that step; a non-DC symbol must equal the source's observed
  symbol.
* **Static event observation map** (Round-7 interface style): ``pi_O(e)``
  labels or deletes (``HIDDEN``) each raw event; observed traces are
  projections of raw event words.

The fresh solvers below are independent of the Round-4/6 code.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
from typing import Any, Hashable, Mapping, Sequence

from .core import HIDDEN, ceil_log2

DC = "*DC*"


@dataclass(frozen=True)
class PartialSpec:
    name: str
    states: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Hashable]
    output: Mapping[tuple[Hashable, Hashable], Any]
    initial: tuple[Hashable, ...]


def validate_spec(spec: PartialSpec) -> None:
    ss = set(spec.states)
    if not ss or not spec.initial or not set(spec.initial) <= ss:
        raise ValueError(f"{spec.name}: bad states/initial")
    for s in spec.states:
        for a in spec.inputs:
            if (s, a) not in spec.transition or (s, a) not in spec.output:
                raise ValueError(f"{spec.name}: incomplete at {(s, a)!r}")
            ov = spec.output[(s, a)]
            if ov is not DC and ov is not None and not isinstance(ov, Hashable):
                raise ValueError(f"{spec.name}: unhashable output")
            tv = spec.transition[(s, a)]
            if tv is not DC and tv not in ss:
                raise ValueError(f"{spec.name}: bad transition target {tv!r}")


def compatibility(spec: PartialSpec) -> dict[tuple[Hashable, Hashable], bool]:
    """Greatest fixed point of Paull-Unger pairwise compatibility."""
    validate_spec(spec)
    states = spec.states
    pairs = {(s, t) for s in states for t in states}
    changed = True
    while changed:
        changed = False
        for s, t in list(pairs):
            for a in spec.inputs:
                os = spec.output[(s, a)]
                ot = spec.output[(t, a)]
                if os is not DC and ot is not DC and os != ot:
                    pairs.discard((s, t))
                    changed = True
                    break
                ns = spec.transition[(s, a)]
                nt = spec.transition[(t, a)]
                # A free successor (DC) imposes no successor constraint.
                if ns is DC or nt is DC:
                    continue
                if (ns, nt) not in pairs:
                    pairs.discard((s, t))
                    changed = True
                    break
    return {(s, t): (s, t) in pairs for s in states for t in states}


def set_partitions(items: Sequence[Any]):
    items = list(items)
    if not items:
        yield []
        return
    first = items[0]
    for rest in set_partitions(items[1:]):
        for i in range(len(rest)):
            yield rest[:i] + [[first] + rest[i]] + rest[i + 1 :]
        yield [[first]] + rest


def compatible_subsets(spec: PartialSpec) -> list[frozenset[Hashable]]:
    comp = compatibility(spec)
    states = list(spec.states)
    out = []
    for mask in range(1, 1 << len(states)):
        members = [states[i] for i in range(len(states)) if (mask >> i) & 1]
        if all(
            comp[(members[i], members[j])]
            for i in range(len(members))
            for j in range(i + 1, len(members))
        ):
            out.append(frozenset(members))
    return out


def min_closed_cover(spec: PartialSpec) -> dict[str, Any]:
    """Exact minimum number of blocks in a closed compatible cover.

    A cover is a family of pairwise-compatible blocks covering every state;
    for each block B and input a, the successor set delta(B,a) must be
    contained in at least one block (not necessarily B's own or disjoint).
    """
    states = set(spec.states)
    blocks = compatible_subsets(spec)
    for k in range(1, len(states) + 1):
        for comb in combinations(blocks, k):
            cover = set().union(*comb)
            if cover != states:
                continue
            closed = True
            for block in comb:
                for a in spec.inputs:
                    targets = {
                        spec.transition[(s, a)]
                        for s in block
                        if spec.transition[(s, a)] is not DC
                    }
                    if targets and not any(targets <= set(other) for other in comb):
                        closed = False
                        break
                if not closed:
                    break
            if closed:
                return {
                    "blocks": k,
                    "bits": ceil_log2(k),
                    "cover": [sorted(list(b), key=repr) for b in comb],
                }
    raise AssertionError("identity cover should always exist")


def min_partition_congruence(spec: PartialSpec) -> dict[str, Any]:
    """Exact minimum compatible-congruence partition (no overlapping blocks)."""
    comp = compatibility(spec)
    states = list(spec.states)
    best = None
    for blocks in set_partitions(states):
        ok = True
        for block in blocks:
            for i in range(len(block)):
                for j in range(i + 1, len(block)):
                    if not comp[(block[i], block[j])]:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if not ok:
            continue
        block_of = {s: bi for bi, block in enumerate(blocks) for s in block}
        for block in blocks:
            for a in spec.inputs:
                targets = {
                    block_of[spec.transition[(s, a)]]
                    for s in block
                    if spec.transition[(s, a)] is not DC
                }
                if len(targets) > 1:
                    ok = False
                    break
            if not ok:
                break
        if ok and (best is None or len(blocks) < len(best)):
            best = blocks
    assert best is not None
    return {
        "blocks": len(best),
        "bits": ceil_log2(len(best)),
        "partition": [sorted(list(b), key=repr) for b in best],
    }


def check_spec_replacement(
    spec: PartialSpec,
    trans: Mapping[tuple[int, Hashable], int],
    out: Mapping[tuple[int, Hashable], Any],
    initial_of: Mapping[Hashable, int],
    horizon: int,
) -> dict[str, Any]:
    """Simulate a deterministic replacement against per-step partial spec.

    For every source initial state, every input word of length <= horizon, the
    replacement must match every non-DC specified output position.  The map
    ``initial_of`` is an explicit initial correspondence.
    """
    validate_spec(spec)
    errors = []
    tested = 0
    for s0 in spec.initial:
        if s0 not in initial_of:
            errors.append(f"missing initial map for {s0!r}")
            continue
        # frontier of (source state, repl state, word)
        frontier = [(s0, initial_of[s0], ())]
        for t in range(horizon + 1):
            if t == horizon:
                break
            nxt = []
            for s, u, word in frontier:
                for a in spec.inputs:
                    ov = spec.output[(s, a)]
                    ru = out.get((u, a))
                    tested += 1
                    if ov is not DC and ru != ov:
                        errors.append(
                            f"initial {s0!r} word {word + (a,)!r}: spec {ov!r} != repl {ru!r}"
                        )
                    nu = trans.get((u, a))
                    if nu is None:
                        errors.append(f"missing transition at {u!r},{a!r}")
                        continue
                    nxt.append((spec.transition[(s, a)], nu, word + (a,)))
            frontier = nxt
            if len(errors) > 100:
                break
    return {"ok": not errors, "tested": tested, "errors": errors[:10]}


def brute_force_min_states_partial(
    spec: PartialSpec, horizon: int, max_states: int = 3
) -> dict[str, Any]:
    """Exhaustive bounded search over total deterministic Mealy replacements.

    Enumerates all raw output choices (including labels outside the specified
    outputs where a DC occurs) from a declared raw output set equal to the
    non-DC outputs of the spec.  Initial correspondence is searched over all
    nonempty subsets of replacement states and all maps from source initials.
    """
    validate_spec(spec)
    raw_outputs = tuple(
        sorted({v for v in spec.output.values() if v is not DC}, key=repr)
    )
    if not raw_outputs:
        raw_outputs = ("any",)
    counts: dict[int, int] = {}
    witness = None
    for k in range(1, max_states + 1):
        examined = 0
        # For each state and input choose next state and raw output.
        for choices in product(
            product(range(k), raw_outputs), repeat=k * len(spec.inputs)
        ):
            trans: dict[tuple[int, Hashable], int] = {}
            out: dict[tuple[int, Hashable], Any] = {}
            idx = 0
            for u in range(k):
                for a in spec.inputs:
                    nu, ov = choices[idx]
                    idx += 1
                    trans[(u, a)] = nu
                    out[(u, a)] = ov
            # Enumerate initial correspondence from source initials into 0..k-1;
            # the replacement initial set is the image, and all states must be
            # reachable or are not counted; check validity first.
            for init_choices in product(range(k), repeat=len(spec.initial)):
                init_of = dict(zip(spec.initial, init_choices))
                # persistent states counted are those reachable from image.
                reached = set(init_choices)
                frontier = set(init_choices)
                for _ in range(horizon):
                    nxt = {trans[(u, a)] for u in frontier for a in spec.inputs}
                    reached |= nxt
                    frontier = nxt
                if len(reached) != k:
                    continue
                examined += 1
                res = check_spec_replacement(spec, trans, out, init_of, horizon)
                if res["ok"]:
                    witness = {
                        "states": k,
                        "trans": trans,
                        "out": out,
                        "initial_map": init_of,
                        "validated": res,
                    }
                    break
            if witness is not None:
                break
        counts[k] = examined
        if witness is not None:
            return {
                "min_states": k,
                "bits": ceil_log2(k),
                "counts_examined_before_hit": counts,
                "witness": witness,
            }
    return {"min_states": None, "counts_examined": counts, "witness": None}


# ---------------------------------------------------------------------------
# Time-indexed partial schedule vs static event observation
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ScheduleMealy:
    """Finite deterministic Mealy region; observation is per-step schedule."""

    name: str
    states: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    outputs: tuple[Hashable, ...]
    initial: tuple[Hashable, ...]
    transition: Mapping[tuple[Hashable, Hashable], Hashable]
    output: Mapping[tuple[Hashable, Hashable], Hashable]

    def validate(self) -> None:
        ss = set(self.states)
        if not ss or not self.initial or not set(self.initial) <= ss:
            raise ValueError(f"{self.name}: bad states")
        for s in self.states:
            for a in self.inputs:
                if (s, a) not in self.transition or (s, a) not in self.output:
                    raise ValueError(f"{self.name}: incomplete")
                if self.transition[(s, a)] not in ss:
                    raise ValueError(f"{self.name}: bad target")
                if self.output[(s, a)] not in self.outputs:
                    raise ValueError(f"{self.name}: bad output")


def schedule_output_trace(
    m: ScheduleMealy, s0: Hashable, word: Sequence[Hashable]
) -> tuple[Hashable, ...]:
    """Raw output word produced from state s0 on input word."""
    m.validate()
    s = s0
    out = []
    for a in word:
        out.append(m.output[(s, a)])
        s = m.transition[(s, a)]
    return tuple(out)


def schedule_observed_trace(
    m: ScheduleMealy,
    s0: Hashable,
    word: Sequence[Hashable],
    schedule: Sequence[Mapping[Hashable, Any]],
) -> tuple[Any, ...]:
    """Observed labels; DC positions become the wildcard symbol DC."""
    raw = schedule_output_trace(m, s0, word)
    return tuple(
        DC if schedule[t].get(b, DC) is DC else schedule[t][b]
        for t, b in enumerate(raw)
    )


def schedule_valid_replacement(
    source: ScheduleMealy,
    candidate: ScheduleMealy,
    initial_of: Mapping[Hashable, Hashable],
    schedule: Sequence[Mapping[Hashable, Any]],
) -> dict[str, Any]:
    """Per-initial equality of specified observed symbols on all words <= T."""
    source.validate()
    candidate.validate()
    T = len(schedule)
    errors = []
    checked = 0
    words = [()]
    for length in range(1, T + 1):
        words += list(product(source.inputs, repeat=length))
    for s0 in source.initial:
        if s0 not in initial_of:
            errors.append(f"missing initial map for {s0!r}")
            continue
        for w in words:
            src = schedule_observed_trace(source, s0, w, schedule)
            cand = schedule_observed_trace(candidate, initial_of[s0], w, schedule)
            for t, (ssym, csym) in enumerate(zip(src, cand)):
                checked += 1
                if ssym is not DC and ssym != csym:
                    errors.append(
                        f"init {s0!r} word {w!r} step {t}: spec {ssym!r} != repl {csym!r}"
                    )
    return {"ok": not errors, "checked": checked, "errors": errors[:10]}


def enumerate_one_state_mealy(
    inputs: tuple[Hashable, ...], outputs: tuple[Hashable, ...]
) -> list[ScheduleMealy]:
    """All deterministic one-state Mealy machines over fixed alphabets."""
    out: list[ScheduleMealy] = []
    n_in = len(inputs)
    for vals in product(outputs, repeat=n_in):
        trans = {(0, a): 0 for a in inputs}
        outmap = {(0, a): b for a, b in zip(inputs, vals)}
        out.append(
            ScheduleMealy(
                name="one_state",
                states=(0,),
                inputs=inputs,
                outputs=outputs,
                initial=(0,),
                transition=trans,
                output=outmap,
            )
        )
    return out


def static_map_valid_replacement(
    source: ScheduleMealy,
    candidate: ScheduleMealy,
    initial_of: Mapping[Hashable, Hashable],
    horizon: int,
    obs: Mapping[Hashable, Any],
) -> dict[str, Any]:
    """Equality of static event-projection observed output words up to horizon.

    Here raw output symbols are events; ``obs`` maps output symbols to observed
    labels or HIDDEN.  Observed trace words are projections of raw output
    words (deleting HIDDEN), per initial equality.
    """
    source.validate()
    candidate.validate()
    errors = []
    checked = 0
    words = [()]
    for length in range(1, horizon + 1):
        words += list(product(source.inputs, repeat=length))
    for s0 in source.initial:
        if s0 not in initial_of:
            errors.append(f"missing initial map for {s0!r}")
            continue
        for w in words:
            src_raw = schedule_output_trace(source, s0, w)
            cand_raw = schedule_output_trace(candidate, initial_of[s0], w)
            src = tuple(obs[b] for b in src_raw if obs[b] is not HIDDEN)
            cand = tuple(obs[b] for b in cand_raw if obs[b] is not HIDDEN)
            checked += 1
            if src != cand:
                errors.append(
                    f"init {s0!r} word {w!r}: {src!r} != {cand!r}"
                )
    return {"ok": not errors, "checked": checked, "errors": errors[:10]}


def all_static_symbol_maps(
    symbols: Sequence[Hashable],
) -> list[dict[Hashable, Any]]:
    """All observation maps up to relabelling and hiding.

    Canonical partitions of the symbols into HIDDEN or distinct visible
    labels.  For m symbols this covers all equality/hiding patterns that
    matter for observed trace equality.
    """
    symbols = tuple(symbols)
    maps: list[dict[Hashable, Any]] = []
    # Each symbol assigned to HIDDEN or a visible class label 0..m-1.
    seen = set()
    for assign in product(range(-1, len(symbols)), repeat=len(symbols)):
        # canonicalize visible labels by first occurrence
        ren = {}
        nxt = 0
        canon = []
        for v in assign:
            if v == -1:
                canon.append(-1)
            else:
                if v not in ren:
                    ren[v] = nxt
                    nxt += 1
                canon.append(ren[v])
        key = tuple(canon)
        if key in seen:
            continue
        seen.add(key)
        maps.append(
            {
                s: (HIDDEN if k == -1 else f"O{k}")
                for s, k in zip(symbols, canon)
            }
        )
    return maps
