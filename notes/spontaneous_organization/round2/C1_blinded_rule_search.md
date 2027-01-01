# C1 — Blinded homogeneous pair-rule search (Round 2 Program C)

*research-worker, 2027-01-01. Governing question: `DIRECTION.md`; Round 2 program C orientation.*

**Question.** Can simple permutation-equivariant local rules with no roots,
prescribed shapes, privileged sites or installed roles produce persistent
organization? This closes the outstanding blinded homogeneous rule search.

**Implementation.** Separate `generator.py`, `observer.py`, `evaluator.py`
and `run_all.py` under
`experiments/spontaneous_organization/round2/c_autonomous_discovery/c1_rule_search/`.
H360 exhaustively enumerates all 360 swap-equivariant binary pair
kernels with declared outcome weights in {0,1/2,1} (strictly containing G36=36). An outcome-independent SHA256 split
holds out 90 rules. Public cards contain only `n`, declared supplied interaction
(`K_n` or `C_n`), event law and exact local kernel. The stdlib-only observer
commits exact rational orbit-quotient profiles; the evaluator independently
recomputes truth and scores every field.

**Exact results.** 576/576 query/control worlds exact; 33,408/33,408
pre-registered fields match; 0 mismatches; all six controls PASS; deterministic
regeneration true; source audit and leak checks clean. At n=6 iid: `K_6`
284/360 active-heterogeneous (263 nonuniform, 21 uniform-stationary), 76
frozen-only, expected spatial order exactly 0 everywhere; `C_6` active
positive/negative/zero 112/98/53, frozen 31 positive/66 zero. No active
homogeneous sink and no decay/repair/role/cumulative organization occurs in
H360. Controls: `random_reset` unique active class with exact uniform
stationary distribution (TV=0), spatial order 0, disagreement 1/2; identity
frozen-only (TV=0 from iid uniform yet inactive); split anti-alignment spatial
order 2/5 on even ring; voter frozen consensus.

**Boundaries.** Supplied `K_n`/`C_n`; finite n=4..8; single-worker mechanically
role-separated run, not independent three-team human replication. Evidence:
`REPORT.md`, `evidence_record.md`, `claims.tsv`, `dispositions.md`,
`LITERATURE.md` and `data/run_manifest.json` in the run directory.
