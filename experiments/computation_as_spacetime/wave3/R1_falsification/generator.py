"""Generator for Wave-3 R1 generativity falsification suite.

Only this module knows family names, seeds, construction programs and truth.
Public records contain only opaque ids, parent links, local gate truth tables
and 8-bit operational outputs.  Family/seed/role/depth metadata is stripped.
"""

from __future__ import annotations

import hashlib
import itertools
import random

FORMAT = "wave3_r1_generativity_fabric_v1"
PROBE_WORDS = [[(i >> 2) & 1, (i >> 1) & 1, i & 1] for i in range(8)]
D_MAX = 20

X, Y, Z = 0xF0, 0xCC, 0xAA
UNARY_ID = (0, 1)
UNARY_NOT = (1, 0)
XOR2 = (0, 1, 1, 0)
PROJ_LEFT = (0, 0, 1, 1)
ALL_BINARY = [tuple(bits) for bits in itertools.product((0, 1), repeat=4)]
ALL_TERNARY = [tuple(bits) for bits in itertools.product((0, 1), repeat=8)]

FAMILIES = [
    "POS-C8", "POS-VN", "POS-GENRAF",
    "NEG-CYC", "NEG-DUP", "NEG-NOISE", "NEG-FSM", "NEG-ENUM",
    "NEG-NEUTRAL", "NEG-REPAIR", "NEG-CONFLICT",
    "NEG-TOWER",
]
POSITIVES = ["POS-C8", "POS-VN", "POS-GENRAF"]
STERILE = ["NEG-CYC", "NEG-DUP", "NEG-NOISE", "NEG-FSM", "NEG-ENUM",
           "NEG-NEUTRAL", "NEG-REPAIR", "NEG-CONFLICT"]
BOUNDARY = ["NEG-TOWER"]
ROLE = {f: "positive" for f in POSITIVES}
ROLE.update({f: "sterile" for f in STERILE})
ROLE.update({f: "boundary" for f in BOUNDARY})

FORBIDDEN_KEYS = {
    "family", "seed", "role", "rule", "truth", "ground_truth", "depth",
    "stage", "intended_h", "token", "target",
}


def popcount8(v: int) -> int:
    return bin(v & 0xFF).count("1")


def token_of(v: int) -> int:
    return popcount8(v) % 3


def apply_gate(gate, outs):
    k = len(outs)
    if k == 0:
        raise ValueError("apply_gate requires a parent")
    if len(gate) != (1 << k):
        raise ValueError("gate arity mismatch")
    out = 0
    for probe in range(8):
        idx = 0
        for j in range(k):
            idx = (idx << 1) | ((outs[j] >> probe) & 1)
        out |= (gate[idx] & 1) << probe
    return out


def essential(gate, outs, j: int) -> bool:
    base = apply_gate(gate, outs)
    abl = list(outs)
    abl[j] = 0
    return apply_gate(gate, abl) != base


def seed_int(family: str, index: int) -> int:
    h = hashlib.sha256(f"WAVE3_R1_GEN_V1|{family}|{index}".encode()).hexdigest()
    return int(h[:16], 16)


def opaque_id(family: str, seed: int, index: int) -> str:
    h = hashlib.sha256(f"WAVE3_R1_GEN_V1|ID|{family}|{seed}|{index}".encode()).hexdigest()
    return h[:32]


def _spec(parents, gate, output):
    return {"parents": list(parents), "gate": None if gate is None else tuple(gate),
            "output": int(output) & 0xFF}


def _search_extension(prev_out, binary_opts, ternary_pairs, seen, rng,
                      target_token=None, allow_ternary=True):
    """Find a gate extension of prev_out with a new, prev-essential output."""
    candidates = []
    for oi, other in enumerate(binary_opts):
        for gate in ALL_BINARY:
            candidates.append((gate, (prev_out, other)))
    if allow_ternary:
        for p1, p2 in ternary_pairs:
            for gate in ALL_TERNARY:
                candidates.append((gate, (prev_out, p1, p2)))
    rng.shuffle(candidates)

    def pick(use_target):
        for gate, outs in candidates:
            out = apply_gate(gate, outs)
            if out in seen or out in (0x00, 0xFF):
                continue
            if use_target and token_of(out) != target_token:
                continue
            if not all(essential(gate, outs, j) for j in range(len(outs))):
                continue
            return gate, outs, out
        return None

    if target_token is not None:
        got = pick(True)
        if got is not None:
            return got
    got = pick(False)
    if got is None:
        raise RuntimeError("no new essential extension found")
    return got


def champernowne_tokens(n: int):
    out = []
    length = 1
    while len(out) < n:
        for word in itertools.product(range(3), repeat=length):
            out.append(word[-1])
            if len(out) >= n:
                break
        length += 1
    return out


def _base_specs():
    return [_spec([], None, X), _spec([], None, Y), _spec([], None, Z)]


def _gen_pos_c8(seed):
    rng = random.Random(seed)
    specs = _base_specs()
    seen = {X, Y, Z}
    prev = 0
    smap = {X: 0, Y: 1, Z: 2}
    for _ in range(D_MAX):
        gate, outs, out = _search_extension(
            specs[prev]["output"], [X, Y, Z], [(Y, Z)], seen, rng,
            allow_ternary=True)
        if len(outs) == 2:
            parents = [prev, smap[outs[1]]]
        else:
            parents = [prev, 1, 2]
        specs.append(_spec(parents, gate, out))
        seen.add(out)
        prev = len(specs) - 1
    return specs


def _gen_pos_vn(seed):
    rng = random.Random(seed)
    specs = _base_specs() + [_spec([], None, 0x96)]
    seen = {X, Y, Z, 0x96}
    prev = 0
    desc_idx = 3
    for _ in range(D_MAX):
        gate, outs, out = _search_extension(
            specs[prev]["output"], [X, Y, Z, 0x96], [(Y, Z)], seen, rng,
            allow_ternary=True)
        if len(outs) == 2:
            other_idx = {X: 0, Y: 1, Z: 2, 0x96: 3}[outs[1]]
            parents = [prev, other_idx]
        else:
            parents = [prev, 1, 2]
        specs.append(_spec(parents, gate, out))
        seen.add(out)
        prev = len(specs) - 1
        # copy the passive description (same operational type; no new type)
        specs.append(_spec([desc_idx], UNARY_ID, 0x96))
    return specs


def _gen_pos_genraf(seed):
    rng = random.Random(seed)
    specs = _base_specs()
    food = [0, 1, 2]
    seen = {X, Y, Z}
    prev = 0
    for _ in range(D_MAX):
        opts = [specs[i]["output"] for i in food]
        gate, outs, out = _search_extension(
            specs[prev]["output"], opts, [], seen, rng, allow_ternary=False)
        sub_out = outs[1]
        sub_idx = next(i for i in food if specs[i]["output"] == sub_out)
        specs.append(_spec([prev, sub_idx], gate, out))
        seen.add(out)
        prev = len(specs) - 1
        food.append(prev)
    return specs


def _gen_neg_cyc(seed):
    specs = [_spec([], None, X)]
    prev = 0
    for _ in range(D_MAX):
        out = apply_gate(UNARY_NOT, (specs[prev]["output"],))
        specs.append(_spec([prev], UNARY_NOT, out))
        prev = len(specs) - 1
    return specs


def _gen_neg_dup(seed):
    specs = [_spec([], None, X)]
    prev = 0
    for _ in range(D_MAX):
        out = specs[prev]["output"]
        specs.append(_spec([prev], UNARY_ID, out))
        specs.append(_spec([prev], UNARY_ID, out))
        prev = len(specs) - 2
    return specs


def _gen_neg_noise(seed):
    rng = random.Random(seed ^ 0x5EED)
    n = 24
    outs = [rng.randrange(256) for _ in range(n)]
    return [_spec([], None, o) for o in outs]


def _gen_neg_fsm(seed):
    specs = _base_specs()
    prev = 0
    for s in range(1, D_MAX + 1):
        if s % 2 == 1:
            gate = XOR2
            outs = (specs[prev]["output"], Z)
            specs.append(_spec([prev, 2], gate, apply_gate(gate, outs)))
        else:
            gate = UNARY_NOT
            outs = (specs[prev]["output"],)
            specs.append(_spec([prev], gate, apply_gate(gate, outs)))
        prev = len(specs) - 1
    return specs


def _gen_neg_enum(seed):
    return [_spec([], None, (i + 1) * 11 % 256 if (i + 1) * 11 % 256 else 1)
            for i in range(D_MAX + 1)]


def _gen_neg_neutral(seed):
    specs = [_spec([], None, X)]
    prev = 0
    for s in range(1, D_MAX + 1):
        if s % 2 == 1:
            specs.append(_spec([prev], UNARY_ID, specs[prev]["output"]))
        else:
            specs.append(_spec([prev, 1], PROJ_LEFT, specs[prev]["output"]))
        prev = len(specs) - 1
    return specs


def _gen_neg_repair(seed):
    specs = [_spec([], None, X)]
    prev = 0
    for _ in range(D_MAX):
        specs.append(_spec([prev], UNARY_ID, specs[prev]["output"]))
        prev = len(specs) - 1
    return specs


def _gen_neg_conflict(seed):
    rng = random.Random(seed ^ 0xC0FFEE)
    specs = _base_specs()
    good_gates = []
    for gate in ALL_BINARY:
        outs = (X, Y)
        if apply_gate(gate, outs) != apply_gate(gate, (0, Y)) and apply_gate(gate, outs) != X:
            good_gates.append(gate)
    for s in range(D_MAX):
        other = 1 if s % 2 == 0 else 2
        gate = rng.choice(good_gates)
        out1 = apply_gate(gate, (X, specs[other]["output"]))
        out2 = out1 ^ 0xFF
        specs.append(_spec([0, other], gate, out1))
        specs.append(_spec([0, other], gate, out2))
    return specs


def _gen_neg_tower(seed):
    rng = random.Random(seed)
    specs = _base_specs()
    seen = {X, Y, Z}
    prev = 0
    targets = champernowne_tokens(D_MAX)
    smap = {X: 0, Y: 1, Z: 2}
    for s in range(D_MAX):
        gate, outs, out = _search_extension(
            specs[prev]["output"], [X, Y, Z], [(Y, Z)], seen, rng,
            target_token=targets[s], allow_ternary=True)
        if len(outs) == 2:
            parents = [prev, smap[outs[1]]]
        else:
            parents = [prev, 1, 2]
        specs.append(_spec(parents, gate, out))
        seen.add(out)
        prev = len(specs) - 1
    return specs


_BUILDERS = {
    "POS-C8": _gen_pos_c8, "POS-VN": _gen_pos_vn, "POS-GENRAF": _gen_pos_genraf,
    "NEG-CYC": _gen_neg_cyc, "NEG-DUP": _gen_neg_dup, "NEG-NOISE": _gen_neg_noise,
    "NEG-FSM": _gen_neg_fsm, "NEG-ENUM": _gen_neg_enum, "NEG-NEUTRAL": _gen_neg_neutral,
    "NEG-REPAIR": _gen_neg_repair, "NEG-CONFLICT": _gen_neg_conflict,
    "NEG-TOWER": _gen_neg_tower,
}


def generate(family: str, seed: int):
    """Return (public_record, truth_dict)."""
    if family not in _BUILDERS:
        raise ValueError(f"unknown family {family}")
    specs = _BUILDERS[family](seed)
    ids = [opaque_id(family, seed, i) for i in range(len(specs))]
    modules = []
    for i, sp in enumerate(specs):
        modules.append({
            "id": ids[i],
            "parents": [ids[p] for p in sp["parents"]],
            "gate": None if sp["gate"] is None else list(sp["gate"]),
            "output": format(sp["output"], "08b"),
        })
    rng = random.Random(seed ^ 0xA5A5)
    rng.shuffle(modules)
    public = {"format": FORMAT, "probe_words": PROBE_WORDS, "modules": modules}
    truth = {
        "family": family, "role": ROLE[family], "seed": seed,
        "n_modules": len(specs), "d_max": D_MAX,
        "is_deterministic": family != "NEG-NOISE",
        "note": "finite-horizon proxy; not evidence of unbounded generativity",
    }
    return public, truth


def contains_forbidden_public_metadata(public) -> bool:
    text = repr(public)
    for fam in FAMILIES:
        if fam in text:
            return True
    def walk(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in FORBIDDEN_KEYS:
                    return True
                if walk(v):
                    return True
        elif isinstance(obj, list):
            return any(walk(v) for v in obj)
        return False
    return walk(public)
