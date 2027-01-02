import CausalFabric.Compatibility
import CausalFabric.Bridge
import CausalFabric.Config
import CausalFabric.ConflictStructures
import CausalFabric.DynamicObstruction
import CausalFabric.FactorizationInvariants
import CausalFabric.OperationalFactorization
import CausalFabric.Generativity
import CausalFabric.GenerativitySemantics
import CausalFabric.GenerativityBounds
import CausalFabric.InfluenceConfig
import CausalFabric.Observers
import CausalFabric.ObstructionBoundary
import CausalFabric.QuantumObserverBoundary
import CausalFabric.RepairBounds
import CausalFabric.Resources
import CausalFabric.SustainedGeometry
import CausalFabric.TimeAlgebra
import CausalFabric.TimePresentation
import CausalFabric.Wave7Formal
import CausalFabric.Wave8Formal
import CausalFabric.Wave9Formal
import CausalFabric.Wave10Formal
import CausalFabric.Wave11Formal

/-!
# CausalFabric integration root and axiom audit (Waves 2–11)

Aggregate entry point for the Wave-2 through Wave-11 *Computation as Spacetime*
Lean formal core (`proofs/lean/CausalFabric/`).  It imports every CausalFabric
module present when this file was generated, then runs an exhaustive environment
audit over all constants declared in `CausalFabric.*` modules:

* every constant's transitive axiom dependencies (via `Lean.collectAxioms`,
  the implementation behind `#print axioms`) must lie in the standard Lean
  axiom set `{propext, Classical.choice, Quot.sound}`;
* any in-module `axiom` declaration or non-generated `unsafe` constant is
  reported as a violation.

The audit prints one machine-readable `AXIOM_AUDIT` row per constant and a
final `AXIOM_AUDIT_STATUS` line.  It deliberately does *not* throw on failure:
the external `verify_causal_fabric_lean.py` gate is authoritative and also
performs the static source scan (comments and strings stripped) for forbidden
proof holes (`sorry`, `admit`), `native_decide`, `unsafe`, custom `axiom`
declarations, and an explicit `#print axioms` probe for every public theorem.

Exact compile command for a single module, from the Mathlib-enabled Lake
project:

```
cd proofs/lean_mathlib
lake env lean --root=../lean ../lean/CausalFabric/Config.lean
```

The supported self-contained command that compiles every module in dependency
order, runs this environment audit, runs `#print axioms` on all public
theorems, and emits a JSON summary is:

```
TMPDIR=proofs/lean_mathlib/.lake/tmp python3 proofs/lean/CausalFabric/verify_causal_fabric_lean.py
```

Standard axioms: `propext`, `Classical.choice`, `Quot.sound`.
-/

open Lean

run_cmd do
  let allowed : List Name := [``propext, ``Classical.choice, ``Quot.sound]
  let env ← getEnv
  let names := env.constants.fold (fun acc n cinfo => acc.push (n, cinfo)) #[]
  let mut checked : Nat := 0
  let mut theorems : Nat := 0
  let mut violations : Nat := 0
  for (n, cinfo) in names do
    if let some idx := env.getModuleIdxFor? n then
      let modName := env.header.moduleNames[idx.toNat]!
      if ("CausalFabric.").isPrefixOf modName.toString then
        checked := checked + 1
        let axs ← Lean.collectAxioms n
        let axStr := String.intercalate "," (axs.toList.map (fun a => a.toString))
        let kind :=
          if cinfo.isTheorem then "theorem"
          else if cinfo.isDefinition then "def"
          else if cinfo.isAxiom then "axiom"
          else if cinfo.isInductive then "inductive"
          else if cinfo.isCtor then "ctor"
          else "other"
        if cinfo.isTheorem then theorems := theorems + 1
        let ns := n.toString
        let generated := (ns.splitOn "._impl").length > 1 || (ns.splitOn "._boxed").length > 1 || (ns.splitOn "._closed_").length > 1
        let badAxiom := axs.any (fun a => !allowed.contains a)
        let badDecl := cinfo.isAxiom || (cinfo.isUnsafe && !generated)
        if badAxiom || badDecl then
          violations := violations + 1
          logInfo ("AXIOM_VIOLATION\t" ++ modName.toString ++ "\t" ++ n.toString ++ "\t" ++ kind ++ "\t" ++ axStr)
        logInfo ("AXIOM_AUDIT\t" ++ modName.toString ++ "\t" ++ n.toString ++ "\t" ++ kind ++ "\t" ++ axStr)
  let verdict := if violations == 0 then "pass" else "fail"
  logInfo ("AXIOM_AUDIT_STATUS\t" ++ verdict ++ "\tchecked=" ++ toString checked ++ "\ttheorems=" ++ toString theorems ++ "\tviolations=" ++ toString violations)

-- Explicit #print axioms anchors across the core lanes.
#print axioms CausalFabric.Fabric.forcing_eq_of_occurs
#print axioms CausalFabric.Fabric.eventClassPartialOrder
#print axioms CausalFabric.ternary_witness
#print axioms CausalFabric.disjunctive_witness
#print axioms CausalFabric.Observers.Architecture.causal_horizon_locality
#print axioms CausalFabric.Observers.totality_intrinsic_but_not_recoverable
#print axioms CausalFabric.LocalSystem.influence_mem_ancestor
#print axioms CausalFabric.LocalSystem.card_essential_le_card_cone
#print axioms CausalFabric.LocalSystem.boundary_card_lower
#print axioms CausalFabric.TimePresentation.le_iff_all_linearExtensions
#print axioms CausalFabric.TimePresentation.retiming_invariant
#print axioms CausalFabric.TimePresentation.DiamondPoset.rank_unique
-- Wave-3 anchors: influence/configuration, obstruction boundaries, time algebra.
#print axioms CausalFabric.InfluenceConfig.StableEventStructure.localLe_iff_eq_of_hereditary
#print axioms CausalFabric.InfluenceConfig.StableEventStructure.InterventionAlgebra.effectiveDep_localAncestor
#print axioms CausalFabric.InfluenceConfig.Witnesses.disjunctive_witness
#print axioms CausalFabric.InfluenceConfig.Witnesses.indefinite_witness
#print axioms CausalFabric.ObstructionBoundary.s2_obstruction
#print axioms CausalFabric.ObstructionBoundary.odd_cycle_parity_obstruction
#print axioms CausalFabric.ObstructionBoundary.compactness_of_finite
#print axioms CausalFabric.ObstructionBoundary.cofinal_boundary
#print axioms CausalFabric.TimeAlgebra.causalOrder_eq_intersection
#print axioms CausalFabric.TimeAlgebra.retiming_invariant
#print axioms CausalFabric.TimeAlgebra.rule90_effective_influence_not_transitive
#print axioms CausalFabric.TimeAlgebra.frontier_cut_bound_tight
-- Wave-4 anchors: conflict structures, dynamic obstruction, factorization
-- invariants, generativity bounds, quantum observer boundary, repair bounds,
-- sustained geometry.
#print axioms CausalFabric.ConflictStructures.hereditary_s2Closed_iff_rho_le_two
#print axioms CausalFabric.ConflictStructures.ternary_no_prime_model
#print axioms CausalFabric.ConflictStructures.witness_bundle
#print axioms CausalFabric.DynamicObstruction.Fabric.exists_maximal_extension
#print axioms CausalFabric.DynamicObstruction.three_obstruction_separation
#print axioms CausalFabric.FactorizationInvariants.gluingOrder_evenRel
#print axioms CausalFabric.FactorizationInvariants.boxCoverNumber_evenRel
#print axioms CausalFabric.FactorizationInvariants.interfaceOrd_eq
#print axioms CausalFabric.FactorizationInvariants.interfaceBeta_eq
#print axioms CausalFabric.FactorizationInvariants.absolute_invariant_collapses
#print axioms CausalFabric.FactorizationInvariants.interface_2_2_nonvacuous
#print axioms CausalFabric.FactorizationInvariants.lossless_iff_support_overlap
#print axioms CausalFabric.FactorizationInvariants.corner_marginals_blind
#print axioms CausalFabric.FactorizationInvariants.no_marginals_only_invariant_detects_losslessness
#print axioms CausalFabric.FactorizationInvariants.corner_support_witness
#print axioms CausalFabric.GenerativityBounds.bounded_interface_chain_bound
#print axioms CausalFabric.GenerativityBounds.W6_max_config_and_bound
#print axioms CausalFabric.GenerativityBounds.finTower_distinct_cards
#print axioms CausalFabric.GenerativityBounds.ExactRepairModel.chain_length_le
#print axioms CausalFabric.QuantumObserverBoundary.pinch_not_injective
#print axioms CausalFabric.QuantumObserverBoundary.pinch_basisDependent
#print axioms CausalFabric.QuantumObserverBoundary.diagonalRetraction_not_multiplicative
#print axioms CausalFabric.RepairBounds.identityModel_attains_bound
#print axioms CausalFabric.RepairBounds.repairClosed_without_generativity
#print axioms CausalFabric.RepairBounds.generativity_without_exactRepairClosed
#print axioms CausalFabric.SustainedGeometry.CausalPresentation.card_backCone_le_pow
#print axioms CausalFabric.SustainedGeometry.binaryTree2_cone_two_sharp
#print axioms CausalFabric.SustainedGeometry.star3_cone_violates_bound
-- Wave-6: multi-output frontier, concrete nonvacuity, and carrier bridges.
#print axioms CausalFabric.LocalSystem.boundary_assignment_injective
#print axioms CausalFabric.LocalSystem.boundary_card_lower_multi
#print axioms CausalFabric.LocalSystem.single_output_injective_bits_le_one
#print axioms CausalFabric.ResourceWitnesses.twoCopy_frontier_witness
#print axioms CausalFabric.LocalSystem.ancestor_antisymm
#print axioms CausalFabric.LocalSystem.observer_le_eq_ancestor
#print axioms CausalFabric.LocalSystem.downSet_iff_observer_lower
#print axioms CausalFabric.LocalSystem.downset_forcing_iff_ancestor
#print axioms CausalFabric.LocalSystem.downset_hereditary_iff_all_sources
#print axioms CausalFabric.LocalSystem.toConfigFabric_forcing_iff_eq
#print axioms CausalFabric.LocalSystem.no_downset_configFabric_of_parent
#print axioms CausalFabric.LocalSystem.exists_downset_configFabric_iff_all_sources
#print axioms CausalFabric.LocalSystem.global_iff_ruleCompatible
#print axioms CausalFabric.LocalSystem.compatible_iff_global_and_sources
#print axioms CausalFabric.LocalSystem.global_iff_exists_compatible
#print axioms CausalFabric.LocalSystem.causalPresentation_parents
#print axioms CausalFabric.LocalSystem.mem_backCone_ancestor
#print axioms CausalFabric.ResourceWitnesses.twoCopy_bridge_witness
#print axioms CausalFabric.ResourceWitnesses.twoCopy_no_downset_configFabric
-- Wave-7: anchored configuration fibres and finite-data cofinality boundaries.
#print axioms CausalFabric.Wave7Formal.Anchored.Fibration.restriction_bijective_step
#print axioms CausalFabric.Wave7Formal.Anchored.Fibration.restriction_bijective_path
#print axioms CausalFabric.Wave7Formal.Anchored.Fibration.fiber_card_eq_of_path
#print axioms CausalFabric.Wave7Formal.Anchored.fork_fiber_counts
#print axioms CausalFabric.Wave7Formal.Anchored.fork_event_fibers_differ
#print axioms CausalFabric.Wave7Formal.Anchored.fork_restriction_bijective
#print axioms CausalFabric.Wave7Formal.Anchored.empty_restriction_not_injective
#print axioms CausalFabric.Wave7Formal.Anchored.rooted_lifting_not_enough
#print axioms CausalFabric.Wave7Formal.Cofinality.finite_directed_has_top
#print axioms CausalFabric.Wave7Formal.Cofinality.no_finite_proper_cofinal_family
#print axioms CausalFabric.Wave7Formal.Cofinality.no_finite_proper_cover
#print axioms CausalFabric.Wave7Formal.Cofinality.full_cofAcc
#print axioms CausalFabric.Wave7Formal.Cofinality.jump_not_cofAcc
#print axioms CausalFabric.Wave7Formal.Cofinality.no_finite_positive_certificate
#print axioms CausalFabric.Wave7Formal.Cofinality.positive_datum_witness
-- Wave-8: strict synchronous composition and observation-fiber boundaries.
#print axioms CausalFabric.Wave8Formal.Tensor.System.synchronized_of_stutters
#print axioms CausalFabric.Wave8Formal.Tensor.Layout.Strict.all_residuals_reachable
#print axioms CausalFabric.Wave8Formal.Tensor.collapse_tensor_reach_iff
#print axioms CausalFabric.Wave8Formal.Tensor.collapse_tensor_empty_fiber
#print axioms CausalFabric.Wave8Formal.Tensor.tensor_counterexample
#print axioms CausalFabric.Wave8Formal.Tensor.Layout.product_strict
#print axioms CausalFabric.Wave8Formal.Tensor.Layout.product_lossless
#print axioms CausalFabric.Wave8Formal.Tensor.Layout.profile_bounds
#print axioms CausalFabric.Wave8Formal.Tensor.Layout.product_profile
#print axioms CausalFabric.Wave8Formal.Tensor.synchronized_product_witness
#print axioms CausalFabric.Wave8Formal.Fibers.recoverable_iff_factors
#print axioms CausalFabric.Wave8Formal.Fibers.forcing_decomposition
#print axioms CausalFabric.Wave8Formal.Fibers.exact_observation_forcing_iff
#print axioms CausalFabric.Wave8Formal.Fibers.selection_triviality
#print axioms CausalFabric.Wave8Formal.Fibers.selection_not_observation_closed
#print axioms CausalFabric.Wave8Formal.Fibers.recoverable_not_forced_witness
#print axioms CausalFabric.Wave8Formal.Fibers.Views.uniform_regular_views
#print axioms CausalFabric.Wave8Formal.Fibers.Views.cycle_simple_symmetric
#print axioms CausalFabric.Wave8Formal.Fibers.Views.cycle_task_nonforcing
#print axioms CausalFabric.Wave8Formal.Fibers.Views.view_local_witness
-- Wave-9: repair intervention boundary and monotone production obstruction.
#print axioms CausalFabric.Wave9Formal.Repair.no_dep_of_spare
#print axioms CausalFabric.Wave9Formal.Repair.no_dep_of_damage_card
#print axioms CausalFabric.Wave9Formal.Repair.single_erasure_no_dep
#print axioms CausalFabric.Wave9Formal.Repair.replica_boundary_witness
#print axioms CausalFabric.Wave9Formal.Repair.replica_double_dep_iff
#print axioms CausalFabric.Wave9Formal.Production.closure_eq_intersection
#print axioms CausalFabric.Wave9Formal.Production.absorption
#print axioms CausalFabric.Wave9Formal.Production.organization_no_strict_expansion
#print axioms CausalFabric.Wave9Formal.Production.closure_organization
#print axioms CausalFabric.Wave9Formal.Production.finite_closure_reached
#print axioms CausalFabric.Wave9Formal.Production.finite_selfProducing_cycle
#print axioms CausalFabric.Wave9Formal.Production.cycle_not_sufficient_witness
#print axioms CausalFabric.Wave9Formal.Production.closure_withLoops
#print axioms CausalFabric.Wave9Formal.Production.renewal_not_determined_by_closure
#print axioms CausalFabric.Wave9Formal.Production.expansion_witness
-- Wave-10: semantic construction ceilings and deletion-feasibility boundary.
#print axioms CausalFabric.Wave10Formal.Semantics.System.join_collapse
#print axioms CausalFabric.Wave10Formal.Semantics.System.jointDom_collapses
#print axioms CausalFabric.Wave10Formal.Semantics.System.finite_ceiling
#print axioms CausalFabric.Wave10Formal.Semantics.System.staged_closed
#print axioms CausalFabric.Wave10Formal.Semantics.System.staged_ceiling
#print axioms CausalFabric.Wave10Formal.Semantics.System.escape_requires_failed_hypothesis
#print axioms CausalFabric.Wave10Formal.Semantics.jointDom_nonvacuous
#print axioms CausalFabric.Wave10Formal.Semantics.jointSep_not_jointDom
#print axioms CausalFabric.Wave10Formal.Semantics.staged_nonvacuous
#print axioms CausalFabric.Wave10Formal.Semantics.missing_base_counterexample
#print axioms CausalFabric.Wave10Formal.Feasible.robust_down_primitive
#print axioms CausalFabric.Wave10Formal.Feasible.robust_dependency_no_representation
#print axioms CausalFabric.Wave10Formal.Feasible.w3_disjunctive
#print axioms CausalFabric.Wave10Formal.Feasible.w3_forcing_identity
#print axioms CausalFabric.Wave10Formal.Feasible.w3_no_representation
#print axioms CausalFabric.Wave10Formal.Feasible.w4_robust_iff
#print axioms CausalFabric.Wave10Formal.Feasible.repair_boundary_witness
-- Wave-11: maintenance, aggregate blindness, survivor-only repair and roles.
#print axioms CausalFabric.Wave11Formal.Maintenance.capacity_box
#print axioms CausalFabric.Wave11Formal.Maintenance.trajectory_box
#print axioms CausalFabric.Wave11Formal.Maintenance.aggregate_update
#print axioms CausalFabric.Wave11Formal.Maintenance.graded_full_decay
#print axioms CausalFabric.Wave11Formal.Maintenance.full_decay_fixed_iff
#print axioms CausalFabric.Wave11Formal.Maintenance.full_decay_two_cycle
#print axioms CausalFabric.Wave11Formal.Maintenance.phase_step
#print axioms CausalFabric.Wave11Formal.Maintenance.no_strict_descent_on_cycle
#print axioms CausalFabric.Wave11Formal.Maintenance.inactive_forever
#print axioms CausalFabric.Wave11Formal.Maintenance.positive_fixed_iff
#print axioms CausalFabric.Wave11Formal.Maintenance.threshold_witness
#print axioms CausalFabric.Wave11Formal.Information.repairable_iff
#print axioms CausalFabric.Wave11Formal.Information.rule_erasure_boundary
#print axioms CausalFabric.Wave11Formal.Information.aggregate_cannot_repair_phase
#print axioms CausalFabric.Wave11Formal.Information.phase_record_repairs
#print axioms CausalFabric.Wave11Formal.Information.role_cap
#print axioms CausalFabric.Wave11Formal.Information.one_bit_role_sharp
#print axioms CausalFabric.Wave11Formal.Information.presentation_witness
#print axioms CausalFabric.Wave11Formal.Information.support_not_determined_by_completion
