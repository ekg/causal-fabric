# Round 15 — Endogenous homeostatic regulation and the first thermostat in cellular spacetime

Active goal `mxz7xg16-lt6i14`. Round 15 asks whether a classical
cellular-automaton universe can implement **endogenous homeostatic regulation**
— a localized organization whose own microscopic dynamics condition resource
uptake on internal state, autonomously restore damaged structure, resist
overgrowth under excess resources, and persist under sustained environmental
fluctuations — and what minimal structural conditions (Ashby-style requisite
variety/feedback) are necessary and sufficient. It starts from the Round-14
Rule-54 resource-recruiting oscillator family (`A_2..A_12` with `M`/`P`
resources on the declared general temporal-cycle background).

## Core distinctions (keep strictly separate)

1. **Externally imposed regulation / forcing** — a disturbance, resource supply,
   readout or actuator schedule is controlled by an outside agent/script, a
   fixed clock, or an externally chosen background; the organization itself does
   not sense/act/regulate.
2. **Persistence-only dynamics** — a periodic/steady localized structure that
   persists without disturbance but does not conditionally recruit resources,
   repair damage, or resist overgrowth.
3. **Endogenous homeostatic regulation** — the microscopic CA dynamics (with no
   external moment-to-moment controller, hidden global program, or lattice
   stepping outside the rule) implements a closed sensor/actuator/feedback loop:
   an internal state/readout determines resource uptake/refusal or structural
   response; damage triggers restoration of the declared target class;
   excess resources are refused/decayed/saturated so the organization stays in
   its set-point class; and disturbances/environmental fluctuations leave the
   organization in (or returning to) the declared target class.
4. **Minimal structural conditions / requisite variety** — finite-state
   regulator/feedback conditions (internal state variety vs disturbance variety,
   sensor/actuator channels, feedback polarity/memory, conservation or
   monotonicity obstructions) that are necessary/sufficient within declared
   classes; counterexamples separating the above three notions.

No biological-agency, actual-life, physical thermostat/hardware, physical
constant, completed-theory-of-regulation, or absolute "first thermostat in the
universe" claim is permitted. Results are bounded finite certificates; an
endogenous thermostat is claimed only relative to declared CA classes/caps.

## Round-14 baseline to use as read-only data (record SHA-256)

`experiments/round14_competitive_hunt/`:
- Rule 54 on ring `N=80`, general temporal-cycle background
  `B_0=1000 -> B_1=1101 -> B_2=0010 -> B_3=0111` (spatial p=4, temporal L=4;
  explicitly **not** pure-shift: `F_54(1000)=1101` is not a rotation of 1000, so
  raw/signed `s = null`), `B_t[i]=B_{t mod 4}[i mod 4]`; phase `(b,k)` = shift
  `k` of `B_b` at t=0.
- Defect `D_t = X_t XOR B_t`; components = maximal cyclic contiguous runs of
  `D_t`; gauge = spatial translation + temporal origin/cycle phase; reflection
  NOT quotiented (M/P are orientation-distinct).
- Organization class `A_n` (`n>=2`): localized stationary period-4 oscillator
  with exactly `n` defect components, no long-gap splitting, exact cyclic
  recurrence; even orders from aligned domain seed `label (0,2)` length `2n`,
  odd orders by one safe M uptake; catalog `A_2..A_12` on N=80 (14 named classes
  incl. `M`, `P`, `BG`).
- Free resources: one-component two-cell defects moving at velocity -1 (`M`) or
  +1 (`P`); at absolute time t and anchor `m in Z_{N/4}`:
  `M_t(m)=((1-t+4m) mod N, (2-t+4m) mod N)`,
  `P_t(m)=((2+t+4m) mod N, (3+t+4m) mod N)`.
  Anchor `m` is **safe** iff both resource cells have cyclic distance >= 8 from
  every defect cell of the current row.
- Round-14 results: `A_4` period 4 (component counts `[4,4,4,4]`, defect counts
  `[4,5,4,5]`, cycle-row SHA `ae0636d7...`, key SHA `c9f37e71...`); resource
  growth `A_n + safe M/P -> A_{n+1}` for n=2..11 255/255; component damage at
  A4 phase 0 -> A3 then safe M/P restores A4 118/118 safe trials; repeated
  maintenance 4/4 rounds for all-M and alternating M,P,M,P; bounded obstructions
  (phase-dependent failures; A2/middle A3 -> BG; length-4 region damage 0/80;
  reproduction 480/40 channels 0 viable offspring, 31 OTHER cycles periods
  32/80). These are the starting point; Round 15 must go beyond them by
  testing **internal-state-conditioned uptake, overgrowth resistance under
  excess resources, autonomous damage restoration, sustained environmental
  fluctuations, mechanisms, and minimal conditions**.

## Other prior artifacts to use as read-only evidence

- Round 14 `experiments/round14_*` (formalism, discovery, panel, perturbation,
  reproduction, sustained-org, cybernetic, competitive_org, competitive_hunt,
  adv, spec_adv); `report_round14.md`, `GOAL_SPEC.md` G9.
- Round 12/13/11 artifacts and `sources/round14_*` source-ledger conventions.

## Mandatory conventions (all lanes)

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Ring/line:** cell `i` bit `i`, cell `0` leftmost; ring neighbours
  `i-1,i+1 mod N`; open blocks zero-padded/declared boundary.
- **Background:** pure-shift `F_R(w)=shift_s(w)`, `L=p/gcd(p,s)` unless a
  general temporal-cycle background is declared (as above for Rule 54);
  report raw/signed `s` separately (`null` for general cycles).
- **Defect/window/velocity/readout/gauge:** declared identically in every lane;
  species/organization/control IDs are lane-local canonical payload hashes with
  cross-lane joins by exact parameters/witnesses.
- **Exactness:** exact Boolean/integer/rational/GF/finite-set arithmetic and
  SHA-256 over deterministic ASCII; deterministic seeds/schedules; floating
  point only as labelled supporting evidence; explicit finite caps; bounded scans
  never prove asymptotic/unbounded claims.
- **Labels:** `proved`, `independently reproduced`, `numerically supported`,
  `conjectural`, `refuted`; preserve negative/obstruction results; no biological
  agency/actual-life/physical-thermostat overclaim.
- **Causal intervention semantics:** distinguish `do()` on internal components,
  external resource injection, readout/window change, and declared background/
  gauge change; report every hypothesis.

## Required lane deliverables

- deterministic stdlib core implementation + `run_all.py` writing
  `data/results.json` (`python3 -m experiments.round15_<lane>.run_all` works from
  repo root)
- `manifest.json` with `results_file` `"data/results.json"`, `results_sha256`,
  `results_bytes`, repo-relative `source_sha256` map (core/run_all/notes/claims/
  test/init), `command`, `test_command`, `lane`, caps/parameters
- `notes.md`: definitions, algorithms/theorems, proofs or explicit bounded
  scope, exact evidence, limitations, next step
- `claims.tsv` exact 9-column tab-separated header:
  `id	claim	status	evidence	source	assumptions	strongest_objection	owner	round`
  (`owner=round15-<lane>`, `round=15`, unprefixed ids)
- `tests/test_round15_<lane>.py` passing; manifest hashes match committed files;
  deterministic re-run identical

## Stage plan

- **Stage A (5 concurrent + source audit + competitive thermostat):**
  A1 homeostasis-formalism, A2 rule54-thermostat-discovery, A3 panel-homeostasis,
  A4 minimal-conditions, A5 bench-homeostasis, source-audit (read-only),
  competitive-thermostat (independent competitive search).
- **Stage B (5 concurrent, after Stage-A merge):** B1 regulatory-mechanisms,
  B2 sustained-homeostasis, B3 cybernetic-requisite, B4 lean-homeostasis,
  maybe B5 competitive-mechanism/probe if needed.
- **Stage C (2 adversarial, after Stage-B merge):** C1 homeostasis-adv,
  C2 spec-adv.
- Parent: integration, claims/manifests/reproduce waves, report_round15.md,
  G10/docs, clean pushed checkpoint.
