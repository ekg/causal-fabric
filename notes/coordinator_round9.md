# Coordinator working notes — Round 9 (emergent computational structure / CRG)

Goal id: `mxyix18n-ylh23w`. Active goal tasks: `renorm-model`, `renorm-dynamics`, `object-discovery`, `scale-geometry`, `adversarial-novelty`, `verification-synthesis`.

## Wave state (working)

Round-9 brief/lane board committed on `main` at `73744f9`. Twenty isolated worktrees/branches `round9/<lane>` launched in two 12+8 CLI swarms because the pi-subagents core tool was unavailable in the parent session; each worker owns only its lane dir/test and commits in its worktree. Wave-1 lanes:

`renorm-model`, `renorm-compose`, `renorm-additive`, `renorm-nonlinear`, `renorm-frame`, `object-theory`, `object-rule110`, `object-rule184`, `source-audit`, `lean-renorm`, `renorm-bench`, `renorm-spec-adv`, `renorm-horizon`, `renorm-natural-boundaries`, `renorm-selfsimilar`, `object-rule54`, `object-intervention`, `renorm-geometry`, `renorm-adv`, `object-adv`.

Logs: `/tmp/round9_logs/<lane>.log`; exit codes `/tmp/round9_results/<lane>.exit`; prompts `/tmp/round9_prompts/<lane>.md`; runner scripts `/tmp/round9_wave1.sh`, `/tmp/round9_wave1b.sh`; processes `round9-wave1`, `round9-wave1b`.

## Provisional mathematical picture (coordinator scratch; not a claim until lane proof/audit)

Canonical block transducer: width \(w\), state \(x\in\mathrm{GF}(2)^w\), boundary input \(u=(u_L,u_R)\), output current boundary edge pair \(y=(x_0,x_{w-1})\). For radius-one linear rule coefficients \((a,b,c)\) (`a` left, `b` center, `c` right):
\[
x_{t+1}=A_w x_t+B_w u_t,\qquad y_t=C_w x_t,
\]
where \(A_w\) is tridiagonal with diagonal \(b\), subdiagonal \(a\), superdiagonal \(c\); \(C_w\) has rows \(e_0^T,e_{w-1}^T\). For finite horizon with observations \(t=0,\ldots,T\), states are equivalent iff their difference lies in \(\bigcap_{t=0}^T\ker(C_w A_w^t)\); exact linear quotient dimension \(r(w,T)=\operatorname{rank}(C,CA,\ldots,CA^T)\), state count \(2^{r}\), state bits \(r\) (except w=1 output rank 1).

Coordinator small exact diagnostic suggests (to be verified/proved by lanes, not yet claim):
- linear parts with \(a=c=0\) (Rules 0/204 and affine complement 255): \(r(w,T)=\min(w,2)\) for \(w\ge2\), 1 for \(w=1\), independent of T → H1 constant.
- one-sided propagation rules (linear parts 60/102/170/240): \(r(w,T)=\min(w,T+2)\) for \(w\ge2\) (with declared output convention observations 0..T), yielding fixed-T saturation constant in w, log scaling if \(T=\Theta(\log w)\), and linear/boundary-proportional when \(T\ge w\).
- two-sided Rules 90/150: \(r(w,T)=\min(w,2T+2)\) for \(w\ge2\): two boundary wavefronts advance one cell per step → slope 2; fixed-T saturation; log/linear regimes under horizon scaling; dyadic self-similarity candidates under Frobenius/block renormalization.
- Spatial merge/compose-minimize: composing minimized subblocks then minimizing globally must equal direct width composite behavior; local product state dimensions can exceed direct exact \(r(kw,T)\); overlap/redundancy removal yields strict compression and scale sequence \(r_k\min(2^k,\alpha T+2)\). This is a candidate exact composition+minimization CRG theorem for additive blocks.
- Further checks needed for nonlinear rules, fixed-background vs all-states, output conventions, ring/open vs port gluing, and clock/interface accounting.

## Required upcoming integration

- Merge selected lane branches; inspect notes/claims/tests/manifests; reconcile model conventions into one canonical `renorm-model` reference.
- Ensure at least one complete proved/all-scale theorem or explicit counterexample for `renorm-dynamics` (candidate: exact finite-horizon additive observability theorem + composition/minimization compression and hypothesis regimes/counterexamples).
- Ensure `object-discovery` has constructive algorithm + exact moving-object certificate (Rule 110/184/54) with sensors/actuators/memory/environment and alternative candidates; `object-theory`/`object-adv`/`object-intervention` supply precise definitions/negative controls.
- `scale-geometry`: frame/coarse-graining/natural-boundary/effective-geometry exact results.
- `adversarial-novelty`: independent adversarial lane(s) + source ledger `sources/round9_*`.
- `verification-synthesis`: integrate all claims via `tools/build_claims.py` with unique Round-9 prefixes, extend `tools/verify_manifests.py`, add `Round9` Lake target if Lean core delivered, update `tools/reproduce.sh` full, `GOAL_SPEC/ASSUMPTIONS/COUNTEREXAMPLES/REFINEMENT/STATUS/README`, write `report_round9.md` with required closing fields, run quick reproduction, push `origin/main`, then evaluate goal tasks/completion with independent auditor.

## Additive finite-horizon formula — coordinator proof sketch (needs lane/auditor confirmation before claim)

Let output convention be current edge pair \(y_t=C_w x_t=(x_{0,t},x_{w-1,t})\) observed at \(t=0,\ldots,T\). For linear part with coefficients (a=left, b=center, c=right):
- \(a=c=0\): \(C\) constant under \(A=bI\); rank \(r(w,T)=\min(w,2)\) (and 1 at w=1).
- exactly one of a,c =1 (60/102/170/240 linear parts): rows from the fixed edge stay in span; rows from the moving edge advance one coordinate per step, giving \(r(w,T)=\min(w,T+2)\).
- a=c=1 (90/150): left-edge rows \(e_0^T A^t\) span coordinates 0..t (by induction via path adjacency/loop); right-edge rows span w-1-t..w-1; union rank \(\min(w,2T+2)\). Affine constants cancel in state differences so quotient size is unchanged; rule255 linear part 0 same rank as rule0/204.
- For dyadic spatial merge \(w_k=2^k\) (or merge two equal blocks), quotient composition preserves external behavior, so global minimized state bits equal \(r(w_k,T)\) while the product of separately minimized blocks has exponent at most \(r(w_1,T)+r(w_2,T)\); strict compression whenever those overlap/saturate. Scaling regimes: fixed T → H1 constant saturation; T=Theta(log w) → H2 logarithmic state bits; T=Theta(w) → H3 linear/boundary-proportional state bits and H4 exponential state count \(2^{Theta(w)}\)/table entries; H5 needs dyadic/operator self-similarity separate certificate (Rule90/150 Frobenius dyadic structure candidate). Fixed background vs all-states requires reachability restriction and is separate.

## Session restart and live swarm dispatch (this session)

Previous session's CLI-launched worktrees (`round9/*` at 73744f9) produced no commits (empty logs/results); they were removed. Main now has commits `ad679c4` (notes), `097f74c`/`02cb5b9` (coordinator additive finite-horizon certificate), and `469490e` (Round-9 claims-ledger prefixes + `verify_round9` manifest checker).

Wave 1 `subagent` swarm dispatched (14 concurrent workers, isolated git worktrees from `469490e`, model `lunaroute/deepseek-4.1-flash-1214`, reasoning max):
`renorm-model`, `renorm-compose`, `renorm-additive`, `renorm-nonlinear`, `renorm-frame`, `object-theory`, `object-rule110`, `object-rule184`, `source-audit`, `lean-renorm`, `renorm-bench`, `renorm-horizon`, `renorm-geometry`, `renorm-natural-boundaries`.
Prompt files: `/tmp/round9_prompts2/<lane>.md`.

Wave 2 (to dispatch after wave 1 returns): `renorm-selfsimilar`, `object-rule54`, `object-intervention`, `renorm-spec-adv`, `renorm-adv`, `object-adv`.

Integration checklist: merge lane branches; re-run every lane `run_all` + pytest in the integrated tree; verify manifests (`verify_round9`); reconcile model conventions; `build_claims.py`; add `Round9` Lake target if Lean lane delivered; update reproduce.sh full; update GOAL_SPEC/ASSUMPTIONS/COUNTEREXAMPLES/REFINEMENT/STATUS/README/report_round9.md; run `bash tools/reproduce.sh --quick`; commit + push `origin/main`; complete goal tasks in order with evidence.

## Final Round-9 integration (this session)

All 20 lanes completed and merged onto `main` (14 wave-1 + 6 wave-2): `renorm-model`, `renorm-compose`, `renorm-additive`, `renorm-nonlinear`, `renorm-frame`, `object-theory`, `object-rule110`, `object-rule184`, `source-audit`, `lean-renorm`, `renorm-bench`, `renorm-horizon`, `renorm-geometry`, `renorm-natural-boundaries`, `renorm-selfsimilar`, `object-rule54`, `object-intervention`, `renorm-spec-adv`, `renorm-adv`, `object-adv`.

Integration actions: merged 20 lane branches as merge commits; added `Round9` Lake target (`proofs/lean/lakefile.toml`); `tools/build_claims.py` retains Round-9 prefixes (20 ledgers; 1750 integrated claims, 288 Round-9); `tools/verify_manifests.py` verifies 19 Round-9 manifests / 142 Round-9 hashes; `tools/reproduce.sh --full` includes all 19 experiment lane reruns; additive proof Case-2 orientation erratum fixed in `round9_renorm_additive/notes.md` with updated manifest hash; wrote `report_round9.md`; updated `GOAL_SPEC.md` (G4), `ASSUMPTIONS.md` (E1–E7), `COUNTEREXAMPLES.md`, `REFINEMENT.md` (R10–R11), `STATUS.md`, `README.md`.

Selected frontier: additive finite-horizon boundary-transducer rank theorem `r(w,T)=min(w,(a+c)T+2)` (proved + independently replicated), compose→minimize strict-compression criterion (`beta<w`), dyadic H1–H4 regime table, Frobenius/H5 weak vs strong split; constructive Rule-184/54/110 moving-region certificates with sensor/actuator/memory/environment extraction and adversarial comparison; source novelty `partially_novel` at most.

Final verification command: `bash tools/reproduce.sh --quick` (seed, full pytest, Lake build, manifests) — run after this commit.
