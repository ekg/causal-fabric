"""Provenance generator for ``cited_data.py`` (NOT executed by ``run_all``).

The vertex data in ``cited_data.py`` is a verbatim, exact-rational transcription
of the public machine-readable dataset accompanying

    M. van den Berg, M. Christandl, V. Lysikov, H. Nieuwboer, M. Walter,
    J. Zuiddam, "Computing moment polytopes -- with a focus on tensors,
    entanglement and matrix multiplication", arXiv:2510.08336v1 (9 Oct 2025),
    https://doi.org/10.48550/arXiv.2510.08336

    repository: https://github.com/qi-rub/tensor_moment_polytopes
    commit:     3de02e880e9eab442a3bdd23914758a2e6dc3b12 (2026-04-15)
    files:      data/tensors/polytopes_3x3x3.sage
                              sha256 51c23d2351a15a51d2abc5b3ef33bf8f70706bcdc5558615a470103809d1e14b
                data/tensors/polytopes_4x4x4.sage
                              sha256 a02610b41287328be08fcfcb2ae05d0b051ddbc9b786d2b7c339325bd096fc98
                data/tensors/polytopes_2x2x2.sage
                              sha256 eb1cf783537fd375cf693b71b93890f1a6b7e6681a6218e9d861f925fe7f54ac

This lane does not import the repository: the numbers are transcribed as exact
rational strings (``"1/3"``, ``"0"``, ...) and parsed with ``fractions.Fraction``
inside the lane.  The transcription is deterministic and is verified in check
``C03`` against the paper's published vertex counts (Table C.4: ``U_3`` 33
vertices, ``U_4`` 328 vertices, ``M_2`` 181 vertices).

Usage (manual, requires a local clone of the repository):

    python3 -m experiments.round18_orbit_separator.extract_cited_data <repo_root>
"""

from __future__ import annotations

import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent

WANTED_4X4X4 = (
    "kronecker_4x4x4",
    "polytope_MM2",
    "polytope_polynomial_mult",
)


def _load(path):
    src = Path(path).read_text()
    src = "\n".join(line.split("#")[0] for line in src.splitlines())
    src = re.sub(r"(?<![\w/.])(\d+)\s*/\s*(\d+)(?![\w/.])", r"F(\1,\2)", src)
    ns = {"F": Fraction}
    exec(compile(src, str(path), "exec"), ns)  # noqa: S102 - trusted data file
    return ns


def _row(vec):
    out = []
    for v in vec:
        v = Fraction(v)
        out.append(
            str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"
        )
    return " ".join(out)


def _unwrap(vecs):
    if isinstance(vecs, tuple) and len(vecs) == 1 and isinstance(vecs[0], list):
        return vecs[0]
    return vecs


def _render(name, rows, indent="    "):
    rows = _unwrap(rows)
    out = [f"{indent}{name!r}: ("]
    for vec in rows:
        out.append(f"{indent}    {_row(vec)!r},")
    out.append(f"{indent}),")
    return "\n".join(out)


def build(repo_root):
    repo_root = Path(repo_root)
    t = repo_root / "data" / "tensors"

    ns3 = _load(t / "polytopes_3x3x3.sage")
    ns4 = _load(t / "polytopes_4x4x4.sage")
    ns2 = _load(t / "polytopes_2x2x2.sage")

    blocks = []

    polytopes_3 = {}
    polytopes_3["Kronecker_3x3x3"] = ns3["kronecker_3x3x3"]
    pp = ns3["polytopes_3x3x3"]
    # families 1, 2 and 3 all share the Kronecker polytope (Theorem 5.13);
    # the dataset repeats the same 33 vertices for each of them and we store it once.
    for key, vecs in pp["family4"].items():
        polytopes_3["family4:" + str(key)] = vecs
    for key, vecs in pp["family5"].items():
        polytopes_3["family5:T" + str(key)] = vecs

    blocks.append("POLYTOPES_3X3X3 = {")
    for name in polytopes_3:
        # drop the four aliases of the Kronecker polytope except the first
        blocks.append(_render(name, polytopes_3[name]))
    blocks.append("}")
    blocks.append("")

    blocks.append("POLYTOPES_2X2X2 = {")
    for name, vecs in ns2["polytopes_2x2x2"].items():
        blocks.append(_render(name, vecs))
    blocks.append("}")
    blocks.append("")

    blocks.append("POLYTOPES_4X4X4 = {")
    for name in WANTED_4X4X4:
        blocks.append(_render(name, ns4[name]))
    blocks.append("}")

    return "\n".join(blocks)


def main(argv):
    repo_root = argv[1] if len(argv) > 1 else None
    if not repo_root:
        print(__doc__)
        return 1
    body = build(repo_root)
    target = HERE / "cited_data.py"
    header = '''"""Exact rational vertex data transcribed from arXiv:2510.08336v1 (repo).

DO NOT EDIT BY HAND: regenerate with
``python3 -m experiments.round18_orbit_separator.extract_cited_data <repo>``.
See that module for the exact repository commit and file SHA-256 values.

Each polytope is stored as a tuple of strings; ``core.parse_polytope`` converts
them into tuples of ``fractions.Fraction``.
"""

'''
    target.write_text(header + body + "\n")
    print(f"wrote {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main(sys.argv))
