# Round-9 nonlinear lane (W4): exact bounded ECA block minimization

Owner: `round9-renorm-nonlinear`, round 9. Everything below is exact integer / GF(2) evidence
for the bounded panel declared in `core.py`; no floating point is used for quotient sizes or costs.
Bounded scans do not prove asymptotic claims.

## Declared model

* Rule convention: `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
* Block width `w >= 1`, state `x in {0,1}^w`, initial-state set = all `2^w` rows.
* Open port boundary with two external input bits `u_t=(u_L,u_R)`, encoded `u = 2*u_L + u_R`.
  One synchronous step is
  `x'_{t,i} = f_R(x_{t,i-1}, x_{t,i}, x_{t,i+1})` with `x_{t,-1}=u_{t,L}`, `x_{t,w}=u_{t,R}`.
* Output convention: current-edge port pair before each step,
  `y_t=(x_{t,0}, x_{t,w-1})`, encoded `(left<<1)|right`. For `w=1` both output ports
  read the same bit, so the effective output alphabet is `{00,11}`. For `w>=2` all four
  two-bit output symbols occur for every panel rule.
* Horizon `T`: inputs `u_0..u_{T-1}`, observations `y_0..y_T` (so `T` transition steps).
* Panel: nonlinear ECA rules `{22,30,45,54,110,126,184}` and additive controls `{60,90,150}`
  (`affine_parts` confirms controls are affine `(1,1,0)/(1,0,1)/(1,1,1)` with constant 0,
  and all seven selected nonlinear rules are non-affine). Widths `w=1..6`, horizons `T=0..3`.

## Exact quotient and cost definition

`P_0` groups rows by the 2-bit output. `P_k` refines `P_{k-1}` by the signature
`(output, P_{k-1}-class of successor for each of the 4 inputs)`. `P_T` is the exact minimal
horizon-`T` behavioural quotient; `q_T = |P_T|` is the number of distinct response trees over
all `4^T` input words. `P_inf` is the first fixed point (`P_{k+1}=P_k`), with `stable_T=k`
and `q_stable=|P_inf|`; its transition table is well defined on classes and gives an exact
time-homogeneous transducer. For `T < stable_T` the horizon quotient is realised as a layered
time-indexed machine (level `k` = remaining horizon `k`).

Costs are kept as separate fields (never collapsed):
`state_count=q`, `state_bits=ceil(log2 q)`, `input_alphabet_size=4`, `input_bits_per_step=2`,
`output_alphabet_size`, `output_bits_per_step=2`, `interface_bits_per_step=4`,
`transition_entries=4q`, `output_entries=q`, `transition_table_bits=4q*state_bits`,
`output_table_bits=2q`, `program_bits=transition_table_bits+output_table_bits`.
Layered costs use `state_count=sum_{k=0..T} q_k`, `transition_entries=4*sum_{k=1..T} q_k`,
`clock_bits=ceil(log2(T+1))`, and encoder table `2^w * ceil(log2 q_layer)` bits.
The homogeneous `quotient_cost` fields are flagged by `homogeneous_table_valid`
(= `is_stable_at_T`); a `P_T` table at `T<stable_T` is a convention for the index, not a
well-defined homogeneous transition table. Encoder entries are `2^w` (all initial rows) and
encoder bits are `2^w * state_bits`; clock bits are 0 only for homogeneous/stable machines.

## Exact bounded results

Full tables are in `data/results.json` (`quotient_table`, `stabilized_table`,
`regime_witnesses`, `composition.rows`). Summary of `q_T` for `T=0,1,2,3` and `q_stable`
(columns `w=1..6`):

| rule | T=0 | T=1 | T=2 | T=3 | q_stable | stable_T |
|---|---|---|---|---|---|---|
| 22 | 2,4,4,4,4,4 | 2,4,8,16,16,16 | 2,4,8,16,31,49 | 2,4,8,16,31,60 | 2,4,8,16,31,60 | 0,0,1,1,2,3 |
| 30 | 2,4,4,4,4,4 | 2,4,8,12,12,12 | 2,4,8,16,28,40 | 2,4,8,16,32,64 | 2,4,8,16,32,64 | 0,0,1,2,3,3 |
| 45 | 2,4,4,4,4,4 | 2,4,8,12,12,12 | 2,4,8,16,28,40 | 2,4,8,16,32,64 | 2,4,8,16,32,64 | 0,0,1,2,3,3 |
| 54 | 2,4,4,4,4,4 | 2,4,8,16,16,16 | 2,4,8,16,28,36 | 2,4,8,16,32,62 | 2,4,8,16,32,62 | 0,0,1,1,3,3 |
| 110 | 2,4,4,4,4,4 | 2,4,8,12,12,12 | 2,4,8,16,29,35 | 2,4,8,16,32,59 | 2,4,8,16,32,63 | 0,0,1,2,3,4 |
| 126 | 2,4,4,4,4,4 | 2,4,8,16,16,16 | 2,4,8,16,28,36 | 2,4,8,16,30,54 | 2,4,8,16,30,54 | 0,0,1,1,3,3 |
| 184 | 2,4,4,4,4,4 | 2,4,7,9,9,9 | 2,4,8,15,20,25 | 2,4,8,15,27,39 | 2,4,8,15,28,51 | 0,0,2,2,4,4 |
| 60 | 2,4,4,4,4,4 | 2,4,8,8,8,8 | 2,4,8,16,16,16 | 2,4,8,16,32,32 | 2,4,8,16,32,64 | 0,0,1,2,3,4 |
| 90 | 2,4,4,4,4,4 | 2,4,8,16,16,16 | 2,4,8,16,32,64 | 2,4,8,16,32,64 | 2,4,8,16,32,64 | 0,0,1,1,2,2 |
| 150 | 2,4,4,4,4,4 | 2,4,8,16,16,16 | 2,4,8,16,32,64 | 2,4,8,16,32,64 | 2,4,8,16,32,64 | 0,0,1,1,2,2 |

Exact checks (all in `data/results.json`):

* 240 `(rule,w,T)` quotient cases; exhaustive trace-tree signatures give
  `distinct_signatures==q_T` and `class equal iff signature equal` for every state pair:
  106,680 equivalence-pair checks and 107,100 layered replay checks, 0 failures.
* 3 additive controls x 6 widths x (4 horizons + stabilised): 90 checks against
  `q_T = 2^{observability_rank_exact(a,b,c,w,T)}` (the additive baseline formula),
  0 failures. This independently reproduces the additive baseline on the intersection.
* Held-out replay (`hold_T=4`, entirely outside the `T<=3` scan): 60 blocks, all states x all
  `4^4=256` words = 322,560 quotient replay checks for the stabilised homogeneous quotient,
  0 failures. 56/60 blocks have `P_3=P_inf`; 4/60 have `P_3` strictly coarser than `P_inf`
  (see negatives) and their stabilised replay still passes.
* Composition split scan: all ordered splits `w1+w2<=6`, 10 rules, 4 horizons = 600 rows;
  coupled product replay of raw global behaviour = 438,600 checks, 0 failures;
  composed-minimized count equals direct global minimised count in 600/600 rows.

## Composition vs direct global minimisation

For a split `w1+w2=w`, compose the local horizon-`T` quotients by feeding each block's
current-edge output into the neighbour's boundary port (A's right port = B's left cell,
B's left port = A's right cell) while exposing only the two outer ports. Every local class
pair is realised by a raw global row (all initial rows allowed), and the coupled product
minimised over the external interface has the same count as direct global minimisation of
width `w` in all 600 rows (exactness by induction over the remaining horizon).

Product-of-local-quotients state count `q1*q2` is an upper bound on the global minimised
count `qG`: strict compression `qG < q1*q2` occurs in 367/600 rows across all 10 rules;
equality occurs in 233/600 rows. Maximum compression on the panel: Rule 60, split 3+3,
`T=1`: `q1=q2=8`, product 64 (6 product state bits) -> global `qG=8` (3 bits), saving 3 bits.
Maximum nonlinear compression: Rule 30, split 3+3, `T=1`: product 64 -> global 12 (4 bits),
saving 2 bits. Explicit equality witness: Rule 22, split 1+1, `T=0`: 2*2=4 -> global 4.
Costs remain separate: product `ceil(log2(q1*q2))` can equal or exceed sum of individual
state bits; in this bounded panel `sum ceil(log2(qi)) - ceil(log2(q1*q2))` is 0 in every row.

## Explicit negatives (exact bounded witnesses)

1. **Non-power-of-two quotients refute the additive form on nonlinear blocks.**
   Of 240 quotient rows, 37 have `q_T` not a power of two. Smallest by state count:
   Rule 184, `w=3`, `T=1`: `q=7` (state_bits=3; 7 distinct response trees). Others include
   Rule 184 `w=4,T=1` q=9; Rule 22 `w=5,T=2` q=31; Rule 184 `w=6,T=3` q=39.
   The additive control grid has no such rows (all `q_T` are powers of two and match rank).
2. **Horizon-3 quotient need not be stable and can fail held-out replay.**
   4/60 blocks have `q_3 < q_stable`: Rule 110 `w=6` (59 -> 63, `stable_T=4`, 4 `P_3`
   classes split at length 4), Rule 184 `w=5` (27 -> 28, 1 split), Rule 184 `w=6`
   (39 -> 51, 11 split), Rule 60 `w=6` (32 -> 64, 32 split). Explicit length-4 witnesses
   (recorded in `held_out_replay.summary.instability_witnesses`):
   Rule 110 `w=6` states 2 and 14 agree in `P_3` but differ on word `[0,0,0,2]` with traces
   `[0,2,2,2,0]` vs `[0,2,2,2,2]`; Rule 184 `w=6` states 0 and 2 differ on word
   `[0,0,0,0]` with traces `[0,0,0,0,0]` vs `[0,0,0,0,1]`.
3. **Distinct raw rows can be behaviourally equivalent forever.**
   9 `(rule,w)` blocks have `q_stable < 2^w`; stabilised exact quotient witnesses include
   Rule 184 `w=4` states 10 and 12 (same output and same next class for every input symbol,
   so all input words give identical traces), Rule 22 `w=6` (60/64), Rule 54 `w=6` (62/64),
   Rule 110 `w=6` (63/64), Rule 126 `w=6` (54/64), Rule 184 `w=6` (51/64). The claim that
   all raw initial rows are pairwise distinguishable is therefore refuted for these blocks.
4. **Not every nonlinear block is full-state at horizon 3.** 10/60 `T=3` rows have `q_3 < 2^w`
   (e.g. Rule 184 `w=3` q=8=2^3 but `w=4` q=15<16; Rule 184 `w=6` q=39<64; Rule 22 `w=6`
   q=60<64); 50/60 `T=3` rows are full-state. Both facts are bounded exact tables.
5. **No bounded logarithmic or constant `q_stable` witness in this panel.** Every panel rule
   has `q_stable(6) >= 51` out of 64 (`22:60, 30:64, 45:64, 54:62, 110:63, 126:54, 184:51`,
   controls `60,90,150:64`). This is a bounded negative only, not an asymptotic exclusion.

## Bounded regime witnesses (H1-H5, no extrapolation)

* **H1 (constant/plateau, bounded):** `q_0(w)=4` for all 10 rules and `w=2..6`;
  `T=1` plateaus from `w=4` for every rule except Rule 60 (which plateaus from `w=3`):
  Rules 22/54/126 -> 16, Rules 30/45/110 -> 12, Rule 184 -> 9, Rule 60 -> 8,
  Rules 90/150 -> 16. Exact plateau rows are in `regime_witnesses`.
* **H2 (logarithmic, bounded):** no witness in the panel (see negative 5); label the
  extrapolation open.
* **H3/H4 (boundary-proportional / rapid, bounded):** exact `q_3` and `q_stable` tables above
  show state counts up to 64 and table entries `4q` up to 256 for `w<=6`; state bits
  `ceil(log2 q)` up to 6. No asymptotic growth rate is claimed.
* **H5 (bounded profile coincidence):** full `q_seq` profiles over `w=1..6` coincide for
  distinct rules only in `{30,45}` and `{90,150}` (8 profile groups among 10 rules). This is a
  bounded self-similarity/equivalence witness, not a universality-class theorem.

## Labeled conjectures (not proved; bounded-panel extrapolations)

* **R9NL-C1 (conjectural):** for the chaotic panel rules 30 and 45, `q_stable(w)=2^w` for all
  `w>=1` (holds for `w=1..6`; fails for other panel rules such as 184).
* **R9NL-C2 (conjectural):** `T_stab(w)` is nondecreasing in `w` for every panel rule
  (observed over `w=1..6`; sequences are listed above).
* **R9NL-C3 (conjectural):** Rule 184 (and similarly Rules 22/54/110/126) has
  `q_stable(w) < 2^w` for all `w>=4` (observed at the end of the bounded range only).

## Scope, limitations, and reproduction

The results cover only the declared panel, open port boundary, current-edge outputs, all
initial rows, exact integer arithmetic, and bounded `w<=6, T<=3` (plus held-out length-4
replay and exact stabilisation on the same `w<=6`). Other boundaries (ring, absorbing),
fixed/fewer initial states, next-edge or delayed outputs, larger widths/horizons, and
asymptotic claims are outside this lane; bounded tables cannot establish an exponent.
No claim is made about computational complexity, universal computation, or physical energy.

Reproduce:

```
python3 -m experiments.round9_renorm_nonlinear.run_all
python3 -m pytest -q tests/test_round9_renorm_nonlinear.py
```

`run_all` rewrites `data/results.json` and `manifest.json`; manifest `source_sha256` hashes
the committed source, notes, claims and test files.
