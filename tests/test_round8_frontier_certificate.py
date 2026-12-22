"""Selected Round-8 frontier certificate check for goal mxyg3lem-z1tb6w."""

from pathlib import Path

from experiments.round8_goal.certificates import verify_certificate

ROOT = Path(__file__).resolve().parents[1]
CERT = "experiments/round8_additive_bounds/proof_certificate.json"


def test_selected_frontier_certificate_complete():
    report = verify_certificate(
        ROOT,
        CERT,
        expected_goal_id="mxyg3lem-z1tb6w",
        allowed_tracks=("A",),
        allowed_statuses=("proved",),
    )
    assert report["complete"] is True, report["reasons"]
    assert report["track"] == "A"
    assert report["status"] == "proved"
    assert report["result_kind"] == "reduction"
    assert report["adversarial_lane"] == "round8-a5-additive-adv"
    assert report["source_lane"] == "round8-s1-source-audit"
    assert report["novelty"] == "partially_novel"
    assert report["reasons"] == []
