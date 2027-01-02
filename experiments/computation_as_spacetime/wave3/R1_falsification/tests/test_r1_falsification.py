"""Tests for Wave-3 R1 generativity falsification suite (DEV seeds only)."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import generator  # noqa: E402
import observer  # noqa: E402

RESULTS = HERE / "results.json"
PREREG = HERE / "PREREGISTRATION.md"


def _dev_seed(fam, i=1):
    h = hashlib.sha256(f"WAVE3_R1_DEV|{fam}|{i}".encode()).hexdigest()
    return int(h[:16], 16)


def test_public_schema_has_no_forbidden_metadata():
    for fam in generator.FAMILIES:
        pub, truth = generator.generate(fam, _dev_seed(fam))
        assert not generator.contains_forbidden_public_metadata(pub), fam
        assert set(pub) == {"format", "probe_words", "modules"}
        for m in pub["modules"]:
            assert set(m) == {"id", "parents", "gate", "output"}


def test_observer_does_not_import_generator_or_truth():
    src = (HERE / "observer.py").read_text()
    assert "import generator" not in src
    assert "from generator" not in src


def test_generation_deterministic_and_seed_sensitive():
    pub1, _ = generator.generate("POS-C8", _dev_seed("POS-C8", 1))
    pub2, _ = generator.generate("POS-C8", _dev_seed("POS-C8", 1))
    assert pub1 == pub2
    pub3, _ = generator.generate("POS-C8", _dev_seed("POS-C8", 2))
    assert pub1 != pub3


def test_exact_cycle_and_duplication_heights():
    cyc, _ = generator.generate("NEG-CYC", _dev_seed("NEG-CYC"))
    obs = observer.observe(cyc)
    assert obs["h_by_H"]["12"] == 1 and obs["N_types12"] == 2
    assert not obs["composite"]

    dup, _ = generator.generate("NEG-DUP", _dev_seed("NEG-DUP"))
    obs = observer.observe(dup)
    assert obs["h_by_H"]["12"] == 0 and obs["N_types12"] == 1
    assert not obs["composite"]


def test_positives_pass_and_sterile_fail_on_dev_seeds():
    for fam in generator.POSITIVES:
        pub, _ = generator.generate(fam, _dev_seed(fam))
        assert observer.observe(pub)["composite"], fam
    for fam in generator.STERILE:
        pub, _ = generator.generate(fam, _dev_seed(fam))
        assert not observer.observe(pub)["composite"], fam


def test_finite_state_bound():
    pub, _ = generator.generate("NEG-FSM", _dev_seed("NEG-FSM"))
    obs = observer.observe(pub)
    for H, h in obs["h_by_H"].items():
        assert h <= obs["N_types_by_H"][H] + 1
    assert obs["slope"] <= 0.1


def test_gadget_disjoint_union_h_invariance():
    results = json.loads(RESULTS.read_text())
    for g, info in results["metrics"]["gadget_inflation"]["per_gadget"].items():
        assert info["disjoint_union_violations"] == [], g


def test_results_match_prereg_hash_and_report_misses():
    results = json.loads(RESULTS.read_text())
    sha = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    assert results["preregistration"]["sha256"] == sha
    assert results["blinding_checks"]["forbidden_metadata_violations"] == []
    assert results["metrics"]["n_examples"] == 12 * 40
    assert results["metrics"]["honest_misses"], "expected honest misses to be reported"
