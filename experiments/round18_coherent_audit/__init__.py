"""Independent Round-18 audit lane `round18_coherent_audit`.

Audits the central claims of `round18_coherent_obstruction` (R18COBS-) and
`round18_coherent_construction` (R18CCOH-) plus the committed Round-17 claims
they cite.  Committed targets are read only as text/JSON/TSV (never imported
or edited).  All arithmetic is exact (int/Fraction); no floats, RNG, clock or
sibling import.
"""
