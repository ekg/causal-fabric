"""Run E7 exact finite trace/fairness/scheduler counterexample study.

Writes data/e7_results.json (and E7_MANIFEST.json with sha256 hashes).
Standard library only; exact arithmetic.
"""

import hashlib
import json
import os
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path

import e7_core as C

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def frac(x):
    if isinstance(x, Fraction):
        return str(x)
    return x


def jsonable(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    return obj


def simulate_site_schedule(T, start, sites, actions, pattern, repeats):
    """Deterministic stuttering site schedule.

    pattern: list of site ids; repeats: number of pattern repetitions.
    If a selected site has multiple enabled actions, this helper raises
    (tie-break must be declared); none of the used witnesses has that case.
    Returns state sequence, event sequence (None for stutter), applied actions.
    """
    actions_by_site = {}
    for a in actions:
        actions_by_site.setdefault(sites[a], []).append(a)
    state = start
    states = [state]
    events = []
    for _ in range(repeats):
        for site in pattern:
            ens = [a for a in actions_by_site.get(site, []) if a in T.get(state, {})]
            if len(ens) > 1:
                raise ValueError("ambiguous site selection in schedule witness")
            if not ens:
                events.append(None)
                states.append(state)
            else:
                a = ens[0]
                events.append(a)
                state = T[state][a]
                states.append(state)
    return states, events


def analyse_periodic_set(w, words, sites=None):
    T = w["T"]
    start = w["start"]
    actions = w["actions"]
    sites = sites or w["sites"]
    out = {}
    for x in words:
        st = C.periodic_fairness(T, start, x, sites, actions)
        if st is not None:
            out[x] = st
    return out


def main():
    t0 = time.time()
    res = {}

    # ------------------------------------------------------------------
    # 0. Raw named witnesses
    # ------------------------------------------------------------------
    named = {}
    for name, maker in [
        ("W_GF2", C.W_GF2), ("W_ESF3", C.W_ESF3), ("W_EWF3", C.W_EWF3),
        ("W_D5_parallel", C.W_D5_parallel), ("W_T5", C.W_T5),
        ("W_inhom", C.W_inhom), ("W_REV1", C.W_REV1), ("W_D8", C.W_D8),
        ("W_T1_2", lambda: C.W_T1(2)), ("W_T1_3", lambda: C.W_T1(3)),
    ]:
        w = maker()
        named[name] = w
        w["normalized"] = C.normalize_named(w)
    res["raw_witnesses"] = {k: v["normalized"] for k, v in named.items()}
    res["witness_notes"] = {k: v["description"] for k, v in named.items()}

    # ------------------------------------------------------------------
    # 1. Fairness granularity and linearization non-invariance
    # ------------------------------------------------------------------
    fair = {}

    # W_GF2: six linearizations of [a^2 b^2]; GF differs, ESF/EWF agree.
    w = named["W_GF2"]
    T, start, actions = w["T"], w["start"], w["actions"]
    L = 4
    tau = sorted(x for x in C.legal_words(T, actions, L=L, start=start)
                 if x.count("a") == 2 and x.count("b") == 2)
    assert len(tau) == 6
    cl, diag = C.operational_trace_classes(T, start, tau)
    assert len(cl) == 1 and len(cl[0]) == 6
    statuses = analyse_periodic_set(w, tau)
    fair["W_GF2"] = {
        "trace_class": tau,
        "class_count": len(cl),
        "class_sizes": [len(c) for c in cl],
        "diamond_diagnostics": diag,
        "I_checked_sound": C.global_independence_sound(T, actions, [("a", "b")], start),
        "statuses": statuses,
        "counts": {
            k: sum(1 for s in statuses.values() if s[k])
            for k in C.FAIRNESS_KEYS
        },
        "every_linearization": {
            k: all(s[k] for s in statuses.values()) for k in C.FAIRNESS_KEYS
        },
        "some_linearization": {
            k: any(s[k] for s in statuses.values()) for k in C.FAIRNESS_KEYS
        },
    }

    # W_ESF3 and W_EWF3: trace class [ab] = {ab,ba}, two linearizations.
    for key in ("W_ESF3", "W_EWF3"):
        w = named[key]
        T, start, actions = w["T"], w["start"], w["actions"]
        tau = ["ab", "ba"]
        cl, diag = C.operational_trace_classes(T, start, tau)
        assert len(cl) == 1 and sorted(cl[0]) == ["ab", "ba"]
        statuses = analyse_periodic_set(w, tau)
        fair[key] = {
            "trace_class": tau,
            "class_count": len(cl),
            "diamond_diagnostics": diag,
            "I_checked_sound": C.global_independence_sound(T, actions, [("a", "b")], start),
            "statuses": statuses,
            "differing": {k: len(set(s[k] for s in statuses.values())) > 1
                          for k in C.FAIRNESS_KEYS},
            "every_linearization": {k: all(s[k] for s in statuses.values())
                                    for k in C.FAIRNESS_KEYS},
            "some_linearization": {k: any(s[k] for s in statuses.values())
                                   for k in C.FAIRNESS_KEYS},
        }

    # W_D5_parallel: one state, both actions self-loop. Compare sites distinct
    # vs same site.
    w = named["W_D5_parallel"]
    T, start, actions, sites = w["T"], w["start"], w["actions"], w["sites"]
    st_distinct = C.periodic_fairness(T, start, "a", sites, actions)
    sites_same = {"a": "S1", "b": "S1"}
    st_same = C.periodic_fairness(T, start, "a", sites_same, actions)
    fair["W_D5_parallel"] = {
        "word": "a",
        "sites_distinct": sites,
        "status_sites_distinct": st_distinct,
        "sites_same": sites_same,
        "status_sites_same": st_same,
    }

    # W_T5: r^omega
    w = named["W_T5"]
    st = C.periodic_fairness(w["T"], w["start"], "rr", w["sites"], w["actions"])
    fair["W_T5"] = {"word": "rr", "status": st}

    # Site-fair stuttering schedules: W_T5 and W_D8.
    w = named["W_T5"]
    states, events = simulate_site_schedule(w["T"], w["start"], w["sites"],
                                            w["actions"], ["S1", "S2", "S2"], 4)
    # after init, pattern: S1 (stutter), S2 (r), S2 (r) -> events None,r,r,...
    fair["W_T5_site_fair_stutter"] = {
        "pattern": ["S1", "S2", "S2"],
        "states": [str(s) for s in states],
        "events": events,
        "avoided_goal": "2" not in states,
        "site_sequence_fair_by_construction": True,
    }
    w = named["W_D8"]
    states, events = simulate_site_schedule(w["T"], w["start"], w["sites"],
                                            w["actions"], ["S1", "S2"], 6)
    fair["W_D8_site_fair_stutter"] = {
        "pattern": ["S1", "S2"],
        "states": [str(s) for s in states],
        "events": events,
        "avoided_goal": "G" not in states,
        "site_sequence_fair_by_construction": True,
    }

    # ------------------------------------------------------------------
    # 2. Bounded exhaustive search: fairness non-invariance
    # ------------------------------------------------------------------
    search_fair = C.search_fairness_noninvariance(ns=(2, 3), Lmax=4)
    res["fairness_comparison_witnesses"] = fair
    res["fairness_search"] = search_fair

    # ------------------------------------------------------------------
    # 3. Exact laws: W_inhom, W_REV1, T1(k)
    # ------------------------------------------------------------------
    laws = {}

    # W_inhom complete histories
    w = named["W_inhom"]
    T, start, actions = w["T"], w["start"], w["actions"]
    H = C.legal_words(T, actions, complete=True, start=start)
    classes, diag = C.operational_trace_classes(T, start, H)
    law = C.law_summary(T, start, H, classes)
    G_b = ["ab", "ba"]
    G_hit = ["ba"]  # history visits state 01 (only ba does)
    ep_b = C.event_probs(law, G_b)
    ep_hit = C.event_probs(law, G_hit)
    trace_ab_ba = next(c for c in classes if "ab" in c)
    mass_trace = sum((law["pe_word"][x] for x in trace_ab_ba), Fraction(0))
    laws["W_inhom"] = {
        "H": H,
        "classes": classes,
        "trace_class_count": len(classes),
        "lambda_histogram": dict(Counter(len(c) for c in classes)),
        "diamond_diagnostics": diag,
        "pe_word": {x: str(law["pe_word"][x]) for x in H},
        "P_E_total": str(law["P_E_total"]),
        "event_b_fired": {
            "event_words": G_b,
            "probabilities": {k: (str(v) if isinstance(v, Fraction) else v)
                              for k, v in ep_b.items()},
            "c0_neff": {
                "P_E": C.c0_neff(law["pe_word"], G_b),
                "P_W": C.c0_neff(law["pw_word"], G_b),
                "P_T_uniform_lift": C.c0_neff(law["pt_uniform_word"], G_b),
                "P_T_class_atomic_lift": C.c0_neff(law["pt_atomic_word"], G_b),
            },
        },
        "within_trace_conditional_P_E": {
            "trace": trace_ab_ba,
            "trace_P_E_mass": str(mass_trace),
            "P_E_ab_given_trace": str(law["pe_word"]["ab"] / mass_trace),
            "P_E_ba_given_trace": str(law["pe_word"]["ba"] / mass_trace),
        },
        "mixed_ever_hit_state_01": {
            "event_words": G_hit,
            "probabilities": {k: (str(v) if isinstance(v, Fraction) else v)
                              for k, v in ep_hit.items()},
            "note": "state 01 is visited only by ba; endpoint is 11 for all H",
        },
    }

    # W_REV1: one-state, three commuting self-loops, fixed L=2
    w = named["W_REV1"]
    T, start, actions = w["T"], w["start"], w["actions"]
    H = C.legal_words(T, actions, L=2, start=start)
    classes, diag = C.operational_trace_classes(T, start, H)
    law = C.law_summary(T, start, H, classes)
    A_words = ["aa", "bb", "cc"]
    B_words = ["ab", "ba", "ac", "ca"]
    epA = C.event_probs(law, A_words)
    epB = C.event_probs(law, B_words)
    laws["W_REV1"] = {
        "H": H,
        "classes": classes,
        "trace_class_count": len(classes),
        "word_count": len(H),
        "lambda_histogram": dict(Counter(len(c) for c in classes)),
        "pe_word": {x: str(law["pe_word"][x]) for x in H},
        "P_E_total": str(law["P_E_total"]),
        "event_A": {
            "words": A_words,
            "classes": [["aa"], ["bb"], ["cc"]],
            "probabilities": {k: (str(v) if isinstance(v, Fraction) else v)
                              for k, v in epA.items()},
        },
        "event_B": {
            "words": B_words,
            "classes": [["ab", "ba"], ["ac", "ca"]],
            "probabilities": {k: (str(v) if isinstance(v, Fraction) else v)
                              for k, v in epB.items()},
        },
        "reversal": {
            "P_T_A_gt_P_T_B": Fraction(epA["P_T"]) > Fraction(epB["P_T"]),
            "P_E_A_lt_P_E_B": Fraction(epA["P_E"]) < Fraction(epB["P_E"]),
            "P_W_A_lt_P_W_B": Fraction(epA["P_W"]) < Fraction(epB["P_W"]),
        },
    }

    # T1(k) exact formulas k=2..6, plus direct enumeration check k=2,3,4.
    fact = [1]
    for i in range(1, 8):
        fact.append(fact[-1] * i)
    H_count = {1: 2}
    for k in range(2, 8):
        H_count[k] = k * H_count[k - 1] + 1
    t1 = {"formulas": "|H|=k! sum_{j=0}^k 1/j!, |T|=2^k, P_T(goal)=2^-k, "
                       "P_E(goal)=1/(k+1), P_W(goal)=k!/|H|; "
                       "N_eff=k! (P_W, P_E, uniform-lift P_T), N_eff=1 (class-atomic); "
                       "c0(P_E)=log2((k+1)!), c0(P_T uniform lift)=k+log2(k!), "
                       "c0(P_T atomic)=k, c0(P_W)=log2|H|"}
    t1["k"] = {}
    for k in range(2, 7):
        f = fact[k]
        h = H_count[k]
        rec = {
            "words": h,
            "traces": 2 ** k,
            "goal_words": f,
            "goal_traces": 1,
            "P_T_goal": str(Fraction(1, 2 ** k)),
            "P_E_goal": str(Fraction(1, k + 1)),
            "P_W_goal": str(Fraction(f, h)),
            "N_eff_P_W": str(Fraction(f)) if True else None,
            "N_eff_P_E": str(Fraction(f)),
            "N_eff_P_T_uniform_lift": str(Fraction(f)),
            "N_eff_P_T_class_atomic": "1",
            "c0_P_E_inverse_max_fraction": str(Fraction(fact[k + 1])),
            "c0_P_T_uniform_inverse_max_fraction": str(Fraction(2 ** k * f)),
            "c0_P_T_atomic_inverse_max_fraction": str(Fraction(2 ** k)),
            "c0_P_W_inverse_max_fraction": str(Fraction(h)),
        }
        # verify N_eff = p/max for P_E and uniform P_T analytically
        pE = Fraction(1, k + 1)
        maxE = Fraction(1, fact[k + 1])
        rec["N_eff_P_E_check"] = str(pE / maxE)
        pTu = Fraction(1, 2 ** k)
        maxTu = Fraction(1, 2 ** k * f)
        rec["N_eff_P_T_uniform_check"] = str(pTu / maxTu)
        t1["k"][str(k)] = rec
    # direct enumeration checks for k=2,3,4
    direct = {}
    for k in [2, 3, 4]:
        w = C.W_T1(k)
        Tk, sk, ak = w["T"], w["start"], w["actions"]
        Hk = C.legal_words(Tk, ak, complete=True, start=sk)
        clk, _ = C.operational_trace_classes(Tk, sk, Hk)
        lawk = C.law_summary(Tk, sk, Hk, clk)
        goal = [x for x in Hk if C.run_word(Tk, sk, x) == "1" * k]
        ep = C.event_probs(lawk, goal)
        direct[str(k)] = {
            "words": len(Hk),
            "traces": len(clk),
            "goal_words": len(goal),
            "P_E_goal": str(ep["P_E"]),
            "P_W_goal": str(ep["P_W"]),
            "P_T_goal": str(ep["P_T"]),
            "matches_formula": (
                len(Hk) == H_count[k] and len(clk) == 2 ** k
                and ep["P_E"] == Fraction(1, k + 1)
                and ep["P_W"] == Fraction(fact[k], H_count[k])
                and ep["P_T"] == Fraction(1, 2 ** k)
            ),
        }
    t1["direct_enumeration_check"] = direct
    laws["T1"] = t1

    res["laws"] = laws

    # ------------------------------------------------------------------
    # 4. One-state law-reversal bounded exhaustive search
    # ------------------------------------------------------------------
    res["reversal_search"] = C.search_one_state_reversal(Lmax=3)

    # ------------------------------------------------------------------
    # 5. Round-2 claim checks: D5, D8 absorption, E4 T1 table match
    # ------------------------------------------------------------------
    checks = {}

    # E4 D5
    w = named["W_D5_parallel"]
    T, start, actions = w["T"], w["start"], w["actions"]
    checks["E4_D5"] = {
        "word": "a",
        "gf_state": C.periodic_fairness(T, start, "a", w["sites"], actions)["gf_state"],
        "gf_action": C.periodic_fairness(T, start, "a", w["sites"], actions)["gf_action"],
        "esf": C.periodic_fairness(T, start, "a", w["sites"], actions)["esf"],
        "ewf": C.periodic_fairness(T, start, "a", w["sites"], actions)["ewf"],
        "ensite": C.periodic_fairness(T, start, "a", w["sites"], actions)["ensite"],
        "sitefair_fire": C.periodic_fairness(T, start, "a", w["sites"], actions)["sitefair"],
    }

    # E4 D8 exact absorption equations
    # p00 = (p10 + p00)/2, p10 = (1 + p00)/2 -> p00=p10=1
    p00 = Fraction(1)
    p10 = Fraction(1)
    lhs00 = Fraction(1, 2) * p10 + Fraction(1, 2) * p00
    lhs10 = Fraction(1, 2) * 1 + Fraction(1, 2) * p00
    checks["E4_D8_absorption"] = {
        "p00": str(p00), "p10": str(p10),
        "equation_00_holds": lhs00 == p00,
        "equation_10_holds": lhs10 == p10,
        "P_E_goal": "1",
        "alternating_run_prefix_probability": "2^(-n) -> 0",
        "alternating_run_per_step_KL_bits_approx": 1.0,
    }

    # E4 T1 table values: compare N_eff and c0 inverse-max fractions with
    # E4 note table entries for k=2..6.
    e4_expected = {
        "2": {"N_eff": "2", "c0_P_E_inv": "6", "c0_P_T_uniform_inv": "8"},
        "3": {"N_eff": "6", "c0_P_E_inv": "24", "c0_P_T_uniform_inv": "48"},
        "4": {"N_eff": "24", "c0_P_E_inv": "120", "c0_P_T_uniform_inv": "384"},
        "5": {"N_eff": "120", "c0_P_E_inv": "720", "c0_P_T_uniform_inv": "3840"},
        "6": {"N_eff": "720", "c0_P_E_inv": "5040", "c0_P_T_uniform_inv": "46080"},
    }
    t1_checks = {}
    for k, exp in e4_expected.items():
        rec = t1["k"][k]
        t1_checks[k] = {
            "N_eff_P_E_matches": rec["N_eff_P_E"] == exp["N_eff"],
            "N_eff_P_W_matches": rec["N_eff_P_W"] == exp["N_eff"],
            "N_eff_P_T_uniform_matches": rec["N_eff_P_T_uniform_lift"] == exp["N_eff"],
            "c0_P_E_inverse_max_matches": rec["c0_P_E_inverse_max_fraction"] == exp["c0_P_E_inv"],
            "c0_P_T_uniform_inverse_max_matches": rec["c0_P_T_uniform_inverse_max_fraction"] == exp["c0_P_T_uniform_inv"],
        }
    checks["E4_T1_table"] = t1_checks

    res["round2_claim_checks"] = checks

    # ------------------------------------------------------------------
    # 6. Search revision summary / meta
    # ------------------------------------------------------------------
    res["meta"] = {
        "round": 3,
        "subprogram": "E7",
        "title": "Trace-fairness exact finite counterexamples and Round-2 scheduler claim qualifications",
        "shell_definition": "periodic runs w^omega; fairness on event/site/transition granularity; "
                            "trace = finite operational trace class repeated periodically under a "
                            "verified globally sound independence relation",
        "searches": {
            "fairness_search": {
                "ns": [2, 3], "Lmax": 4,
                "note": "exhaustive over commuting total (a,b) and partial c; first witness per predicate",
            },
            "reversal_search": {
                "Lmax": 3,
                "note": "exhaustive over one-state worlds with self-loop/disabled actions from {a,b,c}",
            },
        },
        "elapsed_seconds_approx": round(time.time() - t0, 3),
    }

    DATA.mkdir(parents=True, exist_ok=True)
    out_path = DATA / "e7_results.json"
    with open(out_path, "w") as f:
        json.dump(jsonable(res), f, indent=2, sort_keys=True)
        f.write("\n")

    # manifest hashes
    def sha(path):
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()

    manifest_files = {
        "e7_core.py": sha(HERE / "e7_core.py"),
        "run_e7.py": sha(HERE / "run_e7.py"),
        "data/e7_results.json": sha(out_path),
    }
    for extra in ("verify_e7.py", "test_e7.py", "README.md"):
        p = HERE / extra
        if p.exists():
            manifest_files[extra] = sha(p)
    manifest = {
        "files": manifest_files,
        "commands": [
            "PYTHONDONTWRITEBYTECODE=1 python3 experiments/spontaneous_organization/round3/e_scheduler/trace_fair/run_e7.py",
            "PYTHONDONTWRITEBYTECODE=1 python3 experiments/spontaneous_organization/round3/e_scheduler/trace_fair/verify_e7.py",
            "cd experiments/spontaneous_organization/round3/e_scheduler/trace_fair && PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q -p no:cacheprovider test_e7.py",
        ],
    }
    with open(HERE / "E7_MANIFEST.json", "w") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")
    print("wrote", out_path)
    print("elapsed approx", res["meta"]["elapsed_seconds_approx"], "s")
    print("fairness search first keys:", sorted(search_fair["first_witness"].keys()))
    print("sitefair diffs:", search_fair["sitefair_differences"],
          "uncond_event diffs:", search_fair["uncond_event_differences"])
    print("reversal first L:", res["reversal_search"]["first"]["L"] if res["reversal_search"]["first"] else None)


if __name__ == "__main__":
    main()
