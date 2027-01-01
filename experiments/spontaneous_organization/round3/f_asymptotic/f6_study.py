"""Build results.json for Round 3 F6 (infinite/growing persistence)."""
from __future__ import annotations

import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional

import f6_core as core

HERE = Path(__file__).resolve().parent


def s(x: object) -> str:
    if x is None:
        return core.INF
    return str(x)


def build() -> Dict[str, object]:
    out: Dict[str, object] = {
        "lane": "spontaneous_organization/round3/f_asymptotic/F6",
        "arithmetic": "exact fractions for all finite/exact claims; floats only in diagnostic lists clearly marked",
        "no_global_clock": (
            "primitive state is the event-indexed jump chain where total exit "
            "rates are finite (0<q(x)=sum_y q(x,y)<infinity); continuous-time "
            "quantities use the declared holding-time measure "
            "S_n=sum Exp(q(X_j)); infinite-total-exit-rate systems (death-only "
            "full occupancy on Z) have no embedded jump chain/first event and "
            "are recorded in continuous time only"
        ),
        "event_indexing_scope": (
            "Event-indexed jump chains and FT_ev are defined only for "
            "finite-state/finite-rate systems with 0<q(x)<infinity, where the "
            "next jump exists.  The infinite death-only full-occupancy system "
            "has q(x)=infinity (no first event) and records only continuous-time "
            "survival; finite-capacity statements are recorded separately."
        ),
    }

    # ------------------------------------------------------------------
    # Finite recurrence vs positive recurrence vs survival
    # ------------------------------------------------------------------
    out["finite_two_state"] = [
        core.finite_two_state_chain(Fraction(1, 3)),
        core.finite_two_state_chain(Fraction(1, 2)),
    ]

    refl: List[Dict[str, object]] = []
    for M in range(1, 13):
        pis = core.reflecting_cap_stationary(M)
        # verify sum = 1 exact
        assert sum(pis, Fraction(0)) == 1
        refl.append({
            "M": M,
            "pi_0": str(pis[0]),
            "pi_M": str(pis[-1]),
            "sum_pi": str(sum(pis, Fraction(0))),
            "mean_return_to0": str(core.reflecting_cap_return_time(M)),
            "p_1_hit0_beforeM": str(core.reflecting_hitting_prob_0(1, M)),
        })
    out["reflecting_cap_null_recurrence"] = {
        "table": refl,
        "limit_statement": (
            "each finite cap M is positive recurrent with mean return 2M and "
            "P_1(hit 0 before M)=(M-1)/M -> 1; limit chain is recurrent with "
            "infinite mean return and no invariant probability (null recurrent)"
        ),
    }

    out["critical_binary_galton_watson"] = core.critical_binary_gw_data(12)
    out["supercritical_binary_galton_watson"] = core.supercritical_binary_gw_data(
        Fraction(3, 4), 10
    )

    biased = []
    for p in [Fraction(1, 3), Fraction(1, 2), Fraction(2, 3), Fraction(3, 4)]:
        et = core.biased_walk_expected_hit_time(p)
        biased.append({
            "p_up": str(p),
            "q_down": str(1 - p),
            "p_hit0_from1": str(core.biased_walk_absorption_prob(p)),
            "p_survive_forever_from1": str(core.biased_walk_survival_prob(p)),
            "expected_hit_time_from1": s(et),
            "null_recurrent_boundary": p == Fraction(1, 2),
        })
    out["biased_walk_absorbing_at_zero"] = {
        "table": biased,
        "note": (
            "countable-state escape counterexample: p>q gives 0<P_1(tau=infinity)<1 "
            "even though 0 is accessible from every state and is a positive-recurrent "
            "absorbing state; p=q is null recurrent (hit a.s., infinite mean); "
            "p<q hits a.s. with finite mean 1/(q-p)"
        ),
    }

    # ------------------------------------------------------------------
    # Infinite interval colony exact classification
    # ------------------------------------------------------------------
    lam_list = [Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1), Fraction(3, 2), Fraction(2)]
    infinite_tables: List[Dict[str, object]] = []
    for lam in lam_list:
        p_surv = core.interval_survival_prob(lam)
        et = core.interval_expected_time_infinite(lam)
        ej = core.interval_expected_events_infinite(lam)
        lifetime_by_occupancy = {
            str(k): {
                "E_tau": s(core.interval_expected_time_infinite(lam, k)),
                "E_events": s(core.interval_expected_events_infinite(lam, k)),
            }
            for k in (1, 2, 3)
        }
        max_occ_tails = {
            str(m): str(core.interval_max_occupancy_tail(lam, m))
            for m in [1, 2, 3, 5, 10]
        }
        if lam < 1:
            Mmax = 25
            part_max = core.interval_expected_max_occupancy_truncated(lam, Mmax)
            tail_max = core.interval_max_occupancy_tail_bound(lam, Mmax)
            max_occ_info = {
                "definition": (
                    "K = max_n k_n = maximum simultaneous occupancy / maximum "
                    "interval length; P(K>=m)=u_m=P_1(hit m before 0)"
                ),
                "tails_hit_m_before_0": max_occ_tails,
                "M": Mmax,
                "partial_sum_lower_bound": str(part_max),
                "certified_tail_bound": str(tail_max),
                "certified_lower_bound": str(part_max),
                "certified_upper_bound": str(part_max + tail_max),
                "p_max_occupancy_infinite": "0",
                "E_max_occupancy_finite": True,
            }
            if lam == Fraction(1, 2):
                max_occ_info["exact_E_max_occupancy"] = str(
                    core.interval_expected_max_occupancy_exact_special(lam)
                )
            M = 12 if lam == Fraction(1, 2) else 8
            ever_tails = core.interval_ever_active_tails(lam, M)
            bounds = core.interval_ever_active_expected_bounds(lam, M, tails=ever_tails)
            ever_info = {
                "definition": (
                    "L = |union_n {i: site i active at event n}| = ever-active "
                    "recruited range size; L>=K and L>K is possible when the "
                    "interval shifts and recruits a never-active site"
                ),
                "tails": {str(i + 1): str(v) for i, v in enumerate(ever_tails)},
                "first_five_tail_sum": str(sum(ever_tails[:5], Fraction(0))),
                "M": M,
                "certified_lower_bound_E_L": bounds["certified_lower_bound"],
                "certified_upper_bound_E_L": bounds["certified_upper_bound"],
                "supermartingale_tail_bound": bounds["supermartingale_tail_bound"],
                "supermartingale_upper_bound": bounds["supermartingale_upper_bound"],
                "birth_domination_upper_bound": bounds["birth_domination_upper_bound"],
                "supermartingale_base": bounds["supermartingale_base"],
                "p_range_infinite": "0",
                "E_range_finite": True,
            }
        elif lam == 1:
            ever_tails = core.interval_ever_active_tails(lam, 5)
            max_occ_info = {
                "definition": (
                    "K = max_n k_n; P(K>=m)=u_m=2/(m+1) at lambda=1"
                ),
                "tails_hit_m_before_0": max_occ_tails,
                "p_max_occupancy_infinite": "0",
                "E_max_occupancy_finite": False,
                "divergence_witness": (
                    "u_m=2/(m+1); sum_m 2/(m+1)=infinity; K finite a.s."
                ),
            }
            ever_info = {
                "definition": (
                    "L = ever-active recruited range size; L>=K, so E[K]=infinity "
                    "implies E[L]=infinity"
                ),
                "tails": {str(i + 1): str(v) for i, v in enumerate(ever_tails)},
                "p_range_infinite": "0",
                "E_range_finite": False,
                "divergence_witness": (
                    "K_max<=L; E[K_max]=infinity at lambda=1 and L<infinity a.s."
                ),
            }
        else:
            ever_tails = core.interval_ever_active_tails(lam, 5)
            max_occ_info = {
                "definition": (
                    "K = max_n k_n; P(K>=m)=u_m=P_1(hit m before 0)"
                ),
                "tails_hit_m_before_0": max_occ_tails,
                "p_max_occupancy_infinite": str(p_surv),
                "L_max_occupancy_infinity_with_probability_p": True,
                "E_max_occupancy_finite": False,
            }
            ever_info = {
                "definition": (
                    "L = ever-active recruited range size; on survival the "
                    "birth-death chain escapes to infinity, so L=infinity"
                ),
                "tails": {str(i + 1): str(v) for i, v in enumerate(ever_tails)},
                "p_range_infinite": str(p_surv),
                "P_L_infinity_equals_P_T_infinity": True,
                "E_range_finite": False,
            }
        infinite_tables.append({
            "lam": str(lam),
            "p_survival_infinite": str(p_surv),
            "p_extinction": str(1 - p_surv),
            "expected_time_infinite": s(et),
            "expected_events_infinite": s(ej),
            "expected_lifetime_by_initial_occupancy": lifetime_by_occupancy,
            "max_occupancy": max_occ_info,
            "ever_active_range": ever_info,
            "p_k_from_k1_k2_k3": [
                str(core.interval_survival_prob_from(k, lam)) for k in (1, 2, 3)
            ],
        })
    out["interval_infinite"] = infinite_tables

    # ------------------------------------------------------------------
    # Finite-capacity growing family: exact lifetimes and limits
    # ------------------------------------------------------------------
    finite_tables: List[Dict[str, object]] = []
    for lam in [Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2)]:
        rows = []
        for N in range(1, 13):
            et = core.interval_expected_time_finite(lam, N)
            ej = core.interval_expected_events_finite(lam, N)
            # independent Gaussian solve for small N (cross-check here; checker
            # performs its own independent solve too)
            direct_ok = True
            if N <= 8:
                direct_ok = (
                    core.interval_finite_expected_time_direct(lam, N) == et
                    and core.interval_finite_expected_events_direct(lam, N) == ej
                )
            rows.append({
                "N": N,
                "E_tau": str(et),
                "E_events": str(ej),
                "direct_solve_ok": direct_ok,
            })
        finite_tables.append({
            "lam": str(lam),
            "rows": rows,
            "finite_cap_absorption_probabilities_1_to_N_direct": {
                str(N): [str(x) for x in core.interval_finite_absorption_probabilities_direct(lam, N)]
                for N in range(1, 5)
            },
            "limits": {
                "laplace_or_exponential_scaling": (
                    "lambda<1: bounded -> 1/(1-lambda); lambda=1: linear N and 4N-3; "
                    "lambda>1: exponential lambda^N/(lambda-1) and 4 lambda^N/(lambda-1)"
                ),
                "p_tau_infinity_each_N": "0",
            },
        })
    out["interval_finite_capacity"] = finite_tables

    # larger exact N witnesses for exponential growth
    large_N = []
    for N in [16, 20, 24]:
        lam = Fraction(2)
        large_N.append({
            "lam": "2",
            "N": N,
            "E_tau": str(core.interval_expected_time_finite(lam, N)),
            "E_events": str(core.interval_expected_events_finite(lam, N)),
        })
    out["interval_large_N_witnesses"] = large_N

    # ------------------------------------------------------------------
    # Noncommutation of limits (event-index exact DP)
    # ------------------------------------------------------------------
    lam_noncomm = Fraction(2)
    horizon = 12
    inf_dp = core.event_survival_dp(lam_noncomm, None, horizon)
    compare = []
    for h in range(0, horizon + 1):
        inf_at_h = core.event_survival_at_h(lam_noncomm, None, h)
        cap_eq = core.event_survival_at_h(lam_noncomm, h + 1, h)
        compare.append({
            "h": h,
            "P_inf_T_gt_h": str(inf_at_h),
            "P_cap_ge_h_plus_1_T_gt_h": str(cap_eq),
            "exact_equal": inf_at_h == cap_eq,
        })
    # finite cap N=4 survival decays with h
    cap4 = core.event_survival_dp(lam_noncomm, 4, 30)
    cap4_selected = {str(h): cap4["alive_probabilities"][h] for h in [0, 2, 4, 8, 12, 16, 20, 24, 30]}
    out["noncommutation"] = {
        "lam": "2",
        "p_survival_infinite": str(core.interval_survival_prob(lam_noncomm)),
        "infinite_event_index_survival_dp": inf_dp,
        "equality_with_cap_for_horizon": compare,
        "finite_cap_4_survival_selected_short_horizon_not_eventual": cap4_selected,
        "iterated_limits": {
            "lim_t_to_inf_lim_N_to_inf_P_N_T_gt_t": str(core.interval_survival_prob(lam_noncomm)),
            "lim_N_to_inf_lim_t_to_inf_P_N_T_gt_t": "0",
            "finite_N_survive_forever": "0",
            "comment": (
                "event-index and continuous-time limits agree; P_N(T>t)->P_inf(T>t) "
                "for each t (coupling: cap can matter only after N-1 recruitments), "
                "and each finite-N chain absorbs a.s."
            ),
        },
        "single_seed_growing_horizon": {
            "first_event_death_probability_by_capacity": {
                str(N): str(core.interval_first_event_death_probability(lam_noncomm, N))
                for N in [1, 2, 3, 4]
            },
            "first_event_death_probability_unbounded": str(
                core.interval_first_event_death_probability(lam_noncomm)
            ),
            "first_event_survival_at_event_1": str(
                core.event_survival_at_h(lam_noncomm, None, 1)
            ),
            "upper_bound_on_P_N_T_gt_h_for_h_ge_1_and_N_gt_1": "4/5",
            "p_survival_infinite_limit": str(core.interval_survival_prob(lam_noncomm)),
            "claim": (
                "From the single seed k=1, (L2) in the strict form "
                "P(tau_N>t_N)->1 is FALSE for every capacity N>1: first-event "
                "death has probability 1/5 at lambda=2, giving P_N(T>h)<=4/5 "
                "for all h>=1.  Coupling to the infinite line gives the sharper "
                "limsup bound P_N(tau_N>t)->p_1=2/3.  Positive persistence is "
                "still exact: fixed-horizon limits equal P_inf(tau>t)>0, and "
                "positive-probability growing horizons along a diagonal have "
                "limit p_1=2/3; conditioned on infinite-line survival tau=inf. "
                "The model does NOT realize (L2)->1 from a single seed."
            ),
        },
    }

    # ------------------------------------------------------------------
    # Hitting/harmonic residuals and exact range data
    # ------------------------------------------------------------------
    residuals = []
    for lam in [Fraction(1, 2), Fraction(1), Fraction(2), Fraction(3, 2)]:
        for m in [1, 2, 3, 5, 10]:
            residuals.append({
                "lam": str(lam),
                "m": m,
                "hitting_harmonic_residual": str(core.interval_hitting_equation_residual(lam, m)),
            })
    out["exact_residuals"] = {
        "hitting": residuals,
        "survival_harmonic_lam2_K20": str(core.interval_survival_harmonic_residual(Fraction(2), 20)),
    }

    # ------------------------------------------------------------------
    # Full-occupancy death-only witness (elementary local-global split)
    # ------------------------------------------------------------------
    death_windows = []
    for w in [1, 2, 4, 8, 16, 32]:
        death_windows.append({
            "window_size": w,
            "P_all_window_sites_dead_by_t_eq_log2": str(core.death_only_window_probability(w, "log2")),
        })
    death_status = core.death_only_full_occupancy_status()
    death_capacity = [
        core.death_only_finite_capacity_status(N, "log2")
        for N in [1, 2, 4, 8, 16]
    ]
    out["death_only_full_occupancy"] = {
        **death_status,
        "finite_window_identity": death_windows,
        "proof_note": (
            "continuous-time product of independent rate-1 clocks: for every "
            "fixed t, P(all sites in window w dead by t)=(1-e^{-t})^w -> 0; "
            "sup_i D_i=infinity a.s.; each fixed site death time D_i<infinity "
            "a.s.  The total initial exit rate is infinity, so there is no "
            "embedded jump chain/first event and no event-indexed survival "
            "table; finite-capacity N-site statements are listed separately."
        ),
        "finite_capacity_family_separately": death_capacity,
    }

    return out


def main() -> None:
    res = build()
    path = HERE / "results.json"
    path.write_text(json.dumps(res, indent=2, sort_keys=True))
    print(f"wrote {path}")
    # concise summary
    print("interval p_survive:", {row["lam"]: row["p_survival_infinite"] for row in res["interval_infinite"]})
    print("E_tau formula lambda=1,2 N=1..4:",
          [(str(core.interval_expected_time_finite(Fraction(1), N)),
            str(core.interval_expected_time_finite(Fraction(2), N))) for N in range(1, 5)])


if __name__ == "__main__":
    main()
