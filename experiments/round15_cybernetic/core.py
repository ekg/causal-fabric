"""Exact finite-state cybernetic core for Round-15 lane B3 (``cybernetic``).

This module is a standalone stdlib-only implementation of the exact finite
notions used by lane ``cybernetic-requisite``:

- canonical ECA / ring / background / defect conventions;
- exact finite disturbance-response tables and the hitting-number (requisite
  variety) analysis;
- finite deterministic plant + finite Mealy controller closed-loop dynamics and
  exact bounded specification evaluators (invariance, restoration, excess
  resistance, fluctuation persistence);
- exact requisite-variety, good-regulator partition and feedback helpers;
- exact Boolean predicate formulas / truth table over the lane's base atoms.

All arithmetic is exact Boolean / integer / finite-set arithmetic plus SHA-256
over deterministic ASCII JSON.  No floating point, no RNG, no wall clock and no
sibling-lane imports.  Every enumeration carries explicit finite caps and
bounded checks never establish asymptotic/unbounded claims.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from itertools import combinations, product
from math import gcd
from typing import Any, Dict, FrozenSet, Iterable, Iterator, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Hashing / canonical ASCII JSON
# ---------------------------------------------------------------------------


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_json(obj: Any) -> str:
    return sha256_text(canonical_json(obj))


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


# ---------------------------------------------------------------------------
# Canonical ECA / ring / background conventions
# ---------------------------------------------------------------------------


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    """Canonical ECA rule convention ``f_R(l,c,h) = (R>>(4*l+2*c+h))&1``."""
    return (rule >> (4 * l + 2 * c + h)) & 1


def word_to_bits(word: str) -> Tuple[int, ...]:
    return tuple(int(ch) for ch in word)


def bits_to_word(bits: Sequence[int]) -> str:
    return "".join(str(int(b)) for b in bits)


def int_to_bits(x: int, n: int) -> Tuple[int, ...]:
    """Cell ``i`` is bit ``i`` (cell 0 leftmost)."""
    return tuple((x >> i) & 1 for i in range(n))


def bits_to_int(bits: Sequence[int]) -> int:
    x = 0
    for i, b in enumerate(bits):
        if b:
            x |= 1 << i
    return x


def shift_bits(bits: Sequence[int], s: int) -> Tuple[int, ...]:
    n = len(bits)
    return tuple(bits[(i - s) % n] for i in range(n))


def eca_step_bits(row: Sequence[int], rule: int) -> Tuple[int, ...]:
    n = len(row)
    out = []
    for i in range(n):
        l = row[(i - 1) % n]
        c = row[i]
        h = row[(i + 1) % n]
        out.append(rule_bit(rule, l, c, h))
    return tuple(out)


def eca_step_int(x: int, rule: int, n: int) -> int:
    return bits_to_int(eca_step_bits(int_to_bits(x, n), rule))


def minimal_spatial_period(bits: Sequence[int]) -> int:
    n = len(bits)
    for p in range(1, n + 1):
        if n % p == 0 and all(bits[i] == bits[i % p] for i in range(n)):
            return p
    return n


def verify_pure_shift_background(rule: int, word: str) -> Dict[str, Any]:
    """Verify ``F_R(w) = shift_s(w)`` for a declared pure-shift background."""
    bits = word_to_bits(word)
    p = minimal_spatial_period(bits)
    if len(bits) != p:
        raise ValueError("background word must be one minimal spatial period")
    nxt = eca_step_bits(bits, rule)
    matches = [s for s in range(p) if shift_bits(bits, s) == nxt]
    if not matches:
        raise ValueError("word is not a pure-shift background for this rule")
    s = matches[0]
    L = p // gcd(p, s) if s != 0 else 1
    signed = s if 2 * s <= p else s - p
    return {
        "rule": rule,
        "word": word,
        "p": p,
        "shift_s_raw": s,
        "shift_s_signed": signed,
        "L": L,
        "all_shifts_matching": matches,
        "pure_shift": True,
    }


def background_row(bg: Dict[str, Any], t: int, n: int) -> Tuple[int, ...]:
    """Pure-shift background row ``B_t[i] = w[(i - s*t) mod p]``."""
    bits = word_to_bits(bg["word"])
    p = bg["p"]
    s = bg["shift_s_raw"]
    return tuple(bits[(i - s * t) % p] for i in range(n))


def defect_bits(row: Sequence[int], bg_row: Sequence[int]) -> Tuple[int, ...]:
    return tuple(int(a) ^ int(b) for a, b in zip(row, bg_row))


def defect_positions(row: Sequence[int], bg_row: Sequence[int]) -> List[int]:
    return [i for i, d in enumerate(defect_bits(row, bg_row)) if d]


def defect_count(row: Sequence[int], bg_row: Sequence[int]) -> int:
    return len(defect_positions(row, bg_row))


def cyclic_components(positions: Sequence[int], n: int) -> List[Tuple[int, int]]:
    """Maximal cyclic contiguous defect runs as ``(start, length)`` pairs."""
    pos = sorted(set(int(i) % n for i in positions))
    if not pos:
        return []
    if len(pos) == n:
        return [(0, n)]
    runs: List[List[int]] = []
    cur = [pos[0]]
    for i in pos[1:]:
        if i == cur[-1] + 1:
            cur.append(i)
        else:
            runs.append(cur)
            cur = [i]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == n - 1:
        runs[0] = runs[-1] + runs[0]
        runs.pop()
    return [(r[0], len(r)) for r in runs]


def defect_component_lengths(row: Sequence[int], bg_row: Sequence[int], n: int) -> List[int]:
    return [length for _, length in cyclic_components(defect_positions(row, bg_row), n)]


def orbit_cycle(
    start: Any, step_fn, cap: int = 100000
) -> Dict[str, Any]:
    """Exact deterministic orbit decomposition within a finite state cap."""
    seen: Dict[Any, int] = {}
    seq: List[Any] = []
    x = start
    while x not in seen and len(seq) < cap:
        seen[x] = len(seq)
        seq.append(x)
        x = step_fn(x)
    if x in seen:
        mu = seen[x]
        period = len(seq) - mu
        return {
            "seq": seq,
            "mu": mu,
            "period": period,
            "cycle": seq[mu:],
            "capped": False,
            "cap": cap,
        }
    return {
        "seq": seq,
        "mu": None,
        "period": None,
        "cycle": [],
        "capped": True,
        "cap": cap,
    }


# ---------------------------------------------------------------------------
# Exact finite disturbance-response tables / hitting number (requisite variety)
# ---------------------------------------------------------------------------


def admissible_sets_from_table(bits: int, n_d: int, n_u: int) -> List[List[int]]:
    """``U_adm(d) = {u : T(d,u) = accept}`` for a ``2^(n_d*n_u)`` bit table."""
    out: List[List[int]] = []
    for d in range(n_d):
        row = []
        for u in range(n_u):
            idx = d * n_u + u
            if (bits >> idx) & 1:
                row.append(u)
        out.append(row)
    return out


def masks_from_admissible_sets(adm: Sequence[Sequence[int]]) -> List[int]:
    masks = []
    for actions in adm:
        m = 0
        for u in actions:
            m |= 1 << u
        masks.append(m)
    return masks


def min_hitting_set_size(masks: Sequence[int]) -> Optional[int]:
    """Minimum hitting-set size of a family of action bitmasks.

    Returns ``None`` if any admissible set is empty (no regulator exists).
    """
    if any(m == 0 for m in masks):
        return None
    if not masks:
        return 0
    union = 0
    for m in masks:
        union |= m
    actions = [u for u in range(union.bit_length()) if (union >> u) & 1]
    for k in range(1, len(actions) + 1):
        for comb in combinations(actions, k):
            hm = 0
            for u in comb:
                hm |= 1 << u
            if all(hm & m for m in masks):
                return k
    return len(actions)


def all_hitting_sets(masks: Sequence[int]) -> List[Tuple[int, ...]]:
    """All inclusion-minimal hitting sets as sorted action tuples."""
    if any(m == 0 for m in masks):
        return []
    union = 0
    for m in masks:
        union |= m
    actions = [u for u in range(union.bit_length()) if (union >> u) & 1]
    found: List[Tuple[int, ...]] = []
    for k in range(1, len(actions) + 1):
        for comb in combinations(actions, k):
            hm = 0
            for u in comb:
                hm |= 1 << u
            if all(hm & m for m in masks):
                if not any(set(h) <= set(comb) for h in found):
                    found.append(comb)
    return found


def partitions_of(n: int) -> List[Tuple[Tuple[int, ...], ...]]:
    """All set partitions of ``{0..n-1}`` in canonical block order."""
    if n == 0:
        return [tuple()]
    results: List[Tuple[Tuple[int, ...], ...]] = []

    def rec(i: int, blocks: List[List[int]]) -> None:
        if i == n:
            canon = tuple(sorted((tuple(sorted(b)) for b in blocks), key=lambda b: (b[0], len(b), b)))
            results.append(canon)
            return
        for b in blocks:
            b.append(i)
            rec(i + 1, blocks)
            b.pop()
        blocks.append([i])
        rec(i + 1, blocks)
        blocks.pop()

    rec(0, [])
    # canonical order
    uniq: Dict[Tuple[Tuple[int, ...], ...], None] = {}
    for p in results:
        uniq[p] = None
    return sorted(uniq.keys())


def canonical_partition(blocks: Iterable[Iterable[int]]) -> Tuple[Tuple[int, ...], ...]:
    cleaned = [tuple(sorted(int(x) for x in block)) for block in blocks if tuple(block)]
    cleaned.sort(key=lambda b: (b[0], len(b), b))
    return tuple(cleaned)


def partition_sigma(partition: Sequence[Sequence[int]], n_states: int) -> Tuple[int, ...]:
    """Map each state to its sensor-cell index (sensor labels are gauge)."""
    sigma = [None] * n_states
    for y, block in enumerate(partition):
        for x in block:
            sigma[x] = y
    if any(v is None for v in sigma):
        raise ValueError("sensor partition does not cover the state space")
    return tuple(int(v) for v in sigma)


def cell_joint_intersection(cell: Sequence[int], masks: Sequence[int], n_actions: int) -> int:
    inter = (1 << n_actions) - 1
    for d in cell:
        inter &= masks[d]
    return inter


def partition_is_admissible(
    partition: Sequence[Sequence[int]], masks: Sequence[int], n_actions: int
) -> bool:
    return all(cell_joint_intersection(cell, masks, n_actions) != 0 for cell in partition)


def partition_cell_count(partition: Sequence[Sequence[int]]) -> int:
    return len(partition)


def response_equivalence_classes(masks: Sequence[int]) -> List[List[int]]:
    """Group disturbance indices by identical admissible-action masks."""
    groups: Dict[int, List[int]] = {}
    for d, m in enumerate(masks):
        groups.setdefault(m, []).append(d)
    return sorted((sorted(v) for v in groups.values()), key=lambda b: (b[0], len(b), b))


def partition_is_faithful_model(
    partition: Sequence[Sequence[int]], masks: Sequence[int]
) -> bool:
    """``R`` is a faithful model of the response classes: cells refine classes."""
    for cell in partition:
        ms = {masks[d] for d in cell}
        if len(ms) > 1:
            return False
    return True


# ---------------------------------------------------------------------------
# Finite plant / Mealy controller closed loop
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Plant:
    model_id: str
    description: str
    states: Tuple[str, ...]
    disturbances: Tuple[str, ...]
    actions: Tuple[str, ...]
    delta: Tuple[Tuple[Tuple[int, ...], ...], ...]  # delta[x][d][u]
    target: Tuple[int, ...]
    damage: Tuple[int, ...]  # total map kappa: x -> x'
    nominal: int
    excess: Optional[int] = None
    supply: Optional[int] = None
    load: Optional[Tuple[int, ...]] = None

    @property
    def n_states(self) -> int:
        return len(self.states)

    @property
    def n_disturbances(self) -> int:
        return len(self.disturbances)

    @property
    def n_actions(self) -> int:
        return len(self.actions)

    @property
    def target_set(self) -> FrozenSet[int]:
        return frozenset(self.target)

    def step(self, x: int, d: int, u: int) -> int:
        return self.delta[x][d][u]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "model_id": self.model_id,
            "description": self.description,
            "states": list(self.states),
            "disturbances": list(self.disturbances),
            "actions": list(self.actions),
            "target": list(self.target),
            "target_labels": [self.states[x] for x in self.target],
            "damage": {self.states[x]: self.states[self.damage[x]] for x in range(self.n_states)},
            "nominal": self.disturbances[self.nominal],
            "excess": None if self.excess is None else self.disturbances[self.excess],
            "supply": None if self.supply is None else self.disturbances[self.supply],
            "load": None if self.load is None else list(self.load),
            "delta": {
                self.states[x]: {
                    self.disturbances[d]: {
                        self.actions[u]: self.states[self.delta[x][d][u]]
                        for u in range(self.n_actions)
                    }
                    for d in range(self.n_disturbances)
                }
                for x in range(self.n_states)
            },
        }


def make_plant(
    model_id: str,
    description: str,
    states: Sequence[str],
    disturbances: Sequence[str],
    actions: Sequence[str],
    delta: Sequence[Sequence[Sequence[int]]],
    target: Sequence[int],
    damage: Sequence[int],
    *,
    nominal: int = 0,
    excess: Optional[int] = None,
    supply: Optional[int] = None,
    load: Optional[Sequence[int]] = None,
) -> Plant:
    n_x = len(states)
    n_d = len(disturbances)
    n_u = len(actions)
    if n_x == 0 or n_d == 0 or n_u == 0:
        raise ValueError("plant alphabets must be nonempty")
    if len(set(states)) != n_x:
        raise ValueError("state labels must be unique")
    if len(delta) != n_x:
        raise ValueError("delta has wrong number of state rows")
    canon_delta: List[Tuple[Tuple[int, ...], ...]] = []
    for x in range(n_x):
        if len(delta[x]) != n_d:
            raise ValueError("delta has wrong number of disturbance rows")
        rows = []
        for d in range(n_d):
            if len(delta[x][d]) != n_u:
                raise ValueError("delta has wrong number of action entries")
            row = tuple(int(v) for v in delta[x][d])
            if any(v < 0 or v >= n_x for v in row):
                raise ValueError("delta value out of state range")
            rows.append(row)
        canon_delta.append(tuple(rows))
    tgt = tuple(sorted(int(x) for x in target))
    if not tgt:
        raise ValueError("target class must be nonempty")
    if any(x < 0 or x >= n_x for x in tgt):
        raise ValueError("target state out of range")
    dmg = tuple(int(v) for v in damage)
    if len(dmg) != n_x or any(v < 0 or v >= n_x for v in dmg):
        raise ValueError("damage map must be a total map into state range")
    if nominal < 0 or nominal >= n_d:
        raise ValueError("nominal disturbance index out of range")
    for name, idx in (("excess", excess), ("supply", supply)):
        if idx is not None and (idx < 0 or idx >= n_d):
            raise ValueError(f"{name} disturbance index out of range")
    load_t = None
    if load is not None:
        load_t = tuple(int(v) for v in load)
        if len(load_t) != n_x:
            raise ValueError("load must be defined on all states")
    return Plant(
        model_id=model_id,
        description=description,
        states=tuple(states),
        disturbances=tuple(disturbances),
        actions=tuple(actions),
        delta=tuple(canon_delta),
        target=tgt,
        damage=dmg,
        nominal=nominal,
        excess=excess,
        supply=supply,
        load=load_t,
    )


@dataclass(frozen=True)
class Controller:
    n_mem: int
    c0: int
    mu: Tuple[Tuple[int, ...], ...]  # mu[c][y] -> c'
    lam: Tuple[Tuple[int, ...], ...]  # lam[c][y] -> action index

    def action(self, c: int, y: int) -> int:
        return self.lam[c][y]

    def next_mem(self, c: int, y: int) -> int:
        return self.mu[c][y]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "n_mem": self.n_mem,
            "c0": self.c0,
            "mu": [list(row) for row in self.mu],
            "lam": [list(row) for row in self.lam],
        }


def memoryless_controller(n_actions: int, n_y: int, lam_row: Sequence[int]) -> Controller:
    if len(lam_row) != n_y:
        raise ValueError("lambda row must match sensor alphabet size")
    return Controller(
        n_mem=1,
        c0=0,
        mu=(tuple(0 for _ in range(n_y)),),
        lam=(tuple(int(v) for v in lam_row),),
    )


def enumerate_memoryless(n_actions: int, n_y: int) -> Iterator[Controller]:
    for row in product(range(n_actions), repeat=n_y):
        yield memoryless_controller(n_actions, n_y, row)


def enumerate_mealy(n_actions: int, n_y: int, n_mem: int) -> Iterator[Controller]:
    n_entries = n_mem * n_y
    for mus in product(range(n_mem), repeat=n_entries):
        mu = tuple(tuple(mus[c * n_y : (c + 1) * n_y]) for c in range(n_mem))
        for lams in product(range(n_actions), repeat=n_entries):
            lam = tuple(tuple(lams[c * n_y : (c + 1) * n_y]) for c in range(n_mem))
            yield Controller(n_mem=n_mem, c0=0, mu=mu, lam=lam)


def closed_loop_step(
    plant: Plant, sigma: Sequence[int], ctrl: Controller, x: int, c: int, d: int
) -> Tuple[int, int]:
    y = sigma[x]
    u = ctrl.lam[c][y]
    c2 = ctrl.mu[c][y]
    x2 = plant.step(x, d, u)
    return x2, c2


def simulate_word(
    plant: Plant,
    sigma: Sequence[int],
    ctrl: Controller,
    x0: int,
    c0: int,
    word: Sequence[int],
) -> Tuple[List[int], List[int]]:
    states = [int(x0)]
    mems = [int(c0)]
    x, c = int(x0), int(c0)
    for d in word:
        x, c = closed_loop_step(plant, sigma, ctrl, x, c, int(d))
        states.append(x)
        mems.append(c)
    return states, mems


def words_up_to(alphabet: Sequence[int], horizon: int) -> List[Tuple[int, ...]]:
    out: List[Tuple[int, ...]] = []
    for length in range(1, horizon + 1):
        out.extend(product(alphabet, repeat=length))
    return out


def hit_and_stay(states: Sequence[int], target: FrozenSet[int]) -> bool:
    """True iff the trajectory enters ``target`` and never leaves after entry."""
    hit = None
    for i, x in enumerate(states):
        if x in target and hit is None:
            hit = i
        if hit is not None and x not in target:
            return False
    return hit is not None


def check_invariance(
    plant: Plant,
    sigma: Sequence[int],
    ctrl: Controller,
    alphabet: Sequence[int],
    horizon: int,
    states_x: Optional[Sequence[int]] = None,
) -> Dict[str, Any]:
    """All words up to ``horizon`` over ``alphabet`` starting in target stay in target."""
    tgt = plant.target_set
    starts = list(plant.target) if states_x is None else list(states_x)
    checks = 0
    violations = 0
    first = None
    for x in starts:
        for word in words_up_to(alphabet, horizon):
            checks += 1
            traj, _ = simulate_word(plant, sigma, ctrl, x, ctrl.c0, word)
            if not all(s in tgt for s in traj):
                violations += 1
                if first is None:
                    first = {"start": plant.states[x], "word": [plant.disturbances[d] for d in word], "states": [plant.states[s] for s in traj]}
    return {"checks": checks, "violations": violations, "holds": violations == 0, "example_violation": first}


def check_restore_damage(
    plant: Plant,
    sigma: Sequence[int],
    ctrl: Controller,
    alphabet: Sequence[int],
    horizon: int,
    require_symbol: Optional[int] = None,
) -> Dict[str, Any]:
    """Damage ``kappa`` applied to every target state; require hit-and-stay in target."""
    tgt = plant.target_set
    checks = 0
    violations = 0
    non_target_damage = 0
    first_hit_hist: Dict[int, int] = {}
    first = None
    words = words_up_to(alphabet, horizon)
    if require_symbol is not None:
        words = [w for w in words if require_symbol in w]
    for x in plant.target:
        dmg = plant.damage[x]
        if dmg not in tgt:
            non_target_damage += 1
        for word in words:
            checks += 1
            traj, _ = simulate_word(plant, sigma, ctrl, dmg, ctrl.c0, word)
            ok = hit_and_stay(traj, tgt)
            if not ok or traj[-1] not in tgt:
                violations += 1
                if first is None:
                    first = {
                        "damaged": plant.states[dmg],
                        "word": [plant.disturbances[d] for d in word],
                        "states": [plant.states[s] for s in traj],
                    }
            else:
                hit = next(i for i, s in enumerate(traj) if s in tgt)
                if hit >= 1:
                    first_hit_hist[hit] = first_hit_hist.get(hit, 0) + 1
    return {
        "checks": checks,
        "violations": violations,
        "holds": violations == 0 and checks > 0,
        "non_target_damage_states": non_target_damage,
        "first_hit_histogram": {str(k): v for k, v in sorted(first_hit_hist.items())},
        "example_violation": first,
    }


def check_excess_resistance(
    plant: Plant,
    sigma: Sequence[int],
    ctrl: Controller,
    excess_idx: int,
    horizon: int,
    overgrowth_bound: Optional[int] = None,
) -> Dict[str, Any]:
    """Excess disturbance keeps target bounded; record refusal/decay steps."""
    tgt = plant.target_set
    checks = 0
    violations = 0
    refusal_steps = 0
    decay_steps = 0
    max_load = None
    first = None
    for x in plant.target:
        for word in words_up_to([excess_idx], horizon):
            checks += 1
            traj, _ = simulate_word(plant, sigma, ctrl, x, ctrl.c0, word)
            ok = all(s in tgt for s in traj)
            if overgrowth_bound is not None and plant.load is not None:
                ok = ok and max(plant.load[s] for s in traj) <= overgrowth_bound
            if plant.load is not None:
                for a, b in zip(traj, traj[1:]):
                    delta_load = plant.load[b] - plant.load[a]
                    if delta_load == 0:
                        refusal_steps += 1
                    elif delta_load < 0:
                        decay_steps += 1
                    max_load = plant.load[b] if max_load is None else max(max_load, plant.load[b])
            if not ok:
                violations += 1
                if first is None:
                    first = {
                        "start": plant.states[x],
                        "word": [plant.disturbances[d] for d in word],
                        "states": [plant.states[s] for s in traj],
                    }
    return {
        "checks": checks,
        "violations": violations,
        "holds": violations == 0 and checks > 0,
        "refusal_steps": refusal_steps,
        "decay_steps": decay_steps,
        "max_load": max_load,
        "example_violation": first,
    }


def check_fluctuation(
    plant: Plant,
    sigma: Sequence[int],
    ctrl: Controller,
    disturbance_words: Sequence[Sequence[int]],
    recovery_steps: int,
) -> Dict[str, Any]:
    """Each disturbance episode from target must return to and stay in target."""
    return check_episode(
        plant,
        sigma,
        ctrl,
        starts=list(plant.target),
        episodes=disturbance_words,
        recovery_steps=recovery_steps,
    )


def check_episode(
    plant: Plant,
    sigma: Sequence[int],
    ctrl: Controller,
    starts: Sequence[int],
    episodes: Sequence[Sequence[int]],
    recovery_steps: int = 2,
) -> Dict[str, Any]:
    """Exact episode evaluator: after the disturbance prefix the trajectory must
    enter the target class within the recovery steps and stay in it."""
    tgt = plant.target_set
    checks = 0
    violations = 0
    first_hit_hist: Dict[int, int] = {}
    first = None
    for x in starts:
        for word in episodes:
            checks += 1
            full = tuple(word) + tuple([plant.nominal] * recovery_steps)
            traj, _ = simulate_word(plant, sigma, ctrl, x, ctrl.c0, full)
            post = traj[len(word) :]
            ok = hit_and_stay(post, tgt) and traj[-1] in tgt
            if not ok:
                violations += 1
                if first is None:
                    first = {
                        "start": plant.states[x],
                        "word": [plant.disturbances[d] for d in full],
                        "states": [plant.states[s] for s in traj],
                    }
            else:
                hit = next(i for i, s in enumerate(post) if s in tgt)
                if hit >= 1:
                    first_hit_hist[hit] = first_hit_hist.get(hit, 0) + 1
    return {
        "checks": checks,
        "violations": violations,
        "holds": violations == 0 and checks > 0,
        "first_hit_histogram": {str(k): v for k, v in sorted(first_hit_hist.items())},
        "example_violation": first,
    }


def actuation_conditioned_required_sets(
    plant: Plant, conditions: Sequence[Tuple[int, int, str, int]]
) -> List[List[int]]:
    """Required action sets for declared operating conditions.

    Each condition is ``(state, disturbance, mode, steps)`` with mode ``stay``
    (one-step admissibility into the target set) or ``reach`` (controlled target
    reachability within ``steps`` nominal steps).
    """
    out: List[List[int]] = []
    for x, d, mode, steps in conditions:
        if mode == "stay":
            out.append(admissible_actions_one_step(plant, x, d))
        elif mode == "reach":
            out.append(admissible_actions_reach(plant, x, d, steps))
        else:
            raise ValueError("mode must be 'stay' or 'reach'")
    return out


def used_actions(
    plant: Plant,
    sigma: Sequence[int],
    ctrl: Controller,
    operating_states: Sequence[int],
    horizon: int = 2,
) -> List[int]:
    """Action indices actually emitted over reachable memory/sensor contexts."""
    reachable_mem = {ctrl.c0}
    for x in operating_states:
        for word in words_up_to(list(range(plant.n_disturbances)), horizon):
            _, mems = simulate_word(plant, sigma, ctrl, x, ctrl.c0, word)
            reachable_mem.update(mems)
    used = set()
    for c in reachable_mem:
        for y in set(sigma[x] for x in operating_states):
            used.add(ctrl.lam[c][y])
    return sorted(used)


def controlled_reachable(
    plant: Plant,
    start_states: Iterable[int],
    disturbance: int,
    steps: int,
    target: Optional[Iterable[int]] = None,
) -> List[int]:
    """States reachable in ``<= steps`` using arbitrary actions under ``disturbance``."""
    tgt = plant.target_set if target is None else frozenset(target)
    frontier = set(int(x) for x in start_states)
    seen = set(frontier)
    if steps == 0:
        return sorted(seen)
    for _ in range(steps):
        nxt = set()
        for x in frontier:
            for u in range(plant.n_actions):
                y = plant.step(x, disturbance, u)
                if y not in seen:
                    seen.add(y)
                    nxt.add(y)
        frontier = nxt
        if not frontier:
            break
    return sorted(seen)


def admissible_actions_one_step(
    plant: Plant, x: int, d: int, target: Optional[Iterable[int]] = None
) -> List[int]:
    tgt = plant.target_set if target is None else frozenset(target)
    return [u for u in range(plant.n_actions) if plant.step(x, d, u) in tgt]


def admissible_actions_reach(
    plant: Plant, x: int, d: int, steps: int, target: Optional[Iterable[int]] = None
) -> List[int]:
    """Actions ``u`` whose one-step successor can reach target in ``<=steps``."""
    tgt = plant.target_set if target is None else frozenset(target)
    out = []
    for u in range(plant.n_actions):
        y = plant.step(x, d, u)
        if y in tgt or (steps > 0 and any(s in tgt for s in controlled_reachable(plant, [y], plant.nominal, steps))):
            out.append(u)
    return out


# ---------------------------------------------------------------------------
# Lane predicate formulas and exact Boolean truth table
# ---------------------------------------------------------------------------

BASE_ATOMS = (
    "INTERNAL",
    "SENSOR",
    "ACTUATOR",
    "MEMORY",
    "SETPOINT",
    "PERSIST",
    "RESTORE",
    "OVERGROWTH_RESIST",
    "FLUCT_PERSIST",
    "REQUISITE",
    "EXT_CONTROL_PRESENT",
    "EXT_CONTROL_REQUIRED",
)

DERIVED_PREDICATES = (
    "FEEDBACK",
    "ENDOGENOUS",
    "EXOGENOUS",
    "PERSIST_ONLY",
    "MAINTAIN",
    "HOMEOSTATIC_REGULATION",
)

ALL_PREDICATES = BASE_ATOMS + DERIVED_PREDICATES


def evaluate_predicate_formulas(assign: Dict[str, bool]) -> Dict[str, bool]:
    """Evaluate base + derived predicates from a base assignment."""
    p = {atom: bool(assign[atom]) for atom in BASE_ATOMS}
    feedback = p["INTERNAL"] and p["SENSOR"] and p["ACTUATOR"]
    p["FEEDBACK"] = feedback
    endogenous = feedback and not p["EXT_CONTROL_PRESENT"]
    p["ENDOGENOUS"] = endogenous
    p["EXOGENOUS"] = p["EXT_CONTROL_PRESENT"] and p["EXT_CONTROL_REQUIRED"]
    p["PERSIST_ONLY"] = (
        p["PERSIST"]
        and not feedback
        and not p["RESTORE"]
        and not p["OVERGROWTH_RESIST"]
        and not p["EXT_CONTROL_PRESENT"]
    )
    maintain = (
        p["PERSIST"]
        and p["SETPOINT"]
        and p["RESTORE"]
        and p["OVERGROWTH_RESIST"]
        and p["FLUCT_PERSIST"]
    )
    p["MAINTAIN"] = maintain
    p["HOMEOSTATIC_REGULATION"] = maintain and endogenous and p["REQUISITE"]
    return p


def semantic_axiom_violations(p: Dict[str, bool]) -> List[str]:
    """Named semantic admissibility axioms over base/derived predicates."""
    v: List[str] = []
    if p["MEMORY"] and not p["INTERNAL"]:
        v.append("AX_MEMORY_INTERNAL")
    if p["SENSOR"] and not p["INTERNAL"]:
        v.append("AX_SENSOR_INTERNAL")
    if p["EXT_CONTROL_REQUIRED"] and not p["EXT_CONTROL_PRESENT"]:
        v.append("AX_EXT_REQUIRED_PRESENT")
    if p["PERSIST"] and not p["SETPOINT"]:
        v.append("AX_PERSIST_SETPOINT")
    if p["RESTORE"] and not p["SETPOINT"]:
        v.append("AX_RESTORE_SETPOINT")
    if p["OVERGROWTH_RESIST"] and not p["SETPOINT"]:
        v.append("AX_OVERGROWTH_SETPOINT")
    if p["FLUCT_PERSIST"] and not p["SETPOINT"]:
        v.append("AX_FLUCT_SETPOINT")
    if p["FEEDBACK"] and not (p["INTERNAL"] and p["SENSOR"] and p["ACTUATOR"]):
        v.append("AX_FEEDBACK_LOOP")
    if p["ENDOGENOUS"] and (not p["FEEDBACK"] or p["EXT_CONTROL_PRESENT"]):
        v.append("AX_ENDOGENOUS")
    if p["EXOGENOUS"] and not (p["EXT_CONTROL_PRESENT"] and p["EXT_CONTROL_REQUIRED"]):
        v.append("AX_EXOGENOUS")
    if p["PERSIST_ONLY"] and (not p["PERSIST"] or p["FEEDBACK"] or p["EXT_CONTROL_PRESENT"]):
        v.append("AX_PERSIST_ONLY")
    if p["MAINTAIN"] and not (
        p["PERSIST"]
        and p["SETPOINT"]
        and p["RESTORE"]
        and p["OVERGROWTH_RESIST"]
        and p["FLUCT_PERSIST"]
    ):
        v.append("AX_MAINTAIN")
    if p["HOMEOSTATIC_REGULATION"] and not (
        p["MAINTAIN"] and p["ENDOGENOUS"] and p["REQUISITE"]
    ):
        v.append("AX_HOMEOSTATIC")
    return v


def truth_table_summary() -> Dict[str, Any]:
    """Exact truth table over all base assignments filtered by semantic axioms."""
    admissible: List[Dict[str, bool]] = []
    inadmissible = 0
    for bits in product([False, True], repeat=len(BASE_ATOMS)):
        assign = dict(zip(BASE_ATOMS, bits))
        pred = evaluate_predicate_formulas(assign)
        if semantic_axiom_violations(pred):
            inadmissible += 1
        else:
            admissible.append(pred)
    valid_implications: List[Dict[str, Any]] = []
    non_implications: List[Dict[str, Any]] = []
    for a in ALL_PREDICATES:
        for b in ALL_PREDICATES:
            if a == b:
                continue
            counter = None
            for model in admissible:
                if model[a] and not model[b]:
                    counter = {
                        k: bool(model[k]) for k in ("INTERNAL", "SENSOR", "ACTUATOR", "MEMORY", "SETPOINT", "PERSIST", "RESTORE", "OVERGROWTH_RESIST", "FLUCT_PERSIST", "REQUISITE", "EXT_CONTROL_PRESENT", "EXT_CONTROL_REQUIRED")
                    }
                    break
            if counter is None:
                valid_implications.append({"antecedent": a, "consequent": b})
            else:
                non_implications.append({"antecedent": a, "consequent": b, "countermodel_base": counter})
    return {
        "base_atoms": list(BASE_ATOMS),
        "all_predicates": list(ALL_PREDICATES),
        "assignments_total": 2 ** len(BASE_ATOMS),
        "admissible_models": len(admissible),
        "inadmissible_models": inadmissible,
        "ordered_pairs": len(ALL_PREDICATES) * (len(ALL_PREDICATES) - 1),
        "valid_implications": valid_implications,
        "valid_implication_count": len(valid_implications),
        "non_implications": non_implications,
        "non_implication_count": len(non_implications),
    }


def check_implication_on_models(
    models: Sequence[Dict[str, bool]], antecedent: str, consequent: str
) -> Dict[str, Any]:
    """Check ``antecedent -> consequent`` on concrete predicate vectors."""
    violations = []
    for m in models:
        if m[antecedent] and not m[consequent]:
            violations.append(m.get("model_id", "<anonymous>"))
    return {
        "antecedent": antecedent,
        "consequent": consequent,
        "holds": len(violations) == 0,
        "violations": violations,
    }


# ---------------------------------------------------------------------------
# Gauge / representation helpers
# ---------------------------------------------------------------------------


def relabel_controller(ctrl: Controller, perm: Sequence[int]) -> Controller:
    """Permute controller memory labels (gauge).

    ``perm[old] = new`` maps old memory label to new label; the resulting
    controller is behaviourally identical up to the relabeling.
    """
    n = ctrl.n_mem
    if sorted(perm) != list(range(n)):
        raise ValueError("perm must be a permutation of memory labels")
    inv = [0] * n
    for old, new in enumerate(perm):
        inv[new] = old
    mu_new = []
    lam_new = []
    for new_c in range(n):
        old_c = inv[new_c]
        mu_row = []
        for y in range(len(ctrl.mu[old_c])):
            mu_row.append(int(perm[ctrl.mu[old_c][y]]))
        mu_new.append(tuple(mu_row))
        lam_new.append(tuple(int(v) for v in ctrl.lam[old_c]))
    return Controller(
        n_mem=n,
        c0=int(perm[ctrl.c0]),
        mu=tuple(mu_new),
        lam=tuple(lam_new),
    )


def permute_plant_actions(plant: Plant, perm: Sequence[int]) -> Plant:
    """Relabel action index ``u`` to ``perm[u]`` (gauge)."""
    n_u = plant.n_actions
    delta_new = []
    for x in range(plant.n_states):
        rows_d = []
        for d in range(plant.n_disturbances):
            row_u = [0] * n_u
            for u in range(n_u):
                row_u[perm[u]] = plant.delta[x][d][u]
            rows_d.append(tuple(row_u))
        delta_new.append(tuple(rows_d))
    return Plant(
        model_id=plant.model_id,
        description=plant.description,
        states=plant.states,
        disturbances=plant.disturbances,
        actions=plant.actions,
        delta=tuple(delta_new),
        target=plant.target,
        damage=plant.damage,
        nominal=plant.nominal,
        excess=plant.excess,
        supply=plant.supply,
        load=plant.load,
    )


def relabel_state_readout(plant: Plant) -> Dict[str, Any]:
    """State-name relabeling is a gauge: plant structure is unchanged."""
    return {
        "states": list(plant.states),
        "target": list(plant.target),
        "n_states": plant.n_states,
    }
