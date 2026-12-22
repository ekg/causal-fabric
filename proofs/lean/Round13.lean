import Contextual

/-!
# Round-13 Lean core: reference-free domains, morphisms, closure and charge

Mathlib-free Lean 4.37.1 core for Round-13 lemmas supporting the
reference-free programme: phase-domain segmentation on a finite ring,
interfaces/domain walls, morphisms between vacuum phases with
phase-displacement charge, a finite closure operator with a fixed-point bound
and a bounded-width growth obstruction, charge-preserving rewrite grammar
soundness, local-table/ECA agreement, reference-biased defect versus
domain-interface separation and gauge/non-identifiability witnesses.

Canonical conventions (as in `ROUND13_BRIEF.md`):

* ECA rule bit: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1` for left, centre
  and right neighbourhood bits `(l,c,h)`; `R in 0..255`.
* Finite ring/line: sites are `Nat` indices `0..n-1` on a declared ring of
  length `n`; ring neighbours wrap modulo `n`; ring configurations carry
  integer phase labels `c : Nat → Int`; no infinite-line boundary claim is
  made for the finite counting lemmas.
* Phase shift: `shiftPhase s c i = c i + s` adds a constant `s : Int` to every
  cell phase label (gauge origin change).  Phase differences and interface
  equality/inequality are invariant.
* Morphism: `PhaseMorph` records source and target phase labels; its
  phase-displacement charge is `morphCharge m = m.dst - m.src` (exact integer
  arithmetic).  A closed chain has equal first and last endpoint.
* Closure operator: a Boolean map `F` on `Nat → Bool` is monotone for pointwise
  implication and inflationary; configurations supported in `[0, n)` are the
  declared finite universe.  `iterateMap F k x` is `k`-fold iteration.
* Rewrite grammar: a declared finite list of rules on symbol lists; a rewrite
  step replaces a rule's left-hand side by its right-hand side inside a fixed
  context.  Charge soundness is conservation of the sum of symbol charges.
* Local table: `LocalTable` is a Boolean radius-one look-up table; agreement
  with `ecaBit R` gives agreement with `ecaStep R` at every horizon.

No Mathlib, no `sorry`, no `admit`.
-/

namespace ContextualProofs
namespace Round13

/-! ## Phase labels, interfaces and gate defects on a finite ring -/

/-- Change of phase origin: add `s` to every cell's phase label. -/
def shiftPhase (s : Int) (c : Nat → Int) : Nat → Int :=
  fun i => c i + s

/-- Interface indicator on the cyclic edge `i -> (i + 1) mod n`: true exactly
when the two endpoint phase labels differ. -/
def isInterface (n : Nat) (c : Nat → Int) (i : Nat) : Bool :=
  decide (c i ≠ c ((i + 1) % n))

/-- Number of interface/domain-wall edges on the declared ring of length `n`. -/
def interfaceCount (n : Nat) (c : Nat → Int) : Nat :=
  List.countP (isInterface n c) (List.range n)

/-- Number of cells whose phase label differs from a chosen reference phase
`φ` (a reference-relative defect count). -/
def defectCount (n : Nat) (c : Nat → Int) (φ : Int) : Nat :=
  List.countP (fun i => decide (c i ≠ φ)) (List.range n)

/-- A global phase-origin change preserves every interface edge. -/
theorem isInterface_shiftPhase (n : Nat) (s : Int) (c : Nat → Int) (i : Nat) :
    isInterface n (shiftPhase s c) i = isInterface n c i := by
  unfold isInterface shiftPhase
  by_cases h : c i = c ((i + 1) % n)
  · simp [h]
  · have h' : c i + s ≠ c ((i + 1) % n) + s := by omega
    simp [h, h']

/-- A global phase-origin change leaves the ring interface count invariant
(gauge invariance of the domain-wall descriptor). -/
theorem interfaceCount_shiftPhase (n : Nat) (s : Int) (c : Nat → Int) :
    interfaceCount n (shiftPhase s c) = interfaceCount n c := by
  unfold interfaceCount
  apply List.countP_congr
  intro i _
  rw [isInterface_shiftPhase]

/-- The number of interface edges never exceeds the ring length `n`. -/
theorem interfaceCount_le_length (n : Nat) (c : Nat → Int) :
    interfaceCount n c ≤ n := by
  unfold interfaceCount
  have h := List.countP_le_length (p := isInterface n c) (l := List.range n)
  simpa using h

/-- A global phase-origin change together with the matching change of the
reference phase leaves the reference-relative defect count invariant. -/
theorem defectCount_shiftPhase (n : Nat) (s : Int) (c : Nat → Int) (φ : Int) :
    defectCount n (shiftPhase s c) (φ + s) = defectCount n c φ := by
  unfold defectCount
  apply List.countP_congr
  intro i _
  unfold shiftPhase
  by_cases h : c i = φ
  · simp [h]
  · have h' : c i + s ≠ φ + s := by omega
    simp [h, h']

/-- Cyclically rotating a declared two-block decomposition of the domain list
preserves the number of segments. -/
theorem segmentList_length_rotate (xs ys : List Int) :
    (xs ++ ys).length = (ys ++ xs).length := by
  rw [List.length_append, List.length_append, Nat.add_comm]

/-! ## Exact integer charge algebra for phase morphisms -/

/-- Sum of an integer list (exact integer arithmetic). -/
def sumInt : List Int → Int
  | [] => 0
  | x :: xs => x + sumInt xs

private theorem sumInt_append (xs ys : List Int) :
    sumInt (xs ++ ys) = sumInt xs + sumInt ys := by
  induction xs with
  | nil => simp [sumInt]
  | cons x xs ih =>
      simp only [List.cons_append, sumInt, ih]
      omega

/-- Cyclically rotating a split of a list of interface charges preserves the
total charge (exact integer sum). -/
theorem chargeSum_rotate (xs ys : List Int) :
    sumInt (ys ++ xs) = sumInt (xs ++ ys) := by
  rw [sumInt_append, sumInt_append, Int.add_comm]

/-- Cyclic consecutive differences of a nonempty phase-label list, including
the closing edge from the last label back to the first. -/
def cycLinksAux (first : Int) : List Int → List Int
  | [] => []
  | [x] => [first - x]
  | x :: (y :: rest) => (y - x) :: cycLinksAux first (y :: rest)

def cycLinks : List Int → List Int
  | [] => []
  | a :: rest => cycLinksAux a (a :: rest)

private theorem sumInt_cycLinksAux (first x : Int) (xs : List Int) :
    sumInt (cycLinksAux first (x :: xs)) = first - x := by
  induction xs generalizing x with
  | nil => simp [cycLinksAux, sumInt]
  | cons y ys ih =>
      simp only [cycLinksAux, sumInt]
      rw [ih y]
      omega

/-- The closing edge makes the cyclic phase-displacement charges of any
nonempty segment list sum to zero (discrete closed-loop conservation). -/
theorem cycLinks_sum_zero (a : Int) (rest : List Int) :
    sumInt (cycLinks (a :: rest)) = 0 := by
  have h := sumInt_cycLinksAux a a rest
  simpa [cycLinks] using h

/-- A particle/interface morphism between two vacuum phases, represented by its
source and target phase labels. -/
structure PhaseMorph where
  src : Int
  dst : Int

/-- Phase-displacement charge `Q(A -> B) = φ_B - φ_A` in exact integers. -/
def morphCharge (m : PhaseMorph) : Int := m.dst - m.src

/-- Composition of endpoint-compatible phase morphisms. -/
def PhaseMorph.comp (m1 m2 : PhaseMorph) (_h : m1.dst = m2.src) : PhaseMorph :=
  { src := m1.src, dst := m2.dst }

/-- Identity morphism at phase `φ`. -/
def PhaseMorph.id (φ : Int) : PhaseMorph :=
  { src := φ, dst := φ }

/-- A phase-origin change applied to both endpoints of a morphism. -/
def PhaseMorph.phaseShift (s : Int) (m : PhaseMorph) : PhaseMorph :=
  { src := m.src + s, dst := m.dst + s }

/-- The identity morphism has zero phase-displacement charge. -/
theorem morphCharge_id (φ : Int) : morphCharge (PhaseMorph.id φ) = 0 := by
  simp [morphCharge, PhaseMorph.id]

/-- Phase-displacement charge is additive under composition of compatible
morphisms: `Q(m1 ∘ m2) = Q(m1) + Q(m2)`. -/
theorem morphCharge_comp (m1 m2 : PhaseMorph) (h : m1.dst = m2.src) :
    morphCharge (m1.comp m2 h) = morphCharge m1 + morphCharge m2 := by
  unfold morphCharge PhaseMorph.comp
  simp
  omega

/-- Shifting the phase origin of both endpoints leaves morphism charge
invariant. -/
theorem morphCharge_phaseShift (s : Int) (m : PhaseMorph) :
    morphCharge (PhaseMorph.phaseShift s m) = morphCharge m := by
  simp only [morphCharge, PhaseMorph.phaseShift]
  omega

/-- Morphism composition is associative on composable triples. -/
theorem morphComp_assoc (m1 m2 m3 : PhaseMorph)
    (h12 : m1.dst = m2.src) (h23 : m2.dst = m3.src) :
    (m1.comp m2 h12).comp m3 h23 = m1.comp (m2.comp m3 h23) h12 := rfl

/-- The identity morphism is a left unit for composition. -/
theorem morphComp_id_left (m : PhaseMorph) :
    (PhaseMorph.id m.src).comp m rfl = m := by
  cases m
  rfl

/-- The identity morphism is a right unit for composition. -/
theorem morphComp_id_right (m : PhaseMorph) :
    m.comp (PhaseMorph.id m.dst) rfl = m := by
  cases m
  rfl

/-- Linear consecutive differences of an endpoint list (no closing edge). -/
def chainLinks : List Int → List Int
  | [] => []
  | [_] => []
  | a :: (b :: rest) => (b - a) :: chainLinks (b :: rest)

/-- Open-chain telescoping: the sum of consecutive phase links from endpoint
`a` to endpoint `b` equals `b - a`. -/
theorem chainLinks_telescope (a : Int) (xs : List Int) (b : Int) :
    sumInt (chainLinks (a :: (xs ++ [b]))) = b - a := by
  induction xs generalizing a with
  | nil => simp [chainLinks, sumInt]
  | cons c cs ih =>
      simp only [List.cons_append, chainLinks, sumInt]
      rw [ih c]
      omega

/-- Closed-loop telescoping: a chain that returns to its starting phase has
total charge zero. -/
theorem closedChain_charge_zero (a : Int) (xs : List Int) :
    sumInt (chainLinks (a :: (xs ++ [a]))) = 0 := by
  rw [chainLinks_telescope]
  omega

/-! ## Finite closure operator: fixed point and growth obstruction -/

/-- `k`-fold iteration of a self-map. -/
def iterateMap {α : Type} (F : α → α) : Nat → α → α
  | 0, x => x
  | k + 1, x => F (iterateMap F k x)

/-- Number of `true` entries among indices `0, ..., n-1` of a Boolean line. -/
def countTrue (n : Nat) (x : Nat → Bool) : Nat :=
  match n with
  | 0 => 0
  | k + 1 => (if x k then 1 else 0) + countTrue k x

/-- Equal entries on `0, ..., n-1` give equal finite support counts. -/
theorem countTrue_congr (n : Nat) (x y : Nat → Bool)
    (h : ∀ i, i < n → x i = y i) : countTrue n x = countTrue n y := by
  induction n with
  | zero => rfl
  | succ k ih =>
      simp only [countTrue]
      rw [h k (Nat.lt_succ_self k), ih (fun i hi => h i (Nat.lt_succ_of_lt hi))]

/-- A finite support count is bounded by the window length `n`. -/
theorem countTrue_le_length (n : Nat) (x : Nat → Bool) :
    countTrue n x ≤ n := by
  induction n with
  | zero => simp [countTrue]
  | succ k ih =>
      simp only [countTrue]
      cases x k <;> simp <;> omega

/-- Pointwise implication on `0, ..., n-1` implies non-strict support-count
monotonicity. -/
theorem countTrue_mono (n : Nat) (x y : Nat → Bool)
    (h : ∀ i, i < n → x i = true → y i = true) :
    countTrue n x ≤ countTrue n y := by
  induction n with
  | zero => simp [countTrue]
  | succ k ih =>
      simp only [countTrue]
      have ihk := ih (fun i hi => h i (Nat.lt_succ_of_lt hi))
      cases hxk : x k with
      | false =>
          cases y k <;> simp <;> omega
      | true =>
          have hyk := h k (Nat.lt_succ_self k) hxk
          simp [hyk]
          omega

/-- A strict pointwise inclusion inside `0, ..., n-1` gives a strict support
count increase. -/
theorem countTrue_strict_of_witness (n : Nat) (x y : Nat → Bool)
    (hmono : ∀ i, i < n → x i = true → y i = true)
    (hw : ∃ i, i < n ∧ x i = false ∧ y i = true) :
    countTrue n x < countTrue n y := by
  induction n with
  | zero =>
      obtain ⟨i, hi, _⟩ := hw
      omega
  | succ k ih =>
      obtain ⟨i, hi, hxf, hyt⟩ := hw
      simp only [countTrue]
      by_cases hik : i < k
      · have hlt := ih (fun j hj => hmono j (Nat.lt_succ_of_lt hj))
          ⟨i, hik, hxf, hyt⟩
        have hkx : (if x k then 1 else 0) ≤ (if y k then 1 else 0) := by
          cases hxk : x k with
          | false => cases y k <;> simp
          | true =>
              have hyk := hmono k (Nat.lt_succ_self k) hxk
              simp [hyk]
        omega
      · have hik' : i = k := by omega
        subst i
        have hle := countTrue_mono k x y
          (fun j hj => hmono j (Nat.lt_succ_of_lt hj))
        simp [hxf, hyt]
        omega

/-- Monotonicity of iteration of a monotone Boolean map. -/
theorem iterateMap_monotone (F : (Nat → Bool) → (Nat → Bool)) (k : Nat)
    (hmono : ∀ x y, (∀ i, x i = true → y i = true) →
      ∀ i, F x i = true → F y i = true)
    (x y : Nat → Bool) (hxy : ∀ i, x i = true → y i = true) :
    ∀ i, iterateMap F k x i = true → iterateMap F k y i = true := by
  induction k with
  | zero => exact hxy
  | succ k ih => exact hmono _ _ ih

private /- supported configurations live in the declared finite window -/
def SupportedUpTo (n : Nat) (x : Nat → Bool) : Prop :=
  ∀ i, x i = true → i < n

private theorem iterateMap_supported (F : (Nat → Bool) → (Nat → Bool))
    (n k : Nat)
    (hpres : ∀ y, SupportedUpTo n y → SupportedUpTo n (F y))
    (x : Nat → Bool) (hx : SupportedUpTo n x) :
    SupportedUpTo n (iterateMap F k x) := by
  induction k with
  | zero => exact hx
  | succ k ih => exact hpres _ ih

private theorem closure_step_count_lt (F : (Nat → Bool) → (Nat → Bool))
    (n : Nat)
    (hinfl : ∀ x i, x i = true → F x i = true)
    (hpres : ∀ y, SupportedUpTo n y → SupportedUpTo n (F y))
    (y : Nat → Bool) (hy : SupportedUpTo n y) (hne : F y ≠ y) :
    countTrue n y < countTrue n (F y) := by
  have hex : ∃ i, F y i ≠ y i := by
    refine Classical.byContradiction ?_
    intro h
    apply hne
    funext i
    exact Classical.byContradiction (fun hdiff => h ⟨i, hdiff⟩)
  obtain ⟨i, hdiff⟩ := hex
  have hyfalse : y i = false := by
    cases hb : y i with
    | false => rfl
    | true =>
        have hFt := hinfl y i hb
        rw [hFt, hb] at hdiff
        exact absurd rfl hdiff
  have hFtrue : F y i = true := by
    rw [hyfalse] at hdiff
    cases hb : F y i with
    | true => rfl
    | false => exact absurd hb hdiff
  have hi : i < n := hpres y hy i hFtrue
  have hmono : ∀ j, j < n → y j = true → F y j = true :=
    fun j _ hj => hinfl y j hj
  exact countTrue_strict_of_witness n y (F y) hmono ⟨i, hi, hyfalse, hFtrue⟩

private theorem iterate_closed_or_count_ge (F : (Nat → Bool) → (Nat → Bool))
    (n : Nat)
    (hinfl : ∀ x i, x i = true → F x i = true)
    (hpres : ∀ y, SupportedUpTo n y → SupportedUpTo n (F y))
    (x : Nat → Bool) (hx : SupportedUpTo n x) :
    ∀ k, F (iterateMap F k x) = iterateMap F k x ∨
      k ≤ countTrue n (iterateMap F k x) := by
  intro k
  induction k with
  | zero =>
      by_cases hfix : F x = x
      · left; simpa [iterateMap] using hfix
      · right; exact Nat.zero_le _
  | succ k ih =>
      rcases ih with hfix | hge
      · left
        exact congrArg F hfix
      · by_cases hfix : F (iterateMap F k x) = iterateMap F k x
        · left
          exact congrArg F hfix
        · right
          have hsup : SupportedUpTo n (iterateMap F k x) :=
            iterateMap_supported F n k hpres x hx
          have hlt := closure_step_count_lt F n hinfl hpres _ hsup hfix
          have hcount : countTrue n (iterateMap F (k + 1) x) =
              countTrue n (F (iterateMap F k x)) := rfl
          omega

/-- Finite closure fixed point: for a monotone inflationary Boolean map on the
declared finite window `[0, n)`, iteration stabilises by step `n`. -/
theorem closure_iterate_fixed (F : (Nat → Bool) → (Nat → Bool)) (n : Nat)
    (x : Nat → Bool)
    (_hmono : ∀ x y, (∀ i, x i = true → y i = true) →
      ∀ i, F x i = true → F y i = true)
    (hinfl : ∀ x i, x i = true → F x i = true)
    (hpres : ∀ y, SupportedUpTo n y → SupportedUpTo n (F y))
    (hx : SupportedUpTo n x) :
    F (iterateMap F n x) = iterateMap F n x := by
  have h := iterate_closed_or_count_ge F n hinfl hpres x hx n
  rcases h with hfix | hge
  · exact hfix
  · have hy : SupportedUpTo n (iterateMap F n x) :=
      iterateMap_supported F n n hpres x hx
    refine Classical.byContradiction ?_
    intro hne
    have hlt := closure_step_count_lt F n hinfl hpres _ hy hne
    have hle := countTrue_le_length n (F (iterateMap F n x))
    omega

/-- Strictly increasing natural rank grows at least linearly from its initial
value (`r k ≥ r 0 + k`). -/
theorem strict_growth_ge (r : Nat → Nat) (h : ∀ k, r k < r (k + 1)) :
    ∀ k, r 0 + k ≤ r k := by
  intro k
  induction k with
  | zero => omega
  | succ k ih =>
      have hk := h k
      omega

/-- Growth obstruction: a rank sequence that strictly grows at every round
cannot stay below any finite cap `W` forever; some round within `W + 1` steps
must fail to grow (finite pigeonhole/closure obstruction). -/
theorem no_strict_growth_under_cap (W : Nat) (r : Nat → Nat)
    (h : ∀ k, r k < r (k + 1)) :
    ¬ (∀ k, r k ≤ W) := by
  intro hcap
  have hge := strict_growth_ge r h (W + 1)
  have hc := hcap (W + 1)
  omega

/-! ## Rewrite-grammar charge soundness and local-table/ECA agreement -/

/-- A declared rewrite rule on finite symbol lists. -/
structure RewriteRule (Sym : Type) where
  lhs : List Sym
  rhs : List Sym

/-- Sum of symbol charges over a finite list (exact integer arithmetic). -/
def listCharge {Sym : Type} (ch : Sym → Int) : List Sym → Int
  | [] => 0
  | s :: ss => ch s + listCharge ch ss

/-- Charge is additive over list concatenation. -/
theorem listCharge_append {Sym : Type} (ch : Sym → Int)
    (xs ys : List Sym) :
    listCharge ch (xs ++ ys) = listCharge ch xs + listCharge ch ys := by
  induction xs with
  | nil => simp [listCharge]
  | cons s ss ih =>
      simp only [List.cons_append, listCharge, ih]
      omega

/-- A single context rewrite step replaces one rule's left side by its right
side inside a fixed prefix/suffix context. -/
def RewriteStep {Sym : Type} (rules : List (RewriteRule Sym))
    (xs ys : List Sym) : Prop :=
  ∃ (pre suf : List Sym) (r : RewriteRule Sym),
    r ∈ rules ∧ xs = pre ++ r.lhs ++ suf ∧ ys = pre ++ r.rhs ++ suf

/-- If every declared rewrite rule is charge-balanced, every single rewrite step
preserves total charge. -/
theorem rewriteStep_preserves_charge {Sym : Type} (ch : Sym → Int)
    (rules : List (RewriteRule Sym))
    (hbal : ∀ r, r ∈ rules → listCharge ch r.lhs = listCharge ch r.rhs)
    {xs ys : List Sym} (h : RewriteStep rules xs ys) :
    listCharge ch xs = listCharge ch ys := by
  obtain ⟨pre, suf, r, hmem, hx, hy⟩ := h
  subst hx
  subst hy
  simp only [listCharge_append]
  rw [hbal r hmem]

/-- Reflexive-transitive closure of the declared rewrite relation. -/
inductive RewriteStar {Sym : Type} (rules : List (RewriteRule Sym)) :
    List Sym → List Sym → Prop
  | refl (xs : List Sym) : RewriteStar rules xs xs
  | tail {xs ys zs : List Sym} : RewriteStar rules xs ys →
      RewriteStep rules ys zs → RewriteStar rules xs zs

/-- Any finite sequence of declared rewrites preserves total charge when every
rule is charge-balanced. -/
theorem rewriteStar_preserves_charge {Sym : Type} (ch : Sym → Int)
    (rules : List (RewriteRule Sym))
    (hbal : ∀ r, r ∈ rules → listCharge ch r.lhs = listCharge ch r.rhs)
    {xs ys : List Sym} (h : RewriteStar rules xs ys) :
    listCharge ch xs = listCharge ch ys := by
  induction h with
  | refl => rfl
  | tail _ hstep ih =>
      rw [ih, rewriteStep_preserves_charge ch rules hbal hstep]

/-- Horizon form: a trajectory whose every step is a declared charge-balanced
rewrite has the same total charge at every horizon. -/
theorem rewriteHorizon_preserves_charge {Sym : Type} (ch : Sym → Int)
    (rules : List (RewriteRule Sym))
    (hbal : ∀ r, r ∈ rules → listCharge ch r.lhs = listCharge ch r.rhs)
    (seq : Nat → List Sym)
    (hstep : ∀ k, RewriteStep rules (seq k) (seq (k + 1)))
    (h : Nat) : listCharge ch (seq 0) = listCharge ch (seq h) := by
  induction h with
  | zero => rfl
  | succ h ih =>
      rw [ih, rewriteStep_preserves_charge ch rules hbal (hstep h)]

/-- Canonical ECA local rule bit `(R >> (4*l + 2*c + h)) & 1`. -/
def ecaBit (R : Nat) (l c h : Bool) : Bool :=
  Nat.testBit R (4 * (if l then 1 else 0) + 2 * (if c then 1 else 0)
    + (if h then 1 else 0))

/-- One synchronous radius-one ECA update on an `Int`-indexed line. -/
def ecaStep (R : Nat) (u : Int → Bool) : Int → Bool :=
  fun i => ecaBit R (u (i + (-1))) (u i) (u (i + 1))

/-- A declared radius-one local Boolean table. -/
def LocalTable : Type := Bool → Bool → Bool → Bool

/-- The global step induced by a declared local table. -/
def tableStep (T : LocalTable) (u : Int → Bool) : Int → Bool :=
  fun i => T (u (i + (-1))) (u i) (u (i + 1))

/-- Declared Rule-102 local table `(l, c, h) ↦ c XOR h`. -/
def rule102Table : LocalTable := fun _ c h => c ^^ h

/-- The declared Rule-102 table agrees entrywise with the canonical ECA bit
function `ecaBit 102` (8-entry kernel check). -/
theorem rule102Table_matches_ecaBit (l c h : Bool) :
    rule102Table l c h = ecaBit 102 l c h := by
  cases l <;> cases c <;> cases h <;> decide

/-- A local table that agrees entrywise with `ecaBit R` induces the same
one-step global map as `ecaStep R`. -/
theorem tableStep_agrees_ecaStep (T : LocalTable) (R : Nat)
    (hmatch : ∀ l c h, T l c h = ecaBit R l c h)
    (u : Int → Bool) : tableStep T u = ecaStep R u := by
  funext i
  unfold tableStep ecaStep
  exact hmatch _ _ _

/-- Agreement of a declared local table with `ecaBit R` implies agreement of
the table trajectory and the ECA trajectory at every horizon. -/
theorem tableEvolve_agrees_eca (T : LocalTable) (R : Nat)
    (hmatch : ∀ l c h, T l c h = ecaBit R l c h)
    (t : Nat) (u : Int → Bool) :
    iterateMap (tableStep T) t u = iterateMap (ecaStep R) t u := by
  induction t with
  | zero => rfl
  | succ k ih =>
      simp only [iterateMap]
      rw [ih, tableStep_agrees_ecaStep T R hmatch]

/-- The Rule-102 table trajectory agrees with the canonical Rule-102 ECA
trajectory at every declared horizon. -/
theorem rule102Evolve_agrees_eca (t : Nat) (u : Int → Bool) :
    iterateMap (tableStep rule102Table) t u =
      iterateMap (ecaStep 102) t u :=
  tableEvolve_agrees_eca rule102Table 102 rule102Table_matches_ecaBit t u

/-! ## Reference-biased defect versus interface: two-phase domain -/

/-- Two-domain phase configuration on a ring: cells `0..a-1` carry phase `0`,
cells `a..` carry phase `6` (the declared reference phase is `0`). -/
def twoDomain (a : Nat) : Nat → Int :=
  fun i => if i < a then 0 else 6

private theorem countP_range_ge (n a : Nat) :
    List.countP (fun i => decide (a ≤ i)) (List.range n) = n - a := by
  induction n with
  | zero => simp
  | succ k ih =>
      rw [List.range_succ, List.countP_append, ih]
      have hlast : List.countP (fun i => decide (a ≤ i)) [k] =
          (if a ≤ k then 1 else 0) := by
        rw [List.countP_cons]
        simp
      rw [hlast]
      by_cases h : a ≤ k
      · simp [h]; omega
      · have h' : ¬ (a ≤ k) := h
        simp [h']; omega

private theorem countP_range_single (n p : Nat) :
    List.countP (fun i => decide (i = p)) (List.range n) =
      (if p < n then 1 else 0) := by
  induction n with
  | zero => simp
  | succ k ih =>
      rw [List.range_succ, List.countP_append, ih]
      have hlast : List.countP (fun i => decide (i = p)) [k] =
          (if k = p then 1 else 0) := by
        rw [List.countP_cons]
        simp
      rw [hlast]
      by_cases hpk : p < k
      · have hkp : ¬ (k = p) := by omega
        have hp' : p < k + 1 := by omega
        simp [hpk, hkp, hp']
      · by_cases heq : p = k
        · subst p
          simp
        · have hkp : ¬ (k = p) := by omega
          have hp' : ¬ (p < k + 1) := by omega
          simp [hpk, hkp, hp']

private theorem countP_range_two (n p q : Nat) (hpq : p < q) (hq : q < n) :
    List.countP (fun i => decide (i = p ∨ i = q)) (List.range n) = 2 := by
  induction n with
  | zero => omega
  | succ k ih =>
      by_cases hqk : q < k
      · have ihk := ih hqk
        rw [List.range_succ, List.countP_append, ihk]
        have hlast : List.countP (fun i => decide (i = p ∨ i = q)) [k] = 0 := by
          have hne1 : k ≠ p := by omega
          have hne2 : k ≠ q := by omega
          rw [List.countP_cons]
          simp [hne1, hne2]
        rw [hlast]
      · have hq' : q = k := by omega
        subst q
        have hcongr : List.countP (fun i => decide (i = p ∨ i = k))
              (List.range k) =
            List.countP (fun i => decide (i = p)) (List.range k) := by
          apply List.countP_congr
          intro i hi
          have hik : i < k := List.mem_range.mp hi
          have hnek : i ≠ k := by omega
          simp [hnek]
        rw [List.range_succ, List.countP_append, hcongr, countP_range_single]
        have hpk : p < k := hpq
        have hlast : List.countP (fun i => decide (i = p ∨ i = k)) [k] = 1 := by
          rw [List.countP_cons]
          simp
        rw [hlast]
        simp [hpk]

/-- Reference-relative defect count of the two-phase domain configuration
equals the size `b` of the second domain. -/
theorem defectCount_twoDomain (a b : Nat) (_ha : 0 < a) (_hb : 0 < b) :
    defectCount (a + b) (twoDomain a) 0 = b := by
  unfold defectCount
  have hcongr :
      List.countP (fun i => decide (twoDomain a i ≠ 0)) (List.range (a + b)) =
      List.countP (fun i => decide (a ≤ i)) (List.range (a + b)) := by
    apply List.countP_congr
    intro i _
    unfold twoDomain
    by_cases h : i < a
    · have hge : ¬ (a ≤ i) := by omega
      simp [h, hge]
    · have hge : a ≤ i := by omega
      simp [h, hge]
  rw [hcongr, countP_range_ge]
  omega

/-- The two-phase domain configuration has exactly two interface edges,
independently of the second domain size `b`. -/
theorem interfaceCount_twoDomain (a b : Nat) (ha : 0 < a) (hb : 0 < b) :
    interfaceCount (a + b) (twoDomain a) = 2 := by
  unfold interfaceCount
  have hcongr :
      List.countP (isInterface (a + b) (twoDomain a)) (List.range (a + b)) =
      List.countP (fun i => decide (i = a - 1 ∨ i = a + b - 1))
        (List.range (a + b)) := by
    apply List.countP_congr
    intro i hi
    have hi_lt : i < a + b := List.mem_range.mp hi
    unfold isInterface
    by_cases hlast : i = a + b - 1
    · subst i
      have h1 : a + b - 1 + 1 = a + b := by omega
      have hmod : (a + b - 1 + 1) % (a + b) = 0 := by
        rw [h1, Nat.mod_self]
      have hnotlt : ¬ (a + b - 1 < a) := by omega
      simp [twoDomain, h1, hnotlt, ha]
    · have hsucc : i + 1 < a + b := by omega
      have hmod : (i + 1) % (a + b) = i + 1 :=
        Nat.mod_eq_of_lt hsucc
      rw [hmod]
      by_cases hlt : i < a - 1
      · have hnot1 : i ≠ a - 1 := by omega
        have hnot2 : i ≠ a + b - 1 := hlast
        have hia : i < a := by omega
        have hi1a : i + 1 < a := by omega
        simp [twoDomain, hnot1, hnot2, hia, hi1a]
      · by_cases heq : i = a - 1
        · subst i
          have h1 : a - 1 < a := by omega
          have h2 : ¬ (a - 1 + 1 < a) := by omega
          have hnot2 : a - 1 ≠ a + b - 1 := by omega
          simp [twoDomain, h1, h2, hnot2]
        · have hge : a ≤ i := by omega
          have hge1 : a ≤ i + 1 := by omega
          have hnot1 : i ≠ a - 1 := heq
          have hnot2 : i ≠ a + b - 1 := hlast
          have hnotlt_i : ¬ (i < a) := by omega
          have hnotlt_i1 : ¬ (i + 1 < a) := by omega
          simp [twoDomain, hnotlt_i, hnotlt_i1, hnot1, hnot2]
  rw [hcongr]
  have htwo := countP_range_two (a + b) (a - 1) (a + b - 1)
    (by omega) (by omega)
  exact htwo

/-- Constructive separation: for every declared domain size `b > 0` there is a
ring configuration with defect count `b` relative to phase `0` and interface
count exactly `2`; hence reference-biased defect support can grow with domain
size while the interface boundary stays fixed. -/
theorem defect_grows_interface_bounded (b : Nat) (hb : 0 < b) :
    ∃ (n : Nat) (c : Nat → Int),
      interfaceCount n c = 2 ∧ defectCount n c 0 = b := by
  refine ⟨1 + b, twoDomain 1, ?_, ?_⟩
  · exact interfaceCount_twoDomain 1 b (by omega) hb
  · exact defectCount_twoDomain 1 b (by omega) hb

/-! ## Gauge / non-identifiability witness -/

/-- Finite observation of a declared cyclic segment-phase list: segment count,
nonzero interface-link count and the cyclic link-charge list. -/
def segmentObservation (phases : List Int) : Nat × Nat × List Int :=
  (phases.length,
   List.countP (fun x => decide (x ≠ 0)) (cycLinks phases),
   cycLinks phases)

/-- Non-identifiability witness: the distinct segmentations `[0, 6]` and
`[5, 11]` have identical finite observations (segment count, interface count
and cyclic charge list), because they differ only by a global phase-origin
shift; absolute phase origin is therefore not identifiable from this finite
descriptor. -/
theorem phaseOrigin_not_identifiable :
    [0, 6] ≠ [5, 11] ∧
      segmentObservation [0, 6] = segmentObservation [5, 11] := by
  decide

end Round13
end ContextualProofs
