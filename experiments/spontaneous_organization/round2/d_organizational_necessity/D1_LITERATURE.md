# D1 literature and prior-art record

This record accompanies the exact ablation experiments in `d1_world.py` and
`d1_ablation.py`. It records primary sources actually read for this task,
with exact locations where available. No novelty claim is made: autopoiesis,
organizational closure/constraint closure, chemical organization theory and
the redescription critique of organizational closure are established prior
work. The scoped contribution here is an exact finite operational ablation
classification (active necessity at fixed support versus incidental
correlation versus success-predicate-encoded property) in a rootless symmetric
generated-pathway world; whether this is new relative to the wider literature
is not claimed.

## 1. Autopoiesis and necessity of components

Varela, F. G., Maturana, H. R. and Uribe, R. (1974), “Autopoiesis: The
Organization of Living Systems, its Characterization and a Model,” *BioSystems*
5(4), 187–196. DOI: 10.1016/0303-2647(74)90031-8. Read from the full PDF at
<https://homepages.math.uic.edu/~kauffman/MUV.pdf> (10 PDF pages; OCR source).

- §3 “Autopoietic Organization,” PDF p. 2: the autopoietic organization is
  defined by “a network of productions of components which (i) participate
  recursively in the same network of productions of components which produced
  these components, and (ii) realize the network of productions as a unity in
  the space in which the components exist.”
- §4, immediately following: “As long as an autopoietic system exists, its
  organization is invariant; if the network of productions of components which
  define the organization is disrupted, the unity disintegrates.” The same
  paragraph says an autopoietic system has a domain in which it can compensate
  perturbations through realizing its autopoiesis.
- §8D, PDF p. 6: “all the components, and the components' properties, as well
  as the circumstances which permit their productive interactions, are
  necessary when they participate in the realization of an autopoietic
  network, and none is determinant of the constitution of the network or of
  its properties as a unity.” Sections 6 and 7 (model) add continuous turnover
  under decay and component replacement as constitutive of the unity.

Relevance and qualification: this is prior art for saying that removing a
component or disrupting the production network can destroy the unity, and for
the distinction between a component being necessary when participating and
being a determinant/root of the organization. The D1 world is a finite
local-event operationalization of a related distinction (active necessity of a
generated pathway versus individual active sites being replaceable/restorable;
no claim to capture autopoietic boundaries or biology).

## 2. Closure of constraints and repair dependence

Montévil, M. and Mossio, M. (2015), “Biological organisation as closure of
constraints,” *Journal of Theoretical Biology* 372, 179–191. DOI:
10.1016/j.jtbi.2015.02.029. Read from the author PDF at
<https://raw.githubusercontent.com/mmontevil/montevil.org/refs/heads/master/pdf/2015-MM-Organisation-Closure-Constraints.pdf>
(23 PDF pages).

- §4, Definition 2 (Dependence between constraints), PDF p. 10: “we define a
  relationship of dependence between constraints as a situation in which …
  C1 is a constraint at scale τ1, … there is an object C2 which at scale τ2 is
  a constraint on a process producing aspects of C1 which are relevant for its
  role as a constraint at scale τ1”. The preceding paragraph notes constraints
  “are typically subject to degradation at longer time scales, and must be
  replaced or repaired”; dependence occurs when replacement/repair depends on
  another constraint.
- §4, Definition 3 (Direct dependence), PDF p. 12; §5, Definition 4 (Closure),
  PDF pp. 12–13: each constraint `C_i ∈ C` (1) depends directly on at least
  one other constraint in `C` and (2) there is at least one other constraint
  in `C` that depends on `C_i`; strict closure adds (3) `C` cannot be split
  into two closed sets.
- PDF p. 11: “dependence between constraints can be taken as the
  organisational principle underlying any ‘repair mechanisms’ at work in the
  organism”. The paper also distinguishes its constraint-based causal regime
  from a mere cycle of processes/reactions (fn. 25, PDF p. 14).

Relevance and qualification: closure of constraints is prior art for
mutual maintenance/repair dependence and for distinguishing circular
dependence from mere process cycles. D1's ablation classification is not a
philosophical closure ascription; it measures reachability under removal and
shows that whether a generated path is “necessary” depends on the success
predicate and on whether larger-scale functional replacement is allowed.

## 3. Chemical organization theory: closed and self-maintaining sets

Dittrich, P. and Speroni di Fenizio, P. (2007), “Chemical Organisation Theory,”
*Bulletin of Mathematical Biology* 69(4), 1199–1231. DOI:
10.1007/s11538-006-9130-8. Read from the full PDF at
<https://users.fmi.uni-jena.de/~dittrich/p/DS2007.pdf> (38 PDF pages).

- §2.2.1, Definition 3 (closed set), PDF p. 6: a set `C ⊆ M` is closed if for
  every reaction `(A → B) ∈ R` with `A` a multiset from `C`, `B` is also a
  multiset from `C`.
- §2.3.1, Definition 10 (self-maintaining), PDF p. 8: there exists a flux
  vector `v` positive on reactions with reactants in `C`, zero on reactions
  with reactants outside `C`, and satisfying `Sv ≥ 0` on molecules in `C`
  (non-negative net production). §2.3.1 notes the reversible-decay pair
  `{a,b}` with `a↔b`, `a→∅`, `b→∅` is a semi-organisation but not
  self-maintaining; Example 11 gives seven self-maintaining sets in the
  four-species example.
- §2.3.2, Definition 13 (organisation), PDF p. 11: an organisation is a set
  both closed and self-maintaining. Lemma 12 (self-maintaining implies
  semi-self-maintaining) and Lemma 14 (every organisation is a
  semi-organisation), PDF pp. 10–11; the empty set is always self-maintaining
  (PDF p. 11).

Relevance and qualification: this is prior art for the requirement that every
consumed component be produced within the set and for distinguishing
self-maintaining sets from mere closure. D1 uses local-event constructive
repair reachability (with single-site decay, no flux/differential equations)
rather than chemical-organization flux self-maintenance; alignment is at the
level of operational question, not model identity.

## 4. Redescription / predicate-relative closure critique

Cusimano, S. and Sterner, B. (2020), “The Objectivity of Organizational
Functions,” *Acta Biotheoretica* 68(2), 253–269 (published online 13 September
2019). DOI: 10.1007/s10441-019-09365-9. Read Sections 1–3 from the Springer
HTML article at <https://link.springer.com/article/10.1007/s10441-019-09365-9>
(abstract/HTML; later sections not fully read).

- §1: critiques the objectivity of function attributions by showing that they
  “can vary with simple redescriptions of a target’s relevant causal
  structure,” focusing on direct dependence among constraints, and argues
  that function attributions may be “sufficiently underdetermined that there
  may be no objective matter of fact about their truth value.”
- §3: reviews that closure requires each constraint to depend directly on at
  least one other constraint and be generative for at least one other; argues
  that “relevant aspect” of a constraint and timescale identification are
  under-specified and can be description-relative.

Relevance and qualification: this is prior art for the warning that apparent
necessity/closure can depend on the chosen description or predicate. D1 gives
an exact finite instance of predicate-relative verdicts (`cycle_core`,
fixed-size, exact-state and named-structure predicates versus the weak
`closed_collective` predicate), without asserting that organizational closure
or biological function claims are reducible to these finite predicates.

## 5. Remaining prior-art debt

- RAF/autocatalytic-set theory (Steel, Hordijk and collaborators) was found
  via search snippets and citation from Dittrich & Speroni; full primary texts
  were not read for D1, so no claim is made here beyond what Dittrich &
  Speroni state about autocatalytic sets.
- Varela et al. 1974 was read via an OCR PDF from a non-publisher mirror;
  journal layout/page numbers beyond the PDF page positions were not
  independently checked against the publisher PDF.
- No systematic search for exact prior use of the three-way label
  “active necessity / incidental correlation / success-predicate-encoded
  property” was completed; D1 makes no priority claim for that terminology.
