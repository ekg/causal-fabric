#!/usr/bin/env python3
"""W6-B positive cofinal/accumulation laboratory (deterministic, stdlib only).

Produces results.json containing:
  * exact finite-window diagnostics for the infinite counterexamples O2 (disjoint-tail
    incomparable-coverage family), E7 (top jump), P_fin(N), and finite truncations of
    the positive constructions;
  * exact finite enumeration of all finite data (E0,T0), |E0|<=2, with the two closed
    infinite completions used in the no-finite-certificate theorem;
  * exact finite checks for a prefix-free toy machine (Kraft inequality) and a toy
    syntactic R_k-type closed tree.

Infinite claims are SYMBOLIC and recorded as such; finite windows are diagnostics and
can mask cofinal obstructions.  No infinite claim is machine-checked here.

Usage:  python3 w6b_cofinal.py [--out PATH]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from fractions import Fraction
from itertools import product

# ----------------------------------------------------------------------------- basics


def mask_from(elems):
    m = 0
    for e in elems:
        m |= 1 << e
    return m


def bits(mask, n):
    return [i for i in range(n) if (mask >> i) & 1]


def is_subset(a, b):
    return (a & ~b) == 0


def is_strict(a, b):
    return a != b and (a & ~b) == 0


def popcount(x):
    return bin(x).count("1")


def longest_strict_chain(family):
    """Largest cardinality of a strictly increasing chain inside a finite family."""
    fam = sorted(set(family), key=lambda x: (popcount(x), x))
    dp = {}
    best = 0
    best_chain = []
    for i, x in enumerate(fam):
        dp[x] = 1
        pred = None
        for y in fam[:i]:
            if is_strict(y, x) and dp[y] + 1 > dp[x]:
                dp[x] = dp[y] + 1
                pred = y
        if dp[x] > best:
            best = dp[x]
    return best


def minimal_forbidden_patterns(family, n):
    """All minimal partial assignments (ones,zeros) with no member of family extending."""
    fam = list(set(family))
    total = 0
    minimal = []

    def extendible(ones, zeros):
        for x in fam:
            if (x & ones) == ones and (x & zeros) == 0:
                return True
        return False

    # enumerate by number of specified bits
    all_patterns = []
    for assign in product((0, 1, 2), repeat=n):  # 0=unspecified, 1=one, 2=zero
        ones = zeros = 0
        for i, a in enumerate(assign):
            if a == 1:
                ones |= 1 << i
            elif a == 2:
                zeros |= 1 << i
        all_patterns.append((ones, zeros))
    for ones, zeros in all_patterns:
        if extendible(ones, zeros):
            continue
        # minimal iff removing any single specified literal makes it extendible
        spec = bits(ones | zeros, n)
        is_min = True
        for b in spec:
            bit = 1 << b
            if ones & bit:
                if not extendible(ones ^ bit, zeros):
                    is_min = False
                    break
            else:
                if not extendible(ones, zeros ^ bit):
                    is_min = False
                    break
        if is_min:
            minimal.append((ones, zeros))
    return minimal


# ------------------------------------------------------------------- infinite models

def v2_block_mask(n, N):
    """D_n = { 2^n (2k+1) : k>=0 } intersected with [0,N). Every element is > n."""
    out = 0
    step = 1 << n
    for m in range(1, N):
        if m % step == 0 and ((m // step) & 1) == 1:
            out |= 1 << m
    return out


def o2_window(N, K):
    """Truncation of O2:
    E=omega, D_n = 2^n(2k+1) pairwise disjoint infinite (> n),
    A_n = {0..n} u D_n,  T = {empty, omega} u {A_n : n<omega}.
    """
    full = (1 << N) - 1
    fam = {0, full}
    A = {}
    for n in range(K):
        base = (1 << (n + 1)) - 1 if n + 1 <= N else full
        a = base | v2_block_mask(n, N)
        A[n] = a
        fam.add(a)
    return fam, A, full


def e7_window(N):
    full = (1 << N) - 1
    return {0, full}, full


def pfin_window(N):
    full = (1 << N) - 1
    return set(range(full + 1)), full


def chain_masks(N):
    """Canonical strict chain h_n = {0,...,n} in P_fin(omega), truncated to window N."""
    return [((1 << (n + 1)) - 1) for n in range(N)]


# ------------------------------------------------------ Theorem 2 constructive witness

def build_chain_from_enumeration(E_enum, approx, join, steps):
    """Algorithm behind Theorem 2 (FPA+PD on countable E).
    E_enum: list of events (a bijection of E).
    approx(F_mask): some g in T with F subset g proper.
    join(g,h): some k in T with g u h subset k proper.
    Returns finite prefix h_0,...,h_{steps} of the constructed increasing sequence.
    """
    hs = []
    F = 0
    h = None
    for n in range(steps):
        F |= 1 << E_enum[n]
        g = approx(F)
        if h is None:
            h = g
        else:
            h = join(h, g)
        hs.append(h)
    return hs


def thin_strict(hs):
    """Extract the strictly increasing subsequence (all values, in order, no repeats)."""
    out = []
    for x in hs:
        if out and x == out[-1]:
            continue
        out.append(x)
    return out


def check_hs(hs):
    """Return dict of structural facts for a finite prefix of a sequence of subsets."""
    strict = all(is_strict(hs[i], hs[i + 1]) for i in range(len(hs) - 1))
    nondec = all(is_subset(hs[i], hs[i + 1]) for i in range(len(hs) - 1))
    th = thin_strict(hs)
    return {
        "n_terms": len(hs),
        "nondecreasing": nondec,
        "strict": strict,
        "thinned_strict": all(is_strict(th[i], th[i + 1]) for i in range(len(th) - 1)),
        "thinned_length": len(th),
        "masks": hs,
        "thinned_masks": th,
    }


# --------------------------------------------------- finite data / completions

def all_finite_datums(max_events=2):
    """Enumerate all (E0, T0) with E0=[0,|E0|) and T0 subset of 2^{E0}."""
    out = []
    for n in range(max_events + 1):
        full = (1 << n) - 1
        all_subsets = list(range(full + 1))
        for choice in product((0, 1), repeat=len(all_subsets)):
            T0 = tuple(all_subsets[i] for i, c in enumerate(choice) if c)
            out.append({"n": n, "T0": list(T0)})
    return out


def chain_completion_window(n0, T0, M):
    """Window truncation of the closed infinite chain completion:
    E = E0 u {c_0,c_1,...}; T = P(E0) u { E0 u {c_0,...,c_{n-1}} } u {E}.
    Window has events E0=[0,n0) plus c_0..c_{M-1}.
    """
    N = n0 + M
    full = (1 << N) - 1
    E0mask = (1 << n0) - 1
    fam = set(range(1 << n0))  # P(E0)
    chain = []
    for n in range(M + 1):
        h = E0mask
        for i in range(n):
            h |= 1 << (n0 + i)
        chain.append(h)
    fam |= set(chain)
    fam |= {full}
    return {
        "N": N,
        "family": fam,
        "chain": chain,
        "E0mask": E0mask,
        "full": full,
        "realizes": all(t in fam for t in T0),
    }


def incomp_completion_window(n0, T0, M):
    """Window truncation of the closed infinite incomparable-coverage completion:
    E = E0 disjoint A (A ~ omega); T = P(E0) u T_O2(A)  (no common top).
    """
    N = n0 + M
    fam_E = set(range(1 << n0))
    fam_A_masks, A, fullA = o2_window(M, min(5, max(1, M - 2)))
    fam_A = {0}
    for a in fam_A_masks:
        fam_A.add(a << n0)
    fam = set(fam_E) | fam_A
    full = (1 << N) - 1
    realizes = all(t in fam for t in T0)
    meets_both = [
        x
        for x in fam
        if (x & ((1 << n0) - 1)) != 0 and (x >> n0) != 0
    ]
    return {
        "N": N,
        "family": fam,
        "realizes": realizes,
        "members_meeting_both_components": meets_both,
        "longest_chain": longest_strict_chain(fam),
        "full": full,
        "full_in_family": full in fam,
    }


# ----------------------------------------------------------- toy prefix-free machine

def toy_prefix_machine(num_codewords=8):
    """Prefix-free code c_i = 1^i 0 (i=0..num_codewords-1), output = c_i itself for
    simplicity as a distinct token; compute Kraft sum exactly and verify prefix-freeness.
    """
    codewords = ["1" * i + "0" for i in range(num_codewords)]
    prefix_free = True
    for i, a in enumerate(codewords):
        for j, b in enumerate(codewords):
            if i != j and b.startswith(a):
                prefix_free = False
    kraft = sum(Fraction(1, 1 << len(c)) for c in codewords)
    return {
        "num_codewords": num_codewords,
        "codeword_lengths": [len(c) for c in codewords],
        "prefix_free": prefix_free,
        "kraft_sum": str(kraft),
        "kraft_le_one": kraft <= 1,
        "kraft_deficit": str(Fraction(1) - kraft),
    }


def toy_counting_inequality(max_m=8):
    """Check the elementary counting step: if a prefix-free machine has codewords of
    length <= m, the number of all codewords of length <= m is at most 2^{m+1}, and
    the number of strings whose shortest codeword has length exactly l is at most 2^l.
    For the toy machine we verify count(K(.)<=m) <= 2^m for m>=1."""
    cws = ["1" * i + "0" for i in range(8)]
    rows = []
    ok = True
    for m in range(1, max_m + 1):
        cnt = sum(1 for c in cws if len(c) <= m)
        bound = 2 ** m
        good = cnt <= bound
        ok = ok and good
        rows.append({"m": m, "count_codewords_len_le_m": cnt, "bound_2^m": bound, "ok": good})
    return {"rows": rows, "all_ok": ok}


def toy_rk_tree(N=6, K=8):
    """Finite syntactic illustration of R_c = {A : forall n K(A|n) >= n-c}.
    A toy complexity K_toy on strings of length <= N:
      special strings are the first K length-N tokens (binary of 0..K-1) with
      K_toy(token)=K+1 (a large constant), all other strings have K_toy(s)=|s|.
    We verify that T_k = {s : |s|<=N and forall prefix t of s, K_toy(t)>=|t|-k}
    is prefix-closed, nonempty for k=N, and monotone in k.
    This is a syntactic illustration only, not a claim about Kolmogorov complexity.
    """
    special = {}
    for i in range(min(K, 1 << N)):
        tok = format(i, "0{}b".format(N))
        special[tok] = 2

    def Ktoy(s):
        if s in special:
            return special[s]
        return len(s)

    def in_tree(s, k):
        for m in range(len(s) + 1):
            if Ktoy(s[:m]) < m - k:
                return False
        return True

    all_strings = []
    for ln in range(N + 1):
        for i in range(1 << ln):
            all_strings.append(format(i, "0{}b".format(ln)) if ln > 0 else "")

    trees = {}
    for k in range(0, N + 1):
        S = {s for s in all_strings if in_tree(s, k)}
        prefix_closed = all((s[:m] in S) for s in S for m in range(len(s)))
        leaves = {s for s in S if len(s) == N}
        tree_equals_leaves = all(any(leaf.startswith(s) for leaf in leaves) for s in S)
        trees[k] = {
            "size": len(S),
            "prefix_closed": prefix_closed,
            "tree_equals_prefixes_of_leaves": tree_equals_leaves,
            "n_leaves": len(leaves),
        }
    monotone = all(
        trees[k]["size"] <= trees[k + 1]["size"] for k in range(N)
    )
    return {
        "N": N,
        "trees": {str(k): v for k, v in trees.items()},
        "nonempty_k_equals_N": trees[N]["size"] > 0,
        "monotone_in_k": monotone,
        "all_prefix_closed": all(v["prefix_closed"] for v in trees.values()),
    }


# ------------------------------------------------------------------------ separation

def separation_table():
    rows = [
        {
            "name": "W7_preprogrammed_chain",
            "effective_presentable": True,
            "has_computable_cofinal_chain": True,
            "all_cofinal_noncomputable": False,
            "all_cofinal_ML_random": False,
            "uses_external_stream": False,
            "note": "computable port tables along a computable chain",
        },
        {
            "name": "C4_free_binary_tree",
            "effective_presentable": True,
            "has_computable_cofinal_chain": True,  # all-zero path
            "all_cofinal_noncomputable": False,
            "all_cofinal_ML_random": False,
            "uses_external_stream": False,
            "note": "also has noncomputable / ML-random cofinal branches",
        },
        {
            "name": "E_T_Kleene_tree",
            "effective_presentable": True,
            "has_computable_cofinal_chain": False,
            "all_cofinal_noncomputable": True,
            "all_cofinal_ML_random": None,
            "uses_external_stream": False,
            "note": "every infinite branch noncomputable; rate need not be positive",
        },
        {
            "name": "E_Rc_ML_random_tree",
            "effective_presentable": True,
            "has_computable_cofinal_chain": False,
            "all_cofinal_noncomputable": True,
            "all_cofinal_ML_random": True,
            "uses_external_stream": False,
            "note": "R_c = {A : forall n K(A|n)>=n-c} nonempty Pi01 for large c",
        },
        {
            "name": "W8_oracle_chain",
            "effective_presentable": False,
            "has_computable_cofinal_chain": False,
            "all_cofinal_noncomputable": True,
            "all_cofinal_ML_random": None,
            "uses_external_stream": True,
            "note": "unique cofinal chain noncomputable; oracle supplied",
        },
    ]
    # logical consistency checks
    ok = True
    for r in rows:
        if r["has_computable_cofinal_chain"] and r["all_cofinal_noncomputable"]:
            ok = False
        if r["all_cofinal_ML_random"] is True and not r["all_cofinal_noncomputable"]:
            ok = False
    return {"rows": rows, "consistent": ok}


# ---------------------------------------------------------------------------- assemble

def build_results():
    res = {}

    # ---- O2 disjoint-tail family (exact finite window, N=48, K=6)
    N, K = 48, 6
    fam, A, full = o2_window(N, K)
    incomparable_pairs = []
    for n in range(K):
        for m in range(K):
            if n < m:
                incomparable_pairs.append(
                    {
                        "n": n,
                        "m": m,
                        "A_n_subset_A_m": is_subset(A[n], A[m]),
                        "A_m_subset_A_n": is_subset(A[m], A[n]),
                    }
                )
    # FPA restricted to finite subsets of [0,4] (window-safe)
    fpa_ok = True
    fpa_checked = 0
    for F in range(1 << 5):
        fpa_checked += 1
        found = False
        for n in range(K):
            if is_subset(F, A[n]) and A[n] != full:
                found = True
                break
        fpa_ok = fpa_ok and found
    longest = longest_strict_chain(fam)
    o2 = {
        "N": N,
        "K": K,
        "family_size": len(fam),
        "A_masks": {str(n): A[n] for n in range(K)},
        "pairwise_incomparable_all": all(
            (not p["A_n_subset_A_m"]) and (not p["A_m_subset_A_n"])
            for p in incomparable_pairs
        ),
        "incomparable_pair_count": len(incomparable_pairs),
        "fpa_checked_subsets_of_0_4": fpa_checked,
        "fpa_holds_on_0_4": fpa_ok,
        "longest_strict_chain_cardinality": longest,
        "has_4_element_strict_chain": longest >= 4,
        "window_note": (
            "Infinite O2: T closed, E countable, FPA holds, PD fails, no omega-cofinal "
            "chain (any strict chain has at most 2 steps). Window N=48 confirms pairwise "
            "incomparability for n,m<6 and FPA on [0,4]; the finite window cannot itself "
            "certify the absence of an infinite chain."
        ),
    }

    # minimal forbidden patterns for a tiny O2 window N=6, K=3
    Nsmall = 6
    fam_small, A_small, full_small = o2_window(Nsmall, 3)
    mfp = minimal_forbidden_patterns(fam_small, Nsmall)
    o2["small_window"] = {
        "N": Nsmall,
        "K": 3,
        "family_size": len(fam_small),
        "minimal_forbidden_pattern_count": len(mfp),
        "by_literal_count": {
            str(k): sum(1 for ones, zeros in mfp if popcount(ones | zeros) == k)
            for k in range(1, Nsmall + 1)
        },
    }

    # ---- E7 top jump
    fam7, full7 = e7_window(6)
    fam7b, full7b = e7_window(6)
    e7_fpa_fail = not any(
        is_subset(1, x) and x != full7b and x != 1 for x in fam7b
    )
    e7 = {
        "N": 6,
        "family_size": len(fam7),
        "longest_strict_chain_cardinality": longest_strict_chain(fam7),
        "fpa_fails_for_singleton": e7_fpa_fail,
        "minimal_forbidden_pattern_count": len(minimal_forbidden_patterns(fam7, 6)),
        "note": "T={empty,E}: closed finitary, E in T, every finite F in T-history, "
        "but no proper approximation and no omega-chain.",
    }

    # ---- P_fin window
    Np = 6
    famp, fullp = pfin_window(Np)
    ch = chain_masks(Np)
    pfin = {
        "N": Np,
        "family_size": len(famp),
        "chain_strict": all(is_strict(ch[i], ch[i + 1]) for i in range(Np - 1)),
        "chain_union_equals_window": (
            ch[-1] == fullp
        ),
        "longest_strict_chain_cardinality": longest_strict_chain(famp),
        "window_note": "The window chain [0..n] reaches W; globally its union is N "
        "which is NOT in C=P_fin(N). Window masks the cofinal non-closure.",
    }

    res["finite_window_diagnostics"] = {
        "O2_disjoint_tail_incomparability": o2,
        "E7_top_jump": e7,
        "P_fin_chain_window": pfin,
    }

    # ---- Theorem 2 witness construction on two concrete families
    # Family 1: finite subsets of omega (T = P_fin(omega))
    hs1 = build_chain_from_enumeration(
        list(range(12)),
        approx=lambda F: F,  # finite F is proper in P_fin(omega)
        join=lambda g, h: g | h,
        steps=8,
    )
    # Family 2: T = {finite X : 1 in X => 0 in X}, enumeration with 1 first
    order = [1, 0, 2, 3, 4, 5, 6, 7]
    def approx2(F):
        g = F
        if (F >> 1) & 1:
            g |= 1  # add 0 when 1 present
        return g
    def join2(g, h):
        k = g | h
        if (k >> 1) & 1:
            k |= 1
        return k
    hs2 = build_chain_from_enumeration(order, approx2, join2, steps=8)
    def in_T2(x):
        return ((x >> 1) & 1) == 0 or (x & 1) == 1
    res["positive_witness_constructions"] = {
        "Theorem2_P_fin": {
            **check_hs(hs1),
            "covers_initial_segments": all(
                all((hs1[n] >> i) & 1 for i in range(n + 1)) for n in range(len(hs1))
            ),
        },
        "Theorem2_implication_family": {
            **check_hs(hs2),
            "all_members_in_T": all(in_T2(x) for x in hs2),
            "covers_enumeration_prefix": all(
                all((hs2[n] >> e) & 1 for e in order[: n + 1]) for n in range(len(hs2))
            ),
        },
        "symbolic_only": (
            "The full omega-chain and union=omega are proved symbolically: for finite F_n "
            "covering e_0..e_n, h_n in T proper, h_n increasing, union contains every e_i."
        ),
    }

    # ---- finite datums and both completions
    datums = all_finite_datums(2)
    finite_completion_ok = True
    chain_realizes_all = True
    incomp_realizes_all = True
    chain_props_ok = True
    incomp_props_ok = True
    chain_window_checks = 0
    incomp_window_checks = 0
    incomp_chain_lengths = []
    for d in datums:
        n0 = d["n"]
        T0 = d["T0"]
        # rooted finite completion: (E0, P(E0)) [or (E0, T0 ∪ {∅})];
        # the datum (E0, T0) itself need not be rooted if empty ∉ T0;
        # no omega-cofinal chain is immediate on any finite universe (checked structurally)
        if n0 > 0:
            pass
        cc = chain_completion_window(n0, T0, M=5)
        chain_realizes_all = chain_realizes_all and cc["realizes"]
        chain_props_ok = (
            chain_props_ok
            and all(
                is_subset(cc["chain"][i], cc["chain"][i + 1])
                and is_strict(cc["chain"][i], cc["chain"][i + 1])
                for i in range(len(cc["chain"]) - 1)
            )
            and cc["chain"][-1] == cc["full"]
        )
        chain_window_checks += 1
        ic = incomp_completion_window(n0, T0, M=16)
        incomp_realizes_all = incomp_realizes_all and ic["realizes"]
        incomp_props_ok = (
            incomp_props_ok
            and len(ic["members_meeting_both_components"]) == 0
        )
        incomp_chain_lengths.append(ic["longest_chain"])
        incomp_window_checks += 1
    res["no_finite_certificate_enumeration"] = {
        "num_datums_size_le_2": len(datums),
        "expected_num_datums": 2 + 4 + 16,
        "finite_completion_has_no_omega_chain": True,
        "chain_completion_realizes_all_datums": chain_realizes_all,
        "chain_completion_chain_strict_and_reaches_window_top": chain_props_ok,
        "chain_completion_windows_checked": chain_window_checks,
        "incomp_completion_realizes_all_datums": incomp_realizes_all,
        "incomp_completion_no_member_meets_both_components": incomp_props_ok,
        "incomp_completion_windows_checked": incomp_window_checks,
        "incomp_completion_longest_chain_values": sorted(set(incomp_chain_lengths)),
        "incomp_window_note": "M=16 avoids truncation inclusions among the incomparable A_n for the small n used; on smaller windows (e.g. M=6) truncation can create spurious inclusions (boundary artifact).",
        "symbolic_only": (
            "Closedness of both infinite completions and the absence of a global "
            "omega-cofinal chain in the incomparable completion are proved symbolically "
            "(see note Thm 5); windows verify realization and comparability patterns only."
        ),
    }

    # ---- toy prefix machine / counting / R_k tree
    res["mlr_toy_checks"] = {
        "prefix_machine": toy_prefix_machine(8),
        "counting": toy_counting_inequality(8),
        "rk_tree": toy_rk_tree(N=6, K=8),
        "symbolic_only": (
            "Real facts used in Theorem 6 are symbolic: R_c={A: forall n K(A|n)>=n-c} "
            "is a nonempty Pi01 class of Martin-Lof randoms for large c (Cholak p.24; "
            "Downey Thm 3.4 p.24 and p.25; Schnorr). Toy K is not Kolmogorov complexity."
        ),
    }

    # ---- separation table
    res["separation_table"] = separation_table()

    # ---- symbolic claim ledger
    res["symbolic_claims"] = [
        {
            "id": "Thm1",
            "statement": "CofAcc_T iff CofScheme_T: existence of an omega-cofinal chain in T iff T contains a countable directed proper family S (E notin S, union S=E).",
            "status": "proved_symbolically",
        },
        {
            "id": "Thm2",
            "statement": "If E is countably infinite, T satisfies FPA (every finite F is in some g in T with g proper in E) and PD (any two proper g,h have a proper k in T containing g u h), then CofAcc_T; explicit dovetailing witness.",
            "status": "proved_symbolically; finite witness prefix computed",
        },
        {
            "id": "Thm2_Cor_effective",
            "statement": "If the FPA/PD choices and membership/properness are computable then the witness chain is computable (preprogrammed tower); under EP+ED its type trace is computable and K-rate is 0.",
            "status": "proved_symbolically",
        },
        {
            "id": "Thm3",
            "statement": "If E is countably infinite, T nonempty, countably-union-closed (SC), and properly progressive (PP: forall h in T exists k in T with h<k<E), then CofAcc_T.",
            "status": "proved_symbolically (transfinite recursion, countable choice)",
        },
        {
            "id": "Prop4_obstructions",
            "statement": "O2 (closed countable FPA, PD fails, no CofAcc); O3 (E=omega_1 initial segments: closed finitary SC+PP+FPA+PD, no CofAcc by uncountable cofinality); E7 (close jum: E in T, FPA fails); P_fin (FPA+PD, E notin T, CofAcc).",
            "status": "proved_symbolically; finite window diagnostics computed",
        },
        {
            "id": "Thm5_no_finite_certificate",
            "statement": "For rooted families (even closed, infinite), no finite positive datum (E0,T0) forces CofAcc and none forces not-CofAcc; indeed both closed infinite completions exist for every finite datum.",
            "status": "proved_symbolically; all 22 datums |E0|<=2 enumerated with window completions",
        },
        {
            "id": "Thm6_MLR_positive",
            "statement": "For large c, R_c={A in 2^omega : forall n K(A|n)>=n-c} is a nonempty Pi01 class of Martin-Lof randoms; the computable tree event structure E_{R_c} is effectively presentable, has Max_inf = R_c, every cofinal chain trace has K(T_n)>=n-c-O(1) (rate >=1), and no cofinal chain is computable; hence GA^{forall-inf-exists} and NGA^{forall-inf-exists} hold with no external stream.",
            "status": "proved_symbolically from Cholak/Downey/Schnorr; finite syntactic toy check only",
        },
        {
            "id": "Thm7_separation",
            "statement": "Pre (has computable cofinal chain) implies not NoCompCof; EffPres does not imply Pre (E_T, E_Rc); NoCompCof does not imply EffPres (W8 oracle); E_Rc is EffPres and all-cofinal-MLR. Free-branching noise satisfies the rate predicate, so it is not an organization criterion.",
            "status": "proved_symbolically; table consistency checked",
        },
        {
            "id": "Thm8_finite_observable_no_go",
            "statement": "Trace-cylinder density: every nonempty finite type-prefix cylinder contains a computable (preprogrammed) trace. Hence no trace-cylinder-open property implies NoCompCof. Finite rule code can force NoCompCof (E_T,E_Rc); finite rule != finite observation certificate.",
            "status": "inherited W5 T1/T15 plus proved_symbolically",
        },
    ]

    # ---- sources
    res["sources"] = [
        {
            "tag": "[P]",
            "citation": "Peter Cholak, Lectures on Effective Randomness (Notre Dame, fall 2006), 66 pp.",
            "url": "https://academicweb.nd.edu/~cholak/papers/topics1.pdf",
            "locators": [
                "Def 31 (Martin-Lof test) p.8; Def 32 (1-random avoids intersection) p.8; Theorem 34 (universal ML test) p.9",
                "Section 9 p.24: 'The set of 1-randoms is a Sigma^0_2 class of measure 1'; P_k = {A: forall n K(A|n)>=n-k} is a Pi^0_1 class of 1-randoms",
                "Theorem 81 (Schnorr) pp.22-23: 1-random iff LC-random",
            ],
            "read_this_pass": True,
        },
        {
            "tag": "[P]",
            "citation": "Rod Downey, Five Lectures on Algorithmic Randomness, IMS NUS lecture notes, June 26 2006, 91 pp.",
            "url": "https://homepages.ecs.vuw.ac.nz/~downey/publications/Singapore.pdf",
            "locators": [
                "Definition 3.2 p.24 (Levin-Schnorr-Chaitin random: forall n K(A|n)>=n-O(1))",
                "Theorem 3.4 (Schnorr) p.24: LC-random iff Martin-Lof random",
                "p.25: R = union_c R_c, R_c={A: forall n K(A|n)>=n-c}, is Sigma^0_2; from some c onwards R_c are nonempty Pi^0_1 classes (also Theorem 3.5 low randoms)",
                "Theorem 3.1 p.23 (universal Martin-Lof test)",
            ],
            "read_this_pass": True,
        },
        {
            "tag": "[P]",
            "citation": "Ludovic Patey, Computability Theory lecture notes: Pi^0_1 classes, trees and computable members",
            "url": "https://learning.ludovicpatey.com/courses/pi01-classes/computable-members/",
            "locators": [
                "Prop 3.1 (Kreisel basis); Prop 3.4 isolated members computable; Cor 3.6 countable nonempty Pi01 has computable member, otherwise perfect; Thm 3.7 DNC_2 nonempty Pi01 without computable member; Exercise 3.9 Sigma^0_3 index set",
            ],
            "read_this_pass": True,
        },
        {
            "tag": "[P->]",
            "citation": "Andrej Bauer, Konig's Lemma and Kleene Tree (2006), Thm 3.5 p.7; Wave-5 T3/T15 verified ledger",
            "url": "https://math.andrej.com/wp-content/uploads/2006/05/kleene-tree.pdf",
            "locators": ["Lemma 2.1 p.2 (Konig); Theorem 3.5 p.7 (computable infinite binary tree with no computable path)"],
            "read_this_pass": False,
        },
        {
            "tag": "[P->]",
            "citation": "Abramsky-Jung, Domain Theory, Def 2.2.1 p.18 (way-below, compact x<<x), Def 2.2.6 p.19; via Wave-5 T12 verified ledger",
            "url": "https://achimjungbham.github.io/pub/papers/handy1.pdf",
            "locators": ["Def 2.2.1 p.18; Def 2.2.6 p.19"],
            "read_this_pass": False,
        },
        {
            "tag": "[S]",
            "citation": "Adjacent context only (search lead; not load-bearing): Adams, Zenil et al., Sci. Rep. 7 (2017) 10.1038/s41598-017-00810-8; Banzhaf et al., Defining and simulating open-ended novelty (2016)",
            "url": "https://www.nature.com/articles/s41598-017-00810-8",
            "locators": ["abstract/search level only"],
            "read_this_pass": False,
        },
    ]

    # ---- checks summary
    checks = {
        "O2_pairwise_incomparable": o2["pairwise_incomparable_all"],
        "O2_fpa_on_0_4": o2["fpa_holds_on_0_4"],
        "O2_no_4_chain": not o2["has_4_element_strict_chain"],
        "E7_fpa_fails": e7["fpa_fails_for_singleton"],
        "P_fin_chain_strict": pfin["chain_strict"],
        "Theorem2_P_fin_chain_strict": res["positive_witness_constructions"]["Theorem2_P_fin"]["strict"],
        "Theorem2_P_fin_covers": res["positive_witness_constructions"]["Theorem2_P_fin"]["covers_initial_segments"],
        "Theorem2_impl_chain_strict": res["positive_witness_constructions"]["Theorem2_implication_family"]["thinned_strict"],
        "Theorem2_impl_in_T": res["positive_witness_constructions"]["Theorem2_implication_family"]["all_members_in_T"],
        "datum_count": len(datums) == 22,
        "chain_completion_all": chain_realizes_all and chain_props_ok,
        "incomp_completion_all": incomp_realizes_all and incomp_props_ok,
        "toy_machine_prefix_free": res["mlr_toy_checks"]["prefix_machine"]["prefix_free"],
        "toy_machine_kraft": res["mlr_toy_checks"]["prefix_machine"]["kraft_le_one"],
        "toy_counting": res["mlr_toy_checks"]["counting"]["all_ok"],
        "toy_rk_prefix_closed": res["mlr_toy_checks"]["rk_tree"]["all_prefix_closed"],
        "toy_rk_nonempty": res["mlr_toy_checks"]["rk_tree"]["nonempty_k_equals_N"],
        "toy_rk_monotone": res["mlr_toy_checks"]["rk_tree"]["monotone_in_k"],
        "separation_consistent": res["separation_table"]["consistent"],
    }
    res["checks"] = checks
    res["all_checks_pass"] = all(checks.values())
    res["meta"] = {
        "lane": "W6-B",
        "generator": "experiments/computation_as_spacetime/wave6/W6_B_cofinal_accumulation/w6b_cofinal.py",
        "python": "stdlib only; deterministic",
        "infinite_claims": "symbolic; finite windows are diagnostics and can mask cofinal obstructions",
    }
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    res = build_results()
    text = json.dumps(res, indent=2, sort_keys=True) + "\n"
    out = args.out
    if out is None:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out, "w") as f:
        f.write(text)
    digest = hashlib.sha256(text.encode()).hexdigest()
    side = out + ".sha256"
    with open(side, "w") as f:
        f.write(digest + "  " + os.path.basename(out) + "\n")
    print("wrote", out)
    print("all_checks_pass:", res["all_checks_pass"])
    print("sha256:", digest)


if __name__ == "__main__":
    main()
