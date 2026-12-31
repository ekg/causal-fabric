"""Detailed Lane A experiments: symmetry layers, asymmetry sources, controls,
operational measures, repair, noise melting, and a ternary law-asymmetry probe.

Exact finite semantics wherever a Markov-chain quantity is reported.  Only the
behavioral-partition summaries are Monte Carlo estimates (fixed RNG seed; named
as exploratory in the output).  No target pattern, target site set, root or
preassigned role is used by any rule or measure.
"""

from __future__ import annotations

import itertools
import json
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import networkx as nx
import numpy as np

import homogeneous_universe as hu

Q = (0, 1)
DATA = Path(__file__).parent / "data"


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def explicit_law_group(n: int, kind: str, Q_: Sequence[int], K: hu.Kernel):
    taus = hu.state_relabel_symmetries(Q_, K)
    if kind == "complete":
        vperms = list(itertools.permutations(range(n)))
    elif kind == "cycle":
        vperms = [tuple((r + i) % n for i in range(n)) for r in range(n)]
        vperms += [tuple((r - i) % n for i in range(n)) for r in range(n)]
    else:
        raise ValueError(kind)
    return [(s, t) for s in vperms for t in taus]


def exact_equivariance_check(n, kind, K, Q_=Q):
    """Exact Fraction check P(gx,gy)=P(x,y) for all states and law group elements."""
    E = hu.make_edges(n, kind)
    P, states = hu.build_transition_fractions(n, E, Q_, K)
    group = explicit_law_group(n, kind, Q_, K)
    bad = 0
    for x in states:
        row = P[x]
        for sigma, tau in group:
            gx = hu.apply_action(x, sigma, tau)
            grow = P[gx]
            for y, p in row.items():
                gy = hu.apply_action(y, sigma, tau)
                if grow.get(gy, Fraction(0)) != p:
                    bad += 1
    return {"group_size": len(group), "violations": bad}


def exact_distribution_invariance(
    n,
    kind,
    K,
    mu0: Dict[hu.State, Fraction],
    max_t: int,
    Q_=Q,
    restrict_tau_identity: bool = False,
):
    """Exact rational distribution symmetry check for a finite horizon."""
    E = hu.make_edges(n, kind)
    P, states = hu.build_transition_fractions(n, E, Q_, K)
    group = explicit_law_group(n, kind, Q_, K)
    if restrict_tau_identity:
        ident = tuple(range(len(Q_)))
        group = [(s, ident) for s, t in group]
    mu = {x: mu0.get(x, Fraction(0)) for x in states}
    violations_by_t = []
    for t in range(max_t + 1):
        bad = Fraction(0)
        for x in states:
            px = mu[x]
            for sigma, tau in group:
                gx = hu.apply_action(x, sigma, tau)
                diff = abs(px - mu[gx])
                if diff > bad:
                    bad = diff
        violations_by_t.append(str(bad))
        # advance
        if t < max_t:
            new = {x: Fraction(0) for x in states}
            for x in states:
                px = mu[x]
                if px == 0:
                    continue
                for y, p in P[x].items():
                    new[y] += px * p
            mu = new
    return {"violations_by_t": violations_by_t}


def sample_from_dist(P: np.ndarray, dist: np.ndarray, rng: np.random.Generator) -> int:
    return int(rng.choice(len(dist), p=dist / dist.sum()))


def simulate_trajectory(P: np.ndarray, start: int, steps: int, rng: np.random.Generator):
    s = start
    seq = [s]
    events = []
    for _ in range(steps):
        row = P[s]
        s = int(rng.choice(len(row), p=row))
        seq.append(s)
    return seq


def trajectory_stabilizer_size(
    states_seq: Sequence[hu.State], kind: str, n: int, Q_, K
) -> int:
    group = explicit_law_group(n, kind, Q_, K)
    count = 0
    for sigma, tau in group:
        ok = True
        for x in states_seq:
            if hu.apply_action(x, sigma, tau) != x:
                ok = False
                break
        if ok:
            count += 1
    return count


def stationary_distribution_for_class(P, C):
    pi = hu.class_stationary(P, C)
    return pi


def behavioral_stats(
    P: np.ndarray,
    states: Sequence[hu.State],
    n: int,
    E: Sequence[hu.Edge],
    Q_,
    start_dist: np.ndarray,
    n_runs: int = 400,
    horizon: int = 60,
    window: int = 4,
    lag: int = 12,
    seed: int = 20261231,
):
    """Monte Carlo (fixed seed) behavioral partition / macro profile."""
    rng = np.random.default_rng(seed)
    hqs, sos, hparts, aris = [], [], [], []
    for _ in range(n_runs):
        s0 = sample_from_dist(P, start_dist, rng)
        seq_idx = simulate_trajectory(P, s0, horizon + window + lag, rng)
        seq = [states[i] for i in seq_idx]
        hqs.append(np.mean([hu.composition_entropy(x, Q_) for x in seq]))
        sos.append(np.mean([hu.spatial_order(x, E) for x in seq]))
        hparts.append(hu.behavioral_partition_entropy(seq[:window]))
        aris.append(
            hu.behavioral_partition_stability(
                seq[:window], seq[lag : lag + window]
            )
        )
    return {
        "n_runs": n_runs,
        "horizon": horizon,
        "window": window,
        "lag": lag,
        "mean_composition_entropy": float(np.mean(hqs)),
        "sd_composition_entropy": float(np.std(hqs)),
        "mean_spatial_order": float(np.mean(sos)),
        "sd_spatial_order": float(np.std(sos)),
        "mean_behavioral_partition_entropy": float(np.mean(hparts)),
        "sd_behavioral_partition_entropy": float(np.std(hparts)),
        "mean_behavioral_partition_ARI": float(np.mean(aris)),
        "sd_behavioral_partition_ARI": float(np.std(aris)),
    }


def stationary_initial_on_class(P, C):
    pi = hu.class_stationary(P, C)
    dist = np.zeros(P.shape[0])
    for i, idx in enumerate(C):
        dist[idx] = pi[i]
    return dist


def uniform_distribution(n, Q_=Q):
    N = len(Q_) ** n
    return np.ones(N) / N


# ---------------------------------------------------------------------------
# E1: symmetry layers
# ---------------------------------------------------------------------------

def run_E1():
    K = hu.split_kernel()
    out = {}
    for n in (4, 5, 6):
        for kind in ("cycle", "complete"):
            key = f"{kind}_n{n}"
            if n > 5 and kind == "complete":
                # avoid expensive explicit 2*720 group checks; report structural sizes
                entry = {
                    "law_group_size": hu.law_group_size(n, kind, Q, K),
                    "state_symmetry_size": len(hu.state_relabel_symmetries(Q, K)),
                    "site_symmetry_order": hu.graph_symmetry_order(n, kind),
                }
            else:
                E = hu.make_edges(n, kind)
                P, states = hu.build_transition_matrix(n, E, Q, K)
                s0 = states.index((0,) * n)
                s1 = states.index((1,) * n)
                # law group / initial stabilizers
                g_law = hu.law_group_size(n, kind, Q, K)
                stab_all0 = hu.state_stabilizer_size((0,) * n, kind, n, Q, K)
                stab_all1 = hu.state_stabilizer_size((1,) * n, kind, n, Q, K)
                # distribution checks with explicit group
                equiv = exact_equivariance_check(n, kind, K)
                mu_iid = {x: Fraction(1, 2**n) for x in states}
                mu_mix = {x: Fraction(0) for x in states}
                mu_mix[(0,) * n] = Fraction(1, 2)
                mu_mix[(1,) * n] = Fraction(1, 2)
                inv_iid = exact_distribution_invariance(n, kind, K, mu_iid, 6)
                inv_mix = exact_distribution_invariance(n, kind, K, mu_mix, 6)
                mu_pure = {x: Fraction(0) for x in states}
                mu_pure[(0,) * n] = Fraction(1)
                inv_pure_site = exact_distribution_invariance(
                    n, kind, K, mu_pure, 6, restrict_tau_identity=True
                )
                inv_pure_full = exact_distribution_invariance(
                    n, kind, K, mu_pure, 6, restrict_tau_identity=False
                )
                # representative recurrent states & stabilizers
                allrc = hu.recurrent_classes(P)
                examples = []
                for C in allrc:
                    x = states[C[0]]
                    st = hu.state_stabilizer_size(x, kind, n, Q, K)
                    orb = g_law // st
                    examples.append(
                        {
                            "example_state": list(x),
                            "class_size": len(C),
                            "stabilizer_size": st,
                            "orbit_size": orb,
                        }
                    )
                # representative sampled history from all-0
                seq_idx = simulate_trajectory(
                    P, s0, 4, np.random.default_rng(1)
                )
                seq = [states[i] for i in seq_idx]
                hist_stab = trajectory_stabilizer_size(seq, kind, n, Q, K)
                entry = {
                    "law_group_size": g_law,
                    "site_symmetry_order": hu.graph_symmetry_order(n, kind),
                    "state_symmetry_size": len(hu.state_relabel_symmetries(Q, K)),
                    "initial_all0_stabilizer_size": stab_all0,
                    "initial_all0_orbit_size": g_law // stab_all0,
                    "initial_all1_stabilizer_size": stab_all1,
                    "equivariance_exact_violations": equiv["violations"],
                    "distribution_iid_violations_by_t": inv_iid["violations_by_t"],
                    "distribution_constmix_violations_by_t": inv_mix["violations_by_t"],
                    "distribution_pure_all0_site_only_violations_by_t": inv_pure_site[
                        "violations_by_t"
                    ],
                    "distribution_pure_all0_full_law_violations_by_t": inv_pure_full[
                        "violations_by_t"
                    ],
                    "recurrent_state_examples": examples,
                    "sampled_history_len5_stabilizer_size": hist_stab,
                    "sampled_history_len5_orbit_size": g_law // hist_stab,
                }
            out[key] = entry
    return out


# ---------------------------------------------------------------------------
# E2: asymmetry sources
# ---------------------------------------------------------------------------

def site_biased_transition_matrix(n: int, kind: str, p_flip_lower: Fraction):
    """Non-homogeneous control: split equal pair, flipping lower-index endpoint
    with probability p_flip_lower.  Site labels are privileged; MUST NOT be
    counted as spontaneous homogeneous organization."""
    E = hu.make_edges(n, kind)
    states = hu.all_states(n, Q)
    idx = {x: i for i, x in enumerate(states)}
    P = np.zeros((len(states), len(states)))
    w = 1.0 / len(E)
    for si, x in enumerate(states):
        for u, v in E:
            if x[u] == x[v]:
                out_same = [0 if x[u] == 1 else 1, x[v]]
                out_same2 = [x[u], 0 if x[v] == 1 else 1]
                yu = list(x)
                yu[u] = out_same[0]
                P[si, idx[tuple(yu)]] += w * float(p_flip_lower)
                yv = list(x)
                yv[v] = out_same2[1]
                P[si, idx[tuple(yv)]] += w * float(1 - p_flip_lower)
            else:
                P[si, si] += w
    return P, states


def scheduler_biased_matrix(n: int, kind: str, K: hu.Kernel, site0: int = 0):
    """Non-uniform event law: edges incident to site0 get weight 2, others 1."""
    E = hu.make_edges(n, kind)
    weights = []
    for u, v in E:
        weights.append(Fraction(2) if (u == site0 or v == site0) else Fraction(1))
    Z = sum(weights)
    weights = [w / Z for w in weights]
    return hu.build_transition_matrix(n, E, Q, K, event_weights=weights)


def run_E2():
    out = {}
    # 1. local stochastic split vs deterministic flipboth on C4, C6
    for n in (4, 6):
        E = hu.make_edges(n, "cycle")
        results = {}
        for label, K in [("split_XX-stay", hu.split_kernel()), ("flipboth_FF-stay", hu.flipboth_kernel())]:
            P, states = hu.build_transition_matrix(n, E, Q, K)
            s0 = states.index((0,) * n)
            rc = hu.recurrent_classes(P)
            means = [hu.recurrent_class_means(P, states, C, Q, E) for C in rc]
            ps = hu.absorption_probabilities(P, s0, rc)
            results[label] = {
                "recurrent_classes": len(rc),
                "class_sizes": [len(C) for C in rc],
                "absorption_probs": [round(float(p), 12) for p in ps],
                "mean_spatial_order": [round(m["mean_spatial_order"], 12) for m in means],
                "all_frozen": all(hu.is_frozen_on_class(P, C) for C in rc),
            }
        out[f"E2a_local_coin_vs_deterministic_cycle_n{n}"] = results

    # 2. seeded initial asymmetry on even cycle split rule
    E4 = hu.make_edges(4, "cycle")
    P, states = hu.build_transition_matrix(4, E4, Q, hu.split_kernel())
    rc = hu.recurrent_classes(P)
    idx = {x: i for i, x in enumerate(states)}
    all0 = idx[(0, 0, 0, 0)]
    seedstate = idx[(1, 0, 0, 0)]
    ps_all0 = hu.absorption_probabilities(P, all0, rc)
    ps_seed = hu.absorption_probabilities(P, seedstate, rc)
    # uniformly random seed location (rotation-invariant distribution)
    seed_states = [idx[tuple(1 if j == i else 0 for j in range(4))] for i in range(4)]
    ps_random_seed = []
    for C_i in range(len(rc)):
        avg = sum(hu.absorption_probabilities(P, s, rc)[C_i] for s in seed_states) / 4
        ps_random_seed.append(avg)
    out["E2b_seeded_C4"] = {
        "recurrent_states": [list(states[C[0]]) for C in rc],
        "from_all0": [round(float(p), 12) for p in ps_all0],
        "from_fixed_seed_1000": [round(float(p), 12) for p in ps_seed],
        "from_uniform_random_seed": [round(float(p), 12) for p in ps_random_seed],
    }
    # deterministic copy rule: static from all0, grows from seed
    Kcopy = hu.structural_kernel("S", "S", "copy1")
    Pc, statesc = hu.build_transition_matrix(4, E4, Q, Kcopy)
    rcc = hu.recurrent_classes(Pc)
    s0c = statesc.index((0, 0, 0, 0))
    ssc = statesc.index((1, 0, 0, 0))
    out["E2b_deterministic_copy_C4"] = {
        "static_from_all0": bool(abs(Pc[s0c, s0c] - 1.0) < 1e-12),
        "from_seed_class_states": [
            list(statesc[C[0]]) for C in rcc if hu.absorption_probabilities(Pc, ssc, rcc)[rcc.index(C)] > 1e-12
        ],
        "from_seed_absorption": [
            round(float(p), 12)
            for p in hu.absorption_probabilities(Pc, ssc, rcc)
        ],
    }

    # 3. site-indexed law asymmetry (non-homogeneous control) on C4
    out["E2c_site_indexed_bias_C4"] = {}
    # standard homogeneous split
    Pstd, states_std = hu.build_transition_matrix(4, E4, Q, hu.split_kernel())
    rc_std = hu.recurrent_classes(Pstd)
    idx_std = {x: i for i, x in enumerate(states_std)}
    for p_low in [Fraction(1, 2), Fraction(3, 4), Fraction(9, 10), Fraction(1)]:
        Pb, statesb = site_biased_transition_matrix(4, "cycle", p_low)
        rcb = hu.recurrent_classes(Pb)
        s0b = statesb.index((0, 0, 0, 0))
        ps = hu.absorption_probabilities(Pb, s0b, rcb)
        # probability site0 ends in state 1 (absorbing states only)
        p_site0_one = sum(
            float(p) for p, C in zip(ps, rcb) if statesb[C[0]][0] == 1
        )
        out["E2c_site_indexed_bias_C4"][str(p_low)] = {
            "recurrent_states": [list(statesb[C[0]]) for C in rcb],
            "absorption_probs": [round(float(p), 12) for p in ps],
            "prob_site0_equals1_at_absorption": round(p_site0_one, 12),
        }

    # 4. biased scheduler (site-0 incident edges weighted 2x)
    Pb, statesb = scheduler_biased_matrix(4, "cycle", hu.split_kernel(), site0=0)
    rcb = hu.recurrent_classes(Pb)
    s0b = statesb.index((0, 0, 0, 0))
    ps = hu.absorption_probabilities(Pb, s0b, rcb)
    Pstd4, states_std4 = hu.build_transition_matrix(4, E4, Q, hu.split_kernel())
    s0_std = states_std4.index((0, 0, 0, 0))
    dist_std = Pstd4[s0_std]
    dist_bias = Pb[s0b]
    p_site0_one_std = float(
        sum(dist_std[i] for i, x in enumerate(states_std4) if x[0] == 1)
    )
    p_site0_one_bias = float(
        sum(dist_bias[i] for i, x in enumerate(statesb) if x[0] == 1)
    )
    out["E2d_scheduler_bias_C4"] = {
        "law_site_symmetry": "broken: edges incident to site 0 have weight 2",
        "absorption_probs": [round(float(p), 12) for p in ps],
        "uniform_scheduler_step1_prob_site0_equals1": round(p_site0_one_std, 12),
        "biased_scheduler_step1_prob_site0_equals1": round(p_site0_one_bias, 12),
        "note": "site-0 event weighting biases finite-time occupation, not asymptotic phase probability",
    }

    # 5. single-edge fixed schedule from all-0 (non-homogeneous in time)
    E_single = [(0, 1)]
    Ps, statess = hu.build_transition_matrix(4, E_single, Q, hu.split_kernel())
    rcs = hu.recurrent_classes(Ps)
    s0s = statess.index((0, 0, 0, 0))
    pss = hu.absorption_probabilities(Ps, s0s, rcs)
    reachable_single = [
        {"state": list(statess[C[0]]), "probability": round(float(p), 12)}
        for p, C in zip(pss, rcs)
        if p > 1e-12
    ]
    out["E2e_single_edge_schedule_C4"] = {
        "reachable_recurrent_states_from_all0": reachable_single,
        "note": "only edge {0,1} is ever scheduled; a local split stays a frozen local defect, no domain spreads",
    }
    return out


# ---------------------------------------------------------------------------
# E3: controls and noise melting
# ---------------------------------------------------------------------------

def run_E3():
    out = {}
    n = 6
    E_cycle = hu.make_edges(n, "cycle")
    E_complete = hu.make_edges(n, "complete")
    split = hu.split_kernel()
    reset = hu.random_reset_kernel(Q)

    # identity and seeded-frozen controls
    K_id = hu.identity_kernel(Q)
    P_id, states = hu.build_transition_matrix(n, E_cycle, Q, K_id)
    rc_id = hu.recurrent_classes(P_id)
    out["E3_identity_C6"] = {
        "recurrent_classes": len(rc_id),
        "all_frozen": all(hu.is_frozen_on_class(P_id, C) for C in rc_id),
        "all0_measures": {
            "composition_entropy": hu.composition_entropy((0,) * n, Q),
            "spatial_order": hu.spatial_order((0,) * n, E_cycle),
        },
        "seeded_alternating_static_measures": {
            "composition_entropy": hu.composition_entropy((0, 1, 0, 1, 0, 1), Q),
            "spatial_order": hu.spatial_order((0, 1, 0, 1, 0, 1), E_cycle),
        },
    }

    # pure noise control: stationary uniform over {0,1}^n
    Pn, statesn = hu.build_transition_matrix(n, E_cycle, Q, reset)
    rcn = hu.recurrent_classes(Pn)
    out["E3_pure_reset_noise_C6"] = {
        "recurrent_classes": len(rcn),
        "class_size": len(rcn[0]),
        "uniform_stationary": bool(
            np.allclose(hu.class_stationary(Pn, rcn[0]), np.ones(len(rcn[0])) / len(rcn[0]))
        ),
        "exact_mean_composition_entropy": float(
            np.mean([hu.composition_entropy(x, Q) for x in statesn])
        ),
        "exact_mean_spatial_order": float(
            np.mean([hu.spatial_order(x, E_cycle) for x in statesn])
        ),
    }

    # voter control: from all-0 static; from uniform iid coarsens to consensus
    Kv = hu.voter_kernel()
    Pv, statesv = hu.build_transition_matrix(n, E_cycle, Q, Kv)
    rcv = hu.recurrent_classes(Pv)
    s0v = statesv.index((0,) * n)
    out["E3_voter_C6"] = {
        "recurrent_states": [list(statesv[C[0]]) for C in rcv],
        "static_from_all0": bool(abs(Pv[s0v, s0v] - 1.0) < 1e-12),
        "mean_spatial_order_at_consensus": 0.0,
    }

    # split rule on complete and cycle: exact stationary macro stats
    for kind, E in [("cycle", E_cycle), ("complete", E_complete)]:
        P, states = hu.build_transition_matrix(n, E, Q, split)
        rc = hu.recurrent_classes(P)
        m = [hu.recurrent_class_means(P, states, C, Q, E) for C in rc]
        out[f"E3_split_{kind}_C6_exact"] = {
            "recurrent_classes": len(rc),
            "class_sizes": [len(C) for C in rc],
            "all_frozen": all(hu.is_frozen_on_class(P, C) for C in rc),
            "mean_spatial_order": [round(x["mean_spatial_order"], 12) for x in m],
            "mean_composition_entropy": [
                round(x["mean_composition_entropy"], 12) for x in m
            ],
        }

    # noise melting curve on C4, C6 and K6
    melting = []
    for kind, E in [("cycle", E_cycle), ("complete", E_complete)]:
        for eps in [Fraction(0), Fraction(1, 100), Fraction(1, 20), Fraction(1, 10), Fraction(1, 4), Fraction(1, 2), Fraction(1)]:
            K_mix = hu.mixture_kernel(split, reset, eps)
            P, states = hu.build_transition_matrix(n, E, Q, K_mix)
            rc = hu.recurrent_classes(P)
            # unique class for eps>0; for eps=0 may be two alternating states on cycle
            means = [hu.recurrent_class_means(P, states, C, Q, E) for C in rc]
            weights = [len(C) for C in rc]
            mean_so = sum(w * mm["mean_spatial_order"] for w, mm in zip(weights, means)) / sum(weights)
            mean_hq = sum(w * mm["mean_composition_entropy"] for w, mm in zip(weights, means)) / sum(weights)
            entry = {
                "interaction": kind,
                "eps": float(eps),
                "recurrent_classes": len(rc),
                "class_sizes": [len(C) for C in rc],
                "stationary_mean_spatial_order": round(float(mean_so), 12),
                "stationary_mean_composition_entropy": round(float(mean_hq), 12),
            }
            melting.append(entry)
    out["E3_noise_melting"] = melting

    # repair probability at horizon h=40 for perturbed alternating C6 vs eps
    repair = []
    n_rep = 6
    E_rep = hu.make_edges(n_rep, "cycle")
    P0, states_rep = hu.build_transition_matrix(n_rep, E_rep, Q, split)
    idx_rep = {x: i for i, x in enumerate(states_rep)}
    alt = (0, 1, 0, 1, 0, 1)
    alt_idx = idx_rep[alt]
    # single-site perturbations of alt (6 states)
    pert = []
    for i in range(n_rep):
        y = list(alt)
        y[i] = 1 - y[i]
        pert.append(idx_rep[tuple(y)])
    # recurrent ordered set: states with equal edge count 0 (alternating)
    ordered_set = [i for i, x in enumerate(states_rep) if hu.equal_edge_count(x, E_rep) == 0]
    for eps in [Fraction(0), Fraction(1, 100), Fraction(1, 20), Fraction(1, 10), Fraction(1, 4), Fraction(1, 2), Fraction(1)]:
        Km = hu.mixture_kernel(split, reset, eps)
        P, states = hu.build_transition_matrix(n_rep, E_rep, Q, Km)
        h = 40
        Ph = np.linalg.matrix_power(P, h)
        p_rep = float(np.mean([Ph[i, ordered_set].sum() for i in pert]))
        repair.append({"interaction": "cycle", "n": n_rep, "eps": float(eps), "h": h, "prob_ordered_at_h": round(p_rep, 12)})
    out["E3_repair_vs_noise_C6"] = repair
    return out


# ---------------------------------------------------------------------------
# E4: operational measures table / behavioral Monte Carlo
# ---------------------------------------------------------------------------

def run_E4():
    out = {}
    n = 6
    E_cycle = hu.make_edges(n, "cycle")
    E_complete = hu.make_edges(n, "complete")
    split = hu.split_kernel()
    reset = hu.random_reset_kernel(Q)
    K_id = hu.identity_kernel(Q)

    # behavioral MC regimes
    regimes = {}
    # (a) split on alternating C6
    P, states = hu.build_transition_matrix(n, E_cycle, Q, split)
    rc = hu.recurrent_classes(P)
    dist = np.zeros(P.shape[0])
    for C in rc:
        pi = hu.class_stationary(P, C)
        for i, idx in enumerate(C):
            dist[idx] += pi[i] / len(rc)
    regimes["split_cycle_C6"] = behavioral_stats(P, states, n, E_cycle, Q, dist)

    # (b) split on odd C7 one-defect
    n7 = 7
    E7 = hu.make_edges(n7, "cycle")
    P7, states7 = hu.build_transition_matrix(n7, E7, Q, split)
    rc7 = hu.recurrent_classes(P7)
    dist7 = stationary_initial_on_class(P7, rc7[0])
    regimes["split_cycle_C7"] = behavioral_stats(P7, states7, n7, E7, Q, dist7, n_runs=300, horizon=80)

    # (c) split on complete K6
    Pk, statesk = hu.build_transition_matrix(n, E_complete, Q, split)
    rck = hu.recurrent_classes(Pk)
    distk = stationary_initial_on_class(Pk, rck[0])
    regimes["split_complete_K6"] = behavioral_stats(Pk, statesk, n, E_complete, Q, distk)

    # (d) pure noise C6
    Pn, statesn = hu.build_transition_matrix(n, E_cycle, Q, reset)
    rcn = hu.recurrent_classes(Pn)
    distn = np.ones(Pn.shape[0]) / Pn.shape[0]
    regimes["pure_reset_noise_C6"] = behavioral_stats(Pn, statesn, n, E_cycle, Q, distn)

    # (e) identity all-0 static C6
    Pi, statesi = hu.build_transition_matrix(n, E_cycle, Q, K_id)
    disti = np.zeros(Pi.shape[0]); disti[statesi.index((0,) * n)] = 1.0
    regimes["identity_static_C6"] = behavioral_stats(Pi, statesi, n, E_cycle, Q, disti, n_runs=5)

    # (f) frozen alternating seeded under identity (initial asymmetry only)
    distf = np.zeros(Pi.shape[0]); distf[statesi.index((0, 1, 0, 1, 0, 1))] = 1.0
    regimes["identity_frozen_alt_seeded_C6"] = behavioral_stats(Pi, statesi, n, E_cycle, Q, distf, n_runs=5)

    out["E4_behavioral_regimes"] = regimes

    # exact split-rule scaling summary and orbit/stabilizer data for n=4..10
    scaling = []
    for n_ in range(4, 11):
        E = hu.make_edges(n_, "cycle")
        P, states = hu.build_transition_matrix(n_, E, Q, split)
        rc = hu.recurrent_classes(P)
        s0 = states.index((0,) * n_)
        ps = hu.absorption_probabilities(P, s0, rc)
        means = [hu.recurrent_class_means(P, states, C, Q, E) for C in rc]
        entry = {
            "n": n_,
            "parity": "even" if n_ % 2 == 0 else "odd",
            "recurrent_classes": len(rc),
            "class_sizes": [len(C) for C in rc],
            "all_frozen": all(hu.is_frozen_on_class(P, C) for C in rc),
            "absorption_probs": [round(float(p), 12) for p in ps],
            "mean_spatial_order": [round(m["mean_spatial_order"], 12) for m in means],
            "mean_composition_entropy": [round(m["mean_composition_entropy"], 12) for m in means],
        }
        if n_ <= 8:
            entry["expected_absorption_time_from_all0"] = round(
                hu.expected_absorption_time(P, s0, rc), 12
            )
            # repair: single-site perturbations of an example recurrent state
            C0 = rc[0]
            x0 = states[C0[0]]
            pert = []
            for i in range(n_):
                y = list(x0)
                y[i] = 1 - y[i]
                pert.append(states.index(tuple(y)))
            # All recurrent states are the ordered minimal-e set; check this
            # rather than defining repair relative to a preassigned target shape.
            ordered_min_e = all(
                hu.equal_edge_count(states[i], E) == (n_ % 2)
                for C in rc
                for i in C
            )
            entry["recurrent_set_is_minimal_equal_edge_set"] = bool(ordered_min_e)
            entry["eventual_repair_prob_to_ordered_recurrent_set"] = 1.0 if ordered_min_e else None
            entry["expected_repair_time_mean_over_perturbations"] = round(
                float(np.mean([hu.expected_absorption_time(P, s, rc) for s in pert])), 12
            )
            Ph40 = np.linalg.matrix_power(P, 40)
            rec_set = [i for C in rc for i in C]
            entry["finite_horizon_repair_prob_h40"] = round(
                float(np.mean([Ph40[s, rec_set].sum() for s in pert])), 12
            )
        scaling.append(entry)
    out["E4_split_cycle_scaling"] = scaling

    # representative history stabilizer for C5 and C6 from all-0
    hist = {}
    for n_ in (5, 6):
        E = hu.make_edges(n_, "cycle")
        P, states = hu.build_transition_matrix(n_, E, Q, split)
        s0 = states.index((0,) * n_)
        seq = [states[i] for i in simulate_trajectory(P, s0, 6, np.random.default_rng(7))]
        st = trajectory_stabilizer_size(seq, "cycle", n_, Q, split)
        hist[f"cycle_n{n_}"] = {
            "law_group_size": hu.law_group_size(n_, "cycle", Q, split),
            "history_stabilizer_size": st,
            "history_orbit_size": hu.law_group_size(n_, "cycle", Q, split) // st,
            "states": [list(x) for x in seq[:4]],
        }
    out["E4_history_symmetry"] = hist

    # ternary cyclic dominance law-state-asymmetry probe
    cyc = {}
    for n_ in (4, 5):
        for kind in ("cycle", "complete"):
            E = hu.make_edges(n_, kind)
            K = hu.cyclic_dominance_kernel()
            P, states = hu.build_transition_matrix(n_, E, (0, 1, 2), K)
            rc = hu.recurrent_classes(P)
            cyc[f"{kind}_n{n_}"] = {
                "law_state_symmetry_size": len(
                    hu.state_relabel_symmetries((0, 1, 2), K)
                ),
                "recurrent_classes": len(rc),
                "class_states": [list(states[C[0]]) for C in rc],
                "all_consensus": all(
                    all(hu.state_diversity(states[i], (0, 1, 2)) == 1 for i in C)
                    for C in rc
                ),
            }
    out["E4_cyclic_dominance_probe"] = cyc
    return out


if __name__ == "__main__":
    results = {}
    print("Running E1...")
    results["E1_symmetry_layers"] = run_E1()
    print("Running E2...")
    results["E2_asymmetry_sources"] = run_E2()
    print("Running E3...")
    results["E3_controls_noise"] = run_E3()
    print("Running E4...")
    results["E4_measures"] = run_E4()
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "experiment_results.json").write_text(json.dumps(results, indent=2))
    print("Wrote", DATA / "experiment_results.json")
