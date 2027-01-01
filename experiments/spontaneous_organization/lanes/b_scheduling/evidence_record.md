# Evidence Record — Lane B Team 1

Scope: calibration-only exact prototype on Stage-1 predefined path6/cycle6 worlds.
All numeric claims are exact `fractions.Fraction`/integers; floats in artifacts are
explicitly named `*_approx*` display logarithms.

## Artifact hashes (SHA-256)

| path | bytes | sha256 |
|---|---:|---|
| `experiments/spontaneous_organization/lanes/b_scheduling/scheduler_info.py` | 43679 | `6e656e5f32d93131a63976147940e8bc86d90adafa82f973e9865ca192047b9c` |
| `.../run_prototype.py` | 15822 | `6dc8b0a3a3ed3cb58656ca1b00ce027e0888d9d672d58ead72339498df27e35d` |
| `.../test_scheduler_info.py` | 17595 | `74b4ab76210864f4c8c202a6729ea4fae9a542e647b11c2d8716ef9b8d535ce0` |
| `.../data/results.json` | 451237 | `d0d01482e1b367ecd380f232d517a9f66ef7ddf7c08551d06031062b7797fdd2` |
| `.../data/fairness_walks.json` | 183689 | `5cf579eeb58f64744a38913f6ce7c25d0d73746ae920a79192ca67e661802a10` |
| `.../REPORT.md` | 32442 | `ebfbfb6d24e4bc4a2d60c91c9d90a0e203566d6311164831a1d94d64a52ddc02` |
| `.../claims.tsv` | 6584 | `50e59884206be5296178b7177fc25dcbe1a65a771194b2bca77872920d6b8878` |
| `.../dispositions.md` | 3074 | `70179577d4437251bb3532139e363f44f3ccede8bb03e1d81fa06541a2a2ba9a` |
| `.../prereg.json` | 2548 | `c817fafec972f3ebe45fca601fbca0cd205deceea511f11a4a053bbaee9b5f4f` |
| `.../PROTOCOL_DEVIATION.md` | 2280 | `062ff8d7cf9d6dde5c0ed1e5e556fe2c4ceba343ab936d40bf39f3fc89ecf705` |
| `notes/spontaneous_organization/programs/B_scheduling_team1.md` | 1914 | `5a4accd8c4686c6897d212cdc5b42757c992af5150a75e444ef339150ee0a0a2` |

All hashes above are of the final artifacts generated after the final protocol-status paragraph was appended and after the final prototype/test run.

## Commands run and exact outputs

### 1. Prototype generation

```
cd experiments/spontaneous_organization/lanes/b_scheduling
python3 run_prototype.py
```

Exit code 0. Key output lines:

```
== path6 ==
non-disrupt n=5: words=80 goal=10 P_UH=1/8 P_UE=1/8 P_US=1/8 classes=32 goal_classes=4 varying_I=16/32
non-disrupt n=6: words=160 goal=35 P_UH=7/32 P_UE=7/32 P_US=7/32 classes=32 goal_classes=7 varying_I=32/32
terminal non-disrupt: histories=160 goal=35 P_UH=7/32 P_UE=7/32 min_prod=64 c_bits≈6.000000
full-action n=5: words=20942 hit_words=10 final_words=10 P_UH_hit=5/10471 P_UE_hit=433/2240000 P_US_hit=5/629856
full-action n=6: words=165233 hit_words=275 final_words=225 P_UH_hit=275/165233 P_UE_hit=790967/1254400000 P_US_hit=73/2834352
intervention growth_only_horizon_5: min=3 minus1_fails=True
intervention growth_only_horizon_6: min=3 minus1_fails=True
intervention full_actions_horizon_5: min=5 minus1_fails=True
intervention full_actions_horizon_6: min=5 minus1_fails=True
fairness: strong SCC sizes [706, 1] gouda SCC sizes [1] trivial prefix ['disrupt_0', 'disrupt_2']
nontrivial fair walk length 306 sha256 6ad2c3b9b19cc4a69f1af5aa9c844c6b88f0e4800fa68a9934ee9694801d44d9
== cycle6 ==
non-disrupt n=5: words=256 goal=26 P_UH=13/128 P_UE=13/128 P_US=13/128 classes=80 goal_classes=9 varying_I=0/80
non-disrupt n=6: words=624 goal=212 P_UH=53/156 P_UE=11/32 P_US=11/32 classes=184 goal_classes=63 varying_I=0/184
terminal non-disrupt: histories=624 goal=212 P_UH=53/156 P_UE=11/32 min_prod=512 c_bits≈9.000000
full-action n=5: words=22960 hit_words=26 final_words=26 P_UH_hit=13/11480 P_UE_hit=13/35000 P_US_hit=13/629856
full-action n=6: words=194861 hit_words=836 final_words=706 P_UH_hit=836/194861 P_UE_hit=19829/14700000 P_US_hit=773/11337408
intervention growth_only_horizon_5: min=3 minus1_fails=True
intervention growth_only_horizon_6: min=3 minus1_fails=True
intervention full_actions_horizon_5: min=5 minus1_fails=True
intervention full_actions_horizon_6: min=5 minus1_fails=True
fairness: strong SCC sizes [690, 1] gouda SCC sizes [1] trivial prefix ['disrupt_0', 'disrupt_2']
nontrivial fair walk length 246 sha256 8f96fea0938c35bf4d4bf1ed6edd160950164193e271d4ebb9c2007c54330667
wrote .../data/results.json
wrote .../data/fairness_walks.json
```

### 2. Test suite

```
python3 -m pytest -q test_scheduler_info.py
```

Output: `16 passed in 3.00s` (exit code 0). Tests assert exact Stage-1 counts, exact
rarities, per-word UE/US equality disruption-free, exact trace classes/sizes/varying-I,
word-level TV, terminal exact products, theorem sandwich equalities/inequalities for all
six scenarios plus all-goal-word deterministic lower bound, intervention game optima,
fairness SCC sizes and full replay of both nontrivial fair walks, selection-bias ratios,
and exact-field hygiene (no unnoted floats).

### 3. JSON and note validation

```
python3 -m json.tool data/results.json > /dev/null
python3 -m json.tool data/fairness_walks.json > /dev/null
wc -w notes/spontaneous_organization/programs/B_scheduling_team1.md
```

Outputs: both JSON valid (`json_ok`); note word count `226` (<=250).

### 4. Exact key numbers (recomputed from `data/results.json`)

```
path nd5 1/8 1/8 1/8 nd6 7/32 7/32 7/32 classes 32 goalclasses 4
path term 160 35 7/32 7/32 64 6.0
path theorem exact b_min*p=14 TVword(UE,UH)=7/20
path intervention full5=5 full6=5 growth5=3 growth6=3
path fairness strong=[706,1] gouda=[1] walk_len=306 sha=6ad2c3b9b19cc4a69f1af5aa9c844c6b88f0e4800fa68a9934ee9694801d44d9
cycle nd5 13/128 13/128 13/128 nd6 53/156 11/32 11/32 classes 80 goalclasses 9
cycle term 624 212 53/156 11/32 512 9.0
cycle theorem exact b_min*p=176 TVword(UE,UH)=21/208
cycle intervention full5=5 full6=5 growth5=3 growth6=3
cycle fairness strong=[690,1] gouda=[1] walk_len=246 sha=8f96fea0938c35bf4d4bf1ed6edd160950164193e271d4ebb9c2007c54330667
```

Additional exact certificates in `data/results.json`:
- `graphs.path.fixed_length_non_disrupt.5.theorem_sandwich.exact_lower_product_times_p = 4`
- `graphs.cycle.fixed_length_non_disrupt.5.theorem_sandwich.exact_lower_product_times_p = 26`
- `graphs.path.fixed_length_full_actions.5.theorem_sandwich.exact_lower_product_times_p = 866/125`
- `graphs.cycle.fixed_length_full_actions.5.theorem_sandwich.exact_lower_product_times_p = 26`
- All theorem scenarios have `lower_bound_holds_exact=true` and `upper_bound_holds_exact=true`.

### 5. Git / staged state

```
git diff --cached --name-only | wc -l  -> 0
git status --short | grep -E "b_scheduling|B_scheduling_team1"  (new files are inside
untracked directory entries `?? experiments/spontaneous_organization/` and
`?? notes/spontaneous_organization/`, shared with concurrently created peer lanes)
```

No files were staged; no frozen prior tree files were modified by this lane. (The working
tree already had pre-existing Autonomous Organization Stage-1 modifications before this
lane started; those are untouched.)

## Primary-source evidence (external literature; exact citations)

All sources below were fetched/read directly via `web_search`/`fetch_content`; result
snippets were treated only as leads. Exact URL/page/equation references are also in
`REPORT.md` §Prior art.

- **Todorov (2006), NIPS 19:1369–1376**, `Linearly-solvable Markov decision problems`.
  Read eq. (4): `r(i,u)=KL(p_i(u)||p_i(0))`; "control cost" penalizing KL divergence
  between controlled and uncontrolled transition probabilities; p. 2 of PDF.
  https://proceedings.neurips.cc/paper/2006/file/d806ca13ca3449af72a1ea5aedbed26a-Paper.pdf
- **Chatterjee & Diaconis (2018), Ann. Appl. Probab. 28(2):1099–1135**, DOI
  10.1214/17-AAP1326; arXiv:1511.01437. Abstract/main theorem read: sample size about
  `exp(D(nu||mu))` necessary and sufficient for accurate importance sampling.
  https://arxiv.org/abs/1511.01437
- **Apt, Pnueli & Stavi (1984), Theoret. Comput. Sci. 33(1):65–84**, DOI
  10.1016/0304-3975(84)90103-8. Read p. 68: fair execution definition (enabled infinitely
  often ⇒ scheduled infinitely often) and justice definition (continuously enabled beyond
  some point ⇒ scheduled infinitely often), citing Lehmann–Pnueli–Stavi 1981 (LNCS 115,
  pp. 264–277, DOI 10.1007/3-540-10843-2_22).
  https://ir.cwi.nl/pub/10280/10280D.pdf
- **Gouda (2001), WSS 2001, LNCS 2194:114–123**, DOI 10.1007/3-540-45438-1_8. Read p. 120
  strong-fairness definition and Theorem 8 pp. 120–121 (finite-state weak stabilization +
  strong fairness ⇒ stabilization, with target closure hypothesis).
  https://www.cs.utexas.edu/~gouda/papers/conference/The%20Theory%20of%20Weak%20Stabilization.pdf
- **Yamauchi, Tixeuil & Yamashita (2012), RIMS Kôkyûroku 1799:103–110**,
  `Probabilistic Stabilization under Probabilistic Schedulers`. Read pp. 104–108:
  probabilistic scheduler, weak/probabilistic stabilization, regularity condition,
  Theorem 3 p. 108 (`tau*<∞` under oblivious central probabilistic schedulers).
  https://www.kurims.kyoto-u.ac.jp/~kyodo/kokyuroku/contents/pdf/1799-17.pdf
- **Diekert (1990), STACS 90, LNCS 415:138–151**, `Combinatorial Rewriting on Traces`
  (preprint inspected pp. 37–50). Read p. 38: free partially commutative monoid
  `M=X*/{ab=ba | (a,b)∈I}`; elements are traces (Mazurkiewicz 1977; Cartier–Foata 1969).
  https://www.mat.univie.ac.at/~slc/s/sc22diekert.pdf
- **Lamport (1978), Commun. ACM 21(7):558–565**, DOI 10.1145/359545.359563. Read
  pp. 559–561: happens-before partial order definition and "It is only the partial
  ordering which is uniquely determined by the system of events."
  https://www.cs.purdue.edu/homes/bb/cs542-20Spr/readings/ds/clocks-lamport-78.pdf
- **Herlihy & Wing (1990), ACM TOPLAS 12(3):463–492**, DOI 10.1145/78969.78972. Read
  pp. 468–469: history and real-time partial order `<H`, linearizability definition,
  "We call S a linearization of H." Used for terminology only; our trace classes are
  Mazurkiewicz classes, not object linearizations.
  https://www.cs.columbia.edu/~wing/publications/HerlihyWing90.pdf
- **Mendes, Henriques, Remy, Carneiro, Monteiro & Chaouiya (2018), Frontiers in
  Physiology 9:1161**, DOI 10.3389/fphys.2018.01161. Read abstract and Markov-chain
  reachability setup for asynchronous logical models.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC6137237/
- **Shreim, Berdahl, Greil, Davidsen & Paczuski (2010), arXiv:1003.2120**, `Attractor and
  Basin Entropies of Random Boolean Networks Under Asynchronous Stochastic Update`.
  Abstract read only (stochastic asynchronous update as probability evolution).
  https://arxiv.org/abs/1003.2120
