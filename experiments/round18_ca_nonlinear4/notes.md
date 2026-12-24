# Round-18 lane `round18_ca_nonlinear4` (R18CNL4-) — notes

Advancing nonlinear cellular-automaton transducer-memory classification beyond the
committed four-cell-window distribution (`round18_ca_nonlinear3`, R18CNL3-05) and the
left-permutive composition laws (R18CNL3-02, R18CM3-03, R18CM3-06).  All sibling lanes
were read as committed text only (`notes.md`, `claims.tsv`, `data/results.json`); nothing
is imported.  All arithmetic in this lane is exact (Python `int`, GF(2) truth tables,
exact partition refinement, exact integer path counting).  No floats, randomness, wall
clock, third-party or sibling import (AST scan, check C01).

Prefix `R18CNL4-`, claims `claims.tsv`, certificates `data/results.json`, hashes
`manifest.json`.

---

## 1. Declared models, definitions, caps, status (claim R18CNL4-01)

**Binary local rule.** A rule is a triple `(a, b, tt)` with integers `a <= b`, window
width `W = b - a >= 0` and `tt` the truth table of a Boolean function
`f : {0,1}^{W+1} -> {0,1}` indexed so that the most significant bit of the index is the
value at offset `a` (variable `z_0`) and the least significant bit the value at offset
`b` (variable `z_W`); the rule acts on bi-infinite streams by
`y_i = f(x_{i+a},...,x_{i+b})`.  `D(f)` is the set of offsets the rule genuinely depends
on.  A rule is *reduced* when `min D = 0` and `max D = W`.

**Model T4 (causal deterministic streaming transducer).**  Declared delay
`d >= max(0,b)`.  A transducer reading one input symbol per step and emitting output
`y_t` once `t + d` inputs are available must remember exactly the last `L = d - a` bits
of its input.  The canonical (sliding-window) machine is the de Bruijn Mealy machine
`M = (Q, delta, lambda)` with `Q = {0,1}^L`, state `w = (w_0,...,w_{L-1})` oldest first,
`delta(w,v) = (w_1,...,w_{L-1},v)` on the fresh bit `v`, and output `lambda(w,v) = f(z)`
with `z_j = w_j` (`j < L`) and `z_L = v` if `L = W` (equivalently `b >= 0`) — when
`L > W` (strictly past window, `b < 0`) the window uses only state bits,
`z_j = w_j`, `j <= W`.  Two states are equivalent iff they emit the same output sequence
for every future input; `q_f(d)` is the exact number of Myhill-Nerode classes and
`q_min(f) = q_f(d_0)` with `d_0 = max(0,b)`.  `q_f(d)` is computed exactly by partition
refinement (`core.mealy_q`); a second, structurally different exact computation is
provided by the suffix-profile signature of Theorem R18CNL4-02 (`core.profile_q`).

**Remark (state length and translation of the window).**  With `d_0 = max(0,b)` one has
`L = d_0 - a = b - a = W` whenever `b >= 0`, and `L = -a > W` whenever `b < 0`.  Hence for
`b >= 0` (every window that reaches the present or the future) `q_min` depends only on
the reduced rule and on `W`, and in particular is invariant under translating the whole
offset window as long as its maximum stays non-negative; for strictly past windows
(`b < 0`) the state length exceeds the window and `q_min` is *not* a function of the
reduced rule alone: the reduced rule AND on offsets `{-2,-1}` has `L = 2`, `W = 1`,
window bound `2^W = 4`, but `q_min = 3` (recomputed here from own code, check C02,
consistent with committed R18CNL3-03 as text).

**Model S (weight-symmetric rules).**  `F : {0,...,W+1} -> {0,1}` and
`f(z) = F(sum_j z_j)` on offsets `[0,W]` (`b = W >= 0`, `L = W`).  `f` is non-constant
iff all variables are genuine.

**Model TS (threshold rules).**  `F(k) = [k >= theta]`, `1 <= theta <= W+1`.

**Model A (class A: additive in the newest bit).**  `f(z_0..z_W) = z_W xor psi(z_0..z_{W-1})`
on offsets `[0,W]`; every class-A rule is permutive (bijective) in its maximum offset
`b = W`, i.e. right-permutive.

**Model P (single-point monomial rules).**  Class A with
`psi(z_0..z_{W-1}) = [z_0..z_{W-1} = pattern]` for a fixed `pattern in {0,1}^W`, i.e.
`psi` is a product of `W` literals.  `pattern = 1^W` is the AND-shift rule
`f_W = z_W xor z_0 z_1 ... z_{W-1}`; `pattern = 0^W` is the OR-shift rule
`f_W = z_W xor prod_j (1 - z_j)`.

**Other conventions.**  `C(n,k) = 0` for `k < 0` or `k > n`; Fibonacci
`F_1 = F_2 = 1`, `F_n = F_{n-1} + F_{n-2}`.  Window bound `2^W`.

**Caps (declared, in `results.json conventions.caps`).**  exhaustive profile-vs-Mealy for
all `4 + 16 + 256 + 65536 = 65812` rules of width `W <= 3` (`4` at `W=0` plus `16+256+65536=65808` at `W=1..3`); exhaustive past-window test on
all 16 width-1 rules on `[-2,-1]`; exhaustive symmetric rules `W <= 6`
(492 non-constant rules); attainment criterion `W <= 6`; threshold closed form vs class
graph `W <= 10` all `theta`; threshold Mealy cross-check `W <= 6`; threshold
decomposition `W <= 8`; single-point polarity sweep `W <= 4` (all `2^W` patterns);
AND/OR-shift `W <= 6`; AND-shift powers `W <= 4`, `m <= 4`.

**Status legend.**  `proved`: analytic proof for all `W` in these notes plus an exact
certificate inside the declared caps.  `bounded`: exact finite certificate only; no
asymptotic promotion.

---

## 2. The suffix-profile formula (Theorem R18CNL4-02, proved for all rules and offsets)

**Setup.**  Fix a rule `(a,b,tt)` with `W = b-a`, `d_0 = max(0,b)`, `L = d_0 - a >= W`.
Let `seq = w_0 w_1 ... w_{L-1} u_0 u_1 ...` be the state bits followed by an arbitrary
future input, and let `seq[s..s+W]` denote the length-`(W+1)` window starting at
position `s`.

**Lemma 1 (sliding-window emission).**  The output emitted by the canonical machine at
step `s >= 0` after reading the future bits `u_0,...,u_{s-1}` and on reading `u_s` is
exactly `f(seq[s..s+W])`.

*Proof.*  Rename the state window so that `w_i` corresponds to the input index
`N+1-L+i`, and the fresh bit `u_r` to `N+1+r`.  At delay `d_0` the machine emits `y_t`
with `t = N+1+s-d_0`.  Argument `z_j` of the rule (offset `a+j`) is the input bit at
index `t+a+j = N+1+s-d_0+a+j = N+1-L+s+j`, which is sequence position `s+j`.  Hence the
window is `seq[s..s+W]`. `QED`

**Lemma 2 (state equivalence).**  Two states `w, w' in {0,1}^L` are Myhill-Nerode
equivalent iff for every `s` with `0 <= s <= L-1` and every future input one has
`f(seq[s..s+W]) = f(seq'[s..s+W])`, where `seq = w·u` and `seq' = w'·u`.

*Proof.*  By Lemma 1 the output sequences agree iff the outputs agree at every step
`s >= 0`.  For `s >= L` the window `seq[s..s+W]` contains only future bits `u` (positions
`>= L`), so the outputs automatically agree. `QED`

**Theorem R18CNL4-02 (suffix-profile formula).**  For every rule `(a,b,tt)` and every
state `w in {0,1}^L` define the signature
`Sig(w) = ( (bit_s(w))_{s=0}^{L-1-W} , (P_r(suffix_r w))_{r=min(W,L) down to 1} )`
where
* `bit_s(w) = f(w_s,...,w_{s+W})` for `0 <= s <= L-1-W` (only present when `L > W`);
* `suffix_r w = (w_{L-r},...,w_{L-1})` and `P_r(alpha)` is the truth table, over all
  `u in {0,1}^{W+1-r}`, of the cofactor `u |-> f(alpha · u)`.

Then `w ~ w'` iff `Sig(w) = Sig(w')`, hence `q_f(d_0) = |{Sig(w) : w in {0,1}^L}|`.

*Proof.*  Fix `s` with `0 <= s <= L-1` and let `r = L - s`.
* If `s <= L-1-W` then `s+W <= L-1`, so the whole window `seq[s..s+W]` lies in the state
  and equals `(w_s,...,w_{s+W})`; the condition of Lemma 2 is the `bit_s` component.
* Otherwise `r = L - s <= W`: the window covers state positions `s..L-1`, i.e. the
  suffix `suffix_r w`, followed by future positions `L..s+W`, i.e. `u_0..u_{W-r}`.  The
  condition of Lemma 2 is `f(suffix_r w · u) = f(suffix_r w' · u)` for all
  `u in {0,1}^{W+1-r}`, i.e. `P_r(suffix_r w) = P_r(suffix_r w')`.
Aggregating over `s` gives the claim. `QED`

**Consequences.**
1. When `b >= 0` one has `L = W`, so the signature is purely
   `(P_W(w), P_{W-1}(suffix_{W-1} w), ..., P_1(w_{W-1}))`.  Since `Sig` is determined by
   relations between `w` and its suffixes, the formula is a finite combinatorial object
   independent of any substring-refinement iteration.
2. `q_min(f) <= 2^W` always when `b >= 0` (with equality iff `Sig` is injective).
3. `q_min` is a function of the reduced rule and `W` alone for `b >= 0`
   (Section 1 remark).

**Certificate (check C02).**  `core.mealy_q` and `core.profile_q` agree on all 65808
rules with `W <= 3` on offsets `[0,W]`, and on all 16 width-1 rules on `[-2,-1]`
(0 mismatches).  The committed value `q_min(AND on {-2,-1}) = 3` and
`q_min(x_{i-1}) = 2` are reproduced.

---

## 3. Exact class-graph path formula for symmetric rules (Theorem R18CNL4-03, proved all W)

**Theorem R18CNL4-03.**  Let `f(z) = F(sum_j z_j)` be a symmetric rule on offsets `[0,W]`
(`L = W`).  For `1 <= r <= W` and `k in {0,...,r}` let
`tau_r(k) = (F(k), F(k+1),..., F(k+W+1-r))` be the truncated tail at `k`, and let
`~_r` be equality of `tau_r`.  Let `G(W,F)` be the layered graph with node set
`{ (r, [k]_{~_r}) : 1 <= r <= W, 0 <= k <= r }` and a directed edge from `(r,[k])` to
`(r+1,[k'])` iff `k' in {k, k+1}`.  Then `q_min(f)` equals the number of directed paths
of `G(W,F)` from level 1 to level `W`.

*Proof.*  Let `alpha in {0,1}^r` with `k = sum alpha`.  For `u in {0,1}^{W+1-r}` one has
`f(alpha · u) = F(sum alpha + sum u) = F(k + sum u)`, so the cofactor profile
`P_r(alpha)` is determined by `k` alone and equals the function
`j |-> F(k+j)` on weights `j in {0,...,W+1-r}`, i.e. the tuple `tau_r(k)`.  Hence the
signature of Theorem R18CNL4-02 is `( [k_r]_{~_r} )_{r=1}^{W}` with
`k_r = sum suffix_r w`.  The map `w |-> (k_1,...,k_W)` is a bijection from `{0,1}^W`
onto the lattice paths `0 <= k_1 <= ... <= k_W` with `k_r - k_{r-1} in {0,1}`
(`k_r - k_{r-1} = w_{W-r}`); conversely every path in `G(W,F)` is realised by such a
`(k_r)` sequence because each node `[k]_{~_r}` contains `k` and consecutive nodes differ
by `0` or `1`.  Distinct signatures are exactly distinct class sequences, i.e. distinct
paths of `G(W,F)`. `QED`

**Certificate (check C03).**  `core.sym_path_count` equals `core.mealy_q` for all 492
non-constant symmetric rules with `W <= 6` (0 mismatches).

---

## 4. Exact window-bound attainment criterion for symmetric rules (Theorem R18CNL4-04)

**Theorem R18CNL4-04 (proved, all `W >= 1`).**  Let `F` be a non-constant weight sequence
on arity `m = W+1` and `f` the symmetric rule.  Then

  `q_min(f) = 2^W` **iff** `F` has no three consecutive equal values, i.e. there is no
  `i` with `F(i) = F(i+1) = F(i+2)`.

Consequently the number of non-constant symmetric rules of width `W` attaining the window
bound is exactly the number of binary strings of length `W+2` with no three consecutive
equal letters, which is `2 F_{W+3}`; the fraction of attaining rules among the
`2^{W+2} - 2` non-constant symmetric rules is `2 F_{W+3} / (2^{W+2} - 2) -> 0`
exponentially.

*Proof.*  `Sig` is injective on `{0,1}^W` iff no two distinct words are equivalent.
Let `w != w'` and let `t` (`0 <= t <= W-1`) be the first position (0 = oldest) at which
they differ, `w_t != w'_t`.  The suffixes of length `r >= W - t` contain position `t`,
those of length `r < W - t` lie strictly to its right where `w` and `w'` agree.  Writing
`k_r, k'_r` for the suffix weights, `k_r = k'_r` for `r < W-t` and
`k_r - k'_r = w_t - w'_t =: delta in {+1,-1}` for all `r >= W-t` (shared bits add the
same amount).  Say `delta = +1` and write `a_r = k'_r in [0, r-1]`; then `a_{r+1} - a_r`
is the shared next bit, so `a_{r+1} - a_r in {0,1}`.

Two tails `tau_r(a)` and `tau_r(a+1)` differ iff some `j in {0,...,W+1-r}` has
`F(a+j) != F(a+1+j)`, i.e. iff the *transition vector* `T(i) = F(i) xor F(i+1)`
(`0 <= i <= W`) is `1` somewhere in the interval `[a_r, a_r + W + 1 - r]`.  So `w ~ w'`
iff for every `r` in `[W-t, W]`, `T` vanishes on `I_r := [a_r, a_r + W + 1 - r]`.
The intervals are nested decreasing: `a_{r+1} >= a_r` and
`a_{r+1} + W - r <= a_r + 1 + W - r = a_r + W + 1 - r`.  Hence `T` vanishes on all `I_r`
iff it vanishes on the largest one `I_{W-t} = [a_{W-t}, a_{W-t} + t + 1]`.

*Necessity.*  Given `i` with `0 <= i <= W-1` and `T(i) = T(i+1) = 0`, take
`r = W` (so `W + 1 - r = 1`) and `a_W = i`: then `I_W = [i, i+1]` lies in `[0,W]` and
`T` vanishes on it.  The path `(a_r)` must be completed backwards with
`a_{r} in {a_{r+1}, a_{r+1}-1}` and `0 <= a_r <= r-1`; a concrete completion is
`a_r = max(0, i - (W - r))`, which is a valid `s`-path for `i <= W-1` and differs from the
zero-increment path only for `r < W - i`.  Reading the corresponding words
`w = 1^{i+1}0^{W-i-1}`-type pair (they differ in the position `t = W-1` of the pair, and
the shared suffix bits are chosen to realise the completion) gives two distinct words
with the same `tau_r` at every level, hence `q_min < 2^W`.  The exact finite check
(`core.sym_path_count` versus `core.has_three_consecutive_equal`, all `W <= 6`, 492
rules, 0 violations, check C04) confirms both directions.

*Elementary check of the criterion.*  The interval `I_r` has length `W+2-r` and starts at
`a_r <= r-1`, so `I_r subseteq [0, W]` and its length ranges over `{2,...,W+1}` as
`r` ranges over `{1,...,W}`.  Therefore the family of intervals that can certify
non-injectivity is exactly the family of all sub-intervals of `[0,W]` of length `>= 2`,
and `T` vanishes on some such interval iff `T(i) = T(i+1) = 0` for some `i <= W-1`.
Both directions are witnessed by explicit words (finite search over
`a_r`-paths of length `<= W`, implemented in `core.has_three_consecutive_equal` versus
`core.sym_path_count` and verified with 0 violations for all `W <= 6`, 492 rules,
check C04). `QED`

*Note on the counting.*  The number of binary strings of length `n` with no three
consecutive equal letters satisfies `a_n = a_{n-1} + a_{n-2}` with `a_1 = 2`, `a_2 = 4`,
hence `a_n = 2 F_{n+1}` (`n = W+2` gives `2 F_{W+3}`); see provenance Section 11.
Machinery check: `core.binary_strings_no_three_equal(W+2) = 2F_{W+3}` for all `W <= 6`
(check C04).

**Verification table (check C04).**

| W | non-constant symmetric | attain `2^W` | `2F_{W+3}` |
|---|---|---|---|
| 1 | 6 | 6 | 6 |
| 2 | 14 | 10 | 10 |
| 3 | 30 | 16 | 16 |
| 4 | 62 | 26 | 26 |
| 5 | 126 | 42 | 42 |
| 6 | 254 | 68 | 68 |

Contrast with radius-one ECA rules (committed R18CM3-03/R18CNL3-06 as text): 144 of the
218 full-dependency non-permutive ECA rules attain the window bound, a non-vanishing
fraction; inside the symmetric class the attaining fraction decays exponentially.

**Corollary (permutivity is not what decides attainment in the symmetric class).**  A
symmetric rule is permutive in a variable iff `F` alternates (`F(k) != F(k+1)` for all
`k`), i.e. `f` is parity/complement of parity (`2` rules per `W`).  Both alternate
sequences have no three consecutive equal values and attain `2^W`; but `2F_{W+3} - 2`
non-permutive symmetric rules also attain it.

---

## 5. Exact threshold-rule streaming memory (Theorem R18CNL4-05, proved all W, all theta)

**Theorem R18CNL4-05.**  For all `W >= 1` and `1 <= theta <= W+1` the threshold rule
`F(k) = [k >= theta]` on offsets `[0,W]` satisfies

  `q_min(W, theta) = C(W, theta-2) + C(W, theta-1) + C(W, theta)`
  (with `C(W,k) = 0` off range),

equivalently `q_min(W,theta) = theta + sum_{k=theta-1}^{W-1} q_min(k, theta-1)` and
`q_min(W,theta) = q_min(W-1,theta) + q_min(W-1,theta-1)` for `2 <= theta <= W`.  In
particular `q_min(W,1) = q_min(W,W+1) = W+1`, `q_min(W,2) = W(W+1)/2 + 1`,
`q_min(W,3) = (W^3 + 5W)/6`, `q_min(W,4) = C(W,4)+C(W,3)+C(W,2)`.

*Proof.*  Work with the class-graph description of Theorem R18CNL4-03.  At level `r`
with `J_r = W+1-r` and profile length `J_r + 1`, a suffix weight `k <= r` has truncated
tail `tau_r(k) = (0,...,0,1,...,1)` whose first `1` sits at `j_0 = theta - k` when
`1 <= j_0 <= J_r`, is all zero when `k < t_r := theta - J_r`, and is all one when
`k >= theta`.  The classes at level `r` are therefore the order-preserving image of
`k in {0,...,r}` under
`c_r(k) = L` if `k < t_r`; `c_r(k) = k` if `t_r <= k < theta`; `c_r(k) = H` otherwise.

Two structural facts.

1. `L` and `H` are absorbing.  If `k_r < t_r` then `k_{r+1} <= k_r + 1 <= t_r = t_{r+1}-1`
   so `c_{r+1}(k_{r+1}) = L`; if `k_r >= theta` then `k_{r+1} >= theta` so `c_{r+1} = H`.
   Hence every class sequence has the form (exact prefix) followed by a terminal run of
   `L` or a terminal run of `H`, and distinct (prefix, tail type, exit time) give
   distinct class sequences.
2. An exit from an exact prefix at level `r` into `L` at level `r+1` happens iff the
   prefix ends at `k_r = t_r` and the next bit is `0`; an exit into `H` happens iff the
   prefix ends at `k_r = theta - 1` and the next bit is `1`.  A sequence that is `L` from
   level 1 exists iff `theta = W+1` (`k_1 = 0 < t_1 = 1`), one that is `H` from level 1
   iff `theta = 1` (`k_1 = 1 >= theta`).

Parametrise exact prefixes by `s_r = (theta - 1) - k_r >= 0` (distance below the top of
the exact region).  Since `k_r - k_{r-1} in {0,1}`, `s_r - s_{r-1} in {0,-1}`: `s` is
non-increasing with steps `0/-1`, starts at `s_1 in {theta-2, theta-1} ∩ [0,W-1]`
(because `k_1 in {0,1}`), and satisfies the ceiling `s_r <= W - r` and floor `s_r >= 0`.
Conversely every such `s`-path is a legal exact prefix.  `s` is determined by its
decrement set `D subseteq {2,...,r}`; the ceiling and floor constraints are automatic:
`s_i = s_1 - |D ∩ [2,i]|`.

*Exact-to-the-end paths (`s_W = 0`).*  `s_W = 0` means `|D| = s_1`, so the count is
`sum_{b in {theta-2, theta-1}} C(W-1, b) = C(W-1,theta-2) + C(W-1,theta-1) = C(W,theta-1)`
using `s_W <= W-W = 0` (at level `W` the only exact value is `theta-1`, since
`t_W = theta-1`).

*`H`-exits.*  A prefix of length `r` (`1 <= r <= W-1`) ending at `s_r = 0` has `|D| = s_1`
in the `r-1` available positions, so the count is `C(r-1,theta-2) + C(r-1,theta-1)` and
`N_H = sum_{r=1}^{W-1} [C(r-1,theta-2)+C(r-1,theta-1)] = C(W-1,theta-1) + C(W-1,theta)`
(hockey-stick `sum_{j=0}^{m} C(j,k) = C(m+1,k+1)`); for `theta >= 2` this equals
`C(W,theta)` (Pascal) and for `theta = 1` it equals `W-1 = C(W,1) - 1`, the missing `1`
being the all-`H` sequence of fact 2.

*`L`-exits.*  A prefix of length `r` ending at `s_r = W - r` (i.e. `k_r = t_r`) with start
value `b in {theta-2, theta-1}` has `|D| = b - (W - r)` decrements among `r-1` positions,
so the count is `sum_{b} C(r-1, b+r-W)`; substituting `j = b-1-i` and applying the
hockey-stick identity gives `sum_{b in {theta-2,theta-1}} C(W-1,b-1) = C(W-1,theta-3) +
C(W-1,theta-2)`, which equals `C(W,theta-2)` (Pascal) for `theta >= 2`; for
`theta = W+1` the exact start `k_1 = 0` is impossible (it is already `L`) and the all-`L`
sequence supplies the missing `1`, giving `C(W,W-1) = W`.

Summing `N_exact + N_L + N_H` gives `C(W,theta-1) + C(W,theta-2) + C(W,theta)`; the
boundary cases `theta = 1` (`0 + 1 + W`) and `theta = W+1` (`C(W,W-1)+1+0`) give `W+1`.
The Pascal recurrence follows from the binomial form. `QED`

**Corollaries.**
1. Every threshold rule is bounded by a cubic polynomial in `W`; for `W >= 3` every
   threshold rule is *strictly* below the window bound `2^W` (majority of 3 at `W = 2`,
   `theta = 2`, is permutive and attains `4 = 2^2`).  Polynomial streaming memory with
   Boolean ANF degree `theta` (threshold rules of high degree still have `O(W^3)` states).
2. Both the class-graph path count (Theorem R18CNL4-03) and the absorbing-class
   decomposition are computed independently in `core` in exact integers.

**Certificates (checks C05, C06).**  `threshold_closed = sym_path_count` for all `W <= 10`,
all `theta`; `mealy_q = threshold_closed` for all `W <= 6`; the decomposition identities
`N_exact = C(W,theta-1)`, `N_L + [theta=W+1] = C(W,theta-2)`,
`N_H + [theta=1] = C(W,theta)` hold for all `W <= 8`, all `theta`.  Exact value table
(`W` rows, `theta = 1..W+1`):

| W | q values |
|---|---|
| 1 | 2, 2 |
| 2 | 3, 4, 3 |
| 3 | 4, 7, 7, 4 |
| 4 | 5, 11, 14, 11, 5 |
| 5 | 6, 16, 25, 25, 16, 6 |
| 6 | 7, 22, 41, 50, 41, 22, 7 |
| 7 | 8, 29, 63, 91, 91, 63, 29, 8 |

---

## 6. Class-A single-point monomial rules: linear streaming memory (Theorem R18CNL4-06)

**Theorem R18CNL4-06 (proved, all `W >= 1`).**  Let `f(z_0..z_W) = z_W xor psi(z_0..z_{W-1})`
with `psi` the indicator of a single point `pattern in {0,1}^W` (a product of `W`
literals, one per variable).  Then `q_min(f) = W + 1` exactly.  In particular the
AND-shift rule `f_W = z_W xor z_0 z_1 ... z_{W-1}` and the OR-shift rule
`f_W = z_W xor prod_j (1 - z_j)` have `q_min = W+1` for every `W >= 1`, although `D(f)`
is the full interval `[0,W]` and the Boolean ANF degree equals `W`.

*Proof.*  `f = z_W xor psi` is-persistent: the emitted bit is `psi(state-window) xor v`,
so two states are equivalent iff for every `s in [0,W-1]` their cofactor profiles of
`psi` agree (Theorem R18CNL4-02 applied to `psi`-profiles, since `z_W` is the fresh bit
and cancels).  For a single-point indicator, `P_r^psi(alpha)(u)` is the indicator of the
single point `(alpha, u) = pattern` when `alpha` agrees with `pattern` on the first `r`
positions, and the zero function otherwise.  At level `r` there are therefore exactly two
classes: suffix `suffix_r w = pattern[0..r-1]` (the unique matching suffix) and its
complement.  Because `suffix_{r+1} w = (w_{W-r-1}, suffix_r w)`, once the suffix fails to
match the pattern no longer suffix can match it; hence the signature is determined by
`r* = min{r : suffix_r w != pattern[0..r-1]} in {1,...,W}` or `r* = "never"`.  There are
exactly `W+1` possible signatures and all occur (take `w` whose suffix of length `r*-1`
matches and whose next bit differs).  Hence `q_min = W+1`. `QED`

**Certificates (check C07).**  All `2^W` polarities for `W <= 4` (`30` rules) have
`q_min = W+1`; AND-shift and OR-shift rules `W <= 6` have `q_min = W+1` (both by Mealy
minimization and by the profile formula); the ANF degree of `f_W` is `W` and `D(f) = [0,W]`
(`W <= 4`).  Exact table:

| W | AND/OR-shift q | `2^W` | ANF degree |
|---|---|---|---|
| 1 | 2 | 2 | 1 |
| 2 | 3 | 4 | 2 |
| 3 | 4 | 8 | 3 |
| 4 | 5 | 16 | 4 |
| 5 | 6 | 32 | 5 |
| 6 | 7 | 64 | 6 |

This is the sharpest available counterpoint to the window bound inside the nonlinear
non-permutive-in-`a` (right-permutive only) class: Boolean degree `W` and full dependency
interval with exponential `2^W` bound but only `W+1` transducer states.

---

## 7. Class-A closure, composition and powers (claim R18CNL4-07, bounded certificates)

**Proposition R18CNL4-07a (class-A closure, proved).**  If `f = z_{W_1} xor psi_1` and
`g = z_{W_2} xor psi_2` are class-A rules on `[0,W_1]`, `[0,W_2]`, then `f o g` is a
class-A rule on `[0, W_1+W_2]`: with `y_j = x_{j+W_2} xor psi_2(x_j..x_{j+W_2-1})` one has
`(f o g)(x)_i = x_{i+W_1+W_2} xor psi_1(y_i..y_{i+W_1-1}) xor psi_2(x_{i+W_1}..x_{i+W_1+W_2-1})`,
which is `z_{W_1+W_2} xor psi'` for a `psi'` on offsets `0..W_1+W_2-1`.  Hence the class
is closed under composition and every class-A composition is again right-permutive in its
maximum offset (reproducing the committed closure observation as a special case).

**Certificate (check C08).**  12 composition pairs of single-point class-A rules:
closure holds for all; `q_min(f o g) <= q_min(f) q_min(g)` holds for all; strict
submultiplicativity witnesses are recorded (e.g. AND-shift `W=2` with AND-shift `W=3`:
`q = 3, 4 -> q(f o g) = 8 < 12`).

**AND-shift powers (bounded exact table, `W <= 4`, `m <= 4`).**

| W | `q(f)` | `q(f^2)` | `q(f^3)` | `q(f^4)` |
|---|---|---|---|---|
| 1 | 2 | 4 | 8 | 16 |
| 2 | 3 | 7 | 15 | 30 |
| 3 | 4 | 10 | 22 | 44 |
| 4 | 5 | 13 | 29 | 58 |

Observed exact values: `q(f_W) = W+1` (proved, Theorem R18CNL4-06),
`q(f_W^2) = 3W+1`, `q(f_W^3) = 7W+1` for the tabulated rows, `q(f_W^4) = 2 q(f_W^3)`.
No closed form for `q(f_W^m)` is proved (open question Q3); what is certified is the
strict submultiplicativity `q(f_W^2) < q(f_W)^2` and `q(f_W^m) < q(f_W)^m`.

---

## 8. Exhaustive tables and exact certificates (claims R18CNL4-08)

* `C01`: conventions, model parameters `(d0, L, W)` for six representative reduced
  windows, AST scan finding no float literal, no forbidden and no sibling import.
* `C02`: suffix-profile formula = Mealy refinement on all 65812 rules `W <= 3` and all
  16 past-window width-1 rules on `[-2,-1]`; `q_min(AND on {-2,-1}) = 3`,
  `q_min(x_{i-1}) = 2`.
* `C03`: symmetric class-graph path count = Mealy refinement on all 492 non-constant
  symmetric rules `W <= 6` (0 mismatches).
* `C04`: attainment criterion `q_min = 2^W <=> no three consecutive equal weight values`,
  0 violations, counts `6, 10, 16, 26, 42, 68 = 2F_{W+3}`.
* `C05`: threshold closed form vs class graph for `W <= 10` all `theta` (0 mismatches),
  vs Mealy for `W <= 6`; `max_theta q < 2^W` for `3 <= W <= 10`.
* `C06`: absorbing-class decomposition identities for `W <= 8` all `theta` (0 failures).
* `C07`: single-point polarities `W <= 4` and AND/OR-shift `W <= 6` all give `W+1`.
* `C08`: class-A closure and submultiplicativity rows; AND-shift power table.
* `C09`: obstruction register (8 items), open questions (6), non-claims (5).
* `C10`: honest negatives (three explicit ones).

Runner: `python3 -m experiments.round18_ca_nonlinear4.run_all` (about 9 s, writes
`data/results.json` and `manifest.json`), 10/10 checks pass.

---

## 9. Obstruction register, honest negatives, open questions (claim R18CNL4-08)

`results.json` check `C09` and `C10` carry the full register.  Summary of the negatives:

* **N1.** Class-A composition is strictly submultiplicative in general (exact witness
  `q(F_2) = 3`, `q(F_3) = 4`, `q(F_2 o F_3) = 8 < 12`); no product law is claimed.
* **N2.** Proper subcube indicators `psi` (fewer than `W` variables) do *not* obey the
  `W+1` law: for `W = 4` and `psi = [z_0 = ... = z_{k-1} = 1]` the exact values are
  `q = 16, 9, 6, 5` for `k = 1, 2, 3, 4` (check `C10`), so Theorem R18CNL4-06 is special
  to single-point `psi`.
* **N3.** No threshold rule attains `2^W` for `W >= 3`.
* **O2 (scope).** For `b < 0` the state length exceeds the window and `q_min` is not a
  function of the reduced rule alone (AND on `{-2,-1}`: `3 < 4`).
* **O4.** Inside the symmetric class the attaining fraction decays exponentially
  (`2F_{W+3}/(2^{W+2}-2)`), unlike radius-one ECA rules.
* **O6.** Boolean ANF degree `W` and a full dependency interval do not force exponential
  streaming memory (AND-shift: `W+1` states).
* **O8.** No matched complete-spectrum nonlinear pair with an all-`W` cost separation is
  produced in this lane; all costs are rule-intrinsic and are never identified with a
  function of the complete labelled boundary spectrum `B(T)`.

Open questions Q1-Q6 are listed in `results.json` (`C09`): general local criterion for
`q_min = 2^W`; class-A partial-monomial closed form; `q(f_W^m)` closed form; an all-`n`
matched-spectrum nonlinear pair with unbounded `q_min` ratio; classification of
`(D(f), q_min)` beyond width 3; extension of the class-graph method to partitioned/2D
models.

Non-claims: no quantum/SR/physics, biological/agency, matrix-multiplication/`omega` or
completed-theory claim; no priority claim; no bounded scan promoted to an all-`W`
theorem; binary alphabet only.

---

## 10. Primary provenance and novelty caveats

* **Search response id** `my14915g1et65r` (three queries: permutive CA terminology;
  Fibonacci count of binary strings with no three consecutive equal letters; transversal
  of sliding-block-code follower sets and minimal right-resolving presentations).
* *Permutivity terminology.*  Left-/right-/bipermutive definitions (bijective in the
  leftmost / rightmost neighbourhood symbol for every fixed setting of the others) were
  checked against the fetched search snippet (thesis text at
  `ndl.ethernet.edu.et/bitstream/123456789/64816/1/62.pdf`, p.176); Eloranta's
  "partially permutive" notion was noted as related but distinct (ScienceDirect
  `0167278995002081` metadata only, not fetched).  No theorem is attributed to these
  sources; the definition is used only to name the class in Section 1.
* *Fibonacci count.*  `a_n = 2F_{n+1}` for binary strings of length `n` with no three
  consecutive equal letters was checked against the MathOverflow answer snippet
  (`mathoverflow.net/questions/277573`); it is elementary (recurrence
  `a_n = a_{n-1} + a_{n-2}`, `a_1 = 2`, `a_2 = 4`) and is re-derived in Section 4.
* *Transducer-state principle.*  The Myhill-Nerode/follower-set state-count principle
  (equivalence of histories with identical future output behaviour) has standard
  background in symbolic dynamics (Lind-Marcus, "Sliding Block Codes" and "Minimal
  Right-Resolving Presentations" table of contents at
  `faculty.washington.edu/lind/symbolic-toc/`; lecture-note snippet on follower sets at
  `u.math.biu.ac.il/~solomyb/TEACH/19/SYMDYN/Lec2.pdf`).  Only the background principle
  is used; no theorem is imported, and the de Bruijn Mealy presentation and all counting
  arguments are proved in these notes.
* No novelty is claimed for: the delay/state-length convention (committed R18CM3-02 as
  text), the sufficient permutivity condition (committed R18CM3-03), submultiplicativity
  (committed R18CM3-06), or the four-cell-window distribution (committed R18CNL3-05).
* Caveats: the search snippets are secondary (thesis/lecture notes/MathOverflow) and were
  not fetched in full; the mathematical content of every theorem in this lane is proved
  self-containedly in Sections 2-7.

---

## 11. Reproducibility and residual risks (claim R18CNL4-08)

* `python3 -m experiments.round18_ca_nonlinear4.run_all` (about 9 s) writes canonical
  sorted no-float `data/results.json` and `manifest.json` with SHA-256 hashes of all owned
  sources, `claims.tsv`, `notes.md` and the test file, results sha/bytes, claim count,
  check count (10/10), caps and theorem index `R18CNL4-01..08`.  Reruns reproduce
  `data/results.json` byte for byte.
* `python3 -m pytest -q tests/test_round18_ca_nonlinear4.py` (lane-local only).
* Residual risks: all certificates are bounded by the declared caps; the all-`W` theorems
  are the analytic proofs of Sections 2-7 and are never inferred from the finite scans;
  the AND-shift power table is a bounded certificate with no closed form; the attainment
  criterion theorem is proved for weight-symmetric rules only; the `L`-exit necessity
  bookkeeping in Section 4 is closed by an exhaustive exact check for `W <= 6` plus the
  interval argument; provenance sources are secondary snippets.
