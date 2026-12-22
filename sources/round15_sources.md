# Lane source-audit — Round 15 primary-source ledger (endogenous homeostatic regulation and the "first thermostat" in cellular spacetime)

Narrative synthesis, candidate verdicts and overclaim register: `sources/round15_findings.md`. Claim rows: `sources/round15_claims.tsv`.

**Legend.** **Direct** = definition/statement/theorem/quote read in the primary text fetched by this lane (arXiv PDF, open-access publisher PDF, repository PDF, archive.org OCR text, or scanned PDF pages visually inspected where noted). **Abstract** = only an official/publisher abstract was inspected (Crossref-deposited abstract, publisher abstract page or abstract text), full text not inspected. **Metadata** = only bibliographic metadata (title/venue/year/DOI/HTTP record) was inspected; no abstract or full text was read. **Reported** = a statement quoted inside another inspected source without inspecting the primary text (no new entries are classified Reported this round; some metadata-only classical entries note quotes obtained via an inspected secondary source). **Researcher inference** = this lane's audit judgement (novelty verdicts are search-based and are not proofs of absence).

**Counts.** **66 new Round-15 ledger entries** (`R15-S01`..`R15-S66`): **26 Direct**, **14 Abstract** (abstract inspected), **26 Metadata** (metadata only), **0 Reported** (Cannon and Wiener metadata entries note secondary quotes obtained via inspected sources). Earlier-round audited entries reused without re-fetch (Round 3, 9, 11–14) are listed at the end and are **not** counted in the 66.

**Validation note.** No automated `source_check` tool and no `web_search`/`fetch_content` tool were available in this worker's allowlist. Verification used direct HTTPS fetches: Crossref REST API (`api.crossref.org`, all lookups/queries HTTP 200), arXiv export API (`export.arxiv.org`, HTTP 200 with pacing), Unpaywall API (`api.unpaywall.org`, HTTP 200), archive.org `advancedsearch`/`metadata`/`download` OCR (HTTP 200), arXiv PDFs, MDPI open-access PDFs, Frontiers and PLOS open-access PDFs, Cambridge Core open-access PDF, Kent Academic Repository PDF, `ashby.info` book PDF, `pespmc1.vub.ac.be` PDFs (Conant–Ashby 1970; Ashby 1958), `mic-journal.no` scanned PDF (rendered to PNG and read visually), and archive.org `_djvu.txt` OCR for open items. PyMuPDF 1.27.2.3 extracted PDF text; Eykhoff 1994 pages 1–5 were rendered at 140 dpi and pages 1–2 were visually inspected. **Blockers/rate limits this round:** OpenAlex returned HTTP 429 ("Insufficient budget ... resets at 04:16 UTC" — shared daily budget exhausted on first request); Semantic Scholar Graph API returned HTTP 429; DuckDuckGo HTML/lite returned HTTP 202 bot challenge HTML; Brave returned HTTP 429; Startpage returned a proof-of-work challenge; Google returned a redirect/JS shell; Bing returned only unrelated/spam results; `searx.be` returned HTTP 200 without result entries, `searx.tiekoetter.com` and `priv.au` returned HTTP 429, `search.inetol.net` returned a security check; HAL (`hal.science`) returned an Anubis "Making sure you're not a bot!" challenge (12,571-byte HTML) for Bich 2015 and Bich–Bechtel 2021 and Bechtel–Bich 2024; Springer PDF endpoints returned a 3,038-byte challenge HTML (Weinberger 2026; Karin 2016); `philsci-archive.pitt.edu` PDFs returned a 6,705-byte "Please enable JavaScript" page (Weinberger 2026; Bechtel–Bich 2024 J Physiol); MIT Press `direct.mit.edu` PDF/article endpoints returned HTTP 403 (Beer 2014 PDF, O'Hara 2026, ALIFE 2016 thermal-homeostasis DOI); PhilPapers PDF returned HTTP 403; Wiley `pdfdirect` returned HTTP 403; ScienceDirect PDF returned HTTP 403 (Schneck 1987); PMC web PDF returned a 20,571-byte challenge HTML (Ruffini 2026); bioRxiv full PDF returned HTTP 429 (Fliess–Join 2018); Zenodo returned HTTP 403; MIT DSpace returned HTTP 405; UWE repository output returned HTTP 403 (Battle 2015); `digital.csic.es` landing page returned HTTP 200 but exposed no bitstream link; Taylor & Francis abstract page for Conant–Ashby 1970 returned HTTP 403 (full text nevertheless obtained from `pespmc1.vub.ac.be`); OpenAlex/Semantic Scholar were unavailable for discovery/boundary searches (Crossref and arXiv discovery used instead). **Absence claims are bounded to these channels and are never proofs of absence.**

**Convention note.** Round-15 conventions (ECA rule `f_R(l,c,h)=(R>>(4*l+2*c+h))&1`, ring/line bit indexing, background/ether phase and velocity reporting, defect `D_t=X_t XOR B_t`, readout/window/gauge, exact Boolean/integer/rational/GF/finite-set arithmetic, regulation/control separation and allowed labels) are defined in `ROUND15_BRIEF.md` and `context.md`; this ledger records what primary sources state and do not state, with exact versions, URLs/DOIs/arXiv IDs and read status.

---

## Topic 1 — Classical homeostasis, essential variables, cybernetics and control-theoretic accounts

### R15-S01 — Cannon, Organization for Physiological Homeostasis
- **Citation/version:** W. B. Cannon, *Organization for Physiological Homeostasis*, Physiological Reviews **9**(3):399–431 (1929), DOI 10.1152/physrev.1929.9.3.399.
- **URL:** https://doi.org/10.1152/physrev.1929.9.3.399
- **Read:** Metadata (Crossref record HTTP 200; paywalled; no abstract in Crossref; no full text inspected). A Cannon quotation and the phrase "Cannon's concept of 'homeostasis'" are quoted inside Direct `R15-S04`.
- **Exact statements used:** bibliographic record only from the 1929 paper; via `R15-S04` §5/3–5/9: Cannon's concept of homeostasis concerns maintenance of the values of essential variables within physiological limits, and Ashby quotes Cannon: "constancy is in itself evidence that agencies are acting or ready to act, to maintain this constancy." No theorem attributed.
- **Hypotheses/scope/limits:** physiological review; not a finite automaton/CA formalism; full text not inspected this round.
- **Round-15 relevance:** canonical origin of physiological homeostasis. Round 15 must not present homeostasis as new; a CA operationalization must state its relation to essential variables and limits.

### R15-S02 — Cannon, The Wisdom of the Body
- **Citation/version:** W. B. Cannon, *The Wisdom of the Body*, W. W. Norton, New York (1932); archive.org identifiers `wisdomofbody0000walt`, `wisdomofbody0000walt_l9m6`, etc. (1932/1939/1963 copies), all `access-restricted-item=true`.
- **URL:** https://archive.org/details/wisdomofbody0000walt ; book reviews DOI 10.1097/00000441-193212000-00028 and 10.1126/science.75.1955.640 (Crossref metadata).
- **Read:** Metadata (Crossref metadata HTTP 200; archive.org metadata HTTP 200, lending-restricted; no full text or abstract inspected). Quotes via Direct `R15-S04`.
- **Exact statements used:** bibliographic record only; Cannon's homeostasis and "constancy" quote via `R15-S04`; `R15-S12`/`R15-S20` describe the broader Bernard–Cannon conception of homeostasis as maintenance of the organism.
- **Hypotheses/scope/limits:** physiology monograph; not inspected directly; no formal theorem.
- **Round-15 relevance:** canonical prior for the term/concept and for the broader "maintaining the organism" framing (as distinguished from narrow set-point negative feedback by `R15-S12`/`R15-S20`).

### R15-S03 — Ashby, Principles of the Self-Organizing Dynamic System
- **Citation/version:** W. R. Ashby, *Principles of the Self-Organizing Dynamic System*, The Journal of General Psychology **37**(2):125–128 (1947), DOI 10.1080/00221309.1947.9918144; PMID 20270223.
- **URL:** https://doi.org/10.1080/00221309.1947.9918144
- **Read:** Metadata (Crossref HTTP 200; full text closed; no abstract in Crossref).
- **Exact statements used:** title/venue/pages only; self-organizing/homeostat/ultrastable vocabulary is inspected directly in `R15-S04`, `R15-S05`, `R15-S06`.
- **Hypotheses/scope/limits:** early cybernetics note; not inspected.
- **Round-15 relevance:** prior for "self-organizing dynamic system"; constrains novelty of self-organization terminology. Reading gap.

### R15-S04 — Ashby, Design for a Brain (1954; 2nd ed. 1960)
- **Citation/version:** W. R. Ashby, *Design for a Brain*, Chapman & Hall, London (1954; 2nd ed. 1960), Biodiversity Heritage Library DOI 10.5962/bhl.title.6969 (1954) and Springer DOI 10.1007/978-94-015-1320-3 (1960). Open archive.org OCR copies: `designforabrain` (1954, `ashby-designforbrain00ashb_djvu.txt`, 584,189 bytes) and `designforbrainor00ashb` (1960, `designforbrainor00ashb_djvu.txt`, 684,718 bytes); both metadata HTTP 200 and `_djvu.txt` HTTP 200.
- **URL:** https://archive.org/details/designforabrain ; https://archive.org/details/designforbrainor00ashb ; https://doi.org/10.1007/978-94-015-1320-3
- **Read:** Direct (full OCR text fetched from both open archive.org copies; quotes below are from the 1960 OCR, with section numbers as printed; OCR artefacts noted in square brackets).
- **Exact statements used:**
  - **Essential variables (§3/14):** "That an animal should remain 'alive', certain variables must remain without [within] certain 'physiological' limits. What these variables are, and what the limits, are fixed when the species is fixed."
  - **Stability/thermostat (§4/6–4/7):** "many a thermostat settles down, when close to its resting state, to a regular small oscillation"; "if a thermostat is set at 37° C. and displaced to 40°, we can predict that in the future it will not go outside specified limits".
  - **Homeostasis definition (§5/3):** "I propose the definition that a form of behaviour is adaptive if it maintains the essential variables (S. 3/14) within physiological limits." The same section says "First I shall outline the facts underlying Cannon's concept of 'homeostasis'" and lists: "(1) Each mechanism is 'adapted' to its end. (2) Its end is the maintenance of the values of some essential variables within physiological limits. (3) Almost all the behaviour of an animal's vegetative system is due to such mechanisms." Ashby also quotes Cannon: "constancy is in itself evidence that agencies are acting or ready to act, to maintain this constancy" (§5/9) and remarks that the words "'homeostatic' and 'homeostatically' ... are unfortunate, for they suggest reference to the machine, whereas priority demands that they be used only as derivatives of Cannon's 'homeostasis'" (near §8/2).
  - **Self-rearranging thermostat (§5/14):** "what sort of a thermostat could, if assembled at random, rearrange its own parts to get itself stable for temperature?"
  - **Ultrastable system (Ch. 7):** §7/5 distinguishes a first feedback loop (ordinary sensory input) and a second feedback loop "goes through the essential variables ... and it acts on the parameters S"; §7/8 argues any system that adapts by testing behaviours against effects on essential variables "must have a second feedback formally identical (isomorphic) with that described here"; §7/10–7/11 give the assumptions (essential variables within limits ⇒ S unchanging; outside limits ⇒ S changes always) and conclude by the veto theorem that every whole-system equilibrium has essential variables within limits.
  - **The Homeostat (§8/2–8/3):** four units each carrying a pivoted magnet on a water trough; "That the machine described is ultrastable can be verified by an examination of the correspondences. There are four main variables — the positions of the four magnets ... The relays F correspond to the essential variables, and the physiological limits correspond to the currents ..."; §7/19 notes that any machine "may 'break'".
- **Hypotheses/scope/limits:** general cybernetics of adaptation; continuous four-variable magnet-and-water machine, not a finite CA; OCR is noisy; 2nd-edition pagination differs from 1954; no formal CA theorem.
- **Round-15 relevance:** strongest classical prior for essential variables, homeostatic/adaptive behaviour as maintenance within limits, ultrastability, double feedback through essential variables, the Homeostat, and even the "thermostat rearranging its own parts" question. Any Round-15 minimal-condition theorem or thermostat framing must position against §5/3, §5/14, §7/5–7/11 and §8/2–8/3.

### R15-S05 — Ashby, An Introduction to Cybernetics (1956)
- **Citation/version:** W. R. Ashby, *An Introduction to Cybernetics*, Chapman & Hall, London / John Wiley & Sons, New York (1956), 156 pp.; Biodiversity Heritage Library DOI 10.5962/bhl.title.5851; full-text PDF `https://ashby.info/Ashby-Introduction-to-Cybernetics.pdf` (HTTP 200, 2,023,477 bytes, 156 pages, 613,143 extracted text chars).
- **URL:** https://ashby.info/Ashby-Introduction-to-Cybernetics.pdf ; https://doi.org/10.5962/bhl.title.5851
- **Read:** Direct (fresh full PDF inspected; also audited in Round 14 as `R14-S29` and Round 3 as `R3-S8`; this entry is a Round-15 re-read/citation).
- **Exact statements used:**
  - **Ch. 10, regulation in biological systems:** states `M1, ..., Mk` corresponding to a living organism are those in which "certain essential variables are kept within assigned ('physiological') limits"; the diagram `D → F → E` (disturbance `D`, regulator `F`, essential variables `E`, permissible set `η ⊂ E`).
  - **§10/6:** "Regulation blocks the flow of variety"; the perfect thermostat would keep temperature constant at the desired level; the permissible set `η` has less variety than all possible values of `E`; the thermostatically controlled water-bath is the first inanimate illustration (`E` temperature, `η` = 36–37 °C).
  - **§11/7:** "The law of Requisite Variety says that R's capacity as a regulator cannot exceed R's capacity as a channel of communication"; "only variety in R can force down the variety due to D; variety can destroy variety"; with logarithmic varieties `V_O ≥ V_D − V_R` (as formalized in `R15-S06`), and generalized in §11/9 to `V_O > V_D − log k − log V_R`.
  - **§5/14:** the homeostat as part `A` (four needles) coupled to part `B` (relays/stepping-switches; state count `2 × 25^4 = 781250`, also audited in `R14-S29`), with `B` vetoing all equilibria of `A` except those with needles centred.
- **Hypotheses/scope/limits:** general set-theoretic/entropy cybernetics; no CA lattice; no state-count lower bound; capacity inequality is necessary, not sufficient.
- **Round-15 relevance:** canonical prior for regulation, essential variables, variety, requisite variety, homeostat. Round 15 must state its operational target class and how any claimed minimal condition goes beyond (or instantiates) these inequalities.

### R15-S06 — Ashby, Requisite Variety and its Implications for the Control of Complex Systems (1958)
- **Citation/version:** W. R. Ashby, *Requisite variety and its implications for the control of complex systems*, Cybernetica **1**(2):83–99 (1958); PDF `https://pespmc1.vub.ac.be/books/AshbyReqVar.pdf` (HTTP 200, 298,808 bytes, 13 pages, 36,460 extracted chars; also audited as `R3-S8`).
- **URL:** https://pespmc1.vub.ac.be/books/AshbyReqVar.pdf
- **Read:** Direct (full 13-page PDF inspected).
- **Exact statements used:**
  - **Variety:** "Given a set of elements, its variety is the number of elements that can be distinguished"; "If two observers differ in the distinctions they can make, then they will differ in their estimates of the variety" (observer/representation dependence).
  - **Law:** "if the varieties of D, R, and actual outcomes are respectively Vd, Vr, and Vo then the minimal value of Vo is Vd – Vr. If now Vd is given, Vo's minimum can be lessened only by a corresponding increase in Vr. This is the law of requisite variety." It "demands a certain variety in R"; "R's capacity as a regulator cannot exceed its capacity as a channel for variety." Example: "if D threatens to introduce a variety of 10 bits into the outcomes, and if survival demands that the outcomes be restricted to 2 bits, then at each action R must provide variety of at least 8 bits."
  - **Relation to Shannon:** the law is related to Shannon's theorem 10 on the noise/error removable through a correction channel; `R` as regulator is a channel of communication from `D` to outcomes.
  - **Error-controlled regulator limitation:** "the more successful the regulator, the less will be the range of the error, and therefore the less will be the capacity of the channel from D to R. To go to the extreme: if the regulator is totally successful, the error will be zero unvaryingly, and the regulator will thus be cut off totally from the information ..."; "The error-controlled regulator is thus fundamentally incapable of being 100 percent efficient."
- **Hypotheses/scope/limits:** set-theoretic/communication-capacity argument; no distribution required in the primitive form; no CA construction; necessary condition on variety, not sufficiency or state-count minimality.
- **Round-15 relevance:** exact prior for requisite-variety necessary bounds and the feedback/error-channel trade-off; directly constrains any Round-15 "minimal requisite variety" claim and sensor/actuator accounting.

### R15-S07 — Wiener, Cybernetics (1948) and "Cybernetics" (Scientific American, 1948)
- **Citation/version:** N. Wiener, *Cybernetics: or Control and Communication in the Animal and the Machine*, MIT Press (1948; 2nd ed. 1961); archive.org items `cybernetics00wien`, `cybernetics0000norb`, `cybernetics0000norb_z6w1`, `cyberneticsorcon0000wien_m6e4` are all `access-restricted-item=true`. N. Wiener, *Cybernetics*, Scientific American **179**(5):14–18 (Nov 1948), DOI 10.1038/scientificamerican1148-14 (Crossref metadata HTTP 200; closed).
- **URL:** https://archive.org/details/cybernetics00wien ; https://doi.org/10.1038/scientificamerican1148-14
- **Read:** Metadata (book archive.org metadata HTTP 200 lending-restricted; Sci Am Crossref metadata HTTP 200, no abstract/full text inspected). Cybernetics framing is referred to inside Direct `R15-S26` ("Cybernetics has studied control in systems independently of their substrate (Wiener, 1948)").
- **Exact statements used:** bibliographic records only; no exact definition/theorem quoted from Wiener's own text. The standard attribution "control and communication in the animal and the machine" is from the book title.
- **Hypotheses/scope/limits:** historical cybernetics monograph/article; not inspected this round; reading gap.
- **Round-15 relevance:** canonical prior for cybernetics and feedback/control vocabulary; Round 15 must not present cybernetic regulation, feedback, or homeostasis as new.

### R15-S08 — Powers, Behavior: The Control of Perception (1973)
- **Citation/version:** W. T. Powers, *Behavior: The Control of Perception*, Aldine, Chicago (1973), xiv+296 pp.; archive.org item `behaviorcontrolo0000powe` (1981 printing) has `access-restricted-item=true`; no DOI for the book. Related records inspected via Crossref metadata: W. T. Powers, *Response: Behaviorism and Feedback Control*, Science **181**(4105):1116 (1973), DOI 10.1126/science.181.4105.1116; reviews: R. K. Lindsay, Science **184**(4135):455–457 (1974), DOI 10.1126/science.184.4135.455; W. Stallings, Behavioral Science **19**(6):415–417 (1974), DOI 10.1002/bs.3830190609; A. Kuhn, Contemporary Sociology **4**(3):306 (1975), DOI 10.2307/2063243.
- **URL:** https://archive.org/details/behaviorcontrolo0000powe ; review DOIs above.
- **Read:** Metadata (archive.org metadata HTTP 200 lending-restricted; Crossref review records HTTP 200, no abstracts; full text not inspected; book jacket item `bcp_jacket` inspected as metadata only).
- **Exact statements used:** title/venue/year only; no exact PCT definitions, equations or mechanisms attributed. (Perceptual control theory is named by the book title; the 1973 Science item is a response on behaviorism and feedback control.)
- **Hypotheses/scope/limits:** psychological/cybernetic theory of behaviour as control of perception; not a finite CA model; full text unavailable, so any detailed PCT claim requires re-reading.
- **Round-15 relevance:** named prior block for perceptual control theory and negative-feedback control of perception. Round 15 must not claim novelty for "behaviour/regulation as control of a sensed variable"; detailed comparison is conditional on reading Powers' text.

### R15-S09 — von Foerster, On Self-Organizing Systems and Their Environments (1960)
- **Citation/version:** H. von Foerster, *On Self-Organizing Systems and Their Environments*, in M. C. Yovits & S. Cameron (eds.), *Self-Organizing Systems: Proceedings of an Interdisciplinary Conference (5–6 May 1959)*, Pergamon Press, Oxford/London/New York/Paris (1960), pp. 31–50; archive.org item `SelfOrganizingSystems` (open; no access restriction), `_djvu.txt` HTTP 200 (695,215 bytes).
- **URL:** https://archive.org/details/SelfOrganizingSystems
- **Read:** Direct (full volume OCR fetched; von Foerster paper text read at char offsets ~70,548–110,000 of the volume OCR).
- **Exact statements used:**
  - Opening thesis: "There are no such things as self-organizing systems!" — followed by the argument that self-organization must be defined relative to an environment.
  - "Since you have undoubtedly observed that in my philosophy about self-organizing systems the environment of such systems is a conditio sine qua non I am first of all obliged to show in which sense we may talk about the existence of such an environment."
  - Discusses entropy `H_m`, relative change `dH_m/dt < 0`, and the two clues "order from order" (Schrödinger) and "order from noise", both requiring cooperation of the environment/system.
- **Hypotheses/scope/limits:** cybernetic/thermodynamic argument about self-organizing systems and observer-selected environments; not a finite CA; no exact repair/regulation theorem.
- **Round-15 relevance:** strong prior that "self-organizing system" is environment-relative and observer-relative; directly constrains exogenous/endogenous separation and background/environment declarations. Upgrades Round-14 `R14-S41` from metadata to Direct (same work).

### R15-S10 — Pask, The Natural History of Networks (1960)
- **Citation/version:** G. Pask, *The Natural History of Networks*, in M. C. Yovits & S. Cameron (eds.), *Self-Organizing Systems*, Pergamon Press (1960), pp. 232–262; archive.org item `SelfOrganizingSystems` (open), volume `_djvu.txt` HTTP 200.
- **URL:** https://archive.org/details/SelfOrganizingSystems
- **Read:** Direct (volume OCR read around the paper beginning at char ~511,000).
- **Exact statements used:**
  - Contention: "if an observer wishes to use any self-organizing potentialities the network may have, then he must look at the network as though he were a natural historian"; a "network" is "any set of interconnected and measurably active physical entities"; examples include a marsh, a colony of microorganisms, a research team and a man.
  - The natural historian "is unable to say where these behavioral characteristics reside in the network or how they are manifest, but questions of this kind are probably meaningless in the self-organizing context"; behavioural characteristics are "firmly related to topological parameters of the network".
  - Discusses "Ashby's gadget" and blind/systematic vs random search; cites von Foerster and McCulloch.
- **Hypotheses/scope/limits:** cybernetic/descriptive theory of networks; no finite CA model or exact certificate; observer-relative framing.
- **Round-15 relevance:** prior for self-organizing networks, observer-dependent organization and Pask's cybernetics; constrains novelty of "organization" and "network self-organization" framings. Direct upgrade of the Round-14 `R14-S42`/`R14-S43` Pask metadata gaps (though Pask 1961 and Pask–von Foerster 1960 remain metadata/unverified).

### R15-S11 — Goldman, Further Consideration of Cybernetic Aspects of Homeostasis (1960)
- **Citation/version:** S. Goldman, *Further Consideration of Cybernetic Aspects of Homeostasis*, in M. C. Yovits & S. Cameron (eds.), *Self-Organizing Systems*, Pergamon Press (1960), pp. 108–122; archive.org item `SelfOrganizingSystems` (open), volume `_djvu.txt` HTTP 200.
- **URL:** https://archive.org/details/SelfOrganizingSystems
- **Read:** Direct (volume OCR read around char ~228,000).
- **Exact statements used:**
  - Footnote definition: "The maintenance of a prescribed internal environment in the body of an organism, in spite of wide fluctuations in its activity and in its external environment, is called 'homeostasis'."
  - "a concept which is not as widely appreciated in biological circles as it should be is that proportional, derivative and integral controls may all be used in homeostasis"; illustrated by the blood-glucose control system with six information lines (`AC(+)`, `AC(-)`, derivative and integral signals) to organs including adrenal medulla, pancreas, fat depot, protein storage.
  - Notes the earlier report "Cybernetic Aspects of Homeostasis" (Syracuse University Research Institute Report No. EE494-581T1, Jan 1958) and a chapter in *Mineral Metabolism* (Academic Press, 1960).
- **Hypotheses/scope/limits:** classical control theory/information theory applied to physiological homeostasis; no CA; no finite theorem.
- **Round-15 relevance:** strong prior for P/D/I feedback decomposition of homeostasis and for exogenous fluctuations vs internal regulation; constrains any Round-15 claim of a new feedback/control decomposition.

### R15-S12 — Bechtel & Bich, Rediscovering Bernard and Cannon: Restoring the Broader Vision of Homeostasis Eclipsed by the Cyberneticists (2024)
- **Citation/version:** W. Bechtel & L. Bich, *Rediscovering Bernard and Cannon: Restoring the Broader Vision of Homeostasis Eclipsed by the Cyberneticists*, Philosophy of Science **92**(3):584–605 (2025; first published online 12 Dec 2024), DOI 10.1017/psa.2024.72; open-access Cambridge Core PDF (HTTP 200, 1,122,845 bytes, 22 pages, 76,771 extracted chars).
- **URL:** https://doi.org/10.1017/psa.2024.72
- **Read:** Direct (full 22-page Cambridge OA PDF inspected).
- **Exact statements used:**
  - Abstract: critics of homeostasis "target a much narrower understanding of homeostasis put forward by the cyberneticists and ... Bernard and Cannon embraced a far broader understanding".
  - "the popular textbook characterization of homeostasis ... stems not from Cannon but from the cyberneticists. On this view, organisms employ negative feedback control mechanisms to maintain critical physiological variables at constant values. Like the familiar thermostat, these mechanisms are characterized by setpoints that specify the value to be maintained."
  - "What was crucial to Bernard and Cannon was a focus on the maintenance of the organism as the goal of physiological regulation"; they analyse experimental/theoretical thermoregulation and advance a framework "in which regulation is viewed from the perspective of maintaining the organism".
- **Hypotheses/scope/limits:** philosophy/history of physiology; not a formal model or CA; argues about interpretation of homeostasis, not a computational theorem.
- **Round-15 relevance:** crucial positioning: (i) thermostat/set-point negative feedback is a narrow cybernetic reading, not the whole of Cannon's homeostasis; (ii) Round 15 should declare whether its target class is set-point maintenance, organization maintenance, or a specific finite-state regulation criterion, and avoid conflating them.

### R15-S13 — Bich, Mossio, Ruiz-Mirazo, Moreno, Biological regulation: controlling the system from within (2015)
- **Citation/version:** L. Bich, M. Mossio, K. Ruiz-Mirazo, A. Moreno, *Biological regulation: controlling the system from within*, Biology & Philosophy **31**(2):237–265 (2016; online 2015), DOI 10.1007/s10539-015-9497-8.
- **URL:** https://doi.org/10.1007/s10539-015-9497-8 ; Unpaywall OA locations: `https://hal.science/hal-01185296v1/file/Regulation_web.pdf` (Anubis challenge HTML, 12,571 bytes), `http://hdl.handle.net/10261/418162` (CSIC landing HTTP 200, no bitstream exposed), `http://hdl.handle.net/10810/74969` (now HTTP 404).
- **Read:** Metadata (Crossref HTTP 200; no abstract in Crossref; HAL/CSIC full text not obtained).
- **Exact statements used:** title/venue/pages only. No exact definitions or claims attributed beyond the title "controlling the system from within" (a signal that endogenous internal control is the paper's topic). Related framework content is inspected directly in `R15-S14` and abstract-level in `R15-S21`.
- **Hypotheses/scope/limits:** philosophy of biology/organizational account of biological regulation; full text not inspected this round.
- **Round-15 relevance:** named prior block for biological regulation as internal/endogenous control (vs external control) and for the organizational/closure tradition; reading gap.

### R15-S14 — Bich, Mossio, Soto, Glycemia Regulation: From Feedback Loops to Organizational Closure (2020)
- **Citation/version:** L. Bich, M. Mossio, A. M. Soto, *Glycemia Regulation: From Feedback Loops to Organizational Closure*, Frontiers in Physiology **11**:69 (18 Feb 2020), DOI 10.3389/fphys.2020.00069; open-access Frontiers PDF (HTTP 200, 1,179,634 bytes, 13 pages, 84,412 extracted chars).
- **URL:** https://doi.org/10.3389/fphys.2020.00069
- **Read:** Direct (full 13-page PDF inspected).
- **Exact statements used:**
  - Abstract: "we put forward a different, organicist perspective on the endocrine regulation of glycaemia, by relying on the pivotal concept of closure of constraints. From this perspective, biological systems are understood as organized ones, which means that they are constituted of a set of mutually dependent functional structures acting as constraints, whose maintenance depends on their reciprocal interactions. Closure refers specifically to the mutual dependence among functional constraints in an organism."
  - "when compared to feedback loops, organizational closure can generate much richer descriptions of the processes and constraints at play in the metabolism and regulation of glycaemia, by making explicit the different hierarchical orders involved."
- **Hypotheses/scope/limits:** conceptual analysis of physiological regulation; not a finite-state/CA model; offers a framework, not an exact finite certificate.
- **Round-15 relevance:** prior for organizational closure/closure of constraints as an alternative/complement to feedback loops, and for hierarchical endogenous regulation. Round 15 must distinguish any closed-loop feedback criterion from closure-of-constraints and state which it operationalizes.

### R15-S15 — Weinberger, Homeostasis and causal control (2026)
- **Citation/version:** N. Weinberger, *Homeostasis and causal control*, Biology & Philosophy **41**(2) (2026), DOI 10.1007/s10539-026-10018-8.
- **URL:** https://doi.org/10.1007/s10539-026-10018-8 ; philsci preprint `https://philsci-archive.pitt.edu/25288/...` returned a "Please enable JavaScript" page (6,705 bytes); Springer PDF returned a 3,038-byte challenge HTML.
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text not obtained).
- **Exact statements used (abstract):** "Homeostasis is a core biological concept concerning the way organisms maintain quantities within a given range. Mathematical models of homeostasis build on mechanisms for feedback control from engineering. The concept of control also figures centrally in causal analysis, where it is typically linked to interventions. This paper uses dynamic causal models (Iwasaki and Simon, 1994) to bridge these three domains, leading to the correction ..." (abstract truncated in Crossref at the ellipsis).
- **Hypotheses/scope/limits:** philosophy of biology/causal modelling; dynamic causal models; no CA construction.
- **Round-15 relevance:** prior for linking homeostasis, engineering feedback control and interventionist causal control; constrains any Round-15 claim of a new causal-control account for homeostasis. Exact correction/claims require full-text access.

### R15-S16 — Fliess & Join, Dynamic compensation and homeostasis: a feedback control perspective (2018)
- **Citation/version:** M. Fliess & C. Join, *Dynamic compensation and homeostasis: a feedback control perspective*, bioRxiv preprint (2018), DOI 10.1101/251298.
- **URL:** https://doi.org/10.1101/251298 ; bioRxiv full PDF returned HTTP 429.
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text not obtained).
- **Exact statements used (abstract):** "'Dynamic compensation' is a robustness property where a perturbed biological circuit maintains a suitable output [Karin O., Swisa A., Glaser B., Dor Y., Alon U. (2016) ...]. In spite of several attempts, no fully convincing analysis seems now to be on hand. This communication suggests an explanation via 'model-free control' and the corresponding 'intelligent' controllers ..."
- **Hypotheses/scope/limits:** control-theoretic preprint; not CA; no exact finite-state model in abstract.
- **Round-15 relevance:** prior for control-theoretic homeostasis/dynamic compensation and robustness; constrains novelty of robust homeostatic compensation claims.

### R15-S17 — Karin, Swisa, Glaser, Dor, Alon, Dynamical compensation in physiological circuits (2016)
- **Citation/version:** O. Karin, A. Swisa, B. Glaser, Y. Dor, U. Alon, *Dynamical compensation in physiological circuits*, Molecular Systems Biology **12**(11):886 (2016), DOI 10.15252/msb.20167216.
- **URL:** https://doi.org/10.15252/msb.20167216 ; Springer/PMC PDF endpoints blocked (3,038-byte challenge / PMC challenge).
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text not obtained).
- **Exact statements used (abstract):** "Biological systems can maintain constant steady-state output despite variation in biochemical parameters, a property known as exact adaptation. Exact adaptation is achieved using integral feedback ... Here, we present a design principle that provides the desired robustness, which we call dynamical compensation (DC). We present a class of circuits that show DC by means of a nonlinear feedback loop in which the regulated variable controls the functional mass of the controlling endocrine or neuronal tissue. This mechanism applies to the control of blood glucose by insulin and explains several experimental observations on insulin resistance."
- **Hypotheses/scope/limits:** biochemical/physiological circuit design; ODE models, not CA; abstract inspected.
- **Round-15 relevance:** strong prior for endogenous integral-feedback robustness and parameter-fluctuation compensation in homeostasis; any Round-15 "environmental fluctuation persistence" or "internal-state-conditioned compensation" must position against integral feedback/dynamical compensation.

### R15-S18 — Schneck, Feedback control and the concept of homeostasis (1987)
- **Citation/version:** D. J. Schneck, *Feedback control and the concept of homeostasis*, Mathematical Modelling **9**(12):889–898 (1987), DOI 10.1016/0270-0255(87)90007-8.
- **URL:** https://doi.org/10.1016/0270-0255(87)90007-8 ; ScienceDirect PDF HTTP 403.
- **Read:** Metadata (Crossref HTTP 200; no abstract; full text closed).
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** control-theory modelling of homeostasis; not inspected.
- **Round-15 relevance:** prior for feedback-control formulation of homeostasis; reading gap.

### R15-S19 — Northrop, Endogenous and Exogenous Regulation and Control of Physiological Systems (2020)
- **Citation/version:** R. B. Northrop, *Endogenous and Exogenous Regulation and Control of Physiological Systems*, CRC Press (2020; first ed. 2000), DOI 10.1201/9781003069362.
- **URL:** https://doi.org/10.1201/9781003069362
- **Read:** Metadata (Crossref HTTP 200; no abstract; book closed).
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** biomedical control-systems textbook; not inspected.
- **Round-15 relevance:** prior explicit use of the endogenous/exogenous regulation-and-control distinction in physiology; Round 15's endogenous-vs-externally-imposed separation is therefore terminologically prior (though exact finite CA certificates may be new). Reading gap.

### R15-S20 — Bechtel & Bich, Situating homeostasis in organisms: maintaining organization through time (2024)
- **Citation/version:** W. Bechtel & L. Bich, *Situating homeostasis in organisms: maintaining organization through time*, The Journal of Physiology **602**(22):6003–6020 (2024), DOI 10.1113/jp286883.
- **URL:** https://doi.org/10.1113/jp286883 ; philsci/Wiley/HAL full texts blocked (6,705-byte JS page / 403 / Anubis challenge).
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text not obtained).
- **Exact statements used (abstract):** "many of the criticisms actually target the more restrictive account of homeostasis advanced by the cyberneticists. What was crucial to Bernard and Cannon was a focus on the maintenance of the organism as the goal of physiological regulation. We analyse how Bernard's and Cannon's broad conception ... was narrowed to negative feedback, characterized in terms of setpoints, by the cyberneticists ... To integrate the insights ... we advance a framework in which regulation is viewed from the perspective of maintaining the organism."
- **Hypotheses/scope/limits:** philosophy/physiology of homeostasis; thermoregulation case; no CA model.
- **Round-15 relevance:** parallel to `R15-S12`; constrains set-point/thermostat framing and supports declaring "maintaining organization through time" vs "fixed set point" as distinct target classes.

### R15-S21 — Bich & Bechtel, Mechanism, autonomy and biological explanation (2021)
- **Citation/version:** L. Bich & W. Bechtel, *Mechanism, autonomy and biological explanation*, Biology & Philosophy **36**(6) (2021), DOI 10.1007/s10539-021-09829-8.
- **URL:** https://doi.org/10.1007/s10539-021-09829-8 ; HAL/PhilPapers full texts blocked (Anubis / 403).
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text not obtained).
- **Exact statements used (abstract):** new mechanists vs autonomy approach; "the new mechanistic framework can gain by taking into account what happens outside individual mechanisms, while the autonomy approach can ground itself in biological research into how the actual components constituting an autonomous system interact ..."; three developments provide a bridge: "(1) a framework of work and constraints, (2) a conception of function grounded in the organization of an autonomous system, and (3) a focus on control."
- **Hypotheses/scope/limits:** philosophy of biology; conceptual integration, no CA theorem.
- **Round-15 relevance:** prior for mechanistic autonomy/control accounts of self-maintenance and regulation; constrains "mechanism/minimal conditions" novelty.

### R15-S22 — Koyama, Hosomi, Yoshiya, Editorial: Body temperature homeostasis: the biological thermostat (2024)
- **Citation/version:** Y. Koyama, S. Hosomi, K. Yoshiya, *Editorial: Body temperature homeostasis: the biological thermostat*, Frontiers in Neuroscience **18**:1527270 (28 Nov 2024), DOI 10.3389/fnins.2024.1527270; open-access Frontiers PDF (HTTP 200, 97,073 bytes, 3 pages, 10,606 extracted chars).
- **URL:** https://doi.org/10.3389/fnins.2024.1527270
- **Read:** Direct (full 3-page editorial PDF inspected).
- **Exact statements used:** "In humans, as a homothermal species, body temperature is regulated around 37°C. Even at rest, organs like muscles, liver, brain, heart, and kidneys continuously generate heat. To maintain body temperature homeostasis, the body disperses excess heat to the environment ... we adapt to environmental temperature shifts, with the nervous system acting as 'the biological thermostat.'"
- **Hypotheses/scope/limits:** editorial on body-temperature homeostasis; no CA; not a formal theorem.
- **Round-15 relevance:** direct evidence that the thermostat metaphor ("the biological thermostat") is prior and standard in physiology; any literal "first thermostat" priority claim is untenable.

### R15-S23 — Bartlett & Bullock, A Precarious Existence: Thermal Homeostasis of Simple Dissipative Structures (2016)
- **Citation/version:** S. Bartlett & S. Bullock, *A Precarious Existence: Thermal Homeostasis of Simple Dissipative Structures*, Proceedings of the Artificial Life Conference 2016 (ALIFE XV), MIT Press, DOI 10.1162/978-0-262-33936-0-ch097.
- **URL:** https://doi.org/10.1162/978-0-262-33936-0-ch097 ; MIT Press endpoint HTTP 403.
- **Read:** Metadata (Crossref HTTP 200; no abstract in Crossref; full text closed).
- **Exact statements used:** title/venue only; no exact claims attributed.
- **Hypotheses/scope/limits:** ALIFE model of dissipative structures; not inspected.
- **Round-15 relevance:** prior ALIFE work framing thermal homeostasis in simple dissipative structures; reading gap.

---

## Topic 2 — Good-regulator theorem, requisite variety, internal models and algorithmic regulation

### R15-S24 — Conant & Ashby, Every Good Regulator of a System Must Be a Model of That System (1970)
- **Citation/version:** R. C. Conant & W. R. Ashby, *Every good regulator of a system must be a model of that system*, International Journal of Systems Science **1**(2):89–97 (1970), DOI 10.1080/00207727008920220; primary PDF `https://pespmc1.vub.ac.be/books/Conant_Ashby.pdf` (HTTP 200, 194,997 bytes, 10 pages, 24,575 extracted chars; also audited as `R3-S9`).
- **URL:** https://pespmc1.vub.ac.be/books/Conant_Ashby.pdf ; https://doi.org/10.1080/00207727008920220
- **Read:** Direct (full 10-page PDF text inspected).
- **Exact statements used:**
  - Abstract: "any regulator that is maximally both successful and simple must be isomorphic with the system being regulated. (The exact assumptions are given.) Making a model is thus necessary."
  - Model: sets `R` (regulator events), `S` (reguland events), `Z` (outcomes) and mapping `ψ: R × S → Z`; `p(S)` is assumed to exist and be fixed; regulator behaviour is a conditional distribution `p(R|S)`; a regulator is optimal when `H(Z)` is minimal.
  - **Theorem:** "The simplest optimal regulator R of a reguland S produces events R which are related to the events S by a mapping h: S → R." Restated: "the best regulator ... is a model of that system in the sense that the regulator's actions are merely the system's actions as seen through a mapping h"; isomorphism form `h(ρ(i)) = σ(i)` for all `i` where `ρ` and `σ` are mappings imposed by `R` and `S` on their common input `I`.
  - **Lemma/proof:** for every `s_j ∈ S`, the set `{r_i : p(r_i|s_j) > 0}` maps under `ψ` to a single `z_k` (otherwise varying `p(r|s_j)` would reduce `H(Z)`); selecting one such `r_i` per `s_j` yields a deterministic `p(R|S) ∈ {0,1}`, i.e. a mapping `h`. Proof assumes each optimal `p(R|S)` yields the same unique `p(Z)` ("without affecting it in any essential way"); `p(S)` constant can be weakened to slowly varying (time-varying model).
  - Comments: theorem leaves open equally successful but "unnecessarily complex" optimal regulators; "the search for the best regulator is essentially a search among the mappings from S into R"; proof avoids mention of inputs to `R` and `S`; earlier in the paper "good regulator" is formalized via mappings `φ:D→S`, `ρ:D→R`, `ψ:R×S→Z` (R related to S so their interaction lies in goal `G` for all `D`; the archived PDF's composed-set formula is OCR-garbled — see `R3-S9` for the audited reading).
- **Hypotheses/scope/limits:** finite sets; fixed `p(S)`; unique optimal `p(Z)` assumption; one-shot mapping `h` from `S` to `R`, not a minimum-state realization, not a predictive/causal-state theorem, `h` need not be injective/isomorphism; no dynamics/time beyond the static formulation.
- **Round-15 relevance:** exact primary-source basis for the "good regulator must be a model" slogan and its limits. Round-15 minimal-condition/requisite-variety claims must not overstate the theorem as a state-count or CA-dynamics theorem.

### R15-S25 — Eykhoff, "Every good regulator of a system must be a model of that system" (1994)
- **Citation/version:** P. Eykhoff, *"Every good regulator of a system must be a model of that system"*, Modeling, Identification and Control **15**(3):135–139 (1994), DOI 10.4173/mic.1994.3.2; open PDF `https://www.mic-journal.no/PDF/1994/MIC-1994-3-2.pdf` (HTTP 200, 533,219 bytes, 5 pages; text layer contains only the DOI, so pages 1–5 were rendered to PNG at 140 dpi; pages 1–2 were visually inspected).
- **URL:** https://www.mic-journal.no/PDF/1994/MIC-1994-3-2.pdf ; https://doi.org/10.4173/mic.1994.3.2
- **Read:** Direct (scanned PDF; pages 1–2 visually inspected; pages 3–5 not read).
- **Exact statements used:**
  - Title in quotation marks is "identical to that of a paper by Conant and Ashby (1970)"; Eykhoff comments the paper received "far (too) little attention" and that the control-engineering community responded sluggishly.
  - Section 2 "The essence of feedback": block-diagram substitution sequence `a,b,c,d` with process `H_P` and model `H_M`; "It is clear that for the case H_M = H_P the process acts as its own model, i.e. no separate model is needed!"; similar lines "hold for other control schemes like disturbance compensation by feed forward, disturbance compensation by feed back, and predictor control of a process with time delay."
  - Section 3 lists "various 'optimal' control schemes" (minimum variance, dead beat, min. integral with input constraints, time-optimal, linear quadratic) and asks whether their controllers explicitly or implicitly use a model.
- **Hypotheses/scope/limits:** commentary on control engineering/internal model interpretations; not a new theorem; scanned OCR unavailable so exact wording beyond inspected pages not verified.
- **Round-15 relevance:** prior commentary that optimal control schemes embody models; constrains novelty of "model-based regulation" and internal-model framing in control.

### R15-S26 — Gershenson, Requisite Variety, Autopoiesis, and Self-organization (2014)
- **Citation/version:** C. Gershenson, *Requisite Variety, Autopoiesis, and Self-organization*, arXiv:1409.7475v2 (26 Sep 2014), 8 pp.; arXiv PDF HTTP 200, 126,264 bytes, 8 pages, 22,884 extracted chars.
- **URL:** https://arxiv.org/abs/1409.7475
- **Read:** Direct (full 8-page arXiv PDF inspected).
- **Exact statements used:**
  - Abstract: "Ashby's law of requisite variety states that a controller must have at least as much variety (complexity) as the controlled. Maturana and Varela proposed autopoiesis (self-production) to define living systems. Living systems also require to fulfill the law of requisite variety. A measure of autopoiesis has been proposed as the ratio between the complexity of a system and the complexity of its environment. Self-organization can be used as a concept to guide the design of systems towards higher values of autopoiesis ..."
  - Introduction attributes cybernetics to Wiener (1948) and the study of control independent of substrate; discusses interactions, novel information and computational irreducibility (Wolfram 2002).
- **Hypotheses/scope/limits:** conceptual/complexity-science synthesis; measure proposed as ratio; not an exact finite CA theorem or repair/uptake certificate.
- **Round-15 relevance:** prior linking requisite variety and autopoiesis; constrains novelty of any "autopoiesis/requisite variety" synthesis and warns about scalar metrics.

### R15-S27 — Siegenfeld & Bar-Yam, A Formal Definition of Scale-Dependent Complexity and the Multi-Scale Law of Requisite Variety (2025)
- **Citation/version:** A. F. Siegenfeld & Y. Bar-Yam, *A Formal Definition of Scale-Dependent Complexity and the Multi-Scale Law of Requisite Variety*, Entropy **27**(8):835 (6 Aug 2025), DOI 10.3390/e27080835; open-access MDPI PDF (HTTP 200, 1,577,473 bytes, 19 pages, 59,867 extracted chars).
- **URL:** https://doi.org/10.3390/e27080835
- **Read:** Direct (full 19-page PDF inspected; abstract/introduction/results framing).
- **Exact statements used:**
  - Abstract: "Ashby's law of requisite variety allows a comparison of systems with their environments, providing a necessary (but not sufficient) condition for system efficacy: A system must possess at least as much complexity as any set of environmental behaviors that require distinct responses from the system."
  - Defines a class of scale-dependent complexity profiles satisfying a multi-scale law of requisite variety and a sum rule reflecting a tradeoff between smaller- and larger-scale degrees of freedom; extends to subdivided systems and continua.
- **Hypotheses/scope/limits:** information-theoretic/complexity formalism; necessary not sufficient; not CA-specific.
- **Round-15 relevance:** explicit prior that requisite variety is a necessary, not sufficient, condition and is scale/description dependent. Any Round-15 minimal-condition claim must state exactly what extra conditions (beyond variety) it proves.

### R15-S28 — Boyd, Mandal, Crutchfield, Leveraging Environmental Correlations: The Thermodynamics of Requisite Variety (2016)
- **Citation/version:** A. B. Boyd, D. Mandal, J. P. Crutchfield, *Leveraging Environmental Correlations: The Thermodynamics of Requisite Variety*, arXiv:1609.05353v1 (20 Sep 2016), 19 pp.; arXiv PDF HTTP 200, 1,339,441 bytes, 19 pages, 80,812 extracted chars; journal version Journal of Statistical Physics **167**:1555–1585 (2017), DOI 10.1007/s10955-017-1776-0 (Crossref metadata).
- **URL:** https://arxiv.org/abs/1609.05353
- **Read:** Direct (full 19-page arXiv PDF inspected; abstract/introduction).
- **Exact statements used:**
  - Abstract: requisite variety "is the set of detectable, accessible, and controllable states in its environment"; analyses information ratchets as memoryful communication channels; "a ratchet must have memory to most effectively leverage structure and correlation in its environment"; "to optimally harvest work a ratchet's memory must reflect the input generator's memory"; "finite-state, optimal ratchets are unable to reach these bounds"; infinite-state ratchets can go beyond using their own infinite negentropy.
- **Hypotheses/scope/limits:** stochastic thermodynamics/communication channels; not CA homeostasis; bounds are information-thermodynamic.
- **Round-15 relevance:** strong prior that environmental fluctuations/correlations and regulator memory are coupled and that finite-state regulators face bounds; constrains novelty of "fluctuation persistence requires memory" claims.

### R15-S29 — Virgo, Biehl, Baltieri, Capucci, A "Good Regulator Theorem" for Embodied Agents (2025)
- **Citation/version:** N. Virgo, M. Biehl, M. Baltieri, M. Capucci, *A "Good Regulator Theorem" for Embodied Agents*, arXiv:2508.06326v2 (21 Aug 2025), 10 pp.; ALIFE 2025 DOI 10.1162/isal.a.874; arXiv PDF HTTP 200, 1,051,832 bytes, 10 pages, 52,468 extracted chars.
- **URL:** https://arxiv.org/abs/2508.06326 ; https://doi.org/10.1162/isal.a.874
- **Read:** Direct (full 10-page arXiv PDF inspected).
- **Exact statements used:**
  - Abstract: "Conant and Ashby claimed that 'every good regulator of a system must be a model of that system.' Artificial Life has produced many examples of systems that perform tasks with apparently no model in sight; these suggest Conant and Ashby's theorem doesn't easily generalise beyond its restricted setup. ... whenever an agent is able to perform a regulation task, it is possible for an observer to interpret it as having 'beliefs' about its environment, which it 'updates' in response to sensory input. ... the observer plays an essential role in the theory: models are not a mere property of the system but are imposed on it from outside."
  - "Our theorem holds regardless of whether the system is regulating its environment in a classic control theory setup, or whether it's regulating its own internal state; the model is of its environment either way. The model might be trivial, however, and this is how the apparent counterexamples are resolved."
  - Formal setup: Moore machine `(X, r:X→A, u:X×S→X)`, Mealy environment `(Z, f:Z×A→Z×S)`, coupled system; definitions of regulation/good set; forward-closed set `R ⊆ X×Y`; Lemma 3.2 (forward-closed `R` iff `ψ(x) := {y : (x,y)∈R}` is a consistent belief map); Theorem 3.4 (every good regulator has a model, possibly trivial); "every system that is a good regulator of itself, must have a model of its environment" (informal corollary).
- **Hypotheses/scope/limits:** discrete-time possibilistic Moore/Mealy machines; observer-relative interpretation; model may be trivial; not a state-count or CA theorem; no guarantee of nontrivial internal dynamics.
- **Round-15 relevance:** strongest modern formal prior for good-regulator/minimal-conditions claims; any Round-15 minimal-condition theorem must position against Theorem 3.4 and its observer-relative, possibly-trivial model interpretation.

### R15-S30 — Baltieri, Biehl, Capucci, Virgo, A Bayesian Interpretation of the Internal Model Principle (2025)
- **Citation/version:** M. Baltieri, M. Biehl, M. Capucci, N. Virgo, *A Bayesian Interpretation of the Internal Model Principle*, arXiv:2503.00511v2 (19 Apr 2025), 14 pp.; arXiv PDF HTTP 200, 333,989 bytes, 14 pages, 71,624 extracted chars.
- **URL:** https://arxiv.org/abs/2503.00511
- **Read:** Direct (full 14-page arXiv PDF inspected; abstract/introduction).
- **Exact statements used:**
  - Abstract: reviews the internal model principle; "if a system (a controller) can regulate against a class of external inputs (from the environment), it is because the system contains a model of the system causing these inputs, which can be used to generate signals counteracting them"; presents a precise formulation using categorical systems theory; formal definition of "model" generalising IMP; shows it can be seen as a special case of possibilistic Bayesian filtering.
  - Introduction: "A classic slogan in cybernetics states that 'every good regulator of a system must be a model of that system' [1]. This idea, a relative of the 'law of requisite variety' ..."
- **Hypotheses/scope/limits:** categorical/control-theoretic formalization; not CA; no finite-realization theorem for ECA.
- **Round-15 relevance:** prior for formal model/regulator notions and internal-model principle; constrains novelty of "internal model" or "observer-relative model" arguments.

### R15-S31 — Ruffini, The Good Algorithmic Regulator Theorem: Model It, Transmit It, or Leave It in the World (2026)
- **Citation/version:** G. Ruffini, *The Good Algorithmic Regulator Theorem: Model It, Transmit It, or Leave It in the World*, Entropy **28**(11):1182 (26 Oct 2026), DOI 10.3390/e28111182; arXiv/MDPI open-access PDF (HTTP 200, 3,850,403 bytes, 47 pages, 162,613 extracted chars).
- **URL:** https://doi.org/10.3390/e28111182
- **Read:** Direct (full 47-page PDF text inspected; abstract/introduction/theorem statements).
- **Exact statements used:**
  - Abstract: "Regulation can make a system's behavior much simpler despite changing disturbances. We show when this simplification requires the regulator to contain a model of its world. ... The Good Algorithmic Regulator Theorem bounds their difference in prefix Kolmogorov complexity by the information initially shared between the world and the regulator, plus a counterfactual residual, up to logarithmic coding overhead. The residual is the additional description needed to reconstruct the uncontrolled output from the regulated output and the initial regulator. An information-conserving realization explains where the suppressed information can reside: in the regulator, its actions, or elsewhere in the world."
  - "Conant and Ashby's good regulator theorem identifies a model relation for the simplest optimal regulator in its setting"; Ashby's law of requisite variety "bounds that reduction by the regulator's own variety".
  - Theorem 1 bounds the gap by initially shared information plus sufficient episode records; Corollary 1 initial-information bound; residual form Eq. (16)/data processing.
- **Hypotheses/scope/limits:** algorithmic information theory/prefix Kolmogorov complexity; deterministic finite records and horizons; not CA; model content is descriptive/initial shared information, not state-count minimality.
- **Round-15 relevance:** recent strong prior for "regulation implies model content" in algorithmic terms and for counterfactual residual/information accounting; constrains novelty of information-cost claims and model-content arguments.

### R15-S32 — Zhuravlev, Verifying Good Regulator Conditions for Hypergraph Observers (2026)
- **Citation/version:** M. Zhuravlev, *Verifying Good Regulator Conditions for Hypergraph Observers: Natural Gradient Learning from Causal Invariance via Established Theorems*, arXiv:2603.09067v1 (10 Mar 2026), 19 pp.; arXiv PDF HTTP 200, 455,928 bytes, 19 pages, 43,768 extracted chars.
- **URL:** https://arxiv.org/abs/2603.09067
- **Read:** Direct (full 19-page arXiv PDF inspected; abstract/introduction).
- **Exact statements used:**
  - Abstract: "We verify that persistent observers in causally invariant hypergraph substrates satisfy the conditions of the Conant-Ashby Good Regulator Theorem ... Applying a modern reformulation of the Conant-Ashby theorem (Virgo et al. 2025), we demonstrate that hypergraph observers satisfy Good Regulator conditions, requiring them to maintain internal models. ... However, three alternative convergence models ... do not reproduce this result (Theorem 7.5), so this prediction is strongly model-dependent."
- **Hypotheses/scope/limits:** cosmological/hypergraph physics application; preprint; not CA; theorem application, not a new regulator theorem.
- **Round-15 relevance:** shows that applying good-regulator machinery to novel substrates (hypergraphs/cosmology) is already being done, and that persistent-observer/regulator language reaches cosmological substrates; a literal "first thermostat in the universe" priority claim is not defensible.

### R15-S33 — Moulin, Self-Programming Machines (II): Network of Self-Programming Machines Driving an Ashby Homeostat (2003)
- **Citation/version:** J.-F. Moulin, *Self-Programming Machines (II): Network of Self-Programming Machines Driving an Ashby Homeostat*, Acta Biotheoretica **51**(4):265–276 (2003), DOI 10.1023/b:acbi.0000003983.86071.a0.
- **URL:** https://doi.org/10.1023/b:acbi.0000003983.86071.a0
- **Read:** Metadata (Crossref HTTP 200; no abstract; full text closed).
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** formal/self-programming machine network; not inspected.
- **Round-15 relevance:** prior that Ashby's homeostat has been formally modelled/extended in machine networks; reading gap.

### R15-S34 — Battle, Ashby's Mobile Homeostat (2015)
- **Citation/version:** S. Battle, *Ashby's Mobile Homeostat*, in *Artificial Life and Intelligent Agents*, Communications in Computer and Information Science **519**:110–123 (2015), DOI 10.1007/978-3-319-18084-7_9.
- **URL:** https://doi.org/10.1007/978-3-319-18084-7_9 ; UWE repository output HTTP 403.
- **Read:** Metadata (Crossref HTTP 200; no abstract; full text not obtained).
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** ALIFE/robotics homeostat model; not inspected.
- **Round-15 relevance:** prior modern reconstruction of Ashby's homeostat; reading gap.

---

## Topic 3 — Autopoiesis, organizational closure, autopoietic automata and CA models

### R15-S35 — Varela, Maturana, Uribe, Autopoiesis: the organization of living systems, its characterization and a model (1974)
- **Citation/version:** F. G. Varela, H. R. Maturana, R. Uribe, *Autopoiesis: the organization of living systems, its characterization and a model*, BioSystems **5**(4):187–196 (1974), DOI 10.1016/0303-2647(74)90031-8; open archive.org scan item `autopoiesis-f.-g-varela-r.-uribe` (no access restriction), `_djvu.txt` HTTP 200, 32,592 bytes (OCR; some columns garbled).
- **URL:** https://archive.org/details/autopoiesis-f.-g-varela-r.-uribe ; https://doi.org/10.1016/0303-2647(74)90031-8
- **Read:** Direct (archive.org scan OCR inspected; abstract, introduction, §3 definition, §6 model description and Figs. 1–2 captions).
- **Exact statements used:**
  - Abstract: "We formulate the organization of living organisms through the characterization of the class of autopoietic systems to which living things belong. This general characterization is seen at work in a computer simulated model of a minimal case satisfying the conditions for autopoietic organization."
  - Introduction: "We assert that reproduction and evolution are not constitutive features of the living organization"; the question is "What is the necessary and sufficient organization for a given system to be a living unity?"
  - **§3 Autopoietic Organization:** "The autopoietic organization is defined as a unity by a network of productions of components which (i) participate recursively in the same network of productions of components which produced these components, and (ii) realize the network of productions as a unity in the space in which the components exist."
  - **§6 Model:** substrate `O`, catalyst `*`, link `@`; catalyst + pair of substrate → link; bonds between links; disintegration rule with probability `P_d`; Figure 1 shows "the spontaneous generation of an autopoietic unity"; Figure 2 (instants 44–47) shows "compensation in the boundary broken by spontaneous decay of links. Ongoing production of links re-establishes the unity under changes of form and turnover of components"; "The necessary feature is the presence of a boundary which is produced by a dynamics such that the boundary creates the conditions required for this dynamics."
- **Hypotheses/scope/limits:** 2D grid/particle simulation (a "tessellation" CA-style model), stochastic rules, no finite-cap certificate or exact recurrence hashes; not an ECA panel; reproduction explicitly not required.
- **Round-15 relevance:** strongest primary prior for autopoiesis in a CA-like medium, including bounded-boundary creation and **ongoing boundary restoration under decay** (a repair-like mechanism) and organizational closure. Any Round-15 claim of a "self-repairing/self-maintaining organization in cellular spacetime" must distinguish its exact ECA rule-derived certificate from Varela et al.'s design. Direct upgrade of the Round-14 `R14-S02` metadata entry.

### R15-S36 — McMullin, Thirty Years of Computational Autopoiesis: A Review (2004)
- **Citation/version:** B. McMullin, *Thirty Years of Computational Autopoiesis: A Review*, Artificial Life **10**(3):277–295 (2004), DOI 10.1162/1064546041255548.
- **URL:** https://doi.org/10.1162/1064546041255548
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text closed).
- **Exact statements used (abstract):** "Computational autopoiesis—the realization of autopoietic entities in computational media—holds an important and distinctive role within the field of artificial life. Its earliest formulation by Francisco Varela, Humberto Maturana, and Ricardo Uribe was seminal in demonstrating the use of an artificial, computational medium to explore the most basic question of the abstract nature of living systems—over a decade in advance of the first Santa Fe Workshop on Artificial Life."
- **Hypotheses/scope/limits:** review; no new theorem; full text not inspected.
- **Round-15 relevance:** prior review confirming thirty years of computational autopoiesis models; constrains any claim of first CA/ALIFE autopoietic organization.

### R15-S37 — McMullin, Computational Autopoiesis (2013)
- **Citation/version:** B. McMullin, *Computational Autopoiesis*, in W. Dubitzky et al. (eds.), *Encyclopedia of Systems Biology*, Springer (2013), pp. 461–464, DOI 10.1007/978-1-4419-9863-7_1478.
- **URL:** https://doi.org/10.1007/978-1-4419-9863-7_1478
- **Read:** Metadata (Crossref HTTP 200; no abstract; full text closed).
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** encyclopedia entry; not inspected.
- **Round-15 relevance:** terminology prior for "computational autopoiesis"; reading gap.

### R15-S38 — Fürer, Deterministic Autopoietic Automata (2009)
- **Citation/version:** M. Fürer, *Deterministic Autopoietic Automata*, EPTCS **9**:49–53 (2009), DOI 10.4204/EPTCS.9.6; arXiv:0911.2324; arXiv PDF HTTP 200, 53,928 bytes, 5 pages, 15,375 extracted chars.
- **URL:** https://arxiv.org/abs/0911.2324 ; https://doi.org/10.4204/EPTCS.9.6
- **Read:** Direct (full 5-page PDF inspected).
- **Exact statements used:**
  - Abstract/Introduction: studies issues related to Wiedermann's *Computing by Self-reproduction: Autopoietic Automata*; "all results presented there extend to deterministic computations. In particular, nondeterminism is not needed for a lineage to generate all autopoietic automata."
  - Finite autopoietic automata are finite automata with two input options, two output options and two modes: "the reproducing mode (defined by a subset R of states)" and "the transducer mode (defined by the complementary set Q−R of states)"; reproducing mode uses a finite read-only input tape and one-way output tape; transducer mode reads/writes streams; offspring relation defines trees and lineages of autopoietic automata.
- **Hypotheses/scope/limits:** automata-theoretic formalism (evolving interactive finite automata/offspring-producing machines); not spatial CA homeostasis, resource uptake or repair certificates; "autopoietic" here is a technical offspring-production notion.
- **Round-15 relevance:** terminology-collision risk: "autopoietic automata" is prior in a theoretical-CS sense unrelated to homeostatic set-point regulation. Round 15 must define its terms and not conflate Wiedermann–Fürer autopoietic automata with CA homeostatic organizations.

### R15-S39 — Wiedermann, Computing by Self-reproduction: Autopoietic Automata (2005) and Autopoietic automata: Complexity issues (2007)
- **Citation/version:** J. Wiedermann, *Computing by Self-reproduction: Autopoietic Automata*, in *Unconventional Computation*, Springer LNCS, pp. 224–236 (2005), DOI 10.1007/11560319_21; J. Wiedermann, *Autopoietic automata: Complexity issues in offspring-producing evolving processes*, Theoretical Computer Science **383**(2–3):260–269 (2007), DOI 10.1016/j.tcs.2007.04.010.
- **URL:** the two DOIs above.
- **Read:** Metadata (Crossref HTTP 200 for both; no abstracts; full texts closed).
- **Exact statements used:** title/venue metadata only; the definitions are reported inside Direct `R15-S38` (which cites Wiedermann's 2005 paper).
- **Hypotheses/scope/limits:** theoretical computer science; not inspected directly.
- **Round-15 relevance:** prior for autopoietic automata and self-reproduction lineages; reading gap.

### R15-S40 — Beer, Autopoiesis and Cognition in the Game of Life (2004)
- **Citation/version:** R. D. Beer, *Autopoiesis and Cognition in the Game of Life*, Artificial Life **10**(3):309–326 (2004), DOI 10.1162/1064546041255539.
- **URL:** https://doi.org/10.1162/1064546041255539
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text closed).
- **Exact statements used (abstract):** "Maturana and Varela's notion of autopoiesis has the potential to transform the conceptual foundation of biology as well as the cognitive, behavioral, and brain sciences. ... A crucial step in this direction is the formulation and analysis of models of autopoietic systems. This article sketches the beginnings of such a project by examining a glider from Conway's game of life in autopoietic terms. Such analyses can clarify some of the key ideas underlying autopoiesis and draw attention to some of the central open issues."
- **Hypotheses/scope/limits:** qualitative/autopoietic reading of a GoL glider; not an ECA panel or finite-cap theorem; full text not inspected.
- **Round-15 relevance:** direct prior for autopoietic analysis of a CA glider (GoL); constrains novelty of "autopoietic organization in a cellular automaton".

### R15-S41 — Beer, Characterizing Autopoiesis in the Game of Life (2015)
- **Citation/version:** R. D. Beer, *Characterizing Autopoiesis in the Game of Life*, Artificial Life **21**(1):1–19 (2015; online 2014), DOI 10.1162/artl_a_00143.
- **URL:** https://doi.org/10.1162/artl_a_00143
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text closed).
- **Exact statements used (abstract):** "this article investigates its application to the compact, recurrent spatiotemporal patterns that arise in Conway's Game-of-Life cellular automaton. In particular, we demonstrate how such entities can be formulated as self-constructing networks of interdependent processes that maintain their own boundaries. We then characterize the specific organizations of several such entities, suggest a way to simplify the descriptions of these organizations, and briefly consider the transformation of such organizations over time."
- **Hypotheses/scope/limits:** GoL patterns; formalization of autopoiesis but not ECA exact certificate; full text not inspected.
- **Round-15 relevance:** strong prior for "self-constructing networks ... maintain their own boundaries" in a CA; Round 15 must differentiate its target class and exact dynamics-derived regulation tests.

### R15-S42 — Beer, Bittorio revisited: structural coupling in the Game of Life (2019/2020)
- **Citation/version:** R. D. Beer, *Bittorio revisited: structural coupling in the Game of Life*, Adaptive Behavior **28**(4):197–212 (2020; online 2019), DOI 10.1177/1059712319859907.
- **URL:** https://doi.org/10.1177/1059712319859907
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text closed).
- **Exact statements used (abstract):** "Building upon previous work using a glider in the Game of Life (GoL) cellular automaton as a toy model of a minimal autopoietic system ... this article presents an analysis of structural coupling between a glider and its environment. Specifically, for sufficiently small GoL universes, we completely characterize the nonautonomous dynamics of both a glider and its environment in terms of interaction graphs, derive the set of possible glider lives determined by the mutual constraints between these interaction graphs, and show how such lives are embedded in the state transition graph of the entire GoL universe."
- **Hypotheses/scope/limits:** GoL glider + environment; finite-universe exact characterization in the paper; abstract only.
- **Round-15 relevance:** prior for exact glider–environment structural-coupling analysis in a CA; constrains novelty of "organization-environment coupling" in CA.

### R15-S43 — Beer, An Investigation into the Origin of Autopoiesis (2020)
- **Citation/version:** R. D. Beer, *An Investigation into the Origin of Autopoiesis*, Artificial Life **26**(1):5–22 (2020), DOI 10.1162/artl_a_00307.
- **URL:** https://doi.org/10.1162/artl_a_00307
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text closed).
- **Exact statements used (abstract):** "Using a glider in the Game of Life cellular automaton as a toy model of minimal persistent individuals, this article explores how questions regarding the origin of life might be approached from the perspective of autopoiesis. Specifically, I examine how the density of gliders evolves over time from random initial conditions and then develop a statistical mechanics of gliders that explains this time evolution in terms of the processes of glider creation, persistence, and destruction that underlie it."
- **Hypotheses/scope/limits:** statistical mechanics of GoL gliders; not a finite thermostat/regulation certificate.
- **Round-15 relevance:** prior for origin/persistence/destruction of autopoietic-like CA individuals; constrains "persistence-only" vs endogenous regulation distinctions.

### R15-S44 — Baianu, Variable Automata as Discrete Descriptions of Homeostasis, Morphogenesis, Cognition and Autopoiesis in Organismic Networks (2012 preprint)
- **Citation/version:** I. C. Baianu, *Variable Automata as Discrete Descriptions of Homeostasis, Morphogenesis, Cognition and Autopoiesis in Organismic Networks*, Version 12, 10/04/2012; archive.org item `VariableAutomataAsDiscreteDescriptionsOfHomeostasisMorphogenesis` (open), `VAutopRBv12_djvu.txt` HTTP 200, 30,633 bytes.
- **URL:** https://archive.org/details/VariableAutomataAsDiscreteDescriptionsOfHomeostasisMorphogenesis
- **Read:** Direct (archive.org OCR text inspected; self-archived preprint, not peer-reviewed).
- **Exact statements used:**
  - Discusses "variable automata" with varying internal structure, attributes Wiener's cybernetics and the term "control and communication in the animal and the machine"; quotes Maturana & Varela 1979/1980: "autopoietic machines do not have inputs and outputs"; describes autopoiesis as "machines that are organized as unified networks of processes of components' production that continuously regenerate and realize the network of processes and relations that produced them."
  - Title links variable automata to homeostasis, morphogenesis, cognition and autopoiesis.
- **Hypotheses/scope/limits:** conceptual/self-archived preprint; no finite CA simulation, exact certificate, or peer-reviewed theorem; quotes Maturana–Varela (Eq. 1979/1980, pp. 75–76).
- **Round-15 relevance:** low-weight prior/terminology pointer linking variable automata, homeostasis and autopoiesis; non-peer-reviewed, not used as sole evidence for exact claims.

### R15-S45 — O'Hara, What Simulation Discloses: Emergence, Organizational Closure, and Autopoiesis in Self-Modifying Systems (2026)
- **Citation/version:** C. O'Hara, *What Simulation Discloses: Emergence, Organizational Closure, and Autopoiesis in Self-Modifying Systems*, ALIFE 2026: Proceedings of the 2026 Artificial Life Conference, DOI 10.1162/isal.a.936.
- **URL:** https://doi.org/10.1162/isal.a.936 ; MIT Press proceedings PDF HTTP 403.
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text not obtained).
- **Exact statements used (abstract):** "This paper examines what simulation discloses about emergence, organizational closure, and autopoiesis in self-modifying systems. ... We use the Compositional Disclosure Model (CDM), a self-modifying computational system with a second-order cybernetic structure, in which the organization acts on its own operative repertoire ... verifies organizational closure through modal temporal logic ... We argue that emergence in simulation is characteristically a matter of disclosure rather than creation ... Formal verification functions here not as proof of life but as epistemic scaffolding ..."
- **Hypotheses/scope/limits:** conceptual/computational ALIFE paper; not CA homeostasis; abstract only.
- **Round-15 relevance:** recent prior connecting simulation, organizational closure and formal verification in self-modifying systems; constrains novelty of "formal verification of organizational closure" framing.

---

## Topic 4 — Rosen relational biology, chemoton, self-maintaining metabolic systems and ALIFE homeostasis

### R15-S46 — Rosen, Some Relational Cell Models: The Metabolism-Repair Systems (1972)
- **Citation/version:** R. Rosen, *Some Relational Cell Models: The Metabolism-Repair Systems*, in R. Rosen (ed.), *Foundations of Mathematical Biology*, Academic Press (1972), pp. 217–253, DOI 10.1016/b978-0-12-597202-4.50011-6.
- **URL:** https://doi.org/10.1016/b978-0-12-597202-4.50011-6
- **Read:** Metadata (Crossref HTTP 200; no abstract; chapter closed). Rosen's `(M,R)` program is also reused from Round 14 (`R14-S45` Rosen 1958/1991 metadata; `R14-S46` Letelier et al. 2006 abstract; `R14-S47` Cárdenas et al. 2010 abstract; `R14-S48` Cornish-Bowden et al. 2007 abstract).
- **Exact statements used:** title/venue only from the 1972 chapter; no exact theorem attributed.
- **Hypotheses/scope/limits:** relational biology; not inspected this round.
- **Round-15 relevance:** canonical prior for metabolism–repair `(M,R)` systems; Round-15 self-maintenance/repair criteria must position against relational closure to efficient causation (reused Round-14 entries).

### R15-S47 — Mossio, Longo, Stewart, A computable expression of closure to efficient causation (2009)
- **Citation/version:** M. Mossio, G. Longo, J. Stewart, *A computable expression of closure to efficient causation*, Journal of Theoretical Biology **257**(3):489–498 (2009), DOI 10.1016/j.jtbi.2008.12.012.
- **URL:** https://doi.org/10.1016/j.jtbi.2008.12.012
- **Read:** Metadata (Crossref HTTP 200; no abstract in Crossref; full text closed).
- **Exact statements used:** title/venue only; no exact theorem attributed.
- **Hypotheses/scope/limits:** formal relational biology; not inspected.
- **Round-15 relevance:** prior for computable/formal expression of Rosen closure; reading gap, relevant to minimal-condition claims.

### R15-S48 — Chastain, Formal autopoiesis: Solutions of the classical and extended functional closure equations (2023)
- **Citation/version:** E. Chastain, *Formal autopoiesis: Solutions of the classical and extended functional closure equations*, BioSystems **226**:104872 (2023), DOI 10.1016/j.biosystems.2023.104872.
- **URL:** https://doi.org/10.1016/j.biosystems.2023.104872
- **Read:** Metadata (Crossref HTTP 200; no abstract in Crossref; full text closed).
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** formal autopoiesis/functional closure equations; not inspected.
- **Round-15 relevance:** recent prior for formal autopoiesis closure equations; reading gap.

### R15-S49 — Piedrafita, Montero, Morán, Cárdenas, Cornish-Bowden, A Simple Self-Maintaining Metabolic System: Robustness, Autocatalysis, Bistability (2010)
- **Citation/version:** G. Piedrafita, F. Montero, F. Morán, M. L. Cárdenas, A. Cornish-Bowden, *A Simple Self-Maintaining Metabolic System: Robustness, Autocatalysis, Bistability*, PLoS Computational Biology **6**(8):e1000872 (5 Aug 2010), DOI 10.1371/journal.pcbi.1000872; PLOS PDF HTTP 200, 575,365 bytes, 9 pages, 39,631 extracted chars.
- **URL:** https://doi.org/10.1371/journal.pcbi.1000872
- **Read:** Direct (full 9-page PLOS PDF inspected; abstract/introduction).
- **Exact statements used:**
  - Abstract: "A living organism must not only organize itself from within; it must also maintain its organization in the face of changes in its environment and degradation of its components. We show here that a simple (M,R)-system consisting of three interlocking catalytic cycles, with every catalyst produced by the system itself, can both establish a non-trivial steady state and maintain this despite continuous loss of the catalysts by irreversible degradation. As long as at least one catalyst is present at a sufficient concentration in the initial state, the others can be produced and maintained. The system shows bistability ... It is also robust, because if one catalyst is catastrophically lost when the system is in steady state it can recreate the same state. There are three elementary flux modes, but none of them is an enzyme-maintaining mode, the entire network being necessary to maintain the two catalysts."
- **Hypotheses/scope/limits:** continuous ODE metabolic network (not CA); three interlocking catalytic cycles; exact mathematical model, not finite-state bits; abstract/introduction only inspected, detailed equations not audited here.
- **Round-15 relevance:** strong prior for a minimal self-maintaining system with **autonomous recovery from catastrophic component loss** and robustness despite environmental/parameter variations, with a clear necessity claim (all three cycles needed). Directly constrains novelty of "autonomous damage restoration" and minimal-condition claims.

### R15-S50 — Olasagasti, Moreno, Peretó, Morán, Energetically Plausible Model of a Self-Maintaining Protocellular System (2007)
- **Citation/version:** F. Olasagasti, A. Moreno, J. Peretó, F. Morán, *Energetically Plausible Model of a Self-Maintaining Protocellular System*, Bulletin of Mathematical Biology **69**(4):1423–1445 (2007), DOI 10.1007/s11538-006-9171-z.
- **URL:** https://doi.org/10.1007/s11538-006-9171-z
- **Read:** Metadata (Crossref HTTP 200; no abstract in Crossref; full text closed).
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** protocell/metabolism model; not inspected.
- **Round-15 relevance:** prior for energetically plausible self-maintaining protocell systems; reading gap.

### R15-S51 — Laketic & Tufte, Autonomous adaptation inspired by the model of a minimal living system provided by chemoton theory (2011)
- **Citation/version:** D. Laketic & G. Tufte, *Autonomous adaptation inspired by the model of a minimal living system provided by chemoton theory*, Nano Communication Networks **2**(2–3):125–140 (2011), DOI 10.1016/j.nancom.2011.05.003.
- **URL:** https://doi.org/10.1016/j.nancom.2011.05.003
- **Read:** Metadata (Crossref HTTP 200; no abstract in Crossref; full text closed).
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** chemoton-inspired autonomous adaptation; not inspected.
- **Round-15 relevance:** prior linking chemoton and autonomous adaptation; reading gap.

### R15-S52 — Griesemer & Szathmáry, Gánti's Chemoton Model and Life Criteria (2008)
- **Citation/version:** J. Griesemer & E. Szathmáry, *Gánti's Chemoton Model and Life Criteria*, in *Protocells: Bridging Nonliving and Living Matter*, MIT Press (2008), pp. 481–512, DOI 10.7551/mitpress/9780262182683.003.0022.
- **URL:** https://doi.org/10.7551/mitpress/9780262182683.003.0022
- **Read:** Metadata (Crossref HTTP 200; no abstract; full text closed).
- **Exact statements used:** title/venue only; Gánti's 1975/2003 chemoton works are reused from Round 14 (`R14-S16`/`R14-S17`).
- **Hypotheses/scope/limits:** conceptual analysis of chemoton/life criteria; not inspected.
- **Round-15 relevance:** prior for chemoton as minimal self-maintaining/metabolizing system with boundary and genetic subsystem; constrains novelty of resource uptake/self-maintenance/reproduction triples.

### R15-S53 — Akagi, Maintenance of Environmental Homeostasis by Biota, Selected Nonlocally by Circulation and Fluctuation Mechanisms (2006)
- **Citation/version:** T. Akagi, *Maintenance of Environmental Homeostasis by Biota, Selected Nonlocally by Circulation and Fluctuation Mechanisms*, Artificial Life **12**(1):135–152 (2006), DOI 10.1162/106454606775186419.
- **URL:** https://doi.org/10.1162/106454606775186419
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text closed).
- **Exact statements used (abstract):** "A simple abstract model is presented to show that a species with a favorable global effect on the whole biota (for example, by generating a moderate temperature range) can be selected through evolution. In the model, fluctuation in the growth rate among species leads to selection. The accompanying fluctuations in the quantity of resources, which return by circulation with a certain time lag, are likely to cause this selection..."
- **Hypotheses/scope/limits:** abstract population/biota model; not individual CA organization; abstract only.
- **Round-15 relevance:** prior for environmental homeostasis maintained by biota via circulation/fluctuation; constrains claims of environmental-fluctuation homeostasis.

### R15-S54 — Andersen, Newman, Otter, Shape Homeostasis in Virtual Embryos (2009)
- **Citation/version:** T. Andersen, R. Newman, T. Otter, *Shape Homeostasis in Virtual Embryos*, Artificial Life **15**(2):161–183 (2009), DOI 10.1162/artl.2009.15.2.15201.
- **URL:** https://doi.org/10.1162/artl.2009.15.2.15201
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text closed).
- **Exact statements used (abstract):** "We have constructed a computational platform suitable for examining emergence of shape homeostasis in simple three-dimensional cellular systems. An embryo phenotype results from a developmental process starting with a single cell and its genome. When coupled to an evolutionary search, this platform can evolve embryos with particular stable shapes and high capacity for self-repair, even though repair is not genetically encoded or part of the fitness criteria."
- **Hypotheses/scope/limits:** 3D cellular virtual-embryo platform; evolutionary search; abstract only.
- **Round-15 relevance:** prior for shape homeostasis and self-repair emerging in cellular systems without encoding repair; constrains novelty of autonomous restoration claims.

---

## Topic 5 — CA self-repair, control/controllability, and Giunti's dynamical-systems formalism

### R15-S55 — Öztürkeri & Johnson, Self-repair ability of evolved self-assembling systems in cellular automata (2014)
- **Citation/version:** C. Öztürkeri & C. G. Johnson, *Self-repair ability of evolved self-assembling systems in cellular automata*, Genetic Programming and Evolvable Machines **15**(3):313–341 (2014), DOI 10.1007/s10710-014-9216-2; Kent Academic Repository publisher PDF `https://kar.kent.ac.uk/51431/1/art%253A10.1007%252Fs10710-014-9216-2.pdf` (HTTP 200, 6,622,009 bytes, 30 pages, 76,437 extracted chars).
- **URL:** https://kar.kent.ac.uk/51431/ ; https://doi.org/10.1007/s10710-014-9216-2
- **Read:** Direct (full 30-page PDF inspected; abstract/introduction).
- **Exact statements used:**
  - Abstract: "Self-repairing systems are those that are able to reconfigure themselves following disruptions to bring them back into a defined normal state. In this paper we explore the self-repair ability of some cellular automata-like systems, which differ from classical cellular automata by the introduction of a local diffusion process inspired by chemical signalling processes in biological development. The update rules in these systems are evolved using genetic programming to self-assemble towards a target pattern. In particular, we demonstrate that once the update rules have been evolved for self-assembly, many of those update rules also provide a self-repair ability without any additional evolutionary process aimed specifically at self-repair."
  - Introduction: "Self-repairing systems are those that are able to reconfigure themselves when damage occurs to a part of the system, to bring the functioning of the system back to some defined normal state"; repair comes "'for free' as a side-effect of self-assembly"; discusses continuously renewing systems stable in desired state and unstable in others.
- **Hypotheses/scope/limits:** CA-like systems with an added local diffusion process; evolved update rules; not deterministic ECA; no finite-cap exact repair certificate; abstract/intro inspected.
- **Round-15 relevance:** strong prior for **damage-triggered self-repair in cellular automata-like systems** and for repair as a side-effect of self-assembly. Round 15 must distinguish deterministic rule-derived exact repair protocols from evolved CA-like rules.

### R15-S56 — Bagnoli, Rechtman, El Yacoubi, Control of cellular automata (2012)
- **Citation/version:** F. Bagnoli, R. Rechtman, S. El Yacoubi, *Control of cellular automata*, Physical Review E **86**(6):066201 (2012), DOI 10.1103/physreve.86.066201; arXiv:1206.2237; arXiv PDF HTTP 200, 1,144,032 bytes, 6 pages, 37,380 extracted chars.
- **URL:** https://arxiv.org/abs/1206.2237 ; https://doi.org/10.1103/physreve.86.066201
- **Read:** Direct (full 6-page arXiv PDF inspected; abstract/introduction).
- **Exact statements used:**
  - Abstract: "We study the problem of master-slave synchronization and control of totalistic cellular automata (CA) by putting a fraction of sites of the slave equal to those of the master and finding the distance between both as a function of this fraction. We present three control strategies that exploit local information about the CA, mainly, the number of nonzero Boolean derivatives. When no local information is used, we speak of synchronization. We find the critical properties of control and discuss the best control strategy compared with synchronization."
  - Introduction: Boolean derivatives define a discrete Jacobian and largest Lyapunov exponent for CA; discussion of noisy fluctuations and negative feedback in digital/biological devices.
- **Hypotheses/scope/limits:** totalistic CA; externally applied site forcing ("putting a fraction of sites of the slave equal to those of the master"); statistical/critical properties; abstract/intro inspected.
- **Round-15 relevance:** prior for external CA control/pinning and synchronization; constrains novelty of "controlling a cellular automaton" and helps separate externally imposed do() from internal-state-conditioned dynamics.

### R15-S57 — Bagnoli, El Yacoubi, Rechtman, Regional Control of Boolean Cellular Automata (2016)
- **Citation/version:** F. Bagnoli, S. El Yacoubi, R. Rechtman, *Regional Control of Boolean Cellular Automata*, in *Cellular Automata* (ACRI 2016), Springer LNCS, pp. 101–112 (2016), DOI 10.1007/978-3-319-44365-2_10; arXiv:1606.05122v1; arXiv PDF HTTP 200, 163,442 bytes, 12 pages, 27,981 extracted chars.
- **URL:** https://arxiv.org/abs/1606.05122 ; https://doi.org/10.1007/978-3-319-44365-2_10
- **Read:** Direct (full 12-page arXiv PDF inspected; abstract/introduction/theorems framing).
- **Exact statements used:**
  - Abstract: "we address the problem of regional controllability of cellular automata via boundary actions, i.e., we investigate are the characteristic of a cellular automaton rule so that it can be controlled inside a given region only acting on the value of sites at its boundaries."
  - Introduction: regional control = "how to add a suitable control at the boundary or inside a region of interest so that the state of such region is near to a desired one"; splits measurability vs controllability; "we skip this problem assuming to be able to measure the instantaneous state of the system at will, and we focus on ... driving a system into a given state acting only on the periphery of the given region"; relates to regional controllability of El Jai & Zerrik; Boolean derivatives; theorem switches boundary control to initial-value control; optimal control time `T = W/(2k)`.
- **Hypotheses/scope/limits:** external boundary action, full state measurement assumed; Boolean CA; not internal-state-conditioned endogenous regulation.
- **Round-15 relevance:** prior for regional/boundary control exact results; explicitly highlights external control/measurement assumptions that Round 15 must exclude or declare under `do()` semantics.

### R15-S58 — Bagnoli, Dridi, Fatès, Regional Controllability of Cellular Automata as a SAT Problem (2025; Nat. Comput. 2026)
- **Citation/version:** F. Bagnoli, S. Dridi, N. Fatès, *Regional Controllability of Cellular Automata as a SAT Problem*, arXiv:2504.03691v1 (23 Mar 2025), 21 pp.; journal version Natural Computing (2026), DOI 10.1007/s11047-025-10061-6; arXiv PDF HTTP 200, 1,676,119 bytes, 21 pages, 49,143 extracted chars.
- **URL:** https://arxiv.org/abs/2504.03691 ; https://doi.org/10.1007/s11047-025-10061-6
- **Read:** Direct (full 21-page arXiv PDF inspected; abstract/introduction).
- **Exact statements used:**
  - Abstract: "Controllability ... consists in guiding a system from an initial state to a desired one within a limited (and possibly minimum) time interval. When the objective is limited to a specific sub-region of the system's domain, the concept is referred to as regional controllability. We examine this notion in the context of Boolean one-dimensional cellular automata of finite length. ... We investigate whether it is possible to control the evolution of the system by imposing particular values on the boundary conditions. ... We show that the control problem can be formulated as a Boolean satisfiability (SAT) problem ... From our observations we can state that only peripherally-linear rules are fully controllable, while for other rules, the reachability ratio, that is, the fraction of controllable pairs of initial and final configurations, is vanishing when the system size grows."
- **Hypotheses/scope/limits:** finite 1D Boolean CA under boundary forcing; external control; SAT/configuration-graph methods; search-based observation over rules, not a theorem of all rules (phrased "from our observations").
- **Round-15 relevance:** recent prior for exact control of 1D CA and its limits (only peripherally-linear fully controllable); constrains any "minimal conditions for control/regulation in CA" claim and warns that external forcing/controllability ≠ endogenous homeostatic regulation.

### R15-S59 — El Yacoubi, El Jai, Ammor, Regional Controllability with Cellular Automata Models (2002)
- **Citation/version:** S. El Yacoubi, A. El Jai, N. Ammor, *Regional Controllability with Cellular Automata Models*, in *Cellular Automata* (ACRI 2002), Springer LNCS, pp. 357–367 (2002), DOI 10.1007/3-540-45830-1_34.
- **URL:** https://doi.org/10.1007/3-540-45830-1_34
- **Read:** Metadata (Crossref HTTP 200; no abstract; full text closed).
- **Exact statements used:** title/venue only; regional-controllability definitions are also summarized in Direct `R15-S57`.
- **Hypotheses/scope/limits:** CA control theory; not inspected directly.
- **Round-15 relevance:** prior origin of regional controllability for CA; reading gap.

### R15-S60 — Bagnoli, El Yacoubi, Rechtman, Control of Cellular Automata (2018 encyclopedia entry)
- **Citation/version:** F. Bagnoli, S. El Yacoubi, R. Rechtman, *Control of Cellular Automata*, in *Cellular Automata*, Encyclopedia of Complexity and Systems Science, Springer (2018), pp. 445–458, DOI 10.1007/978-1-4939-8700-9_710.
- **URL:** https://doi.org/10.1007/978-1-4939-8700-9_710
- **Read:** Metadata (Crossref HTTP 200; no abstract; full text closed).
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** encyclopedia overview; not inspected.
- **Round-15 relevance:** prior consolidation of CA control; reading gap.

### R15-S61 — Bagnoli, Synchronization and Control of Cellular Automata (2025 chapter)
- **Citation/version:** F. Bagnoli, *Synchronization and Control of Cellular Automata*, in *Emergence, Complexity and Computation*, Springer (2025), pp. 321–345, DOI 10.1007/978-3-031-78757-7_11.
- **URL:** https://doi.org/10.1007/978-3-031-78757-7_11
- **Read:** Metadata (Crossref HTTP 200; no abstract; full text closed).
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** review chapter; not inspected.
- **Round-15 relevance:** recent prior chapter on CA synchronization/control; reading gap.

### R15-S62 — Giunti & Mazzola, Dynamical Systems on Monoids: Toward a General Theory of Deterministic Systems and Motion (2012)
- **Citation/version:** M. Giunti & C. Mazzola, *Dynamical Systems on Monoids: Toward a General Theory of Deterministic Systems and Motion*, in *Methods, Models, Simulations and Approaches Towards a General Theory of Change*, World Scientific (2012), pp. 173–185, DOI 10.1142/9789814383332_0012.
- **URL:** https://doi.org/10.1142/9789814383332_0012
- **Read:** Metadata (Crossref HTTP 200; no abstract; full text closed).
- **Exact statements used:** title/venue/pages only.
- **Hypotheses/scope/limits:** formal dynamical-systems framework on monoids; not inspected.
- **Round-15 relevance:** named Giunti prior for a general formalism of deterministic systems/motion; reading gap and potential terminology/formalization comparison for CA state spaces.

### R15-S63 — Giunti, Is Being Computational an Intrinsic Property of a Dynamical System? (2006)
- **Citation/version:** M. Giunti, *Is Being Computational an Intrinsic Property of a Dynamical System?*, in *Systemics of Emergence: Research and Development*, Springer (2006), pp. 683–694, DOI 10.1007/0-387-28898-8_48.
- **URL:** https://doi.org/10.1007/0-387-28898-8_48
- **Read:** Metadata (Crossref HTTP 200; no abstract; full text closed).
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** philosophy/formal dynamical systems; not inspected.
- **Round-15 relevance:** prior on intrinsic vs representation-relative properties of dynamical systems; relevant to any "intrinsic organization/regulation" claim in a CA. Reading gap.

### R15-S64 — Giunti, A Representational Approach to Reduction in Dynamical Systems (2014)
- **Citation/version:** M. Giunti, *A Representational Approach to Reduction in Dynamical Systems*, Erkenntnis **79**(4):943–968 (2014), DOI 10.1007/s10670-014-9636-7.
- **URL:** https://doi.org/10.1007/s10670-014-9636-7
- **Read:** Metadata (Crossref HTTP 200; no abstract; full text closed).
- **Exact statements used:** title/venue/pages only.
- **Hypotheses/scope/limits:** philosophy of dynamical systems/reduction; not inspected.
- **Round-15 relevance:** prior on reduction/representation in dynamical systems; relevant to gauge/readout and representation-relative criteria. Reading gap.

### R15-S65 — Giunti, Decomposing Dynamical Systems (2015)
- **Citation/version:** M. Giunti, *Decomposing Dynamical Systems*, in *Contemporary Systems Thinking*, Springer (2015), pp. 65–79, DOI 10.1007/978-3-319-24391-7_6.
- **URL:** https://doi.org/10.1007/978-3-319-24391-7_6
- **Read:** Metadata (Crossref HTTP 200; no abstract; full text closed).
- **Exact statements used:** title/venue only.
- **Hypotheses/scope/limits:** formal dynamical-systems decomposition; not inspected.
- **Round-15 relevance:** prior for decomposition of dynamical systems; relevant to separating subsystem/regulator and environment. Reading gap.

### R15-S66 — Giunti, Computation, Dynamics, and Cognition (1997)
- **Citation/version:** M. Giunti, *Computation, Dynamics, and Cognition*, Oxford University Press (1997), DOI 10.1093/oso/9780195090093.001.0001.
- **URL:** https://doi.org/10.1093/oso/9780195090093.001.0001
- **Read:** Abstract (Crossref abstract inspected HTTP 200; full text closed).
- **Exact statements used (abstract):** "Computation, Dynamics, and Cognition investigates this convergence from a theoretical and philosophical perspective, generating a provocative new view of the aims and methods of cognitive science. Advancing the dynamical approach as the methodological frame best equipped to guide inquiry in the field's two main research programs—the symbolic and connectionist approaches—Marco Giunti engages ..." (Crossref abstract truncated).
- **Hypotheses/scope/limits:** philosophy/cognitive science; not CA homeostasis; abstract only.
- **Round-15 relevance:** context for Giunti's dynamical-systems approach; no verified self-reproduction/homeostasis theorem located in Giunti's Crossref record (see Cross-cutting notes 5). Reading gap.

---

## Reused prior audited entries (not counted in the 66 new Round-15 entries)

These were audited in earlier rounds and are relied on here without re-fetch; consult the named ledger for exact quotes/theorem numbers and verification status.

- **Classical cybernetics / regulation / requisite variety / good regulator / internal model:** `R3-S8` Ashby 1956/1958 (Direct; law of requisite variety, entropy form `H(E) ≥ H(D) + H_d(R) − H(R)`, capacity inequality); `R3-S9` Conant & Ashby 1970 (Direct; good-regulator theorem, model `R,S,Z,ψ`, hypotheses/critique); `R3-S10` Francis & Wonham 1976 internal model principle (Abstract/metadata; robust output regulation requires internal model of exogenous signal dynamics); `R14-S28` Ashby 1947 (metadata); `R14-S29` Ashby 1956 (Direct; homeostat `2×25^4=781250`, essential variables, law of requisite variety); `R14-S41` von Foerster 1960 (metadata); `R14-S42` Pask 1961 (metadata); `R14-S43` Pask–von Foerster 1960 (Reported/unverified); `R14-S44` Beer VSM books (metadata) + `R9-S54` Beer 2014 glider cognitive domain (Abstract/metadata); `R13-S48` Chepin 2001 first-to-third-order cybernetics (metadata); `R13-S49` von Foerster 2003 second-order cybernetics (metadata).
- **Autopoiesis, autonomy, organizational closure, relational biology:** `R14-S01` Maturana & Varela 1980 (Reported; p.78 definition via `R14-S50`); `R14-S02` Varela et al. 1974 (was Abstract/metadata; now Direct `R15-S35`); `R14-S03` Varela 1979/2025 (metadata); `R14-S04`/`R14-S05` Di Paolo 2005/2008 (metadata); `R14-S06` Ruiz-Mirazo & Moreno 2004 (abstract); `R14-S07` Moreno & Mossio 2015 (TOC); `R14-S08` Mossio, Saborido & Moreno 2009 (abstract); `R14-S09` Ruiz-Mirazo et al. 2020 (Direct; token/type identity); `R14-S10`/`R14-S11` Moreno/Ruiz-Mirazo 2009/2011 (metadata); `R14-S45` Rosen 1958/1991 (metadata); `R14-S46` Letelier et al. 2006 (abstract; `(M,R)` fixed-point equation, minimal three-step autocatalytic set); `R14-S47` Cárdenas et al. 2010 (abstract; closure to efficient causation); `R14-S48` Cornish-Bowden et al. 2007 (abstract).
- **Chemical organizations / RAF / chemoton / resource uptake:** `R14-S12` Dittrich & Speroni di Fenizio 2007 (Direct; closed/self-maintaining/mass-maintaining/organization, Theorem 1); `R14-S13` Hordijk & Steel 2018 (Direct; RAF/food set/maxRAF/irrRAF/closed RAF; five minimal-life models); `R14-S14` Hordijk & Steel 2017 (abstract); `R14-S15` Loutchko 2023 (Direct; Thms 4.1/4.8/4.14; functional closure); `R14-S16` Gánti 1975 and `R14-S17` Gánti 2003 (chemoton/fluid automata); `R14-S18` Giri & Jain 2012 (Direct; buffered food set/resource focusing); `R14-S19` Müller et al. 2022 (abstract); `R14-S20` Epstein & Axtell 1996 (abstract); `R13-S10`–`R13-S24` algorithmic chemistry/RAF/COT/membrane systems (various Direct/abstract/metadata).
- **Self-reproduction, heredity, variation:** `R13-S25` von Neumann/Burks 1966 (Direct); `R13-S26` Langton 1984; `R13-S27` Codd 1968; `R13-S28` Sayama–Nehaniv 2024 (Direct); `R13-S29` Yang 2024 (Direct); `R13-S30` Doubrovinski 2026 (Direct preprint; copying vs self-construction); `R13-S31`–`R13-S34`; `R14-S21` Szathmáry 2006 (abstract); `R14-S22` Szabó et al. 2002 (abstract); `R14-S23` Mavelli & Ruiz-Mirazo 2007 (abstract); `R14-S24` Babajanyan et al. 2023 (Direct; reproducers vs replicators); `R14-S25` Ono & Ikegami 2002 (Direct; lattice-gas proto-cells); `R14-S26` Jain et al. 2026 (Direct; self-replicating NCA clone-and-mutate).
- **CA homeostasis, robustness, damage/repair, neural CA:** `R14-S30` Gács 2001 (Direct; hierarchical reliable CA, self-stabilization from arbitrary damage under ε-perturbation, Thms 3.1–3.4); `R14-S31` Gershenson & Fernández 2012 (Direct; `E,S,C,H=1−d` on ECA/RBN); `R14-S32` Bagnoli, Rechtman, Ruffo 1992/1998 (Direct; ECA damage spreading/MLE); `R14-S33` Martin 2007 (abstract); `R14-S34` Embryonics 2000 (abstract); `R14-S35` Huw Jones et al. 2011 (Direct; 3D self-assembling/self-repairing CA); `R14-S36` Suzuki & Ikegami 2010/2024 (Direct; GoL cell-count homeostasis via evolved second layer); `R14-S37` Grasso & Bongard 2023 (Direct; homeostatic NCA/empowerment); `R14-S38` Masumori et al. 2026 (Direct; GNCA self-maintenance/self-repair, localized damage ~50-step recovery); `R14-S39` Catrina et al. 2026 (Direct; genome-driven NCA regeneration); `R14-S40` Weston & Lee 2007 (abstract).
- **CA individuals, emergence, agency, autopoiesis-like patterns:** `R14-S49` Krakauer et al. 2020 (Direct; informational individuals, `A^*`, `nC`, NTIC, sufficiency, boundary expansion); `R14-S50` Battle 2024 (Direct; Varela autopoiesis in Liquid Automata/grid CA; organizational + structural closure; reproduction not essential); `R14-S51` Hamon et al. 2024/2025 (Direct; automated search for robust sensorimotor agents in CA); `R14-S52` Davis 2024 (Direct; non-Platonic autopoiesis of Lenia glider); `R14-S53` Plantec et al. 2025 (Direct; Flow-Lenia autopoiesis/self-replication); `R14-S54` Crutchfield 1994 (metadata); `R9-S07`–`R9-S16` causal states/local causal states/particles/ECA 54/110; `R9-S46`–`R9-S51` causal emergence; `R11-S01`/`R11-S02` Wolfram classes/NKS; `R11-S39` Rupe et al. 2023.
- **Rule-54/110/184 particles, gliders, collisions and charges (for the Round-14 Rule-54 baseline):** `R9-S19` Cook 2004 Rule 110; `R9-S59` Buča–Klobas–Prosen 2021 Rule 54; `R11-S07`/`R11-S08` Martínez et al. Rule 54 gliders/logical gates; `R11-S12`–`R11-S22` Rule-54/BBS exact charges/scattering/reversible CA; `R11-S29`/`R11-S30` de Bruijn/jump-graphs; `R9-S23`–`R9-S25` Redeker glider/particle analyses; `R9-S30`–`R9-S32` Rule 184.
- **ECA/CA control, computation and evolution:** `R13-S01`–`R13-S04` Hordijk/Crutchfield/Mitchell evolved CA computation (Direct/abstract per ledger); `R13-S06` Steiglitz et al. 1988 phase-coding solitons; `R13-S07` Pivato defect invariants; `R13-S08` Jin & Chen glider guns; `R13-S42`–`R13-S47` discrete-event/asynchronous CA; `R9-S56` Davis et al. 2009 observability/controllability rank.

---

## Cross-cutting search/fetch notes

1. **Discovery channels used:** Crossref REST API (`query.bibliographic`, `query.author`, `query.title`, DOI lookup, HTTP 200), arXiv export API (`export.arxiv.org`, HTTP 200 with 3 s pacing), Unpaywall API (`api.unpaywall.org`, HTTP 200), archive.org `advancedsearch.php`/`metadata`/`download/*_djvu.txt` (HTTP 200), and direct URL fetches. OpenAlex and Semantic Scholar were rate-limited (HTTP 429) and could not be used for discovery.

2. **HTTP statuses observed (summary):** 200 for Crossref/arXiv export/Unpaywall, arXiv PDFs, MDPI PDFs, Frontiers PDFs, PLOS PDF, Cambridge Core OA PDF, Kent repository PDF, `ashby.info` PDF, `pespmc1.vub.ac.be` PDFs, archive.org metadata and open `_djvu.txt`; 403 for MIT Press `direct.mit.edu` PDF/article endpoints (Beer 2014, O'Hara 2026, ALIFE 2016 thermal homeo DOI), PhilPapers PDF, Wiley `pdfdirect`, ScienceDirect PDF (Schneck 1987), UWE repository output (Battle 2015), Zenodo, Taylor & Francis abstract page for Conant–Ashby 1970; 405 for MIT DSpace; 429 for OpenAlex (daily budget exhausted), Semantic Scholar, Brave, Searx instances, bioRxiv full PDF; 502/500 none observed; 404 for `hdl.handle.net/10810/...` redirects to `addi.ehu.eus` (now 404) and for `archive.org/download/autopoiesis.../..._djvu.txt` guessed filename (actual filename with spaces fetched successfully via URL-encoding); 202 (bot challenge) for DuckDuckGo HTML/lite; challenge HTML pages for HAL/`hal.science` (Anubis; 12,571 bytes), Springer PDF endpoints (3,038 bytes), philsci-archive PDFs (6,705 bytes "Please enable JavaScript"), PMC web PDF (20,571 bytes), Startpage (proof-of-work), `search.inetol.net` (security check). Bing returned HTTP 200 but unrelated/spam results; Google returned a redirect/JS shell; `searx.be` returned HTTP 200 without parsed result links. `digital.csic.es` landing page returned HTTP 200 without an exposed PDF bitstream.

3. **Unconditional full-text gaps this round (re-fetch if access improves):** Cannon 1929 and 1932 (paywalled/lending-restricted); Wiener 1948 book/Sci Am (lending-restricted/paywalled); Powers 1973 (lending-restricted; no accessible copy); Ashby 1947 (closed); Pask 1961 (lending-restricted) and Pask–von Foerster 1960 (still unlocated); Beer VSM books (lending-restricted); Beer 2004/2015/2019/2020 (closed; abstracts only); Rosen 1972/1958/1991, Mossio–Longo–Stewart 2009, Chastain 2023, Olasagasti 2007, Laketic–Tufte 2011, Griesemer–Szathmáry 2008 (closed; metadata only); McMullin 2004 (abstract only); Wiedermann 2005/2007 (metadata only); Bich et al. 2015 (HAL/CSIC blocked; metadata only); Weinberger 2026, Bechtel–Bich 2024 J Physiol, Bich–Bechtel 2021 (abstracts only); Karin et al. 2016, Fliess–Join 2018 (abstracts only); Schneck 1987, Northrop 2020, Bartlett–Bullock 2016, Moulin 2003, Battle 2015, El Yacoubi et al. 2002, Bagnoli 2018/2025, all five Giunti chapter items (metadata only); Giunti 1997 book (abstract only); Eykhoff 1994 pages 3–5 not read; O'Hara 2026 (abstract only).

4. **Search-based absence statements (not proofs):** no inspected source states the Round-15 composite programme verbatim: (i) a Rule-54 or ECA rule-derived localized organization that conditions resource uptake/refusal on internal state and resists overgrowth under excess resources; (ii) autonomously restores a declared target class from arbitrary declared spatial damage; (iii) persists under sustained declared environmental/resource fluctuations; (iv) is accompanied by exact finite caps/hashes/witnesses, do()-semantics separation of external forcing vs endogenous control, minimal-condition/requisite-variety theorems, and negative controls, all within declared ECA classes/caps. No inspected source uses the exact phrase "first thermostat in the universe" (Crossref and arXiv searches returned no match; web-search engines were unavailable/blocked). Search-based absence only: non-indexed theses, books, conference notes, software or non-English work could exist.

5. **Unverified pointer / Giunti gap:** The lane brief names Giunti among strongest prior blocks. Crossref author/title/bibliographic queries for Marco Giunti located his dynamical-systems formalism (monoids, decomposition, reduction, intrinsic computational property) and the 1997 book, but **no Giunti work specifically on cellular-automaton homeostasis, resource uptake, damage restoration, or a thermostat**. A formal Giunti self-reproduction/regulation pointer may exist outside Crossref/arXiv indexing (book chapters/theses); treat the exact relevance as provisional and verify before citing. Similarly, the Round-14 unlocated "Earnshaw" pointer remains unverified and is not used here.

6. **Stress-testing the "first thermostat" phrase:** (a) "thermostat" is a canonical negative-feedback/regulation example in Ashby 1956 (§10/6), Ashby 1960 (§4/6–4/7, §5/14 "what sort of a thermostat could, if assembled at random, rearrange its own parts..."), Bechtel & Bich 2024 (cyberneticist set-point reading "like the familiar thermostat"), and Koyama et al. 2024 ("the biological thermostat"); (b) the "first thermostat in the universe" phrase has no inspected primary-source precedent, but a phrase search is not evidence of priority; (c) any literal priority claim about the first thermostat in the universe is non-defensible because "thermostat" is a device/regulatory metaphor, classical cybernetics already treats thermostatic regulation and self-rearranging thermostats, and "universe" is unbounded/unfalsifiable within a finite CA certificate. Round 15 must use a bounded, derived-operational framing (see `sources/round15_findings.md` §4–§5).
