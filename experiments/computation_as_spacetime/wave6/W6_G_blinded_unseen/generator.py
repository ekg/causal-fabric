"""W6-G generator: fresh finite causal universes, written to public/private files.

Run as a separate process:
    python3 -I generator.py --split eval --out-public public_fabrics.json \
        --out-truth truth_private.json

Fresh families (not used by Wave-2 L5, Wave-3 R2, Wave-4 R4):
  * geom_1d     : ring of L sites, radius-2 five-input neighbourhood, T=5 steps.
  * geom_2d     : nx x ny torus, von Neumann five-input neighbourhood, T=5 steps.
  * ctrl_random : matched random simple 5-regular bipartite layered DAG (no
                  ring/torus embedding), T=5 steps.
Block A has all-zero labels; Block B evolves labels under one of six fresh
totalistic truth tables from a random initial layer.

Public output contains only opaque public_id tokens, event ids, labels and
anonymous unordered predecessor id lists.  No family/rule/seed/block/config or
truth field is serialized publicly.  Truth is written to a separate private file.
All universe randomness is deterministic from SHA-256 domain-separated seeds.

Bundle order and public_id assignment are derived from a caller-supplied secret
salt (16 random bytes, hex) so that neither bundle position nor public_id leaks
the canonical (block, replicate, config, family) spec item without the secret.
The salt is passed only to this generator process (via --salt-hex or the
W6G_SALT_HEX environment variable) and never written to public output.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
from pathlib import Path

PUBLIC_BUNDLE_FORMAT = "w6g_public_bundle_v1"
PUBLIC_FABRIC_FORMAT = "w6g_causal_fabric_v1"
TRUTH_FORMAT = "w6g_private_truth_v1"
SEED_DOMAIN = "W6G_BLINDED_UNSEEN_V1"
TOKEN_DOMAIN = "W6G_PUBLIC_TOKEN_v1"
SALT_HEX_LEN = 32  # 16 bytes

# Frozen configurations (L, nx, ny); T = 5 for all.
CONFIGS = [
    (21, 3, 7),
    (24, 4, 6),
    (25, 5, 5),
    (27, 3, 9),
    (28, 4, 7),
    (30, 5, 6),
    (32, 4, 8),
    (33, 3, 11),
    (35, 5, 7),
    (36, 6, 6),
    (39, 3, 13),
    (40, 5, 8),
    (42, 6, 7),
    (45, 5, 9),
    (48, 6, 8),
    (49, 7, 7),
]
T = 5
FAMILIES = ("geom_1d", "geom_2d", "ctrl_random")
CLASS_OF = {"geom_1d": "1D", "geom_2d": "2D", "ctrl_random": "none"}
BLOCKS = (("constant", 1), ("dynamic", 2))

# Fresh totalistic truth tables on counts c = 0..5.
RULES = {
    "th2": (0, 0, 1, 1, 1, 1),
    "th3": (0, 0, 0, 1, 1, 1),
    "th4": (0, 0, 0, 0, 1, 1),
    "par5": (0, 1, 0, 1, 0, 1),
    "exact2": (0, 0, 1, 0, 0, 0),
    "even24": (0, 0, 1, 0, 1, 0),
}
RULE_NAMES = tuple(sorted(RULES))

FORBIDDEN_PUBLIC_KEYS = {
    "family", "block", "rule", "seed", "config_id", "dimension", "class",
    "truth", "ground_truth", "block_name", "split", "replicate", "nx", "ny",
    "coordinate", "timestamp", "rank", "layer", "orbit", "L", "T",
}


def _seed_int(text: str) -> int:
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:16], 16)


def example_seed(split: str, block: str, family: str, cfg_idx: int, replicate: int) -> int:
    text = "|".join([SEED_DOMAIN, split, block, family, f"cfg{cfg_idx:02d}", str(replicate)])
    return _seed_int(text)


def _random_regular_bipartite(L: int, rng: random.Random, degree: int = 5) -> list:
    """Constructive simple random-ish degree-regular bipartite graph.

    Starts from a circulant 5-regular bipartite graph and applies a fixed
    budget of random 2-switches (always maintaining simplicity and degrees).
    Direct and deterministic; no rejection loop.  left rows = current-layer
    nodes; each row's set is its predecessor columns.
    """
    adj = [set((r + j) % L for j in range(degree)) for r in range(L)]
    for _ in range(30 * L):
        a, b = rng.sample(range(L), 2)
        alist = tuple(adj[a])
        blist = tuple(adj[b])
        x = alist[rng.randrange(len(alist))]
        y = blist[rng.randrange(len(blist))]
        if x == y or y in adj[a] or x in adj[b]:
            continue
        adj[a].remove(x)
        adj[b].remove(y)
        adj[a].add(y)
        adj[b].add(x)
    return [tuple(sorted(a)) for a in adj]


def build_graph(family: str, L: int, nx: int, ny: int, rng: random.Random):
    """Return (layers, preds) where preds[uid] is a tuple of predecessor uids.

    Nodes are numbered layer by layer: uid = layer * L + position.
    layers[uid] = layer index.
    """
    n = (T + 1) * L
    preds = [tuple() for _ in range(n)]
    layers = [uid // L for uid in range(n)]
    if family == "geom_1d":
        for t in range(1, T + 1):
            base = t * L
            prev = (t - 1) * L
            for i in range(L):
                preds[base + i] = tuple(prev + ((i + o) % L) for o in (-2, -1, 0, 1, 2))
    elif family == "geom_2d":
        if nx * ny != L or nx < 3 or ny < 3:
            raise ValueError((L, nx, ny))
        offsets = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))
        for t in range(1, T + 1):
            base = t * L
            prev = (t - 1) * L
            for x in range(nx):
                for y in range(ny):
                    i = x * ny + y
                    preds[base + i] = tuple(
                        prev + (((x + dx) % nx) * ny + ((y + dy) % ny))
                        for dx, dy in offsets
                    )
    elif family == "ctrl_random":
        for t in range(1, T + 1):
            base = t * L
            prev = (t - 1) * L
            tab = _random_regular_bipartite(L, rng, 5)
            for r in range(L):
                preds[base + r] = tuple(prev + c for c in tab[r])
    else:
        raise ValueError(family)
    return layers, preds


def make_labels(block: str, rule_name: str, L: int, layers: list, preds: list,
                rng: random.Random) -> list:
    n = len(preds)
    if block == "constant":
        return [0] * n
    table = RULES[rule_name]
    p = 0.25 if rng.randrange(2) == 0 else 0.5
    init = [1 if rng.random() < p else 0 for _ in range(L)]
    while all(b == 0 for b in init) or all(b == 1 for b in init):
        init = [1 if rng.random() < p else 0 for _ in range(L)]
    labels = [0] * n
    for i in range(L):
        labels[i] = init[i]
    for t in range(1, T + 1):
        base = t * L
        for i in range(L):
            uid = base + i
            c = sum(labels[pred] for pred in preds[uid])
            labels[uid] = table[c]
    return labels


def validate_salt_hex(salt_hex: str) -> str:
    if not isinstance(salt_hex, str) or len(salt_hex) != SALT_HEX_LEN:
        raise ValueError(f"salt_hex must be {SALT_HEX_LEN} hex chars (16 bytes)")
    try:
        bytes.fromhex(salt_hex)
    except ValueError as exc:
        raise ValueError("salt_hex is not valid hex") from exc
    return salt_hex.lower()


def build_canonical_spec(split: str) -> list:
    """Unshuffled deterministic spec (used only for salt-based reconstruction/audit)."""
    spec = []
    for block, reps in BLOCKS:
        for rep in range(reps):
            for cfg_idx, (L, nx, ny) in enumerate(CONFIGS):
                for family in FAMILIES:
                    spec.append({
                        "block": block,
                        "replicate": rep,
                        "config_id": f"cfg{cfg_idx:02d}_L{L}_{nx}x{ny}",
                        "config_idx": cfg_idx,
                        "L": L, "nx": nx, "ny": ny, "T": T,
                        "family": family,
                        "seed": example_seed(split, block, family, cfg_idx, rep),
                    })
    return spec


def build_spec(split: str, salt_hex: str) -> list:
    """Salt-shuffled spec.  Without the secret salt the position->item map is unknown."""
    salt_hex = validate_salt_hex(salt_hex)
    spec = build_canonical_spec(split)
    rng = random.Random(_seed_int(f"{TOKEN_DOMAIN}|{salt_hex}|bundle_order|{split}"))
    rng.shuffle(spec)
    return spec


def public_id_for(split: str, index: int, salt_hex: str) -> str:
    salt_hex = validate_salt_hex(salt_hex)
    return hashlib.sha256(
        f"{TOKEN_DOMAIN}|{salt_hex}|{split}|{index}".encode("utf-8")
    ).hexdigest()[:16]


def generate_example(item: dict, split: str, index: int, salt_hex: str):
    """Return (public_example_dict, truth_record)."""
    rng = random.Random(item["seed"])
    L, nx, ny = item["L"], item["nx"], item["ny"]
    layers, preds = build_graph(item["family"], L, nx, ny, rng)
    rule_name = "constant" if item["block"] == "constant" else RULE_NAMES[rng.randrange(len(RULE_NAMES))]
    labels = make_labels(item["block"], rule_name, L, layers, preds, rng)
    n = len(preds)

    # Anonymous event ids and independently shuffled event / preds lists.
    perm = list(range(n))
    rng.shuffle(perm)
    events = []
    for old in range(n):
        ps = [perm[p] for p in preds[old]]
        rng.shuffle(ps)
        events.append({"id": perm[old], "label": labels[old], "preds": ps})
    rng.shuffle(events)

    public_id = public_id_for(split, index, salt_hex)
    public_example = {
        "public_id": public_id,
        "fabric": {"format": PUBLIC_FABRIC_FORMAT, "events": events},
    }
    truth = {
        "public_id": public_id,
        "block": item["block"],
        "family": item["family"],
        "class": CLASS_OF[item["family"]],
        "config_id": item["config_id"],
        "L": L, "nx": nx, "ny": ny, "T": item["T"],
        "replicate": item["replicate"],
        "rule": rule_name,
        "seed": item["seed"],
        "n_events": n,
    }
    return public_example, truth


def generate_all(split: str, salt_hex: str):
    salt_hex = validate_salt_hex(salt_hex)
    spec = build_spec(split, salt_hex)
    public_examples = []
    truth_examples = {}
    for index, item in enumerate(spec):
        pub, truth = generate_example(item, split, index, salt_hex)
        public_examples.append(pub)
        truth_examples[pub["public_id"]] = truth
    public_bundle = {"format": PUBLIC_BUNDLE_FORMAT, "examples": public_examples}
    truth_bundle = {
        "format": TRUTH_FORMAT,
        "split": split,
        "n_examples": len(public_examples),
        "examples": truth_examples,
    }
    return public_bundle, truth_bundle


def contains_forbidden_public_metadata(public_bundle: dict) -> list:
    """Return list of violations (should be empty)."""
    violations = []
    text = json.dumps(public_bundle, sort_keys=True, separators=(",", ":"))

    def walk(obj, path):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in FORBIDDEN_PUBLIC_KEYS:
                    violations.append(f"key:{path}.{k}")
                walk(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, f"{path}[{i}]")

    walk(public_bundle, "root")
    forbidden_tokens = list(FAMILIES) + list(RULE_NAMES) + [
        "geom_1d", "geom_2d", "ctrl_random", "cfg0", "W6G_", "truth",
        "private", "generator", "evaluator", "constant", "dynamic",
    ]
    for tok in forbidden_tokens:
        if tok in text:
            violations.append(f"token:{tok}")
    return violations


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("eval", "dev"), required=True)
    parser.add_argument("--out-public", required=True)
    parser.add_argument("--out-truth", required=True)
    parser.add_argument("--salt-hex", default=None,
                        help="32-hex-char secret salt; defaults to env W6G_SALT_HEX")
    args = parser.parse_args(argv)
    salt_hex = args.salt_hex if args.salt_hex is not None else os.environ.get("W6G_SALT_HEX")
    if not salt_hex:
        raise SystemExit("generator requires a secret salt via --salt-hex or W6G_SALT_HEX")
    salt_hex = validate_salt_hex(salt_hex)

    public_bundle, truth_bundle = generate_all(args.split, salt_hex)
    violations = contains_forbidden_public_metadata(public_bundle)
    if violations:
        raise SystemExit(f"public metadata violations: {violations[:10]}")

    public_path = Path(args.out_public)
    truth_path = Path(args.out_truth)
    public_path.parent.mkdir(parents=True, exist_ok=True)
    truth_path.parent.mkdir(parents=True, exist_ok=True)
    public_path.write_text(json.dumps(public_bundle, sort_keys=True, separators=(",", ":")) + "\n")
    truth_path.write_text(json.dumps(truth_bundle, sort_keys=True, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
