# Round 20 lane `round20_foundation` — Operational semantics and compatibility

Owner: `round20-foundation`, round 20, claim prefix `R20FND-`.
All arithmetic is exact (`int` and finite partition/codebook tables). No floats,
numpy/scipy, RNG, clock, third-party or sibling-lane imports, and no edits to
root files. Finite enumerations and the exact solver certify only the declared
caps; the local quotient-factorization theorem, constructive extension, capacity
coding and the full-DAG soundness/converse theorem are analytic for all finite
nonempty `X` and all finite typed DAGs with validated declared topological
order.

This lane is self-contained. It re-derives the partition semantics from
operational executable tables and intentionally overlaps the Round-19 model
conventions; it does not import or edit `experiments/round19_foundation` or any
other lane. No priority, external novelty or cross-model unification claim is
made.

## 1. Declared operational model (R20FND-01)

`core.py` implements the following exact finite model (conventions M1–M12 in
`data/results.json`):

- **Carrier:** finite nonempty `X = {0, ..., n-1}`, `n >= 1`, exact integers.
- **Source observations:** executable total maps `o: X -> A_o` into declared
  finite nonempty integer alphabets. Observations are uncharged and may be
  referenced by several source nodes.
- **Typed finite DAG:** nodes have kind `source`, `gate` or `sink`; a wire has a
  declared finite nonempty integer alphabet (its fixed codebook in the typed
  model) and a positive integer declared capacity. Every wire has exactly one
  producer node (a source or gate; each source/gate produces one wire). Sinks
  consume a nonempty list of wires. A wire may occur in any number of consumer
  input lists (free fanout); it is charged once. Every source/gate node has an
  outgoing wire; observation lists for sources may be empty (then the message is
  forced constant by the derived semantics).
- **Declared topological order:** `topo_order` must be a permutation of all node
  ids and every consumer must appear after the producer of each of its input
  wires (`compile_network` rejects duplicates, unknown ids, missing producers,
  bad kinds, wrong value lengths, duplicate alphabets, zero capacities and any
  topological violation). Wire search order is induced by the producer's
  position in this declared topological order.
- **Executable local tables:** each source, gate and sink node has a total
  executable table on the full declared product of its incoming alphabets
  (observation alphabets at sources, wire alphabets at gates/sinks) into its
  output alphabet (wire alphabet or declared sink demand alphabet). Tables are
  finite dicts; `table_to_json` gives a deterministic JSON representation.
- **Sink demands:** executable total maps `D_t: X -> Y_t` into declared demand
  alphabets; a total decoder table must satisfy `d_t((m_w(x))_w) = D_t(x)` for
  all `x in X`. Sink demand/decoder boundary is uncharged.
- **Capacities and codebooks:** a wire message `m_w: X -> A_w` must satisfy
  `|image(m_w)| <= cap_w`; because it is a map into the fixed codebook it also
  satisfies `|image(m_w)| <= |A_w|`. The declared effective capacity is
  `min(n, cap_w, |A_w|)`.
- **Operational realization:** one simultaneous assignment of wire message maps
  `m_w` and one total table per node such that, for every `x in X`, source
  tables evaluate observations to the output wire message, gate tables evaluate
  incoming wire messages to their output wire message, sink decoder tables
  evaluate incoming wire messages to the demand value, and all wire
  codebook/capacity checks hold.
- **Cost coordinates (exact integers):** sum of wire message class counts
  `total_message_classes` (primary), sum of exact bit ceilings
  `sum ceil(log2 k)` (`total_bit_ceiling`), maximum wire classes and wire count.
  Fanout is free because the shared wire message is counted once. Boundaries
  (observations, demands, decoder tables) are uncharged.

`compile_network` validates the typed declaration; `verify_operational_realization`
is the exact P1 checker; `build_operational_witness` performs converse
reconstruction (section 6).

## 2. Local quotient-factorization theorem (R20FND-02)

Let `m_i: X -> A_i` (`i` in a finite possibly empty index family) and
`m: X -> A_out` be finite maps. A deterministic total table
`g: prod_i A_i -> A_out` with

```
    m(x) = g((m_i(x))_i)   for all x in X
```

exists **iff**

```
    intersection_i ker(m_i)  subseteq  ker(m).
```

**Order and empty-meet convention.** Define `ker(m) = {(x,x'): m(x)=m(x')}`
and write `a <= b` iff `ker(a) subseteq ker(b)` (a is finer than b). The meet of
partitions is intersection of relations. The intersection over the empty family
is the universal relation `X x X` (the one-class top partition
`universal_rgs(n)`). Thus with no incoming maps, the condition says top is
contained in `ker(m)`, i.e. `m` is constant; the empty product is the singleton
tuple `()` and the constant table exists exactly then.

**Proof (necessity).** Suppose `g` exists and `(x,x')` lies in every
`ker(m_i)`. Then `m_i(x)=m_i(x')` for every `i`, so the incoming tuples are
equal and `m(x)=g(tuple)=m(x')`; hence the intersection is contained in
`ker(m)`.

**Proof (sufficiency).** Assume `R = intersection_i ker(m_i) subseteq ker(m)`.
Define the reachable tuple image

```
    Y = { (m_i(x))_i : x in X }.
```

For `y in Y` choose any `x_y` with tuple `y` and set `g(y) := m(x_y)`. If
`x, x'` both realize `y`, then `(x,x') in R subseteq ker(m)`, so
`m(x)=m(x')`; the value is independent of the choice and `g` is well-defined on
`Y`. For every tuple outside `Y` choose any fixed symbol `a_0 in A_out`
(nonempty since `X` is nonempty and `m` maps into `A_out`). This yields a total
table, and `g((m_i(x))_i)=m(x)` for every `x in X`. The output kernel is thus
coarser than / contains the meet of incoming kernels; reversing the inclusion
direction is wrong.

`core.local_table_exists` is the direct executable check; 
`core.local_factorization_condition` computes the predicted meet/refinement.
They agree exhaustively on `n = 2,3,4` (section 10).

## 3. Constructive decoder extension from reachable tuples (R20FND-03)

`core.constructive_decoder_extension(in_maps, out_map, in_alphabets, out_alphabet,
fill_symbol=None)` implements the sufficiency proof constructively:

1. Iterate `x = 0..n-1`; let `key = tuple(m_i(x))`; if `key` was seen with a
   different output value, return `well_defined=False` with an exact conflict
   witness `(previous_x, x, tuple, values)`. This happens exactly when the meet
   condition fails.
2. Otherwise record the unique reachable value for each `key`.
3. Enumerate the full declared product of the input alphabets. Fill reachable
   tuples with their unique values and every inaccessible tuple with
   `fill_symbol` (default: first symbol of `out_alphabet`). The result is a
   total executable table on the declared alphabets.

The table is **unique on the reachable tuple image** and **arbitrary on
inaccessible tuples**. If `N_total` is the full declared product size and
`N_reach` is the number of reachable tuples, the exact number of total
extensions is

```
    |out_alphabet| ** (N_total - N_reach),
```

an exact integer. Declared alphabets matter: unused codebook symbols create
inaccessible product tuples even when they never occur in messages. If
inaccessible tuples exist and `|out_alphabet| >= 2`, the total table is not
unique; nevertheless every extension has identical semantics on `X` because
inaccessible tuples are never evaluated. The counterexample in section 9.3
realises exactly 2 total extensions for a 2x2 product with 3 reachable tuples.

## 4. Capacity coding (R20FND-04)

Let `m: X -> A` have image size `k = |image(m)| = |X/ker(m)| >= 1`. The canonical
integer codebook is the first-occurrence RGS class labels `0..k-1`; the kernel
partition has exactly `k` classes.

- **Fixed-length binary code.** The minimal integer length `b` with an injective
  assignment of `k` classes to `{0,1}^b` is `ceil(log2 k)`, because `2^b >= k`
  is necessary and sufficient by counting. In exact integer form
  `bit_ceiling(k) = (k - 1).bit_length()` (`0` for `k=1`), satisfying
  `2**b >= k` and, when `b >= 1`, `2**(b-1) < k`. `canonical_binary_code(k)`
  returns the first `k` lexicographic binary words of length `b`; it is
  injective and `encoded = [code(class(m(x))) for x]` decodes back to the
  class/kernel partition exactly.
- **Class capacity.** A message of `k` classes is allowed by declared capacity
  `cap` iff `k <= cap`. Because the image lies in a fixed codebook `A_w`, it is
  simultaneously necessary that `k <= |A_w|`; otherwise no injective assignment
  of `k` classes into `A_w` exists. The exact effective limit is
  `min(n, cap, |A_w|)`. When `|A_w| >= k`, the canonical prefix codebook
  `A_w[:k]` is an injective symbol assignment; symbol names are irrelevant once
  cardinality fits.

The exact fixed-codebook counterexample is in section 9.1. All coding
certificates for `n = 2,3,4` have zero failures and zero mismatches (section 10).

## 5. Partition semantics derived from operational realization (R20FND-05)

Given an operational realization, define `R_w = ker(m_w)` for every wire `w`.
Then:

- **(C) capacity and (A) codebook:** `|X/R_w| = |image(m_w)| <= cap_w` and
  `<= |A_w|`, since `m_w` maps into `A_w`.
- **(S) source observation condition:** for a source node `s` with available
  observations `(o_i)`, if `x,x'` agree on every `o_i` (i.e. `(x,x')` lies in
  `meet_i ker(o_i)`, which is top when there are no observations), then the
  observation tuple is equal, so the source table outputs the same value:
  `m_{out(s)}(x)=m_{out(s)}(x')`, hence `meet_i ker(o_i) subseteq R_{out(s)}`.
- **(G) gate condition:** for a gate node `v`, if `x,x'` agree on all incoming
  wire messages, the incoming tuple is equal and the total gate table gives the
  same output message, so `meet_{i in In(v)} R_i subseteq R_{out(v)}`.
- **(T) sink condition:** if `x,x'` agree on all incoming wire messages, the
  decoder table sees the same tuple, so
  `D_t(x) = d_t(tuple) = D_t(x')`, hence
  `meet_{i in In(t)} R_i subseteq ker(D_t)`.

Thus every operational realization induces a single simultaneous partition
assignment satisfying (S), (G), (T), (C) and (A). Local feasibility at each
node separately is not enough; one shared partition/table assignment must
satisfy all nodes simultaneously.

## 6. Full DAG soundness and converse with witness reconstruction (R20FND-06)

**Statement.** For all finite nonempty `X` and finite typed DAGs with validated
declared topological order, an operational realization exists iff a simultaneous
wire partition assignment `(R_w)` satisfies (S), (G), (T), (C) and (A).

**Forward direction** is R20FND-05 (extract `R_w = ker(m_w)`).

**Converse construction.** Suppose `(R_w)` satisfies (S),(G),(T),(C),(A). Write
`k_w = class_count(R_w)`. Because (C)/(A) hold, `k_w <= |A_w|`. Let
`CB_w = A_w[:k_w]` (injective prefix codebook) and define the executable wire
message

```
    m_w(x) := CB_w[ R_w(x) ].
```

Then `ker(m_w) = R_w` and `|image(m_w)| = k_w`, so capacity/codebook constraints
hold. Now process nodes in the declared topological order (the order is only
used for validation/processing; messages are already fixed from the relation
assignment, so table construction is order-insensitive once the DAG is valid):

- At a **source node** `s`, incoming executable maps are the available
  observation maps; output map is `m_{out(s)}`. Condition (S) is exactly the
  local quotient-factorization hypothesis `meet_i ker(o_i) subseteq ker(m_out)`,
  so `constructive_decoder_extension` produces a well-defined total table on
  the declared observation alphabets.
- At a **gate node** `v`, incoming maps are `(m_w)_{w in In(v)}` whose kernels
  are `R_w`; output map is `m_{out(v)}`. Condition (G) is the factorization
  hypothesis, so a well-defined total gate table exists.
- At a **sink node** `t`, incoming maps are `(m_w)_{w in In(t)}`; output map is
  the executable demand map `D_t`. Condition (T) is the factorization
  hypothesis, so a well-defined total decoder table into the declared demand
  alphabet exists.

For every node fill inaccessible product tuples with any symbol of the output
alphabet (deterministically the first symbol by default). Every table is then
total on its full declared product. For every `x in X`, the reachable tuple
entry equals the output map value by construction, so every source, gate and
sink equation holds for all `x`. Hence the reconstructed object is an
operational realization. Extracting kernels from its wire messages recovers
`R_w` exactly, because `CB_w` is injective and class labels are canonical.

**Equivalence, not merely implication.** Combining both directions: operational
realizability and satisfiability of the finite partition constraints
(S),(G),(T),(C),(A) are equivalent. Extension choices at inaccessible tuples
may make different executable realizations, but all of them have the same
semantics on `X`; witness reconstruction is deterministic once relations and
fill symbols are chosen. The bounded witness suite verifies 52 feasible
relation assignments (all six declared soundness cases), with 0 operational
failures, 0 extraction mismatches and 0 relation-check failures (section 10).

## 7. Separation of three problems (R20FND-07)

These are distinct computational questions and must not be conflated.

- **P1 — Verify one simultaneous assignment.** Input: a full operational
  realization (messages and total tables). Decide whether all type/signature,
  capacity and node equations hold. `verify_operational_realization` evaluates
  deterministically over all `x in X` and reports exact check counts and
  violations. No search. In the results: the valid n=3 witness passes with 1
  message check, 1 capacity check, 6 table-entry checks and 6 equation checks;
  tampering one sink table entry fails with 1 error; checking the same witness
  against a capacity-2 declaration fails with 1 capacity error.
- **P2 — Select from locally admissible sets.** For each wire `w` declare a
  local admissible partition set `L_w` (default: effective-capacity/codebook
  partitions, plus source-observation compatibility for source-produced wires;
  optional subsets must be locally admissible). Decide whether there exists a
  simultaneous selection `(R_w in L_w)` satisfying all gate and sink
  constraints. `select_simultaneous` searches the finite product with exact
  pruning and either returns a selection with a verified operational witness or
  an exhaustive infeasibility certificate. **Local nonemptiness does not imply
  global selection:** on the n=3 broadcast at cap 2 the single wire local domain
  has 4 partitions (all nonempty of size <=2) but no selection satisfies both
  sinks, whose kernel meet is the discrete 3-class partition
  (`local_nonempty_not_sufficient = true`). Separating the fanout into two
  charged wires of capacity 2 each is feasible.
- **P3 — Attain local minima / global minimum.** Declare additive integer cost
  `C(R) = sum_w class_count(R_w)` and the independent local lower bound
  `L = sum_w min_{R in L_w} class_count(R)`. Every simultaneous feasible
  selection satisfies `C >= L`, so `L` is a valid lower bound, but it need not
  be attained and coordinatewise local minima of `C` need not be global minima.
  - n=3 broadcast cap 3: `L = 1` (constant message is locally admissible), while
    global feasibility forces `R_w` to refine the discrete meet of the two
    2-class sink kernels, so only the discrete 3-class partition works:
    `C* = 3`, `bound_attained = false`, exact gap 2. At cap 2 the instance is
    globally infeasible even though `L = 1` and each sink alone is feasible
    with 2 classes (`each_sink_alone_feasible_cap2` both true).
  - n=4 three-wire cap-2 trap (one shared observation `id_X`, three wires, one
    sink demanding the discrete 4-class partition): exact solver enumerates 210
    feasible relation assignments; global minimum `C* = 5` (two crossing 2-class
    wires plus one constant wire), local bound `L = 3` (three constants), gap 2.
    Exact coordinatewise search finds 114 feasible assignments with no
    strictly cheaper single-wire change: 18 of cost 5 (global minima) and 96 of
    cost 6 (non-global coordinatewise local minima). The clean witness
    `w0=(0,0,0,1)`, `w1=(0,0,1,0)`, `w2=(0,1,0,0)` (three isolating 2-class
    partitions) has cost 6 and 0 strictly improving single-wire feasible
    changes; changing any wire to the 1-class constant leaves the other pair
    with a 3-class meet that does not refine the discrete demand. Hence a
    coordinatewise local minimum can be strictly worse than the global minimum
    (6 versus 5).

## 8. Exact bounded solver, selector and certificates (R20FND-08)

Declared caps: `|X| <= 4`, wires `<= 6`, per-node table domain entries `<= 4096`
(`manifest.json` parameters). The solver (`core.solve_network` /
`core.attain_global_minimum`) and selector (`core.select_simultaneous`) work on
canonical RGS partitions of `X`.

**Algorithm (exact).** Validate/compile the typed DAG and declared topological
order; compute wire order from producer positions; build finite wire-local
domains; backtrack in wire order assigning a partition to each wire; when a
wire is produced by a gate check `meet(inputs) refines output`; when the last
input of a sink is assigned check `meet(inputs) refines demand kernel`; count
every complete feasible leaf exactly; for P3 compare the deterministic key
`(total_message_classes, total_bit_ceiling, max_wire_classes, relation_tuple)`.
For the best assignment build the operational witness (section 6), verify it by
exhaustive evaluation over all `x in X`, and confirm the relations extracted
from the messages equal the source assignment. If no leaf is feasible, return an
exhaustive finite-domain certificate recording the exact wire order, domain
sizes, product upper bound, search nodes and pruned branches with
`exhausted=true`.

**Independent cross-check.** `core.brute_force_relations` enumerates the raw
product of local domains with no pruning and calls the relation verifier on
every combination. All 11 declared solver cases agree with brute force on
feasible count and minimum class cost (0 mismatches), all feasible witnesses
verify (0 failures), and all infeasible cases have exhaustive certificates
(0 failures). Exact representative outcomes:

| case | feasible | feasible_count | min classes |
|---|---|---|---|
| direct n=3 cap2 | false | 0 | — |
| direct n=3 cap3 | true | 1 | 3 |
| direct n=3 cap3, demand K1 (2 classes) | true | 2 | 2 |
| broadcast n=3 cap2 | false | 0 | — |
| broadcast n=3 cap3 | true | 1 | 3 |
| two_source n=3 caps (2,2) | true | 6 | 4 |
| two_source n=4 caps (2,2) | true | 6 | 4 |
| three_wire n=4 cap2 trap | true | 210 | 5 |
| restricted gate fixed crossing wires | true | 1 | 8 |
| inaccessible fixed crossing wires | true | 1 | 6 |
| fixed codebook cap3/alphabet2 | false | 0 | — |

**Bounded behavior enumeration.** All normalized behaviors (partitions of `X`)
for direct single-wire networks and all ordered pairs of behaviors for broadcast
single-wire networks were solved for `n=3,4` and every cap `1..n`: 1050 exact
solver calls, 0 mismatches against independent formulas, 0 min-cost mismatches.
Exact feasible/total counts:

| family | n | cap 1 | cap 2 | cap 3 | cap 4 |
|---|---|---|---|---|---|
| direct | 3 | 1/5 | 4/5 | 5/5 | — |
| direct | 4 | 1/15 | 8/15 | 14/15 | 15/15 |
| broadcast pairs | 3 | 1/25 | 10/25 | 25/25 | — |
| broadcast pairs | 4 | 1/225 | 22/225 | 112/225 | 225/225 |

Independent predictors: direct feasible iff
`class_count(demand kernel) <= min(cap,n)` with min classes equal to that class
count; broadcast feasible iff
`class_count(meet(K1,K2)) <= min(cap,n)` with min classes equal to the meet
class count.

## 9. Counterexamples for hidden assumptions (R20FND-09..12)

All four are exact finite certificates in `data/results.json.counterexamples`.

### 9.1 Fixed codebooks (R20FND-09)

Take `X={0,1,2}`, one source observation `id_X`, one wire with **declared
capacity 3** but **fixed codebook alphabet `{0,1}`** (size 2), and a sink
demand with 3 classes (`[0,1,2]`). The capacity-only relation assignment
`R_w = discrete = (0,1,2)` (3 classes) passes the capacity-only kernel check
(`check_codebook=False`: source id_X kernel refines R, sink R refines demand,
`3 <= capacity 3`), but it fails the typed codebook check and the solver
declares the network infeasible. Reason: no total map `X -> {0,1}` can have 3
distinct image values, regardless of declared capacity;
`codebook_fits(3,2) = false`, `codebook_fits(3,3) = true`, and the compiled
effective capacity is `min(3,3,2)=2`. Hidden assumption refuted: relation-level
capacity plus kernel inclusion is not sufficient when the codebook is fixed;
codebook cardinality must be checked.

### 9.2 Restricted gates (R20FND-10)

Take `X={0,1,2,3}`, incoming kernels `R1=(0,0,1,1)` ({0,1}|{2,3}) and
`R2=(0,1,0,1)` ({0,2}|{1,3}), and output kernel `D=(0,1,2,3)` (discrete). Their
meet is `D`, so the unrestricted local condition holds and a joint total table
exists (`local_table_exists=True`). But no arity-at-most-1 restricted gate can
compute the output: `R1` alone groups 0 with 1 (which `D` separates), `R2` alone
groups 0 with 2, so neither input kernel refines `D`;
`unary_restricted_gate_exists=False`. The restricted network with fixed source
wires `w0=R1, w1=R2`, gate `w2 = D` and demand `D` is feasible unrestricted
(min total classes 8, verified witness) but fails
`unary_restricted_relation_report` at the internal gate. Hidden assumption
refuted: kernel meet sufficiency is specific to unrestricted deterministic
joint tables. The exact biconditional for the unary restricted class (exists
unary table iff some single input kernel refines output; empty inputs require
constant output) was also verified exhaustively for `n=2,3,4` with 0
mismatches (section 10).

### 9.3 Inaccessible tuples (R20FND-11)

Take `X={0,1,2}`, incoming executable maps `m1=[0,1,0]`, `m2=[0,0,1]` with
alphabets `{0,1}`, and output map `m=[0,1,1]` with alphabet `{0,1}`. The kernel
condition holds; the 2x2 product has 4 tuples, of which
`{(0,0),(1,0),(0,1)}` are reachable and `(1,1)` is inaccessible
(`inaccessible_count = 1`). There are exactly `2**1 = 2` total extensions,
differing only at `(1,1)`: fill 0 gives value 0 there, fill 1 gives value 1.
Both are well-defined and satisfy `m(x)=g((m1(x),m2(x)))` for every `x in
{0,1,2}`. The network-level instance (`w0=(0,1,0)`, `w1=(0,0,1)`,
`w2=(0,1,1)` at gate `g0`) gives two operational witnesses differing only in
the gate table entry `(1,1)`; both verify over all `x`, messages and all other
tables are identical, and the gate extension report records
`extension_count=2`. Hidden assumption refuted: total table values on
inaccessible tuples are unconstrained and non-unique; checking only reachable
equations is exact.

### 9.4 Capacities (R20FND-12)

Take `X={0,1,2}`, one source observation `id_X`, one shared broadcast wire of
capacity 2, and two sinks demanding `K1=(0,1,1)` and `K2=(0,0,1)` (both 2-class,
demand alphabets `{0,1}`). Their kernel meet is `(0,1,2)` (3 classes), so a
shared message must carry 3 classes; the shared broadcast at cap 2 is
infeasible (exhaustive certificate, 0 feasible assignments), while the single
wire local domain has 4 partitions (nonempty) and each sink alone is feasible
with cap 2 (minimum 2 classes each). The two sinks' demands are individually
2-class; the obstruction is the shared wire and capacity coupling. With cap 3
the broadcast is feasible with min classes 3, feasible count 1, local bound 1
and exact gap 2. Separating the fanout into two charged wires of capacity 2
each is feasible at minimum total classes 4, while the shared cap-3 broadcast
pays 3 classes once (free fanout is charged once). The feasible set under cap 2
is not closed under meet: the two 2-class partitions `(0,1,1)` and `(0,0,1)` are
each feasible but their meet `(0,1,2)` has 3 classes and violates cap 2.

## 10. Bounded exhaustive certificates (summary)

Local quotient-factorization and restricted-gate biconditional, exhaustive on all
partitions of `X` (Bell numbers 2, 5, 15; total 7955 exact checks, 0 mismatches):

| n | single-input (true) | two-input (true) | empty-input compatible | three-input (true) | restricted two-input (true) | restricted empty |
|---|---|---|---|---|---|---|
| 2 | 3/4 | 7/8 | 1/2 | 15/16 | 7/8 | 1/2 |
| 3 | 12/25 | 94/125 | 1/5 | 558/625 | 82/125 | 1/5 |
| 4 | 60/225 | 2188/3375 | 1/15 | — | 1402/3375 | 1/15 |

Capacity coding, exhaustive on all partitions for `n=2,3,4` (22 partitions):
all coding certificates pass (code count, equal length = bit ceiling, injective,
minimal length, roundtrip), codebook criterion mismatches 0, capacity criterion
mismatches 0. Exact bit ceilings: `k=1→0, 2→1, 3→2, 4→2, 5→3, 6→3, 7→3, 8→3`.
Class-count histograms: n=2 `{1:1, 2:1}`; n=3 `{1:1, 2:3, 3:1}`;
n=4 `{1:1, 2:7, 3:6, 4:1}`.

Full-DAG witness reconstruction suite: 52 feasible relation assignments across
six declared cases (direct n=3, broadcast n=3, two-source n=3, three-wire n=3,
restricted-gate fixed n=4, inaccessible fixed n=3); all 52 operational witnesses
verify over all `x in X`; 0 extraction mismatches; 0 induced-relation failures.

Solver verification suite: 11 declared cases; 0 expected mismatches, 0 brute
force count/min mismatches, 0 witness failures, 0 infeasibility-certificate
failures. Solver caps: `|X|<=4`, wires `<=6`, table entries `<=4096`.

## 11. Honest scope, non-claims and open questions (R20FND-13)

- All finite exhaustive checks, solver decisions and enumerations are certified
  only for the declared caps (`|X|<=4`, wires `<=6`, table entries `<=4096`).
  No finite check is promoted to an asymptotic or all-`n` theorem.
- R20FND-02 (local factorization), R20FND-03 (constructive extension), R20FND-04
  (capacity coding), R20FND-05 (induced partition semantics) and R20FND-06
  (full-DAG equivalence and witness reconstruction) are analytic for all finite
  nonempty `X` and all finite typed DAGs with validated declared topological
  order, unrestricted total deterministic tables and the declared codebook and
  capacity rules.
- No claim is made that local factorization suffices for restricted gate
  classes (arity bounds, linear/monotone gates, bounded fan-in); only the
  unary counterexample and its exact biconditional are supplied.
- No claim replaces fixed codebook cardinality by declared capacity alone.
- No claim asserts uniqueness of total tables when inaccessible tuples exist.
- Not covered: independent-variable distributed observations (product domains
  rather than one global `X`), geometric locality/range, variable or shared
  codebook constraints, boundary-charged codebooks, asymptotic/parameterized
  lower bounds for the organization gap, or complexity/P-vs-NP claims.
- Open items recorded in `foundational_ledger.open_questions` O1–O6: general
  capacity-constrained analytic characterization; general restricted gate
  classes; independent distributed observations and geometry; codebook/cost
  variants; asymptotic gap/trap families; independent adversarial audit.
- Relationship to Round 19: no sibling/root import or edit; this lane is a
  self-contained operational re-derivation with explicitly separated P1/P2/P3
  and hidden-assumption counterexamples. Overlapping model conventions are
  acknowledged, and no priority or external novelty claim is made.
