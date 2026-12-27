# Round 36 Report

- **Filter**: width 0 = Round-35 refined filter; widths 1/2 = finite fixed-point consistency over partial assignments (size <=width) to reusable local transition decisions with required fiber-product reachability, subassignment elimination and surviving-extension checks. Termination finite; explicit fixed-width polynomial bounds given in manuscript §2. Decision space excludes/records empty-step unused slots; filtering isolated in `decision_filter.py` with no complete-search calls/labels.
- **All 1182 layouts**: w0 survivors 937, w1 survivors 835, w2 survivors 833; all 825 lossless survive; nested survivors.
- **Strict improvements**: w1 over w0 = 102; w2 over w1 = 2; w2 over w0 = 104. Minimal w1 improvement spec25 profile(2,3) F0=(5,2),F1=(3,2,4) [0,3]; minimal w2 improvement spec57 profile(3,3) F0=(1,4,3),F1=(1,2,5) [1,1]. Remaining width2 failure class: 8 unrestricted-only layouts, minimal spec47 profile(3,3) F0=(1,4,3),F1=(1,2,5) [1,1] with 106 final survivors and empty alive.
- **Ground-truth class pruning**: operational-impossible 321 -> w0 leaves76 -> w1 leaves0 -> w2 leaves0; unrestricted-only 36 -> w0 leaves36 -> w1 leaves10 -> w2 leaves8; lossless825 always825.
- **Convergence**: w1 rounds histogram {0:853,2:84} max2/3 checks; w2 {0:760,2:175,4:2} max4/5 checks.
- **Lean**: `CausalBoundedConsistency.lean` 10 public theorems (5 generic pruning + 5 concrete semantic), standard axioms only, direct compile rc=0; concrete genuine lossless reachability/viability and survival under pruning plus nested acceptance w2=>w1=>w0.
- **Verification**: independent verifier reconstructs all 1182 layouts/traces/closure/minimality/exclusions; 20/20 tamper mutations rejected; new checker, preserved Round26–35 gates and quick gate pass.
