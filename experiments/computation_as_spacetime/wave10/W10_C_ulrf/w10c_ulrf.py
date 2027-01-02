#!/usr/bin/env python3
"""W10-C deterministic stdlib lab: Petri/VASS omega-language boundary and Buhci pump.

No external dependencies; deterministic JSON output (sorted keys, fixed separators).
This lab checks FINITE diagnostics only.  The symbolic claims (non-omega-CFL,
Dickson-pair pump for all accepted runs) are hand proofs in the note; nothing
about infinite branches, context-freeness, or descriptive complexity is
machine-checked here.
"""
import hashlib
import itertools
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = os.path.join(HERE, "tables")
RESULTS = os.path.join(HERE, "results.json")


def write_json(path, obj):
    data = json.dumps(obj, sort_keys=True, indent=2) + "\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(data)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- Petri net V1
# Places (q,A,B), initial (1,0,0).  W9-B Lemma 2.4 V_1 (3 places, 3 transitions).
V1 = {
    "name": "V1_petri_omega",
    "places": ["q", "A", "B"],
    "initial": [1, 0, 0],
    "accepting_control_places": ["q"],
    "transitions": [
        {"id": "a", "label": "a", "pre": [1, 0, 0], "post": [1, 1, 0]},
        {"id": "b", "label": "b", "pre": [1, 1, 0], "post": [1, 0, 1]},
        {"id": "c", "label": "c", "pre": [1, 0, 1], "post": [1, 0, 0]},
    ],
}


def v1_marking_after(word):
    """Replay word in V1; return (marking, ok).  ok False if any step disabled."""
    m = list(V1["initial"])
    for ch in word:
        t = next(t for t in V1["transitions"] if t["label"] == ch)
        if any(m[i] < t["pre"][i] for i in range(3)):
            return m, False
        m = [m[i] - t["pre"][i] + t["post"][i] for i in range(3)]
    return m, True


def v1_analytic_invariant(word):
    na, nb, nc = word.count("a"), word.count("b"), word.count("c")
    return [1, na - nb, nb - nc]


def enumerate_fireable(max_len):
    """BFS over fireable words up to max_len; returns counts and sample."""
    by_len = {0: 1}
    frontier = [""]
    all_words = [""]
    bad = 0
    for n in range(1, max_len + 1):
        nxt = []
        for w in frontier:
            for ch in ("a", "b", "c"):
                w2 = w + ch
                m, ok = v1_marking_after(w2)
                if ok:
                    nxt.append(w2)
                    all_words.append(w2)
                    if m != v1_analytic_invariant(w2):
                        bad += 1
        by_len[n] = len(nxt)
        frontier = nxt
    return by_len, all_words, bad


def check_ordered_fireable(bound=4):
    """Check Pref(L) cap a^*b^*c^* == {a^p b^q c^r : p>=q>=r}."""
    mismatches = []
    count = 0
    for p in range(bound + 1):
        for q in range(bound + 1):
            for r in range(bound + 1):
                word = "a" * p + "b" * q + "c" * r
                _, ok = v1_marking_after(word)
                expected = p >= q >= r
                count += 1
                if ok != expected:
                    mismatches.append([p, q, r, ok, expected])
    return count, mismatches


def check_prefix_extension(max_len=5, extra=20):
    """Every fireable word of length <= max_len extends to a fireable infinite run."""
    _, words, _ = enumerate_fireable(max_len)
    bad = []
    for w in words:
        ma = w.count("a")
        mb = w.count("b")
        mc = w.count("c")
        tail = "c" * (mb - mc) + "abc" * (extra // 3 + 2)
        _, ok = v1_marking_after(w + tail)
        if not ok:
            bad.append(w)
    return len(words), bad


def check_periodic_runs(periods):
    for period, reps in periods:
        word = period * reps
        m, ok = v1_marking_after(word)
        if not ok or m[0] != 1 or min(m) < 0:
            return False, period, m
    return True, None, None


def pumping_check(n=6):
    """Finite diagnostic of the pumping failure for C={a^p b^q c^r:p>=q>=r}."""
    w = "a" * n + "b" * n + "c" * n
    L = len(w)
    total = 0
    failures = 0
    for start in range(L):
        for end in range(start + 1, min(L, start + n) + 1):
            if end - start > n:
                continue
            sub = w[start:end]
            for p in range(start, end + 1):
                for q in range(p, end + 1):
                    v = w[start:p]
                    x = w[p:q]
                    y = w[q:end]
                    if len(v) + len(y) == 0:
                        continue
                    total += 1
                    survives = True
                    for i_pump in (0, 2):
                        wp = w[:start] + v * i_pump + x + y * i_pump + w[end:]
                        pa, pb, pc = wp.count("a"), wp.count("b"), wp.count("c")
                        if not (pa >= pb >= pc):
                            survives = False
                    if survives:
                        failures += 1
    return {"word": w, "decompositions_total": total,
            "decompositions_surviving_i0_and_i2": failures,
            "all_fail": failures == 0}


# ---------------------------------------------------------------- Buhci VASS
BUCHI = {
    "name": "Buchi_one_counter_pump",
    "states": ["s", "f"],
    "counters": ["A"],
    "initial_state": "s",
    "initial_counter": [0],
    "accepting_states": ["f"],
    "transitions": [
        {"id": "inc", "label": "a", "from": "s", "to": "s", "pre": [0], "post": [1]},
        {"id": "go", "label": "b", "from": "s", "to": "f", "pre": [0], "post": [0]},
        {"id": "loop", "label": "c", "from": "f", "to": "f", "pre": [0], "post": [1]},
    ],
}


def vass_run(word):
    q = BUCHI["initial_state"]
    c = list(BUCHI["initial_counter"])
    trace = [(q, tuple(c))]
    for ch in word:
        t = next(t for t in BUCHI["transitions"] if t["label"] == ch)
        if t["from"] != q:
            return None
        if any(c[i] < t["pre"][i] for i in range(len(c))):
            return None
        c = [c[i] - t["pre"][i] + t["post"][i] for i in range(len(c))]
        q = t["to"]
        trace.append((q, tuple(c)))
    return trace


def dickson_pump_buchi():
    """Find a Dickson pair at accepting state f, replay the block, check Buechi."""
    run_word = "a" * 5 + "b" + "c" * 6
    trace = vass_run(run_word)
    assert trace is not None
    pos = [i for i, (q, _) in enumerate(trace) if q == "f"]
    pair = None
    for ii in range(len(pos)):
        for jj in range(ii + 1, len(pos)):
            i, j = pos[ii], pos[jj]
            mi, mj = trace[i][1], trace[j][1]
            if all(mi[k] <= mj[k] for k in range(len(mi))):
                pair = (i, j, mi, mj)
                break
        if pair:
            break
    assert pair is not None
    i, j, mi, mj = pair
    block = run_word[i:j]
    assert block, "block must be nonempty"
    # replay block 10 times starting from trace[j] (marking mj)
    cur = list(mj)
    ok = True
    accepting_visits = 0
    for _ in range(10):
        q = "f"
        for ch in block:
            t = next(t for t in BUCHI["transitions"] if t["label"] == ch)
            if t["from"] != q or any(cur[k] < t["pre"][k] for k in range(len(cur))):
                ok = False
                break
            cur = [cur[k] - t["pre"][k] + t["post"][k] for k in range(len(cur))]
            q = t["to"]
        if not ok:
            break
        accepting_visits += 1
        if q != "f":
            ok = False
            break
    return {"run_word": run_word, "pair_positions": [i, j],
            "mi": list(mi), "mj": list(mj), "block": block,
            "replay_ok": ok, "accepting_visits": accepting_visits,
            "periodic_word": run_word[:j] + "(" + block + ")^omega"}


def main():
    os.makedirs(TABLES, exist_ok=True)
    h_v1 = write_json(os.path.join(TABLES, "V1_petri.json"), V1)
    h_b = write_json(os.path.join(TABLES, "Buchi_example.json"), BUCHI)

    by_len, words, invariant_bad = enumerate_fireable(8)
    ordered_count, mismatches = check_ordered_fireable(4)
    ext_count, ext_bad = check_prefix_extension(5, 20)
    per_ok, per_bad, per_m = check_periodic_runs(
        [("a", 20), ("ab", 20), ("abc", 24)])
    pump = pumping_check(6)
    buchi = dickson_pump_buchi()
    dickson_v1 = None
    # Dickson pair along (ab)^20 at control place q (the only place/state q is 1):
    trace = []
    m = list(V1["initial"])
    trace.append(tuple(m))
    for _ in range(20):
        for ch in "ab":
            t = next(t for t in V1["transitions"] if t["label"] == ch)
            m = [m[i] - t["pre"][i] + t["post"][i] for i in range(3)]
            trace.append(tuple(m))
    # positions before an 'a' (state q) with B counter k: pick first comparable pair
    pos = [i for i in range(0, len(trace), 2)]  # even indices (start / after b)
    dickson_v1 = None
    for ii in range(len(pos)):
        for jj in range(ii + 1, len(pos)):
            i, j = pos[ii], pos[jj]
            if all(trace[i][k] <= trace[j][k] for k in range(3)):
                dickson_v1 = {"i": i, "j": j,
                              "mi": list(trace[i]), "mj": list(trace[j])}
                break
        if dickson_v1:
            break
    assert dickson_v1 is not None
    # replay block 'a'*k + 'b'*k? block is transitions from step i+1..j = ('ab')^(j-i)/2
    block = ("ab" * ((dickson_v1["j"] - dickson_v1["i"]) // 2))
    cur = list(dickson_v1["mj"])
    replay_ok = True
    for _ in range(10):
        for ch in block:
            t = next(t for t in V1["transitions"] if t["label"] == ch)
            if any(cur[k] < t["pre"][k] for k in range(3)):
                replay_ok = False
                break
            cur = [cur[k] - t["pre"][k] + t["post"][k] for k in range(3)]
        if not replay_ok:
            break
    dickson_v1["block"] = block
    dickson_v1["replay_ok"] = replay_ok
    dickson_v1["marking_after_replays"] = cur

    all_pass = (
        invariant_bad == 0
        and len(mismatches) == 0
        and len(ext_bad) == 0
        and per_ok
        and pump["all_fail"]
        and buchi["replay_ok"]
        and buchi["accepting_visits"] == 10
        and dickson_v1["replay_ok"]
    )
    results = {
        "lab": "W10_C_ulrf",
        "all_checks_pass": all_pass,
        "v1_fireable_counts_by_length_0_to_8": [by_len[i] for i in range(9)],
        "v1_fireable_total_to_depth_8": len(words),
        "v1_invariant_mismatches": invariant_bad,
        "ordered_pref_check_count": ordered_count,
        "ordered_pref_mismatches": mismatches,
        "prefix_extension_words_checked": ext_count,
        "prefix_extension_bad": ext_bad,
        "periodic_runs_fireable": per_ok,
        "periodic_bad": per_bad,
        "pumping_diagnostic": pump,
        "buchi_pump": buchi,
        "v1_dickson_replay": dickson_v1,
        "table_hashes": {"V1_petri.json": h_v1, "Buchi_example.json": h_b},
        "non_claims": [
            "finite diagnostics only",
            "non-omega-CFL and infinite-run statements are symbolic proofs in the note",
            "no K, randomness, or infinite branch property is computed",
        ],
    }
    h_res = write_json(RESULTS, results)
    print("ALL_CHECKS_PASS:", all_pass)
    print("V1_counts:", results["v1_fireable_counts_by_length_0_to_8"])
    print("V1_invariant_mismatches:", invariant_bad)
    print("ordered_pref:", ordered_count, "mismatches:", len(mismatches))
    print("ext:", ext_count, "bad:", len(ext_bad))
    print("periodic_fireable:", per_ok)
    print("pumping:", pump)
    print("buchi:", buchi)
    print("v1_dickson:", dickson_v1)
    print("hashes:", h_v1, h_b, h_res)


if __name__ == "__main__":
    main()
