"""Frozen R4 dataset specification and pure public-data transforms.

This module contains only the frozen dataset parameters (from
PREREGISTRATION.md), the deterministic spec builders, and pure transforms of
serialized public fabrics used by the generator and observer stages.  It does
not import the generator, observers, truth computations or evaluator, so the
orchestrator can import the spec without violating role separation.
"""

from __future__ import annotations

import random

# --- frozen dataset specification (see PREREGISTRATION.md) -----------------
STRUCTURED_MASTER_SEEDS = [98001, 98002, 98003, 98004]
CA_RULES = [0, 204, 170, 90, 60, 150, 110]
ASYNC_RULES = ["set1", "toggle", "xor_pair", "and_pair", "maj3", "xor3"]
CONSTRAINT_RULES = ["const_set1", "copy_left", "xor_sides", "and_sides", "majority", "xor_all"]
ORBITS = ["uniform", "single", "two", "three", "sparse", "alternating"]
FAMILY_INDEX = {"ca": 1, "async": 2, "constraint": 3, "ca_reversible": 4, "async_swap": 5}
CA_N, CA_T = 16, 8
ASYNC_N, ASYNC_STEPS = 16, 96

PERIOD2_CONFIGS = [(4, 14), (5, 12), (6, 11), (4, 16), (5, 14), (6, 13)]
PERIOD2_SEEDS = [98101, 98102, 98103, 98104, 98105, 98106]
DUP_DEPTHS = [5, 5, 6, 7]
DUP_SEEDS = [98111, 98112, 98113, 98114]
NOISE_CONFIGS = [
    (48, 0.06), (64, 0.08), (96, 0.10), (48, 0.10), (64, 0.06), (96, 0.08),
    (64, 0.10), (96, 0.06), (48, 0.08), (96, 0.10), (64, 0.08), (48, 0.06),
]
NOISE_SEEDS = list(range(98201, 98213))

LABEL_SHUFFLE_SEED = 441004


def structured_seed(master: int, family: str, rule_idx: int, orbit: str) -> int:
    return (master * 100000 + FAMILY_INDEX[family] * 1000 + rule_idx * 10 +
            ORBITS.index(orbit))


def build_structured_spec() -> list:
    spec = []
    for rep, master in enumerate(STRUCTURED_MASTER_SEEDS):
        for ridx, rule in enumerate(CA_RULES):
            for orbit in ORBITS:
                spec.append({
                    "example_id": f"ca-r{rule}-{orbit}-rep{rep}",
                    "generator": "ca", "family": "ca", "replicate": rep,
                    "params": {"rule": rule, "seed": structured_seed(master, "ca", ridx, orbit),
                               "orbit": orbit, "N": CA_N, "T": CA_T},
                })
        for ridx, rule in enumerate(ASYNC_RULES):
            for orbit in ORBITS:
                spec.append({
                    "example_id": f"async-{rule}-{orbit}-rep{rep}",
                    "generator": "async", "family": "async_rewrite", "replicate": rep,
                    "params": {"rule": rule, "seed": structured_seed(master, "async", ridx, orbit),
                               "orbit": orbit, "N": ASYNC_N, "steps": ASYNC_STEPS},
                })
        for ridx, rule in enumerate(CONSTRAINT_RULES):
            for orbit in ORBITS:
                spec.append({
                    "example_id": f"constraint-{rule}-{orbit}-rep{rep}",
                    "generator": "constraint", "family": "constraint_network", "replicate": rep,
                    "params": {"rule": rule, "seed": structured_seed(master, "constraint", ridx, orbit),
                               "orbit": orbit, "N": ASYNC_N, "steps": ASYNC_STEPS},
                })
        for orbit in ORBITS:
            spec.append({
                "example_id": f"revpairs-{orbit}-rep{rep}",
                "generator": "ca_reversible", "family": "ca_reversible", "replicate": rep,
                "params": {"seed": structured_seed(master, "ca_reversible", 0, orbit),
                           "orbit": orbit, "N": CA_N, "T": CA_T},
            })
            spec.append({
                "example_id": f"asyncswap-{orbit}-rep{rep}",
                "generator": "async_swap", "family": "async_swap", "replicate": rep,
                "params": {"seed": structured_seed(master, "async_swap", 0, orbit),
                           "orbit": orbit, "N": ASYNC_N, "steps": ASYNC_STEPS},
            })
    return spec


def build_control_spec() -> list:
    spec = []
    for i, ((N, layers), seed) in enumerate(zip(PERIOD2_CONFIGS, PERIOD2_SEEDS)):
        spec.append({"example_id": f"control-period2-{i}", "generator": "period2",
                     "family": "control_period2", "replicate": 0,
                     "params": {"seed": seed, "N": N, "layers": layers}})
    for i, (depth, seed) in enumerate(zip(DUP_DEPTHS, DUP_SEEDS)):
        spec.append({"example_id": f"control-duplication-{i}", "generator": "duplication",
                     "family": "control_duplication", "replicate": 0,
                     "params": {"seed": seed, "depth": depth}})
    for i, ((n, p), seed) in enumerate(zip(NOISE_CONFIGS, NOISE_SEEDS)):
        spec.append({"example_id": f"control-noise-{i}", "generator": "noise",
                     "family": "control_noise", "replicate": 0,
                     "params": {"seed": seed, "n": n, "edge_prob": p}})
    return spec


# ---------------------------------------------------------------------------
# pure transforms of serialized public fabrics (order/permutation diagnostics)
# ---------------------------------------------------------------------------

def permute_public_ids(public: dict, seed: int) -> dict:
    rng = random.Random(seed)
    n = len(public["events"])
    perm = list(range(n))
    rng.shuffle(perm)
    events = [{"id": perm[e["id"]], "label": e["label"],
               "preds": [perm[p] for p in e["preds"]]} for e in public["events"]]
    events.sort(key=lambda e: e["id"])
    return {"format": public["format"], "events": events}


def shuffle_event_order(public: dict, seed: int) -> dict:
    rng = random.Random(seed)
    events = [dict(e, preds=list(e["preds"])) for e in public["events"]]
    rng.shuffle(events)
    return {"format": public["format"], "events": events}


def shuffle_preds_order(public: dict, seed: int) -> dict:
    """Independently reshuffle each event's anonymous predecessor list."""
    rng = random.Random(seed)
    events = []
    for e in public["events"]:
        ps = list(e["preds"])
        rng.shuffle(ps)
        events.append({"id": e["id"], "label": e["label"], "preds": ps})
    return {"format": public["format"], "events": events}


def shuffled_labels(public: dict, seed: int) -> dict:
    rng = random.Random(seed)
    labels = [e["label"] for e in public["events"]]
    rng.shuffle(labels)
    events = [{"id": e["id"], "label": labels[e["id"]], "preds": list(e["preds"])}
              for e in public["events"]]
    return {"format": public["format"], "events": events}
