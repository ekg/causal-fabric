# Round 14 — Automatic discovery of self-maintaining organizations in cellular spacetime

Active goal `mxz4e06s-h5puhk`. Round 14 asks: can a classical cellular-automaton
universe be automatically searched for **self-maintaining organizations** —
localized or extended collections of interacting persistent structures that
maintain their own conditions of existence — and can the distinction between
three closure notions be made exact?

## Three closure notions to keep strictly separate

1. **Algebraic closure** (species/reaction vocabulary):
   the reaction/species language `P_{n+1} = P_n ∪ Products(P_n,P_n)` (or declared
   grammar/interface reaction closure) reaches a fixed point or cap, independent
   of whether a product can be spatially realized. This is Round-12/13's
   algebraic/chemistry closure.
2. **Dynamical closure** (spacetime realizability):
   a reaction/trajectory is realized by an actual finite CA spacetime
   configuration (initial row + rule + boundary), verified directly on the
   lattice and, where long-horizon, by an exact recurrence/induction certificate.
3. **Organizational closure / self-maintenance** (cybernetic):
   an organization `O` is a declared collection of persistent structures/reactions
   whose realized trajectory maintains the conditions required for its own
   continuation: it persists and/or regenerates its own components and the
   environmental/interface conditions needed for the reaction set under declared
   perturbations and resource exchanges. Operational tests include:
   - **perturbation/recovery** (single-cell/region damage, autonomous
     restoration vs decay, repair),
   - **resource recruitment** (uptake of exogenous particles/domains/energy-like
     tokens from a declared environment),
   - **reproduction with heritable variation** (bounded copying or
     self-construction producing viable offspring with heritable variation,
     separated from mere duplication/autocatalysis),
   - **gauge/representation separation** (what is intrinsic to `O` vs relative to
     declared background, caps, readout, observation window, decomposition).

No biological-agency, actual-life, physical-constant or completed-theory claim
is permitted. "Organization", "organism", "repair", "recruitment", "reproduction"
are always operational terms under declared finite definitions and caps.

## Mandatory conventions (all lanes)

- **ECA rule:** `f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`.
- **Ring/line:** cell `i` is bit `i`, cell 0 leftmost; ring neighbours
  `i-1,i+1 mod N`; open blocks zero-padded / declared boundary; line with vacuum
  phase boundary padding declared.
- **Background/ether:** periodic word `w` minimal spatial period `p` with
  `F_R(w) = shift_s(w)`, `shift_s(w)[i] = w[(i-s) mod p]`; temporal period
  `L = p/gcd(p,s)`; phase `phi in Z_p`, `X_t[i] = w[(i - s t - phi) mod p]`;
  report raw `s in 0..p-1` and signed representative separately.
- **Defect/window/velocity:** `D_t = X_t XOR B_t`; moving window `(w,v,a)`;
  lab velocity `d/q`, ether-frame residues/raw values reported separately.
- **Exactness:** exact Boolean/integer/rational/GF arithmetic where claimed;
  deterministic seeds; floating point only as labelled supporting evidence with
  tolerance; every search has explicit finite caps; bounded scans never prove
  unbounded/asymptotic claims.
- **Labels:** `proved`, `independently reproduced`, `numerically supported`,
  `conjectural`, `refuted`; preserve negative/obstruction results; no overclaiming.

## Required lane deliverables

- deterministic stdlib core implementation + `run_all.py` writing
  `data/results.json` (`python3 -m experiments.round14_<lane>.run_all` works from
  repo root)
- `manifest.json` with `results_file` `"data/results.json"`, `results_sha256`,
  repo-relative `source_sha256` map (core/run_all/notes/claims/test),
  `command`, `lane`, `test_command`
- `notes.md`: definitions, algorithms/theorems, proofs or explicit bounded scope,
  exact evidence, limitations, next step
- `claims.tsv` with exact 9-column tab-separated header:
  `id	claim	status	evidence	source	assumptions	strongest_objection	owner	round`
  (owner `round14-<lane>`, round `12`? NO: round `14`, unprefixed ids)
- `tests/test_round14_<lane>.py` passing; manifest hashes match committed files
- exact deterministic reproduction: same results/SHA-256 on re-run

## Prior data to use as read-only evidence (parse JSON as data; record SHA-256)

- Round 11 `experiments/round11_*` (Rule-110 catalogue, 544-entry collision
  table, conserved charges, simulator, long horizon, intrinsic boundaries).
- Round 12 `experiments/round12_*` (closure model/canonical IDs, Rule-110
  closure iterations, panel classification, sustained obstructions, conservation
  bridge, cybernetic criteria, benchmark, hierarchy, `round12_cycle` periodic
  collision schedule).
- Round 13 `experiments/round13_*` (reference-free domains/morphisms, closure
  chemistry reaction network 1,757 experiments / 21-species autocatalytic core,
  closure theory, topo charges, intrinsic ID, domain-aware simulator, cybernetics
  three-level programme, unified).
- `sources/round12_*`, `sources/round13_*` prior-source ledgers.

## Stage plan

- **Stage A (4 concurrent + source audit):** A1 org-formalism, A2 org-discovery,
  A3 panel-org, A4 bench; source-audit read-only.
- **Stage B (5 concurrent, after Stage-A merge):** B1 perturbation-repair-recruitment,
  B2 reproduction-heredity, B3 sustained-organization, B4 cybernetic-criteria,
  B5 lean-org.
- **Stage C (2 adversarial, after Stage-B merge):** C1 org-adv, C2 spec-adv.
- Parent: integration, claims/manifests/reproduce waves, report_round14.md, G9
  docs, clean pushed checkpoint.
