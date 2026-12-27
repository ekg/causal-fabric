#!/usr/bin/env python3
"""One-command exact reproduction (hard cap n<=5, deadline-guarded)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import time

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from experiments.nstc_inaugural.observability_lab.core import (
        BASE_SCHEME, DEFAULT_TIMEOUT_SECONDS, EXTRA_SCHEMES, MAX_EVENTS,
        TARGET_NAMES, assign_ids, enumerate_catalog, json_dumps,
        universe_to_json,
    )
    from experiments.nstc_inaugural.observability_lab.experiment import (
        make_blind_predictions, score_revealed_predictions, summarize_experiment,
    )
    from experiments.nstc_inaugural.observability_lab.checker import verify_all
    from experiments.nstc_inaugural.observability_lab.mutations import run_mutation_suite
else:
    from .core import (
        BASE_SCHEME, DEFAULT_TIMEOUT_SECONDS, EXTRA_SCHEMES, MAX_EVENTS,
        TARGET_NAMES, assign_ids, enumerate_catalog, json_dumps,
        universe_to_json,
    )
    from .experiment import (
        make_blind_predictions, score_revealed_predictions, summarize_experiment,
    )
    from .checker import verify_all
    from .mutations import run_mutation_suite


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    started = time.monotonic()
    lab = Path(__file__).resolve().parent
    data = lab / "data"
    data.mkdir(exist_ok=True)

    # GENERATOR: exhaustive only through five events.  No n>=6 call exists.
    catalog = enumerate_catalog(
        max_n=MAX_EVENTS, timeout_seconds=DEFAULT_TIMEOUT_SECONDS
    )
    ids = assign_ids(catalog)
    catalog_path = data / "catalog.json"
    catalog_path.write_text(json_dumps({
        "schema": "nstc-observability-catalog-v1",
        "max_n": MAX_EVENTS,
        "quotient": "order-and-record-preserving isomorphism",
        "assumptions": {
            "global_clock": False,
            "spatial_lattice": False,
            "event_indices_observer_visible": False,
            "order": "finite extensional causal partial order (reflexive storage)",
            "local_records": "arbitrary binary valuation; no persistence assumed",
        },
        "universes": [universe_to_json(u, ids[u]) for u in catalog],
    }), encoding="utf-8")

    # OBSERVER/INFERENCE: receives observations only and writes predictions
    # before the reveal/scoring routine is called.
    blind = make_blind_predictions(catalog, BASE_SCHEME)
    blind_path = data / "blind_predictions.json"
    blind_path.write_text(json_dumps(blind), encoding="utf-8")
    blind_reread = json.loads(blind_path.read_text(encoding="utf-8"))

    # REVEAL: every member of every fiber is scored as the withheld truth.
    scores = score_revealed_predictions(blind_reread, catalog)
    summary = summarize_experiment(catalog, blind_reread, scores)
    results = {
        "schema": "nstc-observability-results-v1",
        "experiment": "inaugural blinded observer/generator",
        "declared_model": {
            "universe": "(E, <=, lambda), finite poset plus lambda:E->{0,1}",
            "time": "causal order only; no global clock or timestamps",
            "observer_access": "anonymous multiset census of declared local views",
            "census_collection": "atemporal mathematical interface; no synchronization claim",
            "event_indices": "generator storage only; quotiented from observations",
            "space": "no primitive lattice, metric, dimension, or topology",
            "computation_claim": "observational inverse experiment, not a universal dynamics claim",
            "max_events": MAX_EVENTS,
            "enumeration": "exhaustive through n=5; n>=6 deliberately excluded",
            "deadline_guard_seconds": DEFAULT_TIMEOUT_SECONDS,
            "arithmetic": "exact integers, Booleans, and fractions.Fraction",
        },
        "observation_access": {
            "base": BASE_SCHEME,
            "extra_channels": list(EXTRA_SCHEMES),
            "targets_withheld_at_inference": list(TARGET_NAMES),
        },
        **summary,
        "artifacts": {
            "catalog": "data/catalog.json",
            "blind_predictions": "data/blind_predictions.json",
            "catalog_sha256": sha256(catalog_path),
            "blind_predictions_sha256": sha256(blind_path),
        },
        "claim_boundary": {
            "established_here": "finite exhaustive facts for this explicitly defined n<=5 model",
            "not_established": [
                "any asymptotic or n>=6 identifiability theorem",
                "a physical observation protocol or synchronization mechanism",
                "that principal-past access is the unique or correct physics",
                "that minimum-relation representatives are true by simplicity",
            ],
            "literature_status": "This is an exact laboratory formulation, not a claimed new poset reconstruction theorem; no novelty claim is made without the requested separate prior-art review.",
        },
    }

    # Independent checker and adversarial mutation tests are part of the run.
    results_path = data / "results.json"
    results_path.write_text(json_dumps(results), encoding="utf-8")
    mutation = run_mutation_suite(catalog, blind_reread)
    (data / "mutation_report.json").write_text(json_dumps(mutation), encoding="utf-8")
    checker = verify_all(lab)
    (data / "checker_report.json").write_text(json_dumps(checker), encoding="utf-8")
    results["independent_checker"] = checker
    results["adversarial_mutations"] = mutation
    results["runtime"] = {
        "elapsed_seconds_exact_ceiling": int(time.monotonic() - started + 1),
        "note": "Runtime is operational metadata, not an exact mathematical result.",
    }
    results_path.write_text(json_dumps(results), encoding="utf-8")
    # Re-run after embedding reports so the checker sees the final file.
    checker = verify_all(lab)
    assert checker["status"] == "passed"
    assert mutation["all_killed"] is True
    print(json_dumps({
        "status": "passed",
        "catalog_size": len(catalog),
        "base_fibers": results["base_observability"]["fibers"],
        "blind_forced_structure_exact": results["blind_scores"]["structure"]["forced_minimal_exact_agreement"]["exact"],
        "mutations_killed": f"{mutation['killed']}/{mutation['total']}",
        "elapsed_seconds": results["runtime"]["elapsed_seconds_exact_ceiling"],
    }))


if __name__ == "__main__":
    main()
