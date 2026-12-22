/-!
# Exact algebraic certificate lemmas for the geometry lane

This file checks the rational arithmetic behind:

1. the Euclidean price identity on tripartite EPR/GHZ normal forms;
2. the general pair/triple price identity in terms of local entropies s_A,s_B,s_C;
3. the unit-arm tripod relation `2 * sum e + (8/3) * g = s_A+s_B+s_C - g/3`;
4. calibration-pair equalities and the tripod predictions
   `16t/3` vs `6t` (raw) and `2t` vs `9t/4` (normalized by 8/3).

No Mathlib is required.  Rational formulas are stated directly over `Rat`;
integer-scaled polynomial identities are also stated and proved over `Int` as
independent certificates.
-/

namespace GeometryProofs

/-! ## EPR/GHZ normal-form local entropies -/

def sA (eAB eAC g : Int) : Int := eAB + eAC + g
def sB (eAB eBC g : Int) : Int := eAB + eBC + g
def sC (eBC eCA g : Int) : Int := eBC + eCA + g

def sAr (eAB eAC g : Rat) : Rat := eAB + eAC + g
def sBr (eAB eBC g : Rat) : Rat := eAB + eBC + g
def sCr (eBC eCA g : Rat) : Rat := eBC + eCA + g

/-- The integer combination `s_A + s_B - s_C` isolates the AB edge count and g. -/
theorem sA_add_sB_sub_sC (eAB eBC eCA g : Int) :
    sA eAB eCA g + sB eAB eBC g - sC eBC eCA g = 2 * eAB + g := by
  unfold sA sB sC
  omega

theorem sA_add_sB_sub_sC_rat (eAB eBC eCA g : Rat) :
    sAr eAB eCA g + sBr eAB eBC g - sCr eBC eCA g = 2 * eAB + g := by
  unfold sAr sBr sCr
  grind

/-- The same identity for the BC and CA pairs. -/
theorem sB_add_sC_sub_sA_rat (eAB eBC eCA g : Rat) :
    sBr eAB eBC g + sCr eBC eCA g - sAr eAB eCA g = 2 * eBC + g := by
  unfold sAr sBr sCr
  grind

theorem sC_add_sA_sub_sB_rat (eAB eBC eCA g : Rat) :
    sCr eBC eCA g + sAr eAB eCA g - sBr eAB eBC g = 2 * eCA + g := by
  unfold sAr sBr sCr
  grind

/-! ## Euclidean price identity -/

/-- Integer-scaled (multiply by 2) polynomial form of the Euclidean identity

  sum_{i<j} e_ij d_ij + g (d_AB+d_BC+d_CA)/2
    = sum_{i<j} d_ij (s_i+s_j-s_k)/2.
-/
theorem euclidean_price_scaled (eAB eBC eCA g dAB dBC dCA : Int) :
    2 * (eAB * dAB + eBC * dBC + eCA * dCA) + g * (dAB + dBC + dCA)
      = dAB * (sA eAB eCA g + sB eAB eBC g - sC eBC eCA g)
      + dBC * (sB eAB eBC g + sC eBC eCA g - sA eAB eCA g)
      + dCA * (sC eBC eCA g + sA eAB eCA g - sB eAB eBC g) := by
  unfold sA sB sC
  grind

/-- Rational form of the Euclidean price identity on EPR/GHZ normal forms. -/
theorem euclidean_price_rat (eAB eBC eCA g dAB dBC dCA : Rat) :
    (eAB * dAB + eBC * dBC + eCA * dCA) + g * (dAB + dBC + dCA) / 2
      = (dAB * (sAr eAB eCA g + sBr eAB eBC g - sCr eBC eCA g)
        + dBC * (sBr eAB eBC g + sCr eBC eCA g - sAr eAB eCA g)
        + dCA * (sCr eBC eCA g + sAr eAB eCA g - sBr eAB eBC g)) / 2 := by
  have hAB := sA_add_sB_sub_sC_rat eAB eBC eCA g
  have hBC := sB_add_sC_sub_sA_rat eAB eBC eCA g
  have hCA := sC_add_sA_sub_sB_rat eAB eBC eCA g
  rw [hAB, hBC, hCA]
  grind

/-- The right-hand side expressed only through the three local entropies. -/
theorem euclidean_price_rat_s_form (eAB eBC eCA g dAB dBC dCA : Rat) :
    (eAB * dAB + eBC * dBC + eCA * dCA) + g * (dAB + dBC + dCA) / 2
      = (dAB * (sAr eAB eCA g + sBr eAB eBC g - sCr eBC eCA g)
        + dBC * (sBr eAB eBC g + sCr eBC eCA g - sAr eAB eCA g)
        + dCA * (sCr eBC eCA g + sAr eAB eCA g - sBr eAB eBC g)) / 2 :=
  euclidean_price_rat eAB eBC eCA g dAB dBC dCA

/-! ## General pair/triple price relation and tripod specialization -/

/-- For arbitrary pair price `p` and triple price `c`:
  p*(sum e) + c*g = (p/2)*(s_A+s_B+s_C) + (c - 3p/2)*g.
  This covers arbitrary shared-label weights as well (e,g,p,c are rational). -/
theorem price_s_relation_rat (eAB eBC eCA g p c : Rat) :
    p * (eAB + eBC + eCA) + c * g
      = (p / 2) * (sAr eAB eCA g + sBr eAB eBC g + sCr eBC eCA g)
        + (c - 3 * p / 2) * g := by
  unfold sAr sBr sCr
  grind

/-- The unit-arm tripod relation:
  `2 * sum e + (8/3) * g = s_A+s_B+s_C - g/3`. -/
theorem tripod_relation_rat (eAB eBC eCA g : Rat) :
    2 * (eAB + eBC + eCA) + (8 / 3) * g
      = (sAr eAB eCA g + sBr eAB eBC g + sCr eBC eCA g) - g / 3 := by
  unfold sAr sBr sCr
  grind

/-- Integer-scaled (multiply by 3) form of the tripod relation. -/
theorem tripod_relation_scaled (eAB eBC eCA g : Int) :
    6 * (eAB + eBC + eCA) + 8 * g
      = 3 * (sA eAB eCA g + sB eAB eBC g + sC eBC eCA g) - g := by
  unfold sA sB sC
  omega

/-! ## Calibration pair and scaled predictions -/

/-- Rule 90 at t copies has counts (0,0,0;2t); Rule 102 has (t,t,t;0). -/
theorem calibration_s_equal_rat (t : Rat) :
    sAr 0 0 (2 * t) = 2 * t
      ∧ sBr 0 0 (2 * t) = 2 * t
      ∧ sCr 0 0 (2 * t) = 2 * t
      ∧ sAr t t 0 = 2 * t
      ∧ sBr t t 0 = 2 * t
      ∧ sCr t t 0 = 2 * t := by
  unfold sAr sBr sCr
  grind

/-- Euclidean price is identical for the calibration pair for every distance triple. -/
theorem calibration_euclidean_equal_rat (dAB dBC dCA : Rat) :
    (0 * dAB + 0 * dBC + 0 * dCA) + (2 : Rat) * (dAB + dBC + dCA) / 2
      = (1 * dAB + 1 * dBC + 1 * dCA) + (0 : Rat) * (dAB + dBC + dCA) / 2 := by
  grind

/-- Integer-scaled Euclidean price comparison for the calibration pair. -/
theorem calibration_euclidean_equal_int (dAB dBC dCA : Int) :
    2 * (0 * dAB + 0 * dBC + 0 * dCA) + 2 * (dAB + dBC + dCA)
      = 2 * (1 * dAB + 1 * dBC + 1 * dCA) + 0 * (dAB + dBC + dCA) := by
  grind

theorem rule90_tripod_price_rat (t : Rat) :
    2 * (0 + 0 + 0) + (8 / 3) * (2 * t) = 16 * t / 3 := by
  grind

theorem rule102_tripod_price_rat (t : Rat) :
    2 * (t + t + t) + (8 / 3) * 0 = 6 * t := by
  grind

/-- Dividing by the GHZ tripod price 8/3 gives normalized shared-bit bounds. -/
theorem rule90_normalized_bound_rat (t : Rat) :
    (3 / 8) * (2 * (0 + 0 + 0) + (8 / 3) * (2 * t)) = 2 * t := by
  grind

theorem rule102_normalized_bound_rat (t : Rat) :
    (3 / 8) * (2 * (t + t + t) + (8 / 3) * 0) = 9 * t / 4 := by
  grind

/-- The normalized tripod gap is t/4 (raw gap 2t/3 divided by 8/3). -/
theorem normalized_tripod_gap_rat (t : Rat) :
    (3 / 8) * (2 * (t + t + t) + (8 / 3) * 0)
      - (3 / 8) * (2 * (0 + 0 + 0) + (8 / 3) * (2 * t)) = t / 4 := by
  grind

/-- At t=1, the tripod lower bound on log2(d) is 9/4 and the Euclidean one is 2. -/
theorem t1_normalized_bounds :
    (3 / 8) * (2 * ((1 : Rat) + 1 + 1)) = 9 / 4
      ∧ (3 / 8) * (2 * ((0 : Rat) + 0 + 0) + (8 / 3) * (2 * 1)) = 2 := by
  constructor <;> grind

/-! ## Round 2: N=9, t=3 frame-witness arithmetic

All statements are integer-scaled exact identities; a rational formula p/q is
represented by its cross-multiplied integer equation.  For example,
`6*E + 8*g = 34` says `3*P_tripod = 34`, i.e. `P_tripod = 34/3`; and
`4*34 = 8*17` says `P_tripod/(8/3) = 17/4`. -/

/-- Rule 90 frame (0,4): g=2, e_total=3, s_sum=12.
    3*P_tripod=34 (so P_tripod=34/3); normalized P/(8/3)=17/4;
    Euclidean unit-arm price 12 and its normalization 4;
    3*s_sum - g = 34 matches 3*P_tripod. -/
theorem witness_rule90_frame_prices :
    (6 * 3 + 8 * 2 = (34 : Int))
      ∧ (4 * 34 = 8 * 17)
      ∧ (2 * 3 + 3 * 2 = 12)
      ∧ (12 = 3 * 4)
      ∧ (3 * 12 - 2 = 34) := by
  decide

/-- Rule 102 optimized dihedral frame (1,1): g=6, e=0.
    3*P_tripod=48 (P_tripod=16); normalized 6; Euclidean 18 and 18/3=6. -/
theorem witness_rule102_opt_prices :
    (6 * 0 + 8 * 6 = (48 : Int))
      ∧ (48 = 8 * 6)
      ∧ (2 * 0 + 3 * 6 = 18)
      ∧ (18 = 3 * 6) := by
  decide

/-- Arbitrary-output-permutation Rule 102 minimum: g=3, e_total=3.
    3*P_tripod=42 (P_tripod=14); normalized 21/4 via 4*42=8*21;
    Euclidean 15 and 15/3=5. -/
theorem witness_rule102_perm_prices :
    (6 * 3 + 8 * 3 = (42 : Int))
      ∧ (4 * 42 = 8 * 21)
      ∧ (2 * 3 + 3 * 3 = 15)
      ∧ (15 = 3 * 5) := by
  decide

/-- Fixed-lab pair has equal Euclidean price 18 at s=(6,6,6); tripod price
    separates g=6 (3P=48 -> P=16) from g=0,e_total=9 (3P=54 -> P=18),
    normalized 54/8=27/4 via 4*54=8*27. -/
theorem witness_lab_prices :
    (2 * 0 + 3 * 6 = (18 : Int))
      ∧ (2 * 9 + 0 = 18)
      ∧ (6 * 0 + 8 * 6 = 48)
      ∧ (6 * 9 + 8 * 0 = 54)
      ∧ (4 * 54 = 8 * 27) := by
  decide

/-- Alder-Strassen arithmetic for the witness:
    M_2^{direct sum 4}: 2*16-4=28; M_2^{direct sum 8}: 2*32-8=56;
    M_8: 2*64-1=127; rank ratios 64/28=16/7 and 56/28=2. -/
theorem witness_alder_strassen_arithmetic :
    (2 * 16 - 4 = (28 : Int))
      ∧ (2 * 32 - 8 = (56 : Int))
      ∧ (2 * 64 - 1 = (127 : Int))
      ∧ (64 * 7 = 28 * 16)
      ∧ (56 = 28 * 2) := by
  decide

end GeometryProofs
