import NecessaryOrganization.Realization

/-!
# NecessaryOrganization.OperationalEquivalence

Executable local-table semantics for finite partition networks.  A message
family `msg : E → Part n` has executable local tables when every non-source
vertex output message factors through the joint input-class partition via a
function on `Fin (classCount ...)`, and every network output factors through
its output-edge joint partition.  This is equivalent to the partition/relation
realization condition, with no supplied table choices and no choice principle.
-/

namespace NecessaryOrganization
namespace OperationalEquivalence

open Partition Network Realization

private theorem normalize_eq_of_part_eq {n : Nat} {p : Part n} {x y : Fin n}
    (h : p x = p y) : normalize p x = normalize p y := by
  apply Fin.ext
  have hnat : normalizeNat p x = normalizeNat p y :=
    (normalizeNat_kernel_iff p x y).mpr h
  have hv : (normalize p x).val = (normalize p y).val := by
    change (normalizeNat p x).val = (normalizeNat p y).val
    exact congrArg (fun z : Fin n => z.val) hnat
  exact hv

private theorem normalizeNat_eq_of_normalize_eq {n : Nat} {p : Part n} {x y : Fin n}
    (h : normalize p x = normalize p y) : normalizeNat p x = normalizeNat p y := by
  apply Fin.ext
  have hv : (normalizeNat p x).val = (normalizeNat p y).val := by
    change (normalize p x).val = (normalize p y).val
    exact congrArg (fun z : Fin (classCount p) => z.val) h
  exact hv

/-- Predicate asserting existence of executable local tables for a message
family `msg`, one local gate per non-source vertex output and output decoder. -/
def HasLocalTables {n : Nat} {V E O : Type} (N : Network n V E O)
    (msg : E → Part n) : Prop :=
  (∀ (v : V) (e : E), e ∈ N.outEdges v → N.sourceEdge e = false →
      ∃ g : Fin (classCount (meetList (List.map msg (N.inEdges v)))) →
          Fin (classCount (msg e)),
        ∀ x : Fin n,
          g (normalize (meetList (List.map msg (N.inEdges v))) x) =
            normalize (msg e) x) ∧
  (∀ j : O,
      ∃ h : Fin (classCount (meetList (List.map msg (N.outputEdges j)))) →
          Fin (classCount (N.outputKernel j)),
        ∀ x : Fin n,
          h (normalize (meetList (List.map msg (N.outputEdges j))) x) =
            normalize (N.outputKernel j) x)

/-- From executable local tables derive relation-assignment constraints. -/
theorem relationAssignment_of_hasLocalTables {n : Nat} {V E O : Type}
    (N : Network n V E O) (msg : E → Part n) (ht : HasLocalTables N msg) :
    ∃ A : RelationAssignment N, A.msg = msg := by
  refine ⟨{
    msg := msg
    vertexOK := ?_
    outputOK := ?_ }, rfl⟩
  · intro v e he hsrc x y hxy
    have hn_meet : normalize (meetList (List.map msg (N.inEdges v))) x =
        normalize (meetList (List.map msg (N.inEdges v))) y :=
      normalize_eq_of_part_eq hxy
    rcases ht.1 v e he hsrc with ⟨g, hg⟩
    have hx := hg x
    have hy := hg y
    have hnorm : normalize (msg e) x = normalize (msg e) y := by
      rw [← hx, ← hy, hn_meet]
    exact (normalizeNat_kernel_iff (msg e) x y).mp
      (normalizeNat_eq_of_normalize_eq hnorm)
  · intro j x y hxy
    have hn_meet : normalize (meetList (List.map msg (N.outputEdges j))) x =
        normalize (meetList (List.map msg (N.outputEdges j))) y :=
      normalize_eq_of_part_eq hxy
    rcases ht.2 j with ⟨g, hg⟩
    have hx := hg x
    have hy := hg y
    have hnorm : normalize (N.outputKernel j) x = normalize (N.outputKernel j) y := by
      rw [← hx, ← hy, hn_meet]
    exact (normalizeNat_kernel_iff (N.outputKernel j) x y).mp
      (normalizeNat_eq_of_normalize_eq hnorm)

/-- From a realization construct the existential local tables (no choice). -/
theorem hasLocalTables_of_realization {n : Nat} {V E O : Type}
    (N : Network n V E O) (R : Realization N) : HasLocalTables N R.msg := by
  constructor
  · intro v e he hsrc
    have hbase : Refines (meetList (List.map R.msg (N.inEdges v))) (R.msg e) :=
      R.vertexOK v e he hsrc
    have htarget : Refines (meetList (List.map R.msg (N.inEdges v)))
        (normalize (R.msg e)) := by
      intro x y hxy
      exact normalize_eq_of_part_eq (hbase x y hxy)
    exact local_quotient_factorization
      (meetList (List.map R.msg (N.inEdges v))) (normalize (R.msg e)) htarget
  · intro j
    have hbase : Refines (meetList (List.map R.msg (N.outputEdges j)))
        (N.outputKernel j) := R.outputOK j
    have htarget : Refines (meetList (List.map R.msg (N.outputEdges j)))
        (normalize (N.outputKernel j)) := by
      intro x y hxy
      exact normalize_eq_of_part_eq (hbase x y hxy)
    exact local_quotient_factorization
      (meetList (List.map R.msg (N.outputEdges j))) (normalize (N.outputKernel j)) htarget

/-- Operational executable local-table realizability is equivalent to
partition realization with the same capacities. -/
theorem executable_tables_realizable_iff {n : Nat} {V E O : Type}
    (N : Network n V E O) :
    (∃ msg : E → Part n, HasLocalTables N msg ∧
        ∀ e : E, e ∈ N.edges → classCount (msg e) ≤ N.cap e) ↔
      Realizable N := by
  constructor
  · intro h
    rcases h with ⟨msg, ht, hcap⟩
    rcases relationAssignment_of_hasLocalTables N msg ht with ⟨A, hAmsg⟩
    have hv : ∀ (v : V) (e : E), e ∈ N.outEdges v → N.sourceEdge e = false →
        Refines (meetList (List.map msg (N.inEdges v))) (msg e) := by
      intro v e he hsrc
      have h := A.vertexOK v e he hsrc
      rwa [hAmsg] at h
    have ho : ∀ j : O,
        Refines (meetList (List.map msg (N.outputEdges j))) (N.outputKernel j) := by
      intro j
      have h := A.outputOK j
      rwa [hAmsg] at h
    exact ⟨{ msg := msg, vertexOK := hv, outputOK := ho, capOK := hcap }⟩
  · intro h
    rcases h with ⟨R⟩
    exact ⟨R.msg, hasLocalTables_of_realization N R, R.capOK⟩

/-- Ignore-capacity version: capacity-free executable local tables coincide
with capacity-free partition realizability. -/
theorem capacityFree_executable_tables_iff {n : Nat} {V E O : Type}
    (N : Network n V E O) :
    (∃ msg : E → Part n, HasLocalTables { N with cap := fun _ => n } msg) ↔
      Nonempty (CapacityFreeRealization N) := by
  constructor
  · intro h
    rcases h with ⟨msg, ht⟩
    have hrel := relationAssignment_of_hasLocalTables { N with cap := fun _ => n } msg ht
    rcases hrel with ⟨A, hAmsg⟩
    refine ⟨{ msg := msg, vertexOK := ?_, outputOK := ?_ }⟩
    · intro v e he hsrc
      have h := A.vertexOK v e he hsrc
      rwa [hAmsg] at h
    · intro j
      have h := A.outputOK j
      rwa [hAmsg] at h
  · intro h
    rcases h with ⟨A⟩
    have ht : HasLocalTables { N with cap := fun _ => n } A.msg := by
      constructor
      · intro v e he hsrc
        have hbase : Refines (meetList (List.map A.msg (N.inEdges v))) (A.msg e) :=
          A.vertexOK v e he hsrc
        have htarget : Refines (meetList (List.map A.msg (N.inEdges v)))
            (normalize (A.msg e)) := by
          intro x y hxy
          exact normalize_eq_of_part_eq (hbase x y hxy)
        exact local_quotient_factorization
          (meetList (List.map A.msg (N.inEdges v))) (normalize (A.msg e)) htarget
      · intro j
        have hbase : Refines (meetList (List.map A.msg (N.outputEdges j)))
            (N.outputKernel j) := A.outputOK j
        have htarget : Refines (meetList (List.map A.msg (N.outputEdges j)))
            (normalize (N.outputKernel j)) := by
          intro x y hxy
          exact normalize_eq_of_part_eq (hbase x y hxy)
        exact local_quotient_factorization
          (meetList (List.map A.msg (N.outputEdges j))) (normalize (N.outputKernel j)) htarget
    exact ⟨A.msg, ht⟩

end OperationalEquivalence
end NecessaryOrganization
