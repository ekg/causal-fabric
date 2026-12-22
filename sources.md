# Source audit

This file is maintained by the source-and-theorem lane and integrated by the coordinator. Record exact versions, theorem numbers, fields, hypotheses, source URLs, correction status, independent expositions, and formalization scope. Do not infer a theorem from a headline or treat a formalized statement as proving surrounding prose.

## Claim ledger protocol

Integrated `claims.tsv` columns: `id`, `claim`, `status`, `evidence`, `source`, `assumptions`, `strongest_objection`, `owner`, `round`.

Lane-local claim ledgers live under `sources/` or `experiments/<lane>/claims.tsv` to avoid write conflicts. The coordinator merges them.
