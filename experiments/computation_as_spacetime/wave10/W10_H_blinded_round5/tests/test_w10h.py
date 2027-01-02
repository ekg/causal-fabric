"""Stdlib deterministic tests for W10-H turnover-assembly blinded experiment.

Run: python3 -m pytest -q  (from this lab directory)
or:  python3 -I tests/test_w10h.py
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import generator  # noqa: E402
import observer  # noqa: E402


def _canonical(edges, sym, n, focus):
    preds, _ = generator.adjacency(edges, n)
    events = [{"id": u, "preds": list(preds[u]), "sym": sym[u]}
              for u in range(n)]
    return {"format": generator.PUBLIC_FABRIC_FORMAT,
            "focus_id": focus, "events": events}


def _variants(idx):
    tail_len = generator.tail_len_for_index(idx)
    seed = generator.source_seed_text("dev", idx)
    base = generator.build_universe(seed, tail_len)
    n = base["n"]
    sym = base["sym"]
    ec = base["edges"]
    ex = generator.class_X_edges(base)
    em = generator.class_M_edges(base, seed)
    sd = generator.class_D_symbols(base, seed)
    return base, n, sym, ec, ex, em, sd


def test_source_invariants_and_truth_flip():
    for idx in (0, 1, 2, 5, 11):
        base, n, sym, ec, ex, em, sd = _variants(idx)
        generator.validate_source(base, ec, ex, em, sd,
                                  generator.source_seed_text("dev", idx))
        assert generator.truth_predicate(ec, sym, generator.FOCUS, n) is True
        assert generator.truth_predicate(ex, sym, generator.FOCUS, n) is False
        assert generator.truth_predicate(ex, sym, generator.SHADOW, n) is True


def test_full_walk_and_motif_census_identity():
    base, n, sym, ec, ex, em, sd = _variants(3)
    assert generator.walk_census(ec, sym, n) == generator.walk_census(ex, sym, n)
    assert generator.walk_census(ec, sym, n) == generator.walk_census(em, sym, n)
    assert generator.p2_census(ec, sym, n) == generator.p2_census(ex, sym, n)
    assert generator.star_census(ec, sym, n) == generator.star_census(ex, sym, n)
    assert generator.edge_type_census(ec, sym) != generator.edge_type_census(ec, sd)


def test_wl_distinguishes_and_anchor_layers_equal():
    base, n, sym, ec, ex, em, sd = _variants(4)
    ok, it, _ = generator.wl_distinguishes(ec, sym, n, ex, sym, n)
    assert ok is True
    oc = _canonical(ec, sym, n, generator.FOCUS)
    ox = _canonical(ex, sym, n, generator.FOCUS)
    fc = observer.compute_features(oc)
    fx = observer.compute_features(ox)
    # unrooted, ancestor-only and anchor blocks are exactly identical C vs X
    for kind in ("U", "C1", "C2", "F", "A", "P_anc"):
        assert fc[kind] == fx[kind], kind
    # turnover-aware block differs (out-of-past decay successor type)
    assert fc["T_turn"] != fx["T_turn"]


def test_public_id_and_bundle_determinism():
    salt = "00112233445566778899aabbccddeeff"
    pub1, tr1 = generator.build_split("dev", salt)
    pub2, tr2 = generator.build_split("dev", salt)
    assert pub1 == pub2 and tr1 == tr2
    assert "00112233445566778899aabbccddeeff" not in str(pub1)
    for ex in pub1["examples"]:
        assert set(ex.keys()) == {"public_id", "fabric"}
        assert set(ex["fabric"].keys()) == {"format", "focus_id", "events"}
        for ev in ex["fabric"]["events"]:
            assert set(ev.keys()) == {"id", "preds", "sym"}


if __name__ == "__main__":
    test_source_invariants_and_truth_flip()
    test_full_walk_and_motif_census_identity()
    test_wl_distinguishes_and_anchor_layers_equal()
    test_public_id_and_bundle_determinism()
    print("W10-H tests passed")
