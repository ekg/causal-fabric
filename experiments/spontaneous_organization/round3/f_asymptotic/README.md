# Round 3 F6 — Infinite/growing persistence, active connectivity and repair

Exact arithmetic study for Round 3 Program F, lane F6.  Artifacts for the
note `notes/spontaneous_organization/round3/F6_infinite_growing_persistence.md`.
Scope: explicit definitions separating finite recurrence, positive recurrence,
almost-sure survival and persistence in limit; exact counterexamples; an exact
self-generated-neighbourhood interval colony with active links and
repair-closed interior; finite-capacity growing family with exact limit
noncommutation.  No global clock: the event-indexed jump chain is primary and
continuous-time expectations are the declared holding-time measure.

## Files

- `f6_core.py` — exact `Fraction` definitions and closed forms:
  finite two-state chain; reflected SSRW caps; binary Galton–Watson iterates;
  interval colony rates, survival/hitting/range formulas, finite-capacity
  expected lifetimes/events, event-index DP, independent linear solvers.
- `f6_study.py` — builds `results.json`.
- `check_f6.py` — independent exact checker (linear-algebra recomputation,
  harmonic residuals, results.json cross-check, 6 tamper probes).
- `test_f6.py` — pytest unit tests (9 tests).
- `run_all.py` — runs study, checker and pytest.
- `results.json` — generated exact data.

## Commands

```bash
python3 f6_study.py
python3 check_f6.py
python3 -m pytest -q test_f6.py
python3 run_all.py
```

## Core models in one paragraph each

**Finite recurrence vs survival.** Two-state 0<->1 chain (0 empty, 1 active),
rates `0->1: eps`, `1->0: 1`.  Finite irreducible positive recurrent with
stationary active mass `eps/(1+eps)>0`; nevertheless the first hit of 0 occurs
a.s. and in mean time 1.  Recurrent active organization is intermittent, not
survival.

**Recurrence vs positive recurrence.** Reflected symmetric walk on
`{0,...,M}` has exact stationary law `pi_0=pi_M=1/(2M)`, `pi_i=1/M` and mean
return `2M` to 0.  Finite caps are positive recurrent; the limit is null
recurrent (returns a.s., infinite mean return, no invariant probability).

**Critical vs supercritical survival.** Binary Galton–Watson {0,2} offspring:
at `q=1/2`, extinction a.s. with `a_n=P(Z_n>0)` satisfying
`1/(n+1)<=a_n<=2/(n+2)`, so `E[tau]=sum a_n=infinity`; at `q=3/4`,
extinction probability `1/3`, survival probability `2/3`.

**Countable escape.** Biased nearest-neighbour walk on N absorbed at 0: for
`p>q=1-p`, `P_1(hit0)=q/p` and `P_1(tau=infinity)=1-q/p in (0,1)`, although 0
is accessible from every state and is positive recurrent as an absorbing
state.  For `p=q` hit0 a.s. but infinite mean; for `p<q` finite mean
`1/(q-p)` from state 1.  This is why finite-state absorption needs finiteness.

**Global survival without local persistence.** Death-only full occupancy on Z:
`P(tau=infinity)=1` (sup of i.i.d. Exp(1) death times is infinite a.s.) while
every fixed site is eventually inactive a.s.; `P(all |W| sites dead by
ln 2)=2^{-|W|}` exact.

**Interval colony (self-generated neighbourhood with active links and
repair).** Declared one-dimensional specialization, no physical geometry.
Boundary active site recruits adjacent inactive site at rate `lambda`; boundary
active site is damaged at rate 1; interior active sites (two active neighbours)
are repair-closed (immediate neighbouring repair; net rate 0).  Starting from
one active site the active set is an interval of length `k` with birth-death
rates `b_k=2 lambda`, `d_1=1`, `d_k=2 (k>=2)`.  The ever-active range `R(w)` is
an interval of length `L`.  Exact classification: `lambda<1`: extinction a.s.,
`E[tau]=1/(1-lambda)`, `E[L]<infinity`; `lambda=1`: extinction a.s.,
`E[tau]=infinity`, `L<infinity` a.s. but `E[L]=infinity`; `lambda>1`:
`P(tau=infinity)=P(L=infinity)=2(lambda-1)/(2 lambda-1) in (0,1)`.

**Growing finite capacity N.** Recruitment suppressed at `k=N`; every finite-N
chain absorbs a.s.  Exact expected absorption time
`E_1 tau=(lambda^N-1)/(lambda-1)` for `lambda!=1` and `=N` for `lambda=1`;
exact expected events `(4 lambda^N-3 lambda-1)/(lambda-1)` and `4N-3`.  For
`lambda=2`: lifetime `2^N-1` and events `4*2^N-7`.  For `lambda>1`,
`lim_{t}lim_N P_N(tau>t)=2(lambda-1)/(2 lambda-1)>0` but
`lim_N lim_t P_N(tau>t)=0`; for event horizon `h` with cap `N>=h+1` the
cap-N and infinite chains have exactly equal survival probability.  No finite N survives forever.

## Exact vs diagnostic

All finite identities and formulas in `results.json` are exact rational
strings.  `results.json` contains a short-horizon cap-4 event-index diagnostic
(`finite_cap_4_survival_selected_short_horizon_not_eventual`) that is exact but
not an eventual-extinction computation; eventual absorption is instead verified
exactly by solving `P_k(hit 0)=1` for finite caps.  No floating-point claims
are used in the note's load-bearing statements.

## Scope and no-transfer

The interval colony is a declared repair-closed specialization, not the full
one-dimensional contact process; its threshold `lambda=1` and exact formulas
are not claimed for the full contact process or for Round-2 F2's matching
model.  Full contact-process finite-graph extinction, infinite-volume
thresholds, tree weak/strong survival and dynamic-edge results are cited
literature anchors only.  No physical, metric, dimension, geometric,
quantum-gravity, agency or evolutionary-selection claim is made.  No novelty
claim beyond the reviewed sources; birth-death formulas are standard.
