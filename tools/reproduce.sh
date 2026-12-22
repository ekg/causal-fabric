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
  python3 tools/verify_manifests.py
  python3 tools/build_claims.py
}

case "$mode" in
  --quick) run_quick ;;
  --full) run_full ;;
  *) echo "usage: $0 [--quick|--full]" >&2; exit 2 ;;
esac
