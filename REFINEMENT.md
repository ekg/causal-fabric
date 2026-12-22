# Refinement obligations (living)

Following `~/cadence-lean/REFINEMENT.md`: every abstract claim must name the concrete model it refines, or be marked conditional.

| Id | Concrete → abstract | Obligation | Status |
|---|---|---|---|
| R1 | clock-free interactive transducer semantics → timed/free-clock layered model | explicit clock phase/port recovery and cost mapping | Round-7 lanes 1/2/3 (Lean core proved for uniform schedule) |
| R2 | exact SLP/CA code → compressed-prediction theorem | algorithm matches brute-force evolution on all tested rows; exact g/N/T encoding | Round-7/7B lanes 4/5/6/9 |
| R3 | rule classification → nonlinear/affine structural theorem | each class membership has a proof/certificate, not a heuristic score | Round-7/7B lanes 4/6 |
| R4 | hardness reduction → explicit CA prediction model | fixed vs input rule, unary vs binary T, SLP input, uniformity | Round-7/7B lanes 7/9 |
| R5 | operational/economics accounting → realization cost claims | interface/clock/encoder/program/runtime bits charged separately | Round 5/6 plus Round-7 clock-cost lane |
| R6 | claim ledger → report/prose | every central sentence has a claim id and status; no prose above evidence | coordinator synthesis |
| R7 | Round-8 target-A certificate → Round-7 compressed-CA model | parity-CNF/circuit → subset-sum SLP → Rule 60/90/102 mask query; fixed rule, binary T, interior cone; conditional P≠⊕P | selected certificate `R8-A-RULE60-90-102-OPHARD` complete; A5 (`ea868e4`) + X1 (`000cf3c`) replay |
| R8 | independent adversarial audit → repaired frontier theorem | A5 empty-clause/empty-formula and no-gate edge repairs; A3/A1 core + tests + claims `AB-19`/`A1-C10`; source S1 `partially_novel` | complete; Rule 150/105 and unconditional bound remain open |
| R9 | Round-8 Lean core → Track-C scope | `Round8.lean` proves 62 theorem declarations for finite-context partial-observation/feedback core; explicit waiver on target-A certificate (no Lean additive reduction) | 29-job Lake build passes; no `sorryAx` |

A claim without a completed refinement arrow is conditional or open, not proved.

| R10 | Round-9 abstract CRG / boundary-transducer statements → concrete finite-horizon GF(2) affine block model | exact rank formula `r(w,T)=min(w,(a+c)T+2)`, `2^r` quotient, named hypotheses, cost tuple separation, dyadic schedules, strict-compression criterion; complete proof + 1440/480 exact checks + independent replication (`round9_renorm_adv`, `round9_renorm_spec_adv`) | Round 9 additive/horizon/compose/model/selfsimilar lanes + ADV/SADV complete; source novelty `partially_novel`; strong operational H5 universality open |
| R11 | Round-9 computational-object / natural-boundary / frame statements → concrete ECA simulation + moving-window transducer | exact moving-region certificates (Rule 184, Rule 54, Rule 110), sensor/actuator/memory/environment extraction, alternative boundary/speed/frame comparison, intervention semantics, identifiability negative controls; independent replication (`round9_object_adv`, `round9_object_intervention`) | Round 9 object/geometry/natural-boundary/frame lanes complete within declared bounded caps; no asymptotic taxonomy or agency claim |
| R12 | Round-10 abstract QCA/SR/QM claims → concrete finite-dimensional unitary QCA symbol model | QCA declaration (local dimension/lattice/locality/field/symbol), scaling schedule (`a,tau→0`, `c=a/tau`), exact remainder bounds (`C6=761580037/8847360`), obstacle theorems (Laurent periodicity, integral Lorentz obstruction), explicit QCA constructions (Dirac/Weyl/3+1D Dirac); 178 Round-10 tests, independent replications `sr-adv`/`qm-adv`/`spec-adv` | Round-10 wave-1/2 lanes + Lean `Round10` (35 theorems) complete; novelty `partially novel`; exact nonlinear/deformed Lorentz symmetry and many-body finite-time remainder open |
| R13 | Round-10 Hilbert/Born/Clifford/area-law claims → exact finite rational/cyclotomic matrix semantics | `A1`–`A6` axioms vs `D1`–`D8` derived separation, dim-2 non-uniqueness witnesses, GF(2) symplectic Clifford map, additive-CA rank/Frobenius bridge, cut-dimension area law and operator-entanglement bounds, exact finite witnesses (`HB01`–`HB16`, `S01`–`S12`, `EG-01`–`EG-09`) | Round-10 quantum-structure lanes complete; Born derivation, real-vs-complex network separation, interacting QCA open |
