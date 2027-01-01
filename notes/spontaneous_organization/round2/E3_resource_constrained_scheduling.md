# E3 — Resource-constrained endogenous scheduling and causal classes

*Round 2 Program E, E3. Mandatory inputs read; calibration only (supplied
path6/cycle6); no physical lift; no audit loop.*

**Question.** Which organization comes from resource-limited endogenous
scheduling? Finite one-site-write worlds are compared under uniform enabled
events (UE), enabled sites (US), legal histories (UH), and operational causal
classes (UC). Causal classes use state-indexed diamonds (both orders defined,
equal endpoint), correcting Round-1 vacuity. Resource models: local per-site
activation budgets; shared additive event budget; serialised single-active-site
priority scheduling.

**Exact path6/cycle6 results.** Disruption-free L5/L6: path goal words 10/80,
35/160; cycle 26/256, 212/624. Path L5 all four goal probabilities are 1/8 yet
TV(UE,UH)=7/20, TV(UE,UC)=7/16. Cycle L6: UE=US=11/32, UH=53/156, UC=19/56
(operational 56 classes; footprint 184). Full actions: UE≠US; at L6 ever-hit
status mixes within 16 path and 37 cycle operational classes.

**Boundaries.** Local budget 1 is vacuous disruption-free but raises full-action
goal probability (path L6 UE 19/7560 vs 639417/1254400000); terminal histories
all have length 6. Equal total budget 5 is fatal at path sites 1–4 and cycle
site 1, viable elsewhere. An additive global budget preserves operational
classes exactly; a non-additive update splits a two-site class; priority
serialisation makes classes singleton and traps full-action runs on disrupt_0.

**Theorem/counterexample.** Additive resource accounting commutes with the
causal quotient; state-dependent updates can split it; serialisation collapses
it. Counterexamples: class counts depend on the independence relation; scalar
goal probability does not identify the law.

**Open.** Renewable organisation-maintained budgets; infinite histories; local
implementation of trace-uniform laws. Code:
round2/e_scheduler_information/.
