"""Lane-local tests for round18_ca_nonlinear4 (R18CNL4-)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round18_ca_nonlinear4 import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_ca_nonlinear4"


def _results():
    return json.loads((LANE / "data" / "results.json").read_text(encoding="utf-8"))


def test_results_summary_green():
    res = _results()
    s = res["summary"]
    assert s["check_count"] == 10
    assert s["checks_passed"] == 10
    assert s["all_checks_passed"] is True
    for cid, payload in res["checks"].items():
        assert payload.get("all_ok") is True, cid


def test_manifest_hashes_match():
    man = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))
    blob = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(blob).hexdigest() == man["results_sha256"]
    assert len(blob) == man["results_bytes"]
    for rel, digest in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel
    assert man["lane"] == "round18_ca_nonlinear4"
    assert man["prefix"] == "R18CNL4-"
    assert man["claim_count"] == 8
    assert man["all_checks_passed"] is True


def test_no_floats_in_results():
    txt = (LANE / "data" / "results.json").read_text(encoding="utf-8")

    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        else:
            assert not isinstance(o, float)

    walk(json.loads(txt))
    assert "NaN" not in txt and "Infinity" not in txt
    assert sections.ast_contract_scan() == []


def test_claims_file_parses():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t")[0] == "id"
    rows = [l for l in lines if l.startswith("R18CNL4-")]
    assert len(rows) == 8
    ids = [l.split("\t")[0] for l in rows]
    assert ids == ["R18CNL4-%02d" % i for i in range(1, 9)]
    for l in rows:
        assert len(l.split("\t")) == 9


def test_profile_formula_spot():
    # all width-1 rules on offsets [0,1]
    for t in range(16):
        tt = tuple((t >> i) & 1 for i in range(4))
        q1, _ = core.mealy_q(0, 1, tt)
        q2, _ = core.profile_q(0, 1, tt)
        assert q1 == q2
    # past-window counterexample reproduced from own code
    and_tt = core.rule_from_fn(1, lambda z0, z1: z0 & z1)
    assert core.mealy_q(-2, -1, and_tt)[0] == 3
    assert core.profile_q(-2, -1, and_tt)[0] == 3


def test_symmetric_attainment_small():
    # W = 3: exactly 16 of 30 non-constant symmetric rules attain 2^3
    W = 3
    attain = 0
    for mask in range(1 << (W + 2)):
        F = [(mask >> k) & 1 for k in range(W + 2)]
        if len(set(F)) == 1:
            continue
        q = core.sym_path_count(W, F)
        assert q == core.mealy_q(0, W, core.symmetric_tt(W, F))[0]
        if q == (1 << W):
            assert not core.has_three_consecutive_equal(F)
            attain += 1
        else:
            assert core.has_three_consecutive_equal(F)
    assert attain == 16 == 2 * core.fibonacci(6)[5]


def test_threshold_closed_form_spot():
    for W in range(1, 8):
        for theta in range(1, W + 2):
            F = core.threshold_F(W, theta)
            assert core.threshold_closed(W, theta) == core.sym_path_count(W, F)
            if W <= 5:
                assert core.threshold_closed(W, theta) == core.mealy_q(
                    0, W, core.symmetric_tt(W, F))[0]
    assert core.threshold_closed(4, 3) == 14
    assert core.threshold_closed(7, 4) == 91


def test_and_shift_linear_memory():
    for W in range(1, 6):
        assert core.mealy_q(0, W, core.and_shift_tt(W))[0] == W + 1
        assert core.mealy_q(0, W, core.or_shift_tt(W))[0] == W + 1
    # ANF degree of the AND-shift rule is W
    for W in range(1, 5):
        assert sections._anf_degree(W, core.and_shift_tt(W)) == W


def test_class_a_closure_and_submultiplicativity():
    t2 = core.and_shift_tt(2)
    t3 = core.and_shift_tt(3)
    comp = core.compose(2, t2, 3, t3)
    W = 5
    # comp is class A: comp(z) xor z_W is independent of z_W
    for idx in range(1 << (W + 1)):
        z = [(idx >> (W - j)) & 1 for j in range(W + 1)]
        z0 = list(z)
        z0[W] ^= 1
        assert (core.tt_eval(W, comp, z) ^ z[W]) == (
            core.tt_eval(W, comp, z0) ^ z0[W])
    q2 = core.mealy_q(0, 2, t2)[0]
    q3 = core.mealy_q(0, 3, t3)[0]
    qc = core.mealy_q(0, W, comp)[0]
    assert q2 == 3 and q3 == 4 and qc == 8 < q2 * q3


def test_exact_arithmetic_contract():
    for name in ("core.py", "sections.py", "run_all.py"):
        src = (LANE / name).read_text(encoding="utf-8")
        assert "float(" not in src, name
    findings = sections.ast_contract_scan()
    assert findings == []
