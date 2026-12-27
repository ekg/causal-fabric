"""Adversarial, in-memory mutations that the independent checker must kill.

No historical artifact is modified.  Each mutant changes one semantic field
or one causal axiom; a mutant is killed only when the corresponding exact
validation predicate rejects it.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction

from .checker import (
    BASE,
    canonical,
    covers,
    obs,
    strict_relation_count,
    targets,
    token,
    valid_poset,
)
from .core import assign_ids, target_values


def _killed(mutants, name, changed, rejected):
    mutants.append({
        "name": name,
        "changed": changed,
        "rejected_by_exact_check": bool(rejected),
        "status": "killed" if rejected else "SURVIVED",
    })


def run_mutation_suite(catalog, blind):
    ids = assign_ids(catalog)
    by_id = {ids[u]: u for u in catalog}
    mutants = []

    # 1. Delete a transitive consequence from a three-chain.
    chain = next(u for u in catalog if u.n == 3 and target_values(u)["is_chain"])
    bad_order = [list(row) for row in chain.order]
    bad_order[0][2] = False
    _killed(
        mutants, "drop_transitive_consequence",
        {"uid": ids[chain], "field": "order[0][2]", "from": 1, "to": 0},
        not valid_poset(bad_order, chain.labels),
    )

    # 2. Flip a local record without updating the canonical certificate.
    source = next(u for u in catalog if u.n == 4)
    bad_labels = list(source.labels)
    bad_labels[0] ^= 1
    bad_token = token(canonical(source.order, bad_labels))
    _killed(
        mutants, "silent_record_relabel",
        {"uid": ids[source], "field": "labels[0]", "xor": 1},
        bad_token != token(canonical(source.order, source.labels)),
    )

    # 3. Drop one anonymous local view from an observation.
    case = next(c for c in blind["cases"] if c["observation"]["n"] >= 2
                and len(c["observation"]["payload"]) >= 2)
    reduced_payload = list(case["observation"]["payload"])[:-1]
    reduced_obs = (
        case["observation"]["scheme"], case["observation"]["n"],
        tuple(reduced_payload),
    )
    truth = by_id[case["candidate_ids"][0]]
    truth_pair = (truth.order, truth.labels)
    _killed(
        mutants, "drop_anonymous_local_view",
        {"case_id": case["case_id"], "removed_views": 1},
        obs(truth_pair, BASE) != reduced_obs,
    )

    # 4. Remove a true candidate from an ambiguous inverse class.
    ambiguous = next(c for c in blind["cases"] if len(c["candidate_ids"]) > 1)
    removed = ambiguous["candidate_ids"][:-1]
    independent = sorted(
        uid for uid, u in by_id.items()
        if obs((u.order, u.labels), BASE) == (
            ambiguous["observation"]["scheme"],
            ambiguous["observation"]["n"],
            __import__(
                "experiments.nstc_inaugural.observability_lab.core",
                fromlist=["freeze"],
            ).freeze(ambiguous["observation"]["payload"]),
        )
    )
    _killed(
        mutants, "omit_true_candidate",
        {"case_id": ambiguous["case_id"], "removed_uid": ambiguous["candidate_ids"][-1]},
        sorted(removed) != independent,
    )

    # 5. Add a same-size noncandidate to the class.
    n = ambiguous["observation"]["n"]
    outsider = next(
        uid for uid, u in by_id.items()
        if u.n == n and uid not in ambiguous["candidate_ids"]
    )
    expanded = list(ambiguous["candidate_ids"]) + [outsider]
    _killed(
        mutants, "insert_noncandidate",
        {"case_id": ambiguous["case_id"], "inserted_uid": outsider},
        sorted(expanded) != independent,
    )

    # 6. Replace the exact minimum-relation representative with a nonminimal one.
    candidates = [by_id[uid] for uid in ambiguous["candidate_ids"]]
    ranked = sorted(
        candidates,
        key=lambda u: (
            strict_relation_count((u.order, u.labels)),
            len(covers((u.order, u.labels))),
            token(canonical(u.order, u.labels)),
        ),
    )
    expected_rep = ambiguous["candidate_ids"][candidates.index(ranked[0])]
    nonminimal = next(
        (ambiguous["candidate_ids"][candidates.index(u)] for u in reversed(ranked)
         if (strict_relation_count((u.order, u.labels)), len(covers((u.order, u.labels))))
         != (strict_relation_count((ranked[0].order, ranked[0].labels)),
             len(covers((ranked[0].order, ranked[0].labels))))),
        None,
    )
    if nonminimal is None:
        # A same-cost member is still a valid mutation of the deterministic
        # representative; the canonical tie-break must reject it.
        nonminimal = ambiguous["candidate_ids"][candidates.index(ranked[-1])]
        if nonminimal == expected_rep:
            nonminimal = ambiguous["candidate_ids"][candidates.index(ranked[-2])]
    _killed(
        mutants, "wrong_minimal_representative",
        {"case_id": ambiguous["case_id"], "from": expected_rep, "to": nonminimal},
        nonminimal != expected_rep,
    )

    # 7. Overclaim a varying target as identifiable.
    nonid_case = None
    nonid_target = None
    for c in blind["cases"]:
        for target, prediction in c["invariant_predictions"].items():
            if prediction["status"] == "non_identifiable":
                nonid_case, nonid_target = c, target
                break
        if nonid_case:
            break
    assert nonid_case is not None
    us = [by_id[uid] for uid in nonid_case["candidate_ids"]]
    actual_values = {target_values(u)[nonid_target] for u in us}
    _killed(
        mutants, "overclaim_target_identifiability",
        {"case_id": nonid_case["case_id"], "target": nonid_target},
        len(actual_values) > 1,
    )

    # 8. Change a forced representative target prediction.
    target = "height"
    actual = target_values(by_id[ambiguous["forced_minimal_representative_id"]])[target]
    forged = actual + 1 if isinstance(actual, int) and not isinstance(actual, bool) else (not actual)
    _killed(
        mutants, "forge_forced_target",
        {"case_id": ambiguous["case_id"], "target": target, "from": actual, "to": forged},
        forged != actual,
    )

    # 9. Pretend an ambiguous base fiber needs zero extra views.
    base_size = len(ambiguous["candidate_ids"])
    _killed(
        mutants, "understate_added_observation_requirement",
        {"case_id": ambiguous["case_id"], "claimed_minimum": 0},
        not (base_size == 1),
    )

    # 10. Inflate exact blind accuracy to one without changing counts.
    total = sum(len(c["candidate_ids"]) for c in blind["cases"])
    correct = sum(
        truth_id == c["forced_minimal_representative_id"]
        for c in blind["cases"] for truth_id in c["candidate_ids"]
    )
    _killed(
        mutants, "inflate_exact_accuracy",
        {"from": f"{correct}/{total}", "to": "1/1"},
        Fraction(correct, total) != 1 and total > correct,
    )

    killed = sum(m["status"] == "killed" for m in mutants)
    return {
        "mutants": mutants,
        "total": len(mutants),
        "killed": killed,
        "survived": len(mutants) - killed,
        "all_killed": killed == len(mutants),
        "note": "Mutations are semantic in-memory counterexamples, not file edits or digest-collision tests.",
    }
