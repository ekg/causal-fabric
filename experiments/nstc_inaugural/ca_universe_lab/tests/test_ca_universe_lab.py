"""Tests for the CA-universe lab.

Run directly:
    python3 experiments/nstc_inaugural/ca_universe_lab/tests/test_ca_universe_lab.py
or with pytest from the repository root:
    python3 -m pytest -q experiments/nstc_inaugural/ca_universe_lab/tests

Exact integers only; total runtime target < 30s.
"""

from __future__ import annotations

import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
ROOT = LAB.parents[2]
for p in (str(ROOT), str(LAB)):  # LAB last so lab modules shadow repo-root names
    if p not in sys.path:
        sys.path.insert(0, p)

import ca
import bandgraph
import channels
import experiments
import inference
import universes


def test_engine_basics():
    # rule 204 identity, rule 51 complement, rule 170/240 shifts, rule 90 XOR(l,r)
    x = 0b101101
    assert ca.step_ring(204, 6, x) == x
    assert ca.step_ring(51, 6, x) == (0b111111 ^ x)
    y = ca.step_ring(170, 6, x)
    assert all(((y >> i) & 1) == ((x >> ((i - 1) % 6)) & 1) for i in range(6))
    z = ca.step_ring(240, 6, x)
    assert all(((z >> i) & 1) == ((x >> ((i + 1) % 6)) & 1) for i in range(6))
    w = ca.step_ring(90, 6, x)
    assert all(((w >> i) & 1) ==
               (((x >> ((i - 1) % 6)) & 1) ^ ((x >> ((i + 1) % 6)) & 1))
               for i in range(6))
    # independent naive cross-check on random-ish configs
    for rule in (0, 18, 30, 45, 54, 60, 90, 102, 110, 150, 170, 204, 240, 255):
        for x0 in (0, 1, 0b100000, 0b011100, 0b101010, 63):
            H = ca.history_ring(rule, 6, x0, 5)
            cur = x0
            for t in range(1, 5):
                cur_naive = 0
                for i in range(6):
                    l = (H[t - 1] >> ((i - 1) % 6)) & 1
                    c = (H[t - 1] >> i) & 1
                    r = (H[t - 1] >> ((i + 1) % 6)) & 1
                    cur_naive |= ((rule >> (4 * l + 2 * c + r)) & 1) << i
                assert cur_naive == H[t]


def test_rule_table_group_88():
    info = ca.rule_orbits_88()
    assert info["orbit_count"] == 88
    assert (256 + info["fix_mirror"] + info["fix_conj"] + info["fix_mirror_conj"]) // 4 == 88
    assert sorted(info["orbit_of_rule"][30]) == [30, 86, 135, 149]
    assert ca.rule_mirror(30) == 86 and ca.rule_conj(30) == 135


def test_word_coverage_formula():
    # all-zero window: |W|=1, class size 2^7 = 128 for every quiescent rule
    claims = []
    exp = experiments.exp2_word_coverage(claims)
    c6 = exp["censuses"]["ring_N6_T6"]
    assert c6["all_zero_history_class"]["size"] == 128
    # single-seed identifiability is the exception, not the rule
    assert c6["rule_uniquely_identified_universes"] < 256 * 64


def test_temporal_witnesses():
    # (51, m=2) ~ (204, m=1) on every ring: identity observed sequences
    for N in (4, 6):
        for x0 in range(1 << N):
            a = ca.observed_layers_ring(51, N, x0, 4, 2)
            b = ca.observed_layers_ring(204, N, x0, 4, 1)
            assert a == b
    # (15, m=2) ~ (170, m=2): double complement cancels, both shift by 2
    for N in (4, 6):
        for x0 in range(1 << N):
            assert ca.observed_layers_ring(15, N, x0, 4, 2) == \
                   ca.observed_layers_ring(170, N, x0, 4, 2)
    # but at m=1 they differ (compensating organizations only at the coarser clock)
    assert ca.observed_layers_ring(15, 6, 1, 4, 1) != ca.observed_layers_ring(170, 6, 1, 4, 1)


def test_band_automorphism_orders():
    assert len(bandgraph.ball_aut_ring(4)) == 24
    assert len(bandgraph.ball_aut_ring(5)) == 10
    assert len(bandgraph.ball_aut_ring(6)) == 12
    assert bandgraph.aut_group_order(4, 2) == 24
    assert bandgraph.aut_group_order(4, 3) == 24
    assert bandgraph.aut_group_order(5, 3) == 10
    assert bandgraph.aut_group_order(3, 3) == 216
    assert bandgraph.aut_group_order(4, 3, line=False) == 24
    assert bandgraph.aut_group_order(5, 3, line=True) == 2
    # every causal automorphism preserves the band edge relation
    for seq in bandgraph.band_aut_sequences(4, 3):
        assert bandgraph.is_band_automorphism_ring(4, 3, seq)


def test_shear_witness_n4():
    N, T = 4, 3
    bank = channels.RingChannelBank(N, T)
    Ha = ca.history_ring(204, N, 5, T)
    Hb = ca.history_ring(18, N, 6, T)
    assert Ha == (5, 5, 5) and Hb == (6, 9, 6)
    assert bank.key_causal(Ha) == bank.key_causal(Hb)
    assert bank.key_dihedral(Ha) != bank.key_dihedral(Hb)
    assert bank.key_full(Ha) != bank.key_full(Hb)
    # the connecting automorphism is a genuine non-geometric shear
    found = None
    for seq in bank.causal_data["sequences"]:
        cand = tuple(bank.causal_data["tables"][t][Ha[k]] for k, t in enumerate(seq))
        if cand == Hb:
            found = seq
    assert found is not None
    perms = [bank.causal_data["perms"][t] for t in found]
    assert perms[0] == perms[2] and perms[0] != perms[1]


def test_patch_volume_duration_witness():
    k1 = ca.patch_events(ca.history_ring(204, 4, 0, 4), 4)
    k2 = ca.patch_events(ca.history_ring(204, 6, 0, 3), 6)
    assert k1 == k2
    assert sum(k1) == 12
    # different event totals never merge
    k3 = ca.patch_events(ca.history_ring(204, 4, 0, 3), 4)
    assert k1 != k3


def test_kmer_and_debruijn():
    S1 = ca.de_bruijn_binary(5)
    S2 = ((1 << 32) - 1) ^ S1
    assert ca.cyclic_kmer_counts(S1, 32, 5) == tuple([1] * 32)
    assert ca.cyclic_kmer_counts(S2, 32, 5) == tuple([1] * 32)
    assert ca.necklace_canon(S1, 32) != ca.necklace_canon(S2, 32)
    # within N<=14, radius-1 spectra determine the necklace up to dihedral
    for N in (6, 7, 8):
        by_vec = {}
        for x in range(1 << N):
            by_vec.setdefault(ca.cyclic_kmer_counts(x, N, 3), set()).add(
                ca.necklace_canon(x, N))
        assert all(len(v) == 1 for v in by_vec.values())


def test_line_ring_causal_separation():
    T = 3
    rb = channels.RingChannelBank(4, T)
    lb = channels.LineChannelBank(4, T)
    u1 = universes.universe(204, 4, 0, T)
    u2 = universes.universe(204, 4, 0, T, geom="line")
    assert rb.key_causal(universes.history(u1)) != lb.key_causal(universes.history(u2))
    # but the scrambled-coordinate channel merges them (not a causal observation)
    assert rb.key_scramble(universes.history(u1)) == lb.key_scramble(universes.history(u2))
    # and within the ring geometry, quiescent rules all merge under causal
    keys = {rb.key_causal(ca.history_ring(r, 4, 0, T)) for r in range(256) if not (r & 1)}
    assert len(keys) == 1


def test_refinement_and_census_consistency():
    N, T = 5, 4  # small census for speed
    bank = channels.RingChannelBank(N, T)
    space = universes.ring_space(N, T, rules=range(0, 256, 4), x0s=range(0, 32, 3))
    for fine, coarse in [("full", "dihedral"), ("dihedral", "causal"),
                         ("causal", "patch"), ("layersample", "samplemultiset")]:
        ok, _ = inference.refinement_check(space, bank, fine, coarse)
        assert ok, (fine, coarse)
    # mirror universes merge under dihedral
    u1 = universes.universe(30, N, 0b101, T)
    u2 = universes.universe(ca.rule_mirror(30), N, ca.permute(0b101, ca.reflect_perm(N), N), T)
    assert bank.key_dihedral(universes.history(u1)) == bank.key_dihedral(universes.history(u2))


def test_adversarial_mutations():
    N, T = 6, 4
    bank = channels.RingChannelBank(N, T)
    # non-occurring word: all channels blind
    u = universes.universe(204, N, 0, T)
    base = bank.keys_all(universes.history(u))
    for w in range(1, 8):
        mutant = universes.universe(204 | (1 << w), N, 0, T)
        assert bank.keys_all(universes.history(mutant)) == base
    # occurring word: labeled history must change
    u2 = universes.universe(204, N, 0b1000, T)
    H = universes.history(u2)
    assert 0 in ca.history_words(H, N)
    mutant = universes.universe(205, N, 0b1000, T)
    assert universes.history(mutant) != H
    # corrupted (unbalanced) patch vector has no realizing universe
    classes = inference.census([u], bank, "patch")
    assert inference.candidates(classes, tuple([0] * 15 + [1])) == []


def test_out_of_space_detection():
    N, T = 6, 4
    R2 = ca.comp_rule_r2(30)
    Hc = universes.history(universes.universe(R2, N, 32, T, radius=2))
    assert ca.rules_consistent_with_history(Hc, N) == []
    Hi = universes.history(universes.universe(204, N, 0, T))
    got = ca.rules_consistent_with_history(Hi, N)
    assert 204 in got and 51 in got and len(got) == 128


def test_blinded_trial_soundness_small():
    exp1 = experiments.exp1_multichannel(claims := [])
    res = experiments.exp9_trials(exp1, claims)
    for ch, info in res["channels"].items():
        assert info["sound"] == info["trials"], ch


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in tests:
        fn()
        print(f"ok  {fn.__name__}")
    print(f"{len(tests)} tests passed")


if __name__ == "__main__":
    main()
