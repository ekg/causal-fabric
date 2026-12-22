#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mode="${1:---quick}"

run_quick() {
  python3 seed.py
  python3 -m pytest -q tests
  (cd proofs/lean && lake build)
  python3 tools/verify_manifests.py
}

run_full() {
  run_quick
  python3 -m experiments.reference.fixture
  python3 -m experiments.geometry.run_checks >/tmp/causal_fabric_geometry.json
  python3 -m experiments.geometry.run_round2_checks >/tmp/causal_fabric_geometry_r2.json
  python3 experiments/transducer/run_experiments.py >/tmp/causal_fabric_transducer.log
  python3 -m experiments.observability.run_experiments --json experiments/observability/results.json >/tmp/causal_fabric_obs.log
  python3 -m experiments.composition.run_all >/tmp/causal_fabric_composition.log
  python3 -m experiments.matroids.enumeration --out experiments/matroids/enumeration_summary.json >/tmp/causal_fabric_matroids.log
  python3 -m experiments.ring_atlas --mode all --workers 16 >/tmp/causal_fabric_ring_atlas.log
  python3 experiments/adversarial/run_adversarial.py >/tmp/causal_fabric_adversarial.log
  python3 experiments/adversarial/run_round2.py >/tmp/causal_fabric_adversarial_r2.log
  python3 experiments/frames/run_frames.py --full >/tmp/causal_fabric_frames.log
  python3 -m experiments.contextual_theory.checker >/tmp/causal_fabric_contextual_theory.log
  python3 -m experiments.contextual_ca.run_all >/tmp/causal_fabric_contextual_ca.log
  python3 -m experiments.contextual_tensor.run_checks >/tmp/causal_fabric_contextual_tensor.log
  python3 -m experiments.contextual_tensor.search --full-exact >/tmp/causal_fabric_contextual_tensor_search.log
  python3 -m experiments.contextual_control.run_experiments --json experiments/contextual_control/results.json >/tmp/causal_fabric_contextual_control.log
  python3 -m experiments.contextual_composition.run_all >/tmp/causal_fabric_contextual_composition.log
  python3 -m experiments.contextual_adversarial.run_all >/tmp/causal_fabric_contextual_adversarial.log
  python3 -m experiments.contextual_bridge.run_experiments >/tmp/causal_fabric_contextual_bridge.log
  python3 -m experiments.contextual_use.run_benchmark >/tmp/causal_fabric_contextual_use.log
  python3 -m experiments.context4_collapse.checker >/tmp/causal_fabric_context4_collapse.log
  python3 -m experiments.context4_partial.run_all >/tmp/causal_fabric_context4_partial.log
  python3 -m experiments.context4_ca_partial.run_all >/tmp/causal_fabric_context4_ca_partial.log
  python3 -m experiments.context4_scan.run_checks >/tmp/causal_fabric_context4_scan.log
  python3 -m experiments.context4_tensor.run_checks >/tmp/causal_fabric_context4_tensor.log
  python3 -m experiments.context4_composition.run_all >/tmp/causal_fabric_context4_composition.log
  python3 -m experiments.context4_adversarial.run_all >/tmp/causal_fabric_context4_adversarial.log
  python3 -m experiments.context4_use.run_benchmark >/tmp/causal_fabric_context4_use.log
  python3 tools/verify_manifests.py
  python3 tools/build_claims.py
}

case "$mode" in
  --quick) run_quick ;;
  --full) run_full ;;
  *) echo "usage: $0 [--quick|--full]" >&2; exit 2 ;;
esac
