"""R3 blind observer (Wave 4).

Receives ONLY public records {"format","tokens"}; never imports generator. Computes the
frozen multi-axis features and the non-saturating observer-relative G2 test.
"""

import math

MAX_ORDER = 32
ALPHA = 0.02
NOVELTY_DELTA = 0.5
LEARN_DELTA = 0.20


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
    out = 0
    for i in range(8):
        abit = (a >> (7 - i)) & 1
        bbit = (b >> (7 - i)) & 1
        bit = abit if i % 2 == 0 else bbit
        out = (out << 1) | bit
    return out & 0xFF


def _blocks(tokens):
    return [bits_to_block(tokens[8 * i: 8 * i + 8]) for i in range(len(tokens) // 8)]


def _is_explained(w, earlier):
    """Explained from the most recent earlier type a and up to the 3 types before it.

    Restricting operands avoids the saturation where a large pool of earlier bytes explains
    almost any 8-bit word (noise).
    """
    earlier = list(earlier)
    if not earlier:
        return False
    a = earlier[-1]
    partners = earlier[-4:-1]  # up to three most recently first-occurring earlier types
    if w == ((~a) & 0xFF):
        return True
    for r in range(1, 8):
        if w == rotl8(a, r) or w == rotl8(a, 8 - r):
            return True
    for b in partners:
        if (w == (a ^ b) or w == (a | b) or w == (a & b)
                or w == interleave8(a, b)
                or w == (((~a) & 0xFF) ^ b)
                or w == ((a ^ b) ^ 0xFF)):
            return True
    return False


def _late_new_fraction(blocks):
    seen = set(blocks[:24])
    new = 0
    for w in blocks[24:32]:
        if w not in seen:
            new += 1
        seen.add(w)
    return new / 8.0


def _incorporation(blocks):
    earlier = []
    seen = set()
    first_pos = {}
    for i, w in enumerate(blocks):
        if w not in seen:
            seen.add(w)
            earlier.append(w)
            first_pos[w] = i
    new_after_3 = [w for w in earlier if first_pos[w] > 3]
    if not new_after_3:
        return 0.0, 0, 0
    explained = 0
    for w in new_after_3:
        prior = [u for u in earlier if first_pos[u] < first_pos[w]]
        if _is_explained(w, prior):
            explained += 1
    return explained / len(new_after_3), len(new_after_3), explained


def _persistence(blocks):
    counts = {}
    for w in blocks:
        counts[w] = counts.get(w, 0) + 1
    if not counts:
        return 0.0
    return sum(1 for v in counts.values() if v >= 2) / len(counts)


def _block_period(blocks):
    for q in range(1, 17):
        ok = True
        for i in range(8 + q, len(blocks)):
            if blocks[i] != blocks[i - q]:
                ok = False
                break
        if ok:
            return q
    return 0


class GrowingContextPredictor:
    """Variable-order PPM-style predictor with unbounded context table (no state cap)."""

    def __init__(self, max_order=MAX_ORDER, alpha=ALPHA):
        self.max_order = max_order
        self.alpha = alpha
        self.table = {}

    def _keys(self, history):
        m = min(self.max_order, len(history))
        keys = []
        code = 0
        for L in range(1, m + 1):
            code |= (history[-L] & 1) << (L - 1)
            keys.append((L, code))
        return keys

    def update(self, history, bit):
        for key in self._keys(history):
            entry = self.table.get(key)
            if entry is None:
                entry = [0, 0]
                self.table[key] = entry
            entry[bit] += 1

    def train(self, tokens, upto):
        for i in range(upto):
            self.update(tokens[:i], tokens[i])
        return self

    def predict(self, history):
        keys = self._keys(history)
        for key in reversed(keys):  # longest first
            entry = self.table.get(key)
            if entry is not None:
                c0, c1 = entry
                tot = c0 + c1
                return (c1 + self.alpha) / (tot + 2 * self.alpha)
        return 0.5

    def snapshot(self):
        return {k: (v[0], v[1]) for k, v in self.table.items()}

    def state_count(self):
        return len(self.table)


class FrozenContextPredictor:
    """Read-only snapshot of a GrowingContextPredictor trained at a cutoff."""

    def __init__(self, table, alpha=ALPHA):
        self.table = table
        self.alpha = alpha

    def predict(self, history):
        m = min(MAX_ORDER, len(history))
        code = 0
        keys = []
        for L in range(1, m + 1):
            code |= (history[-L] & 1) << (L - 1)
            keys.append((L, code))
        for key in reversed(keys):
            entry = self.table.get(key)
            if entry is not None:
                c0, c1 = entry
                tot = c0 + c1
                return (c1 + self.alpha) / (tot + 2 * self.alpha)
        return 0.5


def _frozen_losses(tokens, cutoff, snapshot):
    """Frozen model trained on tokens[:cutoff]; prequential log-loss on suffix."""
    model = FrozenContextPredictor(snapshot)
    losses = []
    for i in range(cutoff, len(tokens)):
        p = model.predict(tokens[:i])
        p = min(max(p, 1e-12), 1 - 1e-12)
        obs = tokens[i]
        loss = -math.log(p if obs == 1 else 1 - p)
        losses.append(loss)
    return losses


def _g2_features(tokens):
    # Single training pass; snapshot context tables at the frozen cutoffs.
    trainer = GrowingContextPredictor()
    prev = 0
    snapshots = {}
    states = {}
    for t in (32, 64, 128, 160, 256):
        for i in range(prev, t):
            trainer.update(tokens[:i], tokens[i])
        prev = t
        snapshots[t] = trainer.snapshot()
        states[t] = trainer.state_count()

    # Novelty: frozen t=64 predictor; cumulative loss [64,128) vs [64,256)
    losses64 = _frozen_losses(tokens, 64, snapshots[64])
    cum128 = sum(losses64[: 128 - 64])
    cum256 = sum(losses64)
    novelty_delta = cum256 - cum128
    novelty_pass = novelty_delta > NOVELTY_DELTA

    # Learnability: same held-out window [160,256) scored by frozen predictors trained at
    # t=32 vs t=160 (longer causal history must reduce loss on the common future suffix).
    l32_all = _frozen_losses(tokens, 32, snapshots[32])
    l32_common = l32_all[160 - 32:]
    l160 = _frozen_losses(tokens, 160, snapshots[160])
    mean32 = sum(l32_common) / len(l32_common)
    mean160 = sum(l160) / len(l160)
    learn_delta = mean32 - mean160
    learn_pass = learn_delta > LEARN_DELTA

    s64, s128, s256 = states[64], states[128], states[256]
    return {
        "a5_novelty_delta": novelty_delta,
        "a5_learn_delta": learn_delta,
        "a5_novelty_pass": bool(novelty_pass),
        "a5_learn_pass": bool(learn_pass),
        "a5_G2": int(bool(novelty_pass and learn_pass)),
        "state_64": s64,
        "state_128": s128,
        "state_256": s256,
        "state_growth": bool(s256 > s128),
    }


def observe_record(record):
    tokens = record["tokens"]
    blocks = _blocks(tokens)
    a1 = _late_new_fraction(blocks)
    a2, a2_n, a2_e = _incorporation(blocks)
    a3 = _persistence(blocks)
    period = _block_period(blocks)
    g2 = _g2_features(tokens)
    out = {
        "n_tokens": len(tokens),
        "distinct_blocks": len(set(blocks)),
        "a1_new_late": a1,
        "a2_incorporation": a2,
        "a2_new_count": a2_n,
        "a2_explained_count": a2_e,
        "a3_persistence": a3,
        "a4_nonperiodic": int(period == 0),
        "a4_block_period": period,
    }
    out.update(g2)
    return out


def observe(records):
    return [observe_record(r) for r in records]


def certificate(feat):
    """Multi-axis structural certificate (axes 1,2,4). Axis 5 (observer-relative G2) is
    reported separately as a diagnostic, not folded into the fabric certificate."""
    return bool(
        feat["a1_new_late"] >= 0.0625
        and feat["a2_incorporation"] >= 0.25
        and feat["a4_nonperiodic"] == 1
    )
