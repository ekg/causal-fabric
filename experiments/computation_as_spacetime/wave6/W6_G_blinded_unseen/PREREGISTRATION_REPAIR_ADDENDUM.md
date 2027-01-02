# W6-G — Pre-Registration Repair Addendum (post-adversarial-review)

*Frozen `PREREGISTRATION.md` is preserved byte-identically (SHA-256
`2fb06f40ab97ec9f01afba05b0264ffdb295a9e4a628e04c18c1544bdb2cb251`).  This
addendum records protocol and reporting repairs after
`notes/computation_as_spacetime/wave6/ADVERSARIAL_REVIEW_WAVE6.md`; it does not
change the declared families, configs, seeds, observer decision logic, or any
pre-registered numeric band.*

## HIGH-1 — Secret-salt bundle order and public_ids

The original deterministic bundle order and `public_id = SHA256("W6G_PUBLIC_TOKEN_v1|split|index")[:16]`
scheme allowed a protocol-aware observer to reconstruct the `(block, replicate,
config, family, seed)` spec item from bundle position or `public_id`.  Repair:

- The orchestrator draws a fresh 16-byte secret `salt = os.urandom(16)` and keeps
  it in memory.  It is passed **only** to the generator subprocess via the
  `W6G_SALT_HEX` environment variable (never in generator argv/cwd, public
  bundle, observer sandbox, or observer argv/env/cwd).
- The generator shuffles the bundle with a Fisher-Yates RNG seeded by
  `SHA-256("W6G_PUBLIC_TOKEN_v1|salt_hex|bundle_order|split")` and assigns
  `public_id = SHA-256("W6G_PUBLIC_TOKEN_v1|salt_hex|split|index")[:16]`.
- Before any observer launch, the orchestrator persists
  `SHA-256(raw_salt)` as `salt_commitment_sha256` in
  `commitment/truth_commitment.json` and in `protocol_log.json`.  The salt hex
  is not written anywhere before the observers exit.
- After the official observer and both audit observers have exited and their
  predictions are copied out, the orchestrator writes
  `commitment/salt_reveal.json` (salt hex + commitment check + observer end
  timestamp) and records it in `protocol_log.json`.
- `audit_blinding.py` audits the mapping: with the revealed salt the
  position/public_id -> spec/truth reconstruction matches 144/144 public ids and
  144/144 truth records; the legacy public-constant id formula matches 0, and
  legacy/canonical orderings do not reconstruct the truth without the secret.
  The independent verifier reruns this audit and generator deterministic replay
  with the revealed salt.
- Public metadata schema is unchanged; predictions/features are unchanged
  because the frozen observer is order/id-invariant.

## HIGH-2 — S1(iii) overlap reported as failed on both criteria

The frozen one-sided check `AUC(2D vs control) <= 0.75` is non-informative for
"overlap" and passes extreme anti-overlap; this was a pre-registration design
error.  The frozen check is retained in `prereg_checks` for traceability, and a
two-sided overlap check `0.25 <= AUC <= 0.75` is added in both
`evaluator.py` and `independent_verify.py`.

S1(iii) is recorded as **failed** on both:
- median `cone_exponent` difference `0.17747 > 0.15` (predicted <= 0.15), and
- two-sided AUC `0.171875` is outside `[0.25, 0.75]` (strong evidence against
  overlapping slope distributions, not support for them).

The README and lane note no longer claim "8/9 S1 sub-checks pass" or treat the
one-sided AUC check as support for overlap.  The surviving surprising result is
the naive-classifier false-positive rate (48/48 controls assigned `2D`).

## MEDIUM-1 — Effective sample size and Wilson intervals

`geom_1d`/`geom_2d` graphs are deterministic from `(family, L, nx, ny)`; there
are **32 distinct geometry structures** (16 1D + 16 2D).  Each appears three
times across Block A and Block B replicates/relabellings (Block B repeats the
same graphs with different public labels and seeds).  The 96 geometry/144 total
examples are not independent Bernoulli trials.  Wilson 95% intervals are
reported only as i.i.d.-only/illustrative and do not represent sampling
uncertainty over independent structures.  P2 (Block A/B balanced accuracy
difference <= 0.05) is guaranteed by the frozen observer's label-invariance and
is reported as such, not as an independent block replication.

## MEDIUM-2 — Isolation scope and observer self-probe

- All observer sandboxes (official + invariance + label-shuffle) are launched in
  a fresh temp root **outside** `run_eval`, with the private truth directory in
  a separate tree.  The temp root is removed after the run; the log records its
  path, file inventories, and removal.
- The private truth directory is kept mode `0o0` continuously through every
  official and audit observer subprocess and restored only after all observer
  runs finish.
- For each observer subprocess the orchestrator probes the private path, and
  the observer process itself attempts a direct open of a restricted path
  supplied on **stdin** (never in its argv/env/cwd) before installing its
  in-process audit hook; each observer writes `observer_self_report.json` with
  the observed `PermissionError` result (no path text).  All probes must report
  `PermissionError`.
- Isolation is **local cooperative code hygiene only**: separate processes,
  `python3 -I`, minimal env, fresh sandbox dirs, and a self-installed open audit
  hook in the cooperative frozen observer.  It is **not** OS confinement
  (no namespaces, seccomp, container, MAC, or separate uid).  Timestamps and
  commitment ordering are local wall-clock/filesystem evidence only; no
  third-party timestamping or transparency log is claimed.  Labels remain
  public in the bundle and are ignored by the frozen observer; A5 certifies the
  frozen observer's label-invariance, not that labels are hidden.

## MEDIUM-3 — Matched feature vector wording

Only the listed **global count/degree feature vector**
`(n_events, n_sources, n_edges, max_level, #in-degree==5, #out-degree==5, n_components)`
is matched across families (plus the construction's full in/out degree
histograms and cycle rank).  These are not "all local statistics": local
ancestry/ball structure (`m2`, `m3`) is deliberately **not** matched and is the
signal the observer uses.  The metadata baseline can only distinguish classes
through this matched global count/degree vector (hence expected balanced
accuracy 1/3), not as a universal "no local-metadata observer can recover
geometry" claim.  Wording in README/note is updated accordingly.

## MEDIUM-16 (listed as MEDIUM-12 in the repair assignment) — Independent verifier completeness

- `independent_verify.py` renames its mislabeled per-block `block_ba` to
  explicit `block_accuracy` and `block_balanced_accuracy`.
- It independently recomputes all headline numeric fields (overall/by-block/
  by-family metrics, geometry, negative control, m2/m3/slope summaries, AUCs,
  naive classifier, metadata baseline, matched-feature groups, all prereg S1
  checks incl. the two-sided AUC, repair status, effective distinct-structure
  counts) and compares them field-by-field with `evaluation.json`.
- It runs a fresh independent permutation/order-invariance audit (event id
  permutation, event/preds shuffle, and bundle example order shuffle) and checks
  identical predictions/features.
- Minor frozen-prereg drafting errata are preserved and recorded in the note:
  2D `m2` varies 11/12/13 across examples (constant within each example); P4's
  double negative is read as controls predicted 'none' >= 43/48 and controls
  predicted '1D' <= 1; the P1 parenthetical `(48/48)` typo for 1D-vs-2D remains
  as written with observed 96/96.
