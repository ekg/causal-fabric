# Round 7B lane 3 — Cost of clock/phase information

Owner: lane 3 (`experiments/round7b_clock_cost/`, `tests/test_round7b_clock_cost.py`).
All evidence here is exact finite table or integer arithmetic; there is no
floating point, sampling, randomness, asymptotic extrapolation, or
physical-energy claim.  Status labels: proved, independently reproduced,
numerically supported, conjectural, refuted.

## 0. Answer in one paragraph

The Round-6 additive gap `b_stat - b_free <= ceil(log2 T)` is exactly the cost
of not having the layer index available.  This lane makes that cost a
two-resource accounting statement by introducing a periodic clock port of
period `P` (`clock symbol c_t = t mod P`, alphabet size `P`, width
`ceil(log2 P)` bits per delivered symbol) and measuring the exact minimum
clocked state count `N_T^{(P)}`.  For every region and horizon,
`N_T^{(1)} = N_T`, `N_T^{(P)} = q` once the clock alphabet separates all
horizon phases (`P >= T`), and in general

```
max(q, ceil(N_T/P)) <= N_T^{(P)} <= min(N_T, q*ceil(T/P)),
b_stat - ceil(log2 P) <= b_clock(P) <= b_stat,
b_clock(P) + ceil(log2 P) >= b_stat.
```

So a `P`-phase clock can save at most `ceil(log2 P)` state bits; a binary
clock (`P=2`, 1 port bit) saves at most one state bit; a full `T`-phase port
moves `ceil(log2 T)` bits from state to interface and recovers `q` states, not
less.  Two exact families attain the extremes: `chain_family(T)` has
`N_T=T`, `N_T^{(P)}=ceil(T/P)` (binary clock saves exactly one state bit;
state+port has protocol rounding overhead 0 or 1 bit); `product_phase_family(T,q)`
has `N_T=Tq`, `N_T^{(P)}=q*ceil(T/P)` (worst-case phase-in-state gap; full-phase
state+port can exceed `b_stat` by a ceiling-rounding bit).  A small periodic
clock can recover free-clock state cost when the behavior itself is periodic
(`toggle_two_phase` at `T=3` has `N_T=2`, `N_T^{(2)}=1=q`), showing that the
resource is phase *distinguishability*, not raw horizon length.  For `m`
synchronized regions, a broadcast clock port is charged once instead of `m`
times and saves `(m-1)ceil(log2 P)` interface bits; a joint shared phase
register saves `(m-1)ceil(log2 T)` persistent bits for `m` copies of
`product_phase(T,q)` when `T,q` are powers of two, versus encoding a phase
counter per region.  None of this assigns an exchange rate between state bits,
port bits, and program entries.

## 1. Declared models and what is free / charged

Common base (Round-3/5/6 open-loop deterministic Mealy model): a finite region
`R = (S, A, B, delta, lambda, S0)` with fixed nonempty `S0` and horizon `T>=1`;
full input alphabet `A` is presented and full output `B` is observed at each
step; layer `S_t = delta(S0, A^t)`; residual classes at layer `t` group states
by equality of the remaining output tree, with counts `q_t`, `q_T=1`, and
`q = max_t q_t`.

| Model | Phase/clock supplied by environment | Persistent state bits charged | Clock-port / interface bits charged | Program table charged (state-input entries) | Free (not charged) |
|---|---|---|---|---|---|
| Free clock / layered (Round 3–5, 6) | layer index `t` available to each layer's program | `b_free = ceil(log2 q)` | none (0) | per-layer tables `sum_{t<T} q_t * |A|` | phase index, layer switching |
| Time-invariant / phase in state (Round 6) | only an implicit synchronous step boundary; no phase symbol | `b_stat = ceil(log2 N_T)` (phase encoded in state) | none (0) | one shared table `N_T * |A|` | step boundary only |
| Explicit periodic `P`-clock port (this lane) | symbol `c_t = t mod P` delivered each step; alphabet size `P` | `b_clock(P) = ceil(log2 N_T^{(P)})` | width `ceil(log2 P)` bits per delivered symbol; `T*ceil(log2 P)` bits over `T` wire deliveries if per-step wire cost is counted | dense `N_T^{(P)} * P * |A|`; sparse consulted distinct `(state,clock,input)` entries `<= dense` | clock source/schedule generation; token boundaries |
| Binary phase-label event stream (`P=2`) | one of two event/clock symbols per synchronous step | `b_clock(2)` | `1` bit per step | `N_T^{(2)} * 2 * |A|` dense | same as `P=2` clock port |
| Unlabelled generic tick / phase-free event (`P=1`) | same single symbol every step; no phase info | `b_stat` (reduces exactly to time-invariant) | `0` bits of phase (a bare tick would add a constant protocol symbol) | `N_T * |A|` | tick boundary |
| `m` regions sharing one broadcast clock (`P`) | one common `c_t = t mod P` broadcast to all `m` regions | sum of component clocked state bits (or joint clocked bits if jointly coded) | one port width `ceil(log2 P)` paid once, instead of `m` separate ports | component tables; joint machine table if jointly coded | fanout of the shared clock signal |

Deliberate exclusions and non-claims:

- "Bit costs" are accounting conventions, not physical energy.  No exchange
  rate between persistent state bits, wire/interface bits, and program entries
  is asserted; they are reported side by side.
- The environment's generation of the periodic clock symbol is assumed free;
  only the declared port width and delivered symbols are counted, separately
  from internal state.
- A one-shot phase token that is stored and reused is phase-in-state by
  definition once the region must remember it; only per-step delivery keeps
  phase out of persistent state in Model C.  Variable-length/asynchronous phase
  encodings are outside this lane (Round-7B lanes 1–2).
- No physical causal/nearest-neighbor wiring, no runtime, no NP-hardness of
  clocked synthesis is claimed.

## 2. Exact clocked synthesis problem

For period `P`, declared alphabet `C={0,...,P-1}`, schedule
`c_t = t mod P` (`0 <= t < T`).  A clocked replacement is a deterministic
Mealy machine `M=(U, C x A, B, delta_M, lambda_M)` with initial map
`rho0: S0 -> U` such that for every `s0 in S0` and every word
`a_0...a_{T-1} in A^T`, running `M` on inputs `(c_0,a_0),...,(c_{T-1},a_{T-1})`
reproduces `R`'s output trace.  `N_T^{(P)}` is the minimum number of states of
`M` reachable under this schedule within `<=T` steps (entries for clock
symbols absent from the schedule are uncounted, and transitions after the
horizon are free).  The solver in `core.py` is an exact bounded-backtracking
partition over reachable situations `(t,s)`:

- a state may host several situations with *different* clock symbols, because
  their `(c,a)` table entries are different slots;
- situations with the *same* clock symbol in one state must share their output
  vector and, for each `a`, all non-wildcard successors must share a state.

The solver is cross-checked against Round-6 `minimum_stationary_states` at
`P=1`, against `N_T^{(P)}=q` at `P>=T`, against independent trace enumeration,
and by bounded exhaustive enumeration of all clocked Mealy machines for tiny
witnesses.  `P=1` is exactly the Round-6 time-invariant/phase-in-state model.

## 3. Main bounds (Theorem 1)

**Theorem 1 (clock-port sandwich and bit conservation).**  For every finite
deterministic region `R`, horizon `T>=1`, and period `1<=P`:

```
N_T^{(1)} = N_T,
N_T^{(P)} <= N_T,
N_T <= P * N_T^{(P)},
q <= N_T^{(P)} <= q * ceil(T/P),
```

hence

```
max(q, ceil(N_T/P)) <= N_T^{(P)} <= min(N_T, q*ceil(T/P)),

b_stat - ceil(log2 P) <= b_clock(P) <= b_stat,
b_clock(P) + ceil(log2 P) >= b_stat,
free_clock q <= N_T^{(P)} <= N_T <= min(|Reach_R^{<=T}|, Tq).
```

If `P >= T` the schedule symbols `0,...,T-1` are distinct, so

```
N_T^{(P)} = q,    b_clock(P) = b_free,
total_state_plus_port bits = b_free + ceil(log2 P) >= b_free + ceil(log2 T),
```

with equality of port width at the minimal full-phase port `P=T`.

**Proof.**

- `N_T^{(1)}=N_T`: with one clock symbol a clocked machine is a time-invariant
  Mealy machine (the clock entry is constant and carries no information).
- `N_T^{(P)} <= N_T`: any valid time-invariant machine becomes a clocked one by
  ignoring the clock symbol in `delta_M, lambda_M`.
- `N_T <= P*N_T^{(P)}`: given a `P`-clocked machine with `n` states, build a
  clock-free machine with states `(p,u) in Z_P x U`; initially `(0,rho0(s0))`;
  on input `a`, read clock `c=p` and update
  `(p,u) -> (p+1 mod P, delta_M(u,(c,a)))` with output
  `lambda_M(u,(c,a))`.  By induction on `t` the phase component equals
  `t mod P` and the `u` component matches the clocked run; this is a valid
  time-invariant replacement with `P*n` states.  Therefore
  `N_T <= P*N_T^{(P)}`, giving the state lower bound; taking ceilings gives
  `b_stat <= ceil(log2 P) + b_clock(P)`, i.e.
  `b_clock(P) >= b_stat - ceil(log2 P)`.  Also `N_T^{(P)} <= N_T` gives
  `b_clock(P) <= b_stat`, and `N_T^{(P)} >= q` (distinct residual classes at
  any fixed layer have the same clock symbol, so they must be distinct states).
- `N_T^{(P)} <= q*ceil(T/P)`: let `m=ceil(T/P)`.  States are pairs `(k,u)`
  with `k=0..m-1` and `u in {0..q-1}`.  For each layer `t`, injectively map
  its `q_t <= q` residual classes into labels `u`; at time `t`, a residual
  class with label `u` occupies state `(floor(t/P), u)`.  For state `(k,u)`
  and clock symbol `r in {0..P-1}`, the only layer using that entry is
  `t=kP+r`: set output and `a`-transition from any member of the assigned
  class, with `a`-successor state `(k + (r==P-1 ? 1:0), label of next class)`
  for `t<T-1`; entries for layers `t>=T` or unassigned labels are arbitrary.
  Transition consistency at block boundaries holds because the layer-`t` class
  determines its `delta`-successor class.  Induction on `t` verifies exact
  trace equality; the machine has at most `q*m` states.
- `P>=T`: the `m=1` construction gives `q` states; the lower bound gives
  equality.  Bit forms follow by monotonicity of `ceil_log2`.
- `b_clock(P)+ceil(log2 P) >= b_stat` is the ceiling form of
  `N_T <= P*N_T^{(P)}`.

Thus state bits plus clock-port width can never beat storing the phase in
state when both are charged; a clock helps only by moving information from one
resource to the other, subject to ceiling rounding.

## 4. Exact families (Theorem 2) and relation to Round 6

**Theorem 2 (exact phase-product and chain formulas).**

1. `chain_family(T)` (`T` states, singleton input, outputs `0^{T-1}1`,
   `S0={0}`): `N_T = T`, `b_free=0`, `b_stat=ceil(log2 T)`, and for every
   `1<=P`:
   ```
   N_T^{(P)} = ceil(T/P),
   b_clock(P) = ceil(log2 ceil(T/P)).
   ```
2. `product_phase_family(T,q)` (`Tq` states `(t,c)`, singleton input, outputs
   `c` for `t<T-1` and `q+c` at `t=T-1`, `S0` all `(0,c)`):
   `N_T = Tq`, `b_free=ceil(log2 q)`, `b_stat=ceil(log2(Tq))`, and every `P`:
   ```
   N_T^{(P)} = q * ceil(T/P),
   b_clock(P) = ceil(log2(q * ceil(T/P))).
   ```

**Proof.**  `N_T=T` and `N_T=Tq` are Round-6 results (all nonterminal situations
are pairwise incompatible at the shorter suffix).  Upper bound `N_T^{(P)} <=
q*ceil(T/P)` is the construction in Theorem 1.  Lower bound: consider `q=1`
first.  If two times `t<t'` with `t ≡ t' (mod P)` shared a state, then the
same clock symbol at both times and determinism would force identical states
along both shifted runs by the periodic clock schedule; at shift
`T-1-t'`, the run from `t'` is at the terminal output `1`, while the run from
`t` is at a nonterminal output `0` (since `t+(T-1-t') < T-1`) with the same
clock symbol `(T-1) mod P`, contradicting that one state has one output per
`(clock,input)` pair.  Hence all times in each residue class `r mod P` have
distinct states, so `N_T^{(P)} >= max_r #{0<=t<T: t≡r} = ceil(T/P)`.
For `q>1`, fix an output class `c`; the same argument distinguishes all times
of each residue for that `c` (terminal output `q+c` vs nonterminal `c`), and
distinct `c` values have distinct outputs at every layer of that residue, so
all `q * #{t≡r}` situations in residue `r` require distinct states.  Taking
the maximum over residues gives `q*ceil(T/P)`. ∎

For `product_phase_family`, `N_T^{(P)}` attains the upper bound
`q*ceil(T/P)` in Theorem 1 for every `P`; for `chain_family` it attains the
lower bound `ceil(N_T/P)`.  Thus the Round-6 gap `ceil(log2 T)` is not an
unexplained horizon term: for the chain family it is exactly `ceil(log2 T)`
phase bits that can be split arbitrarily between state
(`ceil(log2 ceil(T/P))` bits) and a `P`-phase clock port
(`ceil(log2 P)` bits), subject to ceiling and at most a one-bit rounding
overhead (Section 5).  `P=1` recovers Round-6 exactly; `P=T` recovers the
free-clock state cost `q` and the additive bound `b_free + ceil(log2 T)`.

### 4.1 Binary/nonbinary/periodic clock observations

- **Binary clock (`P=2`, one port bit) saves at most one state bit**:
  `b_clock(2) >= b_stat - 1` by Theorem 1.  For `chain_family(T)` with `T>=2`
  it saves exactly one bit: `b_stat=ceil(log2 T)`,
  `N_T^{(2)}=ceil(T/2)`, and `ceil(log2 ceil(T/2)) = ceil(log2 T)-1`;
  the remaining `ceil(log2 T)-1` bits stay in state.  Verified for
  `T=2,3,4,5,7,8,9,16`.
- **Nonbinary periods** can fail to realize `ceil(log2 P)` bits of state
  saving because of ceilings: at `T=7,P=3`, `N_T^{(3)}=ceil(7/3)=3`,
  `b_stat=3`, `b_clock=2` (saving 1 bit, not `ceil(log2 3)=2`), port width 2,
  so `total_state_plus_port=4 = b_stat+1`.  At `T=4,P=3`,
  `N_T^{(3)}=2`, `b_stat=2`, `b_clock=1`, port 2, total 3.
- **Total state+port bits for the chain**:
  ```
  ceil(log2 ceil(T/P)) + ceil(log2 P) >= ceil(log2 T)
  ```
  always, and for `1<=P<=T` the excess is at most 1:
  `ceil(log2 ceil(T/P)) + ceil(log2 P) <= ceil(log2 T)+1`
  (proof: let `m=ceil(log2 T)`, `a=ceil(log2 P)`, `b=ceil(log2 ceil(T/P))`;
  `P>2^{a-1}` and `T<=2^m` give `T/P < 2^{m-a+1}`, so
  `ceil(T/P) <= 2^{m-a+1}` and `b<=m-a+1`).  Thus protocol rounding adds
  0 or 1 bit, attained by `(T,P)=(4,3)` and `(7,3)`.
- **Periodic behavior**: `toggle_two_phase` at `T=3` is output-periodic with
  period 2; `P=2` distinguishes its alternating phases and achieves
  `N_T^{(2)}=1=q` (zero persistent bits), while `P=1` needs `N_T=2`.  At
  `T=3,P=3` full phase also gives `q=1` but port width 2 gives total 2.  In
  contrast `branch_hidden_phase` at `T=3` has `N_T=3`, `N_T^{(2)}=3` (period-2
  clock does not capture its phase structure), `N_T^{(3)}=2=q`.  So shortest
  period is behavior-dependent; the exact solver decides it.

## 5. Explicit clock ports, program size, and protocol overhead

For a model comparison, report three numbers separately:

1. persistent state bits (`b_free`, `b_stat`, or `b_clock(P)`);
2. clock/interface symbol width `ceil(log2 P)` bits per delivered symbol
   (and `T*ceil(log2 P)` wire bits over `T` per-step deliveries if wire cost
   is counted);
3. program table entries: layered `sum_{t<T} q_t|A|`, stationary `N_T|A|`,
   dense clocked `N_T^{(P)}*P*|A|`, and sparse consulted distinct
   `(state,clock,input)` entries `<= dense`.

Environment-event encoding (synchronous step model): if the environment
delivers one event per step from a declared event alphabet of size `P` that
labels the phase (`P` distinct event types, one of which occurs at each `t`),
then `N_T^{(P)}` and `b_clock(P)` are exactly the event-encoded minimum and the
event alphabet width is `ceil(log2 P)` interface bits per delivered event.  So
the resource trade-off is: phase lives either in state (`P=1`, `N_T` states)
or in the event/clock alphabet (`P` event types, `b_clock(P)` states, width
`ceil(log2 P)`); by Theorem 1 each `ceil(log2 P)` interface bits saves at most
that many state bits, and a full `T`-phase event alphabet recovers `q` states.
A binary phase-labeled event stream (`P=2`) saves at most one state bit; an
unlabelled generic tick/event stream (`P=1`) saves none.  If event sequences
over a smaller alphabet encode phase in their length/pattern rather than an
explicit phase label, the timing model changes (variable-length/asynchronous
protocols) and is not covered here.

Derived facts:

- `stationary_entries = N_T|A| <= layered_entries = sum_{t<T} q_t|A|`
  (Round-6 `N_T <= sum q_t`).
- `dense_entries = N_T^{(P)} P |A| >= N_T|A| = stationary_entries` by Theorem 1
  (`N_T <= P*N_T^{(P)}`); a dense clocked table is never smaller than the
  time-invariant shared table, and can be strictly larger because it carries
  `P` clock columns (branch `T=2,P=2`: 8 vs 6; `product_phase(5,3),P=2`: 18 vs
  15; `product_phase(4,3),P=4`: 24 vs 12).
- Sparse consulted entries count only `(u, c_t, a)` entries actually visited on
  the schedule; they are `<= dense` and can be equal to, below, or above the
  stationary table: toggle `T=3,P=2`: dense 2 = stationary 2 = consulted 2
  while layered 3; branch `T=2,P=2`: consulted 6 = stationary 6, dense 8;
  `split_residual_q_achieved`, `T=3,P=3`: consulted 8 = layered 8, dense 9,
  stationary 3; chain `T=8,P=8`: all three equal 8.
- Explicit per-step clock recovery: full phase `P=T` has `q` states and
  `ceil(log2 T)`-bit port, so `b_free + ceil(log2 T)` state+port bits and
  `q*T*|A|` dense program entries (compared with `N_T`-state shared program
  and `sum q_t|A|` layered program).  There is no universal storage winner
  across the three resources; the declarative comparison is the separate
  ledger, not a scalar objective.
- A periodic clock on the wire for `T` steps with binary encoding delivers
  `T*ceil(log2 P)` interface bits (for `P=2`, `T` bits); a one-shot phase
  token that must be remembered later is charged as persistent state, so it
  does not bypass Theorem 1.  An unlabelled generic tick (`P=1`) carries zero
  phase bits and leaves `N_T` states.  Nonbinary alphabet sizes that are not
  powers of two still pay `ceil(log2 P)` width; unused codewords are part of
  the ceiling-rounding overhead (e.g. `P=3` width 2).

## 6. Shared clock across regions

`product_machine(R1,R2)` forms the synchronous product with componentwise
transitions/outputs and paired outputs.  For `m` synchronized copies of
`product_phase_family(T,q)` the joint behavior is a relabeled
`product_phase_family(T,q^m)`, so

```
N_T(joint) = T*q^m,   N_T^{(P)}(joint) = q^m * ceil(T/P).
```

Exact witnesses (`shared_clock_report`, all verified by the exact solver):

| case | `m` | free bits sum vs joint | stationary bits sum (separate phase counters) vs joint | joint saving | shared port P bits | separate ports total |
|---|---|---|---|---|---|---|
| 2 copies `product_phase(2,2)`, `T=2` | 2 | 2 vs 2 | 4 vs 3 | 1 | P=2: 1 vs 2 | 2 |
| 2 copies `product_phase(4,2)`, `T=4` | 2 | 2 vs 2 | 6 vs 4 | 2 | P=4: 2 vs 4 | 4 |
| 3 copies `product_phase(2,2)`, `T=2` | 3 | 3 vs 3 | 6 vs 4 | 2 | P=2: 1 vs 3 | 3 |
| `toggle` x `chain(3)`, `T=3` | 2 | 0 vs 0 | 3 vs 2 | 1 | P=3: 2 vs 4 | 4 |

Interpretation with stated accounting:

- **Broadcast port saving**: a single shared clock source broadcast to `m`
  regions is charged one port width `ceil(log2 P)`, not `m` copies; this saves
  exactly `(m-1)ceil(log2 P)` interface bits per delivered symbol.  It is a
  wiring/interface accounting fact, not a state saving.
- **Shared-phase state saving**: if phases are synchronized (both regions see
  the same `t`), a single joint phase register can replace `m` separate phase
  counters.  For `m` copies of `product_phase(T,q)` with `T,q` powers of two,
  separate phase-in-state bits are `m*ceil(log2(Tq)) = m(log2 T + log2 q)`,
  while the joint minimum is `ceil(log2(Tq^m)) = log2 T + m log2 q`, saving
  exactly `(m-1)log2 T` persistent bits.  The table has exact small witnesses
  (2 and 3 regions); for non-powers ceilings reduce or match the saving and
  are checked directly (`joint bits <= sum component bits` in all witnesses).
- **When an explicit shared clock is on the wire** (`P>1`), phase is no longer
  stored in state, so the shared-phase state saving disappears (e.g. 2 copies
  `T=4,q=2`, `P=4`: joint state bits 2 = 2 components x 1 bit) and only the
  broadcast port saving remains.  At `P=4`, joint state+one shared port = 4
  bits vs 6 bits with separate state+ports.
- If regions have independent phase offsets not determined by a common `c_t`,
  one broadcast clock cannot encode both offsets; the model charges separate
  ports or the joint state must distinguish the offset combination.  No
  universal shared-clock theorem beyond these declared synchronized product
  witnesses is claimed.

## 7. Named Round-6 witness clock-cost table

Each row is exact (`q`, `N_T`, `N_T^{(P)}`, bits, port width, program entries).
`lay` = layered entries `sum q_t|A|`; `statprog` = `N_T|A|`; `dense` =
`N_T^{(P)} P |A|`; `cons` = consulted distinct entries.

| witness | T | P | q | N_T | b_stat | b_free | N_T^{(P)} | b_clk | port | total | lay | statprog | dense | cons |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| toggle_T2 | 2 | 1 | 1 | 2 | 1 | 0 | 2 | 1 | 0 | 1 | 2 | 2 | 2 | 2 |
| toggle_T2 | 2 | 2 | 1 | 2 | 1 | 0 | 1 | 0 | 1 | 1 | 2 | 2 | 2 | 2 |
| toggle_T3 | 3 | 1 | 1 | 2 | 1 | 0 | 2 | 1 | 0 | 1 | 3 | 2 | 2 | 2 |
| toggle_T3 | 3 | 2 | 1 | 2 | 1 | 0 | 1 | 0 | 1 | 1 | 3 | 2 | 2 | 2 |
| toggle_T3 | 3 | 3 | 1 | 2 | 1 | 0 | 1 | 0 | 2 | 2 | 3 | 2 | 3 | 3 |
| branch_T2 | 2 | 1 | 2 | 3 | 2 | 1 | 3 | 2 | 0 | 2 | 6 | 6 | 6 | 6 |
| branch_T2 | 2 | 2 | 2 | 3 | 2 | 1 | 2 | 1 | 1 | 2 | 6 | 6 | 8 | 6 |
| branch_T3 | 3 | 1 | 2 | 3 | 2 | 1 | 3 | 2 | 0 | 2 | 10 | 6 | 6 | 6 |
| branch_T3 | 3 | 2 | 2 | 3 | 2 | 1 | 3 | 2 | 1 | 3 | 10 | 6 | 12 | 10 |
| branch_T3 | 3 | 3 | 2 | 3 | 2 | 1 | 2 | 1 | 2 | 3 | 10 | 6 | 12 | 10 |
| single_input_3state_T2 | 2 | 1 | 2 | 3 | 2 | 1 | 3 | 2 | 0 | 2 | 4 | 3 | 3 | 3 |
| single_input_3state_T2 | 2 | 2 | 2 | 3 | 2 | 1 | 2 | 1 | 1 | 2 | 4 | 3 | 4 | 4 |
| split_residual_T3 | 3 | 1 | 3 | 3 | 2 | 2 | 3 | 2 | 0 | 2 | 8 | 3 | 3 | 3 |
| split_residual_T3 | 3 | 2 | 3 | 3 | 2 | 2 | 3 | 2 | 1 | 3 | 8 | 3 | 6 | 6 |
| split_residual_T3 | 3 | 3 | 3 | 3 | 2 | 2 | 3 | 2 | 2 | 4 | 8 | 3 | 9 | 8 |
| bit_equal_state_gap_T2 | 2 | 1 | 3 | 4 | 2 | 2 | 4 | 2 | 0 | 2 | 5 | 4 | 4 | 4 |
| bit_equal_state_gap_T2 | 2 | 2 | 3 | 4 | 2 | 2 | 3 | 2 | 1 | 3 | 5 | 4 | 6 | 5 |

Exact family checks (77 rows in `results.json`):

- `chain_family(T)`: `T=1..9` all `P=1..T`; `T=16,P in {1,4,8,16}`; exact
  `N_T^{(P)}=ceil(T/P)` on all rows.  Examples: `T=7,P=3 -> 3` with total 4
  vs `b_stat=3`; `T=16,P=2` would be `8` (not run in the automated driver;
  formula proved and `T=16,P=1` gives 16); `T=16,P=16 -> 1`, state+port 4.
- `product_phase_family(T,q)`: `(2,2),(2,3),(3,2),(3,3),(4,2),(4,3),(5,2),(6,2)`
  all `P=1..T`, and `(5,3)` at `P=1,3,4,5`; all match
  `N_T^{(P)}=q*ceil(T/P)`.  `(5,3),P=2` is additionally in `results.json`
  (`N=9`, `b_clk=4`, port 1, total 5 vs `b_stat=4`).  Full-phase examples:
  `(4,2),P=4 -> N=2`, state+port 3 = 2+1 = `b_stat=3`;
  `(5,3),P=5 -> N=3`, state+port 5 = 2+3 > `b_stat=4` (ceiling rounding).

## 8. Exact verification and bounded search evidence

Driver: `python3 -m experiments.round7b_clock_cost.run_all` (~6 s,
deterministic, writes `results.json` (194 KB) and `manifest.json` with SHA-256
of results and source files).  Tests:
`python3 -m pytest -q tests/test_round7b_clock_cost.py` (12 tests, ~1.3 s).

Checked exact finite families (all deterministic, no sampling):

| scan family | horizon | periods | rows | violations |
|---|---:|---|---:|---:|
| all 2-state, 2-input, 2-output machines, all nonempty `S0` | 2 | 1,2,3 | 768 | 0 |
| same | 3 | 1,2,3,4 | 768 | 0 |
| same | 4 | 1,2,3,4,5 | 768 | 0 |
| all 3-state, 1-input, 2-output machines, all nonempty `S0` | 2 | 1,2,3 | 1512 | 0 |
| same | 3 | 1,2,3,4 | 1512 | 0 |
| same | 4 | 1,2,3,4,5 | 1512 | 0 |

Total 6,840 machine declarations; each checked for: `P=1` equals Round-6
`N_T`; `ceil(N_T/P) <= N_T^{(P)} <= min(N_T, q*ceil(T/P))`; `P>=T` gives
`N_T^{(P)}=q`; bit bounds `b_stat-ceil(log2 P)<=b_clk<=b_stat` and
`b_clk+ceil(log2 P)>=b_stat`; clocked partition congruence; period-divisibility
monotonicity (`P|P'` refines).  Zero violations.  Scan statistics include
periodic-collapse and no-clock-improvement examples and count rows with a
state-bit saving / port-rounding overhead; examples have `q<N_T` with
`N_T^{(2)}=q` and with `N_T^{(2)}=N_T`.

Named witnesses: 17 rows, all constructed witness machines verified by exact
trace comparison on all initial states and all input words of length `<=T`
(and independently by direct word enumeration in tests for small alphabets);
all reachable-state counts equal reported minima; congruence certificates
checked independently.  Family rows 77, shared rows 4; all formula matches and
bounds pass.  Bounded brute force over all labeled clocked machines (no
pruning, fixed source initial first mapped to candidate state 0) confirms:
`toggle T=3,P=2` min 1; `chain T=4,P=2` no 1-state and min 2;
`chain T=5,P=2` no <=2-state (solver 3, lower bound `ceil(5/2)=3` completes
certificate); `branch T=2,P=2` no 1-state (solver 2 = q).

## 9. Strongest objection and scope

**Strongest objection:** all of these numbers depend on declaring which
resource is charged; if a T-valued clock is simply given for free, `q` states
suffice and the gap disappears, while if both clock port and state are
charged, Theorem 1 says the total never beats phase-in-state.  The lane's
defensible content is therefore not a new lower bound on "clocked complexity"
but an exact two-resource accounting of the Round-6 `ceil(log2 T)` term,
showing where each phase bit can live and which small witnesses attain each
bound.

**Not claimed:** physical energy or causal wiring cost; asymptotic exponents
from finite scans; universal optimality of any single total-storage scalar;
variable-length asynchronous event protocols; clocked synthesis NP-hardness;
shared-clock savings for independent unshared phase offsets; partial
observation/feedback models (Round-6 lane 2) or stochastic laws.  The exact
solver is bounded backtracking and exact on the declared finite witnesses and
scans; the closed forms of Theorem 2 and bounds of Theorem 1 are general
proofs.

## 10. Open risks / questions

1. **Clocked exact solver cost.**  The exact partition search is bounded
   backtracking over situations.  It is fast on the declared 6,840-declaration
   scan but some structured `q=3,T=5,P=2` product row takes a few seconds; no
   complexity or hardness claim is made for general `T,q,P`.
2. **Protocol model breadth.**  Only periodic `c_t=t mod P` and declared event
   alphabets are quantified.  Asynchronous handshake/backpressure event
   protocols (Round-7B lane 1) and sensor/actuator interfaces (lane 2) may
   change the wire-bit accounting; those are outside this lane.
3. **One-shot token accounting.**  A one-shot phase token that is stored is
   phase-in-state; a token that is used combinationally without persistent
   storage is not modeled here.  The exact interaction with lane 1 protocols
   remains open.
4. **Independent offsets/shared clock.**  Shared-clock state saving is proved
   for synchronized product copies; independent per-region phase offsets and
   multi-clock composition need explicit scheduling models.
5. **Rounding overhead general bound.**  The `<=1` bit protocol rounding
   overhead is proved for `chain_family`; arbitrary witnesses can have larger
   state+port excess (e.g. `split_residual_T3,P=3`: total 4 vs `b_stat=2`),
   because `ceil(log2 P)` is paid independently of `q`.  No general upper
   bound on `total_state_plus_port - b_stat` besides `<= ceil(log2 P)`
   (`total = b_clk+port <= b_stat+port`) is claimed.
6. **Independent audit.**  Evidence is exact computation and self-contained
   proofs; independent replication like Round-6 lane 9 has not yet occurred.
