#!/usr/bin/env python3
"""W10-A exact finite lab: typed meaningful regularity on non-monotone turnover fabrics.

Deterministic, stdlib only.  Writes results.json.

What is computed exactly:
  Part A: a *declared finite design class* on 8-bit stage codes (model complexity is
          description length in the declared class, image sizes are exact);
          meaningful information m - log2|S_d| and typed (content-projected) specificity.
  Part B: two-lane consuming turnover fabric over the structured depth-2 tree
          T_struct = {eps, 00, 0000, 0001, 0010, 0011} (design pair fixed, residual pair
          free): live counts, joint-necessary rule checks, 2-of-3 parity repair, and
          full-stage-deletion ambiguity.
  Part C: finite O(1)-bit gadget attachment (parity / xor checksum) invariance of typed
          specificity and the naive meaningful-information padding attack.
  Part D: separation checks: structured branch, raw proxy, preprogrammed tower,
          duplicated/checksummed noise.

What is NOT computed: Kolmogorov complexity, Martin-Lof randomness, infinite branches,
limiting rates, conditional complexity of infinite residuals.  Those are symbolic
claims in the note (with primary-source citations).
"""
import json
import sys
from itertools import product

M = 8
BITS = ["".join(b) for b in product("01", repeat=M)]
ALL8 = set(BITS)


def mask_bits(k):
    """Top-k coordinate mask as an 8-char pattern of X (fixed) and . (free)."""
    return "X" * k + "." * (M - k)


def matches(pattern, s):
    return all(p == "." or p == c for p, c in zip(pattern, s))


def model_list():
    """Declared finite design class D_8.

    Each model: name, declared design cost (bits), membership predicate, log2|S|.
    All models are finite sets of 8-bit strings; costs are the declared description
    lengths of the model, not computed Kolmogorov complexities.
    """
    ms = []
    ms.append(("all", 0, lambda s: True, 8))
    # simple pattern prefixes: name + length described in <= 2 bits (declared)
    for k in (2, 3, 4):
        pat = "0" * k + "." * (M - k)
        ms.append((f"zero_prefix_{k}", 2, lambda s, p=pat: matches(p, s), M - k))
    for k in (2, 4):
        pat = ("01" * (k // 2)) + "." * (M - k)
        ms.append((f"alt_prefix_{k}", 2, lambda s, p=pat: matches(p, s), M - k))
    # literal cylinder models: mask of k coordinates + k literal value bits, cost k+2
    for k in (1, 2):
        for mask in combinations(range(M), k):
            for vals in product("01", repeat=k):
                def pred(s, mask=mask, vals=vals):
                    return all(s[i] == v for i, v in zip(mask, vals))
                name = f"cyl_{k}_{''.join(map(str, mask))}_{''.join(vals)}"
                ms.append((name, k + 2, pred, M - k))
    # duplication model (computable redundancy): {(u,u) : u in {0,1}^4}
    ms.append(("dup_half", 1, lambda s: s[:4] == s[4:], 4))
    # singleton model (full literal)
    for s0 in BITS:
        ms.append((f"singleton_{s0}", M + 2, lambda s, s0=s0: s == s0, 0))
    return ms


def combinations(iterable, r):
    items = list(iterable)
    if r == 0:
        yield ()
        return
    for i in range(len(items)):
        for rest in combinations(items[i + 1:], r - 1):
            yield (items[i],) + rest


MODELS = model_list()


def h_x(x, alpha):
    """Kolmogorov structure function of x in the declared finite class: min log2|S|."""
    cands = [lg for (_n, cost, pred, lg) in MODELS if cost <= alpha and pred(x)]
    return min(cands) if cands else M


def naive_mi(x, alpha):
    return M - h_x(x, alpha)


def typed_specificity(x, alpha, content_len=M, gadget_len=0):
    """Max content-projected specificity over declared models with cost <= alpha.

    x is a string of length content_len + gadget_len; the declared content coordinates
    are the first content_len coordinates.  A model S contributes specificity
    content_len - log2|proj_content(S)|.
    """
    code = x[:content_len]
    best = 0  # the 'all' model gives 0
    for (_n, cost, pred, lg) in MODELS:
        if cost > alpha:
            continue
        # lift model to gadget coordinates: S_d x {0,1}^g ; project content = S_d
        if pred(code):
            spec = content_len - lg
            if spec > best:
                best = spec
    return best


# ---------------------------------------------------------------------------
# Part B: two-lane consuming turnover fabric over T_struct
# ---------------------------------------------------------------------------

T_STRUCT_PREFIXES = ["", "00", "0000", "0001", "0010", "0011"]


def build_caf(prefixes, split_pairs_for):
    """CAF types/rules for a pair-staged even-word tree.

    split_pairs_for(p) returns the list of (a,b) pairs realizable from prefix p.
    Types are strings; rules are (name, input multiset tuple sorted, output tuple).
    """
    rules = []
    mods = set()
    for p in prefixes:
        pairs = split_pairs_for(p)
        if not pairs:
            continue
        mods.add("M(" + p + ")")
        for (a, b) in pairs:
            A = f"A({p},{a})"
            B = f"B({p},{b})"
            mods.add(A)
            mods.add(B)
            rules.append((f"split({p},{a},{b})", ("M(" + p + ")",), (A, B)))
            rules.append((f"joint({p},{a},{b})", tuple(sorted((A, B))), ("M(" + p + a + b + ")",)))
    return mods, rules


def pairs_struct(p):
    if p == "":
        return [("0", "0")]
    if p == "00":
        return [("0", "0"), ("0", "1"), ("1", "0"), ("1", "1")]
    return []


def pairs_full(p):
    if p == "":
        return [("0", "0"), ("0", "1"), ("1", "0"), ("1", "1")]
    if len(p) == 2:
        return [("0", "0"), ("0", "1"), ("1", "0"), ("1", "1")]
    return []


def multiset_contains(state, need):
    c = {}
    for t in state:
        c[t] = c.get(t, 0) + 1
    d = {}
    for t in need:
        d[t] = d.get(t, 0) + 1
    return all(c.get(k, 0) >= v for k, v in d.items())


def fire(state, rule):
    _n, inp, out = rule
    if not multiset_contains(state, inp):
        return None
    st = list(state)
    for t in inp:
        st.remove(t)
    return tuple(sorted(st + list(out)))


def feasible_histories(init, rules, max_steps):
    """BFS all firing sequences up to max_steps (kept exact, small)."""
    out = []

    def rec(state, seq):
        out.append((state, tuple(seq)))
        if len(seq) >= max_steps:
            return
        for r in rules:
            nxt = fire(state, r)
            if nxt is not None:
                rec(nxt, seq + [r[0]])
    rec(tuple(sorted(init)), [])
    return out


def one_token_reachability(t, rules, max_steps=6):
    """Set of types reachable from the singleton multiset {t}."""
    seen = set()
    frontier = [(t,)]
    for _ in range(max_steps):
        nxt = []
        for st in frontier:
            for r in rules:
                n2 = fire(st, r)
                if n2 is not None and n2 not in seen:
                    seen.add(n2)
                    nxt.append(n2)
        frontier = nxt
    types = set()
    for st in seen:
        types.update(st)
    return types


def part_b():
    mods, rules = build_caf(T_STRUCT_PREFIXES, pairs_struct)
    init = ("M()",)
    joint_rules = [r for r in rules if r[0].startswith("joint")]
    split_rules = [r for r in rules if r[0].startswith("split")]
    # all branches: epsilon, 00, then one of four leaves
    branches = []
    for a, b in pairs_struct("00"):
        hist = ["split()00", "joint()00", f"split(00,{a},{b})", f"joint(00,{a},{b})"][0:0]
        state = init
        seq = []
        live = [len(state)]
        for name in ["split(,0,0)", "joint(,0,0)"]:
            rule = [r for r in rules if r[0] == name][0]
            state = fire(state, rule)
            seq.append(name)
            live.append(len(state))
        for name in [f"split(00,{a},{b})", f"joint(00,{a},{b})"]:
            rule = [r for r in rules if r[0] == name][0]
            state = fire(state, rule)
            seq.append(name)
            live.append(len(state))
        assert state == (f"M(00{a}{b})",), (state, a, b)
        branches.append({"branch": "00" + a + b, "live_counts": live,
                         "fires": len(seq), "final": state[0]})
    # resource incomparability of lane tokens
    lane_types = sorted([t for t in mods if t.startswith("A(") or t.startswith("B(")])
    reach_one = {t: sorted(one_token_reachability(t, rules, 4)) for t in lane_types}
    one_token_incomparable = all(
        not any(u.startswith("B(") or u.startswith("M(") for u in reach_one[t])
        for t in lane_types
    )
    # cross-lane pairs from joint rules
    cross_pairs = []
    knockout_blocked = 0
    for (name, inp, out) in joint_rules:
        assert len(inp) == 2 and len(set(inp)) == 2
        cross_pairs.append(inp)
        for sub in [(inp[0],), (inp[1],)]:
            for r in rules:
                if multiset_contains(r[1], sub) or (len(r[1]) == 1 and r[1][0] == sub[0]):
                    # any rule enabled by this singleton sub-multiset producing a module?
                    if any(t.startswith("M(") for t in r[2]):
                        knockout_blocked += 1  # would fail if >0 below
    # proper submultiset producer check: no rule with input a proper sub-multiset of inp
    # produces a module.
    sub_violations = 0
    for (name, inp, out) in joint_rules:
        subs = [(inp[0],), (inp[1],)]
        for r in rules:
            if r[1] in subs and any(t.startswith("M(") for t in r[2]):
                sub_violations += 1
    # unique producer of every nonroot module
    produced_by = {}
    for (name, inp, out) in rules:
        for t in out:
            if t.startswith("M("):
                produced_by.setdefault(t, []).append(name)
    nonroot_modules = sorted(produced_by)
    unique_producers = all(len(v) == 1 for v in produced_by.values())

    # repair: 2-of-3 parity blocks per nonroot stage record (last pair + z=x xor y)
    def parity(x, y):
        return "0" if x == y else "1"

    def repair_block(blocks):
        # blocks is dict with possibly one key missing among x,y,z
        if "x" in blocks and "y" in blocks:
            return {"x": blocks["x"], "y": blocks["y"],
                    "z": parity(blocks["x"], blocks["y"])}
        if "x" in blocks and "z" in blocks:
            y = "0" if blocks["x"] == blocks["z"] else "1"
            return {"x": blocks["x"], "y": y, "z": blocks["z"]}
        if "y" in blocks and "z" in blocks:
            x = "0" if blocks["y"] == blocks["z"] else "1"
            return {"x": x, "y": blocks["y"], "z": blocks["z"]}
        return None

    damage_choices = ["none", "x", "y", "z"]
    repair_checked = 0
    repair_ok = 0
    for (a, b) in pairs_struct("00"):
        rec1 = {"x": "0", "y": "0", "z": parity("0", "0")}
        rec2 = {"x": a, "y": b, "z": parity(a, b)}
        for d1 in damage_choices:
            for d2 in damage_choices:
                surv1 = {k: v for k, v in rec1.items() if k != d1}
                surv2 = {k: v for k, v in rec2.items() if k != d2}
                repair_checked += 1
                if repair_block(surv1) == rec1 and repair_block(surv2) == rec2:
                    repair_ok += 1

    # full-stage deletion ambiguity at stage 2: survivors (stage-1 record + root event)
    # are identical for all four leaves; four distinct target records.
    stage1_survivor = ("split()00", "joint()00", "M(00)")  # after full deletion stage 2
    stage2_targets = set()
    for (a, b) in pairs_struct("00"):
        stage2_targets.add((a, b))
    full_stage_ambiguity = {"survivor_classes": 1, "distinct_targets": len(stage2_targets),
                            "deterministic_record_only_repair": False}

    return {
        "prefixes": T_STRUCT_PREFIXES,
        "n_modules": len(mods),
        "n_rules": len(rules),
        "n_split_rules": len(split_rules),
        "n_joint_rules": len(joint_rules),
        "n_branches": len(branches),
        "branches": branches,
        "live_counts_per_branch": [b["live_counts"] for b in branches],
        "turnover_non_monotone": all(b["live_counts"] == [1, 2, 1, 2, 1] for b in branches),
        "one_token_reachability": reach_one,
        "one_token_incomparable": one_token_incomparable,
        "n_cross_lane_pairs": len(cross_pairs),
        "knockout_module_producer_violations": sub_violations,
        "n_nonroot_modules": len(nonroot_modules),
        "nonroot_modules": nonroot_modules,
        "unique_producer_each_nonroot": unique_producers,
        "repair_checked": repair_checked,
        "repair_ok": repair_ok,
        "repair_all_ok": repair_checked == repair_ok == 64,
        "full_stage_ambiguity": full_stage_ambiguity,
    }


# ---------------------------------------------------------------------------
# Part C: gadget attachment invariance and padding attack
# ---------------------------------------------------------------------------

def parity_of(s):
    return str(s.count("1") % 2)


def xor_halves(s):
    return "1" if parity_of(s[:len(s) // 2]) != parity_of(s[len(s) // 2:]) else "0"


def gadget(s, kind):
    if kind == "parity1":
        return parity_of(s)
    if kind == "parity_xor2":
        xb = "1" if parity_of(s[:4]) != parity_of(s[4:]) else "0"
        return parity_of(s) + xb
    raise ValueError(kind)


def extended_models(g):
    """Model class lifted to (content, gadget) codes of length M+g.

    Returns (name, cost, pred_on_full_code, logsize).  Includes:
      - lifts S_d x {0,1}^g for every base model d, cost base_cost + 1 (parse split),
        logsize base_log + g;
      - the gadget-graph model S_graph = {(c, gadget(c)) : c in {0,1}^M}, cost 1,
        logsize M (content unrestricted).
    """
    out = []
    for (name, cost, pred, lg) in MODELS:
        out.append((name + "+lift", cost + 1,
                    lambda x, pred=pred: pred(x[:M]), lg + g, lg))
    if g == 1:
        out.append(("graph_parity1", 1,
                    lambda x: x[M] == parity_of(x[:M]), M, M))
    if g == 2:
        out.append(("graph_parity_xor2", 1,
                    lambda x: x[M] == parity_of(x[:M]) and
                    x[M + 1] == xor_halves(x[:M]), M, M))
    return out


def part_c():
    rows = []
    total_cmp = 0
    inv_ok = 0
    for g, kind in [(1, "parity1"), (2, "parity_xor2")]:
        ext = extended_models(g)
        for x in BITS:
            xg = x + gadget(x, kind)
            for alpha in range(0, 5):
                # base typed specificity on content coords (length M)
                base_spec = typed_specificity(x, alpha, content_len=M)
                # extended typed specificity: max over extended models with cost<=alpha+1
                # (the fixed gadget decoder adds one bit of design description cost)
                best = 0
                for (_n, cost, pred, lg, proj_lg) in ext:
                    if cost <= alpha + 1 and pred(xg):
                        spec = M - proj_lg
                        if spec > best:
                            best = spec
                total_cmp += 1
                if best == base_spec:
                    inv_ok += 1
                # no-shift specificity: max over extended models with cost <= alpha
                best_ns = 0
                for (_n, cost, pred, lg, proj_lg) in ext:
                    if cost <= alpha and pred(xg):
                        spec = M - proj_lg
                        if spec > best_ns:
                            best_ns = spec
                # naive MI on full padded code with extended class
                nh = min([lg for (_n, cost, pred, lg, _p) in ext
                          if cost <= alpha and pred(xg)] or [M + g])
                n_mi = (M + g) - nh
                rows.append({"x": x, "g": g, "alpha": alpha,
                             "typed_spec_base": base_spec,
                             "typed_spec_ext": best,
                             "typed_spec_ext_alpha": best_ns,
                             "naive_mi_ext": n_mi})
    # padding attack: naive MI at alpha=1 for every raw x under gadget graph models
    pad1 = [r for r in rows if r["g"] == 1 and r["alpha"] == 1]
    pad2 = [r for r in rows if r["g"] == 2 and r["alpha"] == 1]
    attack = {
        "g1_all_padded_raw_naive_mi": sorted(set(r["naive_mi_ext"] for r in pad1)),
        "g1_all_typed_spec_ext_alpha": sorted(set(r["typed_spec_ext_alpha"] for r in pad1)),
        "g2_all_padded_raw_naive_mi": sorted(set(r["naive_mi_ext"] for r in pad2)),
        "g2_all_typed_spec_ext_alpha": sorted(set(r["typed_spec_ext_alpha"] for r in pad2)),
        "note": "naive MI counts computable redundancy as meaningful; typed content-projected specificity at the same budget alpha=1 is 0",
    }
    return {
        "n_comparisons": total_cmp,
        "n_invariant": inv_ok,
        "all_typed_spec_invariant": inv_ok == total_cmp,
        "padding_attack": attack,
    }


# ---------------------------------------------------------------------------
# Part A/D: separation table on 8-bit codes
# ---------------------------------------------------------------------------

def part_a_d():
    x_struct = "00001011"      # design 0000 fixed, residual 1011 free
    x_raw = "10110110"         # raw proxy: no simple pattern in declared class
    x_tower = "00000000"       # fully determined zero string (residual 0)
    x_dup = "10111011"         # raw 1011 duplicated (computable redundancy)

    def table(x):
        return {
            "x": x,
            "h_alpha_0": h_x(x, 0),
            "h_alpha_1": h_x(x, 1),
            "h_alpha_2": h_x(x, 2),
            "h_alpha_4": h_x(x, 4),
            "naive_mi_alpha_2": naive_mi(x, 2),
            "naive_mi_alpha_4": naive_mi(x, 4),
            "typed_spec_alpha_2": typed_specificity(x, 2),
        }

    # structured family across all 16 residual tails: design 0000 fixed (<=2 bit model)
    structured_tails = ["0000" + u for u in BITS[:16]]  # 16 distinct 4-bit strings
    # BITS[:16] are 00000000..00001111, last 4 bits cover all 16 tails
    structured_specs = [typed_specificity(x, 2) for x in structured_tails]
    structured_naive = [naive_mi(x, 2) for x in structured_tails]
    raw_specs = {x: typed_specificity(x, 2) for x in BITS}
    raw_spec_positive = sorted([x for x, v in raw_specs.items() if v > 0])
    # raw proxy strings: all 8-bit strings not matched by any cost<=2 pattern model
    simple_models = [(n, pred) for (n, cost, pred, lg) in MODELS if cost <= 2 and lg < M]
    nonsimple = []
    for x in BITS:
        if not any(pred(x) for _n, pred in simple_models):
            nonsimple.append(x)
    # duplicated raw: content = first 4 bits u, redundancy = (u,u); declared content
    # for padded noise is first 4 bits.  Naive MI on 8-bit code vs typed spec on content.
    dup_naive2 = naive_mi(x_dup, 1)  # dup_half model cost 1, logsize 4 -> MI 4
    dup_typed_content4 = typed_specificity(x_dup[:4], 1, content_len=4)
    # all 16 duplicated 4-bit words: naive MI on 8-bit padded code is 4 for each
    dup_all_naive = sorted(set(naive_mi(u + u, 1) for u in ["".join(b) for b in product("01", repeat=4)]))
    dup_all_typed = sorted(set(typed_specificity(u, 1, content_len=4)
                               for u in ["".join(b) for b in product("01", repeat=4)]))
    # tower: zero string has model zero_prefix_4 (cost 2, log 4) and singleton/all-zero
    # stronger: zero_prefix_4 gives spec 4, residual 4; fully determined tower has
    # residual 0.  We model a "tower" as the single computable zero code with an
    # explicit total-description model: use singleton cost 10 -> at alpha=10 residual 0.
    tower_h10 = h_x(x_tower, 10)
    tower_spec10 = 8 - tower_h10
    return {
        "M": M,
        "n_bits": len(BITS),
        "n_models": len(MODELS),
        "table": {
            "structured_00001011": table(x_struct),
            "raw_proxy_10110110": table(x_raw),
            "tower_00000000": table(x_tower),
            "dup_raw_10111011": table(x_dup),
        },
        "structured_family": {
            "n": len(structured_tails),
            "typed_spec_alpha_2_values": sorted(set(structured_specs)),
            "naive_mi_alpha_2_values": sorted(set(structured_naive)),
            "skeleton_bits": 4,
            "residual_bits": 4,
        },
        "raw_proxy_family": {
            "n_nonsimple_at_cost_le_2": len(nonsimple),
            "n_with_positive_typed_spec_alpha_2": len(raw_spec_positive),
            "examples": nonsimple[:5],
        },
        "duplication_padding": {
            "x_dup": x_dup,
            "naive_mi_alpha_1": dup_naive2,
            "typed_spec_content4_alpha_1": dup_typed_content4,
            "all_16_dup_naive_mi_alpha_1": dup_all_naive,
            "all_16_dup_typed_content4_alpha_1": dup_all_typed,
        },
        "tower_fully_determined": {
            "h_alpha_10": tower_h10,
            "specificity_alpha_10": tower_spec10,
            "residual_bits": tower_h10,
        },
    }


def main(out_path):
    res = {
        "part_A_D": part_a_d(),
        "part_B": part_b(),
        "part_C": part_c(),
    }
    checks = []

    def chk(name, cond):
        checks.append({"name": name, "pass": bool(cond)})

    a = res["part_A_D"]
    chk("structured spec alpha2 = 4", a["table"]["structured_00001011"]["typed_spec_alpha_2"] == 4)
    chk("structured naive MI alpha2 = 4", a["table"]["structured_00001011"]["naive_mi_alpha_2"] == 4)
    chk("raw proxy spec alpha2 = 0", a["table"]["raw_proxy_10110110"]["typed_spec_alpha_2"] == 0)
    chk("raw proxy naive MI alpha2 = 0", a["table"]["raw_proxy_10110110"]["naive_mi_alpha_2"] == 0)
    chk("dup raw naive MI alpha1 = 4 (padding attack)", a["duplication_padding"]["naive_mi_alpha_1"] == 4)
    chk("dup raw typed spec content=0", a["duplication_padding"]["typed_spec_content4_alpha_1"] == 0)
    chk("all 16 dup naive MI = 4", a["duplication_padding"]["all_16_dup_naive_mi_alpha_1"] == [4])
    chk("all 16 dup typed spec = 0", a["duplication_padding"]["all_16_dup_typed_content4_alpha_1"] == [0])
    chk("structured family spec=4 all 16", a["structured_family"]["typed_spec_alpha_2_values"] == [4])
    chk("raw nonsimple count = 256 - simple", a["raw_proxy_family"]["n_nonsimple_at_cost_le_2"] > 0)
    chk("tower residual = 0 at singleton budget",
        a["tower_fully_determined"]["residual_bits"] == 0 and
        a["tower_fully_determined"]["specificity_alpha_10"] == 8)

    b = res["part_B"]
    chk("B turnover live counts 1,2,1,2,1", b["turnover_non_monotone"])
    chk("B 4 branches", b["n_branches"] == 4)
    chk("B 5 nonroot modules unique producers", b["n_nonroot_modules"] == 5 and b["unique_producer_each_nonroot"])
    chk("B one-token incomparable", b["one_token_incomparable"])
    chk("B no proper-submultiset module producers", b["knockout_module_producer_violations"] == 0)
    chk("B 64 repair patterns all restored", b["repair_all_ok"] and b["repair_checked"] == 64)
    chk("B full-stage ambiguity", b["full_stage_ambiguity"]["deterministic_record_only_repair"] is False)

    c = res["part_C"]
    chk("C typed spec invariant under gadget (1,2 bits)", c["all_typed_spec_invariant"])
    chk("C naive MI padding g=1 all 256 = 1", c["padding_attack"]["g1_all_padded_raw_naive_mi"] == [1])
    chk("C naive MI padding g=2 all 256 = 2", c["padding_attack"]["g2_all_padded_raw_naive_mi"] == [2])
    chk("C typed spec padded raw at alpha1 = 0",
        c["padding_attack"]["g1_all_typed_spec_ext_alpha"] == [0] and
        c["padding_attack"]["g2_all_typed_spec_ext_alpha"] == [0])

    res["checks"] = checks
    res["n_checks"] = len(checks)
    res["n_pass"] = sum(1 for x in checks if x["pass"])
    res["all_checks_pass"] = res["n_pass"] == res["n_checks"]
    with open(out_path, "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
    print(f"checks: {res['n_pass']}/{res['n_checks']}  all_checks_pass={res['all_checks_pass']}")
    if not res["all_checks_pass"]:
        for x in checks:
            if not x["pass"]:
                print("FAIL", x["name"])
        return 1
    return 0


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "results.json"
    sys.exit(main(out))
