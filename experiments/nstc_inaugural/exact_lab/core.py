"""Exact finite inverse/realization laboratory for Necessary Spacetime of Computation.

Question (finite event-log identifiability):
  A finite causal world W = (E, <, lambda) has n events with a strict partial
  order < and observable event types lambda: E -> {0,...,k-1}.  An observer
  records every word of event types that can occur in a linear extension of W
  (the finite *log language* L(W)).  Given L(W) alone, which structural
  properties of W are identifiable, and which worlds are interchangeable?

All arithmetic is exact integers, bitmasks, and Fractions.  No floats are used.
The module deliberately uses small finite n (<= 5) and k (<= 3) so every
realization class can be enumerated exhaustively and replayed independently.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product
from math import gcd
from typing import Iterable, Mapping, Sequence

# ---------------------------------------------------------------------------
# Declared finite parameters and property vocabulary
# ---------------------------------------------------------------------------

N_GRID = (1, 2, 3, 4, 5)
K_GRID = (1, 2, 3)

PROPERTY_NAMES = (
    "height",
    "width",
    "serial",
    "tick_layered",
    "equigraded",
    "ranked",
)
BOOL_PROPERTIES = frozenset({"serial", "tick_layered", "equigraded", "ranked"})
NUMERIC_PROPERTIES = frozenset({"height", "width"})

# Alphabet display symbols for human-readable witness certificates.
ALPHABET = "abcdefghijklmnopqrstuvwxyz"

# Silent type marker used ONLY by the silent-extension experiment.
SILENT = None

# The class-table threshold keeps results.json small while retaining full
# exact class certificates for every setting up to 400 language classes.
CLASS_TABLE_MAX_CLASSES = 400


# ---------------------------------------------------------------------------
# Immutable finite-world representation
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class World:
    """A finite causal world up to a chosen representative.

    relations is an integer bitmask with bit (i*n + j) set iff event i strictly
    precedes event j.  The relation is expected to be transitively closed.
    labels[i] is the observable type of event i in {0,...,k-1}; for the silent
    extension only, labels may contain None.
    """

    n: int
    k: int
    relations: int
    labels: tuple[int | None, ...]


def _has_rel(n: int, relations: int, i: int, j: int) -> bool:
    return bool((relations >> (i * n + j)) & 1)


def relation_pairs(n: int, relations: int) -> tuple[tuple[int, int], ...]:
    """Return the strict order relation as sorted ordered pairs."""
    return tuple(
        (i, j)
        for i in range(n)
        for j in range(n)
        if (relations >> (i * n + j)) & 1
    )


def encode_relation_pairs(n: int, pairs: Iterable[tuple[int, int]]) -> int:
    rel = 0
    for i, j in pairs:
        if not (0 <= i < n and 0 <= j < n):
            raise ValueError("relation endpoint out of range")
        rel |= 1 << (i * n + j)
    return rel


def relation_matrix(n: int, relations: int) -> list[list[bool]]:
    return [
        [bool((relations >> (i * n + j)) & 1) for j in range(n)]
        for i in range(n)
    ]


def matrix_to_relations(n: int, matrix: Sequence[Sequence[bool]]) -> int:
    rel = 0
    for i in range(n):
        for j in range(n):
            if matrix[i][j]:
                rel |= 1 << (i * n + j)
    return rel


def validate_strict_poset(n: int, relations: int) -> list[str]:
    """Check irreflexivity + transitivity (which imply asymmetry)."""
    errors: list[str] = []
    for i in range(n):
        if _has_rel(n, relations, i, i):
            errors.append(f"reflexive pair ({i},{i})")
    for i in range(n):
        for j in range(n):
            if not _has_rel(n, relations, i, j):
                continue
            if _has_rel(n, relations, j, i):
                errors.append(f"asymmetric pair ({i},{j}) and ({j},{i})")
            for l in range(n):
                if _has_rel(n, relations, j, l) and not _has_rel(n, relations, i, l):
                    errors.append(f"not transitive: ({i},{j}),({j},{l}) but not ({i},{l})")
    # Deduplicate while preserving deterministic order.
    seen: set[str] = set()
    uniq: list[str] = []
    for e in errors:
        if e not in seen:
            seen.add(e)
            uniq.append(e)
    return uniq


def make_world(n: int, pairs: Iterable[tuple[int, int]], labels: Sequence[int]) -> World:
    if len(labels) != n:
        raise ValueError("labels length must equal n")
    rel = encode_relation_pairs(n, pairs)
    errs = validate_strict_poset(n, rel)
    if errs:
        raise ValueError("not a strict partial order: " + "; ".join(errs[:4]))
    if any(not (0 <= int(x)) for x in labels):
        raise ValueError("main-model labels must be nonnegative integers")
    k = max(labels) + 1 if n and labels else 1
    return World(n=n, k=k, relations=rel, labels=tuple(int(x) for x in labels))


def transitive_closure_from_edges(n: int, edges: Iterable[tuple[int, int]]) -> int:
    reach = [[False] * n for _ in range(n)]
    for i, j in edges:
        if i == j:
            raise ValueError("edge is reflexive")
        reach[i][j] = True
    for m in range(n):
        for i in range(n):
            if reach[i][m]:
                for j in range(n):
                    if reach[m][j]:
                        reach[i][j] = True
    if any(reach[i][i] for i in range(n)):
        raise ValueError("edges contain a cycle")
    return matrix_to_relations(n, reach)


# ---------------------------------------------------------------------------
# Canonical poset and world enumeration
# ---------------------------------------------------------------------------


def _transform_relations(n: int, relations: int, perm: Sequence[int]) -> int:
    """Relabel event i to perm[i]."""
    out = 0
    for i in range(n):
        for j in range(n):
            if _has_rel(n, relations, i, j):
                a, b = perm[i], perm[j]
                out |= 1 << (a * n + b)
    return out


def canonical_poset_relations(n: int, relations: int) -> int:
    best: int | None = None
    for perm in permutations(range(n)):
        cand = _transform_relations(n, relations, perm)
        if best is None or cand < best:
            best = cand
    assert best is not None
    return best


@lru_cache(maxsize=None)
def enumerate_poset_classes(n: int) -> tuple[int, ...]:
    """Enumerate all unlabelled finite posets on n elements by canonical mask.

    Every finite poset has a linear extension; relabelling by that extension
    makes its strict relation upper triangular.  Scanning all upper-triangular
    relations therefore covers every isomorphism class, and canonicalization
    under S_n removes duplicates.
    """
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    closures: set[int] = set()
    for mask in range(1 << len(pairs)):
        reach = [[False] * n for _ in range(n)]
        for idx, (i, j) in enumerate(pairs):
            if (mask >> idx) & 1:
                reach[i][j] = True
        for m in range(n):
            for i in range(n):
                if reach[i][m]:
                    for j in range(n):
                        if reach[m][j]:
                            reach[i][j] = True
        closures.add(matrix_to_relations(n, reach))
    seen = {canonical_poset_relations(n, rel) for rel in closures}
    return tuple(sorted(seen))


@lru_cache(maxsize=None)
def automorphism_group(n: int, relations: int) -> tuple[tuple[int, ...], ...]:
    """Permutations p with i<j iff p[i]<p[j] (image of old event i is p[i])."""
    autos: list[tuple[int, ...]] = []
    for perm in permutations(range(n)):
        ok = True
        for i in range(n):
            for j in range(n):
                if _has_rel(n, relations, i, j) != _has_rel(
                    n, relations, perm[i], perm[j]
                ):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            autos.append(perm)
    return tuple(autos)


def label_orbit_representative(
    n: int, labels: Sequence[int], autos: Sequence[Sequence[int]]
) -> tuple[int, ...]:
    """Lexicographically least labeling in the Aut(poset)-orbit."""
    best: tuple[int, ...] | None = None
    for perm in autos:
        transformed = [0] * n
        for i in range(n):
            transformed[perm[i]] = labels[i]
        cand = tuple(transformed)
        if best is None or cand < best:
            best = cand
    assert best is not None
    return best


@lru_cache(maxsize=None)
def enumerate_world_classes(n: int, k: int) -> tuple[World, ...]:
    """Enumerate world isomorphism classes with n events and k observable types."""
    worlds: list[World] = []
    for rel in enumerate_poset_classes(n):
        autos = automorphism_group(n, rel)
        seen_labels: set[tuple[int, ...]] = set()
        for labels in product(range(k), repeat=n):
            rep = label_orbit_representative(n, labels, autos)
            if rep in seen_labels:
                continue
            seen_labels.add(rep)
            worlds.append(World(n=n, k=k, relations=rel, labels=rep))
    worlds.sort(key=lambda w: (w.relations, w.labels))
    return tuple(worlds)


# ---------------------------------------------------------------------------
# Linear extensions, log languages, bitmask coding
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def linear_extensions(n: int, relations: int) -> tuple[tuple[int, ...], ...]:
    pred = [0] * n
    for i in range(n):
        for j in range(n):
            if _has_rel(n, relations, j, i):
                pred[i] |= 1 << j
    full = (1 << n) - 1
    out: list[tuple[int, ...]] = []

    def rec(used: int, seq: list[int]) -> None:
        if used == full:
            out.append(tuple(seq))
            return
        for i in range(n):
            if (used >> i) & 1:
                continue
            if pred[i] & ~used:
                continue
            seq.append(i)
            rec(used | (1 << i), seq)
            seq.pop()

    rec(0, [])
    return tuple(out)


def word_to_index(word: Sequence[int], k: int) -> int:
    idx = 0
    for c in word:
        if not (0 <= c < k):
            raise ValueError("symbol outside alphabet")
        idx = idx * k + int(c)
    return idx


def index_to_word(index: int, n: int, k: int) -> tuple[int, ...]:
    if not (0 <= index < k**n):
        raise ValueError("word index out of range")
    digits = [0] * n
    x = index
    for pos in range(n - 1, -1, -1):
        digits[pos] = x % k
        x //= k
    return tuple(digits)


def word_string(word: Sequence[int | None]) -> str:
    chars: list[str] = []
    for c in word:
        if c is None:
            chars.append("tau")
        else:
            chars.append(ALPHABET[int(c)])
    return "".join(chars)


@lru_cache(maxsize=None)
def language_mask(world: World) -> int:
    """Exact bitmask over Sigma_k^n of all linear-extension label words."""
    if any(c is None or not (0 <= int(c) < world.k) for c in world.labels):
        raise ValueError("language_mask requires fully observed integer labels")
    mask = 0
    for ext in linear_extensions(world.n, world.relations):
        idx = 0
        for e in ext:
            idx = idx * world.k + int(world.labels[e])
        mask |= 1 << idx
    return mask


def language_hex(mask: int) -> str:
    return format(mask, "x")


def hex_to_mask(text: str) -> int:
    return int(text, 16) if text else 0


def language_words(mask: int, n: int, k: int) -> tuple[tuple[int, ...], ...]:
    total = k**n
    if mask < 0 or mask >> total:
        raise ValueError("bitmask has bits outside Sigma_k^n")
    words: list[tuple[int, ...]] = []
    m = mask
    while m:
        lsb = m & -m
        idx = lsb.bit_length() - 1
        words.append(index_to_word(idx, n, k))
        m ^= lsb
    return tuple(words)


def language_strings(mask: int, n: int, k: int) -> list[str]:
    return [word_string(w) for w in language_words(mask, n, k)]


@lru_cache(maxsize=None)
def language_word_count(mask: int) -> int:
    return mask.bit_count()


@lru_cache(maxsize=None)
def language_alphabet_used(mask: int, n: int, k: int) -> tuple[int, ...]:
    used: set[int] = set()
    m = mask
    while m:
        lsb = m & -m
        x = lsb.bit_length() - 1
        m ^= lsb
        for _ in range(n):
            used.add(x % k)
            x //= k
    return tuple(sorted(used))


@lru_cache(maxsize=None)
def language_is_proper(mask: int, n: int, k: int) -> bool:
    """True iff every declared observable type occurs in the language."""
    return language_alphabet_used(mask, n, k) == tuple(range(k))


# ---------------------------------------------------------------------------
# Exact structural properties of a finite causal world
# ---------------------------------------------------------------------------


def _longest_path_levels(n: int, relations: int) -> list[int]:
    """Levels >=0 from minimal elements (exact fixed-point relaxation)."""
    level = [0] * n
    changed = True
    while changed:
        changed = False
        for i in range(n):
            for j in range(n):
                if _has_rel(n, relations, j, i):
                    cand = level[j] + 1
                    if cand > level[i]:
                        level[i] = cand
                        changed = True
    return level


def poset_height(n: int, relations: int) -> int:
    if n == 0:
        return 0
    return max(_longest_path_levels(n, relations)) + 1


def poset_width(n: int, relations: int) -> int:
    best = 0
    for mask in range(1, 1 << n):
        elems = [i for i in range(n) if (mask >> i) & 1]
        ok = True
        for a in range(len(elems)):
            for b in range(a + 1, len(elems)):
                i, j = elems[a], elems[b]
                if _has_rel(n, relations, i, j) or _has_rel(n, relations, j, i):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            best = max(best, len(elems))
    return best


def poset_serial(n: int, relations: int) -> bool:
    for i in range(n):
        for j in range(i + 1, n):
            if not (
                _has_rel(n, relations, i, j) or _has_rel(n, relations, j, i)
            ):
                return False
    return True


def poset_tick_layered(n: int, relations: int) -> bool:
    """Weak-order test: incomparability is transitive on distinct events.

    Equivalent (verified independently in verifier.py) to saying E partitions
    into nonempty antichains T_1,...,T_r with every element of T_i strictly
    before every element of T_j whenever i<j.
    """
    inc = [
        [
            i != j
            and not _has_rel(n, relations, i, j)
            and not _has_rel(n, relations, j, i)
            for j in range(n)
        ]
        for i in range(n)
    ]
    for x in range(n):
        for y in range(n):
            if not inc[x][y]:
                continue
            for z in range(n):
                if z == x or z == y:
                    continue
                if inc[y][z] and not inc[x][z]:
                    return False
    return True


def _covers(n: int, relations: int) -> list[tuple[int, int]]:
    covers: list[tuple[int, int]] = []
    for i in range(n):
        for j in range(n):
            if not _has_rel(n, relations, i, j):
                continue
            if any(
                _has_rel(n, relations, i, k) and _has_rel(n, relations, k, j)
                for k in range(n)
                if k != i and k != j
            ):
                continue
            covers.append((i, j))
    return covers


def _maximal_chains(n: int, relations: int) -> list[tuple[int, ...]]:
    covers = _covers(n, relations)
    succ: dict[int, list[int]] = {i: [] for i in range(n)}
    pred_count = {i: 0 for i in range(n)}
    for i, j in covers:
        succ[i].append(j)
        pred_count[j] += 1
    mins = [i for i in range(n) if pred_count[i] == 0]
    maxs = {i for i in range(n) if not succ[i]}
    chains: list[tuple[int, ...]] = []

    def rec(path: list[int]) -> None:
        last = path[-1]
        if not succ[last]:
            if last in maxs:
                chains.append(tuple(path))
            return
        for nxt in succ[last]:
            path.append(nxt)
            rec(path)
            path.pop()

    for m in mins:
        rec([m])
    return chains


def poset_equigraded(n: int, relations: int) -> bool:
    """All maximal chains (minimal-to-maximal saturated paths) have equal size."""
    if n == 0:
        return True
    chains = _maximal_chains(n, relations)
    return len({len(c) for c in chains}) == 1


def poset_ranked(n: int, relations: int) -> bool:
    """Admits integer rank r: minimal events have rank 0, covers add exactly 1."""
    if n == 0:
        return True
    level = _longest_path_levels(n, relations)
    for i, j in _covers(n, relations):
        if level[j] != level[i] + 1:
            return False
    return True


@lru_cache(maxsize=None)
def poset_properties(n: int, relations: int) -> dict[str, int | bool]:
    return {
        "height": poset_height(n, relations),
        "width": poset_width(n, relations),
        "serial": poset_serial(n, relations),
        "tick_layered": poset_tick_layered(n, relations),
        "equigraded": poset_equigraded(n, relations),
        "ranked": poset_ranked(n, relations),
    }


@lru_cache(maxsize=None)
def world_properties(world: World) -> dict[str, int | bool]:
    return poset_properties(world.n, world.relations)


# ---------------------------------------------------------------------------
# Realization classes and identifiability census
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def enumerate_language_classes(n: int, k: int) -> tuple[tuple[int, tuple[World, ...]], ...]:
    groups: dict[int, list[World]] = {}
    for world in enumerate_world_classes(n, k):
        mask = language_mask(world)
        groups.setdefault(mask, []).append(world)
    return tuple(
        (mask, tuple(sorted(groups[mask], key=lambda w: (w.relations, w.labels))))
        for mask in sorted(groups)
    )


def values_by_language(
    n: int, k: int, prop: str
) -> dict[int, tuple[World, tuple[int | bool, ...]]]:
    out: dict[int, tuple[World, tuple[int | bool, ...]]] = {}
    for mask, worlds in enumerate_language_classes(n, k):
        vals = tuple(sorted({world_properties(w)[prop] for w in worlds}))
        out[mask] = (worlds, vals)
    return out


@lru_cache(maxsize=None)
def _class_property_values(
    n: int, k: int
) -> dict[int, dict[str, tuple[int | bool, ...]]]:
    out: dict[int, dict[str, tuple[int | bool, ...]]] = {}
    for mask, worlds in enumerate_language_classes(n, k):
        out[mask] = {
            prop: tuple(sorted({world_properties(w)[prop] for w in worlds}))
            for prop in PROPERTY_NAMES
        }
    return out


def _fraction_pair(num: int, den: int) -> list[int]:
    if den == 0:
        return [0, 1]
    frac = Fraction(num, den)
    return [frac.numerator, frac.denominator]


def _property_summary(
    classes: Sequence[tuple[int, tuple[World, ...]]], prop: str
) -> dict[str, object]:
    total = len(classes)
    varying = 0
    pinned = 0
    forced_true = 0
    forced_false = 0
    for _mask, worlds in classes:
        vals = {world_properties(w)[prop] for w in worlds}
        if len(vals) > 1:
            varying += 1
        else:
            pinned += 1
            v = next(iter(vals))
            if prop in BOOL_PROPERTIES:
                if v is True:
                    forced_true += 1
                elif v is False:
                    forced_false += 1
    out: dict[str, object] = {
        "type": "bool" if prop in BOOL_PROPERTIES else "int",
        "identifiable_at_setting": varying == 0,
        "varying": varying,
        "pinned": pinned,
        "ambiguity_fraction": _fraction_pair(varying, total),
    }
    if prop in BOOL_PROPERTIES:
        out["forced_true"] = forced_true
        out["forced_false"] = forced_false
        out["mixed"] = varying
    return out


def _interval_gaps(
    classes: Sequence[tuple[int, tuple[World, ...]]], prop: str
) -> int:
    gaps = 0
    for _mask, worlds in classes:
        vals = sorted({int(world_properties(w)[prop]) for w in worlds})
        if vals != list(range(vals[0], vals[-1] + 1)):
            gaps += 1
    return gaps


def _class_table(
    n: int, k: int, classes: Sequence[tuple[int, tuple[World, ...]]]
) -> list[dict[str, object]]:
    table: list[dict[str, object]] = []
    for mask, worlds in sorted(
        classes, key=lambda item: (language_word_count(item[0]), item[0])
    ):
        prop_values: dict[str, list[int | bool]] = {}
        for prop in PROPERTY_NAMES:
            vals = sorted({world_properties(w)[prop] for w in worlds})
            prop_values[prop] = list(vals)
        heights = [int(v) for v in prop_values["height"]]
        widths = [int(v) for v in prop_values["width"]]
        table.append(
            {
                "language_hex": language_hex(mask),
                "word_count": language_word_count(mask),
                "proper": language_is_proper(mask, n, k),
                "realization_count": len(worlds),
                "property_values": prop_values,
                "height_range": [heights[0], heights[-1]],
                "width_range": [widths[0], widths[-1]],
            }
        )
    return table


def census_row(n: int, k: int) -> dict[str, object]:
    """Exhaustive exact identifiability summary for all worlds at fixed (n,k)."""
    classes = enumerate_language_classes(n, k)
    all_worlds = enumerate_world_classes(n, k)
    proper_classes = tuple(
        (mask, worlds)
        for mask, worlds in classes
        if language_is_proper(mask, n, k)
    )
    size_hist: dict[str, int] = {}
    for mask, worlds in classes:
        key = str(len(worlds))
        size_hist[key] = size_hist.get(key, 0) + 1
    word_count_hist: dict[str, int] = {}
    for mask, _worlds in classes:
        key = str(language_word_count(mask))
        word_count_hist[key] = word_count_hist.get(key, 0) + 1
    row: dict[str, object] = {
        "n": n,
        "k": k,
        "poset_classes": len(enumerate_poset_classes(n)),
        "world_classes": len(all_worlds),
        "language_classes": len(classes),
        "proper_language_classes": len(proper_classes),
        "singleton_language_classes": size_hist.get("1", 0),
        "max_realization_class_size": max((len(w) for _m, w in classes), default=0),
        "realization_class_size_histogram": dict(sorted(size_hist.items(), key=lambda kv: int(kv[0]))),
        "language_size_histogram": dict(sorted(word_count_hist.items(), key=lambda kv: int(kv[0]))),
        "properties": {
            prop: _property_summary(classes, prop) for prop in PROPERTY_NAMES
        },
        "proper_properties": {
            prop: _property_summary(proper_classes, prop) for prop in PROPERTY_NAMES
        },
        "height_interval_gaps": _interval_gaps(classes, "height"),
        "width_interval_gaps": _interval_gaps(classes, "width"),
    }
    if len(classes) <= CLASS_TABLE_MAX_CLASSES:
        row["class_table"] = _class_table(n, k, classes)
    return row


# ---------------------------------------------------------------------------
# Trace-level independence / dependence audit
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def _pair_swap_table(n: int, k: int) -> dict[tuple[int, int], tuple[tuple[int, int], ...]]:
    """For each distinct type pair, all (word index, swapped index) adjacencies."""
    table: dict[tuple[int, int], list[tuple[int, int]]] = {}
    for idx in range(k**n):
        w = index_to_word(idx, n, k)
        for pos in range(n - 1):
            a, b = w[pos], w[pos + 1]
            if a == b:
                continue
            swapped = list(w)
            swapped[pos], swapped[pos + 1] = swapped[pos + 1], swapped[pos]
            sidx = word_to_index(swapped, k)
            key = (a, b) if a < b else (b, a)
            table.setdefault(key, []).append((idx, sidx))
    return {key: tuple(vals) for key, vals in sorted(table.items())}


@lru_cache(maxsize=None)
def swap_invariance_pairs(mask: int, n: int, k: int) -> tuple[tuple[int, int], ...]:
    """Largest adjacent-swap invariance relation I_L on distinct type pairs.

    (a,b) in I_L iff for every word w in Sigma_k^n, swapping any adjacent
    occurrence of a and b preserves membership in L.  Since w ranges over all
    length-n words, this checks every context u,v with |u|+|v| = n-2.
    """
    table = _pair_swap_table(n, k)
    indep: list[tuple[int, int]] = []
    for a in range(k):
        for b in range(a + 1, k):
            ok = True
            for idx, sidx in table.get((a, b), ()):
                if ((mask >> idx) & 1) != ((mask >> sidx) & 1):
                    ok = False
                    break
            if ok:
                indep.append((a, b))
    return tuple(indep)


@lru_cache(maxsize=None)
def dependence_pairs_from_language(
    mask: int, n: int, k: int
) -> tuple[tuple[int, int], ...]:
    """Unordered distinct type pairs not in I_L."""
    indep = set(swap_invariance_pairs(mask, n, k))
    return tuple(
        (a, b) for a in range(k) for b in range(a + 1, k) if (a, b) not in indep
    )


@lru_cache(maxsize=None)
def trace_closed(mask: int, n: int, k: int) -> bool:
    """Verify L is closed under swaps of adjacent pairs in I_L."""
    table = _pair_swap_table(n, k)
    for a, b in swap_invariance_pairs(mask, n, k):
        for idx, sidx in table.get((a, b), ()):
            if ((mask >> idx) & 1) and not ((mask >> sidx) & 1):
                return False
    return True


def event_comparable_type_pairs(world: World) -> tuple[tuple[int, int], ...]:
    """Distinct observable types with at least one causally comparable pair."""
    labels = [int(c) for c in world.labels]
    pairs: set[tuple[int, int]] = set()
    for i in range(world.n):
        for j in range(world.n):
            if i == j:
                continue
            if _has_rel(world.n, world.relations, i, j):
                a, b = labels[i], labels[j]
                if a != b:
                    pairs.add((min(a, b), max(a, b)))
    return tuple(sorted(pairs))


def dependence_audit_row(n: int, k: int) -> dict[str, object]:
    classes = enumerate_language_classes(n, k)
    trace_violations = 0
    event_not_in_dep = 0
    dep_not_event = 0
    records = 0
    for mask, worlds in classes:
        if not trace_closed(mask, n, k):
            trace_violations += 1
        dep = set(dependence_pairs_from_language(mask, n, k))
        for w in worlds:
            records += 1
            ev = set(event_comparable_type_pairs(w))
            if ev - dep:
                event_not_in_dep += 1
            if dep - ev:
                dep_not_event += 1
    return {
        "n": n,
        "k": k,
        "language_classes_checked": len(classes),
        "world_records_checked": records,
        "trace_closure_violations": trace_violations,
        "event_comparability_not_in_language_dependence": event_not_in_dep,
        "language_dependence_not_in_event_comparability": dep_not_event,
    }


# ---------------------------------------------------------------------------
# Simple strict-order recovery from an injective-label language
# ---------------------------------------------------------------------------


def recover_order_from_injective_language(
    words: Sequence[Sequence[int]], n: int
) -> tuple[tuple[int, int], ...]:
    """With n distinct event types, x<y iff x precedes y in every log word."""
    if not words:
        raise ValueError("empty language")
    positions = []
    for w in words:
        pos = [0] * n
        for i, c in enumerate(w):
            pos[int(c)] = i
        positions.append(pos)
    pairs: list[tuple[int, int]] = []
    for a in range(n):
        for b in range(n):
            if a == b:
                continue
            if all(pos[a] < pos[b] for pos in positions):
                pairs.append((a, b))
    return tuple(pairs)


def unique_label_experiment(n_max: int = 5) -> dict[str, object]:
    """Exact verification of injective-label recovery for n=1..n_max."""
    rows: list[dict[str, object]] = []
    for n in range(1, n_max + 1):
        worlds: list[World] = []
        for rel in enumerate_poset_classes(n):
            autos = automorphism_group(n, rel)
            seen: set[tuple[int, ...]] = set()
            for labels in permutations(range(n)):
                rep = label_orbit_representative(n, labels, autos)
                if rep in seen:
                    continue
                seen.add(rep)
                worlds.append(World(n=n, k=n, relations=rel, labels=rep))
        worlds.sort(key=lambda w: (w.relations, w.labels))
        groups: dict[int, list[World]] = {}
        for w in worlds:
            groups.setdefault(language_mask(w), []).append(w)
        all_singleton = all(len(v) == 1 for v in groups.values())
        recovery_ok = 0
        for w in worlds:
            mask = language_mask(w)
            words = language_words(mask, n, n)
            rec_label_pairs = recover_order_from_injective_language(words, n)
            inv = {int(lab): i for i, lab in enumerate(w.labels)}
            rec_event_pairs = tuple(
                sorted((inv[a], inv[b]) for a, b in rec_label_pairs)
            )
            if rec_event_pairs == relation_pairs(n, w.relations):
                recovery_ok += 1
        rows.append(
            {
                "n": n,
                "world_classes": len(worlds),
                "language_classes": len(groups),
                "all_realization_classes_singleton": all_singleton,
                "recovery_checks": len(worlds),
                "recovery_ok": recovery_ok,
                "sample_world": world_record(worlds[-1]) if worlds else None,
            }
        )
    return {
        "n_max": n_max,
        "injective_condition": "labels are a permutation of 0..n-1 (all n types occur once)",
        "rows": rows,
        "all_singleton": all(r["all_realization_classes_singleton"] for r in rows),
        "all_recovered": all(r["recovery_ok"] == r["recovery_checks"] for r in rows),
    }


# ---------------------------------------------------------------------------
# Certificate records and witness selection
# ---------------------------------------------------------------------------


def world_record(world: World) -> dict[str, object]:
    mask = language_mask(world)
    return {
        "n": world.n,
        "k": world.k,
        "labels": list(world.labels),
        "relations": [list(p) for p in relation_pairs(world.n, world.relations)],
        "properties": dict(world_properties(world)),
        "language": language_strings(mask, world.n, world.k),
        "language_hex": language_hex(mask),
    }


def _candidate_classes(require_proper: bool = True, k_filter: int | None = None):
    for n in N_GRID:
        for k in K_GRID:
            if k_filter is not None and k != k_filter:
                continue
            for mask, worlds in enumerate_language_classes(n, k):
                proper = language_is_proper(mask, n, k)
                if require_proper and (k < 2 or not proper):
                    continue
                yield n, k, mask, worlds, proper


def _find_class(
    prop: str,
    mode: str,
    *,
    require_proper: bool = True,
    k_filter: int | None = None,
    nontrivial_realizations: bool = False,
) -> tuple[int, int, int, tuple[World, ...]] | None:
    candidates: list[tuple[tuple[int, int, int, int, int], int, int, int, tuple[World, ...]]] = []
    for n, k, mask, worlds, _proper in _candidate_classes(require_proper, k_filter):
        vals = set(_class_property_values(n, k)[mask][prop])
        if mode == "ambiguous":
            if len(vals) <= 1:
                continue
        elif mode == "forced_false":
            if vals != {False}:
                continue
        elif mode == "pinned_true":
            if vals != {True}:
                continue
        else:
            raise ValueError(f"unknown mode {mode}")
        if nontrivial_realizations and len(worlds) <= 1:
            continue
        key = (n, k, language_word_count(mask), len(worlds), mask)
        candidates.append((key, n, k, mask, worlds))
    if not candidates:
        return None
    candidates.sort(key=lambda row: row[0])
    _key, n, k, mask, worlds = candidates[0]
    return n, k, mask, worlds


def _witness_payload(
    claim: str,
    prop: str,
    n: int,
    k: int,
    mask: int,
    worlds: tuple[World, ...],
    selection: str,
    max_listed: int = 8,
) -> dict[str, object]:
    vals = sorted({world_properties(w)[prop] for w in worlds})
    if len(worlds) <= max_listed:
        listed = list(worlds)
        all_listed = True
    else:
        if prop in BOOL_PROPERTIES:
            lo = next(w for w in worlds if world_properties(w)[prop] is False)
            hi = next(w for w in worlds if world_properties(w)[prop] is True)
        else:
            lo_val, hi_val = vals[0], vals[-1]
            lo = next(w for w in worlds if world_properties(w)[prop] == lo_val)
            hi = next(w for w in worlds if world_properties(w)[prop] == hi_val)
        listed = [lo, hi]
        all_listed = False
    return {
        "claim": claim,
        "property": prop,
        "selection": selection,
        "n": n,
        "k": k,
        "language": language_strings(mask, n, k),
        "language_hex": language_hex(mask),
        "realization_count": len(worlds),
        "all_values": vals,
        "witness_worlds": [world_record(w) for w in listed],
        "all_realizations_listed": all_listed,
    }


def select_witnesses() -> dict[str, object]:
    """Minimal proper-alphabet certificates for all claims used in the report."""
    out: dict[str, object] = {}

    for prop in ("height", "width", "serial"):
        found = _find_class(prop, "ambiguous", require_proper=True)
        if found:
            n, k, mask, worlds = found
            out[f"{prop}_ambiguous_proper"] = _witness_payload(
                "nonidentifiable",
                prop,
                n,
                k,
                mask,
                worlds,
                "minimal n, k, word_count, realization_count, mask among proper-alphabet ambiguous classes",
            )

    found = _find_class("tick_layered", "ambiguous", require_proper=True)
    if found:
        n, k, mask, worlds = found
        out["tick_layered_ambiguous_proper"] = _witness_payload(
            "nonidentifiable",
            "tick_layered",
            n,
            k,
            mask,
            worlds,
            "minimal proper-alphabet language admitting both tick-layered and non-tick-layered realizations",
        )

    found = _find_class("tick_layered", "forced_false", require_proper=True)
    if found:
        n, k, mask, worlds = found
        out["tick_layered_forced_false_proper"] = _witness_payload(
            "forced_false",
            "tick_layered",
            n,
            k,
            mask,
            worlds,
            "minimal n proper-alphabet language with no tick-layered realization",
        )

    found = _find_class(
        "tick_layered", "forced_false", require_proper=True, k_filter=2
    )
    if found:
        n, k, mask, worlds = found
        out["tick_layered_forced_false_binary"] = _witness_payload(
            "forced_false",
            "tick_layered",
            n,
            k,
            mask,
            worlds,
            "minimal binary-alphabet language with no tick-layered realization",
        )

    found = _find_class(
        "tick_layered",
        "pinned_true",
        require_proper=True,
        nontrivial_realizations=True,
    )
    if found:
        n, k, mask, worlds = found
        out["tick_layered_pinned_true_proper"] = _witness_payload(
            "forced_true",
            "tick_layered",
            n,
            k,
            mask,
            worlds,
            "minimal proper-alphabet ambiguous language whose realizations are all tick-layered",
        )

    for prop in ("equigraded", "ranked"):
        found = _find_class(prop, "ambiguous", require_proper=True)
        if found:
            n, k, mask, worlds = found
            out[f"{prop}_ambiguous_proper"] = _witness_payload(
                "nonidentifiable",
                prop,
                n,
                k,
                mask,
                worlds,
                "minimal proper-alphabet ambiguous class",
            )
        found = _find_class(prop, "forced_false", require_proper=True)
        if found:
            n, k, mask, worlds = found
            out[f"{prop}_forced_false_proper"] = _witness_payload(
                "forced_false",
                prop,
                n,
                k,
                mask,
                worlds,
                "minimal proper-alphabet language with no realization having the property",
            )

    # Partial positive identifiability: height pinned while width varies.
    candidates = []
    for n, k, mask, worlds, _proper in _candidate_classes(require_proper=True):
        vals = _class_property_values(n, k)[mask]
        hvals = set(vals["height"])
        wvals = set(vals["width"])
        if len(hvals) == 1 and len(wvals) > 1 and len(worlds) > 1:
            key = (n, k, language_word_count(mask), len(worlds), mask)
            candidates.append((key, n, k, mask, worlds))
    if candidates:
        candidates.sort(key=lambda row: row[0])
        _key, n, k, mask, worlds = candidates[0]
        out["height_pinned_width_ambiguous_proper"] = {
            "claim": "partial_identifiability",
            "property": "height",
            "selection": "minimal proper-alphabet language with height constant and width varying",
            "n": n,
            "k": k,
            "language": language_strings(mask, n, k),
            "language_hex": language_hex(mask),
            "realization_count": len(worlds),
            "height_values": sorted({int(world_properties(w)["height"]) for w in worlds}),
            "width_values": sorted({int(world_properties(w)["width"]) for w in worlds}),
            "witness_worlds": [world_record(w) for w in worlds],
            "all_realizations_listed": True,
        }

    # Dependence gap example: event-comparable types missed by I_L.
    dep_candidates = []
    for n, k, mask, worlds, proper in _candidate_classes(require_proper=True):
        dep = set(dependence_pairs_from_language(mask, n, k))
        for w in worlds:
            ev = set(event_comparable_type_pairs(w))
            if ev - dep:
                key = (n, k, language_word_count(mask), len(worlds), mask)
                dep_candidates.append((key, n, k, mask, worlds, w, dep, ev))
                break
    if dep_candidates:
        dep_candidates.sort(key=lambda row: row[0])
        _key, n, k, mask, worlds, w, dep, ev = dep_candidates[0]
        out["dependence_gap_injective_chain"] = {
            "claim": "language_dependence_strictly_weaker_than_event_comparability",
            "property": "dependence",
            "selection": "minimal proper-alphabet world where some comparable type pair is in I_L",
            "n": n,
            "k": k,
            "language": language_strings(mask, n, k),
            "language_hex": language_hex(mask),
            "independence_pairs": [list(p) for p in swap_invariance_pairs(mask, n, k)],
            "language_dependence_pairs": [list(p) for p in sorted(dep)],
            "event_comparable_type_pairs": [list(p) for p in sorted(ev)],
            "realization_count": len(worlds),
            "witness_worlds": [world_record(w)],
        }

    return out


# ---------------------------------------------------------------------------
# Silent-event extension: unobserved internal events
# ---------------------------------------------------------------------------


def projected_language_strings(
    n: int, relations: int, labels: Sequence[int | None]
) -> list[str]:
    """Linear-extension words with silent (None) events deleted."""
    out: set[str] = set()
    for ext in linear_extensions(n, relations):
        word = [labels[e] for e in ext if labels[e] is not None]
        out.add(word_string(word))
    return sorted(out)


def _silent_base() -> World:
    return World(n=2, k=2, relations=encode_relation_pairs(2, [(0, 1)]), labels=(0, 1))


def silent_extension_experiment(max_silent: int = 4) -> dict[str, object]:
    """Exact certificates on adding unobserved (silent) internal events.

    Family 1 (chain prelude): m silent events ordered before the observed chain
    0<1.  Projected language is always {ab}, while height = 2 + m, unbounded.

    Family 2 (antichain extension): m silent events completely incomparable to
    the observed chain and to each other.  Projected language is always {ab},
    while width = m + 1, unbounded, and tick_layered flips from True (m=0) to
    False (m >= 1).
    """
    base = _silent_base()
    base_mask = language_mask(base)
    base_language = language_strings(base_mask, 2, 2)

    chain_rows: list[dict[str, object]] = []
    antichain_rows: list[dict[str, object]] = []

    for m in range(0, max_silent + 1):
        # --- chain prelude ---
        n_chain = 2 + m
        chain_order = [f"s{i}" for i in range(m)] + ["0", "1"]
        idx = {name: i for i, name in enumerate(chain_order)}
        edges = [
            (idx[chain_order[a]], idx[chain_order[b]])
            for a in range(len(chain_order))
            for b in range(a + 1, len(chain_order))
        ]
        rel_chain = transitive_closure_from_edges(n_chain, edges)
        labels_chain: list[int | None] = [SILENT] * m + [0, 1]
        proj_chain = projected_language_strings(n_chain, rel_chain, labels_chain)
        props_chain = poset_properties(n_chain, rel_chain)
        chain_rows.append(
            {
                "m": m,
                "n_with_silent": n_chain,
                "labels": ["tau"] * m + ["a", "b"],
                "relations": [list(p) for p in relation_pairs(n_chain, rel_chain)],
                "projected_language": proj_chain,
                "projected_equals_base": proj_chain == base_language,
                "properties_including_silent": props_chain,
                "claimed_height_equals_2_plus_m": props_chain["height"] == 2 + m,
            }
        )

        # --- antichain extension: observed chain 0<1 plus m isolated silent ---
        n_anti = 2 + m
        rel_anti = encode_relation_pairs(n_anti, [(0, 1)])
        labels_anti: list[int | None] = [0, 1] + [SILENT] * m
        proj_anti = projected_language_strings(n_anti, rel_anti, labels_anti)
        props_anti = poset_properties(n_anti, rel_anti)
        antichain_rows.append(
            {
                "m": m,
                "n_with_silent": n_anti,
                "labels": ["a", "b"] + ["tau"] * m,
                "relations": [list(p) for p in relation_pairs(n_anti, rel_anti)],
                "projected_language": proj_anti,
                "projected_equals_base": proj_anti == base_language,
                "properties_including_silent": props_anti,
                "claimed_width_equals_m_plus_1": props_anti["width"] == m + 1,
                "claimed_tick_false_for_m_ge_1": (
                    props_anti["tick_layered"] is (m == 0)
                ),
            }
        )

    return {
        "base_world": world_record(base),
        "base_language": base_language,
        "max_silent": max_silent,
        "chain_prelude": {
            "claim": "fixed projected log language supports unbounded causal depth via silent chain",
            "rows": chain_rows,
            "languages_all_equal_base": all(
                r["projected_equals_base"] for r in chain_rows
            ),
            "heights": [r["properties_including_silent"]["height"] for r in chain_rows],
            "widths": [r["properties_including_silent"]["width"] for r in chain_rows],
        },
        "antichain_extension": {
            "claim": "fixed projected log language supports unbounded width and non-tick worlds via silent incomparable events",
            "rows": antichain_rows,
            "languages_all_equal_base": all(
                r["projected_equals_base"] for r in antichain_rows
            ),
            "heights": [r["properties_including_silent"]["height"] for r in antichain_rows],
            "widths": [r["properties_including_silent"]["width"] for r in antichain_rows],
            "tick_layered": [r["properties_including_silent"]["tick_layered"] for r in antichain_rows],
        },
    }


# ---------------------------------------------------------------------------
# Full experiment payload builder
# ---------------------------------------------------------------------------


def build_results() -> dict[str, object]:
    census_rows = [census_row(n, k) for n in N_GRID for k in K_GRID]
    dep_rows = [dependence_audit_row(n, k) for n in N_GRID for k in K_GRID]
    witnesses = select_witnesses()
    unique = unique_label_experiment(n_max=5)
    silent = silent_extension_experiment(max_silent=4)

    # Global aggregate over all proper-alphabet language classes in the grid.
    global_prop: dict[str, dict[str, int | list[int]]] = {}
    total_languages = 0
    total_proper = 0
    for row in census_rows:
        total_languages += int(row["language_classes"])
        total_proper += int(row["proper_language_classes"])
        per_prop = row["properties"]
        assert isinstance(per_prop, dict)
        for prop in PROPERTY_NAMES:
            stats = per_prop[prop]
            assert isinstance(stats, dict)
            agg = global_prop.setdefault(
                prop,
                {
                    "varying": 0,
                    "pinned": 0,
                    "forced_true": 0,
                    "forced_false": 0,
                    "classes": 0,
                },
            )
            agg["varying"] += int(stats["varying"])
            agg["pinned"] += int(stats["pinned"])
            agg["classes"] += int(row["language_classes"])
            if prop in BOOL_PROPERTIES:
                agg["forced_true"] += int(stats["forced_true"])
                agg["forced_false"] += int(stats["forced_false"])
    for prop, agg in global_prop.items():
        agg["ambiguity_fraction"] = _fraction_pair(int(agg["varying"]), int(agg["classes"]))

    check_count = (
        len(census_rows) * len(PROPERTY_NAMES)
        + len(witnesses)
        + len(dep_rows)
        + 3
    )

    return {
        "lab": "nstc_inaugural_exact_lab",
        "version": "1.0",
        "question": "Finite event-log identifiability/interchangeability of causal worlds",
        "conventions": {
            "arithmetic": "exact integers, bitmasks, and reduced Fractions; no floats",
            "world": "finite strict partial order (transitively closed bitmask) with total observable type map",
            "observation": "finite log language = set of type words of all linear extensions",
            "world_equality": "up to type-preserving poset isomorphism (orbit canonical representatives)",
            "tick_layered": "weak order: incomparability transitive; equivalently ordinal sum of antichains (global layered tick clock specialization)",
            "equigraded": "all maximal chains from a minimal to a maximal event have equal cardinality",
            "ranked": "integer rank with minimal events rank 0 and every cover increasing rank by exactly 1",
            "identifiable_at_setting": "property constant on every language realization class at fixed (n,k), decided by exhaustive enumeration",
            "proper_language": "every declared observable type occurs in the language",
            "no_float_rule": "all numeric fields are JSON integers or exact [numerator,denominator] pairs",
            "silent_extension": "tau events are unobservable and deleted from projected linear-extension words",
        },
        "parameters": {
            "n_grid": list(N_GRID),
            "k_grid": list(K_GRID),
            "properties": list(PROPERTY_NAMES),
            "unique_label_n_max": 5,
            "silent_max_m": 4,
            "class_table_max_classes": CLASS_TABLE_MAX_CLASSES,
        },
        "experiments": {
            "identifiability_census": {
                "rows": census_rows,
                "global_aggregate": global_prop,
                "global_totals": {
                    "language_classes_all_rows": total_languages,
                    "proper_language_classes_all_rows": total_proper,
                },
                "witnesses": witnesses,
            },
            "unique_label_recovery": unique,
            "dependence_audit": {
                "rows": dep_rows,
                "total_world_records_checked": sum(
                    int(r["world_records_checked"]) for r in dep_rows
                ),
                "total_trace_closure_violations": sum(
                    int(r["trace_closure_violations"]) for r in dep_rows
                ),
                "total_event_comparability_not_in_dependence": sum(
                    int(r["event_comparability_not_in_language_dependence"])
                    for r in dep_rows
                ),
                "total_dependence_not_in_event_comparability": sum(
                    int(r["language_dependence_not_in_event_comparability"])
                    for r in dep_rows
                ),
                "minimal_gap_witness": witnesses.get("dependence_gap_injective_chain"),
            },
            "silent_extension": silent,
        },
        "summary": {
            "check_count": check_count,
            "census_rows": len(census_rows),
            "witness_count": len(witnesses),
            "global_aggregate": global_prop,
        },
    }


__all__ = [
    "World",
    "N_GRID",
    "K_GRID",
    "PROPERTY_NAMES",
    "BOOL_PROPERTIES",
    "ALPHABET",
    "SILENT",
    "build_results",
    "census_row",
    "enumerate_world_classes",
    "enumerate_language_classes",
    "language_mask",
    "world_properties",
    "world_record",
    "select_witnesses",
    "unique_label_experiment",
    "dependence_audit_row",
    "silent_extension_experiment",
    "swap_invariance_pairs",
    "trace_closed",
    "event_comparable_type_pairs",
    "recover_order_from_injective_language",
]
