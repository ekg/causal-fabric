# Round-18 Wave-11 lane `round18_ca_nonlinear3` — nonlinear streaming memory, composition law, orientation asymmetry and exact small-window classification

Owner `round18-ca-nonlinear3` (claim prefix `R18CNL3-`, round 18, base commit
`a597269`). Owned paths: `experiments/round18_ca_nonlinear3/**` and
`tests/test_round18_ca_nonlinear3.py`. Sibling lanes are read only as committed
text (`notes.md`, `claims.tsv`, `data/results.json`), never imported or edited.

```
python3 -m experiments.round18_ca_nonlinear3.run_all     # ~8 s, writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round18_ca_nonlinear3.py # exact assertions
```

All central arithmetic is exact: Python integers, GF(2) truth tables as integer
bit masks, exact Myhill–Nerode partition refinement of the de Bruijn Mealy
machine, exact finite local composition, exact ring lifts and exact finite
conjugation by `sigma_m`, exact integer Gram matrices with integer
characteristic polynomials (Faddeev–LeVerrier over `Z`). **No floating point,
no randomness, no wall clock, no third-party library, no sibling-lane import**
(static AST scan in the test). Bounded scans certify only their declared caps
(`data/results.json["conventions"]["caps"]`); every all-`n`/all-`u` statement is
proved analytically in this file. Status labels: **proved**, **independently
reproduced**, **conjectural**, **refuted**.

Web-search startup response ids: `my10n3wrvlhlri`, `my10n5i90gpqot`.
Primary `fetch_content` response ids: `my10nkhsvqddak` (Levine 1992, Complex
Systems 6, 163–178, full 16-page PDF), `my10nrh3fgg1v7` (Mihov–Schulz 2018
pre-publication PDF, first 100 pages). Exact URLs, quote hashes and caveats are
in `data/results.json["sources"]`; read-only lineage hashes are in
`data/results.json["provenance_sha256"]`.

---

## 0. What is new relative to the committed Round-18 CA lanes

The committed CA lanes established: the matched complete-spectrum Rule-150 pair
and its fixed-layout/layout-minimised causal cost vectors (`R18CA-`,
`R18CAG-`, `R18CAA-`, `R18CP2-`, `R18CI2-`), the GF(2)-linear and
extreme-permutive streaming formula `q_min = 2^{max(0,b)-a}` and delay
monotonicity (`R18CM3-02/03`), the complete radius-one ECA state-count
classification (`R18CM3-05`), composition submultiplicativity and its ring/layout
failures (`R18CM3-06`), the Frobenius layout no-go (`R18CM3-07`), the b=2
partitioned classification (`R18CM3-08`) and the bounded n=4 nonlinear power
pair (`R18CM3-09`, `R18CAN-12`). What remained open or undecided:

1. when the composition inequality `q_min(f o g) <= q_min(f) q_min(g)` is an
   *equality* for nonlinear rules (the committed positive results were linear);
2. whether `q_min(f^m) = q_min(f)^m` holds for **nonlinear** repeated execution
   (committed only for `GF(2)`-linear `B_h^m` in the unwrapped regime);
3. exact `q_min` classification beyond the 256 radius-one rules — the
   "general nonlinear state complexity" open question;
4. a first-principles statement of *why* causal direction matters (committed
   `R18CM3-03` recorded the 3-state right-permutive-only rules as an
   observation without an exact family formula);
5. exact layout/orientation behaviour of nonlinear rules under unit relabelling.

**New results in one paragraph.** `R18CNL3-02` proves the **left-permutive
composition law**: composing two rules that are permutive in their *minimal*
dependency offset yields exactly additive dependency endpoints, preserved
left-permutivity, exact `q_min(f o g) = 2^{max(0,b_f+b_g)-a_f-a_g}`, an exact
equality criterion for submultiplicativity (strict defect only when `b_f, b_g`
have opposite signs with `b_f+b_g<0`, defect exponent
`max(0,b_f)+max(0,b_g)`), and as a corollary **exact repeated-execution
multiplicativity `q_min(f^m) = q_min(f)^m` for every left-permutive rule,
nonlinear included, all radii**. `R18CNL3-03` proves the **two-offset theorem**
(`|D| = 2`, `max D >= 0` ⟹ `q_min = 2^{b-a}`) and the matching `max D < 0`
counterexample (`AND` on `{-2,-1}`: `q_min = 3 < 4`). `R18CNL3-04` proves the
**one-sided-permutive dilation theorem**: `y_i = x_{i+u} XOR phi(x_{i-u},x_i)`
has exact `q_min = (f0+f1)^u`, i.e. `3^u` for the eight two-variable `phi` with
one non-constant column and `4^u` for `phi in {XOR, XNOR}`, while the
left-permutive dilation `y_i = x_{i-u} XOR phi(x_i,x_{i+u})` always has
`q_min = 4^u` — an exact exponential **causal-orientation asymmetry `(4/3)^u`**
at identical dependency offsets; on rings `n = 5,7` the unit-conjugation orbit
of the 10 left-permutive full-dependency ECA rules realises exactly this ladder
(`rho(Phi_m) = circ(m^{-1})`, `q_min = 4^u` for `u>0`, `3^{|u|}` or `4^{|u|}`
for `u<0`). `R18CNL3-05` gives the **exhaustive exact classification of all
65 536 binary local rules on the four-cell window `(-1,0,1,2)`** (state-count
distribution `{1:8, 2:32, 3:176, 4:1384, 5:4176, 6:11456, 7:27584, 8:20720}`,
exact joint `(D,q_min)` table, permutivity sufficient but not necessary,
0 delay-monotonicity violations). Honest negatives are recorded: no
`B(T)`-based reading of any cost, no general closed form beyond the proved
classes, and no all-`n` nonlinear matched-spectrum separation.

---

## 1. Declared models, conventions and caps (R18CNL3-01)

Machine-readable in `data/results.json["conventions"]`.

### 1.1 Model L (binary local rules on the bi-infinite stream)

| item | declaration |
|---|---|
| rule | pair `(offsets, table)`: strictly increasing tuple `offsets ⊂ Z` and integer bit mask `table`; `y_i = f(x) = f((x_{i+o})_{o in offsets})`, bit `j` of the table index is the input at `offsets[j]` |
| reduction | `D(f) = {o in offsets : exists x with f(x) != f(x xor e_o)}`; the reduced rule uses only `D(f)` (non-dependency window bits set to 0) |
| interval | `a = min D`, `b = max D`; constant rules have `D = {}` and `q_min = 1` |
| ECA window | `offsets = (1, 0, -1)` so the table index is `h + 2c + 4l` = standard Wolfram code (Levine 1992 §4.1 numbering; Kari 2024 §1.5 as committed text) |
| four-cell window | `offsets = (-1, 0, 1, 2)`, index `= x_{i-1} + 2x_i + 4x_{i+1} + 8x_{i+2}` (`W4_OFFSETS`) |
| permutivity | `f` is *permutive in offset `o`* iff flipping the bit at `o` flips the output for every fixed assignment of the other dependency bits; *left-permutive* iff `D(f) != {}` and permutive in `a = min D`; *right-permutive* iff permutive in `b = max D` |
| local composition | `(f o g)(x)_i = f((g(x)_j)_{j in offsets_f})`, exact truth-table composition, result reduced |

### 1.2 Model T (causal deterministic streaming transducers)

`(Q, delta, g)` with finite state set `Q`, `delta: Q x {0,1} -> Q`,
`g: Q x {0,1} -> {0,1}`, declared causal delay `d >= 0`; on a bi-infinite input
`x`, `q_{t+1} = delta(q_t, x_t)` and the emitted bit is `e_t = g(q_t, x_t)`.
The transducer **realizes** `f` at delay `d` iff `e_t = y_{t-d}` for all `t`
and all `x`. Causality forces `d >= max(0, b)`. For fixed `d`, put
`L = d - a`; two `L`-bit past windows `w, w'` are **Myhill–Nerode equivalent**
iff for every common future continuation the emitted output sequences coincide.
`q_f(d)` is the number of classes, `q_min(f) = min_{d >= max(0,b)} q_f(d)`,
attained at `d0 = max(0, b)` by the committed delay-monotonicity theorem
(`R18CM3-02` as text; re-derived here in Lemma 2 for the declared class). The
**window bound** is `2^W` with `W = d0 - a`; `q_min <= 2^W` always by the
sliding-window machine (Levine 1992 §2 constructs the same `k^{2r}`-state
Mealy machine).

Exact computation (`core.mn_machine`, `core.mn_partition`): states
`w in {0,1}^L`, de Bruijn transition `w -> (2w + x) mod 2^L`, output
`g_w(x) = f` evaluated at positions `t-d+o` (`o in D`) using the window for
`t-L <= p < t` and the fresh bit for `p = t`; Moore refinement to a fixed
point; `mn_verify` additionally checks well-definedness of the quotient and
that every pair of distinct classes is separated by an explicit finite
continuation of length `<= L` (exact, because the de Bruijn state after `L`
steps depends only on the future input).

### 1.3 Model R (ring lifts, layout conjugation)

Ring lift of `(offsets, table)` on `Z_n`: `y_i = f((x_{i+o mod n}))`,
`D(Phi) = {j in Z_n : flipping x_j changes y_0}` computed exactly from the
`2^n`-entry cell-0 truth table, dependency radius
`rho(Phi) = max_{j in D} min(j, n-j)`. For a unit `m in U_n = (Z/n)^*` the
**layout conjugation** is `Phi_m = sigma_m o Phi o sigma_m^{-1}` where
`(sigma_m x)_i = x_{m^{-1} i mod n}`; its cell-0 table is
`y_0( sigma_m^{-1} x )`. The **induced local rule** is read off on signed
representatives in `(-n/2, n/2]` and verified to be well defined (assertion in
`core.induced_local_rule`).

### 1.4 Fields and boundary spectra

GF(2) for truth tables; `Q/Z` for the integer Gram matrices
`G_A = M_A M_A^T` of the `2n`-leg graph tensor and their characteristic
polynomials (Faddeev–LeVerrier, exact integer division checked). Complete
labeled boundary spectra `B(T)` use the inherited canonical complement-pair cut
convention; in this lane `B(T)` appears **only** in scope statements
(`O1`), no cost is defined from it.

### 1.5 Declared caps

`data/results.json["conventions"]["caps"]`: radius-one ECA class `256` rules;
left-permutive composition certificate `22 x 22 = 484` ordered pairs;
triangular family `b = 1,2,3` (all `h` with genuine last-variable dependence)
and powers `m = 1,2,3`; two-offset grid `a in {-3,-2,-1,0,1}`, width
`1..4`; four-cell window **all `65 536` rules** with one extra delay
(`d0, d0+1`); dilation `u = 1..4` over all 10 genuine two-variable `phi` plus
spot rows `u = 5,6` for `phi = OR, XOR`; layout conjugation `n in {5,7}` with
all units and the 10 left-permutive full-dependency ECA rules; `mn_verify`
continuation depth `<= L <= 4`.

---

## 2. Lemmas (proved here, self-contained)

### Lemma 1 (finite-window surjectivity of left-permutive rules)

Let `g` be left-permutive with dependency interval `[a_g, b_g]`, and let `J ⊂ Z`
be finite. Then the map
`x |-> (g(x)_j)_{j in J}` (with the `x`-bits outside the union of the intervals
`j + D(g)`, `j in J`, fixed arbitrarily) is **surjective** onto `{0,1}^J`.

*Proof.* Let `u = (u_j)_{j in J}` be a target. Write `J = {j_1 < ... < j_k}`.
Since `g` is permutive in its minimal dependency offset `a_g`, for every fixed
assignment of the other dependency bits the map
`t |-> g((t at offset a_g), other bits)` is a bijection `{0,1} -> {0,1}`.
Solve the equations `g(x)_j = u_j` in the order `j = j_k, j_{k-1}, ..., j_1`
(decreasing). At step `j_i` the equation depends on `x_{j_i + a_g}` and on
variables at positions `> j_i + a_g`. The variables already determined are
exactly `x_{j_{i'} + a_g}` with `i' > i`, i.e. positions `> j_i + a_g`, and all
remaining variables in the scope are free; hence the equation determines
`x_{j_i + a_g}` uniquely and consistently. Variables outside the scopes are
free. `square`

(This is the finite-window form of the classical "left-permutive ⇒ surjective"
statement invoked without proof in Levine 1992, Theorem 9 proof, p.171.)

### Lemma 2 (window bound, delay minimality, residual count)

For a rule with `D(f) != {}`, `a = min D`, `b = max D`, `d0 = max(0,b)` and
`W = d0 - a`:

1. `q_min(f) <= 2^W` (sliding-window machine of width `W`).
2. `q_f(d+1) >= q_f(d)` for all `d >= max(0,b)`, so the minimum is attained at
   `d0` (projection of `(L+1)`-bit window classes onto `L`-bit window classes).
3. If `f` is permutive in `a` then `q_min(f) = 2^W` (injection of the `2^W`
   windows into states: with `j` the rightmost differing window index and
   `s = j >= 0` the emission time at which position `p* = j - L` is read
   together with the *free* fresh bit `x_s`, permutivity forces different
   required outputs against determinism).

Parts 1–3 restate/rederive the committed `R18CM3-02/03` for the declared
class with the conventions of §1; the certificate `C02` reproduces the committed
radius-one numbers exactly (§8).

### Lemma 3 (defect identity)

For any two local rules with `q_min(f o g) <= q_min(f) q_min(g)` (product
transducer) and any exponents with `q_f = 2^{W_f}` etc., define
`defect(f,g) = max(0,b_f) + max(0,b_g) - max(0, b_f + b_g) >= 0`. Then
`defect(f,g) > 0` iff `b_f, b_g` have strictly opposite signs and
`b_f + b_g < 0`; in that case `defect = min(|b_f|,|b_g|) - ... ` more simply
`defect = max(0,b_f)+max(0,b_g)` (the negative-side term vanishes). Note
`max(0, x) + max(0, y) >= max(0, x+y)` always.

---

## 3. Theorem R18CNL3-02 (proved, all radii, all `n`, nonlinear): left-permutive composition law and exact repeated-execution multiplicativity

**Statement.** Let `f, g` be left-permutive local rules with dependency
intervals `[a_f,b_f]`, `[a_g,b_g]`. Then

```
(i)   min D(f o g) = a_f + a_g and max D(f o g) = b_f + b_g ;
(ii)  f o g is left-permutive in a_f + a_g ;
(iii) hence q_min(f o g) = 2^{max(0, b_f+b_g) - a_f - a_g} ;
(iv)  q_min(f) q_min(g) = 2^{max(0,b_f) + max(0,b_g) - a_f - a_g}, so
      q_min(f o g) = q_min(f) q_min(g) / 2^{defect(f,g)}
      with defect(f,g) = max(0,b_f)+max(0,b_g)-max(0,b_f+b_g);
      equality holds iff max(0,b_f+b_g) = max(0,b_f)+max(0,b_g);
(v)   for every m >= 1: D(f^m) has min m a and max m b, f^m is
      left-permutive in m a, and
      q_min(f^m) = 2^{max(0, m b) - m a} = q_min(f)^m  exactly.
```

**Proof.** (i)–(ii). `f o g` is evaluated by `f` on the tuple
`u = (g(x)_j)_{j in D(f)}`. *Minimal endpoint:* fix all input bits except
`x_{a_f+a_g}`. Then `u_j = g(x)_j` depends on `x` at `j + D(g) ⊆ [j+a_g, j+b_g]`;
for `j = a_f` this scope contains `a_f + a_g = a_f + a_g` (the minimal offset of
`g`, i.e. `a_g ∈ D(g)` is its leftmost dependency) and no smaller dependency,
so by left-permutivity of `g` flipping `x_{a_f+a_g}` flips `u_{a_f}` while
`u_j` for `j in D(f)\{a_f}` is unchanged (those scopes start at
`j+a_g > a_f+a_g`). By left-permutivity of `f` in its minimal offset `a_f`,
flipping `u_{a_f}` flips `f(u)`. Hence `a_f+a_g ∈ D(f o g)` and `f o g` is
permutive in it. *Maximal endpoint:* `b_f ∈ D(f)` and `b_g ∈ D(g)`, so
`g(x)_{b_f}` genuinely depends on `x_{b_f + b_g}`; for `j in D(f)` with
`j < b_f` the scope `[j+a_g, j+b_g]` excludes `b_f + b_g`. Since `f` genuinely
depends on coordinate `b_f` there is a tuple `u*` with
`f(u* with u_{b_f} flipped) != f(u*)`. By Lemma 1 (with `J = D(f)`) some `x`
realises `u*` on `D(f)`; for that `x`, flipping `x_{b_f+b_g}` changes only
`u_{b_f}` and therefore flips `f(u)`. So `b_f+b_g ∈ D(f o g)`. No dependency
outside `[a_f+a_g, b_f+b_g]` can occur since every `u_j`, `j in D(f)`, depends
on positions in `[j+a_g, j+b_g] ⊆ [a_f+a_g, b_f+b_g]`. (iii) is Lemma 2(3).
(iv) is Lemma 2(3) applied to `f` and `g` and algebra. (v) is (i)–(ii) by
induction on `m` (the closure of left-permutivity under composition is (ii));
the exponent identity `max(0, mb) - ma = m(max(0,b) - a)` holds for `b >= 0` and
for `b < 0` (both sides `-ma`), so `q_min(f^m) = q_min(f)^m`. `square`

**Scope and contrast.** The equality criterion (iv) is new relative to the
committed linear-only `R18CM3-06` and holds for arbitrary nonlinear
left-permutive factors, in particular for the **triangular family**
`f(x)_i = x_i XOR h(x_{i+1},...,x_{i+b})` with `h` genuinely depending on
`x_{i+b}` (these are exactly the left-permutive rules with `a = 0`). (v) is
exact multiplicativity of repeated-execution streaming memory for the whole
class, and is *strict* on the general transducer product bound only in the
mixed-sign case (iv).

**Certificates** (`composition_certificate`, `triangular_power_certificate`,
checks `C03`/`C04`).

* All `22 x 22 = 484` ordered pairs of the 22 left-permutive ECA rules: endpoint
  additivity, preserved left-permutivity, `q_min` values, the defect identity
  and the equality criterion all hold, **0 failures**. 64 pairs are strict, all
  with defect exponent 1 (necessarily: the ECA intervals have `b ∈ {-1,0,1}`);
  example `f = 15` (`D = {-1}`, `q_min = 2`) with `g = 30` (`q_min = 4`):
  `D(f o g) = [-2, 0]`, `q_min = 4 < 8 = 2·4`.
* Non-ECA strict witness: `f = ECA 30` (`D = [-1,1]`, `q_min = 4`) composed
  with `g(x)_i = x_{i-2} XOR x_{i-1}` (`D = [-2,-1]`, `q_min = 4`) gives
  `D(f o g) = [-3, 0]`, left-permutive, `q_min = 8 < 16 = 4·4`, defect
  exponent `max(0,1)+max(0,-1)-max(0,0) = 1`.
* Triangular family: all `h` with genuine last-variable dependence for
  `b = 1` (2 of 4), `b = 2` (12 of 16), `b = 3` (240 of 256), powers
  `m = 1,2,3`: **762 rows**, `D(f^m) = [0, mb]` (endpoints exact), `q_min =
  2^{mb} = q_min(f)^m`, 0 failures.

---

## 4. Theorem R18CNL3-03 (proved, all `n`): two-offset streaming memory and the `max D < 0` counterexample

**Statement.** Let `f` have `D(f) = {a, b}` with `a < b` (a Boolean function of
two genuinely-used variables) and `b >= 0`. Then `q_min(f) = 2^{b-a}` exactly.
For `b < 0` the window bound can fail: `f(x)_i = AND(x_{i-2}, x_{i-1})` has
`D = {-2,-1}`, `a = -2`, `W = 2`, window bound `4`, and `q_min = 3`.

**Proof (b >= 0).** Here `d0 = b`, `W = b-a`, and the required output at
emission time `t` reads positions `t-b+a = t-W` and `t`. Let `w != w'` be two
`W`-bit windows at time `t` and `j*` the largest window index where they
differ, i.e. position `p* = t - W + j*`. Choose the emission time
`s = p* + W = t + j* >= t` (an integer `>= 0`). At time `s` the reads are
`x_{s-W} = x_{p*}` and `x_s`; the latter is part of the *common* future input
of the two runs and can be chosen, and the rule genuinely depends on its
offset-`a` variable, so there is a value `v` with
`f(x_{p*} = 0, v) != f(x_{p*} = 1, v)`. Set the future bit at position `s` to
`v`. All other reads of the two runs at all times `>= t` coincide (same window
away from `p*`, same future), yet the required outputs at time `s` differ;
determinism contradicts equal states at time `t`. So the `2^W` windows are
injective into states and the bound is attained. `square`

**Counterexample (`b < 0`).** `f(x)_i = x_{i-2} ∧ x_{i-1}`: `d0 = 0`, `L = 2`,
`out(w, x_t) = AND(w_0, w_1)` and the shifted outputs read `w_1` and the future.
Residuals: `00 ~ 10` (both give `(0, 0)`-type behaviour), while `01` and `11`
differ from them and from each other; `q_min = 3 < 4`, verified exactly with
`mn_verify` (3 classes, all 3 pairs separated by continuations of length `<= 2`).
Structure: when `b < 0` the read partner of the differing window position is
itself a *fixed* window bit, so the free-fresh-bit argument of the `b >= 0`
proof is unavailable and non-permutive rules lose classes.

**Certificate** (`two_offset_certificate`, check `C05`): 170 rules with `b >= 0`
across `a in {-3,-2,-1,0,1}` and widths `1..4` (10 genuine two-variable
functions per offset pair): all attain `2^{b-a}`, **0 failures**; 30 rules with
`b < 0` recorded (offset pairs `(-2,-1)`, `(-3,-1)`, `(-3,-2)`, 10 each); the
counterexample row with `q_min = 3`, `window_bound = 4`.

---

## 5. Theorem R18CNL3-04 (proved, all `u >= 1`): one-sided-permutive dilation theorem and the exact causal-orientation asymmetry

**Setting.** Let `phi: {0,1}^2 -> {0,1}` be a Boolean function genuinely
depending on both arguments, with columns `c_v: a |-> phi(a, v)` for `v in
{0,1}`. Define `f_v = 2` if `c_v` is non-constant and `f_v = 1` otherwise
(so `(f_0,f_1) = (2,1)` or `(1,2)` when exactly one column is non-constant and
`(2,2)` when both are). For `u >= 1` define the two *dilated* rules

```
R_u^right :  y_i = x_{i+u} XOR phi(x_{i-u}, x_i)   (permutive in the maximal offset +u)
R_u^left  :  y_i = x_{i-u} XOR phi(x_i, x_{i+u})   (permutive in the minimal offset -u)
```

**Statement.**

```
(i)   D(R_u^right) = D(R_u^left) = {-u, 0, u} ;
(ii)  q_min(R_u^left)  = 4^u  (for every genuine phi) ;
(iii) q_min(R_u^right) = (f_0 + f_1)^u ;
      that is 4^u for phi in {XOR, XNOR} (both columns non-constant) and 3^u
      for the other eight genuine phi (OR, AND, NAND, NOR and the four
      lopsided functions);
(iv)  consequently the ratio q_min(R_u^left)/q_min(R_u^right) is (4/3)^u for
      the eight one-sided-column phi at identical dependency offsets.
```

**Proof.** (i) is immediate from genuineness. (ii) is Lemma 2(3) since
`R_u^left` is left-permutive with `a = -u`, `d0 = u`, `W = 2u`.
(iii) For `R_u^right`: `d0 = u`, `L = 2u`. With `w = (w_0,...,w_{2u-1})` the
window `x_{t-2u},...,x_{t-1}` at emission time `t`,
`out(w, x_t) = x_t XOR phi(w_0, w_u)` — the output is affine in the fresh bit
with coefficient 1, so the required output at time `t+j` is
`s_j XOR phi(s_{j-2u}, s_{j-u})` where `s_j` is the stream bit at position
`t+j` (`s_j` for `j >= 0` is shared future input). Two windows are equivalent
iff `phi`-values agree for all `j >= 0` and all futures:

* `j >= 2u`: both arguments are future bits — no constraint;
* `u <= j <= 2u-1`: the arguments are `w_j` (window) and a future bit, so
  equivalence requires the *functions* `v |-> phi(w_j, v)` to agree; since `phi`
  is genuine, distinct `w_j` give distinct row functions (`phi(0,·) != phi(1,·)`
  because `phi` depends on its first argument), hence `w_u, ..., w_{2u-1}` are
  recovered exactly;
* `0 <= j <= u-1`: both arguments are window bits `(w_j, w_{j+u})`, so
  equivalence requires `phi(w_j, w_{j+u}) = phi(w'_j, w'_{j+u})`; given the
  already-recovered suffix bit `v = w_{j+u}`, this determines `w_j` iff `c_v` is
  non-constant (if `c_v` is constant, both values of `w_j` merge).

Hence the residual of `w` is (suffix `w_u..w_{2u-1}`, plus `w_j` for each
`j < u` whose suffix bit indexes a non-constant column), and distinct residuals
are pairwise distinguished by the constraints above. Therefore

```
#classes = sum over suffix in {0,1}^u of 2^{#{j<u : c_{suffix_j} non-constant}}
         = (f_0 + f_1)^u .
```

(iv) is immediate from (ii)–(iii). `square`

**Remarks.** (a) The theorem is a *pair* of exact formulas for two rules with
identical dependency offsets `{-u,0,u}`, identical width `W = 2u`, and
identical *dependency radius* `u`; only the causal orientation and the choice of
`phi` separate them. (b) The committed `R18CM3-03` observation (`q_min = 3` for
the eight right-permutive-only full-dependency ECA rules) is the `u = 1`
special case of (iii) for the eight one-sided-column `phi`; the affine
right-permutive `u = 1` cases (`phi ∈ {XOR,XNOR}`) give `4 = 2^2`, matching
`R18CM3-03`'s rule that all nonzero linear rules attain `2^W`. (c) The
`u`-th power `f^m` of a *left*-permutive rule is exactly the `m`-fold
composition covered by R18CNL3-02(v), not a dilation; the dilation formula (iii)
is a genuinely different operation (offset stretching), and no general formula
for powers of right-permutive-only rules is claimed (open).

**Certificate** (`dilated_one_sided_certificate`, check `C07`): 40 rows = all 10
genuine `phi` × `u = 1..4` × both orientations; `D = {-u,0,u}` exact; `R^left`
left-permutive with `q_min = 4^u`; `R^right` right-permutive with permutive set
either `{u}` (one-sided-column `phi`) or `{-u,0,u}` (XOR/XNOR), and
`q_min = (f_0+f_1)^u` (`{3^u: 32 rows, 4^u: 8 rows}`), **0 failures**; spot rows
`u = 5,6` for `phi = OR` (`q_min = 243, 729` right vs `1024, 4096` left) and
`phi = XOR` (`1024, 4096` both) all exact.

### 5.1 Ring-conjugation (layout) certificate

For `n in {5,7}` (prime), the 10 left-permutive full-dependency ECA rules are
exactly `y_i = x_{i-1} XOR psi(x_i, x_{i+1})` over the 10 genuine two-variable
`psi` (2 affine `psi` ∈ {XOR,XNOR} → rules 105, 150; 8 non-affine). For every unit `m in U_n` and every one of the 10 rules, exact
computation of `Phi_m = sigma_m o Phi o sigma_m^{-1}` gives

* `D(Phi_m) = {signed(-m^{-1}), 0, signed(m^{-1})}` and
  `rho(Phi_m) = |signed(m^{-1})| = circ(m^{-1})` (note: **not** `circ(m)`; the
  conjugation acts on the *rule's* offsets by `m^{-1}`),
* the induced local rule is permutive in `signed(-m^{-1})`, so with
  `u = signed(m^{-1})`:
  * `u > 0`: left-permutive, `q_min = 4^u`;
  * `u < 0`: right-permutive-only for the 8 non-affine rules, `q_min = 3^{|u|}`;
    permutive in all three offsets for the affine rules 105, 150, `q_min = 4^{|u|}`.
* Orbit example (`n = 5`, rule 30): `q_min = 4, 9, 16, 3` for `m = 1,2,3,4`;
  radius `1, 2, 2, 1`. The orbit minimum of `q_min` is attained at `m = 1`
  (`q_min(f)`) or `m = n-1` (the mirror rule), the maximum at the unit with the
  largest `|signed(m^{-1})|`.

**Certificate** (`layout_conjugation_certificate`, check `C07`): 100 rows
(`n ∈ {5,7}` × all units × 10 rules), 0 failures. Scope: certified only on
those two rings; the all-`u` analytic content is R18CNL3-04, not the ring
statement.

---

## 6. R18CNL3-05 (proved, exhaustive finite class): all 65 536 rules on the four-cell window `(-1,0,1,2)`

Exact `q_min` (at `d0 = max(0,b)`) and exact dependency sets for **every** one of
the `2^{16} = 65 536` Boolean functions on the four-cell window
(`W4_OFFSETS`), computed by Moore refinement (`window4_classification_certificate`,
check `C06`).

**State-count distribution**

| `q_min` | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| rules | 8 | 32 | 176 | 1384 | 4176 | 11456 | 27584 | 20720 |

**Joint `(dependency set, q_min)` table** (strings `dep|q` are the exact keys in
`results.json`)

| `D` | count by `q_min` |
|---|---|
| `{}` | 1: 2 |
| `{-1}` | 2: 2 |
| `{0}` | 1: 2 |
| `{1}` | 1: 2 |
| `{2}` | 1: 2 |
| `{-1,0}` | 2: 10 |
| `{-1,1}` | 4: 10 |
| `{-1,2}` | 8: 10 |
| `{0,1}` | 2: 10 |
| `{0,2}` | 4: 10 |
| `{1,2}` | 2: 10 |
| `{-1,0,1}` | 3: 88, 4: 130 |
| `{-1,0,2}` | 5: 40, 6: 48, 8: 130 |
| `{-1,1,2}` | 6: 88, 8: 130 |
| `{0,1,2}` | 3: 88, 4: 130 |
| `{-1,0,1,2}` | 4: 1104, 5: 4136, 6: 11320, 7: 27584, 8: 20450 |

**Exact structural findings**

1. **Permutivity in the minimal dependency offset is sufficient, never
   violated**: 0 of 65 536 rules with permutivity in `a = min D` fall below the
   window bound `2^W` (Lemma 2(3)).
2. **It is not necessary**: 20 760 rules attain `2^W` without permutivity in `a`
   (140 of them in the radius-one ECA sub-window `D = {-1,0,1}`), matching the
   committed radius-one finding `R18CM3-03`.
3. **`|D| = 2` always attains**: all 60 two-offset rules attain `2^W`, in exact
   agreement with R18CNL3-03 (all offset pairs in this window have `b >= 0`);
   note `{1,2}` gives `q_min = 2 = 2^{2-1}` and `{-1,2}` gives `8 = 2^3`.
4. **Defects**: `q_min < 2^W` occurs for 176 rules at `W = 2` (i.e. `|D| = 3`
   with `D = {0,1,2}` or `{-1,0,1}`) and 44 320 rules at `W = 3` (`|D| = 3`
   with `{-1,0,2}`, `{-1,1,2}` or `|D| = 4`), never at `W <= 1`. Examples are
   stored per dependency set in
   `window4_classification_certificate["defect_examples_by_dependency_set"]`.
5. **Attainment by dependency size**: `|D| = 1`: 8/8; `|D| = 2`: 60/60;
   `|D| = 3`: 520 attain / 352 below; `|D| = 4`: 20 450 attain / 44 144 below.
6. **Delay**: `q_f` is nondecreasing from `d0` to `d0+1` on all 65 536 rules
   (0 violations, consistent with Lemma 2(2)), strictly increasing on 65 534
   (only the two constant rules are constant), with 27 distinct `(q0,q1)` pairs
   recorded (e.g. `7->12`: 12 032 rules, `8->16`: 240 rules).

**Scope.** Exhaustive for this finite class only. No closed-form structural
criterion for `q_min = 2^W` is claimed (open question 1), and nothing is
promoted to wider windows or larger alphabets.

---

## 7. R18CNL3-06: independent reproduction of committed facts and strict composition defects

Recomputed from this lane's own code (no sibling import), agreeing exactly with
the committed sibling text:

| committed fact (as text) | reference | this lane |
|---|---|---|
| radius-one `q_min` distribution `{1:6, 2:22, 3:88, 4:140}` | `R18CM3-05` | exact match (`C02`) |
| left-permutive full-dependency ECA rules `{30,45,75,105,120,135,150,180,210,225}` with `q_min = 4` | `R18CM3-03/05` | exact match |
| right-permutive-only `q_min = 3` rules `{86,89,101,106,149,154,166,169}` | `R18CM3-03` | exact match |
| delay sequences rule 1 `(3,4,6,10)`, rules 45 and 150 `(4,8,16,32)` | `R18CM3-02` | exact match |
| 3-state nonlinear Klein orbit `{1,127,128,254}` (`q_min = 3`) | `R18CAN-05`, `R18CM3-05` | exact match, plus explicit continuation verification (`mn_verify`: 3 classes, 3/3 pairs distinguished, quotient well defined) |
| 22 left-permutive ECA rules total (10 full-dependency + 12 affine/narrower) | — | recorded in `eca_window_certificate` |

Strict composition defects (see Theorem R18CNL3-02(iv)): 64 of the 484 ordered
left-permutive ECA pairs have `q_min(f o g) < q_min(f) q_min(g)` (defect
exponent 1 in all 64), and the non-ECA witness `30 o (x_{i-2} XOR x_{i-1})`
gives `8 < 16`.

---

## 8. Honest negatives, ties, scope limits and non-claims (R18CNL3-07)

1. **No `B(T)`-determined cost.** Every cost in this lane (`q_min`, `dep`,
   `rho`) is rule-intrinsic. The matched complete-spectrum pair
   `T_{P_n}, T_{Q_n}` (`R18CA-03`, `R18CM3-04` as text) has `q_min = 4` vs
   `2^{2 floor((n-1)/2)}`, so no function of `B(T)` can decide either cost.
   Nothing here identifies a static boundary-spectrum obstruction with causal
   complexity; the only bridges used are the explicit transducer construction
   and the dependency-radius inequalities of the committed lanes.
2. **No new matched-spectrum separation.** This lane produces no matched-spectrum
   pair with a differing causal cost; the only exact nonlinear witness remains
   the bounded `n = 4`, `k <= 4` power pair of committed `R18CM3-09` (read as
   text, not re-verified here). Inherited ties are preserved: the matched linear
   pair ties in unconstrained depth (`1`), spacetime volume (`n`) and peak
   interlayer memory (`0`).
3. **No general nonlinear `q_min` formula.** Exact results cover the
   left-permutive class (all radii), the two-offset class with `max D >= 0`, the
   one-sided dilated family, the exhaustive radius-one class (committed) and the
   exhaustive four-cell window. `|D| = 3` with `max D < 0`, right-permutive
   powers `f^m`, and general rules outside these classes are open.
4. **No partitioned extension here.** The exhaustive `b >= 3` periodic streaming
   classification (all `2^b!` block bijections) and the `b = 2` affine-collapse
   results are left to the committed `R18CM3-08`/`R18CAN-06` as text; not
   recomputed in-lane.
5. **Ring statements are bounded.** The layout orbit certificate covers
   `n ∈ {5,7}` and the 10 left-permutive full-dependency ECA rules only; the
   signed-window lift of a ring map is convention-dependent when dependencies
   wrap beyond `(-n/2, n/2]`.
6. **Non-claims**: no quantum, special-relativistic, physical, biological,
   agency or completed-theory claim; no matrix-multiplication / `omega > 2`
   claim; no priority claim beyond "not found in the consulted sources"; no
   promotion of a bounded exact scan to an all-`n` theorem.

### Obstruction / open register (machine-readable in `obstruction_register`)

* **O1** proved scope / non-identification: no function of complete `B(T)`
  decides `q_min` or `dep`; all costs here are rule-intrinsic.
* **O2** exact composition law with strict-violation scope (R18CNL3-02(iv)).
* **O3** two-offset theorem with the `max D < 0` boundary counterexample.
* **O4** exhaustive finite four-cell-window classification (bounded class).
* **O5** proved causal-orientation asymmetry `4^u` vs `3^u` and the layout
  conclusion: unit relabelling inflates the radius to `circ(m^{-1})` and moves
  `q_min` along the `3^u/4^u` ladder; no layout-invariant separation arises.
* **O6** open gaps: general `q_min` closed form, `|D| = 3` with `max D < 0`,
  right-permutive powers, all-`n` nonlinear matched-spectrum pairs,
  exhaustive `b >= 3` partitioned classification, non-left-permutive factors in
  compositions.

Open questions (6): structural characterization of `q_min = 2^W` beyond
permutivity; closed form for `|D| = 3`, `max D < 0`; whether
`q_min(f^m) = q_min(f)^m` extends beyond the left-permutive class; all-`n`
matched-spectrum nonlinear cost separation; exhaustive `b >= 3` partitioned
periodic classification; higher-dimensional / Cayley-graph analogues of Lemma 1.

---

## 9. Primary sources, provenance and novelty statement

Exact records (URLs, quote hashes, caveats) in `data/results.json["sources"]`.

* **LEVINE1992** — Lenore Levine, "Regular Language Invariance under
  One-Dimensional Cellular Automaton Rules", *Complex Systems* **6** (1992)
  163–178, URL `https://content.wolfram.com/sites/13/2018/02/06-2-5.pdf`
  (fetch response `my10nkhsvqddak`, 16 pages, full text extracted). Used:
  §2 (p.164) de Bruijn/Mealy machine with one state per `2r`-bit window and
  `k^{2r}` states for a radius-`r` CA local rule; p.170 definition of
  left-/right-permutive rules by effective diameter; p.171 Theorem 9 proof
  sentence "and hence surjective" for left-permutive rules; §4.1 (p.171)
  standard two-state radius-one ECA numbering (`R(111)` leftmost). Caveats:
  extracted PDF text has spacing/ligature artifacts, so quotes are
  whitespace-normalized before hashing; the surjectivity implication is invoked
  without proof there (citing its reference [2]), so this lane proves the
  finite-window Lemma 1 self-containedly and uses Levine only for terminology,
  the Mealy construction and the numbering convention.
* **MIHOV_SCHULZ2018** — Stoyan Mihov, Klaus U. Schulz, "Finite-State
  Techniques: Automata, Transducers and Bimachines", CUP pre-publication
  version dated 2018-11-29, URL `https://lml.bas.bg/~stoyan/finite-state-techniques.pdf`
  (fetch response `my10nrh3fgg1v7`). Used only for terminology: table of
  contents records §5.4 "Minimal subsequential finite-state transducers —
  Myhill-Nerode relation for subsequential transducers" (p.102) and §3.4
  Myhill-Nerode equivalence (p.45). Caveat: the fetch extracted only the first
  100 pages, so the body of §5.4 was not retrieved; no theorem is imported and
  all state-count proofs are self-contained.
* **KARI2024** — J. Kari, "Cellular Automata" lecture notes (University of
  Turku, Spring 2024, unrefereed): not re-fetched in this lane; ECA numbering
  and permutivity terminology appear only via committed sibling notes text
  (fetch id `my0zvx7f9ck7ir` recorded in
  `experiments/round18_ca_memory3/data/results.json`).
* **Search context** (`my10n3wrvlhlri`, `my10n5i90gpqot`): used only to locate
  the two primary documents and to confirm the standard framing
  (leftmost-permutive 1D CA are surjective; minimal subsequential transducer
  state count = number of residual classes). No snippet is cited as a source.

**Novelty statement.** The consulted sources contain the sliding-window Mealy
construction for CA local rules and the left-/right-permutive terminology
(Levine 1992) and the Myhill-Nerode minimal-transducer framework
(Mihov–Schulz 2018). We found no source reporting: the left-permutive
composition law with exact endpoint additivity and the exact equality criterion
for `q_min(f o g) <= q_min(f) q_min(g)`; exact repeated-execution
multiplicativity `q_min(f^m) = q_min(f)^m` for nonlinear left-permutive rules;
the two-offset theorem with its `max D < 0` counterexample; the
one-sided-permutive dilation formulas `4^u` versus `(f_0+f_1)^u` (i.e. `3^u`)
and the resulting `(4/3)^u` causal-orientation asymmetry; or the exhaustive
state-count classification of all 65 536 four-cell-window rules. We make no
priority claim beyond "not found in the consulted sources".

**Internal lineage (committed text, never imported; hashes in
`provenance_sha256`).** `round18_ca_nonlinear` (`R18CAN-04` linear streaming
formula, `R18CAN-05` 3-state counterexample, `R18CAN-06` affine collapse,
`R18CAN-11/12` n=4 spectra and power witness); `round18_ca_memory3`
(`R18CM3-02` delay monotonicity, `R18CM3-03` extreme-permutive theorem,
`R18CM3-04` layout-minimised memory, `R18CM3-05` radius-one classification,
`R18CM3-06/07` composition and Frobenius, `R18CM3-08` partitioned streaming,
`R18CM3-09` nonlinear power separation); `round18_ca_spacetime` (`R18CA-02..06`,
`R18CA-10`); `round18_ca_general` (`R18CAG-04/06/08` layout invariants,
shared-layout no-go, Frobenius); `round18_ca_analytic` (`R18CAA-*` intrinsic
costs, s-window family); `round18_ca_bridge` (`R18CAB-*` model K, dependence
radius, bridge envelope); `round18_ca_intrinsic2` (`R18CI2-*` refined
coordinates, dilation functor); `round18_ca_process2` (`R18CP2-*` generalized
family cost vectors, streaming memory, composition). No prior claim is
corrected or refuted; this lane sharpens the composition algebra
(equality criterion, nonlinear powers), the orientation question (exact family
formulas) and the classification frontier (four-cell window).

---

## 10. Reproduction, caps, residual risks

```
python3 -m experiments.round18_ca_nonlinear3.run_all          # ~8 s, 10/10 checks
python3 -m pytest -q tests/test_round18_ca_nonlinear3.py      # exact assertions
```

`manifest.json` records lane, owner, round, prefix, base commit, command, test
command, results file / sha256 / bytes, `source_sha256` over every owned file
plus the test, `claim_count` (8), `check_count` (10), `checks_passed`,
`all_checks_passed`, `caps` and `theorem_index` (`R18CNL3-01..08`). Deterministic
reruns reproduce `data/results.json` byte for byte; the results file contains no
floating-point values (checked by a recursive walk and a canonical JSON
round-trip in `C10`).

| check | contents |
|---|---|
| C01 | declarations, conventions, caps, source records and quote hashes |
| C02 | radius-one reproduction cross-check against committed values |
| C03 | left-permutive composition law (484 pairs, 0 failures, defect identity, strict witness) |
| C04 | triangular family powers (762 rows, 0 failures) |
| C05 | two-offset theorem (170 rows) and `max D < 0` counterexample |
| C06 | exhaustive four-cell-window classification (65 536 rules, 0 permutivity violations, 0 delay violations) |
| C07 | dilation theorem (40 rows + 4 spot rows) and ring conjugation layout certificate (100 rows) |
| C08 | obstruction register O1–O6, 6 open questions, 5 non-claims |
| C09 | theorem index `R18CNL3-01..08` |
| C10 | recursive no-float walk and canonical JSON round-trip |

**Residual risks.**

1. Bounded certificates certify only their declared caps; the all-`n`/all-`u`
   statements (R18CNL3-02, R18CNL3-03, R18CNL3-04) are analytic and kept
   separate from the finite scans.
2. The composition law and the repeated-execution formula require
   left-permutivity of every factor; non-left-permutive factors are open (even a
   single right-permutive factor can lose classes, witness `R_u^right`).
3. The two-offset theorem excludes `max D < 0` (counterexample given) and
   `|D| >= 3` (no general formula).
4. The dilation theorem is for the dilated one-sided family with one genuine
   two-variable `phi`; general non-cross rules are not classified.
5. The layout orbit certificate is bounded to `n ∈ {5,7}` and 10 ECA rules;
   radius statements use the signed-window lift convention.
6. Source limits: Levine 1992 quotes are whitespace-normalized from an extracted
   PDF; Mihov–Schulz §5.4 body text was not in the extracted first 100 pages;
   Kari 2024 was not re-fetched in this lane. No theorem is imported from any
   source; all used statements are proved or certified in-lane.
7. No `B(T)`-based cost, no matched-spectrum nonlinear separation, no
   partitioned `b >= 3` classification, no geometric-price separator, no
   quantum/SR/physics or completed-theory claim.
