from experiments.round23_separation_audit import core, sections

def test_independent_separation_audit():
    r = sections.check_independent_recompute()
    assert r["passed"], r
    row = r["row"]
    assert row["shannon"]["H_Y_scaled"] == 25
    assert row["shannon"]["H_msg_scaled"] == 10
    assert row["shannon"]["h_submod_checks"] == 8386560
    assert row["zy_certificate"]["final"] == row["zy_certificate"]["target"]
    assert row["operational"]["states"] == 2048
    assert row["operational"]["classes"] == 8
    assert row["operational"]["gap"] == "1/22"
