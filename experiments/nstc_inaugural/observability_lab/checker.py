"""Independent replay checker for the finite observability laboratory.

This module deliberately does not import the generator or inference code.
It rebuilds unlabeled posets by one-point extensions (a different algorithm
from the orientation/closure generator), rebuilds all binary colorings, parses
the artifacts, recomputes anonymous observations, and replays blind scores
and minimum-extra claims.  It uses only exact integer/Boolean operations.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product
import json
from pathlib import Path

MAX_N = 5
BASE = "past_census"
EXTRAS = (
    "future_census", "paired_past_future", "degree_census",
    "interval_census", "relation_count", "height", "width",
    "component_count", "label_sum",
)
TARGETS = (
    "relation_count", "height", "width", "component_count", "label_sum",
    "is_chain", "has_comparable_pair",
)
EXPECTED_UNLABELED = (1, 1, 2, 5, 16, 63)
EXPECTED_COLORED = (1, 2, 7, 32, 192, 1490)


def canonical(order, labels=(), roots=()):
    """Independent brute-force canonical form; labels default to all zero."""
    n = len(order)
    if not labels:
        labels = (0,) * n
    winner = None
    for p in permutations(range(n)):
        inv = [0] * n
        for new, old in enumerate(p):
            inv[old] = new
        candidate = (
            tuple(tuple(order[p[i]][p[j]] for j in range(n)) for i in range(n)),
            tuple(labels[p[i]] for i in range(n)),
            tuple(inv[r] for r in roots),
        )
        if winner is None or candidate < winner:
            winner = candidate
    return winner


def token(key):
    matrix, labels, roots = key
    n = len(labels)
    return "%d:%s:%s:%s" % (
        n,
        "".join("1" if matrix[i][j] else "0" for i in range(n) for j in range(n)),
        "".join(str(x) for x in labels),
        ",".join(str(x) for x in roots),
    )


def parse_token(text):
    n_text, bits, labels, roots = text.split(":")
    n = int(n_text)
    assert len(bits) == n * n and len(labels) == n
    return (
        tuple(tuple(bits[i * n + j] == "1" for j in range(n)) for i in range(n)),
        tuple(int(x) for x in labels),
        tuple(() if roots == "" else tuple(int(x) for x in roots.split(","))),
    )


def one_point_extensions(representatives, n):
    """Generate unlabeled posets by adding one point in all possible ways."""
    output = set()
    m = n - 1
    for base in representatives:
        for code in range(3 ** m):
            x = code
            roles = []
            for _ in range(m):
                x, role = divmod(x, 3)
                roles.append(role)  # 0=new above i, 1=new below i, 2=incomparable
            order = [[i == j for j in range(n)] for i in range(n)]
            for i in range(m):
                for j in range(m):
                    order[i][j] = base[i][j]
            for i, role in enumerate(roles):
                if role == 0:
                    order[i][n - 1] = True
                elif role == 1:
                    order[n - 1][i] = True
            if all(
                not (order[i][j] and order[j][k] and not order[i][k])
                for i in range(n) for j in range(n) for k in range(n)
            ):
                output.add(canonical(order)[0])
    return sorted(output)


def independent_unlabeled_catalog():
    by_n = [tuple() for _ in range(MAX_N + 1)]
    by_n[0] = ((),)
    for n in range(1, MAX_N + 1):
        by_n[n] = tuple(one_point_extensions(by_n[n - 1], n))
        assert len(by_n[n]) == EXPECTED_UNLABELED[n], (n, len(by_n[n]))
    return by_n


def independent_colored_keys(unlabeled):
    result = []
    for n, matrices in enumerate(unlabeled):
        keys = set()
        for matrix in matrices:
            for labels in product((0, 1), repeat=n):
                keys.add(canonical(matrix, labels))
        assert len(keys) == EXPECTED_COLORED[n], (n, len(keys))
        result.append(keys)
    return result


def valid_poset(order, labels):
    n = len(labels)
    if len(order) != n or any(len(row) != n for row in order):
        return False
    if any(x not in (0, 1) for x in labels):
        return False
    for i in range(n):
        if order[i][i] != 1:
            return False
        for j in range(n):
            if order[i][j] not in (0, 1):
                return False
            if i != j and order[i][j] and order[j][i]:
                return False
            for k in range(n):
                if order[i][j] and order[j][k] and not order[i][k]:
                    return False
    return True


def load_catalog(path):
    raw = json.loads(Path(path).read_text())
    records = raw["universes"] if isinstance(raw, dict) else raw
    universes = {}
    for record in records:
        order = tuple(tuple(row) for row in record["order"])
        labels = tuple(record["labels"])
        assert valid_poset(order, labels), record["uid"]
        key = canonical(order, labels)
        assert record["canonical_token"] == token(key), record["uid"]
        assert record["n"] == len(labels)
        assert record["strict_relations"] == [
            [i, j] for i in range(len(labels)) for j in range(len(labels))
            if i != j and order[i][j]
        ]
        assert record["uid"] not in universes
        universes[record["uid"]] = (order, labels)
    return universes


def strict_relation_count(u):
    order, labels = u
    return sum(order[i][j] for i in range(len(labels)) for j in range(len(labels)) if i != j)


def covers(u):
    order, labels = u
    n = len(labels)
    return [
        (i, j) for i in range(n) for j in range(n)
        if i != j and order[i][j] and not any(
            order[i][k] and order[k][j] for k in range(n) if k not in (i, j)
        )
    ]


def targets(u):
    order, labels = u
    n = len(labels)
    rel = strict_relation_count(u)
    h = 0
    w = 0
    for size in range(n + 1):
        for subset in combinations(range(n), size):
            if all(order[i][j] or order[j][i] for i, j in combinations(subset, 2)):
                h = max(h, size)
            if all(not order[i][j] and not order[j][i] for i, j in combinations(subset, 2)):
                w = max(w, size)
    unseen = set(range(n))
    components = 0
    while unseen:
        components += 1
        stack = [unseen.pop()]
        while stack:
            i = stack.pop()
            adjacent = {
                j for j in unseen if order[i][j] or order[j][i]
            }
            unseen -= adjacent
            stack.extend(adjacent)
    return {
        "relation_count": rel,
        "height": h,
        "width": w,
        "component_count": components,
        "label_sum": sum(labels),
        "is_chain": rel == n * (n - 1) // 2,
        "has_comparable_pair": rel > 0,
    }


def principal(u, event, future=False):
    order, labels = u
    n = len(labels)
    members = [
        i for i in range(n)
        if (order[event][i] if future else order[i][event])
    ]
    pos = {old: new for new, old in enumerate(members)}
    sub = tuple(tuple(order[i][j] for j in members) for i in members)
    lab = tuple(labels[i] for i in members)
    return canonical(sub, lab, (pos[event],))


def interval(u, lower, upper):
    order, labels = u
    n = len(labels)
    members = [
        i for i in range(n) if order[lower][i] and order[i][upper]
    ]
    pos = {old: new for new, old in enumerate(members)}
    sub = tuple(tuple(order[i][j] for j in members) for i in members)
    lab = tuple(labels[i] for i in members)
    return canonical(sub, lab, (pos[lower], pos[upper]))


def obs(u, scheme):
    order, labels = u
    n = len(labels)
    if scheme == "past_census":
        return (scheme, n, tuple(sorted(token(principal(u, v)) for v in range(n))))
    if scheme == "future_census":
        return (scheme, n, tuple(sorted(
            token(principal(u, v, True)) for v in range(n)
        )))
    if scheme == "paired_past_future":
        return (scheme, n, tuple(sorted(
            (token(principal(u, v)), token(principal(u, v, True)))
            for v in range(n)
        )))
    if scheme == "degree_census":
        return (scheme, n, tuple(sorted(
            (
                sum(order[i][v] and i != v for i in range(n)),
                sum(order[v][i] and i != v for i in range(n)),
                labels[v],
            ) for v in range(n)
        )))
    if scheme == "interval_census":
        return (scheme, n, tuple(sorted(
            token(interval(u, i, j))
            for i in range(n) for j in range(n) if order[i][j]
        )))
    if scheme in targets(u):
        return (scheme, n, targets(u)[scheme])
    raise AssertionError(scheme)


def joint(u, schemes):
    return tuple(obs(u, scheme) for scheme in schemes)


def freeze_json(value):
    if isinstance(value, list):
        return tuple(freeze_json(x) for x in value)
    return value


def verify_catalog(path):
    """Check independent exhaustive coverage, IDs, and isomorphism separation."""
    loaded = load_catalog(path)
    unlabeled = independent_unlabeled_catalog()
    colored = independent_colored_keys(unlabeled)
    expected = {
        token(key): (key[0], key[1])
        for n in range(MAX_N + 1) for key in colored[n]
    }
    assert len(loaded) == len(expected) == sum(EXPECTED_COLORED)
    seen = {}
    for uid, u in loaded.items():
        tok = token(canonical(u[0], u[1]))
        assert tok in expected, uid
        assert u == expected[tok], uid
        seen[tok] = uid
    assert len(seen) == len(loaded)

    counters = defaultdict(int)
    expected_ids = {}
    for tok in sorted(expected):
        matrix, labels, _ = parse_token(tok)
        n = len(labels)
        expected_ids[(matrix, labels)] = f"U{n}_{counters[n]:04d}"
        counters[n] += 1
    actual_by_key = {}
    for uid, (order, labels) in loaded.items():
        key = canonical(order, labels)
        actual_by_key[(key[0], key[1])] = uid
    assert actual_by_key == expected_ids, "IDs differ from canonical sequential assignment"
    return {
        "catalog_universes": len(loaded),
        "unlabeled_counts": list(EXPECTED_UNLABELED),
        "colored_counts": list(EXPECTED_COLORED),
        "independent_coverage_mismatches": 0,
        "duplicate_or_missing_isomorphism_classes": 0,
    }


def verify_blind_and_scores(blind_path, results, universes):
    blind = json.loads(Path(blind_path).read_text())
    base_groups = defaultdict(list)
    for uid, u in universes.items():
        base_groups[obs(u, BASE)].append(uid)
    expected_groups = sorted(
        (tuple(sorted(v)) for v in base_groups.values()),
        key=lambda ids: (len(universes[ids[0]][1]), ids),
    )
    actual_groups = [tuple(case["candidate_ids"]) for case in blind["cases"]]
    assert len(actual_groups) == len(expected_groups)
    assert sorted(actual_groups) == sorted(tuple(sorted(g)) for g in expected_groups), \
        "candidate fibers differ from independent inverse"

    by_id = universes
    seen = set()
    total = 0
    structural_correct = 0
    minimal_hits = 0
    counters = {target: Counter() for target in TARGET_NAMES}
    for case in blind["cases"]:
        observation = case["observation"]
        parsed_obs = (
            observation["scheme"], observation["n"],
            freeze_json(observation["payload"]),
        )
        assert all(obs(by_id[uid], BASE) == parsed_obs for uid in case["candidate_ids"])
        assert len(case["candidate_ids"]) == len(base_groups[parsed_obs])
        candidates = [by_id[uid] for uid in case["candidate_ids"]]
        ranked = sorted(
            candidates,
            key=lambda u: (
                strict_relation_count(u), len(covers(u)), token(canonical(u[0], u[1]))
            ),
        )
        best = (strict_relation_count(ranked[0]), len(covers(ranked[0])))
        minimal = [u for u in ranked if (strict_relation_count(u), len(covers(u))) == best]
        minimal_ids = sorted(case["candidate_ids"][[candidates.index(u) for u in []]]) if False else None
        expected_minimal_uids = sorted(
            case["candidate_ids"][candidates.index(u)] for u in minimal
        )
        assert case["minimal_structure_ids"] == expected_minimal_uids
        rep = ranked[0]
        rep_uid = case["candidate_ids"][candidates.index(rep)]
        assert case["forced_minimal_representative_id"] == rep_uid
        for target in TARGET_NAMES:
            values = sorted({targets(u)[target] for u in candidates}, key=repr)
            inv = case["invariant_predictions"][target]
            if len(values) == 1:
                assert inv == {"status": "identified", "value": values[0]}
            else:
                assert inv == {"status": "non_identifiable", "possible_values": values}
            assert case["minimal_representative_predictions"][target] == targets(rep)[target]
        for truth_id in case["candidate_ids"]:
            assert truth_id not in seen
            seen.add(truth_id)
            truth = by_id[truth_id]
            total += 1
            structural_correct += truth_id == rep_uid
            minimal_hits += truth_id in expected_minimal_uids
            truth_targets = targets(truth)
            for target in TARGET_NAMES:
                c = counters[target]
                inv = case["invariant_predictions"][target]
                if inv["status"] == "identified":
                    c["covered"] += 1
                    c["correct"] += inv["value"] == truth_targets[target]
                else:
                    c["abstained"] += 1
                    c["sound"] += truth_targets[target] in inv["possible_values"]
                c["forced"] += (
                    case["minimal_representative_predictions"][target]
                    == truth_targets[target]
                )
    assert seen == set(by_id)
    recorded = results["blind_scores"]
    assert recorded["total_universes_scored"] == total
    assert recorded["structure"]["forced_minimal_exact_count"] == structural_correct
    assert recorded["structure"]["truth_in_minimal_subclass_count"] == minimal_hits
    for target in TARGET_NAMES:
        got = recorded["targets"][target]
        c = counters[target]
        assert got["invariant_covered"] == c["covered"]
        assert got["invariant_abstained_nonidentifiable"] == c["abstained"]
        assert got["invariant_correct"] == c["correct"]
        assert got["forced_minimal_correct"] == c["forced"]
        assert got["nonidentifiability_reports_sound"] == c["sound"]
    return {
        "blind_fibers_replayed": len(blind["cases"]),
        "truths_replayed": total,
        "candidate_fiber_mismatches": 0,
        "score_mismatches": 0,
    }


def verify_added_requirements(results, universes):
    """Replay every claimed minimum by exhaustive subset search independently."""
    analysis = results["added_observations"]
    rows = analysis["minimum_extra_observations_exhaustive_subsets"]
    base_groups = defaultdict(list)
    for u in universes.values():
        base_groups[obs(u, BASE)].append(u)
    fibers = sorted(base_groups.values(), key=lambda f: (
        len(f[0][1]),
        sorted(token(canonical(u[0], u[1])) for u in f),
    ))
    assert len(fibers) == len(rows["structural"]["per_base_fiber"])

    def resolves(fiber, chosen, target):
        groups = defaultdict(list)
        schemes = (BASE,) + tuple(chosen)
        for u in fiber:
            groups[joint(u, schemes)].append(u)
        if target is None:
            return all(len(group) == 1 for group in groups.values())
        return all(len({targets(u)[target] for u in group}) == 1 for group in groups.values())

    for index, fiber in enumerate(fibers):
        structural = rows["structural"]["per_base_fiber"][index]
        assert structural["n"] == len(fiber[0][1])
        assert structural["base_fiber_size"] == len(fiber)
        if len(fiber) == 1:
            assert structural["minimum_extra_count"] == 0
        else:
            found = None
            for size in range(1, len(EXTRAS) + 1):
                if any(resolves(fiber, chosen, None) for chosen in combinations(EXTRAS, size)):
                    found = size
                    break
            assert structural["minimum_extra_count"] == found
        for target in TARGET_NAMES:
            row = rows["targets"][target]["per_base_fiber"][index]
            if len({targets(u)[target] for u in fiber}) == 1:
                expected_min = 0
            else:
                expected_min = None
                for size in range(1, len(EXTRAS) + 1):
                    if any(resolves(fiber, chosen, target) for chosen in combinations(EXTRAS, size)):
                        expected_min = size
                        break
            assert row["minimum_extra_count"] == expected_min, (index, target)
    return {
        "base_fibers_replayed": len(fibers),
        "minimum_requirement_mismatches": 0,
        "subset_search": "independent exhaustive cardinality-ordered search",
    }


def verify_all(lab_dir):
    lab = Path(lab_dir)
    results = json.loads((lab / "data" / "results.json").read_text())
    catalog = verify_catalog(lab / "data" / "catalog.json")
    universes = load_catalog(lab / "data" / "catalog.json")
    blind = verify_blind_and_scores(
        lab / "data" / "blind_predictions.json", results, universes
    )
    added = verify_added_requirements(results, universes)
    return {"catalog": catalog, "blind": blind, "added": added, "status": "passed"}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("lab_dir", nargs="?", default=str(Path(__file__).resolve().parent))
    args = parser.parse_args()
    print(json.dumps(verify_all(args.lab_dir), indent=2, sort_keys=True))
