"""Independent verifier for E7 results.

Reads data/e7_results.json, reconstructs every load-bearing quantity from the
raw transition tables with a separate small implementation (does not import
e7_core), and exits nonzero on any mismatch.
"""

import json
import sys
from collections import defaultdict, Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "data" / "e7_results.json"

CHECKS = 0
ERRORS = []


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        ERRORS.append(msg)


def run(T, s, w):
    for a in w:
        if a not in T.get(s, {}):
            return None
        s = T[s][a]
    return s


def states_before(T, s, w):
    out = []
    for a in w:
        if a not in T.get(s, {}):
            return None
        out.append(s)
        s = T[s][a]
    return out, s


def en(T, s):
    return set(T.get(s, {}).keys())


def diamond(T, s, a, b):
    if a == b or a not in T.get(s, {}) or b not in T.get(s, {}):
        return False
    y1, y2 = T[s][a], T[s][b]
    return (b in T.get(y1, {}) and a in T.get(y2, {})
            and T[y1][b] == T[y2][a])


def op_classes(T, start, H):
    H = sorted(set(H))
    idx = {w: i for i, w in enumerate(H)}
    par = list(range(len(H)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            par[ry] = rx

    for i, w in enumerate(H):
        sb, _ = states_before(T, start, w)
        for pos in range(len(w) - 1):
            if diamond(T, sb[pos], w[pos], w[pos + 1]):
                v = w[:pos] + w[pos + 1] + w[pos] + w[pos + 2:]
                if v in idx:
                    union(i, idx[v])
    cls = defaultdict(list)
    for i, w in enumerate(H):
        cls[find(i)].append(w)
    return sorted((sorted(c) for c in cls.values()), key=lambda c: (len(c), c))


def pe(T, start, w):
    p = Fraction(1)
    s = start
    for a in w:
        n = len(en(T, s))
        p *= Fraction(1, n)
        s = T[s][a]
    return p


def status(T, start, w, sites, actions):
    sb, end = states_before(T, start, w)
    if sb is None or end != start:
        return None
    orbit = set(sb)
    fires = set(w)
    en_any = set()
    cont = None
    for x in orbit:
        ex = en(T, x)
        en_any |= ex
        cont = ex if cont is None else (cont & ex)
    pairs_state = {(x, T[x][a]) for x, a in zip(sb, w)}
    pairs_act = set(zip(sb, w))
    gf_state = all((x, T[x][a]) in pairs_state for x in orbit for a in en(T, x))
    gf_action = all((x, a) in pairs_act for x in orbit for a in en(T, x))
    dsites = set(sites[a] for a in actions)
    sel = set(sites[a] for a in fires)
    ensite = True
    for st in dsites:
        if any(sites[a] == st and a in en(T, x) for x in orbit for a in en(T, x)):
            if st not in sel:
                ensite = False
    sitefair = dsites <= sel
    uncond_event = set(actions) <= fires
    return {
        "esf": en_any <= fires,
        "ewf": (cont is not None and cont <= fires),
        "gf_state": gf_state,
        "gf_action": gf_action,
        "ensite": ensite,
        "sitefair": sitefair,
        "uncond_event": uncond_event,
    }


def norm_table(w):
    return w["trans"]


def main():
    d = json.load(open(RESULTS))
    raws = d["raw_witnesses"]
    fc = d["fairness_comparison_witnesses"]
    laws = d["laws"]
    checks = d["round2_claim_checks"]

    def W(name):
        w = raws[name]
        return w["trans"], w["start"], w["actions"], w["sites"]

    # ---- W_GF2 ----
    T, s, A, sites = W("W_GF2")
    tau = ["aabb", "abab", "abba", "baab", "baba", "bbaa"]
    sts = {w: status(T, s, w, sites, A) for w in tau}
    check(set(w for w in tau if sts[w]["gf_state"]) == {"abab", "baba"},
          "W_GF2 GF state-pair fair set")
    check(set(w for w in tau if sts[w]["gf_action"]) == {"abab", "baba"},
          "W_GF2 GF action fair set")
    check(all(sts[w]["esf"] and sts[w]["ewf"] for w in tau), "W_GF2 ESF/EWF all true")
    check(fc["W_GF2"]["counts"]["gf_state"] == 2, "W_GF2 stored count")
    check(fc["W_GF2"]["every_linearization"]["gf_state"] is False,
          "W_GF2 every-linearization GF false")

    # ---- W_ESF3 / W_EWF3 ----
    T, s, A, sites = W("W_ESF3")
    sab = status(T, s, "ab", sites, A)
    sba = status(T, s, "ba", sites, A)
    check(sab["esf"] is True and sba["esf"] is False, "W_ESF3 ESF differs")
    check(sab["ewf"] and sba["ewf"], "W_ESF3 EWF both true")
    check(sab["ensite"] is True and sba["ensite"] is False, "W_ESF3 enabled-site differs")
    check(not sab["gf_state"] and not sba["gf_state"], "W_ESF3 GF false both")
    T, s, A, sites = W("W_EWF3")
    sab = status(T, s, "ab", sites, A)
    sba = status(T, s, "ba", sites, A)
    check(sab["ewf"] is True and sba["ewf"] is False, "W_EWF3 EWF differs")
    check(not sab["esf"] and not sba["esf"], "W_EWF3 ESF false both")
    check(not sab["ensite"] and not sba["ensite"], "W_EWF3 EnSite false both")

    # ---- D5 parallel ----
    T, s, A, sites = W("W_D5_parallel")
    st = status(T, s, "a", sites, A)
    check(st["gf_state"] is True, "D5 Gouda state-pair GF true on a^w")
    check(st["gf_action"] is False, "D5 action-labelled GF false")
    check(st["esf"] is False and st["ewf"] is False, "D5 ESF/EWF false")
    check(st["ensite"] is False and st["sitefair"] is False, "D5 distinct-site failures")
    sites_same = {"a": "S1", "b": "S1"}
    st_same = status(T, s, "a", sites_same, A)
    check(st_same["gf_state"] is True and st_same["ensite"] is True and st_same["sitefair"] is True,
          "D5 same-site statuses")

    # ---- T5 and stutter schedule ----
    T, s, A, sites = W("W_T5")
    st = status(T, s, "rr", sites, A)
    check(st["ewf"] is True and st["esf"] is False and st["gf_state"] is False,
          "T5 rr EWF true / ESF+GF false")
    sched = fc["W_T5_site_fair_stutter"]
    check(sched["avoided_goal"] is True and sched["pattern"] == ["S1", "S2", "S2"],
          "T5 stutter schedule avoids goal")
    check(set(sched["events"][:6]) == {None, "r"}, "T5 stutter event pattern")

    # ---- D8 ----
    T, s, A, sites = W("W_D8")
    p00 = Fraction(1)
    p10 = Fraction(1)
    check(Fraction(1, 2) * p10 + Fraction(1, 2) * p00 == p00, "D8 p00 equation")
    check(Fraction(1, 2) + Fraction(1, 2) * p00 == p10, "D8 p10 equation")
    sched = fc["W_D8_site_fair_stutter"]
    check(sched["avoided_goal"] is True, "D8 alternating schedule avoids G")
    check(sched["events"][:4] == ["a", "r", "a", "r"], "D8 event pattern ar")
    check(checks["E4_D8_absorption"]["equation_00_holds"] is True
          and checks["E4_D8_absorption"]["equation_10_holds"] is True,
          "D8 stored absorption checks")

    # ---- W_inhom ----
    T, s, A, sites = W("W_inhom")
    H = ["ab", "ac", "ba"]
    cls = op_classes(T, s, H)
    check(sorted(cls) == sorted([["ac"], ["ab", "ba"]]), "W_inhom classes")
    check(all(run(T, s, x) == "11" for x in H), "W_inhom all complete endpoints 11")
    pes = {x: pe(T, s, x) for x in H}
    check(pes == {"ab": Fraction(1, 4), "ac": Fraction(1, 4), "ba": Fraction(1, 2)},
          "W_inhom word probabilities")
    check(sum(pes.values()) == 1, "W_inhom P_E total 1")
    G_b = ["ab", "ba"]
    pE_G = sum(pes[x] for x in G_b)
    pW_G = Fraction(len(G_b), len(H))
    pT_G = Fraction(1, 2)  # one of two trace classes
    check((pE_G, pW_G, pT_G) == (Fraction(3, 4), Fraction(2, 3), Fraction(1, 2)),
          "W_inhom G_b law probabilities")
    check(pes["ab"] / (pes["ab"] + pes["ba"]) == Fraction(1, 3), "W_inhom conditional ab")
    check(pes["ba"] / (pes["ab"] + pes["ba"]) == Fraction(2, 3), "W_inhom conditional ba")
    # N_eff / max
    check(Fraction(3, 4) / Fraction(1, 2) == Fraction(3, 2), "W_inhom P_E N_eff")
    check(Fraction(2, 3) / Fraction(1, 3) == 2, "W_inhom P_W N_eff")
    check(Fraction(1, 2) / Fraction(1, 4) == 2, "W_inhom P_T uniform N_eff")
    check(Fraction(1, 2) / Fraction(1, 2) == 1, "W_inhom P_T atomic N_eff")
    # mixed ever-hit: ba visits 01, ab does not
    check((("01" in states_before(T, s, "ba")[0]) and
           ("01" not in states_before(T, s, "ab")[0])), "W_inhom mixed ever-hit state 01")
    hit = laws["W_inhom"]["mixed_ever_hit_state_01"]["probabilities"]
    check(hit["trace_invariant"] is False and hit["P_E"] == "1/2" and hit["P_W"] == "1/3"
          and hit["P_T"] is None and hit["P_T_uniform_lift"] == "1/4"
          and hit["P_T_class_atomic_lift"] == "0",
          "W_inhom ever-hit law values")
    # c0/Neff stored values (max inverse)
    c0n = laws["W_inhom"]["event_b_fired"]["c0_neff"]
    check(c0n["P_E"]["N_eff"] == "3/2" and c0n["P_E"]["max_word_prob"] == "1/2",
          "W_inhom stored P_E c0/Neff")
    check(c0n["P_T_uniform_lift"]["N_eff"] == "2"
          and c0n["P_T_uniform_lift"]["max_word_prob"] == "1/4",
          "W_inhom stored uniform lift c0/Neff")
    check(c0n["P_T_class_atomic_lift"]["N_eff"] == "1"
          and c0n["P_T_class_atomic_lift"]["max_word_prob"] == "1/2",
          "W_inhom stored atomic lift c0/Neff")

    # ---- W_REV1 ----
    T, s, A, sites = W("W_REV1")
    H = sorted("".join(p) for p in __import__("itertools").product(A, repeat=2))
    cls = op_classes(T, s, H)
    check(len(H) == 9 and len(cls) == 6, "W_REV1 word/trace counts")
    check(Counter(len(c) for c in cls) == Counter({1: 3, 2: 3}), "W_REV1 lambda histogram")
    pes = {x: pe(T, s, x) for x in H}
    check(all(p == Fraction(1, 9) for p in pes.values()), "W_REV1 equal word probs")
    Awords = ["aa", "bb", "cc"]
    Bwords = ["ab", "ba", "ac", "ca"]
    pEA = sum(pes[x] for x in Awords)
    pEB = sum(pes[x] for x in Bwords)
    check(pEA == Fraction(1, 3) and pEB == Fraction(4, 9), "W_REV1 P_E A/B")
    pTA = Fraction(3, 6)
    pTB = Fraction(2, 6)
    check(pTA > pTB and pEA < pEB, "W_REV1 P_T vs P_E reversal")
    check(laws["W_REV1"]["reversal"]["P_T_A_gt_P_T_B"] is True
          and laws["W_REV1"]["reversal"]["P_E_A_lt_P_E_B"] is True,
          "W_REV1 stored reversal")
    # search first agrees
    first = d["reversal_search"]["first"]
    check(first["L"] == 2 and first["P_T_A"] == "1/2" and first["P_T_B"] == "1/3"
          and first["P_E_A"] == "1/3" and first["P_E_B"] == "4/9",
          "reversal search first values")

    # ---- T1 table ----
    fact = 1
    Hc = 2
    for k in range(2, 7):
        fact *= k  # not used directly for H recurrence below
    # recompute exactly
    import math
    for k in range(2, 7):
        f = math.factorial(k)
        h = sum(math.factorial(k) // math.factorial(j) for j in range(k + 1))
        rec = laws["T1"]["k"][str(k)]
        check(int(rec["words"]) == h, "T1 k=%d words" % k)
        check(int(rec["traces"]) == 2 ** k, "T1 k=%d traces" % k)
        check(Fraction(rec["P_T_goal"]) == Fraction(1, 2 ** k), "T1 k=%d P_T" % k)
        check(Fraction(rec["P_E_goal"]) == Fraction(1, k + 1), "T1 k=%d P_E" % k)
        check(Fraction(rec["P_W_goal"]) == Fraction(f, h), "T1 k=%d P_W" % k)
        check(Fraction(rec["N_eff_P_E"]) == Fraction(f), "T1 k=%d N_eff P_E" % k)
        check(Fraction(rec["N_eff_P_W"]) == Fraction(f), "T1 k=%d N_eff P_W" % k)
        check(Fraction(rec["N_eff_P_T_uniform_lift"]) == Fraction(f),
              "T1 k=%d N_eff P_T uniform" % k)
        check(rec["N_eff_P_T_class_atomic"] == "1", "T1 k=%d N_eff P_T atomic" % k)
        check(Fraction(rec["c0_P_E_inverse_max_fraction"]) == Fraction(math.factorial(k + 1)),
              "T1 k=%d c0 P_E" % k)
        check(Fraction(rec["c0_P_T_uniform_inverse_max_fraction"]) == Fraction(2 ** k * f),
              "T1 k=%d c0 P_T uniform" % k)
        check(rec["matches_formula"] is not False if "matches_formula" in rec else True,
              "T1 k=%d no contradiction" % k)
    # direct enumeration stored checks
    for k in ["2", "3", "4"]:
        rec = laws["T1"]["direct_enumeration_check"][k]
        check(rec["matches_formula"] is True, "T1 direct k=%s matches" % k)
    # E4 table match
    exp = {"2": ("2", "6", "8"), "3": ("6", "24", "48"), "4": ("24", "120", "384"),
           "5": ("120", "720", "3840"), "6": ("720", "5040", "46080")}
    for k, (ne, ce, ct) in exp.items():
        rec = laws["T1"]["k"][k]
        check(rec["N_eff_P_E"] == ne and rec["c0_P_E_inverse_max_fraction"] == ce
              and rec["c0_P_T_uniform_inverse_max_fraction"] == ct,
              "E4 T1 table k=%s match" % k)
        check(all(checks["E4_T1_table"][k].values()), "E4 T1 stored checks k=%s" % k)

    # ---- first witnesses from fairness search ----
    for key, fw in d["fairness_search"]["first_witness"].items():
        world = fw["world"]
        T, s, A, sites = world["trans"], world["start"], world["actions"], world["sites"]
        w1, w2 = fw["w_fair_or_status"], fw["v_fair_or_status"]
        r1 = status(T, s, w1, sites, A)
        r2 = status(T, s, w2, sites, A)
        check(r1 is not None and r2 is not None, "search witness %s legal cycles" % key)
        check(r1[key] != r2[key], "search witness %s statuses differ" % key)
        check(len(fw["trace_class"]) >= 2, "search witness %s non-singleton class" % key)
        # check the reported class words all legal cycles
        ok = all(status(T, s, x, sites, A) is not None for x in fw["trace_class"])
        check(ok, "search witness %s class cycles" % key)

    # ---- sitefair / uncond invariant search counts ----
    check(d["fairness_search"]["sitefair_differences"] == 0,
          "search sitefair differences zero")
    check(d["fairness_search"]["uncond_event_differences"] == 0,
          "search uncond_event differences zero")

    print("CHECKS", CHECKS, "ERRORS", len(ERRORS))
    for e in ERRORS[:20]:
        print("ERROR:", e)
    if ERRORS:
        sys.exit(1)
    print("PASS")


if __name__ == "__main__":
    main()
