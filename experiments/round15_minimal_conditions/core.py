"""Exact finite-state core for Round-15 lane A4 (``minimal_conditions``).

This module implements an exact, stdlib-only finite-state model of a localized
organization (plant) coupled to a finite controller (regulator) and finite
environment/disturbance alphabet.  It is used to define and exhaustively check
minimal structural conditions for endogenous homeostatic regulation:

- finite plant/environment model ``Plant`` (internal state ``X``, disturbances
  ``D``, actuator/uptake actions ``U``, exact transition ``delta``, target/set-
  point class ``A``, declared damage intervention ``damage``);
- finite sensor partition ``sigma`` (internal readout of the plant state) and
  deterministic Mealy controller ``Controller`` (controller memory ``C``,
  output map ``lambda: C x Y -> U``, memory update ``mu: C x Y -> C``);
- exact bounded specification evaluators (target invariance under disturbance
  words, damage restoration under disturbance words, arbitrary-time damage
  restoration, disturbance recovery);
- exact requisite-variety/hitting-set analysis (minimal action variety
  ``tau``, sensor partition admissibility, pairwise vs joint compatibility);
- exact obstructions (conservation, monotonicity, universal ejection,
  actuator authority) and a small exact ECA helper for Rule-184 provenance.

All arithmetic is exact Boolean/integer/finite-set arithmetic plus SHA-256 over
deterministic ASCII JSON.  No floating point, no RNG, no wall clock, and no
sibling-lane imports.  Every finite enumeration declares its caps; bounded
checks never prove asymptotic/unbounded claims.

Canonical conventions (ROUND15_BRIEF):
- ECA rule ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``.
- Ring: cell ``i`` is bit ``i``, cell 0 leftmost, neighbours ``i-1, i+1 mod N``.
- Pure-shift background: word ``w`` of period ``p`` with ``F_R(w) = shift_s(w)``,
  ``shift_s(w)[i] = w[(i - s) mod p]``, temporal period ``L = p/gcd(p, s)``.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from itertools import combinations, product
from typing import Any, Dict, FrozenSet, Iterable, Iterator, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Hashing and canonical ASCII JSON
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
# Finite plant / environment model
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Plant:
    """Finite deterministic plant with disturbance and actuator alphabets.

    ``delta[x][d][u]`` is the exact next plant state.  ``target`` is the
    nonempty set-point/target class ``A``.  ``damage[x]`` is the declared
    one-step external perturbation ``kappa(x)`` (a ``do()`` intervention, not a
    disturbance channel available to the controller).  ``nominal``,
    ``excess`` and ``supply`` are declared disturbance indices (or ``None``
    when the model has no such distinguished role).
    """

    model_id: str
    description: str
    states: Tuple[str, ...]
    disturbances: Tuple[str, ...]
    actions: Tuple[str, ...]
    delta: Tuple[Tuple[Tuple[int, ...], ...], ...]
    target: Tuple[int, ...]
    damage: Tuple[int, ...]
    nominal: int
    excess: Optional[int] = None
    supply: Optional[int] = None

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
            "damage": {
                self.states[x]: self.states[self.damage[x]] for x in range(self.n_states)
            },
            "nominal": self.disturbances[self.nominal],
            "excess": None if self.excess is None else self.disturbances[self.excess],
            "supply": None if self.supply is None else self.disturbances[self.supply],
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
) -> Plant:
    """Validate and canonicalise a finite plant model."""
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
        rows: List[Tuple[int, ...]] = []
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
        raise ValueError("damage map must be a total map into state set")
    if nominal < 0 or nominal >= n_d:
        raise ValueError("nominal disturbance index out of range")
    for name, idx in (("excess", excess), ("supply", supply)):
        if idx is not None and (idx < 0 or idx >= n_d):
            raise ValueError(f"{name} disturbance index out of range")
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
    )


# ---------------------------------------------------------------------------
# Sensor partitions and finite Mealy controllers
# ---------------------------------------------------------------------------


def canonical_partition(blocks: Iterable[Iterable[int]]) -> Tuple[Tuple[int, ...], ...]:
    """Canonical sensor partition (sensor-label permutations are gauge)."""
    cleaned = [tuple(sorted(int(x) for x in block)) for block in blocks if tuple(block)]
    cleaned.sort(key=lambda b: (b[0], len(b), b))
    return tuple(cleaned)


def all_partitions(n: int) -> List[Tuple[Tuple[int, ...], ...]]:
    """All set partitions of ``range(n)`` in deterministic canonical order."""
    elems = tuple(range(n))

    def rec(items: Tuple[int, ...]) -> Iterator[Tuple[Tuple[int, ...], ...]]:
        if not items:
            yield ()
            return
        first = items[0]
        for rest in rec(items[1:]):
            for i in range(len(rest)):
                yield rest[:i] + ((first,) + rest[i],) + rest[i + 1 :]
            yield ((first,),) + rest

    parts = [canonical_partition(p) for p in rec(elems)]
    parts.sort()
    return parts


def partition_cell_map(
    partition: Tuple[Tuple[int, ...], ...], n_states: int
) -> Tuple[int, ...]:
    """Map each plant state to its canonical sensor cell index."""
    cell = [-1] * n_states
    for idx, block in enumerate(partition):
        for x in block:
            if x < 0 or x >= n_states:
                raise ValueError("partition contains state out of range")
            if cell[x] != -1:
                raise ValueError("partition is not disjoint")
            cell[x] = idx
    if any(c == -1 for c in cell):
        raise ValueError("partition does not cover all states")
    return tuple(cell)


@dataclass(frozen=True)
class Controller:
    """Deterministic finite Mealy controller (internal memory + readout policy)."""

    n_mem: int
    c0: int
    mu: Tuple[Tuple[int, ...], ...]
    lam: Tuple[Tuple[int, ...], ...]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "n_mem": self.n_mem,
            "c0": self.c0,
            "mu": [list(row) for row in self.mu],
            "lam": [list(row) for row in self.lam],
        }


def controller_count(n_actions: int, n_sensor_values: int, n_mem: int) -> int:
    return (n_actions ** (n_mem * n_sensor_values)) * (
        n_mem ** (n_mem * n_sensor_values)
    )


def memoryless_controllers(
    n_actions: int, n_sensor_values: int
) -> Iterator[Controller]:
    """All memoryless policies ``lambda: Y -> U`` (``|C| = 1``)."""
    for values in product(range(n_actions), repeat=n_sensor_values):
        yield Controller(
            n_mem=1,
            c0=0,
            mu=((0,) * n_sensor_values,),
            lam=(tuple(values),),
        )


def mealy_controllers(
    n_actions: int, n_sensor_values: int, n_mem: int
) -> Iterator[Controller]:
    """All deterministic Mealy controllers with fixed initial memory ``c0=0``."""
    if n_mem < 1:
        raise ValueError("n_mem must be >= 1")
    for lam_flat in product(range(n_actions), repeat=n_mem * n_sensor_values):
        lam = tuple(
            tuple(lam_flat[c * n_sensor_values : (c + 1) * n_sensor_values])
            for c in range(n_mem)
        )
        for mu_flat in product(range(n_mem), repeat=n_mem * n_sensor_values):
            mu = tuple(
                tuple(mu_flat[c * n_sensor_values : (c + 1) * n_sensor_values])
                for c in range(n_mem)
            )
            yield Controller(n_mem=n_mem, c0=0, mu=mu, lam=lam)


def controller_step(
    plant: Plant,
    partition: Tuple[Tuple[int, ...], ...],
    controller: Controller,
    x: int,
    c: int,
    d: int,
) -> Tuple[int, int]:
    cell_map = partition_cell_map(partition, plant.n_states)
    y = cell_map[x]
    u = controller.lam[c][y]
    x_next = plant.delta[x][d][u]
    c_next = controller.mu[c][y]
    return x_next, c_next


# ---------------------------------------------------------------------------
# Exact bounded specification evaluators
# ---------------------------------------------------------------------------


def _word_product(letters: Sequence[int], horizon: int) -> Iterator[Tuple[int, ...]]:
    for length in range(horizon + 1):
        for word in product(letters, repeat=length):
            yield word


def check_invariance_words(
    plant: Plant,
    partition: Tuple[Tuple[int, ...], ...],
    controller: Controller,
    letters: Sequence[int],
    horizon: int,
    *,
    memory_mode: str = "all",
) -> Dict[str, Any]:
    """All disturbance words of lengths ``1..horizon`` from target stay in A."""
    if horizon < 1:
        raise ValueError("horizon must be >= 1")
    cell_map = partition_cell_map(partition, plant.n_states)
    if memory_mode == "all":
        memory_states = tuple(range(controller.n_mem))
    elif memory_mode == "c0":
        memory_states = (controller.c0,)
    else:
        raise ValueError("memory_mode must be 'all' or 'c0'")
    checks = 0
    violations = 0
    examples: List[Dict[str, Any]] = []
    for x0 in plant.target:
        for c0 in memory_states:
            for length in range(1, horizon + 1):
                for word in product(letters, repeat=length):
                    x, c = x0, c0
                    ok = True
                    for d in word:
                        y = cell_map[x]
                        u = controller.lam[c][y]
                        x = plant.delta[x][d][u]
                        c = controller.mu[c][y]
                        if x not in plant.target_set:
                            ok = False
                            break
                    checks += 1
                    if not ok:
                        violations += 1
                        if len(examples) < 5:
                            examples.append(
                                {
                                    "start_state": plant.states[x0],
                                    "start_memory": c0,
                                    "word": [plant.disturbances[d] for d in word],
                                    "final_state": plant.states[x],
                                }
                            )
    return {
        "checks": checks,
        "violations": violations,
        "holds": violations == 0,
        "example_violation": examples[0] if examples else None,
    }


def check_restore_words(
    plant: Plant,
    partition: Tuple[Tuple[int, ...], ...],
    controller: Controller,
    letters: Sequence[int],
    horizon: int,
    *,
    require_letter: Optional[int] = None,
    memory_mode: str = "all",
    absorbing_after_hit: bool = True,
) -> Dict[str, Any]:
    """Damage restoration over all post-damage disturbance words of fixed length.

    For every target state ``x0`` and checked controller memory state, start at
    the damaged state ``damage[x0]`` and run every word of exact length
    ``horizon`` over ``letters`` (optionally only words containing
    ``require_letter``).  Require the final plant state in ``A`` and, when
    ``absorbing_after_hit`` is true, that no later state leaves ``A`` after the
    first hit.
    """
    cell_map = partition_cell_map(partition, plant.n_states)
    if memory_mode == "all":
        memory_states = tuple(range(controller.n_mem))
    elif memory_mode == "c0":
        memory_states = (controller.c0,)
    else:
        raise ValueError("memory_mode must be 'all' or 'c0'")
    checks = 0
    violations = 0
    examples: List[Dict[str, Any]] = []
    hits: List[int] = []
    for x0 in plant.target:
        xd = plant.damage[x0]
        for c0 in memory_states:
            for word in product(letters, repeat=horizon):
                if require_letter is not None and require_letter not in word:
                    continue
                x, c = xd, c0
                hit: Optional[int] = None
                bad_after_hit = False
                for t, d in enumerate(word, start=1):
                    y = cell_map[x]
                    u = controller.lam[c][y]
                    x = plant.delta[x][d][u]
                    c = controller.mu[c][y]
                    if x in plant.target_set:
                        if hit is None:
                            hit = t
                    elif absorbing_after_hit and hit is not None:
                        bad_after_hit = True
                checks += 1
                hits.append(-1 if hit is None else hit)
                if x not in plant.target_set or bad_after_hit:
                    violations += 1
                    if len(examples) < 5:
                        examples.append(
                            {
                                "start_state": plant.states[x0],
                                "damaged_state": plant.states[xd],
                                "start_memory": c0,
                                "word": [plant.disturbances[d] for d in word],
                                "final_state": plant.states[x],
                                "first_hit_step": hit,
                                "bad_after_hit": bad_after_hit,
                            }
                        )
    histogram: Dict[str, int] = {}
    for h in hits:
        key = "never" if h < 0 else str(h)
        histogram[key] = histogram.get(key, 0) + 1
    return {
        "checks": checks,
        "violations": violations,
        "holds": violations == 0,
        "first_hit_histogram": {k: histogram[k] for k in sorted(histogram)},
        "example_violation": examples[0] if examples else None,
    }


def check_damage_at_times(
    plant: Plant,
    partition: Tuple[Tuple[int, ...], ...],
    controller: Controller,
    *,
    prefix_letters: Sequence[int],
    t_hit_max: int,
    post_letters: Sequence[int],
    post_horizon: int,
    require_letter_post: Optional[int] = None,
    absorbing_after_hit: bool = True,
) -> Dict[str, Any]:
    """Bounded arbitrary-time damage semantics.

    From each initial target state with controller memory ``c0``, every prefix
    word of length ``t_hit in 0..t_hit_max`` over ``prefix_letters`` is simulated
    and must stay in the target set (no-damage invariance).  At the end of the
    prefix the declaration ``damage`` intervention is applied to the plant state
    (controller memory is untouched).  Every post-damage word of exact length
    ``post_horizon`` over ``post_letters`` (optionally containing
    ``require_letter_post``) must end in ``A`` and remain there after the first
    hit.
    """
    cell_map = partition_cell_map(partition, plant.n_states)
    checks = 0
    no_damage_checks = 0
    violations = 0
    examples: List[Dict[str, Any]] = []
    hits: List[int] = []
    for x_init in plant.target:
        for t_hit in range(t_hit_max + 1):
            for prefix in product(prefix_letters, repeat=t_hit):
                x, c = x_init, controller.c0
                pre_ok = True
                for d in prefix:
                    y = cell_map[x]
                    u = controller.lam[c][y]
                    x = plant.delta[x][d][u]
                    c = controller.mu[c][y]
                    if x not in plant.target_set:
                        pre_ok = False
                no_damage_checks += 1
                if not pre_ok:
                    violations += 1
                    if len(examples) < 5:
                        examples.append(
                            {
                                "kind": "no_damage_prefix",
                                "t_hit": t_hit,
                                "prefix": [plant.disturbances[d] for d in prefix],
                                "state": plant.states[x],
                            }
                        )
                    continue
                xd = plant.damage[x]
                for post in product(post_letters, repeat=post_horizon):
                    if (
                        require_letter_post is not None
                        and require_letter_post not in post
                    ):
                        continue
                    xx, cc = xd, c
                    hit: Optional[int] = None
                    bad_after_hit = False
                    for t, d in enumerate(post, start=1):
                        y = cell_map[xx]
                        u = controller.lam[cc][y]
                        xx = plant.delta[xx][d][u]
                        cc = controller.mu[cc][y]
                        if xx in plant.target_set:
                            if hit is None:
                                hit = t
                        elif absorbing_after_hit and hit is not None:
                            bad_after_hit = True
                    checks += 1
                    hits.append(-1 if hit is None else hit)
                    if xx not in plant.target_set or bad_after_hit:
                        violations += 1
                        if len(examples) < 5:
                            examples.append(
                                {
                                    "kind": "post_damage",
                                    "t_hit": t_hit,
                                    "prefix": [
                                        plant.disturbances[d] for d in prefix
                                    ],
                                    "post": [plant.disturbances[d] for d in post],
                                    "final_state": plant.states[xx],
                                    "first_hit_step": hit,
                                    "bad_after_hit": bad_after_hit,
                                }
                            )
    histogram: Dict[str, int] = {}
    for h in hits:
        key = "never" if h < 0 else str(h)
        histogram[key] = histogram.get(key, 0) + 1
    return {
        "checks": checks,
        "no_damage_checks": no_damage_checks,
        "violations": violations,
        "holds": violations == 0,
        "first_hit_histogram": {k: histogram[k] for k in sorted(histogram)},
        "example_violation": examples[0] if examples else None,
    }


def check_disturbance_recovery(
    plant: Plant,
    partition: Tuple[Tuple[int, ...], ...],
    controller: Controller,
    letters: Sequence[int],
    horizon: int,
    recovery_steps: int,
    *,
    memory_mode: str = "all",
) -> Dict[str, Any]:
    """Bounded return/absorption after arbitrary disturbance words.

    For every target start state and checked controller memory state and every
    disturbance word of length ``0..horizon`` over ``letters``, the word is
    simulated (target may be left during the word), followed by
    ``recovery_steps`` applications of the declared nominal disturbance.  During
    the recovery window the plant must enter ``A`` within ``recovery_steps`` and
    remain in ``A`` thereafter (within the window).
    """
    cell_map = partition_cell_map(partition, plant.n_states)
    if memory_mode == "all":
        memory_states = tuple(range(controller.n_mem))
    elif memory_mode == "c0":
        memory_states = (controller.c0,)
    else:
        raise ValueError("memory_mode must be 'all' or 'c0'")
    checks = 0
    violations = 0
    examples: List[Dict[str, Any]] = []
    for x0 in plant.target:
        for c0 in memory_states:
            for word in _word_product(letters, horizon):
                x, c = x0, c0
                for d in word:
                    y = cell_map[x]
                    u = controller.lam[c][y]
                    x = plant.delta[x][d][u]
                    c = controller.mu[c][y]
                hit: Optional[int] = None
                bad = False
                for step in range(1, recovery_steps + 1):
                    y = cell_map[x]
                    u = controller.lam[c][y]
                    x = plant.delta[x][plant.nominal][u]
                    c = controller.mu[c][y]
                    if x in plant.target_set:
                        if hit is None:
                            hit = step
                    elif hit is not None:
                        bad = True
                checks += 1
                if x not in plant.target_set or bad:
                    violations += 1
                    if len(examples) < 5:
                        examples.append(
                            {
                                "start_state": plant.states[x0],
                                "word": [plant.disturbances[d] for d in word],
                                "final_state": plant.states[x],
                                "first_hit_step": hit,
                            }
                        )
    return {
        "checks": checks,
        "violations": violations,
        "holds": violations == 0,
        "example_violation": examples[0] if examples else None,
    }


# ---------------------------------------------------------------------------
# Requisite-variety / sensor-partition analysis (exact)
# ---------------------------------------------------------------------------


def min_hitting_set_size(admissible_masks: Sequence[int]) -> Optional[int]:
    """Minimum number of actions hitting every nonempty admissible set.

    Returns ``None`` if some admissible set is empty (no regulator exists).
    Bit ``u`` of mask ``d`` indicates action ``u`` is admissible for
    disturbance ``d``.
    """
    if any(mask == 0 for mask in admissible_masks):
        return None
    if not admissible_masks:
        return 0
    n_actions = max(mask.bit_length() for mask in admissible_masks)
    for size in range(1, n_actions + 1):
        for comb in combinations(range(n_actions), size):
            hit = 0
            for u in comb:
                hit |= 1 << u
            if all(mask & hit for mask in admissible_masks):
                return size
    return None


def action_compatibility(
    required_sets: Sequence[FrozenSet[int]],
    partition: Tuple[Tuple[int, ...], ...],
) -> Dict[str, Any]:
    """Exact joint action-compatibility of a state partition.

    A memoryless sensor partition of the declared operating states is
    compatible with the required-action sets iff every cell ``B`` has a common
    admissible action: ``intersection_{x in B} required_sets[x]`` is nonempty.
    Pairwise nonempty intersections are necessary but (finite Helly failure)
    not sufficient.
    """
    cell_intersections: List[List[int]] = []
    compatible = True
    for block in partition:
        inter: Optional[FrozenSet[int]] = None
        for x in block:
            if inter is None:
                inter = frozenset(required_sets[x])
            else:
                inter = inter & required_sets[x]
        if inter is None or not inter:
            compatible = False
            cell_intersections.append([])
        else:
            cell_intersections.append(sorted(inter))
    n = len(required_sets)
    pair_ok = True
    for i in range(n):
        for j in range(i + 1, n):
            if not (frozenset(required_sets[i]) & frozenset(required_sets[j])):
                pair_ok = False
    joint: Optional[FrozenSet[int]] = None
    for s in required_sets:
        joint = frozenset(s) if joint is None else joint & frozenset(s)
    full_intersection = sorted(joint) if joint is not None else []
    return {
        "compatible": compatible,
        "cell_intersections": cell_intersections,
        "pairwise_compatible": pair_ok,
        "joint_intersection": full_intersection,
        "joint_intersection_nonempty": bool(full_intersection),
    }


def analyze_requisite_variety(
    admissible_masks: Sequence[int], n_actions: int
) -> Dict[str, Any]:
    """Exact finite requisite-variety analysis of a disturbance-response table.

    ``admissible_masks[d]`` is the bitmask of actions that keep the target
    outcome under disturbance ``d``.  Exact results returned:
    - ``tau``: minimum hitting-set size (minimum variety of actions needed);
    - all valid full-sensing policies (capped), minimum number of distinct
      actions over valid policies;
    - compatible sensor partitions (for ``|D| <= 4``), minimum number of sensor
      cells, and the Helly/pairwise compatibility diagnosis.
    """
    m = len(admissible_masks)
    tau = min_hitting_set_size(admissible_masks)
    options = [
        [u for u in range(n_actions) if (mask >> u) & 1] for mask in admissible_masks
    ]
    n_valid_policies_exact = 1
    for opts in options:
        n_valid_policies_exact *= len(opts)
    policy_scan_cap = 100000
    min_used_actions: Optional[int] = None
    policy_count_scanned = 0
    policy_witness: Optional[List[int]] = None
    if tau is not None and n_valid_policies_exact <= policy_scan_cap:
        for policy in product(*options):
            policy_count_scanned += 1
            used = len(set(policy))
            if min_used_actions is None or used < min_used_actions:
                min_used_actions = used
                policy_witness = list(policy)
    partitions = all_partitions(m)
    compatible_partitions: List[Dict[str, Any]] = []
    min_cells: Optional[int] = None
    if tau is not None:
        for part in partitions:
            compat = action_compatibility(
                [frozenset(opts) for opts in options], part
            )
            if compat["compatible"]:
                cells = len(part)
                if min_cells is None or cells < min_cells:
                    min_cells = cells
                compatible_partitions.append(
                    {
                        "partition": [list(block) for block in part],
                        "cells": cells,
                        "cell_intersections": compat["cell_intersections"],
                    }
                )
    pair_ok_all = all(
        len(set(options[i]) & set(options[j])) > 0
        for i in range(m)
        for j in range(i + 1, m)
    )
    joint = None
    for opts in options:
        joint = set(opts) if joint is None else joint & set(opts)
    joint_nonempty = bool(joint)
    pairwise_disjoint = all(
        len(set(options[i]) & set(options[j])) == 0
        for i in range(m)
        for j in range(i + 1, m)
    )
    return {
        "n_disturbances": m,
        "n_actions": n_actions,
        "admissible_masks": list(admissible_masks),
        "admissible_sets": [list(opts) for opts in options],
        "empty_admissible_disturbances": [
            d for d, opts in enumerate(options) if not opts
        ],
        "tau": tau,
        "regulator_exists": tau is not None,
        "n_valid_policies": n_valid_policies_exact if tau is not None else 0,
        "policy_scan_cap": policy_scan_cap,
        "valid_policies_scanned": policy_count_scanned,
        "min_used_actions": min_used_actions,
        "min_used_actions_equals_tau": (tau is not None and min_used_actions == tau),
        "min_action_witness": policy_witness,
        "pairwise_disjoint_admissible": pairwise_disjoint,
        "tau_equals_n_disturbances": (tau is not None and tau == m),
        "tau_equals_disturbances_iff_pairwise_disjoint": (
            (tau == m) == pairwise_disjoint if tau is not None else None
        ),
        "pairwise_compatible_all": pair_ok_all,
        "joint_intersection_nonempty": joint_nonempty,
        "pairwise_compatible_but_joint_empty": bool(
            tau is not None and pair_ok_all and not joint_nonempty
        ),
        "policy_scan_complete": bool(
            tau is None or n_valid_policies_exact <= policy_scan_cap
        ),
        "compatible_partition_count": len(compatible_partitions),
        "compatible_partitions": compatible_partitions,
        "min_sensor_cells": min_cells,
        "min_sensor_cells_equals_tau": (
            tau is not None and min_cells == tau
        ),
    }


# ---------------------------------------------------------------------------
# Exact obstructions
# ---------------------------------------------------------------------------


def controlled_reachable_set(
    plant: Plant,
    starts: Iterable[int],
    *,
    disturb_letters: Optional[Sequence[int]] = None,
    use_actions: Optional[Sequence[int]] = None,
) -> List[int]:
    """BFS in the controlled transition graph with arbitrary action choice."""
    letters = (
        tuple(range(plant.n_disturbances))
        if disturb_letters is None
        else tuple(disturb_letters)
    )
    actions = (
        tuple(range(plant.n_actions)) if use_actions is None else tuple(use_actions)
    )
    seen = set(int(x) for x in starts)
    frontier = list(seen)
    while frontier:
        x = frontier.pop()
        for d in letters:
            for u in actions:
                nx = plant.delta[x][d][u]
                if nx not in seen:
                    seen.add(nx)
                    frontier.append(nx)
    return sorted(seen)


def check_conserved_quantity(
    plant: Plant, quantity: Sequence[int]
) -> Dict[str, Any]:
    """Verify ``Q(delta(x,d,u)) == Q(x)`` for every plant transition."""
    if len(quantity) != plant.n_states:
        raise ValueError("quantity must assign one integer per state")
    checks = 0
    violations = 0
    examples: List[Dict[str, Any]] = []
    for x in range(plant.n_states):
        for d in range(plant.n_disturbances):
            for u in range(plant.n_actions):
                nx = plant.delta[x][d][u]
                checks += 1
                if quantity[nx] != quantity[x]:
                    violations += 1
                    if len(examples) < 5:
                        examples.append(
                            {
                                "state": plant.states[x],
                                "disturbance": plant.disturbances[d],
                                "action": plant.actions[u],
                                "next_state": plant.states[nx],
                                "Q": quantity[x],
                                "Q_next": quantity[nx],
                            }
                        )
    return {
        "checks": checks,
        "violations": violations,
        "conserved": violations == 0,
        "quantity_by_state": {
            plant.states[x]: int(quantity[x]) for x in range(plant.n_states)
        },
        "example_violation": examples[0] if examples else None,
    }


def check_monotone_quantity(
    plant: Plant,
    quantity: Sequence[int],
    disturb_letter: int,
    *,
    strict: bool = True,
) -> Dict[str, Any]:
    """Verify monotonicity of ``Q`` under one disturbance, for all actions."""
    if len(quantity) != plant.n_states:
        raise ValueError("quantity must assign one integer per state")
    checks = 0
    violations = 0
    examples: List[Dict[str, Any]] = []
    for x in range(plant.n_states):
        for u in range(plant.n_actions):
            nx = plant.delta[x][disturb_letter][u]
            checks += 1
            ok = quantity[nx] > quantity[x] if strict else quantity[nx] >= quantity[x]
            if not ok:
                violations += 1
                if len(examples) < 5:
                    examples.append(
                        {
                            "state": plant.states[x],
                            "disturbance": plant.disturbances[disturb_letter],
                            "action": plant.actions[u],
                            "next_state": plant.states[nx],
                            "Q": quantity[x],
                            "Q_next": quantity[nx],
                        }
                    )
    return {
        "checks": checks,
        "violations": violations,
        "monotone": violations == 0,
        "strict": strict,
        "quantity_by_state": {
            plant.states[x]: int(quantity[x]) for x in range(plant.n_states)
        },
        "example_violation": examples[0] if examples else None,
    }


def universal_ejection_witness(
    plant: Plant,
) -> Dict[str, Any]:
    """Exact check of ``exists x in A, forall u, exists d: delta(x,d,u) not in A``.

    If the condition holds, no controller of any memory or sensor class can keep
    the target invariant under arbitrary disturbances in one step: at the
    witnessing target state the controller emits some action, and some
    disturbance ejects the plant from ``A`` regardless of the action.
    """
    target = plant.target_set
    per_state: List[Dict[str, Any]] = []
    exists_state = False
    for x in plant.target:
        action_witnesses: List[Dict[str, Any]] = []
        all_actions_defeated = True
        for u in range(plant.n_actions):
            ejecting = [
                d
                for d in range(plant.n_disturbances)
                if plant.delta[x][d][u] not in target
            ]
            if not ejecting:
                all_actions_defeated = False
            action_witnesses.append(
                {
                    "action": plant.actions[u],
                    "ejecting_disturbances": [
                        plant.disturbances[d] for d in ejecting
                    ],
                }
            )
        if all_actions_defeated:
            exists_state = True
        per_state.append(
            {
                "state": plant.states[x],
                "all_actions_defeated": all_actions_defeated,
                "action_witnesses": action_witnesses,
            }
        )
    return {
        "state_checks": len(plant.target),
        "action_checks": len(plant.target) * plant.n_actions,
        "witness_exists": exists_state,
        "per_target_state": per_state,
        "conclusion": (
            "no controller of any memory/sensor class keeps A invariant"
            if exists_state
            else "universal-ejection condition not met"
        ),
    }


# ---------------------------------------------------------------------------
# Minimal ECA helper for Rule-184 conservation provenance
# ---------------------------------------------------------------------------


def eca_rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def eca_ring_step(rule: int, x: int, n: int) -> int:
    out = 0
    for i in range(n):
        left = (x >> ((i - 1) % n)) & 1
        center = (x >> i) & 1
        right = (x >> ((i + 1) % n)) & 1
        if eca_rule_bit(rule, left, center, right):
            out |= 1 << i
    return out


def eca_shift(x: int, s: int, n: int) -> int:
    """``shift_s(x)[i] = x[(i - s) mod n]``."""
    out = 0
    for i in range(n):
        if (x >> ((i - s) % n)) & 1:
            out |= 1 << i
    return out


def eca_popcount(x: int) -> int:
    return bin(x).count("1")


def rule184_conservation_certificate(n: int = 12, background_word: str = "01") -> Dict[str, Any]:
    """Exact Rule-184 particle-number conservation and single-flip obstruction.

    All ``2^n`` ring configurations are enumerated (cap ``n=12`` -> 4096).
    """
    p = len(background_word)
    if n % p != 0:
        raise ValueError("ring width must be a multiple of background period")
    # periodic background row: cell i = word[i mod p]
    bg = 0
    for i in range(n):
        if background_word[i % p] == "1":
            bg |= 1 << i
    # pure-shift check
    image = eca_ring_step(184, bg, n)
    shifts = [s for s in range(p) if image == eca_shift(bg, s, n)]
    background_pure_shift = bool(shifts)
    shift_s = shifts[0] if shifts else None
    from math import gcd

    temporal_period = (
        p // gcd(p, shift_s) if shift_s is not None and shift_s != 0 else (1 if shift_s == 0 else None)
    )
    conservation_checks = 0
    conservation_violation_count = 0
    conservation_examples: List[Dict[str, Any]] = []
    for x in range(1 << n):
        y = eca_ring_step(184, x, n)
        conservation_checks += 1
        if eca_popcount(y) != eca_popcount(x):
            conservation_violation_count += 1
            if len(conservation_examples) < 5:
                conservation_examples.append({"x": x, "y": y})
    target_popcount = eca_popcount(bg)
    damage_trials = []
    for cell in range(n):
        damaged = bg ^ (1 << cell)
        damage_trials.append(
            {
                "cell": cell,
                "background_popcount": target_popcount,
                "damaged_popcount": eca_popcount(damaged),
                "target_reachable_by_evolution": eca_popcount(damaged)
                == target_popcount,
            }
        )
    return {
        "rule": 184,
        "ring_n": n,
        "background_word": background_word,
        "spatial_period_p": p,
        "background_pure_shift": background_pure_shift,
        "shift_s_raw": shift_s,
        "shift_s_signed": (
            None
            if shift_s is None
            else (shift_s if shift_s <= p // 2 else shift_s - p)
        ),
        "temporal_period_L": temporal_period,
        "background_popcount": target_popcount,
        "conservation_checks": conservation_checks,
        "conservation_violations": conservation_violation_count,
        "particle_number_conserved": conservation_violation_count == 0,
        "damage_trials": damage_trials,
        "damage_trials_count": len(damage_trials),
        "damage_trials_popcount_change": sum(
            1 for t in damage_trials if t["damaged_popcount"] != target_popcount
        ),
        "conclusion": (
            "Rule 184 conserves particle number on all enumerated ring states; "
            "a single-cell flip changes it, so no Rule-184 evolution alone can "
            "return to the target popcount class (external cell flip required)."
            if conservation_violation_count == 0
            else "conservation failed on enumerated states"
        ),
    }
