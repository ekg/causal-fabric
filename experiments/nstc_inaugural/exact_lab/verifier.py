"""Independent replay verifier for the NSTC exact_lab results.

This module intentionally does NOT import core.py.  It re-derives the finite
model from the definitions using separate algorithms:
  * linear extensions by brute itertools.permutations,
  * height/width by brute subsets,
  * tick_layered by direct ordered-partition search (ordinal sum of antichains),
  * equigraded by brute maximal-chain subset enumeration,
  * ranked by brute rank-assignment search,
  * world isomorphism classes by canonicalization under full permutations,
  * language swap invariance by a direct scan over Sigma_k^n.

`verify_results(payload)` returns {"ok": bool, "errors": [...], "stats": {...}}.
All checks use exact integers/strings/bools only; floats anywhere are rejected.
"""

from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product
from typing import Any, Iterable, Sequence

EXPECTED_PROPERTIES = (
    "height",
    "width",
    "serial",
    "tick_layered",
    "equigraded",
    "ranked",
)
BOOL_PROPS = {"serial", "tick_layered", "equigraded", "ranked"}
ALPHABET = "abcdefghijklmnopqrstuvwxyz"


# ---------------------------------------------------------------------------
# Basic exact helpers
# ---------------------------------------------------------------------------


def _err(errors: list[str], code: str, msg: str) -> None:
    errors.append(f"{code}: {msg}")


def _check_no_floats(obj: Any, path: str = "$") -> list[str]:
    bad: list[str] = []
    if isinstance(obj, float):
        bad.append(path)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            bad.extend(_check_no_floats(v, f"{path}.{k}"))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            bad.extend(_check_no_floats(v, f"{path}[{i}]"))
    return bad


def parse_relation_pairs(n: int, raw: Sequence[Sequence[int]]) -> tuple[tuple[int, int], ...]:
    pairs: list[tuple[int, int]] = []
    for item in raw:
        if len(item) != 2:
            raise ValueError("relation entry is not a pair")
        i, j = int(item[0]), int(item[1])
        if not (0 <= i < n and 0 <= j < n):
            raise ValueError(f"relation endpoint out of range: {(i, j)}")
        pairs.append((i, j))
    if len(set(pairs)) != len(pairs):
        raise ValueError("duplicate relation pair")
    return tuple(sorted(pairs))


def validate_strict_poset_pairs(n: int, pairs: Sequence[tuple[int, int]]) -> list[str]:
    """Independent strict-poset validation from raw pair list."""
    errs: list[str] = []
    pset = set(pairs)
    for i in range(n):
        if (i, i) in pset:
            errs.append(f"reflexive ({i},{i})")
    # asymmetry and transitivity
    for i, j in pairs:
        if (j, i) in pset:
            errs.append(f"asymmetric ({i},{j})/{(j,i)}")
        for l in range(n):
            if (j, l) in pset and (i, l) not in pset:
                errs.append(f"nontransitive ({i},{j}),({j},{l})->({i},{l})")
    return errs


@lru_cache(maxsize=None)
def le_bruteforce(n: int, pairs: tuple[tuple[int, int], ...]) -> tuple[tuple[int, ...], ...]:
    """All linear extensions via brute permutations."""
    out: list[tuple[int, ...]] = []
    for perm in permutations(range(n)):
        pos = [0] * n
        for idx, ev in enumerate(perm):
            pos[ev] = idx
        if all(pos[i] < pos[j] for i, j in pairs):
            out.append(perm)
    return tuple(out)


def word_to_index_verify(word: Sequence[int], k: int) -> int:
    idx = 0
    for c in word:
        idx = idx * k + int(c)
    return idx


def index_to_word_verify(idx: int, n: int, k: int) -> tuple[int, ...]:
    w = [0] * n
    x = idx
    for pos in range(n - 1, -1, -1):
        w[pos] = x % k
        x //= k
    return tuple(w)


def language_mask_from_pairs(
    n: int, pairs: tuple[tuple[int, int], ...], labels: Sequence[int], k: int
) -> int:
    mask = 0
    for ext in le_bruteforce(n, pairs):
        mask |= 1 << word_to_index_verify([labels[e] for e in ext], k)
    return mask


def language_words_from_mask(mask: int, n: int, k: int) -> list[str]:
    words: list[str] = []
    m = mask
    while m:
        lsb = m & -m
        idx = lsb.bit_length() - 1
        m ^= lsb
        w = index_to_word_verify(idx, n, k)
        words.append("".join(ALPHABET[c] for c in w))
    return sorted(words)


# ---------------------------------------------------------------------------
# Independent brute-force structural properties of a poset
# ---------------------------------------------------------------------------


def _comparable(pairs_set: set[tuple[int, int]], i: int, j: int) -> bool:
    return (i, j) in pairs_set or (j, i) in pairs_set


def prop_height(n: int, pairs: tuple[tuple[int, int], ...]) -> int:
    pset = set(pairs)
    best = 0
    for r in range(1, n + 1):
        for subset in combinations(range(n), r):
            if all(
                _comparable(pset, a, b) for a, b in combinations(subset, 2)
            ):
                best = max(best, r)
    return best


def prop_width(n: int, pairs: tuple[tuple[int, int], ...]) -> int:
    pset = set(pairs)
    best = 0
    for r in range(1, n + 1):
        for subset in combinations(range(n), r):
            if all(
                not _comparable(pset, a, b) for a, b in combinations(subset, 2)
            ):
                best = max(best, r)
    return best


def prop_serial(n: int, pairs: tuple[tuple[int, int], ...]) -> bool:
    pset = set(pairs)
    return all(_comparable(pset, i, j) for i in range(n) for j in range(i + 1, n))


def prop_tick_direct(n: int, pairs: tuple[tuple[int, int], ...]) -> bool:
    """Direct search for an ordered partition into antichain ticks.

    Every element of an earlier tick must be strictly below every element of a
    later tick.  Independent of the incomparability-transitivity formulation.
    """
    pset = set(pairs)

    def ordered_partitions(seq: tuple[int, ...]):
        if not seq:
            yield ()
            return
        first, rest = seq[0], seq[1:]
        for r in range(len(rest) + 1):
            for comb in combinations(rest, r):
                block = (first,) + comb
                remaining = tuple(x for x in rest if x not in comb)
                for tail in ordered_partitions(remaining):
                    yield (block,) + tail

    for part in ordered_partitions(tuple(range(n))):
        ok = True
        for bi, block in enumerate(part):
            for a, b in combinations(block, 2):
                if _comparable(pset, a, b):
                    ok = False
                    break
            if not ok:
                break
            for bj in range(bi + 1, len(part)):
                for x in block:
                    for y in part[bj]:
                        if (x, y) not in pset:
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            return True
    return False


def prop_tick_via_incomparability(n: int, pairs: tuple[tuple[int, int], ...]) -> bool:
    pset = set(pairs)
    inc = [
        [i != j and not _comparable(pset, i, j) for j in range(n)]
        for i in range(n)
    ]
    for x in range(n):
        for y in range(n):
            if not inc[x][y]:
                continue
            for z in range(n):
                if z in (x, y):
                    continue
                if inc[y][z] and not inc[x][z]:
                    return False
    return True


def _maximal_chains_brute(n: int, pairs: tuple[tuple[int, int], ...]) -> list[tuple[int, ...]]:
    """All inclusion-maximal chain subsets, via brute chains and extension test."""
    pset = set(pairs)
    chains: list[frozenset[int]] = []
    for r in range(1, n + 1):
        for subset in combinations(range(n), r):
            s = frozenset(subset)
            if all(_comparable(pset, a, b) for a, b in combinations(subset, 2)):
                # maximal iff no outside element can be added and remain a chain
                maximal = True
                for x in range(n):
                    if x in s:
                        continue
                    if all(_comparable(pset, x, y) for y in s):
                        maximal = False
                        break
                if maximal:
                    chains.append(s)
    # order each chain by the poset (all pairs comparable => total)
    out: list[tuple[int, ...]] = []
    for s in chains:
        elems = list(s)
        elems.sort(key=lambda e: sum(1 for y in elems if (y, e) in pset))
        out.append(tuple(elems))
    return out


def prop_equigraded(n: int, pairs: tuple[tuple[int, int], ...]) -> bool:
    chains = _maximal_chains_brute(n, pairs)
    return len({len(c) for c in chains}) == 1


def prop_ranked_brute(n: int, pairs: tuple[tuple[int, int], ...]) -> bool:
    """Brute-force search for integer rank function (minimal=0, covers +1)."""
    pset = set(pairs)
    # covers
    covers: list[tuple[int, int]] = []
    for i, j in pairs:
        if not any((i, k) in pset and (k, j) in pset for k in range(n) if k not in (i, j)):
            covers.append((i, j))
    minimal = [i for i in range(n) if not any((j, i) in pset for j in range(n))]
    free = [i for i in range(n) if i not in minimal]
    # assign ranks 0..n-1 to non-minimal; minimal fixed 0
    for assignment in product(range(n), repeat=len(free)):
        rank = [0] * n
        for i, r in zip(free, assignment):
            rank[i] = r
        if all(rank[j] == rank[i] + 1 for i, j in covers):
            return True
    return False


def brute_properties(n: int, pairs: tuple[tuple[int, int], ...]) -> dict[str, Any]:
    return {
        "height": prop_height(n, pairs),
        "width": prop_width(n, pairs),
        "serial": prop_serial(n, pairs),
        "tick_layered": prop_tick_direct(n, pairs),
        "equigraded": prop_equigraded(n, pairs),
        "ranked": prop_ranked_brute(n, pairs),
    }


# ---------------------------------------------------------------------------
# Independent poset / world / language enumeration
# ---------------------------------------------------------------------------


def _transform_pairs(
    pairs: tuple[tuple[int, int], ...], perm: Sequence[int]
) -> tuple[tuple[int, int], ...]:
    return tuple(sorted((perm[i], perm[j]) for i, j in pairs))


def _cache_key_pairs(pairs: Iterable[tuple[int, int]]) -> tuple[tuple[int, int], ...]:
    return tuple(sorted(pairs))


@lru_cache(maxsize=None)
def poset_classes(n: int) -> tuple[tuple[tuple[int, int], ...], ...]:
    """All poset isomorphism classes as canonical pair tuples."""
    raw: set[tuple[tuple[int, int], ...]] = set()
    base_pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    for mask in range(1 << len(base_pairs)):
        reach = [[False] * n for _ in range(n)]
        for idx, (i, j) in enumerate(base_pairs):
            if (mask >> idx) & 1:
                reach[i][j] = True
        for m in range(n):
            for i in range(n):
                if reach[i][m]:
                    for j in range(n):
                        if reach[m][j]:
                            reach[i][j] = True
        pairs = tuple(sorted((i, j) for i in range(n) for j in range(n) if reach[i][j]))
        raw.add(pairs)
    canon: set[tuple[tuple[int, int], ...]] = set()
    for pairs in raw:
        best = None
        for perm in permutations(range(n)):
            transformed = _transform_pairs(pairs, perm)
            if best is None or transformed < best:
                best = transformed
        assert best is not None
        canon.add(best)
    return tuple(sorted(canon))


@lru_cache(maxsize=None)
def automorphisms_of_poset(
    n: int, pairs: tuple[tuple[int, int], ...]
) -> tuple[tuple[int, ...], ...]:
    pset = set(pairs)
    autos: list[tuple[int, ...]] = []
    for perm in permutations(range(n)):
        ok = True
        for i in range(n):
            for j in range(n):
                if ((i, j) in pset) != ((perm[i], perm[j]) in pset):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            autos.append(perm)
    return tuple(autos)


def _label_orbit_rep(
    n: int, labels: Sequence[int], autos: Sequence[Sequence[int]]
) -> tuple[int, ...]:
    best = None
    for perm in autos:
        out = [0] * n
        for i in range(n):
            out[perm[i]] = labels[i]
        t = tuple(out)
        if best is None or t < best:
            best = t
    assert best is not None
    return best


def world_iso_key(
    n: int, pairs: tuple[tuple[int, int], ...], labels: Sequence[int | None]
) -> tuple[tuple[tuple[int, int], ...], tuple[int | None, ...]]:
    """Canonical key of a world under all permutations (for witness comparison)."""
    best = None
    for perm in permutations(range(n)):
        p2 = _transform_pairs(pairs, perm)
        lab2 = [None] * n
        for i in range(n):
            lab2[perm[i]] = labels[i]
        cand = (p2, tuple(lab2))
        if best is None or cand < best:
            best = cand
    assert best is not None
    return best


@lru_cache(maxsize=None)
def world_classes_verify(n: int, k: int) -> tuple[tuple[tuple[tuple[int, int], ...], tuple[int, ...]], ...]:
    """World isomorphism classes as (poset pairs, canonical labels)."""
    worlds: list[tuple[tuple[tuple[int, int], ...], tuple[int, ...]]] = []
    for pairs in poset_classes(n):
        autos = automorphisms_of_poset(n, pairs)
        seen: set[tuple[int, ...]] = set()
        for labels in product(range(k), repeat=n):
            rep = _label_orbit_rep(n, labels, autos)
            if rep in seen:
                continue
            seen.add(rep)
            worlds.append((pairs, rep))
    return tuple(sorted(worlds))


@lru_cache(maxsize=None)
def language_classes_verify(
    n: int, k: int
) -> tuple[tuple[int, tuple[tuple[tuple[tuple[int, int], ...], tuple[int, ...]], ...]], ...]:
    groups: dict[int, list[tuple[tuple[tuple[int, int], ...], tuple[int, ...]]]] = defaultdict(list)
    for pairs, labels in world_classes_verify(n, k):
        mask = language_mask_from_pairs(n, pairs, labels, k)
        groups[mask].append((pairs, labels))
    return tuple((m, tuple(sorted(groups[m]))) for m in sorted(groups))


@lru_cache(maxsize=None)
def properties_for_pairs(
    n: int, pairs: tuple[tuple[int, int], ...]
) -> dict[str, Any]:
    return brute_properties(n, pairs)


def class_property_values_verify(
    n: int, k: int
) -> dict[int, dict[str, tuple[Any, ...]]]:
    out: dict[int, dict[str, tuple[Any, ...]]] = {}
    for mask, worlds in language_classes_verify(n, k):
        out[mask] = {
            prop: tuple(
                sorted({properties_for_pairs(n, pairs)[prop] for pairs, _lab in worlds})
            )
            for prop in EXPECTED_PROPERTIES
        }
    return out


# ---------------------------------------------------------------------------
# Verification of result sections
# ---------------------------------------------------------------------------


def verify_world_record(
    rec: dict[str, Any], *, allow_silent: bool = False
) -> tuple[list[str], tuple[int, tuple[tuple[int, int], ...], tuple[int | None, ...]] | None]:
    errs: list[str] = []
    try:
        n = int(rec["n"])
        k = int(rec["k"])
        labels = list(rec["labels"])
        pairs = parse_relation_pairs(n, rec["relations"])
    except Exception as exc:  # noqa: BLE001
        return [f"malformed world record: {exc}"], None
    if len(labels) != n:
        errs.append("labels length mismatch")
    if not allow_silent:
        if any((not isinstance(c, int)) or c < 0 or c >= k for c in labels):
            errs.append("label outside declared alphabet")
    else:
        if any(c is not None and (not isinstance(c, int) or not (0 <= c < k)) for c in labels):
            errs.append("silent-world label invalid")
    errs.extend(validate_strict_poset_pairs(n, pairs))
    if errs:
        return errs, None
    props = properties_for_pairs(n, pairs)
    claimed_props = rec.get("properties")
    if claimed_props is not None:
        for prop in EXPECTED_PROPERTIES:
            if claimed_props.get(prop) != props[prop]:
                errs.append(
                    f"property mismatch {prop}: claimed={claimed_props.get(prop)!r} actual={props[prop]!r}"
                )
    if any(c is None for c in labels):
        return errs, (n, pairs, tuple(labels))
    mask = language_mask_from_pairs(n, pairs, labels, k)
    words = language_words_from_mask(mask, n, k)
    if rec.get("language") != words:
        errs.append(f"language mismatch: claimed={rec.get('language')!r} actual={words!r}")
    if rec.get("language_hex") != format(mask, "x"):
        errs.append(
            f"language_hex mismatch: claimed={rec.get('language_hex')!r} actual={format(mask, 'x')!r}"
        )
    if rec.get("n") != n or rec.get("k") != k:
        errs.append("record n/k not integer")
    return errs, (n, pairs, tuple(labels))


def _verify_class_summary_against_verify(
    row: dict[str, Any], errors: list[str]
) -> None:
    n, k = int(row["n"]), int(row["k"])
    classes = language_classes_verify(n, k)
    this_worlds = world_classes_verify(n, k)
    # recompute aggregate summary independently
    if row.get("poset_classes") != len(poset_classes(n)):
        _err(errors, "census.poset_classes", f"n={n},k={k}")
    if row.get("world_classes") != len(this_worlds):
        _err(errors, "census.world_classes", f"n={n},k={k}: {row.get('world_classes')} vs {len(this_worlds)}")
    if row.get("language_classes") != len(classes):
        _err(errors, "census.language_classes", f"n={n},k={k}: {row.get('language_classes')} vs {len(classes)}")
    proper_count = 0
    for mask, _worlds in classes:
        used = set()
        for word in language_words_from_mask(mask, n, k):
            used.update(ALPHABET.index(ch) for ch in word)
        if tuple(sorted(used)) == tuple(range(k)):
            proper_count += 1
    if row.get("proper_language_classes") != proper_count:
        _err(errors, "census.proper_language_classes", f"n={n},k={k}")

    size_hist: dict[str, int] = {}
    word_hist: dict[str, int] = {}
    for mask, worlds in classes:
        size_hist[str(len(worlds))] = size_hist.get(str(len(worlds)), 0) + 1
        wc = bin(mask).count("1")
        word_hist[str(wc)] = word_hist.get(str(wc), 0) + 1
    if row.get("singleton_language_classes") != size_hist.get("1", 0):
        _err(errors, "census.singleton_classes", f"n={n},k={k}")
    if row.get("max_realization_class_size") != max((len(ws) for _m, ws in classes), default=0):
        _err(errors, "census.max_class_size", f"n={n},k={k}")
    if row.get("realization_class_size_histogram") != dict(sorted(size_hist.items(), key=lambda kv: int(kv[0]))):
        _err(errors, "census.size_histogram", f"n={n},k={k}")
    if row.get("language_size_histogram") != dict(sorted(word_hist.items(), key=lambda kv: int(kv[0]))):
        _err(errors, "census.word_histogram", f"n={n},k={k}")

    for prop in EXPECTED_PROPERTIES:
        varying = pinned = forced_true = forced_false = 0
        for _mask, worlds in classes:
            vals = {properties_for_pairs(n, pairs)[prop] for pairs, _lab in worlds}
            if len(vals) > 1:
                varying += 1
            else:
                pinned += 1
                v = next(iter(vals))
                if prop in BOOL_PROPS:
                    if v is True:
                        forced_true += 1
                    elif v is False:
                        forced_false += 1
        claimed = row["properties"][prop]
        if claimed.get("varying") != varying:
            _err(errors, "census.property.varying", f"n={n},k={k},p={prop}: {claimed.get('varying')} vs {varying}")
        if claimed.get("pinned") != pinned:
            _err(errors, "census.property.pinned", f"n={n},k={k},p={prop}")
        if claimed.get("identifiable_at_setting") != (varying == 0):
            _err(errors, "census.property.identifiable", f"n={n},k={k},p={prop}")
        if prop in BOOL_PROPS:
            if claimed.get("forced_true") != forced_true or claimed.get("forced_false") != forced_false:
                _err(errors, "census.property.forced", f"n={n},k={k},p={prop}")
        frac = claimed.get("ambiguity_fraction")
        if not (isinstance(frac, list) and len(frac) == 2 and frac[1] != 0):
            _err(errors, "census.property.fraction_shape", f"n={n},k={k},p={prop}")
        else:
            num, den = int(frac[0]), int(frac[1])
            g = __import__("math").gcd(num, den)
            if num * len(classes) != varying * den or (g != 1 and num != 0):
                _err(errors, "census.property.fraction_value", f"n={n},k={k},p={prop}")

    for prop in ("height", "width"):
        gaps = 0
        for _mask, worlds in classes:
            vals = sorted({int(properties_for_pairs(n, pairs)[prop]) for pairs, _lab in worlds})
            if vals != list(range(vals[0], vals[-1] + 1)):
                gaps += 1
        if row.get(f"{prop}_interval_gaps") != gaps:
            _err(errors, "census.interval_gaps", f"n={n},k={k},prop={prop}")

    if "class_table" in row:
        expected_table = []
        for mask, worlds in sorted(classes, key=lambda item: (bin(item[0]).count("1"), item[0])):
            vals_map = {
                prop: list(sorted({properties_for_pairs(n, pairs)[prop] for pairs, _ in worlds}))
                for prop in EXPECTED_PROPERTIES
            }
            used = set()
            for word in language_words_from_mask(mask, n, k):
                used.update(ALPHABET.index(ch) for ch in word)
            expected_table.append(
                {
                    "language_hex": format(mask, "x"),
                    "word_count": bin(mask).count("1"),
                    "proper": tuple(sorted(used)) == tuple(range(k)),
                    "realization_count": len(worlds),
                    "property_values": vals_map,
                    "height_range": [vals_map["height"][0], vals_map["height"][-1]],
                    "width_range": [vals_map["width"][0], vals_map["width"][-1]],
                }
            )
        if row["class_table"] != expected_table:
            _err(errors, "census.class_table", f"n={n},k={k}: mismatch")


@lru_cache(maxsize=None)
def _expected_unique_rows(n_max: int) -> tuple[dict[str, Any], ...]:
    """Independent recomputation of injective-label recovery rows."""
    rows: list[dict[str, Any]] = []
    for n in range(1, n_max + 1):
        worlds: list[tuple[tuple[tuple[int, int], ...], tuple[int, ...]]] = []
        for pairs in poset_classes(n):
            autos = automorphisms_of_poset(n, pairs)
            seen = set()
            for labels in permutations(range(n)):
                rep = _label_orbit_rep(n, labels, autos)
                if rep in seen:
                    continue
                seen.add(rep)
                worlds.append((pairs, rep))
        groups: dict[int, list[Any]] = defaultdict(list)
        for pairs, labels in worlds:
            mask = language_mask_from_pairs(n, pairs, labels, n)
            groups[mask].append((pairs, labels))
        recovery_ok = 0
        for pairs, labels in worlds:
            mask = language_mask_from_pairs(n, pairs, labels, n)
            words = [index_to_word_verify(i, n, n) for i in range(n**n) if (mask >> i) & 1]
            positions = []
            for w in words:
                pos = [0] * n
                for i, c in enumerate(w):
                    pos[c] = i
                positions.append(pos)
            rec_pairs_labels = tuple(
                sorted(
                    (a, b)
                    for a in range(n)
                    for b in range(n)
                    if a != b and all(pos[a] < pos[b] for pos in positions)
                )
            )
            inv = {lab: i for i, lab in enumerate(labels)}
            rec_event_pairs = tuple(sorted((inv[a], inv[b]) for a, b in rec_pairs_labels))
            if rec_event_pairs == pairs:
                recovery_ok += 1
        rows.append(
            {
                "n": n,
                "world_classes": len(worlds),
                "language_classes": len(groups),
                "all_realization_classes_singleton": all(len(v) == 1 for v in groups.values()),
                "recovery_checks": len(worlds),
                "recovery_ok": recovery_ok,
            }
        )
    return tuple(rows)


def _verify_unique_label(section: dict[str, Any], errors: list[str]) -> None:
    n_max = int(section.get("n_max", 0))
    payload_rows = section.get("rows", [])
    if [int(r.get("n", -1)) for r in payload_rows] != list(range(1, n_max + 1)):
        _err(errors, "unique.n_grid", "row n values do not match n_max")
        return
    expected_rows = _expected_unique_rows(n_max)
    for payload_row, expected in zip(payload_rows, expected_rows):
        for key in (
            "world_classes",
            "language_classes",
            "all_realization_classes_singleton",
            "recovery_checks",
            "recovery_ok",
        ):
            if payload_row.get(key) != expected[key]:
                _err(errors, "unique." + key, f"n={expected['n']}: {payload_row.get(key)} vs {expected[key]}")
        sample = payload_row.get("sample_world")
        if sample is not None:
            werrs, parsed = verify_world_record(sample)
            if werrs or parsed is None:
                _err(errors, "unique.sample_world", f"n={expected['n']}: {werrs}")
            else:
                n = expected["n"]
                wn, wpairs, wlabels = parsed
                if wn != n or any(c is None for c in wlabels):
                    _err(errors, "unique.sample_dims", f"n={n}")
                if len({int(c) for c in wlabels}) != n:
                    _err(errors, "unique.sample_injective", f"n={n}")
    if section.get("all_singleton") is not True or section.get("all_recovered") is not True:
        _err(errors, "unique.flags", "expected all_singleton and all_recovered true")


@lru_cache(maxsize=None)
def _independent_swap_invariance_pairs(mask: int, n: int, k: int) -> tuple[tuple[int, int], ...]:
    """Direct definition check over all words and adjacent positions."""
    indep: list[tuple[int, int]] = []
    total = k**n
    for a in range(k):
        for b in range(a + 1, k):
            ok = True
            for idx in range(total):
                w = index_to_word_verify(idx, n, k)
                for pos in range(n - 1):
                    if {w[pos], w[pos + 1]} == {a, b}:
                        sw = list(w)
                        sw[pos], sw[pos + 1] = sw[pos + 1], sw[pos]
                        sidx = word_to_index_verify(sw, k)
                        if ((mask >> idx) & 1) != ((mask >> sidx) & 1):
                            ok = False
                            break
                if not ok:
                    break
            if ok:
                indep.append((a, b))
    return tuple(indep)


def _verify_dependence_audit(section: dict[str, Any], errors: list[str]) -> None:
    rows = section.get("rows", [])
    total_worlds = 0
    total_viol = 0
    total_ev_not = 0
    total_dep_not = 0
    for row in rows:
        n, k = int(row["n"]), int(row["k"])
        classes = language_classes_verify(n, k)
        trace_viol = 0
        ev_not = 0
        dep_not = 0
        world_count = 0
        for mask, worlds in classes:
            indep = set(_independent_swap_invariance_pairs(mask, n, k))
            # trace closure check: all L-words closed under independent adjacent swaps
            closed = True
            m = mask
            while m:
                lsb = m & -m
                idx = lsb.bit_length() - 1
                m ^= lsb
                w = index_to_word_verify(idx, n, k)
                for pos in range(n - 1):
                    a, b = w[pos], w[pos + 1]
                    if a != b and (min(a, b), max(a, b)) in indep:
                        sw = list(w)
                        sw[pos], sw[pos + 1] = sw[pos + 1], sw[pos]
                        if not ((mask >> word_to_index_verify(sw, k)) & 1):
                            closed = False
                            break
                if not closed:
                    break
            if not closed:
                trace_viol += 1
            dep_pairs = {
                (a, b) for a in range(k) for b in range(a + 1, k) if (a, b) not in indep
            }
            for pairs, labels in worlds:
                world_count += 1
                pset = set(pairs)
                ev_pairs = set()
                for i in range(n):
                    for j in range(n):
                        if i != j and (i, j) in pset:
                            a, b = labels[i], labels[j]
                            if a != b:
                                ev_pairs.add((min(a, b), max(a, b)))
                if ev_pairs - dep_pairs:
                    ev_not += 1
                if dep_pairs - ev_pairs:
                    dep_not += 1
        for key, actual in (
            ("language_classes_checked", len(classes)),
            ("world_records_checked", world_count),
            ("trace_closure_violations", trace_viol),
            ("event_comparability_not_in_language_dependence", ev_not),
            ("language_dependence_not_in_event_comparability", dep_not),
        ):
            if row.get(key) != actual:
                _err(errors, "dependence.row", f"n={n},k={k},field={key}: {row.get(key)} vs {actual}")
        total_worlds += world_count
        total_viol += trace_viol
        total_ev_not += ev_not
        total_dep_not += dep_not
    if section.get("total_world_records_checked") != total_worlds:
        _err(errors, "dependence.total_worlds", f"{section.get('total_world_records_checked')} vs {total_worlds}")
    if section.get("total_trace_closure_violations") != total_viol:
        _err(errors, "dependence.total_violations", f"{section.get('total_trace_closure_violations')} vs {total_viol}")
    if section.get("total_event_comparability_not_in_dependence") != total_ev_not:
        _err(errors, "dependence.total_ev_not", f"{section.get('total_event_comparability_not_in_dependence')} vs {total_ev_not}")
    if section.get("total_dependence_not_in_event_comparability") != total_dep_not:
        _err(errors, "dependence.total_dep_not", f"{section.get('total_dependence_not_in_event_comparability')} vs {total_dep_not}")


def _verify_witnesses(
    witnesses: dict[str, Any], errors: list[str]
) -> None:
    for name, w in witnesses.items():
        try:
            n, k = int(w["n"]), int(w["k"])
            claimed_lang = list(w["language"])
            claimed_hex = w["language_hex"]
        except Exception as exc:  # noqa: BLE001
            _err(errors, "witness.shape", f"{name}: {exc}")
            continue
        # Validate all listed worlds and collect iso keys / values.
        listed_keys: set[Any] = set()
        listed_langs: list[list[str]] = []
        listed_props: list[dict[str, Any]] = []
        ok_worlds = True
        for wi, wr in enumerate(w.get("witness_worlds", [])):
            werrs, parsed = verify_world_record(wr)
            if werrs:
                for e in werrs:
                    _err(errors, "witness.world", f"{name}[{wi}]: {e}")
                ok_worlds = False
                continue
            assert parsed is not None
            wn, wpairs, wlabels = parsed
            if (wn, wr.get("k")) != (n, k):
                _err(errors, "witness.world_dims", f"{name}[{wi}]: n/k do not match witness")
            if wr.get("language") != claimed_lang or wr.get("language_hex") != claimed_hex:
                _err(errors, "witness.world_language", f"{name}[{wi}] does not match witness language")
            listed_langs.append(list(wr.get("language", [])))
            listed_props.append(dict(wr.get("properties", {})))
            listed_keys.add(world_iso_key(wn, wpairs, wlabels))
        if not ok_worlds:
            continue

        claim = w.get("claim")
        prop = w.get("property")
        if claim in ("nonidentifiable", "forced_false", "forced_true"):
            if prop not in EXPECTED_PROPERTIES:
                _err(errors, "witness.property", f"{name}: {prop!r}")
                continue
            classes = dict(language_classes_verify(n, k))
            target_mask = None
            for mask in classes:
                if language_words_from_mask(mask, n, k) == claimed_lang:
                    target_mask = mask
                    break
            if target_mask is None:
                _err(errors, "witness.language_not_realized", f"{name}: {claimed_lang}")
                continue
            if format(target_mask, "x") != claimed_hex:
                _err(errors, "witness.language_hex", f"{name}")
            worlds = classes[target_mask]
            actual_vals = sorted({properties_for_pairs(n, pairs)[prop] for pairs, _ in worlds})
            if w.get("all_values") != actual_vals:
                _err(errors, "witness.all_values", f"{name}: {w.get('all_values')} vs {actual_vals}")
            if w.get("realization_count") != len(worlds):
                _err(errors, "witness.realization_count", f"{name}: {w.get('realization_count')} vs {len(worlds)}")
            if w.get("all_realizations_listed"):
                class_keys = {world_iso_key(n, pairs, labels) for pairs, labels in worlds}
                if listed_keys != class_keys:
                    _err(errors, "witness.all_realizations", f"{name}: listed keys != realization class")
            if claim == "nonidentifiable":
                if len(actual_vals) <= 1:
                    _err(errors, "witness.claim", f"{name}: class is not ambiguous")
                if len({p.get(prop) for p in listed_props}) < 2:
                    _err(errors, "witness.listed_values", f"{name}: listed worlds do not differ in {prop}")
            elif claim == "forced_false":
                if actual_vals != [False]:
                    _err(errors, "witness.claim", f"{name}: not forced false ({actual_vals})")
                if any(p.get(prop) is not False for p in listed_props):
                    _err(errors, "witness.listed_values", f"{name}: listed world not false")
            elif claim == "forced_true":
                if actual_vals != [True]:
                    _err(errors, "witness.claim", f"{name}: not forced true ({actual_vals})")
                if any(p.get(prop) is not True for p in listed_props):
                    _err(errors, "witness.listed_values", f"{name}: listed world not true")
        elif claim == "partial_identifiability":
            if prop != "height":
                _err(errors, "witness.partial_prop", f"{name}")
                continue
            classes = dict(language_classes_verify(n, k))
            target_mask = None
            for mask in classes:
                if language_words_from_mask(mask, n, k) == claimed_lang:
                    target_mask = mask
                    break
            if target_mask is None:
                _err(errors, "witness.language_not_realized", f"{name}")
                continue
            worlds = classes[target_mask]
            hvals = sorted({properties_for_pairs(n, pairs)["height"] for pairs, _ in worlds})
            wvals = sorted({properties_for_pairs(n, pairs)["width"] for pairs, _ in worlds})
            if w.get("height_values") != hvals or w.get("width_values") != wvals:
                _err(errors, "witness.partial_values", f"{name}: {hvals}/{wvals}")
            if len(hvals) != 1 or len(wvals) <= 1:
                _err(errors, "witness.partial_claim", f"{name}: expected height pinned and width varying")
            if w.get("realization_count") != len(worlds):
                _err(errors, "witness.realization_count", f"{name}")
            if w.get("all_realizations_listed"):
                class_keys = {world_iso_key(n, pairs, labels) for pairs, labels in worlds}
                if listed_keys != class_keys:
                    _err(errors, "witness.all_realizations", f"{name}")
        elif claim == "language_dependence_strictly_weaker_than_event_comparability":
            if len(w.get("witness_worlds", [])) != 1:
                _err(errors, "witness.dep_count", f"{name}")
                continue
            wr = w["witness_worlds"][0]
            werrs, parsed = verify_world_record(wr)
            if werrs or parsed is None:
                _err(errors, "witness.dep_world", f"{name}: {werrs}")
                continue
            wn, wpairs, wlabels = parsed
            mask = language_mask_from_pairs(n, wpairs, [int(c) for c in wlabels], k)
            if language_words_from_mask(mask, n, k) != claimed_lang:
                _err(errors, "witness.dep_language", f"{name}")
            indep = _independent_swap_invariance_pairs(mask, n, k)
            dep_pairs = sorted(
                (a, b) for a in range(k) for b in range(a + 1, k) if (a, b) not in indep
            )
            pset = set(wpairs)
            ev_pairs = sorted(
                {
                    (min(int(wlabels[i]), int(wlabels[j])), max(int(wlabels[i]), int(wlabels[j])))
                    for i in range(n)
                    for j in range(n)
                    if i != j
                    and (i, j) in pset
                    and int(wlabels[i]) != int(wlabels[j])
                }
            )
            if w.get("independence_pairs") != [list(p) for p in indep]:
                _err(errors, "witness.dep_indep", f"{name}: {indep}")
            if w.get("language_dependence_pairs") != [list(p) for p in dep_pairs]:
                _err(errors, "witness.dep_dep", f"{name}: {dep_pairs}")
            if w.get("event_comparable_type_pairs") != [list(p) for p in ev_pairs]:
                _err(errors, "witness.dep_event", f"{name}: {ev_pairs}")
            if not (set(ev_pairs) - set(dep_pairs)):
                _err(errors, "witness.dep_gap", f"{name}: no gap between event comparability and D_L")
            if w.get("realization_count") != len(dict(language_classes_verify(n, k))[mask]):
                _err(errors, "witness.realization_count", f"{name}")
        else:
            _err(errors, "witness.unknown_claim", f"{name}: {claim!r}")


def _verify_silent(section: dict[str, Any], errors: list[str]) -> None:
    base = section.get("base_world")
    if not base:
        _err(errors, "silent.base_missing", "")
        return
    berrs, bparsed = verify_world_record(base)
    if berrs or bparsed is None:
        _err(errors, "silent.base", f"{berrs}")
        return
    bn, bpairs, blabels = bparsed
    base_mask = language_mask_from_pairs(bn, bpairs, [int(c) for c in blabels], int(base["k"]))
    base_lang = language_words_from_mask(base_mask, bn, int(base["k"]))
    if section.get("base_language") != base_lang:
        _err(errors, "silent.base_language", f"{section.get('base_language')} vs {base_lang}")

    for fam_name in ("chain_prelude", "antichain_extension"):
        fam = section[fam_name]
        for row in fam["rows"]:
            n = int(row["n_with_silent"])
            labels_raw = row["labels"]
            labels: list[int | None] = []
            try:
                for c in labels_raw:
                    if c == "tau":
                        labels.append(None)
                    else:
                        labels.append(ALPHABET.index(c))
                pairs = parse_relation_pairs(n, row["relations"])
            except Exception as exc:  # noqa: BLE001
                _err(errors, "silent.row_shape", f"{fam_name}[m={row.get('m')}]: {exc}")
                continue
            perrs = validate_strict_poset_pairs(n, pairs)
            if perrs:
                _err(errors, "silent.poset", f"{fam_name}[m={row.get('m')}]: {perrs[:2]}")
                continue
            # projected language via brute permutations
            proj: set[str] = set()
            for perm in permutations(range(n)):
                pos = [0] * n
                for idx, ev in enumerate(perm):
                    pos[ev] = idx
                if all(pos[i] < pos[j] for i, j in pairs):
                    word = [labels[e] for e in perm if labels[e] is not None]
                    proj.add("".join(ALPHABET[int(c)] for c in word))
            proj_list = sorted(proj)
            if proj_list != row.get("projected_language"):
                _err(errors, "silent.projected_language", f"{fam_name}[m={row.get('m')}]: {proj_list} vs {row.get('projected_language')}")
            if proj_list != base_lang:
                _err(errors, "silent.base_equality", f"{fam_name}[m={row.get('m')}]")
            if row.get("projected_equals_base") != (proj_list == base_lang):
                _err(errors, "silent.projected_flag", f"{fam_name}[m={row.get('m')}]")
            props = properties_for_pairs(n, pairs)
            claimed_props = row.get("properties_including_silent")
            for p in EXPECTED_PROPERTIES:
                if claimed_props.get(p) != props[p]:
                    _err(errors, "silent.property", f"{fam_name}[m={row.get('m')}] {p}: {claimed_props.get(p)} vs {props[p]}")
            if fam_name == "chain_prelude":
                m = int(row["m"])
                if props["height"] != 2 + m:
                    _err(errors, "silent.chain_height", f"m={m}: {props['height']}")
                if row.get("claimed_height_equals_2_plus_m") != (props["height"] == 2 + m):
                    _err(errors, "silent.chain_claim", f"m={m}")
            else:
                m = int(row["m"])
                if props["width"] != m + 1:
                    _err(errors, "silent.anti_width", f"m={m}: {props['width']}")
                if props["tick_layered"] != (m == 0):
                    _err(errors, "silent.anti_tick", f"m={m}: {props['tick_layered']}")
                if row.get("claimed_width_equals_m_plus_1") != (props["width"] == m + 1):
                    _err(errors, "silent.anti_width_claim", f"m={m}")
                if row.get("claimed_tick_false_for_m_ge_1") != (props["tick_layered"] == (m == 0)):
                    _err(errors, "silent.anti_tick_claim", f"m={m}")
        if fam.get("languages_all_equal_base") is not True:
            _err(errors, "silent.family_flag", f"{fam_name}")


def verify_results(payload: dict[str, Any]) -> dict[str, Any]:
    """Independently replay and validate the complete results payload."""
    errors: list[str] = []

    # 0. No floats anywhere.
    float_paths = _check_no_floats(payload)
    if float_paths:
        _err(errors, "no_floats", f"float values found at {float_paths[:5]}")

    if payload.get("ok") is not True:
        _err(errors, "ok_flag", f"top-level ok={payload.get('ok')!r}")

    experiments = payload.get("experiments")
    if not isinstance(experiments, dict):
        _err(errors, "shape", "missing experiments dict")
        return {"ok": False, "errors": errors, "stats": {}}

    census = experiments.get("identifiability_census")
    if not isinstance(census, dict):
        _err(errors, "shape", "missing identifiability_census")
        return {"ok": False, "errors": errors, "stats": {}}
    rows = census.get("rows", [])
    params = payload.get("parameters", {})
    expected_grid = [(n, k) for n in params.get("n_grid", []) for k in params.get("k_grid", [])]
    seen_grid = [(int(r["n"]), int(r["k"])) for r in rows]
    if seen_grid != expected_grid:
        _err(errors, "census.grid", f"rows {seen_grid} != expected {expected_grid}")
    for row in rows:
        _verify_class_summary_against_verify(row, errors)

    # Cross-check global aggregate against recomputed rows.
    for prop in EXPECTED_PROPERTIES:
        varying = sum(int(r["properties"][prop]["varying"]) for r in rows)
        pinned = sum(int(r["properties"][prop]["pinned"]) for r in rows)
        classes = sum(int(r["language_classes"]) for r in rows)
        agg = census.get("global_aggregate", {}).get(prop, {})
        if agg.get("varying") != varying or agg.get("pinned") != pinned or agg.get("classes") != classes:
            _err(errors, "aggregate.counts", f"p={prop}")
        frac = agg.get("ambiguity_fraction")
        if not (isinstance(frac, list) and len(frac) == 2 and frac[1] != 0):
            _err(errors, "aggregate.fraction_shape", f"p={prop}")
        else:
            if int(frac[0]) * classes != varying * int(frac[1]):
                _err(errors, "aggregate.fraction_value", f"p={prop}")

    _verify_witnesses(census.get("witnesses", {}), errors)
    _verify_unique_label(experiments.get("unique_label_recovery", {}), errors)
    _verify_dependence_audit(experiments.get("dependence_audit", {}), errors)
    _verify_silent(experiments.get("silent_extension", {}), errors)

    stats = {
        "error_count": len(errors),
        "census_rows_verified": len(rows),
        "witnesses_verified": len(census.get("witnesses", {})),
    }
    return {"ok": not errors, "errors": errors, "stats": stats}


def verify_file(path: str) -> dict[str, Any]:
    import json
    from pathlib import Path

    payload = json.loads(Path(path).read_text())
    return verify_results(payload)


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path

    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "data" / "results.json"
    report = verify_file(str(target))
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report["ok"] else 1)
