# Stage-4 Prior Art: Vector-Clock Metadata, Snapshots, and Termination Deadlines
**Scope.** Bounded memo from Stage-3 `distributed_causality.md`, `prior_art_audit_ergo.md`,
`source_validation.json`, and two quick searches. Not exhaustive; **no priority/optimality claim**.
"Verified" means bibliographic/source-level checking, not independent theorem replay.
## Established literature
1. **Fidge (1988).** *Timestamps in Message-Passing Systems That Preserve the Partial Ordering*,
   11th Australian Computer Science Conference. The source-validated PDF supports attribution of
   vector-style causal timestamps preserving happened-before: direct prior art for message metadata.
2. **Mattern (1989).** *Virtual Time and Global States of Distributed Systems*, in *Parallel and
   Distributed Algorithms*, North-Holland, pp. 215–226. Details/PDF were located; it treats vector
   time and consistent global states. No theorem label or proof was independently checked.
3. **Metadata size caveat.** A dense `n`-process vector normally has `n` counters, but this is not a
   universal bit-size theorem: counter widths, event rates, IDs, sparsity, compression, and updates
   matter. Neither paper bounds every sparse/compressed/history encoding or proves Stage-4 optimal.
4. **Chandy–Lamport (1985).** *Distributed Snapshots: Determining Global States of a Distributed
   System*, ACM TOCS 3(1):63–75, DOI `10.1145/214451.214456`. Markers record consistent global
   states without stopping computation; stable-property/termination detection are applications.
   Channel state and control messages are resources, not free coordination.
5. **Snapshot caveats.** The protocol assumes its reliable communication model (FIFO channels in the
   standard presentation), not arbitrary failures/free collection. A consistent cut is not a
   wall-clock instant; the paper gives neither a physical deadline guarantee nor an optimal monitor.
6. **Halpern–Moses (1990).** *Knowledge and Common Knowledge in a Distributed Environment*, JACM
   37(3):549–587, DOI `10.1145/79147.79161`. Quick checking located its termination-detection
   overhead-message lower-bound discussion and knowledge-gain argument. No theorem number was
   verified; any use must retain the paper's model and quantifiers.
7. **Deadline caveat.** Global quiescence detection is stronger than one local observation. Causal,
   logical-time, and wall-clock deadlines differ. These sources supply no free clock, synchronizer,
   failure detector, termination oracle, or interchangeable deadline semantics.
## Boundary for Stage 4
8. **Established, not new:** vector/causal timestamps, metadata-bearing messages, consistent
   snapshots, knowledge-based termination, and nontrivial control/state costs.
9. **Stage-4 work to delimit:** its precise deadline-indexed observer model, timing/delivery semantics,
   exact metadata/communication/memory/initialization charges, and any proved tradeoff, lower bound,
   protocol, counterexample, or finite certificate. Any novelty is model/theorem-specific; the
   citations neither establish it nor validate the Stage-4 cost ledger.
10. **Artifact limitation.** No Stage-4 result artifact was present at the checked path when written.
    This is a prior-art boundary, not certification of a completed theorem or optimality result.
## Cost-optimality/tradeoff audit conditions
- State process count, executions, adversary, per-execution/uniform deadline, schedule quantifier,
  correctness condition, topology/ID/initialization knowledge, and encoding/counter-width convention.
- Expose synchrony, timeouts, failures, channel order/reliability, delivery-before-deadline, and clock
  assumptions. Physical timeouts/deadlines may themselves require a charged timing service.
- Separate vector components, counter/ID bits, message copies, control messages, stored records,
  initialization, readout, and collection. A scalar "total cost" needs declared weights.
- Compare dense and sparse/compressed timestamps and causal histories. Correct metadata does not
  imply size/cost optimality; an anonymous-monitor bound need not cover identified protocols.
- Chandy–Lamport and Halpern–Moses costs do not automatically transfer to another statistic,
  deadline, or model. A successful provenance repair does not prove arbitrary-encoding minimality.
- Exact replay can certify finite instances; general lower bounds/deadline guarantees need proofs
  with all timing, delivery, encoding, and resource hypotheses explicit.
## Citations and residual caveats
- Fidge PDF (course archive; no DOI asserted): <https://www.cs.uky.edu/~manivann/cs570/Fidge.pdf>.
- Mattern PDF: <https://pages.cs.wisc.edu/~remzi/Classes/739/Papers/mattern89.pdf>;
  ETH index: <https://vs.inf.ethz.ch/publ/bibtex.html?file=papers%2FVirtTimeGlobStates>.
- Chandy–Lamport: <https://doi.org/10.1145/214451.214456>;
  author PDF: <https://lamport.azurewebsites.net/pubs/chandy.pdf>.
- Halpern–Moses: <https://doi.org/10.1145/79147.79161>;
  author-hosted PDF: <https://groups.csail.mit.edu/tds/papers/Halpern/JACM90.pdf>.
- Bibliographic checks do not validate Stage-4 schedules, Lean statements, resource ledgers, or
  novelty. Modern compressed clocks, provenance, runtime verification, termination detection, and
  timed monitoring remain outside this bounded memo.