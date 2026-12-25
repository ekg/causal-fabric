from experiments.round23_adversarial_audit import core, sections

def test_adversarial_audit():
    r = sections.check_all()
    assert r["passed"], r["row"]
    row = r["row"]
    assert row["hygiene_manifests"]["ok"]
    assert row["independent_recomputations"]["ok"]
    assert row["independent_recomputations"]["separation_11_classes"] == 8
    assert row["independent_recomputations"]["zy_functional"] == "-1"
    assert row["scope_cross_lane"]["root_claims_rows_preserved"] == 5612
    assert row["discrepancy_ledger"]["ok"]
