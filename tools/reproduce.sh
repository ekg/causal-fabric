#!/usr/bin/env bash
# Reproduce contract for causal-fabric.
#
#   --quick  seed fixture, parallel pytest suite, Lean build, manifest verify
#   --full   quick checks + regenerate all lane outputs, then verify manifests
#            and rebuild the integrated claim ledger
#
# Environment:
#   REPRO_JOBS   concurrent jobs for the parallel test runner and --full waves
#                (default: min(nproc, 16) for tests, min(nproc, 24) for waves)
set -euo pipefail
cd "$(dirname "$0")/.."
mode="${1:---quick}"

# Read one shell command per line on stdin and run up to $JOBS concurrently.
# Each command is expected to redirect its own output to a log file.
run_batch() {
  local jobs="${REPRO_JOBS:-$(nproc 2>/dev/null || echo 8)}"
  if [ "$jobs" -gt 24 ] 2>/dev/null; then jobs=24; fi
  xargs -P "$jobs" -d '\n' -I CMD bash -c 'CMD'
}

run_quick() {
  python3 seed.py
  python3 tools/run_tests_parallel.py
  (cd proofs/lean && lake build)
  (cd proofs/lean && lake build NecessaryOrganization)
  python3 tools/check_necessary_organization_lean.py
  python3 tools/verify_manifests.py
}

run_full() {
  run_quick

  # ---- calibration prefix (sequential; shared fixtures consumed by many lanes)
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

  # ---- Round 3 (contextual): producers wave, then audits/aggregators
  run_batch <<'CMDS'
python3 -m experiments.contextual_theory.checker >/tmp/causal_fabric_contextual_theory.log
python3 -m experiments.contextual_ca.run_all >/tmp/causal_fabric_contextual_ca.log
python3 -m experiments.contextual_tensor.run_checks >/tmp/causal_fabric_contextual_tensor.log && python3 -m experiments.contextual_tensor.search --full-exact >/tmp/causal_fabric_contextual_tensor_search.log
python3 -m experiments.contextual_control.run_experiments --json experiments/contextual_control/results.json >/tmp/causal_fabric_contextual_control.log
python3 -m experiments.contextual_composition.run_all >/tmp/causal_fabric_contextual_composition.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.contextual_adversarial.run_all >/tmp/causal_fabric_contextual_adversarial.log
python3 -m experiments.contextual_bridge.run_experiments >/tmp/causal_fabric_contextual_bridge.log
python3 -m experiments.contextual_use.run_benchmark >/tmp/causal_fabric_contextual_use.log
CMDS

  # ---- Round 4 (context4): producers wave, then audits/use
  run_batch <<'CMDS'
python3 -m experiments.context4_collapse.checker >/tmp/causal_fabric_context4_collapse.log
python3 -m experiments.context4_partial.run_all >/tmp/causal_fabric_context4_partial.log
python3 -m experiments.context4_ca_partial.run_all >/tmp/causal_fabric_context4_ca_partial.log
python3 -m experiments.context4_scan.run_checks >/tmp/causal_fabric_context4_scan.log
python3 -m experiments.context4_tensor.run_checks >/tmp/causal_fabric_context4_tensor.log
python3 -m experiments.context4_composition.run_all >/tmp/causal_fabric_context4_composition.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.context4_adversarial.run_all >/tmp/causal_fabric_context4_adversarial.log
python3 -m experiments.context4_use.run_benchmark >/tmp/causal_fabric_context4_use.log
CMDS

  # ---- Round 5 / 5B: lane producers + 5B lanes, then round5 adversarial audit
  run_batch <<'CMDS'
python3 -m experiments.round5_amortized_theory.run_all >/tmp/causal_fabric_round5_amortized.log
python3 -m experiments.round5_shared_program.run_benchmark >/tmp/causal_fabric_round5_shared.log
python3 -m experiments.round5_boundary_theory.checker >/tmp/causal_fabric_round5_boundary_theory.log
python3 -m experiments.round5_boundary_ca.run_all >/tmp/causal_fabric_round5_boundary_ca.log
python3 -m experiments.round5_hierarchy_theory.run_all >/tmp/causal_fabric_round5_hierarchy_theory.log
PYTHONPATH=. python3 -m experiments.round5_hierarchy_bench.run_benchmark >/tmp/causal_fabric_round5_hierarchy_bench.log
python3 -m experiments.round5_use.run_benchmark >/tmp/causal_fabric_round5_use.log
python3 -m experiments.r5b_predictors.run_all >/tmp/causal_fabric_r5b_predictors.log
python3 -m experiments.r5b_partition.run_checks >/tmp/causal_fabric_r5b_partition.log
python3 -m experiments.r5b_approx.run_all >/tmp/causal_fabric_r5b_approx.log
python3 -m experiments.r5b_unknown_env.run_all >/tmp/causal_fabric_r5b_unknown.log
python3 -m experiments.r5b_lower_bounds.run_all >/tmp/causal_fabric_r5b_lower.log
python3 experiments/r5b_causal_stochastic/run_experiments.py --exhaustive-denominator 2 >/tmp/causal_fabric_r5b_causal.log
python3 -m experiments.r5b_library.run_benchmark >/tmp/causal_fabric_r5b_library.log
python3 -m experiments.r5b_grammar_infer.run_all >/tmp/causal_fabric_r5b_grammar.log
python3 -m experiments.r5b_incompressibility.run_scan --mode full --workers 32 >/tmp/causal_fabric_r5b_incompress.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round5_adversarial.run_all >/tmp/causal_fabric_round5_adversarial.log
CMDS

  # ---- Round 6: producers wave, then adversarial audit
  run_batch <<'CMDS'
python3 -m experiments.round6_invariant.run_all >/tmp/causal_fabric_round6_invariant.log
python3 -m experiments.round6_feedback_bounds.run_all >/tmp/causal_fabric_round6_feedback.log
python3 -m experiments.round6_predictors.run_all >/tmp/causal_fabric_round6_predictors.log
python3 -m experiments.round6_partitions.run_checks >/tmp/causal_fabric_round6_partitions.log
python3 -m experiments.round6_linear_grammar.run_all >/tmp/causal_fabric_round6_linear_grammar.log
python3 -m experiments.round6_query_bounds.run_all >/tmp/causal_fabric_round6_query_bounds.log
python3 -m experiments.round6_library_hardness.run_benchmark >/tmp/causal_fabric_round6_library.log
python3 -m experiments.round6_approx_cascade.run_all >/tmp/causal_fabric_round6_approx.log
python3 experiments/round6_causal_generator/run_experiments.py >/tmp/causal_fabric_round6_causal.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round6_adversarial.run_all >/tmp/causal_fabric_round6_adversarial.log
CMDS

  # ---- Round 7 / 7B: producers wave, then adversarial / bench / goal aggregation
  run_batch <<'CMDS'
python3 -m experiments.round7_clockfree_theory.run_all >/tmp/causal_fabric_round7_clockfree_theory.log
python3 -m experiments.round7_clockfree_models.run_all >/tmp/causal_fabric_round7_clockfree_models.log
python3 -m experiments.round7_compressed_theory.run_all >/tmp/causal_fabric_round7_compressed_theory.log
python3 -m experiments.round7_slp_algorithms.run_all >/tmp/causal_fabric_round7_slp_algorithms.log
python3 -m experiments.round7_nonlinear_screen.run_all >/tmp/causal_fabric_round7_nonlinear_screen.log
python3 -m experiments.round7_hardness.run_all >/tmp/causal_fabric_round7_hardness.log
python3 -m experiments.round7_goal_bench.run_all >/tmp/causal_fabric_round7_goal_bench.log
python3 -m experiments.round7b_async.run_experiments >/tmp/causal_fabric_round7b_async.log
python3 -m experiments.round7b_observe.run_experiments >/tmp/causal_fabric_round7b_observe.log
python3 -m experiments.round7b_clock_cost.run_all >/tmp/causal_fabric_round7b_clock_cost.log
python3 -m experiments.round7b_nonlinear_algebra.run_all >/tmp/causal_fabric_round7b_nonlinear_algebra.log
python3 -m experiments.round7b_slp_bounds.run_all >/tmp/causal_fabric_round7b_slp_bounds.log
python3 -m experiments.round7b_nonlinear_families.run_all >/tmp/causal_fabric_round7b_nonlinear_families.log
python3 -m experiments.round7b_hardness.run_all >/tmp/causal_fabric_round7b_hardness.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round7_adversarial.run_all >/tmp/causal_fabric_round7_adversarial.log
python3 -m experiments.round7b_bench.run_all >/tmp/causal_fabric_round7b_bench.log
python3 -m experiments.round7b_goals.run_all >/tmp/causal_fabric_round7b_goals.log
CMDS

  # ---- Round 8: producers; adversarial target lanes; global audit; goal evaluator
  run_batch <<'CMDS'
python3 -m experiments.round8_additive_theory.run_all >/tmp/causal_fabric_round8_additive_theory.log
python3 -m experiments.round8_additive_algos.run_all >/tmp/causal_fabric_round8_additive_algos.log
python3 -m experiments.round8_additive_bounds.run_all >/tmp/causal_fabric_round8_additive_bounds.log
python3 -m experiments.round8_additive_boundary.run_all >/tmp/causal_fabric_round8_additive_boundary.log
python3 -m experiments.round8_rule110_h1.run_all >/tmp/causal_fabric_round8_rule110_h1.log
python3 -m experiments.round8_rule110_gadgets.run_all >/tmp/causal_fabric_round8_rule110_gadgets.log
python3 -m experiments.round8_nonlinear_hardness.run_all >/tmp/causal_fabric_round8_nonlinear_hardness.log
python3 -m experiments.round8_partial_feedback.run_all >/tmp/causal_fabric_round8_partial_feedback.log
python3 -m experiments.round8_partial_models.run_all >/tmp/causal_fabric_round8_partial_models.log
python3 -m experiments.round8_bench.run_all >/tmp/causal_fabric_round8_bench.log
python3 -m experiments.round8_bridge.run_all >/tmp/causal_fabric_round8_bridge.log
python3 -m experiments.round8_certcheck.run_all >/tmp/causal_fabric_round8_certcheck.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round8_additive_adv.run_all >/tmp/causal_fabric_round8_additive_adv.log
python3 -m experiments.round8_rule110_adv.run_all >/tmp/causal_fabric_round8_rule110_adv.log
python3 -m experiments.round8_partial_adv.run_all >/tmp/causal_fabric_round8_partial_adv.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round8_global_adv.run_all >/tmp/causal_fabric_round8_global_adv.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round8_goal.run_all >/tmp/causal_fabric_round8_goal.log
CMDS

  # ---- Round 9: coordinator baseline, producer lanes, then adversarial/reader lanes
  python3 -m experiments.round9_coord_horizon.run_all >/tmp/causal_fabric_round9_coord_horizon.log
  run_batch <<'CMDS'
python3 -m experiments.round9_renorm_model.run_all >/tmp/causal_fabric_round9_renorm_model.log
python3 -m experiments.round9_renorm_compose.run_all >/tmp/causal_fabric_round9_renorm_compose.log
python3 -m experiments.round9_renorm_additive.run_all >/tmp/causal_fabric_round9_renorm_additive.log
python3 -m experiments.round9_renorm_nonlinear.run_all >/tmp/causal_fabric_round9_renorm_nonlinear.log
python3 -m experiments.round9_renorm_frame.run_all >/tmp/causal_fabric_round9_renorm_frame.log
python3 -m experiments.round9_object_theory.run_all >/tmp/causal_fabric_round9_object_theory.log
python3 -m experiments.round9_object_rule110.run_all >/tmp/causal_fabric_round9_object_rule110.log
python3 -m experiments.round9_object_rule184.run_all >/tmp/causal_fabric_round9_object_rule184.log
python3 -m experiments.round9_renorm_bench.run_all >/tmp/causal_fabric_round9_renorm_bench.log
python3 -m experiments.round9_renorm_horizon.run_all >/tmp/causal_fabric_round9_renorm_horizon.log
python3 -m experiments.round9_renorm_geometry.run_all >/tmp/causal_fabric_round9_renorm_geometry.log
python3 -m experiments.round9_renorm_natural_boundaries.run_all >/tmp/causal_fabric_round9_renorm_natural_boundaries.log
python3 -m experiments.round9_renorm_selfsimilar.run_all >/tmp/causal_fabric_round9_renorm_selfsimilar.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round9_object_rule54.run_all >/tmp/causal_fabric_round9_object_rule54.log
python3 -m experiments.round9_object_intervention.run_all >/tmp/causal_fabric_round9_object_intervention.log
python3 -m experiments.round9_renorm_spec_adv.run_all >/tmp/causal_fabric_round9_renorm_spec_adv.log
python3 -m experiments.round9_renorm_adv.run_all >/tmp/causal_fabric_round9_renorm_adv.log
python3 -m experiments.round9_object_adv.run_all >/tmp/causal_fabric_round9_object_adv.log
CMDS

  # ---- Round 10: QCA / quantum / special-relativity programme (producers, then replications/audits)
  run_batch <<'CMDS'
python3 -m experiments.round10_qca_model.run_all >/tmp/causal_fabric_round10_qca_model.log
python3 -m experiments.round10_qca_nosignal.run_all >/tmp/causal_fabric_round10_qca_nosignal.log
python3 -m experiments.round10_sr_discrete_boost.run_all >/tmp/causal_fabric_round10_sr_discrete_boost.log
python3 -m experiments.round10_sr_continuum_limit.run_all >/tmp/causal_fabric_round10_sr_continuum_limit.log
python3 -m experiments.round10_qca_dirac.run_all >/tmp/causal_fabric_round10_qca_dirac.log
python3 -m experiments.round10_qca_doubling.run_all >/tmp/causal_fabric_round10_qca_doubling.log
python3 -m experiments.round10_qm_hilbert_born.run_all >/tmp/causal_fabric_round10_qm_hilbert_born.log
python3 -m experiments.round10_qm_stabilizer_clifford.run_all >/tmp/causal_fabric_round10_qm_stabilizer_clifford.log
python3 -m experiments.round10_qca_entanglement_geometry.run_all >/tmp/causal_fabric_round10_qca_entanglement_geometry.log
python3 -m experiments.round10_relativistic_objects.run_all >/tmp/causal_fabric_round10_relativistic_objects.log
python3 -m experiments.round10_qca_bench.run_all >/tmp/causal_fabric_round10_qca_bench.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round10_sr_adv.run_all >/tmp/causal_fabric_round10_sr_adv.log
python3 -m experiments.round10_qm_adv.run_all >/tmp/causal_fabric_round10_qm_adv.log
python3 -m experiments.round10_spec_adv.run_all >/tmp/causal_fabric_round10_spec_adv.log
CMDS

  # ---- Round 11: automatic particle physics from classical CA rules (staged waves)
  run_batch <<'CMDS'
python3 -m experiments.round11_vacuum_discovery.run_all >/tmp/causal_fabric_round11_vacuum_discovery.log
python3 -m experiments.round11_object_discovery.run_all >/tmp/causal_fabric_round11_object_discovery.log
python3 -m experiments.round11_rule110_catalog.run_all >/tmp/causal_fabric_round11_rule110_catalog.log
python3 -m experiments.round11_collisions.run_all >/tmp/causal_fabric_round11_collisions.log
python3 -m experiments.round11_intrinsic_boundaries.run_all >/tmp/causal_fabric_round11_intrinsic_boundaries.log
python3 -m experiments.round11_bench.run_all >/tmp/causal_fabric_round11_bench.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round11_conserved.run_all >/tmp/causal_fabric_round11_conserved.log
python3 -m experiments.round11_simulator.run_all >/tmp/causal_fabric_round11_simulator.log
python3 -m experiments.round11_rule110_long.run_all >/tmp/causal_fabric_round11_rule110_long.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round11_adv.run_all >/tmp/causal_fabric_round11_adv.log
python3 -m experiments.round11_sim_intrinsic_adv.run_all >/tmp/causal_fabric_round11_sim_intrinsic_adv.log
python3 -m experiments.round11_spec_adv.run_all >/tmp/causal_fabric_round11_spec_adv.log
CMDS

  # ---- Round 12: iterated particle-ontology closure, sustained horizon, conservation, criteria
  run_batch <<'CMDS'
python3 -m experiments.round12_closure_model.run_all >/tmp/causal_fabric_round12_closure_model.log
python3 -m experiments.round12_rule110_closure.run_all >/tmp/causal_fabric_round12_rule110_closure.log
python3 -m experiments.round12_panel_closure.run_all >/tmp/causal_fabric_round12_panel_closure.log
python3 -m experiments.round12_bench.run_all >/tmp/causal_fabric_round12_bench.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round12_sustained.run_all >/tmp/causal_fabric_round12_sustained.log
python3 -m experiments.round12_conserved_bridge.run_all >/tmp/causal_fabric_round12_conserved_bridge.log
python3 -m experiments.round12_cybernetic.run_all >/tmp/causal_fabric_round12_cybernetic.log
python3 -m experiments.round12_hierarchy.run_all >/tmp/causal_fabric_round12_hierarchy.log
python3 -m experiments.round12_cycle.run_all >/tmp/causal_fabric_round12_cycle.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round12_adv.run_all >/tmp/causal_fabric_round12_adv.log
python3 -m experiments.round12_spec_adv.run_all >/tmp/causal_fabric_round12_spec_adv.log
CMDS

  # ---- Round 13: reference-free domains, morphisms, closure/chemistry, identifiability
  run_batch <<'CMDS'
python3 -m experiments.round13_refdom_formalism.run_all >/tmp/causal_fabric_round13_refdom_formalism.log
python3 -m experiments.round13_refdom_discovery.run_all >/tmp/causal_fabric_round13_refdom_discovery.log
python3 -m experiments.round13_closure_chemistry.run_all >/tmp/causal_fabric_round13_closure_chemistry.log
python3 -m experiments.round13_closure_theory.run_all >/tmp/causal_fabric_round13_closure_theory.log
python3 -m experiments.round13_topo_charges.run_all >/tmp/causal_fabric_round13_topo_charges.log
python3 -m experiments.round13_intrinsic_id.run_all >/tmp/causal_fabric_round13_intrinsic_id.log
python3 -m experiments.round13_bench.run_all >/tmp/causal_fabric_round13_bench.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round13_domain_sim.run_all >/tmp/causal_fabric_round13_domain_sim.log
python3 -m experiments.round13_cybernetics.run_all >/tmp/causal_fabric_round13_cybernetics.log
python3 -m experiments.round13_unified.run_all >/tmp/causal_fabric_round13_unified.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round13_adv.run_all >/tmp/causal_fabric_round13_adv.log
python3 -m experiments.round13_spec_adv.run_all >/tmp/causal_fabric_round13_spec_adv.log
CMDS

  # ---- Round 14: self-maintaining organizations in cellular spacetime (staged waves)
  run_batch <<'CMDS'
python3 -m experiments.round14_org_formalism.run_all >/tmp/causal_fabric_round14_org_formalism.log
python3 -m experiments.round14_org_discovery.run_all >/tmp/causal_fabric_round14_org_discovery.log
python3 -m experiments.round14_panel_org.run_all >/tmp/causal_fabric_round14_panel_org.log
python3 -m experiments.round14_bench.run_all >/tmp/causal_fabric_round14_bench.log
python3 -m experiments.round14_competitive_org.run_all >/tmp/causal_fabric_round14_competitive_org.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round14_perturbation.run_all >/tmp/causal_fabric_round14_perturbation.log
python3 -m experiments.round14_reproduction.run_all >/tmp/causal_fabric_round14_reproduction.log
python3 -m experiments.round14_sustained_org.run_all >/tmp/causal_fabric_round14_sustained_org.log
python3 -m experiments.round14_cybernetic.run_all >/tmp/causal_fabric_round14_cybernetic.log
python3 -m experiments.round14_competitive_hunt.run_all >/tmp/causal_fabric_round14_competitive_hunt.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round14_adv.run_all >/tmp/causal_fabric_round14_adv.log
python3 -m experiments.round14_spec_adv.run_all >/tmp/causal_fabric_round14_spec_adv.log
CMDS

  # ---- Round 15: endogenous homeostatic regulation / first thermostat (staged waves)
  run_batch <<'CMDS'
python3 -m experiments.round15_homeo_formalism.run_all >/tmp/causal_fabric_round15_homeo_formalism.log
python3 -m experiments.round15_rule54_thermostat.run_all >/tmp/causal_fabric_round15_rule54_thermostat.log
python3 -m experiments.round15_panel_homeostasis.run_all >/tmp/causal_fabric_round15_panel_homeostasis.log
python3 -m experiments.round15_minimal_conditions.run_all >/tmp/causal_fabric_round15_minimal_conditions.log
python3 -m experiments.round15_bench.run_all >/tmp/causal_fabric_round15_bench.log
python3 -m experiments.round15_competitive_thermostat.run_all >/tmp/causal_fabric_round15_competitive_thermostat.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round15_regulatory_mechanisms.run_all >/tmp/causal_fabric_round15_regulatory_mechanisms.log
python3 -m experiments.round15_sustained_homeostasis.run_all >/tmp/causal_fabric_round15_sustained_homeostasis.log
python3 -m experiments.round15_cybernetic.run_all >/tmp/causal_fabric_round15_cybernetic.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round15_adv.run_all >/tmp/causal_fabric_round15_adv.log
python3 -m experiments.round15_spec_adv.run_all >/tmp/causal_fabric_round15_spec_adv.log
CMDS

  # ---- Round 16: tensor geometry of intrinsic computational complexity (staged waves)
  run_batch <<'CMDS'
python3 -m experiments.round16_tensor_foundations.run_all >/tmp/causal_fabric_round16_tensor_foundations.log
python3 -m experiments.round16_euclidean_chart.run_all >/tmp/causal_fabric_round16_euclidean_chart.log
python3 -m experiments.round16_arithmetic_geom.run_all >/tmp/causal_fabric_round16_arithmetic_geom.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round16_ca_lab.run_all >/tmp/causal_fabric_round16_ca_lab.log
python3 -m experiments.round16_invariants.run_all >/tmp/causal_fabric_round16_invariants.log
python3 -m experiments.round16_inverse.run_all >/tmp/causal_fabric_round16_inverse.log
python3 -m experiments.round16_separations.run_all >/tmp/causal_fabric_round16_separations.log
python3 -m experiments.round16_competitive_discovery.run_all >/tmp/causal_fabric_round16_competitive_discovery.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round16_adv.run_all >/tmp/causal_fabric_round16_adv.log
python3 -m experiments.round16_spec_adv.run_all >/tmp/causal_fabric_round16_spec_adv.log
CMDS

  # ---- Round 17: beyond bipartite information (staged waves)
  run_batch <<'CMDS'
python3 -m experiments.round17_foundations.run_all >/tmp/causal_fabric_round17_foundations.log
python3 -m experiments.round17_diagonal.run_all >/tmp/causal_fabric_round17_diagonal.log
python3 -m experiments.round17_balanced.run_all >/tmp/causal_fabric_round17_balanced.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round17_cw.run_all >/tmp/causal_fabric_round17_cw.log
python3 -m experiments.round17_stabilizer.run_all >/tmp/causal_fabric_round17_stabilizer.log
python3 -m experiments.round17_isospectral.run_all >/tmp/causal_fabric_round17_isospectral.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round17_functionals.run_all >/tmp/causal_fabric_round17_functionals.log
python3 -m experiments.round17_inverse.run_all >/tmp/causal_fabric_round17_inverse.log
python3 -m experiments.round17_ca.run_all >/tmp/causal_fabric_round17_ca.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round17_uncond.run_all >/tmp/causal_fabric_round17_uncond.log
python3 -m experiments.round17_geoexist.run_all >/tmp/causal_fabric_round17_geoexist.log
python3 -m experiments.round17_higherdim.run_all >/tmp/causal_fabric_round17_higherdim.log
python3 -m experiments.round17_realize.run_all >/tmp/causal_fabric_round17_realize.log
python3 -m experiments.round17_fourparty.run_all >/tmp/causal_fabric_round17_fourparty.log
python3 -m experiments.round17_openai.run_all >/tmp/causal_fabric_round17_openai.log
python3 -m experiments.round17_spectral.run_all >/tmp/causal_fabric_round17_spectral.log
python3 -m experiments.round17_regular.run_all >/tmp/causal_fabric_round17_regular.log
python3 -m experiments.round17_balanced_adv.run_all >/tmp/causal_fabric_round17_balanced_adv.log
python3 -m experiments.round17_minfty_adv.run_all >/tmp/causal_fabric_round17_minfty_adv.log
python3 -m experiments.round17_spectral_adv2.run_all >/tmp/causal_fabric_round17_spectral_adv2.log
python3 -m experiments.round17_ca_level5.run_all >/tmp/causal_fabric_round17_ca_level5.log
python3 -m experiments.round17_fourparty_nonflat.run_all >/tmp/causal_fabric_round17_fourparty_nonflat.log
python3 -m experiments.round17_spectral_exotic.run_all >/tmp/causal_fabric_round17_spectral_exotic.log
python3 -m experiments.round17_exotic_regularized.run_all >/tmp/causal_fabric_round17_exotic_regularized.log
python3 -m experiments.round17_interval_subrank.run_all >/tmp/causal_fabric_round17_interval_subrank.log
python3 -m experiments.round17_endpoint_exact.run_all >/tmp/causal_fabric_round17_endpoint_exact.log
python3 -m experiments.round17_spectral_status.run_all >/tmp/causal_fabric_round17_spectral_status.log
python3 -m experiments.round17_ftilde_axioms.run_all >/tmp/causal_fabric_round17_ftilde_axioms.log
python3 -m experiments.round17_k4_subrank.run_all >/tmp/causal_fabric_round17_k4_subrank.log
python3 -m experiments.round17_ftilde_status.run_all >/tmp/causal_fabric_round17_ftilde_status.log
python3 -m experiments.round17_oa_subrank.run_all >/tmp/causal_fabric_round17_oa_subrank.log
python3 -m experiments.round17_tcsf.run_all >/tmp/causal_fabric_round17_tcsf.log
python3 -m experiments.round17_coherent.run_all >/tmp/causal_fabric_round17_coherent.log
python3 -m experiments.round17_pauli.run_all >/tmp/causal_fabric_round17_pauli.log
python3 -m experiments.round17_balcon.run_all >/tmp/causal_fabric_round17_balcon.log
python3 -m experiments.round17_tcsf_audit.run_all >/tmp/causal_fabric_round17_tcsf_audit.log
python3 -m experiments.round17_wave9_audit.run_all >/tmp/causal_fabric_round17_wave9_audit.log
python3 -m experiments.round18_heterodox.run_all >/tmp/causal_fabric_round18_heterodox.log
python3 -m experiments.round18_coherent_obstruction.run_all >/tmp/causal_fabric_round18_coherent_obstruction.log
python3 -m experiments.round18_algebraic_sep.run_all >/tmp/causal_fabric_round18_algebraic_sep.log
python3 -m experiments.round18_q2_proof.run_all >/tmp/causal_fabric_round18_q2_proof.log
python3 -m experiments.round18_q2_adv.run_all >/tmp/causal_fabric_round18_q2_adv.log
python3 -m experiments.round18_ca_spacetime.run_all >/tmp/causal_fabric_round18_ca_spacetime.log
python3 -m experiments.round18_mm_connection.run_all >/tmp/causal_fabric_round18_mm_connection.log
python3 -m experiments.round18_ca_bridge.run_all >/tmp/causal_fabric_round18_ca_bridge.log
python3 -m experiments.round18_q2_audit.run_all >/tmp/causal_fabric_round18_q2_audit.log
python3 -m experiments.round18_coherent_construction.run_all >/tmp/causal_fabric_round18_coherent_construction.log
python3 -m experiments.round18_gauge_reformulation.run_all >/tmp/causal_fabric_round18_gauge_reformulation.log
python3 -m experiments.round18_spectral_frontier.run_all >/tmp/causal_fabric_round18_spectral_frontier.log
python3 -m experiments.round18_geometry_monotones.run_all >/tmp/causal_fabric_round18_geometry_monotones.log
python3 -m experiments.round18_geometry_compression.run_all >/tmp/causal_fabric_round18_geometry_compression.log
python3 -m experiments.round18_wave1_audit.run_all >/tmp/causal_fabric_round18_wave1_audit.log
python3 -m experiments.round18_heterodox2.run_all >/tmp/causal_fabric_round18_heterodox2.log
python3 -m experiments.round18_coherent_algebra.run_all >/tmp/causal_fabric_round18_coherent_algebra.log
python3 -m experiments.round18_ca_bridge_audit.run_all >/tmp/causal_fabric_round18_ca_bridge_audit.log
python3 -m experiments.round18_coherent_audit.run_all >/tmp/causal_fabric_round18_coherent_audit.log
python3 -m experiments.round18_ca_nonlinear.run_all >/tmp/causal_fabric_round18_ca_nonlinear.log
python3 -m experiments.round18_mm_audit.run_all >/tmp/causal_fabric_round18_mm_audit.log
python3 -m experiments.round18_heterodox3.run_all >/tmp/causal_fabric_round18_heterodox3.log
python3 -m experiments.round18_coherent_trivial_n2.run_all >/tmp/causal_fabric_round18_coherent_trivial_n2.log
python3 -m experiments.round18_operator_matroids.run_all >/tmp/causal_fabric_round18_operator_matroids.log
python3 -m experiments.round18_moment_spectral.run_all >/tmp/causal_fabric_round18_moment_spectral.log
python3 -m experiments.round18_wave2_audit.run_all >/tmp/causal_fabric_round18_wave2_audit.log
python3 -m experiments.round18_wave3_audit.run_all >/tmp/causal_fabric_round18_wave3_audit.log
python3 -m experiments.round18_coherent_witness4.run_all >/tmp/causal_fabric_round18_coherent_witness4.log
python3 -m experiments.round18_heterodox7.run_all >/tmp/causal_fabric_round18_heterodox7.log
python3 -m experiments.round18_operatorsystems.run_all >/tmp/causal_fabric_round18_operatorsystems.log
python3 -m experiments.round18_ca_composition4.run_all >/tmp/causal_fabric_round18_ca_composition4.log
python3 -m experiments.round18_group_restriction.run_all >/tmp/causal_fabric_round18_group_restriction.log
python3 -m experiments.round18_orbit_separator.run_all >/tmp/causal_fabric_round18_orbit_separator.log
python3 -m experiments.round18_tensor_subrank5.run_all >/tmp/causal_fabric_round18_tensor_subrank5.log
python3 -m experiments.round18_mm_windows6.run_all >/tmp/causal_fabric_round18_mm_windows6.log
python3 -m experiments.round18_coherent_bounds5.run_all >/tmp/causal_fabric_round18_coherent_bounds5.log
python3 -m experiments.round18_group_restriction3.run_all >/tmp/causal_fabric_round18_group_restriction3.log
python3 -m experiments.round18_ca_nonlinear4.run_all >/tmp/causal_fabric_round18_ca_nonlinear4.log
python3 -m experiments.round18_spectral_no_go3.run_all >/tmp/causal_fabric_round18_spectral_no_go3.log
python3 -m experiments.round18_ca_higherdim.run_all >/tmp/causal_fabric_round18_ca_higherdim.log
python3 -m experiments.round18_heterodox8.run_all >/tmp/causal_fabric_round18_heterodox8.log
python3 -m experiments.round18_heterodox9.run_all >/tmp/causal_fabric_round18_heterodox9.log
python3 -m experiments.round18_ca_characterization.run_all >/tmp/causal_fabric_round18_ca_characterization.log
python3 -m experiments.round18_ca_characterization_audit.run_all >/tmp/causal_fabric_round18_ca_characterization_audit.log
python3 -m experiments.round18_cellular_spacetime_paper_audit.run_all >/tmp/causal_fabric_round18_cellular_spacetime_paper_audit.log
python3 -m experiments.round19_foundation.run_all >/tmp/causal_fabric_round19_foundation.log
python3 -m experiments.round19_distinctions.run_all >/tmp/causal_fabric_round19_distinctions.log
python3 -m experiments.round19_gap.run_all >/tmp/causal_fabric_round19_gap.log
python3 -m experiments.round19_algebra.run_all >/tmp/causal_fabric_round19_algebra.log
python3 -m experiments.round19_resource.run_all >/tmp/causal_fabric_round19_resource.log
python3 -m experiments.round19_ca_recovery.run_all >/tmp/causal_fabric_round19_ca_recovery.log
python3 -m experiments.round19_cybernetics.run_all >/tmp/causal_fabric_round19_cybernetics.log
python3 -m experiments.round19_prior_art.run_all >/tmp/causal_fabric_round19_prior_art.log
python3 -m experiments.round19_core_audit.run_all >/tmp/causal_fabric_round19_core_audit.log
python3 -m experiments.round19_applied_audit.run_all >/tmp/causal_fabric_round19_applied_audit.log
python3 -m experiments.round19_manuscript_audit.run_all >/tmp/causal_fabric_round19_manuscript_audit.log
python3 -m experiments.round20_ca_repair.run_all >/tmp/causal_fabric_round20_ca_repair.log
python3 -m experiments.round20_prior_art.run_all >/tmp/causal_fabric_round20_prior_art.log
python3 -m experiments.round20_solver.run_all >/tmp/causal_fabric_round20_solver.log
python3 -m experiments.round20_baseline_repair.run_all >/tmp/causal_fabric_round20_baseline_repair.log
python3 -m experiments.round20_solver_audit.run_all >/tmp/causal_fabric_round20_solver_audit.log
python3 -m experiments.round20_graph_theory.run_all >/tmp/causal_fabric_round20_graph_theory.log
python3 -m experiments.round20_graph.run_all >/tmp/causal_fabric_round20_graph.log
python3 -m experiments.round20_foundation.run_all >/tmp/causal_fabric_round20_foundation.log
python3 -m experiments.round20_csp_hierarchy.run_all >/tmp/causal_fabric_round20_csp_hierarchy.log
python3 -m experiments.round20_composition.run_all >/tmp/causal_fabric_round20_composition.log
python3 -m experiments.round20_ca_nonlinear.run_all >/tmp/causal_fabric_round20_ca_nonlinear.log
python3 -m experiments.round20_baseline_audit.run_all >/tmp/causal_fabric_round20_baseline_audit.log
python3 -m experiments.round20_algebra_ca_control.run_all >/tmp/causal_fabric_round20_algebra_ca_control.log
python3 -m experiments.round21_joint_encoding.run_all >/tmp/causal_fabric_round21_joint_encoding.log
python3 -m experiments.round21_joint_audit.run_all >/tmp/causal_fabric_round21_joint_audit.log
python3 -m experiments.round21_regularization.run_all >/tmp/causal_fabric_round21_regularization.log
python3 -m experiments.round21_regularization_audit.run_all >/tmp/causal_fabric_round21_regularization_audit.log
python3 -m experiments.round21_graph_extension.run_all >/tmp/causal_fabric_round21_graph_extension.log
python3 -m experiments.round21_graph_extension_audit.run_all >/tmp/causal_fabric_round21_graph_extension_audit.log
python3 -m experiments.round21_foundation.run_all >/tmp/causal_fabric_round21_foundation.log
python3 -m experiments.round21_ca_resource.run_all >/tmp/causal_fabric_round21_ca_resource.log
python3 -m experiments.round21_foundation_ca_audit.run_all >/tmp/causal_fabric_round21_foundation_ca_audit.log
python3 -m experiments.round21_solvers.run_all >/tmp/causal_fabric_round21_solvers.log
python3 -m experiments.round21_sources.run_all >/tmp/causal_fabric_round21_sources.log
python3 -m experiments.round22_constants_forbidden.run_all >/tmp/causal_fabric_round22_constants_forbidden.log
python3 -m experiments.round22_constants_forbidden_audit.run_all >/tmp/causal_fabric_round22_constants_forbidden_audit.log
python3 -m experiments.round22_hypergraph.run_all >/tmp/causal_fabric_round22_hypergraph.log
python3 -m experiments.round22_hypergraph_audit.run_all >/tmp/causal_fabric_round22_hypergraph_audit.log
python3 -m experiments.round22_index_coding.run_all >/tmp/causal_fabric_round22_index_coding.log
python3 -m experiments.round22_index_coding_audit.run_all >/tmp/causal_fabric_round22_index_coding_audit.log
python3 -m experiments.round22_campaigns.run_all >/tmp/causal_fabric_round22_campaigns.log
python3 -m experiments.round22_campaigns_audit.run_all >/tmp/causal_fabric_round22_campaigns_audit.log
python3 -m experiments.round22_hierarchies.run_all >/tmp/causal_fabric_round22_hierarchies.log
python3 -m experiments.round22_hierarchies_audit.run_all >/tmp/causal_fabric_round22_hierarchies_audit.log
python3 -m experiments.round22_ca_locality.run_all >/tmp/causal_fabric_round22_ca_locality.log
python3 -m experiments.round22_ca_locality_audit.run_all >/tmp/causal_fabric_round22_ca_locality_audit.log
python3 -m experiments.round22_sources.run_all >/tmp/causal_fabric_round22_sources.log
python3 -m experiments.round22_solvers.run_all >/tmp/causal_fabric_round22_solvers.log
python3 -m experiments.round22_adversarial_audit.run_all >/tmp/causal_fabric_round22_adversarial_audit.log
python3 -m experiments.round18_coherent_asymptotic3.run_all >/tmp/causal_fabric_round18_coherent_asymptotic3.log
python3 -m experiments.round18_operator_dual4.run_all >/tmp/causal_fabric_round18_operator_dual4.log
python3 -m experiments.round18_ca_multirule.run_all >/tmp/causal_fabric_round18_ca_multirule.log
python3 -m experiments.round18_coherent_target_n4.run_all >/tmp/causal_fabric_round18_coherent_target_n4.log
python3 -m experiments.round18_mm_border3.run_all >/tmp/causal_fabric_round18_mm_border3.log
python3 -m experiments.round18_algebraic_asymptotic_sep.run_all >/tmp/causal_fabric_round18_algebraic_asymptotic_sep.log
python3 -m experiments.round18_spectral_support2.run_all >/tmp/causal_fabric_round18_spectral_support2.log
python3 -m experiments.round18_ca_2d.run_all >/tmp/causal_fabric_round18_ca_2d.log
python3 -m experiments.round18_ca_nonlinear3.run_all >/tmp/causal_fabric_round18_ca_nonlinear3.log
python3 -m experiments.round18_mm_asymptotic2.run_all >/tmp/causal_fabric_round18_mm_asymptotic2.log
python3 -m experiments.round18_monotone_frontier4.run_all >/tmp/causal_fabric_round18_monotone_frontier4.log
python3 -m experiments.round18_operator_algebra3.run_all >/tmp/causal_fabric_round18_operator_algebra3.log
python3 -m experiments.round18_coherent_rank_methods.run_all >/tmp/causal_fabric_round18_coherent_rank_methods.log
python3 -m experiments.round18_mm_higher.run_all >/tmp/causal_fabric_round18_mm_higher.log
python3 -m experiments.round18_group_cocycle2.run_all >/tmp/causal_fabric_round18_group_cocycle2.log
python3 -m experiments.round18_coherent_structured.run_all >/tmp/causal_fabric_round18_coherent_structured.log
python3 -m experiments.round18_heterodox6.run_all >/tmp/causal_fabric_round18_heterodox6.log
python3 -m experiments.round18_ca_memory3.run_all >/tmp/causal_fabric_round18_ca_memory3.log
python3 -m experiments.round18_source_novelty2.run_all >/tmp/causal_fabric_round18_source_novelty2.log
python3 -m experiments.round18_ca_intrinsic2.run_all >/tmp/causal_fabric_round18_ca_intrinsic2.log
python3 -m experiments.round18_reconciliation_audit.run_all >/tmp/causal_fabric_round18_reconciliation_audit.log
python3 -m experiments.round18_coherent_frontier2.run_all >/tmp/causal_fabric_round18_coherent_frontier2.log
python3 -m experiments.round18_heterodox5.run_all >/tmp/causal_fabric_round18_heterodox5.log
python3 -m experiments.round18_mm_frontier2.run_all >/tmp/causal_fabric_round18_mm_frontier2.log
python3 -m experiments.round18_spectral_moment3.run_all >/tmp/causal_fabric_round18_spectral_moment3.log
python3 -m experiments.round18_ca_process2.run_all >/tmp/causal_fabric_round18_ca_process2.log
python3 -m experiments.round18_ca_analytic.run_all >/tmp/causal_fabric_round18_ca_analytic.log
python3 -m experiments.round18_algebraic_restriction.run_all >/tmp/causal_fabric_round18_algebraic_restriction.log
python3 -m experiments.round18_algebraic_asymptotic.run_all >/tmp/causal_fabric_round18_algebraic_asymptotic.log
python3 -m experiments.round18_coherent_group_algebra.run_all >/tmp/causal_fabric_round18_coherent_group_algebra.log
python3 -m experiments.round18_mm_decouple.run_all >/tmp/causal_fabric_round18_mm_decouple.log
python3 -m experiments.round18_coherent_n2_exact.run_all >/tmp/causal_fabric_round18_coherent_n2_exact.log
python3 -m experiments.round18_mm_rank_sandwich.run_all >/tmp/causal_fabric_round18_mm_rank_sandwich.log
python3 -m experiments.round18_spectral_monotones2.run_all >/tmp/causal_fabric_round18_spectral_monotones2.log
python3 -m experiments.round18_ca_general.run_all >/tmp/causal_fabric_round18_ca_general.log
python3 -m experiments.round18_spectral_exotic2.run_all >/tmp/causal_fabric_round18_spectral_exotic2.log
python3 -m experiments.round18_manuscript_audit.run_all >/tmp/causal_fabric_round18_manuscript_audit.log
python3 -m experiments.round18_source_novelty.run_all >/tmp/causal_fabric_round18_source_novelty.log
python3 -m experiments.round18_coherent_n6.run_all >/tmp/causal_fabric_round18_coherent_n6.log
python3 -m experiments.round18_moment_asymptotic.run_all >/tmp/causal_fabric_round18_moment_asymptotic.log
python3 -m experiments.round18_heterodox4.run_all >/tmp/causal_fabric_round18_heterodox4.log
CMDS
  run_batch <<'CMDS'
python3 -m experiments.round17_adv.run_all >/tmp/causal_fabric_round17_adv.log
python3 -m experiments.round17_spec_adv.run_all >/tmp/causal_fabric_round17_spec_adv.log
python3 -m experiments.round17_audit2.run_all >/tmp/causal_fabric_round17_audit2.log
python3 -m experiments.round17_fourparty_audit.run_all >/tmp/causal_fabric_round17_fourparty_audit.log
python3 -m experiments.round17_research_audit.run_all >/tmp/causal_fabric_round17_research_audit.log
python3 -m experiments.round17_wave3_audit.run_all >/tmp/causal_fabric_round17_wave3_audit.log
python3 -m experiments.round17_wave4_audit.run_all >/tmp/causal_fabric_round17_wave4_audit.log
python3 -m experiments.round17_wave5_audit.run_all >/tmp/causal_fabric_round17_wave5_audit.log
python3 -m experiments.round17_wave6_audit.run_all >/tmp/causal_fabric_round17_wave6_audit.log
python3 -m experiments.round17_wave7_audit.run_all >/tmp/causal_fabric_round17_wave7_audit.log
python3 -m experiments.round17_wave8_audit.run_all >/tmp/causal_fabric_round17_wave8_audit.log
CMDS

  python3 tools/verify_manifests.py
  python3 tools/build_claims.py
}

case "$mode" in
  --quick) run_quick ;;
  --full) run_full ;;
  *) echo "usage: $0 [--quick|--full]" >&2; exit 2 ;;
esac