"""Independent exact verification of the Round-2 A1 extinction data.

Loads the frozen data files, then recomputes the load-bearing exact quantities
from the model specification without calling ``extinction_theory.analyze_model``
or ``build_study.build``.  Exits nonzero on any mismatch.
"""
from __future__ import annotations

import json
import sys
from collections import deque
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List, Tuple

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from extinction_model import SymmetricModel  # noqa: E402


def valid_frac(obj: Dict[str, Any], num: int, den: int) -> bool:
    return int(obj["numerator"]) == num and int(obj["denominator"]) == den


def frac_from(obj: Dict[str, Any]) -> Fraction:
    return Fraction(int(obj["numerator"]), int(obj["denominator"]))


class Checker:
    def __init__(self) -> None:
        self.total = 0
        self.errors: List[str] = []

    def check(self, name: str, cond: bool, detail: str = "") -> None:
        self.total += 1
        if not cond:
            self.errors.append(f"{name}: {detail}" if detail else name)


def recompute_world(model: SymmetricModel) -> Dict[str, Any]:
    """Direct recomputation of the load-bearing finite-model quantities."""
    states = list(model.all_states())
    n_states = len(states)
    zero = model.zero_state
    max_rank = 0
    max_enabled = 0
    min_q = Fraction(1)
    no_enabled_count = 0
    no_decay_nonzero = 0
    bad_decay = 0
    bad_constr = 0
    bad_word = 0
    for s in states:
        rank = model.rank(s)
        max_rank = max(max_rank, rank)
        enabled = model.enabled_actions(s)
        decay = model.enabled_actions(s, decay_only=True)
        max_enabled = max(max_enabled, len(enabled))
        if not enabled:
            no_enabled_count += 1
        if rank > 0 and not decay:
            no_decay_nonzero += 1
        if rank == 0:
            assert model.is_extinction(s)
        if rank > 0:
            q = Fraction(len(decay), len(enabled))
            min_q = min(min_q, q)
        for k in enabled:
            a = model.actions[k]
            ns = model.step(s, a)
            if ns is None:
                bad_decay += 1
                continue
            if a.is_decay:
                if model.rank(ns) != rank - 1:
                    bad_decay += 1
            else:
                if model.rank(ns) <= rank:
                    bad_constr += 1
        word = model.all_decay_word(s)
        if len(word) != rank:
            bad_word += 1
            continue
        cur = s
        ok = True
        for name in word:
            nxt = model.step(cur, model.actions[model.action_index[name]])
            if nxt is None:
                ok = False
                break
            cur = nxt
        if not ok or cur != zero:
            bad_word += 1

    # Reverse BFS distances to zero.
    index = {s: i for i, s in enumerate(states)}
    rev: List[List[int]] = [[] for _ in states]
    for s in states:
        for k in model.enabled_actions(s):
            ns = model.step(s, model.actions[k])
            assert ns is not None
            rev[index[ns]].append(index[s])
    dist = {index[zero]: 0}
    q = deque([index[zero]])
    while q:
        u = q.popleft()
        for v in rev[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    all_reach = len(dist) == n_states
    max_dist = max(dist.values())
    rank_eq_dist = all(dist[index[s]] == model.rank(s) for s in states)

    # Forward reachability from single seed.
    start = model.initial_state
    fseen = {start}
    q = deque([start])
    while q:
        s = q.popleft()
        for k in model.enabled_actions(s):
            ns = model.step(s, model.actions[k])
            assert ns is not None
            if ns not in fseen:
                fseen.add(ns)
                q.append(ns)

    # Exact survival at D and 2D.
    D = max_rank
    dist_surv: Dict[Tuple[int, ...], Fraction] = {start: Fraction(1)}
    absorbed_at_D = None
    absorbed_at_2D = None
    for h in range(1, 2 * D + 1):
        nxt: Dict[Tuple[int, ...], Fraction] = {}
        for s, p in dist_surv.items():
            en = model.enabled_actions(s)
            assert en
            share = p / len(en)
            for k in en:
                ns = model.step(s, model.actions[k])
                assert ns is not None
                if ns != zero:
                    nxt[ns] = nxt.get(ns, Fraction(0)) + share
        dist_surv = nxt
        if h == D:
            absorbed_at_D = 1 - sum(dist_surv.values(), Fraction(0))
        if h == 2 * D:
            absorbed_at_2D = 1 - sum(dist_surv.values(), Fraction(0))

    return {
        "states": n_states,
        "D": max_rank,
        "M": max_enabled,
        "q": min_q,
        "no_enabled_count": no_enabled_count,
        "no_decay_nonzero": no_decay_nonzero,
        "bad_decay": bad_decay,
        "bad_constr": bad_constr,
        "bad_word": bad_word,
        "all_reach_zero": all_reach,
        "max_dist": max_dist,
        "rank_eq_dist": rank_eq_dist,
        "reachable_from_seed": len(fseen),
        "absorbed_at_D": absorbed_at_D,
        "absorbed_at_2D": absorbed_at_2D,
    }


def main() -> int:
    raw = json.loads((DATA / "raw.json").read_text())
    results = json.loads((DATA / "results.json").read_text())
    ck = Checker()

    ck.check("results is raw summary", results == raw["summary"])
    ck.check("status pass", results["status"] == "pass")
    ck.check("all model checks pass", results["all_model_checks_pass"] is True)
    ck.check("all round1 transitions match", results["all_round1_c_transition_checks_match"] is True)
    ck.check("K3 finite-horizon matches", results["round1_K3_finite_horizon_matches"] is True)

    expected = {
        "K4": (4, "complete", 2, 11664, 16, 16, Fraction(1, 4)),
        "ring_C4": (4, "ring", 2, 1296, 12, 12, Fraction(1, 3)),
        "tree_P4": (4, "path", 2, 432, 10, 10, Fraction(1, 3)),
    }
    for name, (n, kind, L, n_states, D, M, qmin) in expected.items():
        w = raw["concrete_worlds"][name]
        model = SymmetricModel(n, kind, L)
        rec = recompute_world(model)
        ck.check(f"{name} state count", rec["states"] == n_states, str(rec["states"]))
        ck.check(f"{name} D", rec["D"] == D, str(rec["D"]))
        ck.check(f"{name} M", rec["M"] == M, str(rec["M"]))
        ck.check(f"{name} q", rec["q"] == qmin, str(rec["q"]))
        ck.check(f"{name} unique absorbing", rec["no_enabled_count"] == 1)
        ck.check(f"{name} every nonzero has decay", rec["no_decay_nonzero"] == 0)
        ck.check(f"{name} decay rank descent", rec["bad_decay"] == 0)
        ck.check(f"{name} constructive rank ascent", rec["bad_constr"] == 0)
        ck.check(f"{name} all-decay word valid", rec["bad_word"] == 0)
        ck.check(f"{name} all states reach zero", rec["all_reach_zero"])
        ck.check(f"{name} max distance equals D", rec["max_dist"] == D)
        ck.check(f"{name} rank equals distance", rec["rank_eq_dist"])
        ck.check(f"{name} all states reachable from seed", rec["reachable_from_seed"] == n_states)
        ck.check(
            f"{name} stored D/M/q match recomputation",
            w["exact_parameters"]["D_rank_max"] == rec["D"]
            and w["exact_parameters"]["M_max_enabled"] == rec["M"]
            and frac_from(w["exact_parameters"]["min_decay_fraction_q"]) == rec["q"],
        )
        # Exact bound arithmetic.
        pgen = Fraction(1, rec["M"] ** rec["D"])
        pdec = rec["q"] ** rec["D"]
        Egen = Fraction(rec["D"] * rec["M"] ** rec["D"], 1)
        Edec = Fraction(rec["D"], 1) / pdec
        b = w["bounds"]
        ck.check(f"{name} stored p_general", frac_from(b["general_accessibility_rank_path"]["p_block"]) == pgen)
        ck.check(f"{name} stored E_general", int(b["general_accessibility_rank_path"]["expected_time_upper"]["value"]) == int(Egen))
        ck.check(f"{name} stored p_decay", frac_from(b["decay_fraction_sharpened"]["p_block"]) == pdec)
        ck.check(f"{name} stored E_decay", int(b["decay_fraction_sharpened"]["expected_time_upper"]["value"]) == int(Edec))
        # Stored survival at D exact equality to recomputation.
        ck.check(
            f"{name} stored absorbed_by_D exact",
            frac_from(w["exact_survival_summary"]["absorbed_by_D"]) == rec["absorbed_at_D"],
        )
        ck.check(
            f"{name} stored absorbed_by_2D exact",
            frac_from(w["exact_survival_summary"]["absorbed_by_2D"]) == rec["absorbed_at_2D"],
        )
        # Exact inequality checks.
        surv_D = 1 - rec["absorbed_at_D"]
        surv_2D = 1 - rec["absorbed_at_2D"]
        ck.check(f"{name} exact survival D <= 1-p_decay", surv_D <= 1 - pdec)
        ck.check(f"{name} exact survival D <= 1-p_general", surv_D <= 1 - pgen)
        ck.check(f"{name} exact survival 2D <= (1-p_decay)^2", surv_2D <= (1 - pdec) ** 2)
        # Initial one-step extinction probability exact.
        init_en = model.enabled_actions(model.initial_state)
        init_de = model.enabled_actions(model.initial_state, decay_only=True)
        ck.check(
            f"{name} immediate extinction prob",
            frac_from(w["initial_state"]["immediate_extinction_probability"])
            == Fraction(len(init_de), len(init_en)),
        )

    # Cross-check K3 frozen Round-1 finite-horizon numbers independently.
    k3 = raw["cross_checks"]["round1_K3_finite_horizon"]
    ck.check("K3 cross-check flag", k3["matches_frozen_round1_values"] is True)
    expected_k3 = {1: Fraction(1, 3), 2: Fraction(1, 3), 3: Fraction(5, 9), 4: Fraction(5, 9)}
    for row in k3["recomputed_rows"]:
        ck.check(
            f"K3 row H={row['horizon']}",
            frac_from(row["absorbed_by_h"]) == expected_k3[row["horizon"]],
        )

    # Counterexamples: recompute exact structural assertions.
    for name, (n, kind, L) in {"K4": (4, "complete", 2), "ring_C4": (4, "ring", 2), "tree_P4": (4, "path", 2)}.items():
        model = SymmetricModel(n, kind, L)
        nd = raw["counterexamples"]["no_decay_accessibility_failure"][name]
        constructive = [k for k, a in enumerate(model.actions) if not a.is_decay]
        start = model.initial_state
        seen = {start}
        q = deque([start])
        while q:
            s = q.popleft()
            for k in constructive:
                if model.is_enabled(s, model.actions[k]):
                    ns = model.step(s, model.actions[k])
                    assert ns is not None
                    if ns not in seen:
                        seen.add(ns)
                        q.append(ns)
        ck.check(f"no_decay {name} zero unreachable", model.zero_state not in seen)
        ck.check(f"no_decay {name} stored reachable", nd["reachable_from_seed"] == len(seen))
        ck.check(f"no_decay {name} flag false", nd["zero_reachable_from_seed"] is False)
        ck.check(f"no_decay {name} has absorbing", nd["nonextinct_absorbing_state_count"] > 0)

        adv = raw["counterexamples"]["adversarial_scheduler_cycle"][name]
        st = tuple(adv["start_state"])
        cur = st
        ok = True
        for ev in adv["word"]:
            nxt = model.step(cur, model.actions[model.action_index[ev]])
            if nxt is None:
                ok = False
                break
            cur = nxt
        ck.check(f"adversarial {name} enabled", ok)
        ck.check(f"adversarial {name} cycle returns", cur == st)
        ck.check(f"adversarial {name} never extinct", not model.is_extinction(cur))
        ck.check(f"adversarial {name} stored return", adv["two_step_cycle_returns_to_start"] is True)
        ck.check(f"adversarial {name} stored not extinct", adv["ever_extinct"] is False)

    # Infinite-state counterexample: exact finite products and Weierstrass bound.
    inf = raw["counterexamples"]["infinite_state_counterexample"]
    rows = inf["finite_prefix_rows"]
    prod = Fraction(1)
    ck.check("infinite rows length", len(rows) == 13)
    for k, row in enumerate(rows):
        pk = Fraction(1, 2 ** (k + 2))
        prod *= 1 - pk
        ck.check(f"infinite p_{k}", frac_from(row["p_k_to_zero"]) == pk)
        ck.check(f"infinite product_{k}", frac_from(row["survival_first_k_plus_1_steps"]) == prod)
    sum_p = sum((Fraction(1, 2 ** (k + 2)) for k in range(13)), Fraction(0))
    ck.check("infinite Weierstrass bound", frac_from(inf["finite_weierstrass_lower_bound_at_max_k"]) == 1 - sum_p)
    ck.check("infinite bound >= 1/2", 1 - sum_p >= Fraction(1, 2))
    ck.check("infinite stored bound >0", frac_from(inf["finite_weierstrass_lower_bound_at_max_k"]) > 0)
    ck.check("nonabsorbing extinction not absorbing", raw["counterexamples"]["nonabsorbing_extinction_counterexample"]["extinction_state_absorbing"] is False)

    # All stored checks true and theorem fields present.
    for name in raw["concrete_worlds"]:
        ck.check(f"{name} stored checks all true", all(raw["concrete_worlds"][name]["checks"].values()))
    ck.check("theorem hypotheses four", len(raw["theorem"]["hypotheses"]) == 4)

    if ck.errors:
        print("VERIFY FAIL", len(ck.errors), "of", ck.total)
        for e in ck.errors[:30]:
            print(" -", e)
        return 1
    print(f"VERIFY PASS: {ck.total} exact checks, 0 errors")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
