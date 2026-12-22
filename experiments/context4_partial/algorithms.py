"""Exact finite algorithms for free-don't-care closed covers and quotients.

All searches are exact and ILP-free.  They are intended for small finite
machines (the lane's execution cap is stated in ``_MAX_STATES``); exhaustive
loops make the lower bounds reproducible on the declared finite domains.
"""

from __future__ import annotations

from collections import deque
from functools import lru_cache
from itertools import product
from typing import Any, Callable, Hashable, Iterable, Mapping, Sequence

from .semantics import (
    DC,
    DEFAULT_OBSERVED,
    UNDEF,
    DontCareSpec,
    MealyMachine,
    PartialObservationContext,
    PartialTransitionMachine,
    _is_marker,
    ceil_log2,
    check_context_replacement,
    check_spec_replacement,
    check_undefined_equivalence,
    compatibility_matrix,
    incompatibility_witness,
    induced_spec,
    restrict_to_reachable,
    validate_context,
    validate_machine,
    validate_partial_machine,
    validate_spec,
)

# The exact closed-cover solver enumerates subsets of states; keep a hard cap.
_MAX_STATES = 12


# ---------------------------------------------------------------------------
# Indexed helpers
# ---------------------------------------------------------------------------


class _IndexedSpec:
    __slots__ = ("states", "inputs", "outputs", "trans", "out", "init")

    def __init__(self, spec: DontCareSpec) -> None:
        self.states = tuple(spec.states)
        self.inputs = tuple(spec.inputs)
        self.outputs = tuple(spec.outputs)
        index = {s: i for i, s in enumerate(self.states)}
        self.trans: list[list[int]] = []
        self.out: list[list[Any]] = []
        for s in self.states:
            trow: list[int] = []
            orow: list[Any] = []
            for a in self.inputs:
                t = spec.transition[(s, a)]
                trow.append(-1 if _is_marker(t, DC) else index[t])
                orow.append(spec.output[(s, a)])
            self.trans.append(trow)
            self.out.append(orow)
        self.init = tuple(sorted({index[s] for s in spec.initial}))

    @property
    def n(self) -> int:
        return len(self.states)

    @property
    def m(self) -> int:
        return len(self.inputs)


def _index_spec(spec: DontCareSpec, restrict_reachable: bool = True) -> _IndexedSpec:
    validate_spec(spec)
    res = restrict_to_reachable(spec) if restrict_reachable else spec
    if len(res.states) > _MAX_STATES:
        raise ValueError(f"exact solver supports at most {_MAX_STATES} states")
    return _IndexedSpec(res)


def _indexed_compat(idx: _IndexedSpec) -> list[list[bool]]:
    n, m = idx.n, idx.m
    comp = [[True] * n for _ in range(n)]
    changed = True
    while changed:
        changed = False
        for p in range(n):
            for q in range(p + 1, n):
                if not comp[p][q]:
                    continue
                ok = True
                for ai in range(m):
                    op, oq = idx.out[p][ai], idx.out[q][ai]
                    if (
                        not _is_marker(op, DC)
                        and not _is_marker(oq, DC)
                        and op != oq
                    ):
                        ok = False
                        break
                    tp, tq = idx.trans[p][ai], idx.trans[q][ai]
                    if tp != -1 and tq != -1 and not comp[tp][tq]:
                        ok = False
                        break
                if not ok:
                    comp[p][q] = False
                    comp[q][p] = False
                    changed = True
    return comp


def _compatible_masks(comp: list[list[bool]]) -> list[int]:
    n = len(comp)
    masks: list[int] = []
    for mask in range(1, 1 << n):
        members = [i for i in range(n) if mask >> i & 1]
        ok = True
        for i in range(len(members)):
            for j in range(i + 1, len(members)):
                if not comp[members[i]][members[j]]:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            masks.append(mask)
    return masks


def _successor_masks(idx: _IndexedSpec, mask: int) -> tuple[int, ...]:
    result = []
    for ai in range(idx.m):
        sm = 0
        mm = mask
        while mm:
            bit = mm & -mm
            s = bit.bit_length() - 1
            mm ^= bit
            t = idx.trans[s][ai]
            if t != -1:
                sm |= 1 << t
        result.append(sm)
    return tuple(result)


# ---------------------------------------------------------------------------
# Minimum closed cover (Paull-Unger compatible sets), exact and ILP-free
# ---------------------------------------------------------------------------


def enumerate_set_partitions(n: int) -> list[tuple[int, ...]]:
    """All set partitions of range(n) as restricted-growth strings."""
    if n == 0:
        return [()]
    result: list[tuple[int, ...]] = []
    labels = [0] * n

    def rec(i: int, max_label: int) -> None:
        if i == n:
            result.append(tuple(labels))
            return
        for value in range(max_label + 1):
            labels[i] = value
            rec(i + 1, max_label if value < max_label else max_label + 1)

    labels[0] = 0
    rec(1, 1)
    return result


def min_closed_cover(
    spec: DontCareSpec,
    collect_all: bool = False,
    restrict_reachable: bool = True,
) -> dict[str, Any]:
    """Exact minimum closed cover by pairwise-compatible state sets.

    A family ``blocks`` of nonempty compatible subsets of the reachable states
    is a closed cover iff:
      * every reachable state belongs to some block; and
      * for every block C and input a, the set of specified successors
        ``{delta(s,a) : s in C, delta(s,a) defined}`` is empty or contained in
        some block of the family.

    The search is iterative deepening with completeness-preserving pruning
    (not ILP); it enumerates all minimum covers when ``collect_all`` is set.
    """
    validate_spec(spec)
    res = restrict_to_reachable(spec) if restrict_reachable else spec
    idx = _index_spec(res, restrict_reachable=False)
    n, m = idx.n, idx.m
    comp = _indexed_compat(idx)
    cliques = _compatible_masks(comp)
    # Order larger cliques first to find small covers quickly.
    cliques.sort(key=lambda mask: (-mask.bit_count(), mask))
    succ = [_successor_masks(idx, mask) for mask in cliques]
    full = (1 << n) - 1
    max_pop = max(mask.bit_count() for mask in cliques) if cliques else 0
    cliques_by_state: list[list[int]] = [[] for _ in range(n)]
    for ci, mask in enumerate(cliques):
        for s in range(n):
            if mask >> s & 1:
                cliques_by_state[s].append(ci)
    supersets_cache: dict[int, list[int]] = {}

    def supersets(sm: int) -> list[int]:
        cached = supersets_cache.get(sm)
        if cached is None:
            cached = [ci for ci, mask in enumerate(cliques) if (mask & sm) == sm]
            supersets_cache[sm] = cached
        return cached

    def search_exact(
        k: int, want_all: bool
    ) -> list[tuple[int, ...]]:
        results: list[tuple[int, ...]] = []
        seen: set[frozenset[int]] = set()

        def record(chosen_indices: tuple[int, ...]) -> bool:
            key = frozenset(chosen_indices)
            if key not in seen:
                seen.add(key)
                results.append(chosen_indices)
            return bool(results) and not want_all

        def dfs(
            chosen_indices: tuple[int, ...],
            chosen_masks: tuple[int, ...],
            covered: int,
            obligations: tuple[int, ...],
            depth: int,
        ) -> bool:
            unsat = [
                sm
                for sm in obligations
                if sm and not any((sm & cm) == sm for cm in chosen_masks)
            ]
            if depth == k:
                if covered == full and not unsat:
                    return record(chosen_indices)
                return False
            missing = full & ~covered
            rem = k - depth
            if missing:
                if max_pop == 0:
                    return False
                if (missing.bit_count() + max_pop - 1) // max_pop > rem:
                    return False
                best_cands: list[int] | None = None
                mm = missing
                while mm:
                    bit = mm & -mm
                    s = bit.bit_length() - 1
                    mm ^= bit
                    chosen_set = set(chosen_indices)
                    cands = [ci for ci in cliques_by_state[s] if ci not in chosen_set]
                    if best_cands is None or len(cands) < len(best_cands):
                        best_cands = cands
                        if not cands:
                            return False
                assert best_cands is not None
                for ci in best_cands:
                    mask = cliques[ci]
                    new_chosen_indices = chosen_indices + (ci,)
                    new_chosen_masks = chosen_masks + (mask,)
                    new_covered = covered | mask
                    new_oblig: list[int] = list(unsat)
                    for sm in succ[ci]:
                        if sm and not any((sm & cm) == sm for cm in new_chosen_masks):
                            if sm not in new_oblig:
                                new_oblig.append(sm)
                    if dfs(
                        new_chosen_indices,
                        new_chosen_masks,
                        new_covered,
                        tuple(new_oblig),
                        depth + 1,
                    ):
                        if not want_all:
                            return True
                    if want_all and len(results) >= 1_000_000:
                        return True
                return False
            if not unsat:
                return record(chosen_indices)
            # All states covered; only closure obligations remain.  Add a set
            # containing an unsatisfied successor mask.
            chosen_set = set(chosen_indices)
            best_cands = None
            for sm in unsat:
                cands = [ci for ci in supersets(sm) if ci not in chosen_set]
                if best_cands is None or len(cands) < len(best_cands):
                    best_cands = cands
                    if not cands:
                        return False
            assert best_cands is not None
            for ci in best_cands:
                mask = cliques[ci]
                new_chosen_indices = chosen_indices + (ci,)
                new_chosen_masks = chosen_masks + (mask,)
                new_covered = covered | mask
                new_oblig: list[int] = []
                for sm in unsat:
                    if not any((sm & cm) == sm for cm in new_chosen_masks):
                        if sm not in new_oblig:
                            new_oblig.append(sm)
                for sm in succ[ci]:
                    if sm and not any((sm & cm) == sm for cm in new_chosen_masks):
                        if sm not in new_oblig:
                            new_oblig.append(sm)
                if dfs(
                    new_chosen_indices,
                    new_chosen_masks,
                    new_covered,
                    tuple(new_oblig),
                    depth + 1,
                ):
                    if not want_all:
                        return True
                if want_all and len(results) >= 1_000_000:
                    return True
            return False

        dfs((), (), 0, (), 0)
        return results

    minimal_size: int | None = None
    minimal_cover_indices: list[tuple[int, ...]] = []
    for k in range(1, n + 1):
        found = search_exact(k, want_all=False)
        if found:
            minimal_size = len(found[0])
            minimal_cover_indices = [found[0]]
            break
    if minimal_size is None:
        raise RuntimeError("identity singleton cover should always exist")
    if collect_all:
        all_found = search_exact(minimal_size, want_all=True)
        minimal_cover_indices = all_found

    def members(mask: int) -> tuple[Hashable, ...]:
        return tuple(idx.states[i] for i in range(n) if mask >> i & 1)

    covers = [
        tuple(members(cliques[ci]) for ci in chosen) for chosen in minimal_cover_indices
    ]
    return {
        "reachable_states": tuple(res.states),
        "compatibility": {
            (idx.states[i], idx.states[j]): comp[i][j]
            for i in range(n)
            for j in range(n)
        },
        "compatible_sets": [members(mask) for mask in cliques],
        "min_states": minimal_size,
        "min_bits": ceil_log2(minimal_size),
        "covers": covers,
    }


def certify_closed_cover(
    spec: DontCareSpec, blocks: Sequence[Sequence[Hashable]], restrict_reachable: bool = True
) -> dict[str, Any]:
    """Check cover membership, pairwise compatibility, and closure."""
    validate_spec(spec)
    res = restrict_to_reachable(spec) if restrict_reachable else spec
    states = set(res.states)
    errors: list[str] = []
    blocks_t = [tuple(b) for b in blocks]
    if not blocks_t:
        errors.append("empty family")
    for bi, block in enumerate(blocks_t):
        if not block:
            errors.append(f"block {bi} empty")
        if len(set(block)) != len(block):
            errors.append(f"block {bi} repeats a state")
        for s in block:
            if s not in states:
                errors.append(f"block {bi} contains non-reachable/unknown state {s!r}")
        for i in range(len(block)):
            for j in range(i + 1, len(block)):
                if incompatibility_witness(res, block[i], block[j]) is not None:
                    errors.append(
                        f"block {bi}: incompatible pair ({block[i]!r},{block[j]!r})"
                    )
    covered = {s for block in blocks_t for s in block}
    if covered != states:
        errors.append(
            f"cover differs from reachable states: missing={sorted(states - covered, key=repr)}"
        )
    for bi, block in enumerate(blocks_t):
        for a in res.inputs:
            succ = {
                res.transition[(s, a)]
                for s in block
                if not _is_marker(res.transition[(s, a)], DC)
            }
            if not succ:
                continue
            if not any(succ <= set(other) for other in blocks_t):
                errors.append(
                    f"block {bi} input {a!r}: successors {sorted(succ, key=repr)} "
                    "not contained in any block"
                )
    return {"ok": not errors, "errors": errors}


def _cover_block_tables(
    spec: DontCareSpec, blocks: Sequence[Sequence[Hashable]]
) -> dict[str, Any]:
    """Convert a closed cover into per-block output labels, transitions, initial map."""
    res = restrict_to_reachable(spec)
    block_sets = [set(b) for b in blocks]
    nblocks = len(blocks)
    out_label: list[list[Any]] = [[None] * len(res.inputs) for _ in range(nblocks)]
    trans: list[list[int]] = [[0] * len(res.inputs) for _ in range(nblocks)]
    for bi, block in enumerate(blocks):
        if not block:
            raise ValueError("empty block")
        for ai, a in enumerate(res.inputs):
            vals = {
                res.output[(s, a)]
                for s in block
                if not _is_marker(res.output[(s, a)], DC)
            }
            if len(vals) > 1:
                raise ValueError(f"block {bi} has conflicting outputs on input {a!r}")
            out_label[bi][ai] = next(iter(vals)) if vals else None
            succ = {
                res.transition[(s, a)]
                for s in block
                if not _is_marker(res.transition[(s, a)], DC)
            }
            if succ:
                targets = [j for j, bset in enumerate(block_sets) if succ <= bset]
                if not targets:
                    raise ValueError(
                        f"block {bi} input {a!r}: no block contains successors"
                    )
                trans[bi][ai] = targets[0]
            else:
                trans[bi][ai] = 0
    init_map: dict[Hashable, int] = {}
    for s0 in res.initial:
        containing = [j for j, bset in enumerate(block_sets) if s0 in bset]
        if not containing:
            raise ValueError(f"initial state {s0!r} not covered")
        init_map[s0] = containing[0]
    return {
        "spec_reachable": res,
        "blocks": tuple(tuple(b) for b in blocks),
        "out_label": out_label,
        "trans": trans,
        "initial_map": init_map,
    }


def reachable_block_count(tables: Mapping[str, Any]) -> tuple[int, ...]:
    """Reachable replacement blocks from mapped initial states under spec inputs."""
    res: DontCareSpec = tables["spec_reachable"]
    trans = tables["trans"]
    start = sorted(set(tables["initial_map"].values()))
    seen = set(start)
    queue = deque(start)
    while queue:
        u = queue.popleft()
        for ai in range(len(res.inputs)):
            v = trans[u][ai]
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return tuple(sorted(seen))


def replacement_from_cover(
    spec: DontCareSpec,
    blocks: Sequence[Sequence[Hashable]],
    replacement_outputs: Sequence[Hashable] | None = None,
) -> dict[str, Any]:
    """Build a total Mealy replacement from a closed cover and validate it."""
    tables = _cover_block_tables(spec, blocks)
    res: DontCareSpec = tables["spec_reachable"]
    default_symbol = res.outputs[0] if res.outputs else DEFAULT_OBSERVED
    outputs = (
        tuple(replacement_outputs)
        if replacement_outputs is not None
        else ((tuple(res.outputs)) if res.outputs else (DEFAULT_OBSERVED,))
    )
    if default_symbol not in outputs:
        outputs = tuple(outputs) + (default_symbol,)
    nblocks = len(blocks)
    trans: dict[tuple[int, Hashable], int] = {}
    out: dict[tuple[int, Hashable], Hashable] = {}
    for bi in range(nblocks):
        for ai, a in enumerate(res.inputs):
            trans[(bi, a)] = tables["trans"][bi][ai]
            label = tables["out_label"][bi][ai]
            out[(bi, a)] = default_symbol if label is None else label
    initial = tuple(sorted(set(tables["initial_map"].values())))
    machine = MealyMachine(
        name=f"{spec.name}/cover-replacement",
        states=tuple(range(nblocks)),
        inputs=tuple(res.inputs),
        outputs=tuple(outputs),
        transition=trans,
        output=out,
        initial=initial,
    )
    validate_machine(machine)
    ok, cex = check_spec_replacement(res, machine, tables["initial_map"], require_initial=True)
    reach = reachable_block_count(tables)
    return {
        "machine": machine,
        "initial_map": tables["initial_map"],
        "ok": ok,
        "counterexample": cex,
        "reachable_blocks": reach,
        "reachable_states": len(reach),
        "persistent_bits": ceil_log2(len(reach)),
        "tables": tables,
    }


def context_replacement_from_cover(
    region: MealyMachine,
    ctx: PartialObservationContext,
    spec: DontCareSpec,
    blocks: Sequence[Sequence[Hashable]],
) -> dict[str, Any]:
    """Lift a closed cover of the induced spec to a raw Mealy replacement in E_PO."""
    validate_context(region, ctx)
    tables = _cover_block_tables(spec, blocks)
    res: DontCareSpec = tables["spec_reachable"]
    nblocks = len(blocks)
    raw_default = region.outputs[0]
    preimage: dict[Any, Hashable] = {}
    for b in region.outputs:
        label = ctx.observation_map[b]
        if not _is_marker(label, DC) and label not in preimage:
            preimage[label] = b
    trans: dict[tuple[int, Hashable], int] = {}
    out: dict[tuple[int, Hashable], Hashable] = {}
    for bi in range(nblocks):
        for ai, a in enumerate(res.inputs):
            trans[(bi, a)] = tables["trans"][bi][ai]
            label = tables["out_label"][bi][ai]
            if label is None:
                out[(bi, a)] = raw_default
            else:
                out[(bi, a)] = preimage[label]
        # Disallowed interface inputs are never emitted by E; fill with a
        # defined self-loop and an arbitrary raw output.
        for a in region.inputs:
            if a not in res.inputs:
                trans[(bi, a)] = bi
                out[(bi, a)] = raw_default
    initial_map = dict(tables["initial_map"])
    initial = tuple(sorted(set(initial_map.values())))
    machine = MealyMachine(
        name=f"{region.name}/context-cover-replacement",
        states=tuple(range(nblocks)),
        inputs=tuple(region.inputs),
        outputs=tuple(region.outputs),
        transition=trans,
        output=out,
        initial=initial,
    )
    validate_machine(machine)
    ok, cex = check_context_replacement(region, ctx, machine, initial_map)
    # Count replacement states reachable in the coupled open-loop context.
    seen = set(initial)
    queue = deque(initial)
    while queue:
        u = queue.popleft()
        for a in ctx.allowed_inputs:
            v = machine.transition[(u, a)]
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return {
        "machine": machine,
        "initial_map": initial_map,
        "ok": ok,
        "counterexample": cex,
        "reachable_replacement_states": len(seen),
        "persistent_bits": ceil_log2(len(seen)),
        "tables": tables,
    }


# ---------------------------------------------------------------------------
# Partition quotients of a free-DC spec
# ---------------------------------------------------------------------------


def min_partition_quotient(
    spec: DontCareSpec,
    collect_all: bool = True,
    include_failures: bool = False,
    restrict_reachable: bool = True,
) -> dict[str, Any]:
    """Exact minimum compatible-congruence partition quotient of a spec.

    A partition of the reachable states is valid iff every block is pairwise
    compatible and every block's specified transitions all land in a single
    block.  This is the quotient-of-the-spec restriction; it can be strictly
    larger than the minimum closed cover because it may not overlap blocks.
    """
    validate_spec(spec)
    res = restrict_to_reachable(spec) if restrict_reachable else spec
    idx = _index_spec(res, restrict_reachable=False)
    n = idx.n
    comp = _indexed_compat(idx)
    best = n + 1
    best_partitions: list[tuple[tuple[Hashable, ...], ...]] = []
    failures: list[dict[str, Any]] = []
    for rgs in enumerate_set_partitions(n):
        k = max(rgs) + 1
        blocks_idx: list[list[int]] = [[] for _ in range(k)]
        for i, b in enumerate(rgs):
            blocks_idx[b].append(i)
        valid = True
        reason: str | None = None
        witness: Any = None
        # Compatibility of blocks.
        for b_members in blocks_idx:
            for i in range(len(b_members)):
                for j in range(i + 1, len(b_members)):
                    if not comp[b_members[i]][b_members[j]]:
                        valid = False
                        reason = "incompatible_pair"
                        p = idx.states[b_members[i]]
                        q = idx.states[b_members[j]]
                        witness = {"pair": (p, q), "word": incompatibility_witness(res, p, q)}
                        break
                if not valid:
                    break
            if not valid:
                break
        # Congruence of specified transitions.
        if valid:
            for bi, b_members in enumerate(blocks_idx):
                for ai in range(idx.m):
                    targets = {idx.trans[s][ai] for s in b_members if idx.trans[s][ai] != -1}
                    if len({rgs[t] for t in targets}) > 1:
                        valid = False
                        reason = "transition_splits_block"
                        witness = {
                            "block": tuple(idx.states[s] for s in b_members),
                            "input": idx.inputs[ai],
                            "targets": tuple(
                                idx.states[t] for t in sorted(targets)
                            ),
                            "target_blocks": tuple(sorted({rgs[t] for t in targets})),
                        }
                        break
                if not valid:
                    break
        if not valid:
            if include_failures and k <= 2:
                failures.append(
                    {
                        "block_count": k,
                        "partition": tuple(
                            tuple(idx.states[s] for s in members) for members in blocks_idx
                        ),
                        "reason": reason,
                        "witness": witness,
                    }
                )
            continue
        partition = tuple(
            tuple(idx.states[s] for s in sorted(members)) for members in blocks_idx
        )
        if k < best:
            best = k
            best_partitions = [partition]
        elif k == best and collect_all:
            best_partitions.append(partition)
    if not best_partitions:
        raise RuntimeError("identity partition should always be valid")
    return {
        "reachable_states": tuple(res.states),
        "min_states": best,
        "min_bits": ceil_log2(best),
        "partitions": best_partitions if collect_all else best_partitions[:1],
        "partition_count_total": len(enumerate_set_partitions(n)),
        "failures_small": failures,
    }


def replacement_from_partition(
    spec: DontCareSpec,
    blocks: Sequence[Sequence[Hashable]],
    replacement_outputs: Sequence[Hashable] | None = None,
) -> dict[str, Any]:
    """Build and validate a total Mealy replacement from a partition quotient."""
    # A partition is a closed cover; reuse the closed-cover builder/checker.
    return replacement_from_cover(spec, blocks, replacement_outputs=replacement_outputs)


# ---------------------------------------------------------------------------
# Quotient of the full region R in a partial-observation context (Round-3 class)
# ---------------------------------------------------------------------------


def _full_mealy_congruence(
    region: MealyMachine, rgs: tuple[int, ...], index: Mapping[Hashable, int]
) -> bool:
    blocks: dict[int, list[Hashable]] = {}
    for s in region.states:
        blocks.setdefault(rgs[index[s]], []).append(s)
    for members in blocks.values():
        for a in region.inputs:
            outs = {region.output[(s, a)] for s in members}
            if len(outs) > 1:
                return False
            target_blocks = {rgs[index[region.transition[(s, a)]]] for s in members}
            if len(target_blocks) > 1:
                return False
    return True


def quotient_machine_from_partition(
    region: MealyMachine,
    rgs: tuple[int, ...],
    index: Mapping[Hashable, int],
) -> MealyMachine:
    k = max(rgs) + 1
    blocks: dict[int, list[Hashable]] = {b: [] for b in range(k)}
    for s in region.states:
        blocks[rgs[index[s]]].append(s)
    trans: dict[tuple[int, Hashable], int] = {}
    out: dict[tuple[int, Hashable], Hashable] = {}
    for b in range(k):
        rep = blocks[b][0]
        for a in region.inputs:
            trans[(b, a)] = rgs[index[region.transition[(rep, a)]]]
            out[(b, a)] = region.output[(rep, a)]
    initial = tuple(sorted({rgs[index[s]] for s in region.initial}))
    return MealyMachine(
        name=f"{region.name}/full-congruence",
        states=tuple(range(k)),
        inputs=tuple(region.inputs),
        outputs=tuple(region.outputs),
        transition=trans,
        output=out,
        initial=initial,
    )


def _coupled_reachable_quotient_states(
    qmachine: MealyMachine, initial_blocks: Iterable[int], allowed_inputs: Sequence[Hashable]
) -> tuple[int, ...]:
    seen = set(initial_blocks)
    queue = deque(seen)
    while queue:
        u = queue.popleft()
        for a in allowed_inputs:
            v = qmachine.transition[(u, a)]
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return tuple(sorted(seen))


def min_quotient_of_region(
    region: MealyMachine,
    ctx: PartialObservationContext,
    collect_all: bool = False,
) -> dict[str, Any]:
    """Minimum reachable full-interface Mealy congruence quotient of R valid in E_PO.

    This is the Round-3 quotient-of-R replacement class: blocks must respect
    the complete interface (all inputs, exact raw outputs), even when E only
    supplies a subset of inputs or hides some outputs.  Cost counts quotient
    states reachable in the coupled product under ctx.allowed_inputs.
    """
    validate_context(region, ctx)
    validate_machine(region)
    n = len(region.states)
    if n > _MAX_STATES:
        raise ValueError(f"partition enumeration supports at most {_MAX_STATES} states")
    index = {s: i for i, s in enumerate(region.states)}
    best_states: int | None = None
    best: list[dict[str, Any]] = []
    congruence_count = 0
    for rgs in enumerate_set_partitions(n):
        if not _full_mealy_congruence(region, rgs, index):
            continue
        congruence_count += 1
        qm = quotient_machine_from_partition(region, rgs, index)
        initial_map = {s0: rgs[index[s0]] for s0 in region.initial}
        ok, cex = check_context_replacement(region, ctx, qm, initial_map)
        if not ok:
            raise RuntimeError(f"full congruence failed context validity: {cex}")
        reachable = _coupled_reachable_quotient_states(
            qm, sorted(set(initial_map.values())), ctx.allowed_inputs
        )
        count = len(reachable)
        entry = {
            "partition": tuple(
                tuple(
                    region.states[i]
                    for i in range(n)
                    if rgs[i] == b
                )
                for b in range(max(rgs) + 1)
            ),
            "quotient_states_total": max(rgs) + 1,
            "reachable_quotient_states": count,
            "reachable_state_ids": reachable,
            "persistent_bits": ceil_log2(count),
            "machine": qm,
            "initial_map": initial_map,
        }
        if best_states is None or count < best_states:
            best_states = count
            best = [entry]
        elif count == best_states and collect_all:
            best.append(entry)
    if best_states is None:
        raise RuntimeError("identity congruence should always be present")
    return {
        "min_reachable_states": best_states,
        "min_bits": ceil_log2(best_states),
        "congruence_count": congruence_count,
        "best": best,
        "all_best_partitions": [entry["partition"] for entry in best],
    }


# ---------------------------------------------------------------------------
# Exhaustive brute-force minimum total replacement (independent certificate)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def _total_mealy_tables(
    k: int, m: int, outputs: tuple[Hashable, ...]
) -> tuple[tuple[tuple[int, ...], tuple[Hashable, ...]], ...]:
    """All total Mealy machines with k states, m inputs and given outputs."""
    entries = k * m
    result = []
    for trans in product(range(k), repeat=entries):
        for out in product(outputs, repeat=entries):
            result.append((tuple(trans), tuple(out)))
    return tuple(result)


def _candidate_compatible_with_spec(
    idx: _IndexedSpec,
    k: int,
    trans: tuple[int, ...],
    outs: tuple[Any, ...],
    observe: Callable[[Any], Any],
    horizon: int | None = None,
) -> bool:
    """Whether the k-state total machine simulates every initial spec state."""
    n, m = idx.n, idx.m
    if horizon == 0:
        return True
    # Greatest simulation relation over spec states x replacement states,
    # refined by iteration count for finite horizon if requested.
    if horizon is None:
        sim = [[True] * k for _ in range(n)]
        changed = True
        while changed:
            changed = False
            for s in range(n):
                for u in range(k):
                    if not sim[s][u]:
                        continue
                    ok = True
                    for ai in range(m):
                        so = idx.out[s][ai]
                        if not _is_marker(so, DC):
                            uo = observe(outs[u * m + ai])
                            if _is_marker(uo, DC) or uo != so:
                                ok = False
                                break
                        ts = idx.trans[s][ai]
                        if ts != -1:
                            u2 = trans[u * m + ai]
                            if not sim[ts][u2]:
                                ok = False
                                break
                    if not ok:
                        sim[s][u] = False
                        changed = True
        return all(any(sim[s0][u] for u in range(k)) for s0 in idx.init)
    # Finite-horizon dynamic compatibility: depth 0 is universal.
    sim = [[True] * k for _ in range(n)]
    for _depth in range(1, horizon + 1):
        new_sim = [[True] * k for _ in range(n)]
        for s in range(n):
            for u in range(k):
                ok = True
                for ai in range(m):
                    so = idx.out[s][ai]
                    if not _is_marker(so, DC):
                        uo = observe(outs[u * m + ai])
                        if _is_marker(uo, DC) or uo != so:
                            ok = False
                            break
                    ts = idx.trans[s][ai]
                    if ts != -1:
                        u2 = trans[u * m + ai]
                        if not sim[ts][u2]:
                            ok = False
                            break
                new_sim[s][u] = ok
        sim = new_sim
    return all(any(sim[s0][u] for u in range(k)) for s0 in idx.init)


def bruteforce_min_spec_replacement(
    spec: DontCareSpec,
    replacement_outputs: Sequence[Hashable] | None = None,
    observe: Callable[[Any], Any] | None = None,
    max_k: int | None = None,
    return_examples: bool = False,
) -> dict[str, Any]:
    """Exhaustively enumerate total replacements of k=1..max_k states.

    This is an independent check of the Paull-Unger closed-cover minimum: it
    enumerates every total deterministic Mealy table (no cover structure
    assumed).  A candidate is accepting iff every initial spec state has at
    least one candidate state compatible with it.
    """
    validate_spec(spec)
    res = restrict_to_reachable(spec)
    idx = _index_spec(res, restrict_reachable=False)
    outputs = tuple(res.outputs) if res.outputs else (DEFAULT_OBSERVED,)
    if replacement_outputs is not None:
        outputs = tuple(replacement_outputs)
    if observe is None:
        def identity(x: Any) -> Any:
            return x

        observe_fn: Callable[[Any], Any] = identity
    else:
        observe_fn = observe
    if max_k is None:
        max_k = idx.n
    if idx.m == 0:
        # No inputs: every replacement has the same empty trace behavior.
        return {
            "min_states": 1,
            "min_bits": 0,
            "examined_by_k": {1: 1},
            "examples": {},
        }
    examined: dict[int, int] = {}
    examples: dict[int, list[dict[str, Any]]] = {}
    for k in range(1, max_k + 1):
        tables = _total_mealy_tables(k, idx.m, outputs)
        examined[k] = len(tables)
        found_any = False
        for trans, outs in tables:
            if _candidate_compatible_with_spec(idx, k, trans, outs, observe_fn):
                if not found_any:
                    found_any = True
                if return_examples:
                    examples.setdefault(k, []).append(
                        {"transition": trans, "output": outs}
                    )
                return {
                    "min_states": k,
                    "min_bits": ceil_log2(k),
                    "examined_by_k": examined,
                    "examples": examples,
                    "found": True,
                }
    return {
        "min_states": None,
        "min_bits": None,
        "examined_by_k": examined,
        "examples": examples,
        "found": False,
    }


@lru_cache(maxsize=None)
def _partial_machine_tables(
    k: int, m: int, outputs: tuple[Hashable, ...]
) -> tuple[tuple[tuple[int, ...], tuple[Any, ...]], ...]:
    """All partial machines: each (state,input) is UNDEF or (target,output)."""
    entries = k * m
    choices: list[Any] = [UNDEF] + [
        ("defined", target, out) for target in range(k) for out in outputs
    ]
    result = []
    for table in product(choices, repeat=entries):
        trans = []
        outs: list[Any] = []
        for value in table:
            if _is_marker(value, UNDEF):
                trans.append(-1)
                outs.append(UNDEF)
            else:
                _, target, out = value
                trans.append(target)
                outs.append(out)
        result.append((tuple(trans), tuple(outs)))
    return tuple(result)


def bruteforce_min_undefined_replacement(
    machine: PartialTransitionMachine,
    max_k: int | None = None,
) -> dict[str, Any]:
    """Exhaustive minimum partial-machine replacement under abort semantics."""
    validate_partial_machine(machine)
    reachable = set()
    queue = deque(machine.initial)
    reachable.update(machine.initial)
    while queue:
        s = queue.popleft()
        for a in machine.inputs:
            t = machine.transition.get((s, a), UNDEF)
            if not _is_marker(t, UNDEF) and t not in reachable:
                reachable.add(t)
                queue.append(t)
    states = tuple(s for s in machine.states if s in reachable)
    index = {s: i for i, s in enumerate(states)}
    n, m = len(states), len(machine.inputs)
    if m == 0:
        return {"min_states": 1, "min_bits": 0, "examined_by_k": {1: 1}}
    if max_k is None:
        max_k = n
    spec_trans = [
        [
            -1
            if _is_marker(machine.transition.get((s, a), UNDEF), UNDEF)
            else index[machine.transition[(s, a)]]
            for a in machine.inputs
        ]
        for s in states
    ]
    spec_out = [
        [
            UNDEF
            if _is_marker(machine.transition.get((s, a), UNDEF), UNDEF)
            else machine.output[(s, a)]
            for a in machine.inputs
        ]
        for s in states
    ]
    init = [index[s] for s in machine.initial]
    examined: dict[int, int] = {}
    for k in range(1, max_k + 1):
        tables = _partial_machine_tables(k, m, tuple(machine.outputs))
        examined[k] = len(tables)
        for trans, outs in tables:
            # Equivalence simulation relation over spec x replacement.
            sim = [[True] * k for _ in range(n)]
            changed = True
            while changed:
                changed = False
                for s in range(n):
                    for u in range(k):
                        if not sim[s][u]:
                            continue
                        ok = True
                        for ai in range(m):
                            ts = spec_trans[s][ai]
                            tu = trans[u * m + ai]
                            if (ts == -1) != (tu == -1):
                                ok = False
                                break
                            if ts != -1:
                                if spec_out[s][ai] != outs[u * m + ai]:
                                    ok = False
                                    break
                                if not sim[ts][tu]:
                                    ok = False
                                    break
                        if not ok:
                            sim[s][u] = False
                            changed = True
            if all(any(sim[s0][u] for u in range(k)) for s0 in init):
                return {"min_states": k, "min_bits": ceil_log2(k), "examined_by_k": examined}
    return {"min_states": None, "min_bits": None, "examined_by_k": examined}


# ---------------------------------------------------------------------------
# Ordinary Mealy minimization baseline (for the full-observation sanity limit)
# ---------------------------------------------------------------------------


def ordinary_mealy_minimization(
    machine: MealyMachine, restrict_reachable: bool = True
) -> dict[str, Any]:
    validate_machine(machine)
    if restrict_reachable:
        seen = set(machine.initial)
        queue = deque(machine.initial)
        while queue:
            s = queue.popleft()
            for a in machine.inputs:
                t = machine.transition[(s, a)]
                if t not in seen:
                    seen.add(t)
                    queue.append(t)
        states = tuple(s for s in machine.states if s in seen)
    else:
        states = tuple(machine.states)
    cls = {s: 0 for s in states}
    while True:
        signatures: dict[Hashable, tuple[Any, ...]] = {}
        for s in states:
            signatures[s] = tuple(
                (machine.output[(s, a)], cls[machine.transition[(s, a)]])
                for a in machine.inputs
            )
        unique: dict[tuple[Any, ...], int] = {}
        new_cls: dict[Hashable, int] = {}
        for s in states:
            sig = signatures[s]
            if sig not in unique:
                unique[sig] = len(unique)
            new_cls[s] = unique[sig]
        if len(set(new_cls.values())) == len(set(cls.values())) and all(
            (new_cls[s] == new_cls[t]) == (cls[s] == cls[t])
            for s in states
            for t in states
        ):
            cls = new_cls
            break
        cls = new_cls
    counts: dict[int, list[Hashable]] = {}
    for s in states:
        counts.setdefault(cls[s], []).append(s)
    n = len(counts)
    return {
        "state_count": n,
        "persistent_bits": ceil_log2(n),
        "classes": {c: tuple(mem) for c, mem in sorted(counts.items())},
        "class_of": dict(cls),
    }
