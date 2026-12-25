from experiments.round23_adversarial_audit import core, sections

def test_adversarial_audit():
    r = sections.check_all()
    assert r["passed"], r["row"]
    row = r["row"]
    assert row["hygiene_manifests"]["ok"]
    assert row["independent_recomputations"]["ok"]
    assert row["independent_recomputations"]["separation_11_classes"] == 8
    assert row["independent_recomputations"]["zy_functional"] == "-1"
    assert row["scope_cross_lane"]["root_claims_rows_preserved"] == 5655
    assert row["discrepancy_ledger"]["ok"]
    assert row["scope_cross_lane"]["root_historical_rows_preserved"] == 5612
    assert "unconditional linear Ingleton" in row["scope_cross_lane"]["scope_note"]
    assert any(e["id"] == "D-R23-06" for e in row["discrepancy_ledger"]["entries"])
    assert any(e["id"] == "D-R23-07" and e["status"] == "resolved"
               for e in row["discrepancy_ledger"]["entries"])
