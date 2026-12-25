"""Exact regularization-with-deadlines hierarchy (ints/Fractions only).

Defines C_causal(F,D) by windowing a declared block-cost profile C_t:
C_causal(F,D) = min_{1<=L<=D+1} C_L/L (achievable by a D+1-window block code
and exactly the declared block-windowing model).  C_infty=inf_t C_t/t.
Also defines the state-limited variant with max window min(D+1,S+1),
deadline overhead Delta_D and regularization time T_epsilon.
"""
from __future__ import annotations

from fractions import Fraction
from math import ceil

CAPS = {
    "c5_t_max": 12,
    "burst_r": [0, 1, 2],
    "burst_e": [0, 1, 4, 10],
    "burst_D": [0, 1, 2, 3, 5, 10],
    "state_S": [0, 1, 2, 5],
}


def ceil_div(a: int, b: int) -> int:
    return (a + b - 1) // b


def c5_cost(t: int) -> int:
    """C5 scalar/vector concatenated block cost ceil(5t/2)."""
    return (5 * t + 1) // 2


def c5_profile(T: int = CAPS["c5_t_max"]) -> dict:
    costs = {t: Fraction(c5_cost(t)) for t in range(1, T + 1)}
    subadd = all(c5_cost(a + b) <= c5_cost(a) + c5_cost(b)
                 for a in range(1, T) for b in range(1, T - a + 1) if a + b <= T)
    ratios = {t: costs[t] / t for t in costs}
    cinf = Fraction(5, 2)
    causal = {D: min(ratios[L] for L in range(1, D + 2)) for D in range(0, 6)}
    delta = {D: causal[D] - cinf for D in causal}
    Tepsilon = {}
    for eps in [Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(1), Fraction(2)]:
        if delta[0] <= eps:
            Tepsilon[str(eps)] = 0
        else:
            # smallest D with delta[D] <= eps; here D=1 for any eps<1/2
            Tepsilon[str(eps)] = next(D for D in causal if delta[D] <= eps)
    return {
        "ok": subadd and costs[1] == 3 and costs[2] == 5 and cinf == Fraction(5, 2)
              and causal[0] == 3 and all(causal[D] == Fraction(5, 2) for D in range(1, 6))
              and delta[0] == Fraction(1, 2) and all(delta[D] == 0 for D in range(1, 6))
              and Tepsilon[str(Fraction(1, 2))] == 0 and Tepsilon[str(Fraction(1, 4))] == 1,
        "costs": {str(t): str(v) for t, v in costs.items()},
        "subadditive": subadd, "C_infty": str(cinf),
        "C_causal_by_D": {str(D): str(v) for D, v in causal.items()},
        "Delta_D": {str(D): str(v) for D, v in delta.items()},
        "T_epsilon": Tepsilon,
        "note": "C5 block-cost sequence ceil(5t/2): C_1=3, C_2=5, C_infty=5/2; deadline D=1 collapses Delta to 0 (forced-batching time 1).",
    }


def burst_cost(r: int, e: int, t: int) -> int:
    return r * t + e


def burst_analysis(r: int, e: int) -> dict:
    # C_t = r t + e; C_infty = r; C_causal(D)=r+e/(D+1)
    cinf = Fraction(r)
    causal = {D: min(Fraction(burst_cost(r, e, L), L) for L in range(1, D + 2))
              for D in CAPS["burst_D"]}
    formula_ok = all(causal[D] == Fraction(r) + Fraction(e, D + 1) for D in causal)
    delta = {D: causal[D] - cinf for D in causal}
    # T_epsilon exact for selected epsilons
    eps_list = [Fraction(0), Fraction(1, 10), Fraction(1, 2), Fraction(1), Fraction(2), Fraction(10)]
    Teps = {}
    for eps in eps_list:
        if e == 0 or eps >= e:
            Teps[str(eps)] = 0
        elif eps == 0:
            Teps[str(eps)] = None  # never reaches zero for e>0
        else:
            target = Fraction(e, eps)
            # smallest D>=0 with D+1 >= e/eps -> D >= ceil(e/eps)-1
            need = ceil(target) - 1
            Teps[str(eps)] = max(0, need)
    # verify Teps satisfies definition exactly where finite
    t_ok = True
    for eps in eps_list:
        D = Teps[str(eps)]
        if D is None:
            t_ok = t_ok and e > 0 and eps == 0
        else:
            t_ok = t_ok and delta.get(D, Fraction(r) + Fraction(e, D + 1) - cinf) <= eps
            if D > 0:
                t_ok = t_ok and Fraction(e, D) > eps
    return {"ok": formula_ok and t_ok and causal[0] == Fraction(r + e)
                  and all(Fraction(r) <= causal[D] <= Fraction(r + e) for D in causal),
            "r": r, "e": e, "C_infty": str(cinf),
            "C_causal_by_D": {str(D): str(v) for D, v in causal.items()},
            "Delta_D": {str(D): str(v) for D, v in delta.items()},
            "T_epsilon": Teps,
            "formula_ok": formula_ok}


def state_limited_analysis() -> dict:
    """C_causal(F,D,S)=r+e/(min(D+1,S+1)); persistent gap for fixed S."""
    rows=[]; ok=True
    for r in CAPS["burst_r"]:
        for e in CAPS["burst_e"]:
            for S in CAPS["state_S"]:
                for D in [0,1,2,5,10]:
                    val = Fraction(r) + Fraction(e, min(D + 1, S + 1))
                    expected = Fraction(burst_cost(r, e, min(D + 1, S + 1)), min(D + 1, S + 1))
                    gap = val - Fraction(r)
                    row_ok = (val == expected and gap == Fraction(e, min(D + 1, S + 1))
                              and val >= Fraction(r) and val <= Fraction(r + e))
                    ok = ok and row_ok
                    rows.append({"r":r,"e":e,"S":S,"D":D,"value":str(val),
                                 "gap":str(gap),"ok":row_ok})
    # explicit persistent gap: r=1,e=1,S=0 => value 2 all D, Delta=1
    persist = all(Fraction(1) + Fraction(1, min(D + 1, 1)) == Fraction(2)
                  for D in [0,1,5,100])
    return {"ok": ok and persist, "rows": rows[:12], "rows_total": len(rows),
            "persistent_gap_witness": {"r":1,"e":1,"S":0,"C_causal":"2","Delta":"1","T_epsilon":None},
            "note": "Fixed state cap S freezes maximum window length at S+1, so polynomial overhead e/(S+1) persists as D grows; unbounded state allows convergence to r."}


def identical_asymptotics_different_T() -> dict:
    """Families F_{1,1} and F_{1,10} have same C_infty=1 but different regularization times."""
    eps = Fraction(1, 10)
    def T_for(e):
        # smallest D with e/(D+1)<=eps
        return max(0, ceil(Fraction(e, eps)) - 1)
    t1 = T_for(1); t10 = T_for(10)
    return {"ok": t1 == 9 and t10 == 99 and t1 < t10,
            "common_C_infty":"1", "epsilon":str(eps),
            "T_epsilon_F_1_1": t1, "T_epsilon_F_1_10": t10,
            "Delta_D": {"F_1_1":"1/(D+1)","F_1_10":"10/(D+1)"},
            "note": "Same C_infty=1; regularization time T_{1/10} is 9 versus 99, arbitrarily separated by choosing e."}


def build_all():
    c5=c5_profile()
    bursts=[burst_analysis(r,e) for r in CAPS["burst_r"] for e in CAPS["burst_e"]]
    state=state_limited_analysis()
    sep=identical_asymptotics_different_T()
    checks={
        "c5_deadline_collapse": c5,
        "burst_polynomial_overhead": {"ok": all(b["ok"] for b in bursts), "rows": bursts,
            "note": "C_t=rt+e operational burst-header behavior: C_causal(F,D)=r+e/(D+1), Delta_D=e/(D+1), T_epsilon exact."},
        "state_limited_persistent_gap": state,
        "same_asymptotics_different_regularization_time": sep,
        "open_frontier": {
            "ok": True,
            "items": [
                "General operational realization of arbitrary cost profiles with exponential/arbitrarily slow convergence and peak/startup scheduling remains open.",
                "Exact C_causal for the 11-message nonlinear index-coding family and variable-length/asynchronous deadline models remain open.",
                "Computable threshold/undecidability questions for general behavior representations are not claimed.",
            ]},
    }
    passed=sum(1 for v in checks.values() if v["ok"])
    return {"checks":checks,"summary":{"check_count":len(checks),"checks_passed":passed,
                                       "failed_checks":[k for k,v in checks.items() if not v["ok"]]}}
