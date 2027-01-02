# T9 — Verified Prior-Art / Novelty Ledger and Wave-3 Citation Guardrails

*Wave 3, task T9. Timeboxed literature-verification pass. Inputs read: `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`; `notes/computation_as_spacetime/wave3/WAVE3_BRIEF.md`; `notes/computation_as_spacetime/wave2/BIBLIOGRAPHY_GAPS.md`; `notes/computation_as_spacetime/wave2/WAVE2_BRIEF.md` referenced status. No other file edited; no commit.*

## 0. Honesty of evidence status in this pass

**Critical qualification.** The timebox for this task was reached before any new `web_search`/`fetch_content` primary-source retrieval could be executed. Therefore **no citation below is newly promoted to primary-verified in this ledger**. Every status is either (a) inherited from `wave2/BIBLIOGRAPHY_GAPS.md` (§1–§5), or (b) an internal cross-check of the Wave-1/Wave-2 report text as summarized there. Search-result snippets are not evidence. This file is a **verification ledger and guardrail**, not a certificate that the cited theorems/pages were re-read.

**Evidence labels (unchanged from Wave-2):**

| Label | Meaning |
|---|---|
| **VP** | Verified primary in a prior pass: source/version, theorem/definition, page recorded; consistent across reports. (No *new* VP entries were created in this pass.) |
| **P−** | Primary read claimed but locators partial, PDF-paginated, or version-ambiguous. |
| **S** | Secondary/abstract/metadata only, or theorem known via another source's restatement. |
| **L** | Lead/search pointer/background; no specific theorem/passage verified. |
| **X** | Cross-report conflict in numbering, pagination, DOI, or evidence status; needs primary resolution. |
| **U** | Unresolved in this pass: no primary check completed; do not treat as verified. |

## 1. Top-priority external claims: status and exact verification targets

Each row states the claim as used in the program, the current status (**none upgraded here**), and the exact primary target a Wave-3 manuscript must check before citing.

### 1.1 Event structures / configuration structures (Winskel; van Glabbeek–Plotkin)

| Claim in program | Source & locator | Status | Exact target to verify |
|---|---|---|---|
| Carrier = configuration family with enabling, conflict, configuration-local causal order | Winskel, *Event structures*, LNCS 255 (1987) 325–392, DOI 10.1007/3-540-17906-2_31 | **X/U** | Defs 1.1.1 (event structure), 1.1.2 (configuration), 1.1.5 (conflict), 1.1.7 (parallel switch), 1.2.1 (stability), 1.2.5–1.2.7 (config-local order), Thm 1.2.3; unfoldings Thm 3.3.9. A1's "Example 1.2.2" conflicts with A4/F4 "Example 1.1.7". |
| Configuration families characterized by closure properties; representation theorem | van Glabbeek & Plotkin, TCS 410(41) (2009) 4111–4159, DOI 10.1016/j.tcs.2009.06.014; arXiv:0912.4023 | **X/U** | Pin version (journal TCS vs arXiv v1). Verify Defs 1.1, 1.3–1.5, 2.1, 4.1–4.2, 5.1–5.4; Thms 2/5/6/8/9; Cor 14–17/19–21; Ex 19 (Rensink). J1's description of "Thm 5" is at best compressed and possibly wrong (Thm 5 concerns propositional theories/model sets; Thm 6 is converse-style). |
| Forcing-order theorem (J1 Thm 3.3) | same | **X/U** | Confirm whether this is a re-derivation of vGP's direct causality; cite exact vGP theorem once resolved. Do not claim as new. |

**Wave-3 use:** the layered carrier `(E, C, local interfaces, intervention/observer/observation semantics)` is a packaging of Winskel/vGP plus interfaces/observers, not a new primitive.

### 1.2 Acyclic database schemes (BFMY)

| Claim | Source | Status | Target |
|---|---|---|---|
| Acyclicity ⇔ 12 equivalent conditions (join tree, running intersection, etc.); triangle is cyclic | Beeri, Fagin, Maier, Yannakakis, *On the Desirability of Acyclic Database Schemes*, JACM 30(3) (1983) 479–513 | **X/U** | Canonical DOI (B4: 10.1145/322374.322380; C1: 10.1145/2402.322389) — verify one authoritative DOI. Thm 3.4 page claimed p.488 (A3/F4) and p.492 (C3); Condition 3.7 pp.485–486; triangle Fig.4 p.486. |

**Wave-3 use:** T3/T9 obstruction language and local-to-global section claims. Do not state "Theorem 3.4, p. X" until page and DOI are pinned. The 12-condition content appears confirmed by prior snippets only; snippet ≠ primary.

### 1.3 Sheaf-theoretic contextuality (Abramsky–Brandenburger; AMB)

| Claim | Source | Status | Target |
|---|---|---|---|
| Contextuality ⇔ no global section; sheaf/empirical-model framework | Abramsky & Brandenburger, *The sheaf-theoretic structure of non-locality and contextuality*, New J. Phys. 13 (2011) 113036, DOI 10.1088/1367-2630/13/11/113036; arXiv:1102.0264 | **X/U** | Verify §2.2, §2.5, §3; Prop 3.1; Props 6.4, 7.1; Thm 7.3 p.23; Thm 8.1 pp.23–24. Which exact theorem states "global section ↔ non-contextual"? Verify hypotheses. |
| Cohomology is sufficient but not necessary; Hardy false positive | Abramsky, Mansfield, Barbosa, *Cohomology of non-locality and contextuality*, EPTCS 95 (2012), DOI 10.4204/EPTCS.95.1; arXiv:1111.3620 | **VP/P−/U** | AMB §5 Hardy false positive and §8 limitations; props 3.1–3.3, 4.1–4.3. The "not necessary" caveat is load-bearing; cite only from primary section. |

### 1.4 Discreteness without symmetry breaking (BHS)

| Claim | Source | Status | Target |
|---|---|---|---|
| No measurable Lorentz-equivariant map from Poisson sprinklings M^n (n>1) to unit hyperboloid; corollary about finite-valency graphs | Bombelli, Henson & Sorkin, *Discreteness without symmetry breaking: a theorem*, Mod. Phys. Lett. A 24 (2009), DOI 10.1142/S0217732309031958; arXiv:gr-qc/0605006 | **X/U** | Verify Thm 1 exact hypotheses/scope and finite-valency corollary p.5; distinguish "measurable equivariant selection" from "intrinsic finite-valency graph"; check 2006 vs 2009 version. Do **not** overread into "no Lorentz-invariant discrete geometry." |

**Wave-3 use:** guardrail for dimension/conformal-lift targets (§5 priority 5). State as a boundary obstruction for measurable equivariant selections, not as a no-go for all discreteness.

### 1.5 Distributed locality / anonymous networks (Linial; Krebs–Verbitsky; YK96; BV01)

| Claim | Source | Status | Target |
|---|---|---|---|
| Radius-t local algorithms; MIS/3-coloring lower bounds | Linial, *Locality in distributed graph algorithms*, SIAM J. Comput. 21(1) (1992) 193–201, DOI 10.1137/0221015 | **VP-inherited/U** | Model pp.193–194; Thm 2.1 p.195; Thm 2.2 p.196; Prop 2.3 p.197; Thm 3.1 p.198; Thm 4.2 p.200. Prior reports D2/H3 read consistently. |
| Depth lower bound for local-view equivalence (≈2n−16√n; abstract (2−o(1))n) | Krebs & Verbitsky, *Universal covers, color refinement, and two-variable counting logic*, LICS 2015, 689–700; arXiv:1407.3175v2 | **P−/U** | Thm 3.2 exact constants p.11; relation to Norris n−1; LICS vs arXiv pagination; verify Cor 3.6 p.14. |
| Anonymous-network views, leader election, minimum realization size | Yamashita & Kameda, *Computing on Anonymous Networks, Part I*, IEEE TPDS 7(1) (1996) 69–89, DOI 10.1109/71.481599 | **X/U** | Journal theorem numbers/pages vs author-PDF pages (Thm 1 p.13; Thm 6; Thm 8 p.26; Thm 9; Thm 16 p.30; Thm 22 p.34; Thm 23). |
| Minimum base / graph fibrations; computability characterization | Boldi & Vigna, DISC 2001, LNCS 2180, 33–47, DOI 10.1007/3-540-45414-4_3 | **P−/U** | Def 1 p.6; Lifting Lemma p.8; Thms 1–4 pp.9–12; BV02 provenance. |

### 1.6 Cowen / Round-32 items

**U — unresolvable in this pass.** Neither "Cowen" nor "Round 32" appears as an external bibliographic entry in `BIBLIOGRAPHY_GAPS.md`; the Wave-1 report `C4-round32-34-spacetime.md` and the manuscript `manuscript_round26_round32_refinement.md` are **project-internal documents, not external prior art**. Wave-3 manuscripts must not cite them as external literature or attribute novelty-screening conclusions to them without a separately recorded primary check. If "Cowen" refers to a specific external work, the full citation must be supplied and verified before use.

### 1.7 Other high-priority inherited conflicts (do not cite theorem-level until resolved)

- **Malament 1977 / Hawking–King–McCarthy 1976:** original never read in any Wave-1 report; all uses are via Malament 2006/2012 or Surya/Rubin. Status **S/U**. Any "order fixes conformal geometry only under FPD/manifold hypotheses" claim must cite the secondary actually read, or verify the 1977 original.
- **Squier 1987 / Squier–Otto–Kobayashi 1994 / Guiraud–Malbos 2018:** "finite local syntax may lack finite coherence" is load-bearing for generativity/obstruction; S_k/S_1 and FDT vs left-FP3 distinctions are **S/U** until primary check.
- **von Neumann 1966:** contradictory evidence labels (I2 claims full-text pages; I1/I3/I4 claim extraction failure). Treat all page locators **U**.
- **Atserias–Kolaitis 2020/2023/2025:** three distinct papers share theorem numbers; every theorem-number citation must name paper/version. Status **X/U**.
- **Oreshkov–Costa–Brukner 2012 / Hardy 2007:** verify arXiv vs journal eq/page numbers and which results are theorems vs framework; status **P+/U** inherited.
- **Verma–Pearl 1990:** page ranges conflict (220–227 vs 255–270/268); original unread; **S/U**.
- **Thompson VLSI:** identify exact work/year/theorem; **X/U**.
- **C1 tensor and J2 composition bibliographies:** locator-light/unlabeled; **L/U** until audited per entry.

## 2. Secondary-only / unverified list (Wave-3 must not treat as primary)

The full selection is in `wave2/BIBLIOGRAPHY_GAPS.md` §3.2. Most load-bearing for Wave 3:

- **Continuum geometry:** Malament 1977; HKM 1976; Brightwell–Gregory 1991; Myrheim 1978; Kleitman–Rothschild 1975.
- **Causal sets/dimension:** Surya 2019 version/pagination variants; BHS as proxy in A2; BLMS 1987 in several reports.
- **Concurrency/rewriting:** Squier 1987; SOK94; Joyal–Street 1991; Lack–Sobociński 2005; Mazurkiewicz 1977 original; Darondeau–Degano; Baez–Dolan.
- **DB/CSP/sheaves:** Vorob'ev 1962; Maier Ch.13; Lipton–Tarjan 1979; Berger 1966.
- **Networks:** Norris 1995; Angluin 1980; Boldi–Vigna 2002 (provenance).
- **Quantum/indefinite order:** Chiribella–D'Ariano–Perinotti 2010/2011 and companions; Araújo–Costa–Brukner 2014; Barrett–Lorenz–Oreshkov 2021; Page–Wootters 1983; Oeckl 2003; Isham 1992; DeWitt 1967; Kuchař 1992.
- **Generativity/open-endedness:** Soros–Stanley 2014; Hernández-Orozco et al. 2018; Sigaud et al. 2023; Mossio–Moreno 2010; Rosen; Neary–Woods; F1 prior-knowledge bibliography.
- **Observers/foundations:** Rovelli 1996/1991; Di Biagio–Rovelli 2021; Yngvason 2005; Giacomini et al. 2019; Connes–Rovelli 1994; Ahamad et al. 1995.
- **C1 entire tensor list; C2 classic matroid refs; J3 second list.**

## 3. Novelty ledger for Wave-3 priority areas (conditional, pending checks)

**No unconditional novelty claim is licensed by this pass.** The following are *safe conditional domains* for Wave-3 claims, subject to the cited prior art being acknowledged and the P0 checks cleared:

1. **Generativity obstruction (priority 1):** A resource-indexed theorem stating that bounded local alphabet/arity/rule description/interface/causal horizon cannot sustain an unbounded progressive chain of genuinely new operational types. Prior art to cite and distinguish: von Neumann 1966 (universal constructor, **U**); Ollinger–Richard 2011 and Martiel–Martin 2016 intrinsic universality; Steel–Hordijk 2018 genRAF; Banzhaf et al. 2016; Adams et al. 2017; Bennett 1988 logical depth. Novelty is at most the *exact resource-indexed obstruction + matching escape*, not the concept of generativity/unboundedness.
2. **Configuration-relative ancestry and effective influence (priority 2):** Exact local-order implication theorem for rooted/hereditary configuration structures, event structures, disjunctive causes, interventions. Prior art: Winskel 1987; vGP 2009; Nielsen–Plotkin–Winskel 1981; de Visme–Winskel 2023; Baldan et al. 2006. Must not present the configuration-family packaging as new.
3. **Infinite/cofinal obstruction classes (priority 3):** Finite-witness characterization beyond finite-valued finitary CSP; connect T3/T7/T9. Prior art: BFMY 1983; Atserias–Kolaitis 2020/2023/2025; Ó Conghaile 2022; Vorob'ev 1962. Cite BFMY carefully (DOI/page conflict unresolved).
4. **Quantum/indefinite-order generativity and observers (priority 4):** Exact embedding/obstruction between definite classical carrier and non-classical sector. Prior art: OCB 2012; Hardy 2007; Abramsky–Brandenburger 2011; AMB 2012; Chiribella et al. 2010/2011. All physical/quantum-gravity lifts remain explicitly conditional and separated per `DIRECTION.md`.
5. **Dimension dictionary and resource forcing (priority 5):** Canonical ledger of dimension notions; grids vs expanders vs trees under matched local budget; discrete order-to-conformal targets with explicit extra axioms. Prior art: Linial 1992; Krebs–Verbitsky 2015; YK96; BV01; BHS 2009; Rideout–Wallden 2009; Malament 1977 (secondary). Do not equate low diameter with spatial dimension.
6. **Objects, schema, repair closure, fibrations (priority 6):** Prior art: Winskel 1987; Baldan–Raffaetà 2019; Milner–Moller 1993; van Glabbeek–Goltz 2001; Boldi–Vigna 2001. Schema-intrinsic selection remains untested prior-art-wise.
7. **Factorization invariants (priority 7):** Prior art: C1 tensor refs (**L/U**), C2 matroid/entropy refs (mixed **VP/S**), BFMY, sheaf cohomology (AMB). Before any novelty claim, audit C1 list (no per-entry read status).
8. **Falsification execution (priority 8):** Not a literature claim; preregistration and honest negative reporting per Wave-3 brief. Controls should cite standard CA/async literature (**P+** inherited for Martin–Odlyzko–Wolfram 1984; Toffoli–Margolus 1990; Baburin et al. 2025; Bond–Levine; Fatès 2014).

## 4. Guardrails for Wave-3 manuscripts

1. **Label every citation** with `[VP: source, version, §thm/page]`, `[S: verified via X]`, `[L: unverified]`, or `[X: conflict]`. Never promote `S`/`L`/`X`/`U` to primary in prose.
2. **Pin the version before quoting a theorem number.** Journal vs arXiv numbering differs for vGP 2009, Atserias–Kolaitis, Surya 2019, Delorme et al., OCB 2012. State the version read and the URL/access date.
3. **No novelty claim from search failure.** Absence of a hit is not evidence of absence; record the query and the terminology variants tried.
4. **Do not cite project-internal documents as external prior art.** `C4-round32-34-spacetime.md`, `manuscript_round26_round32_refinement.md`, and Wave-1/Wave-2 reports are internal synthesis, not external verification.
5. **Do not claim as novel** anything already established by Winskel/NPW/vGP/Baldan/Bonchi/BFMY/YK96/BV01/Krebs–Verbitsky/BHS/Squier/Abramsky–Brandenburger/AMB/OCB/Hardy/von Neumann/Martiel–Martin/Ollinger–Richard/Linial. Wave 1 already concedes these as prior art.
6. **Separate derived results, mathematical analogies, and speculative physical interpretations.** No curvature/quantum-gravity/agency claims; physical lifts require explicit additional axioms (`DIRECTION.md`, program Standards).
7. **Use `U` for unresolved items.** Where a Wave-3 claim bottoms out in an `S/L/X/U` row, it is unsupported at the primary-source standard of `COMPUTATION_AS_SPACETIME_PROGRAM.md` until checked.
8. **Transcribe exact quotation only from the source version read.** Paraphrase the secondary source actually read; do not attribute a page-specific theorem to an unread original.

## 5. Verification queue for the next non-timeboxed pass (ordered)

1. vGP 2009: resolve version and Thms 2/5/6/8/9, Defs 1.1–5.4, Ex 19, Cor 14–17/19–21.
2. Winskel 1987: confirm Defs 1.1.1–1.2.7, Ex 1.1.7 vs 1.2.2, Thm 1.2.3, Thm 3.3.9.
3. BFMY 1983: canonical DOI, Thm 3.4 page (488 vs 492), Condition 3.7, Fig.4.
4. Abramsky–Brandenburger 2011: Props 6.4/7.1, Thm 7.3, Thm 8.1; AMB 2012 §5/§8.
5. BHS 2009: Thm 1 hypotheses and finite-valency corollary p.5.
6. Krebs–Verbitsky 2015: Thm 3.2 constants, Cor 3.6; LICS pagination.
7. YK96/BV01: journal theorem numbers/pages and BV02 provenance.
8. Malament 1977 and HKM 1976 originals (or explicitly restrict claims to the secondary read).
9. Squier 1987/SOK94; von Neumann 1966; Atserias–Kolaitis paper mapping; OCB/Hardy pages; Verma–Pearl pages.
10. Audit C1 and J2 bibliographies per entry before using theorem numbers.

## 6. Residual risks

- **This pass produced no new external verification.** All `VP`/`P+` labels remain inherited self-reports from Wave-1, passed through the Wave-2 gap ledger. Independent reviewer should treat the entire list as unconfirmed at source level.
- **Resolution of `X` conflicts is the single largest blocker** for any Wave-3 citation carrying exact theorem/page numbers (vGP, Winskel example, BFMY page/DOI, Abramsky–Brandenburger theorem split, Kurtz/YK96 pagination).
- **"Cowen" and "Round 32"** are not resolvable from the repository literature ledger; if they name external works, full records are required.
- **Timebox limitation** means the verification queue above remains open; downstream manuscripts must either clear these checks or mark the corresponding claims as `[U]`.
