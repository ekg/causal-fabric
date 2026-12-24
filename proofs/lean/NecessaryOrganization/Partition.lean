/-!
# NecessaryOrganization.Partition

Finite-map kernel representation of partitions of `Fin n`, with computable
classification and exact class counts.  Core Lean only; no choice in data.
-/

namespace NecessaryOrganization
namespace Partition

/-- A finite map from `Fin n` to `α`. -/
abbrev FMap (n : Nat) (α : Type) := Fin n → α

/-- A kernel partition of `Fin n`, represented by a map back to `Fin n`. -/
abbrev Part (n : Nat) := FMap n (Fin n)

/-- Kernel equivalence relation of a finite map. -/
def Kernel {n : Nat} {α : Type} (m : FMap n α) (x y : Fin n) : Prop :=
  m x = m y

/-- `m` refines `m'` (every `m`-class lies in an `m'`-class). -/
def Refines {n : Nat} {α β : Type} (m : FMap n α) (m' : FMap n β) : Prop :=
  ∀ x y : Fin n, m x = m y → m' x = m' y

/-- Equality of kernels (mutual refinement). -/
def KernelEq {n : Nat} (p q : Part n) : Prop :=
  Refines p q ∧ Refines q p

theorem refines_refl {n : Nat} {α : Type} (m : FMap n α) : Refines m m :=
  fun _ _ h => h

theorem refines_trans {n : Nat} {α β γ : Type} {m : FMap n α} {m' : FMap n β}
    {m'' : FMap n γ} (h₁ : Refines m m') (h₂ : Refines m' m'') : Refines m m'' :=
  fun x y h => h₂ x y (h₁ x y h)

theorem refines_discrete {n : Nat} {α : Type} (m : FMap n α) :
    Refines (id : FMap n (Fin n)) m := by
  intro x y h
  have hxy : x = y := h
  exact congrArg m hxy

/-! ## Values and computable class counts -/

/-- The list of values of `m` on `List.finRange n`. -/
def values {n : Nat} {α : Type} (m : FMap n α) : List α :=
  List.map m (List.finRange n)

/-- Number of distinct values attained by `m`. -/
def classCount {n : Nat} {α : Type} [BEq α] [LawfulBEq α] (m : FMap n α) : Nat :=
  (values m).eraseDups.length

theorem eraseDups_nodup {α : Type} [BEq α] [LawfulBEq α] (l : List α) :
    l.eraseDups.Nodup := by
  have main : ∀ n : Nat, ∀ (xs : List α), xs.length = n → xs.eraseDups.Nodup := by
    intro n
    induction n using Nat.strongRecOn with
    | ind n ih =>
      intro xs hlen
      cases xs with
      | nil => simp
      | cons a as =>
        rw [List.eraseDups_cons, List.nodup_cons]
        constructor
        · intro hmem
          rw [List.mem_eraseDups] at hmem
          rw [List.mem_filter] at hmem
          have hb : (!a == a) = true := hmem.2
          simp at hb
        · apply ih (as.filter (fun b => !b == a)).length
          · have hlt : as.length < n := by
              simp at hlen
              omega
            have hle : (as.filter (fun b => !b == a)).length ≤ as.length :=
              List.length_filter_le _ _
            omega
          · rfl
  exact main l.length l rfl

theorem mem_values {n : Nat} {α : Type} (m : FMap n α) (x : Fin n) :
    m x ∈ values m := by
  rw [values]
  exact List.mem_map.mpr ⟨x, List.mem_finRange x, rfl⟩

private theorem exists_of_mem_values {n : Nat} {α : Type} {m : FMap n α} {v : α}
    (h : v ∈ values m) : ∃ x : Fin n, m x = v := by
  rw [values] at h
  rcases List.mem_map.mp h with ⟨x, _, rfl⟩
  exact ⟨x, rfl⟩

private theorem length_eraseDups_le {n : Nat} {α : Type} [BEq α] [LawfulBEq α]
    (m : FMap n α) : (values m).eraseDups.length ≤ n := by
  have hnodup : (values m).eraseDups.Nodup := eraseDups_nodup (values m)
  have hsub : (values m).eraseDups ⊆ values m := by
    intro x hx
    exact List.mem_eraseDups.mp hx
  have hle := List.Nodup.length_le_of_subset hnodup hsub
  simpa [values, List.length_map, List.length_finRange] using hle

/-- Kernel-preserving normalization into `Fin (classCount m)`. -/
def normalize {n : Nat} {α : Type} [BEq α] [LawfulBEq α] (m : FMap n α) :
    FMap n (Fin (classCount m)) := fun i =>
  ⟨List.idxOf (m i) ((values m).eraseDups), by
    have hmem : m i ∈ (values m).eraseDups := by
      rw [List.mem_eraseDups]
      exact mem_values m i
    exact List.idxOf_lt_length_iff.mpr hmem⟩

/-- Kernel-preserving normalization into `Part n`. -/
def normalizeNat {n : Nat} {α : Type} [BEq α] [LawfulBEq α] (m : FMap n α) : Part n :=
  fun i =>
    ⟨List.idxOf (m i) ((values m).eraseDups), by
      have hmem : m i ∈ (values m).eraseDups := by
        rw [List.mem_eraseDups]
        exact mem_values m i
      have hidx : List.idxOf (m i) ((values m).eraseDups) <
          (values m).eraseDups.length := List.idxOf_lt_length_iff.mpr hmem
      exact Nat.lt_of_lt_of_le hidx (length_eraseDups_le m)⟩

private theorem idxOf_getElem_nodup {α : Type} [BEq α] [LawfulBEq α] {l : List α}
    (hnodup : l.Nodup) {k : Nat} (hk : k < l.length) :
    List.idxOf l[k] l = k := by
  induction l generalizing k with
  | nil => simp at hk
  | cons a as ih =>
    cases k with
    | zero =>
      simp only [List.getElem_cons_zero]
      exact List.idxOf_cons_self
    | succ k =>
      have hk' : k < as.length := by
        simp at hk
        omega
      have hnod : a ∉ as ∧ as.Nodup := List.nodup_cons.mp hnodup
      have hmem : as[k] ∈ as := List.getElem_mem hk'
      have hne : a ≠ as[k] := by
        intro heq
        exact hnod.1 (heq ▸ hmem)
      have hbeq : (a == as[k]) = false := by
        cases h : (a == as[k])
        · rfl
        · exact absurd (LawfulBEq.eq_of_beq h) hne
      simp only [List.getElem_cons_succ, List.idxOf_cons, hbeq]
      have ihk := ih hnod.2 hk'
      simp [ihk]

theorem normalize_kernel_iff {n : Nat} {α : Type} [BEq α] [LawfulBEq α]
    (m : FMap n α) (x y : Fin n) :
    normalizeNat m x = normalizeNat m y ↔ m x = m y := by
  constructor
  · intro h
    have hv : List.idxOf (m x) ((values m).eraseDups) =
        List.idxOf (m y) ((values m).eraseDups) := by
      simpa [normalizeNat] using congrArg Fin.val h
    have hxmem : m x ∈ (values m).eraseDups := by
      rw [List.mem_eraseDups]; exact mem_values m x
    have hymem : m y ∈ (values m).eraseDups := by
      rw [List.mem_eraseDups]; exact mem_values m y
    have hxlt : List.idxOf (m x) ((values m).eraseDups) < (values m).eraseDups.length :=
      List.idxOf_lt_length_iff.mpr hxmem
    have hylt : List.idxOf (m y) ((values m).eraseDups) < (values m).eraseDups.length :=
      List.idxOf_lt_length_iff.mpr hymem
    have hxval : (values m).eraseDups[List.idxOf (m x) ((values m).eraseDups)] = m x :=
      List.getElem_idxOf hxlt
    have hyval : (values m).eraseDups[List.idxOf (m y) ((values m).eraseDups)] = m y :=
      List.getElem_idxOf hylt
    have hopt : ((values m).eraseDups)[List.idxOf (m x) ((values m).eraseDups)]? =
        ((values m).eraseDups)[List.idxOf (m y) ((values m).eraseDups)]? := by
      rw [hv]
    rw [List.getElem?_eq_getElem hxlt, List.getElem?_eq_getElem hylt] at hopt
    have hsame : (values m).eraseDups[List.idxOf (m x) ((values m).eraseDups)] =
        (values m).eraseDups[List.idxOf (m y) ((values m).eraseDups)] :=
      Option.some.inj hopt
    exact hxval.symm.trans (hsame.trans hyval)
  · intro h
    apply Fin.ext
    simp [normalizeNat, h]


theorem normalizeNat_kernel_iff {n : Nat} {α : Type} [BEq α] [LawfulBEq α]
    (m : FMap n α) (x y : Fin n) :
    normalizeNat m x = normalizeNat m y ↔ m x = m y := by
  constructor
  · intro h
    have hv : List.idxOf (m x) ((values m).eraseDups) =
        List.idxOf (m y) ((values m).eraseDups) := by
      simpa [normalizeNat] using congrArg Fin.val h
    have hxmem : m x ∈ (values m).eraseDups := by
      rw [List.mem_eraseDups]; exact mem_values m x
    have hymem : m y ∈ (values m).eraseDups := by
      rw [List.mem_eraseDups]; exact mem_values m y
    have hxlt : List.idxOf (m x) ((values m).eraseDups) < (values m).eraseDups.length :=
      List.idxOf_lt_length_iff.mpr hxmem
    have hylt : List.idxOf (m y) ((values m).eraseDups) < (values m).eraseDups.length :=
      List.idxOf_lt_length_iff.mpr hymem
    have hxval : (values m).eraseDups[List.idxOf (m x) ((values m).eraseDups)] = m x :=
      List.getElem_idxOf hxlt
    have hyval : (values m).eraseDups[List.idxOf (m y) ((values m).eraseDups)] = m y :=
      List.getElem_idxOf hylt
    have hopt : ((values m).eraseDups)[List.idxOf (m x) ((values m).eraseDups)]? =
        ((values m).eraseDups)[List.idxOf (m y) ((values m).eraseDups)]? := by
      rw [hv]
    rw [List.getElem?_eq_getElem hxlt, List.getElem?_eq_getElem hylt] at hopt
    have hsame : (values m).eraseDups[List.idxOf (m x) ((values m).eraseDups)] =
        (values m).eraseDups[List.idxOf (m y) ((values m).eraseDups)] :=
      Option.some.inj hopt
    exact hxval.symm.trans (hsame.trans hyval)
  · intro h
    apply Fin.ext
    simp [normalizeNat, h]

private theorem mem_finRange_of_lt {n q : Nat} {v : Fin n} (h : v.val < q) :
    v ∈ List.finRange n := List.mem_finRange v

/-- The `q` least indices of `Fin n`, as a list. -/
def indexFinList (n q : Nat) (hq : q ≤ n) : List (Fin n) :=
  List.pmap (fun k (hk : k < q) => ⟨k, Nat.lt_of_lt_of_le hk hq⟩)
    (List.range q) (fun k hk => List.mem_range.mp hk)

private theorem length_indexFinList (n q : Nat) (hq : q ≤ n) :
    (indexFinList n q hq).length = q := by
  rw [indexFinList, List.length_pmap, List.length_range]

private theorem nodup_map_of_injective {α β : Type} {f : α → β}
    (hinj : ∀ a b : α, f a = f b → a = b) {l : List α}
    (h : (l.map f).Nodup) : l.Nodup := by
  induction l with
  | nil => simp
  | cons a as ih =>
    have hmap : (f a :: as.map f).Nodup := by simpa using h
    rw [List.nodup_cons] at hmap ⊢
    constructor
    · intro ha
      have hmem : f a ∈ as.map f := List.mem_map.mpr ⟨a, ha, rfl⟩
      exact hmap.1 hmem
    · exact ih hmap.2

private theorem nodup_indexFinList (n q : Nat) (hq : q ≤ n) :
    (indexFinList n q hq).Nodup := by
  apply nodup_map_of_injective (f := Fin.val) (fun a b h => Fin.ext h)
  have hmap : List.map Fin.val (indexFinList n q hq) = List.range q := by
    rw [indexFinList, List.map_pmap]
    have hpm : List.pmap (fun (a : Nat) (_ : a < q) => a)
        (List.range q) (fun k hk => List.mem_range.mp hk) = List.range q := by
      have h := List.pmap_eq_map (p := fun a => a < q)
        (f := fun a : Nat => a) (l := List.range q)
        (H := fun k hk => List.mem_range.mp hk)
      simpa using h
    simpa using hpm
  rw [hmap]
  exact List.nodup_range

private theorem mem_indexFinList {n q : Nat} (hq : q ≤ n) {v : Fin n} :
    v ∈ indexFinList n q hq ↔ v.val < q := by
  rw [indexFinList]
  rw [List.mem_pmap]
  constructor
  · intro h
    rcases h with ⟨k, hk, heq⟩
    have hval : k = v.val := congrArg Fin.val heq
    rw [← hval]
    exact List.mem_range.mp hk
  · intro hlt
    refine ⟨v.val, List.mem_range.mpr hlt, ?_⟩
    exact Fin.ext rfl

theorem normalize_surjective {n : Nat} {α : Type} [BEq α] [LawfulBEq α]
    (m : FMap n α) : ∀ k : Fin (classCount m), ∃ x : Fin n, normalize m x = k := by
  intro k
  let L := (values m).eraseDups
  have hk : k.val < L.length := k.isLt
  have hmemL : L[k.val] ∈ L := List.getElem_mem hk
  have hmemvals : L[k.val] ∈ values m := List.mem_eraseDups.mp hmemL
  rcases exists_of_mem_values hmemvals with ⟨x, hx⟩
  refine ⟨x, ?_⟩
  apply Fin.ext
  simp only [normalize]
  have hidx : List.idxOf (m x) L = k.val := by
    rw [hx]
    exact idxOf_getElem_nodup (eraseDups_nodup (values m)) hk
  exact hidx

theorem classCount_normalize {n : Nat} {α : Type} [BEq α] [LawfulBEq α]
    (m : FMap n α) : classCount (normalize m) = classCount m := by
  have hnod : (values (normalize m)).eraseDups.Nodup := eraseDups_nodup _
  have hnodRange : (List.finRange (classCount m)).Nodup := List.nodup_finRange _
  have hsub1 : (values (normalize m)).eraseDups ⊆ List.finRange (classCount m) := by
    intro v hv
    apply List.mem_finRange v
  have hsub2 : List.finRange (classCount m) ⊆ (values (normalize m)).eraseDups := by
    intro v hv
    have hvlt : v.val < classCount m := v.isLt
    let L := (values m).eraseDups
    have hLlen : L.length = classCount m := rfl
    have hk : v.val < L.length := by simpa [hLlen] using hvlt
    have hmemL : L[v.val] ∈ L := List.getElem_mem hk
    have hmemvals : L[v.val] ∈ values m := List.mem_eraseDups.mp hmemL
    rcases exists_of_mem_values hmemvals with ⟨x, hx⟩
    have hnormx : normalize m x = v := by
      apply Fin.ext
      simp only [normalize]
      have hidx : List.idxOf (m x) L = v.val := by
        rw [hx]
        exact idxOf_getElem_nodup (eraseDups_nodup (values m)) hk
      exact hidx
    rw [List.mem_eraseDups]
    rw [values]
    exact List.mem_map.mpr ⟨x, List.mem_finRange x, hnormx⟩
  have hle1 := List.Nodup.length_le_of_subset hnod hsub1
  have hle2 := List.Nodup.length_le_of_subset hnodRange hsub2
  change (values (normalize m)).eraseDups.length = classCount m
  rw [List.length_finRange] at hle1 hle2
  omega

theorem classCount_normalizeNat {n : Nat} {α : Type} [BEq α] [LawfulBEq α]
    (m : FMap n α) : classCount (normalizeNat m) = classCount m := by
  let q := classCount m
  have hq : q ≤ n := length_eraseDups_le m
  have hnod : (values (normalizeNat m)).eraseDups.Nodup := eraseDups_nodup _
  have hnodIdx : (indexFinList n q hq).Nodup := nodup_indexFinList n q hq
  have hsub1 : (values (normalizeNat m)).eraseDups ⊆ indexFinList n q hq := by
    intro v hv
    have hmemvals : v ∈ values (normalizeNat m) := List.mem_eraseDups.mp hv
    rcases exists_of_mem_values hmemvals with ⟨x, hx⟩
    rw [← hx]
    rw [mem_indexFinList]
    have hLmem : m x ∈ (values m).eraseDups := by
      rw [List.mem_eraseDups]; exact mem_values m x
    have hidx := List.idxOf_lt_length_iff.mpr hLmem
    simpa [normalizeNat, q, classCount] using hidx
  have hsub2 : indexFinList n q hq ⊆ (values (normalizeNat m)).eraseDups := by
    intro v hv
    rw [mem_indexFinList] at hv
    let L := (values m).eraseDups
    have hLlen : L.length = q := rfl
    have hk : v.val < L.length := by simpa [hLlen] using hv
    have hmemL : L[v.val] ∈ L := List.getElem_mem hk
    have hmemvals : L[v.val] ∈ values m := List.mem_eraseDups.mp hmemL
    rcases exists_of_mem_values hmemvals with ⟨x, hx⟩
    have hnormx : normalizeNat m x = v := by
      apply Fin.ext
      simp only [normalizeNat]
      have hidx : List.idxOf (m x) L = v.val := by
        rw [hx]
        exact idxOf_getElem_nodup (eraseDups_nodup (values m)) hk
      exact hidx
    rw [List.mem_eraseDups]
    rw [values]
    exact List.mem_map.mpr ⟨x, List.mem_finRange x, hnormx⟩
  have hle1 := List.Nodup.length_le_of_subset hnod hsub1
  have hle2 := List.Nodup.length_le_of_subset hnodIdx hsub2
  rw [length_indexFinList] at hle1 hle2
  change (values (normalizeNat m)).eraseDups.length = q
  omega


/-! ## Meet, top and discrete partitions -/

/-- Common refinement of two partitions. -/
def meet {n : Nat} (p q : Part n) : Part n :=
  normalizeNat (fun x => (p x, q x))

/-- Coarsest partition (all points identified). -/
def top (n : Nat) : Part n :=
  normalizeNat (fun _ : Fin n => ())

/-- Finest partition (equality kernel). -/
def discrete (n : Nat) : Part n := id

theorem meet_refines_left {n : Nat} (p q : Part n) : Refines (meet p q) p := by
  intro x y h
  have hpq := (normalizeNat_kernel_iff (fun x => (p x, q x)) x y).mp h
  exact congrArg Prod.fst hpq

theorem meet_refines_right {n : Nat} (p q : Part n) : Refines (meet p q) q := by
  intro x y h
  have hpq := (normalizeNat_kernel_iff (fun x => (p x, q x)) x y).mp h
  exact congrArg Prod.snd hpq

theorem meet_refines_iff {n : Nat} (f p q : Part n) :
    Refines f (meet p q) ↔ Refines f p ∧ Refines f q := by
  constructor
  · intro h
    constructor
    · intro x y hf
      have hpq := (normalizeNat_kernel_iff (fun z => (p z, q z)) x y).mp (h x y hf)
      exact congrArg Prod.fst hpq
    · intro x y hf
      have hpq := (normalizeNat_kernel_iff (fun z => (p z, q z)) x y).mp (h x y hf)
      exact congrArg Prod.snd hpq
  · intro h x y hf
    apply (normalizeNat_kernel_iff (fun z => (p z, q z)) x y).mpr
    exact Prod.ext (h.1 x y hf) (h.2 x y hf)

theorem meet_comm {n : Nat} (p q : Part n) : KernelEq (meet p q) (meet q p) := by
  constructor
  · apply (meet_refines_iff (meet p q) q p).mpr
    constructor
    · exact meet_refines_right p q
    · exact meet_refines_left p q
  · apply (meet_refines_iff (meet q p) p q).mpr
    constructor
    · exact meet_refines_right q p
    · exact meet_refines_left q p

theorem meet_assoc {n : Nat} (p q r : Part n) :
    KernelEq (meet (meet p q) r) (meet p (meet q r)) := by
  constructor
  · apply (meet_refines_iff _ p (meet q r)).mpr
    constructor
    · exact refines_trans (meet_refines_left (meet p q) r) (meet_refines_left p q)
    · apply (meet_refines_iff _ q r).mpr
      constructor
      · exact refines_trans (meet_refines_left (meet p q) r) (meet_refines_right p q)
      · exact meet_refines_right (meet p q) r
  · have hpq : Refines (meet p (meet q r)) (meet p q) := by
      apply (meet_refines_iff _ p q).mpr
      constructor
      · exact meet_refines_left p (meet q r)
      · exact refines_trans (meet_refines_right p (meet q r)) (meet_refines_left q r)
    apply (meet_refines_iff _ (meet p q) r).mpr
    constructor
    · exact hpq
    · exact refines_trans (meet_refines_right p (meet q r)) (meet_refines_right q r)

theorem meet_idem {n : Nat} (p : Part n) : KernelEq (meet p p) p := by
  constructor
  · exact meet_refines_left p p
  · apply (meet_refines_iff p p p).mpr
    exact ⟨refines_refl p, refines_refl p⟩

theorem refines_top {n : Nat} (f : Part n) : Refines f (top n) := by
  intro x y _
  apply (normalizeNat_kernel_iff (fun _ : Fin n => ()) x y).mpr
  rfl

theorem discrete_refines {n : Nat} (p : Part n) : Refines (discrete n) p :=
  refines_discrete p

/-! ## Class-count monotonicity and meet product bound -/

def repIndex {n : Nat} {α : Type} [BEq α] [LawfulBEq α]
    (m : FMap n α) (u : α) (hu : u ∈ values m) : Fin n :=
  ⟨List.idxOf u (values m), by
    have hlt := List.idxOf_lt_length_iff.mpr hu
    simpa [values, List.length_map, List.length_finRange] using hlt⟩

theorem map_repIndex {n : Nat} {α : Type} [BEq α] [LawfulBEq α]
    (m : FMap n α) (u : α) (hu : u ∈ values m) :
    m (repIndex m u hu) = u := by
  let idx := List.idxOf u (values m)
  have hlt : idx < (values m).length := List.idxOf_lt_length_iff.mpr hu
  have hidxN : idx < n := by
    simpa [idx, values, List.length_map, List.length_finRange] using hlt
  have hidxV : idx < (List.finRange n).length := by
    simpa [List.length_finRange] using hidxN
  have h1 : (values m)[idx]? = some (m (repIndex m u hu)) := by
    change ((List.finRange n).map m)[idx]? = some (m (repIndex m u hu))
    rw [List.getElem?_map]
    have hfr : (List.finRange n)[idx]? = some (repIndex m u hu) := by
      rw [List.getElem?_eq_getElem hidxV]
      congr 1
      apply Fin.ext
      have hfr2 := List.getElem_finRange (n := n) (i := idx) hidxV
      rw [hfr2]
      rfl
    rw [hfr]
    rfl
  have h2 : (values m)[idx]? = some u := by
    rw [List.getElem?_eq_getElem hlt]
    have hget : (values m)[idx] = u := List.getElem_idxOf hlt
    rw [hget]
  have heq : some (m (repIndex m u hu)) = some u := h1.symm.trans h2
  exact Option.some.inj heq

theorem classCount_mono_of_refines {n : Nat} {p q : Part n}
    (h : Refines p q) : classCount q ≤ classCount p := by
  let Lp := (values p).eraseDups
  let Lq := (values q).eraseDups
  have hmemP : ∀ u ∈ Lp, u ∈ values p := fun u hu => List.mem_eraseDups.mp hu
  let mapped := List.pmap (fun u (hu : u ∈ values p) => q (repIndex p u hu)) Lp
    (fun u hu => hmemP u hu)
  have hsub : Lq ⊆ mapped := by
    intro v hv
    have hvvals : v ∈ values q := List.mem_eraseDups.mp hv
    rcases exists_of_mem_values hvvals with ⟨x, hx⟩
    have hpx : p x ∈ values p := mem_values p x
    have hpxL : p x ∈ Lp := by rw [List.mem_eraseDups]; exact hpx
    have hval := map_repIndex p (p x) hpx
    have hqeq : q (repIndex p (p x) hpx) = v := by
      have hpq : p (repIndex p (p x) hpx) = p x := hval
      have hqx := h x (repIndex p (p x) hpx) hpq.symm
      exact hqx.symm.trans hx
    apply List.mem_pmap.mpr
    refine ⟨p x, hpxL, ?_⟩
    simpa using hqeq
  have hnodq : Lq.Nodup := eraseDups_nodup (values q)
  have hle := List.Nodup.length_le_of_subset hnodq hsub
  have hlen : mapped.length = Lp.length := List.length_pmap
  change Lq.length ≤ Lp.length
  omega

private theorem length_flatMap_map {α β γ : Type} (l₁ : List α) (l₂ : List β)
    (f : α → β → γ) :
    (List.flatMap (fun a => List.map (fun b => f a b) l₂) l₁).length =
      l₁.length * l₂.length := by
  induction l₁ with
  | nil => simp
  | cons a as ih =>
    rw [List.flatMap_cons, List.length_append, List.length_map, ih,
      List.length_cons, Nat.succ_mul, Nat.add_comm]

theorem classCount_meet_le_mul {n : Nat} (p q : Part n) :
    classCount (meet p q) ≤ classCount p * classCount q := by
  let pairMap : FMap n (Fin n × Fin n) := fun x => (p x, q x)
  have hcc : classCount (meet p q) = classCount pairMap := classCount_normalizeNat pairMap
  let Lp := (values p).eraseDups
  let Lq := (values q).eraseDups
  let Lpair := (values pairMap).eraseDups
  let allPairs := List.flatMap (fun u => List.map (fun v => (u, v)) Lq) Lp
  have hsub : Lpair ⊆ allPairs := by
    intro uv huv
    have huvvals : uv ∈ values pairMap := List.mem_eraseDups.mp huv
    rcases exists_of_mem_values huvvals with ⟨x, hx⟩
    have hpx : p x ∈ Lp := by
      rw [List.mem_eraseDups]; exact mem_values p x
    have hqx : q x ∈ Lq := by
      rw [List.mem_eraseDups]; exact mem_values q x
    have heq : (p x, q x) = uv := hx
    rw [← heq]
    change (p x, q x) ∈ List.flatMap (fun u => List.map (fun v => (u, v)) Lq) Lp
    rw [List.mem_flatMap]
    refine ⟨p x, hpx, ?_⟩
    exact List.mem_map.mpr ⟨q x, hqx, rfl⟩
  have hnod : Lpair.Nodup := eraseDups_nodup (values pairMap)
  have hle := List.Nodup.length_le_of_subset hnod hsub
  have hlen := length_flatMap_map Lp Lq (fun u v => (u, v))
  have hcount : classCount pairMap = Lpair.length := rfl
  have hprod : classCount p * classCount q = Lp.length * Lq.length := rfl
  rw [hcc, hcount, hprod]
  rw [hlen] at hle
  exact hle

/-! ## Enumerating the 15 partitions of a four-element set -/

/-- Restricted-growth strings of length 4 (the Bell number `B_4 = 15`). -/
def partitionList4 : List (List Nat) :=
  [ [0, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0], [0, 0, 1, 1], [0, 0, 1, 2],
    [0, 1, 0, 0], [0, 1, 0, 1], [0, 1, 0, 2], [0, 1, 1, 0], [0, 1, 1, 1],
    [0, 1, 1, 2], [0, 1, 2, 0], [0, 1, 2, 1], [0, 1, 2, 2], [0, 1, 2, 3] ]

theorem partitionList4_length : partitionList4.length = 15 := by decide

theorem partitionList4_nodup : partitionList4.Nodup := by decide

def restrictedGrowthList (xs : List Nat) : Bool :=
  match xs with
  | [] => true
  | x :: rest =>
      x = 0 && rest.all (fun y => decide (y ≤ (xs.foldl max 0) + 1))

theorem partitionList4_restrictedGrowth :
    partitionList4.all restrictedGrowthList = true := by decide

theorem classCount_pos_of_pos {n : Nat} {α : Type} [BEq α] [LawfulBEq α]
    (hn : 0 < n) (m : FMap n α) : 0 < classCount m := by
  unfold classCount
  have hlen : (values m).length = n := by
    simp [values, List.length_map, List.length_finRange]
  have hne : values m ≠ [] := by
    intro h
    rw [h] at hlen
    simp at hlen
    omega
  cases hv : values m with
  | nil => contradiction
  | cons a as =>
    rw [List.eraseDups_cons]
    simp

end Partition
end NecessaryOrganization
