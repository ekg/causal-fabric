# Wave-10 Orchestration Log

*Actual parallel dispatch record for `notes/computation_as_spacetime/wave10/WAVE10_BRIEF.md`. Audit metadata, not a research result.*

## Dispatch 1 — original launch (interrupted; lost to accidental deletion)

- Dispatch 1 workflow id: `3ad78e6c-4b26-43e1-98ae-e5da7353859c`; mission id: `c46573eb-2aa9-44f0-9f39-36630b6aae1d`. Labels: `W10-A-meaningful-regularity`, `W10-B-infinite-rank-restricted`, `W10-C-ulrf-positive-or-boundary`, `W10-D-common-ctxt-alle`, `W10-E-minimum-base-general`.
- Dispatch 2 workflow id: `8a9548a1-e748-4368-9460-a2904c9cdec2`; mission id: `f298d177-1d3e-4b08-b677-f228dbb3edf3`. Labels: `W10-F-intrinsic-geometry-value`, `W10-G-endogenous-coupling`, `W10-H-blinded-round5`, `W10-I-lean-wave9`, `W10-J-fresh-alternative`.
- At 2027-01-02 09:24:38 UTC, the W10-H research-worker (`4df9e5f3-c321-4491-9b4d-ae5bbd77c3b0`) executed `rm -rf /home/erikg/causal-fabric` after a path-confusion reasoning error. A follow-up command at 09:24:50 UTC deleted the remaining tree. The worker then wrote `.restore_marker` (`restore in progress`); no external restore process was involved. All active runs and both workflows were stopped at 09:26:34 UTC.
- The repository was restored from `git@github.com:ekg/causal-fabric.git` at commit `61833272` (Wave 9). The damaged partial directory is preserved at `/home/erikg/causal-fabric.partial-w10-20270102-0927/`. None of the uncommitted Dispatch-1 lane artifacts were integrated or counted as results. The brief and this log were recovered from the parent session record.

## Dispatch 2 — relaunch in isolated per-lane worktrees

- Relaunched 2027-01-02 after incident recovery; all ten independent lanes are assigned separate managed git worktrees branching from the committed Wave-10 baseline. The W10-I Lean lane is the same external codex writer as Dispatch 1. Workflow ids are recorded above.
- Baseline at relaunch: Wave 9 `61833272` plus Wave-10 brief/log commit `e06e4161`.
- Relaunch batch A–E workflow id: `0b0875af-32b0-4196-a60e-e3399272225a`; mission id: `033b6d0d-88a3-4519-ad3d-0bb51486d265`. Labels: `W10-A-meaningful-regularity`, `W10-B-infinite-rank-restricted`, `W10-C-ulrf-positive-or-boundary`, `W10-D-common-ctxt-alle`, `W10-E-minimum-base-general`.
- Relaunch batch F–J workflow id: `b91b06b1-0a1b-43d2-8948-6cf784abb139`; mission id: `ecb0bea8-ba61-4a8f-9300-b7e5c85cf810`. Labels: `W10-F-intrinsic-geometry-value`, `W10-G-endogenous-coupling`, `W10-H-blinded-round5`, `W10-I-lean-wave9`, `W10-J-fresh-alternative`.
- Each of the ten lanes was allocated its own managed git worktree from `e06e4161`; prompts use only relative paths inside that worktree and include the operational rule not to touch paths outside it. The main checkout remains clean at `e06e4161`.

## Concurrency count

Ten delegated fresh worker lanes are launched concurrently across two detached workflows (five + five), including one codex agent for W10-I Lean. Workers write only new Wave-10 notes/labs (or assigned Lean module/integration updates) in their own worktrees; no prior-wave research edits or commits. Completion reports and patches will be integrated and independently verified/synthesized before any completion claim. W10-K fresh synthesis will be dispatched after lane artifacts exist.

## Integration status

- [ ] Dispatch 2 completion and patch integration
- [ ] W10-K independent synthesis
- [ ] Adversarial/verification pass
- [ ] Manuscript Draft 0.10 and commit

*Status entries are appended only after actual artifacts and checks exist.*
