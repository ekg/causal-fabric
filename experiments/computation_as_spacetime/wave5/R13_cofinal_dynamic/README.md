# R13 — Infinite / cofinal dynamic obstruction and repair

Wave-5 exact/symbolic laboratory extending Wave-4 T5's finite history-presheaf
predicates (`Live_T`, `Dead_C`, `Sterile_T`, Max-based branching, non-gluing,
amputated repair) to infinite event sets `E`, with finite-witness criteria
under closed/finitary compactness and explicit cofinal escapes.

## Files

- `r13_cofinal_dynamic.py` — self-contained stdlib producer; writes
  `results.json`.
- `results.json` — complete exact output (finite models, symbolic infinite
  claims, exact finite windows, 13 independent checks, sources, risks).
- `tests/test_r13_cofinal_dynamic.py` — independent stdlib `unittest` checks
  that read `results.json` and recompute finite models/windows without
  importing the producer.
- `notes/computation_as_spacetime/wave5/R13_cofinal_dynamic_obstructions.md`
  — research note (definitions, theorems, separation tables, compactness
  boundary, risks).

## Run

```bash
cd experiments/computation_as_spacetime/wave5/R13_cofinal_dynamic
python3 r13_cofinal_dynamic.py
python3 -m unittest discover -s tests -v
```

## Main content

Definitions remain T5's, with `s ⊆ E` arbitrary and `E` possibly infinite:
`Live_T(s) ⇔ ∃k∈T, s⊆k`; `Dead_C(h) ⇔ h` inclusion-maximal in `C`;
`Sterile_T(h) ⇔ h∈C ∧ ¬Live_T(h)`; `B_C(h)` counts maximal configurations
above `h`; ungluable = compatible local traces whose union is not in `C`;
repair = continuation in the amputated fabric `C_{-D} = {c∈C : c∩D=∅}`.

### Exact finite models (recomputed)

- T5 A: branching without deadlock (`T=C_A`) and branching with a sterile
  dead branch (`T={ac}`; dead `bd`, sterile `b`,`bd`).
- T5 B: non-gluing with unique maximal `M`, no branching and no deadlock;
  four local sections overlap-compatible, zero amalgamations, union `abc∉C`.
- Parity `E_3`: 23 literal configurations, 4 maximal even assignments, all
  partial configurations live, `J_1=J_2=8`, `L_1=L_2=4`, `J_3=4`, `ord=3`;
  the 2-block cover has an ungluable compatible family (`(0,0,1)`).
- T5 D: repair failure after `D={x}`; survivor `{y}` is live in original `T`
  but maximal/sterile in amputated `C_{-D}`; zero repairs.
- Finite non-hereditary `C={∅,{a},{a,b,c}}`: `{a}` has no single-event
  extension in `C`, yet extends to `{a,b,c}`.
- Finite at-most-one family: 3 maximal singletons; branching at `∅`;
  singleton cover ungluable.

### Infinite/cofinal models (symbolic + exact windows N=3,5,7)

| model | C / T | global status | finite witness? |
|---|---|---|---|
| `P_fin_N` | finite subsets; `T=C`; not closed | no maximal configs; `B_C(∅)=false`; all configs live; singleton cover ungluable; `N` sterile | **no** for non-gluing or sterility: every finite subfamily glues and every finite `F⊆N` is live |
| `P_fin_plus_top` | `P_fin(N)∪{N}`; `T=C`; not closed | unique maximal terminal `N`; no deadlock; singleton cover glues | **no** for repair: h=`N`, finite partial damage `D={0}`, survivor `N\{0}`; no repair, but every finite `F⊆s` repaired by `k=F`; total damage `D=N` repairs to `∅` |
| `AtMostOne` | `{∅}∪{{n}}`; closed finitary | countably many maximal singletons; branching; dead singletons | **no** finite constraint-subset witness: for any finite pair-clause set, fresh `m` gives `{0,m}` extending `{0}` |
| `NonHereditaryPairs` | `{∅,{a}}∪{{a,b_n,c_n}}`; closed finitary, non-hereditary | Max = countably many triples; branching at `∅` and `{a}`; `{a}` not dead | single-event test falsely suggests deadlock; no single-event extension exists |
| `ClosedRepairFiniteWitness` | `C=2^N`, `T={2⇒1}`; closed finitary | h=`N`, `D={1}`, survivor `N\{1}`; no repair | **yes**: `F={2}` is unrepairable (any repair with 2 needs 1, forbidden by D) |

Finite windows are recorded as exact finite objects, **not** proofs of
infinite claims. Three windows mask the global obstruction and are flagged as
`boundary_artifact`: `P_fin_N` has a full-window maximal/live configuration;
`P_fin_plus_top` has a window survivor that repairs itself; `AtMostOne` has
finitely many window maxima. In each case the global claim is symbolic and the
window artifacts are reported explicitly.

### Finite-witness theorems (closed/finitary class)

1. **FW-CONT.** For closed `T` in `2^E`, `Live_T(s)` iff every finite
   `F⊆s` is live. Sterility obstruction is finitely witnessed.
2. **FW-REPAIR.** For closed `C,T`, `C_{-D}` is closed for arbitrary damage
   `D`; repair obeys the same criterion: no repair iff some finite `F⊆s` has
   no `k∈T` disjoint from `D` containing `F`. This holds for infinite
   survivors and infinite `D`.
3. **FW-GLUE.** For closed `C`, any ungluable compatible family over any
   cover has a finite-coordinate witness supported on a finite subfamily.
4. **BOUND-MAX.** Maximal extensions exist for closed finitary `C` (T4
   Thm 2), but maximality and maximal branching are not finite-certified
   (AtMostOne); in non-closed `P_fin(N)` no maximal extension exists at all,
   so T5's Max-based branching is false despite incompatible finite
   extensions and unbounded chains.
5. **BOUND-SINGLE.** The non-hereditary single-event warning persists in an
   infinite closed finitary family.

## Compactness assumptions and scope

`closed` in `2^E` is equivalent to definability by finitary Boolean
constraints. For arbitrary `E`, compactness uses Tychonoff/BPI (Cowen 1998
Thm 3.1 p. 99, Thm 3.5 p. 101); countable examples are ZF-safe. Non-compact
local-state escapes (T4 `N`-decrement, open constraints) and non-closed
cofinal escapes are outside the finite-witness theorems; the latter are
realized here by `P_fin_N` and `P_fin_plus_top`. No physical, quantum-gravity,
dimensional or agency claim; no novelty claim for compactness, CSP
compactness, or event-structure facts. All 13 producer-side independent
checks pass; all 12 independent unittest methods pass.
