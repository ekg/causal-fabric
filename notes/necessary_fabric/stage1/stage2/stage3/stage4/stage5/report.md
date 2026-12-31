# Necessary Fabric Stage 5 Report

Governing vision `DIRECTION.md`/`AGENTS.md` read; orientation `orientation.md`.
Nested under `.../stage4/stage5/`; Stage-1-4 frozen files preserved; living docs
updated; Stage-1 manifest living-doc hashes refreshed only.

## Results
1. **Noisy-probe plateau and infinite horizon (`infinite_horizon_pomdp.py`)**:
   H2 one probe+repair =3/4; H3 two-probe Bayes =1-p=3/4 (agreement-correct plus
   mixed tie 1/2); H4 three-probe majority=27/32. Majority odd p=1/4 values:
   3/4,27/32,459/512,3807/4096,124659/131072,1012581/1048576,
   131895783/134217728 tend to1. Infinite horizon supremum: p=1/4→1, p=1/2→1/2
   (uninformative), p=3/4→1, p=0→1. Pre-memory value1 for all p; at p=1/2
   no-memory limit1/2 vs pre-memory1.
2. **Exact single-shortcut formula (`shortcut_response_formula.py`)**:
   d_new(s,v)=min(d(s,v),1+d(t,v)), Delta=sum max(0,d(s,v)-1-d(t,v)); proven
   algebraically and exhaustively verified all directed graphs n=2,3,4:
   49544 source-target checks, 197776 vertex checks, 0 violations, max delta2.
   Corollary cap1 for eccentricity<=2; structured ring6=6, ring8=12, path6=4,
   star6=1.
3. **Infinite-site symbolic limit (`infinite_site_limit.py`)**: line cost n-1
   n=1..14; infinite path every target k reachable in k events, no finite word
   activates all Nat sites, no uniform finite budget; explicit assumptions for
   infinite-site claims listed.
4. Dispositions (`dispositions.md`) cover all six Stage-4 tensions/open
   questions; verification in evidence_record.md. No physical/quantum/gravity claim.
