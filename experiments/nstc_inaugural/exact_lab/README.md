# NSTC inaugural exact lab: finite event-log identifiability

Additive exact laboratory for a new finite inverse/realization question in
*Necessary Spacetime of Computation*.  Everything here is self-contained under
`experiments/nstc_inaugural/exact_lab/`; no existing repository file is
modified.

## The finite question

A **finite causal world** is
\[
  W = (E, \prec, \lambda), \qquad E=\{0,\dots,n-1\},\ n\ge 1,
\]
where \(\prec\;\subseteq E\times E\) is a strict partial order (irreflexive,
transitive; hence asymmetric) and
\(\lambda:E\to\Sigma_k=\{0,\dots,k-1\}\) assigns an observable event type to
each event.  Worlds are identified up to type-preserving poset isomorphism.

A **linear extension** of \(W\) is a permutation \(e_1,\dots,e_n\) of \(E\)
with \(e_i\prec e_j\Rightarrow i<j\).  The observer records the finite **log
language**
\[
  L(W)=\{\lambda(e_1)\cdots\lambda(e_n): (e_1,\dots,e_n)\text{ is a linear
  extension of }W\}\subseteq \Sigma_k^n .
\]
Only words of length \(n\) occur, so \(n\) is observable from a nonempty
language.  At fixed \((n,k)\), the **realization class** of a language \(L\) is
\[
  \mathrm{Real}_{n,k}(L)=\{W : |E|=n,\ \lambda:E\to\Sigma_k,\ L(W)=L\}
\]
(up to world isomorphism).  Two worlds \(W,W'\) are **interchangeable** for
this observer iff \(L(W)=L(W')\).  The inverse question is:

> Given \(L\) (and declared \(n,k\)), which structural properties are
> *identifiable* (constant on every realization class), which are
> *non-identifiable* (witnessed by an interchangeable pair with different
> values), and which values are *forced* (all realizations share a value, e.g.
> existence of a global layered clock is refuted)?

The main properties, all exact functions of the finite poset:

| property | definition |
|---|---|
| `height` | maximum cardinality of a chain in \(E\) (causal depth). |
| `width` | maximum cardinality of an antichain in \(E\) (maximum pairwise-concurrent set). |
| `serial` | \(\prec\) is a total order (every pair comparable). |
| `tick_layered` | \(\prec\) is a weak order: incomparability is transitive on distinct events; equivalently \(E=T_1\sqcup\cdots\sqcup T_r\) with each \(T_i\) an antichain and \(x\prec y\) for all \(x\in T_i,y\in T_j,i<j\). This is a **global layered tick clock** specialization: tick index is a global time coordinate and every earlier tick precedes every later tick. |
| `equigraded` | every maximal chain (minimal-to-maximal saturated path) has the same cardinality (uniform causal depth across maximal histories). |
| `ranked` | there exists \(r:E\to\mathbb Z\) with \(r(e)=0\) on every minimal event and \(r(f)=r(e)+1\) whenever \(f\) covers \(e\) (local cover-consistent rank). `ranked` and `equigraded` differ on disconnected posets; both are recorded. |

Definitions of identifiability used in `data/results.json`:

* At a fixed \((n,k)\), property \(P\) is **identifiable at the setting** iff
  `varying == 0`: every nonempty `Real_{n,k}(L)` has a single value of \(P\).
  Because all world isomorphism classes at \((n,k)\) are enumerated, this is an
  exact finite decision, not a statistical inference.
* A **non-identifiability / interchangeability certificate** is a language
  \(L\), a property \(P\), and two worlds \(W_0,W_1\in\mathrm{Real}_{n,k}(L)\)
  whose recorded \(P\)-values differ.
* A **forced-value certificate** is a language \(L\) and value \(v\) such that
  every world in `Real_{n,k}(L)` has \(P=v\).  `forced_false` is an exact
  observational refutation of the possibility of \(P\) (for example, no
  realization admits a global layered tick clock).  `forced_true` is an exact
  forced existence/truth.
* `ambiguity_fraction` is stored as a reduced exact pair
  `[numerator, denominator]` (`Fraction`); no floats appear anywhere.

Additional exact observables/constructions:

* **Proper language**: every declared type occurs in \(L\).  Main witness
  certificates are selected among *proper* languages with \(k\ge2\) so that
  alphabet collapse (all events sharing one type) is not the reason for
  ambiguity; the census still reports all classes.
* **Unique-label recovery**: when the \(n\) labels are all distinct, the event
  types act as event identities; \(x\prec y\) iff \(x\) precedes \(y\) in every
  word of \(L\).  This recovers the exact poset; checked exhaustively for
  \(n\le5\).
* **Trace-level dependence**: for a language \(L\),
  \[
    I_L = \{(a,b): a\ne b,\ \forall u,v\in\Sigma_k^*,\ uabv\in L
        \iff ubav\in L\},
  \]
  the largest adjacent-swap invariance relation (irreflexive, symmetric);
  \(D_L\) is the complementary set of distinct dependent type pairs.  The
  audit checks trace closure and compares \(D_L\) with event-level
  comparability (existence of occurrences of types \(a,b\) related by
  \(\prec\)).
* **Silent-event extension**: allow unobserved events with type \(\tau\) and
  delete \(\tau\) from every linear-extension word.  The base world is two
  events \(a\prec b\) with language `{ab}`.  A chain of \(m\) silent events
  before the chain changes no projected word but raises `height` to \(2+m\);
  an antichain of \(m\) silent events incomparable to the chain changes no
  projected word but raises `width` to \(m+1\) and flips `tick_layered` from
  `True` to `False` for \(m\ge1\).  This is the only place `None`/`tau` labels
  are used; main-model worlds have total observable type maps.

## Exact conventions and scope

* Arithmetic: Python exact `int`, bitmasks, and `fractions.Fraction` only.
  `json` payloads are checked recursively for the absence of `float`.
* Bitmask encoding of words: for alphabet size \(k\) and length \(n\), a word
  \(w_1\cdots w_n\) is the integer \(\sum_i w_i k^{n-i}\); a language is an
  integer bitmask over \(\Sigma_k^n\).  Good for \(n\le5, k\le3\) (at most
  \(3^5=243\) bits), and for injective \(k=n\le5\) (at most \(5^5\) word
  indices, though languages are tiny).
* World enumeration: unlabelled posets on \(n\le5\) elements via all
  upper-triangular transitive closures and canonicalization under \(S_n\)
  (counts \(1,2,5,16,63\)); labels modulo the poset automorphism group
  (`1,3,19,219,4231` injective worlds for \(n=1..5\)).
* Exhaustive census grid: \(n\in\{1,2,3,4,5\}\), \(k\in\{1,2,3\}\) (15
  settings).  Unique-label check \(n\le5\); silent extension \(m=0..4\).
* `identifiable_at_setting` is a statement about all worlds with exactly
  \(n\) events and alphabet \(\Sigma_k\) — not an asymptotic theorem in
  \(n,k\).  General claims stated as propositions in `report.md` (unique-label
  recovery, silent depth/width unboundedness, collapse for \(k=1\)) are proved
  separately and are not inferred merely from bounded enumeration.
* `tick_layered` is a *strong* global-clock specialization (ordinal sum of
  antichains); absence of a tick-layered realization refutes that
  specialization, not every conceivable clock or synchronization mechanism.

## Files

| path | role |
|---|---|
| `core.py` | exact enumeration, language bitmasks, properties, census, witnesses, trace audit, unique-label and silent experiments |
| `verifier.py` | independent replay checker (no import of `core`): brute permutations for linear extensions, brute subset/chain/rank properties, direct ordered-partition tick search, independent world enumeration and language-swap checks; returns error codes |
| `run_all.py` | builds results, runs verifier, writes `data/results.json` and `manifest.json` with SHA-256 hashes; exits nonzero if verification fails |
| `data/results.json` | exact certificates and census (deterministic JSON, `sort_keys=True`) |
| `manifest.json` | hashes, command/test command, parameters |
| `tests/test_exact_lab.py` | pytest suite: reference counts, independent property cross-checks, handcrafted bad records, 15 adversarial payload mutations |
| `prior_art.md` | prior-art audit with URLs, versions, theorem labels, caveats |
| `report.md` | findings, exact counts, interpretation, limitations, open questions |

## Commands

From the repository root:

```bash
python3 experiments/nstc_inaugural/exact_lab/run_all.py
python3 experiments/nstc_inaugural/exact_lab/verifier.py \
  experiments/nstc_inaugural/exact_lab/data/results.json
python3 -m pytest -q experiments/nstc_inaugural/exact_lab/tests
```

Or from this directory: `python3 run_all.py`, `python3 verifier.py`,
`python3 -m pytest -q tests`.  On the recorded run: `run_all.py` takes about
7 s cold (core build ~1.2 s; independent verifier ~5 s), and the full pytest
suite about 11 s.  All times are wall-clock observations, not claims in the
certificates.

## What is established, rediscovered, or new

Established classical ingredients (cited in `prior_art.md`): Mazurkiewicz
trace equivalence/trace languages and dependence graphs; finite posets are
intersections of their linear extensions; weak orders are ordinal sums of
antichains; Lamport's happened-before partial order and the non-causality of
arbitrary linearizations; event structures / partial-order concurrency models.

Independent rediscoveries/checks here: trace closure of the derived
\(I_L\); injective-label recovery; the gap between adjacent-swap dependence and
event-level comparability for the unique chain `abc`.

New finite formulation and computed results (bounded model-checking, not
priority claims): the exact identifiability/interchangeability census for
`height`, `width`, `serial`, `tick_layered`, `equigraded`, `ranked` over all
finite causal worlds with \(n\le5,k\le3\), minimal proper-language witnesses,
forced-refutation languages for `tick_layered`, exact height/width interval
attainment checks, the silent-extension depth/width/tick phenomena, and their
independent replay certificates.  No inspected source states this exact
census/question; see `prior_art.md` for the modest search and caveats.
