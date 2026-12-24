# Round-21 lane `round21_regularization_audit` — independent audit

Reads `experiments/round21_regularization` JSON/TSV as data only; does not
import target modules. Independently reproduces:

1. target manifest/source hashes, six claims schema and passed checks;
2. bipartiteness and integral optimal covers on all bipartite graphs in the
   `n<=5` atlas;
3. exhaustive base `t=1` n<=4 constants-allowed one-shot gap: only K4, gap
   1 bit;
4. clique base products/gaps `m=3..8`, product-form meet equivalence for all
   `15x15` partition pairs at `t=1,2`, and star constants-forbidden
   construction class counts/cost for `k<=4,t<=3`;
5. claim statuses and zero discrepancies.

Residual scope: finite checks only; all-n statements are proved in the target
lane; open characterization items remain open.
