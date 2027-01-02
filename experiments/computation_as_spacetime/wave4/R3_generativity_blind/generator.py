"""R3 blind transcript generator (Wave 4).

Only this module knows families/seeds/rules. It emits public records containing ONLY
{"format": "blind_binary_transcript_v1", "tokens": [256 bits]} and a separate truth list.
"""

import random

FORMAT = "blind_binary_transcript_v1"
N_BLOCKS = 32
TOKEN_LEN = 256

POSITIVE_FAMILIES = ["POS-ACCUM-XOR", "POS-ACCUM-ROT", "POS-ACCUM-CMP"]
CONTROL_FAMILIES = [
    "NEG-2CYC",
    "NEG-DUP",
    "NEG-NOISE",
    "NEG-FSM",
    "NEG-TOWER",
    "NEG-REPAIR",
]
ALL_FAMILIES = POSITIVE_FAMILIES + CONTROL_FAMILIES


def block_to_bits(w):
    w &= 0xFF
    return [(w >> (7 - i)) & 1 for i in range(8)]


def bits_to_block(bits):
    w = 0
    for b in bits:
        w = (w << 1) | (b & 1)
    return w


def rotl8(a, r):
    a &= 0xFF
    r %= 8
    return ((a << r) | (a >> (8 - r))) & 0xFF


def interleave8(a, b):
    """Bit-interleave: even positions (from MSB) from a, odd from b."""
    out = 0
    for i in range(8):
        abit = (a >> (7 - i)) & 1
        bbit = (b >> (7 - i)) & 1
        bit = abit if i % 2 == 0 else bbit
        out = (out << 1) | bit
    return out & 0xFF


def _gen_positive(family, seed):
    # Deterministic retry over derived initial seeds keeps the construction op fixed:
    # new type = op(most recent pool type a, one of the 3 types before a) or rotl(a, r).
    for attempt in range(2000):
        rng = random.Random(seed * 100003 + attempt * 7919 + 17)
        pool = list(rng.sample(range(1, 256), 4))
        blocks = list(pool)  # indices 0..3
        ok = True

        def make_new():
            a = pool[-1]
            partners = pool[-4:-1]
            if family == "POS-ACCUM-XOR":
                order = list(partners)
                rng.shuffle(order)
                for b in order:
                    w = a ^ b
                    if w != 0 and w not in pool:
                        return w
                return None
            if family == "POS-ACCUM-ROT":
                order = list(range(1, 8))
                rng.shuffle(order)
                for r in order:
                    w = rotl8(a, r)
                    if w != 0 and w not in pool:
                        return w
                return None
            order = list(partners)  # POS-ACCUM-CMP
            rng.shuffle(order)
            for b in order:
                w = (((~a) & 0xFF) ^ b) & 0xFF
                if w != 0 and w not in pool:
                    return w
            return None

        old_cursor = [rng.randrange(len(pool))]

        def old_pick(n):
            # deterministic cyclic pool selection (seed-determined), avoids immediate repeats
            out = []
            for _ in range(n):
                w = None
                for _try in range(len(pool) + 1):
                    cand = pool[old_cursor[0] % len(pool)]
                    old_cursor[0] += 1
                    if not out or cand != out[-1]:
                        w = cand
                        break
                if w is None:
                    w = pool[0]
                out.append(w)
            return out

        for i in range(4, 20):
            if i % 4 == 0:
                w = make_new()
                if w is None:
                    ok = False
                    break
                pool.append(w)
                blocks.append(w)
            else:
                blocks.append(old_pick(1)[0])
        if not ok:
            continue
        blocks.extend(old_pick(4))
        w = make_new()
        if w is None:
            continue
        pool.append(w)
        blocks.append(w)
        blocks.extend(old_pick(3))
        blocks.extend(old_pick(4))
        if len(blocks) != N_BLOCKS:
            continue
        return blocks
    raise RuntimeError("positive construction retry exhausted")


def _gen_2cyc(seed):
    rng = random.Random(seed)
    a, b = rng.sample(range(1, 256), 2)
    return [a, b] * (N_BLOCKS // 2)


def _gen_dup(seed):
    rng = random.Random(seed)
    a, b = rng.sample(range(1, 256), 2)
    return [a, a, b, b] * (N_BLOCKS // 4)


def _gen_noise(seed):
    rng = random.Random(seed)
    # blocks random; record tokens are iid bits (block grouping is the observer's choice)
    return [rng.getrandbits(8) for _ in range(N_BLOCKS)]


def _gen_fsm(seed):
    rng = random.Random(seed)
    outs = rng.sample(range(1, 256), 3)
    return [outs[i % 3] for i in range(N_BLOCKS)]


def _gen_tower(seed):
    rng = random.Random(seed)
    for _ in range(200):
        leaves = rng.sample(range(1, 256), 8)
        # complete binary tree depth 3, postorder; internal = XOR of children
        level = [(w,) for w in leaves]
        all_nodes = set(leaves)
        ok = True
        for _lvl in range(3):
            nxt = []
            for j in range(0, len(level), 2):
                node = level[j][0] ^ level[j + 1][0]
                if node == 0 or node in all_nodes:
                    ok = False
                    break
                all_nodes.add(node)
                nxt.append((node, level[j], level[j + 1]))
            if not ok:
                break
            level = nxt
        if not ok:
            continue

        seq = []

        def emit(node):
            if len(node) == 1:
                seq.append(node[0])
            else:
                emit(node[1])
                emit(node[2])
                seq.append(node[0])

        emit(level[0])
        if len(seq) != 15:
            continue
        blocks = list(seq) + list(seq) + list(seq[:2])
        return blocks[:N_BLOCKS]
    raise RuntimeError("tower construction failed")


def _gen_repair(seed):
    rng = random.Random(seed)
    cyc = rng.sample(range(1, 256), 4)
    blocks = []
    for i in range(N_BLOCKS):
        base = cyc[i % 4]
        if i % 9 == 5:
            w = base ^ 0x01  # injected single-bit error
        elif i % 9 == 6:
            w = cyc[(i - 1) % 4]  # exact repair copy of the uncorrupted block
        else:
            w = base
        blocks.append(w)
    return blocks


def _family_blocks(family, seed):
    if family in POSITIVE_FAMILIES:
        return _gen_positive(family, seed)
    if family == "NEG-2CYC":
        return _gen_2cyc(seed)
    if family == "NEG-DUP":
        return _gen_dup(seed)
    if family == "NEG-NOISE":
        # emit actual iid tokens rather than clean 8-bit words
        rng = random.Random(seed)
        return None, [rng.getrandbits(1) for _ in range(TOKEN_LEN)]
    if family == "NEG-FSM":
        return _gen_fsm(seed)
    if family == "NEG-TOWER":
        return _gen_tower(seed)
    if family == "NEG-REPAIR":
        return _gen_repair(seed)
    raise ValueError(family)


def record_tokens(family, seed):
    res = _family_blocks(family, seed)
    if isinstance(res, tuple):
        return res[1]
    blocks = res
    tokens = []
    for w in blocks:
        tokens.extend(block_to_bits(w))
    return tokens


def public_record(tokens):
    return {"format": FORMAT, "tokens": list(tokens)}


def _gadget_word(kind, seed):
    if kind == "alt":
        return 0x55
    rng = random.Random(seed * 7919 + 13)
    return rng.randrange(1, 256)


def generate_all(master_seed_start=510001, n_seeds=20, gadgets=True):
    """Returns (public_records, truth). Order is the caller's responsibility to shuffle."""
    records = []
    truth = []
    for fi, family in enumerate(ALL_FAMILIES):
        for si in range(n_seeds):
            seed = master_seed_start + si
            toks = record_tokens(family, seed)
            assert len(toks) == TOKEN_LEN and all(b in (0, 1) for b in toks)
            records.append(public_record(toks))
            truth.append({
                "family": family,
                "seed": seed,
                "positive": family in POSITIVE_FAMILIES,
                "kind": "main",
                "gadget": None,
                "k": 0,
            })
    if gadgets:
        # sterile gadget-only records
        for kind in ("alt", "noise"):
            for si in range(n_seeds):
                seed = master_seed_start + si
                w = _gadget_word(kind, seed)
                toks = []
                for _ in range(N_BLOCKS):
                    toks.extend(block_to_bits(w))
                records.append(public_record(toks))
                truth.append({
                    "family": "NEG-GADGET-ALT" if kind == "alt" else "NEG-GADGET-NOISE",
                    "seed": seed,
                    "positive": False,
                    "kind": "gadget_only",
                    "gadget": kind,
                    "k": N_BLOCKS,
                })
        # gadget-inflated positives
        for family in POSITIVE_FAMILIES:
            for si in range(n_seeds):
                seed = master_seed_start + si
                base = record_tokens(family, seed)
                for kind in ("alt", "noise"):
                    w = _gadget_word(kind, seed)
                    gbits = block_to_bits(w)
                    for k in (1, 2, 4):
                        toks = base[: TOKEN_LEN - 8 * k] + gbits * k
                        records.append(public_record(toks))
                        truth.append({
                            "family": family,
                            "seed": seed,
                            "positive": True,
                            "kind": "gadget_inflated",
                            "gadget": kind,
                            "k": k,
                        })
        # gadget-inflated sterile controls (B7: gadget must not create acceptance)
        for family in CONTROL_FAMILIES:
            for si in range(n_seeds):
                seed = master_seed_start + si
                base = record_tokens(family, seed)
                for kind in ("alt", "noise"):
                    w = _gadget_word(kind, seed)
                    gbits = block_to_bits(w)
                    for k in (1, 2, 4):
                        toks = base[: TOKEN_LEN - 8 * k] + gbits * k
                        records.append(public_record(toks))
                        truth.append({
                            "family": family,
                            "seed": seed,
                            "positive": False,
                            "kind": "control_gadget_inflated",
                            "gadget": kind,
                            "k": k,
                        })
    return records, truth
