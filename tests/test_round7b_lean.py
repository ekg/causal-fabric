"""Checker for the Round-7B Lean certificates.

Run from the repository root:
    python3 -m pytest -q tests/test_round7b_lean.py

The test compiles `proofs/lean/Round7B.lean` with Lean 4.37.1 core (no
Mathlib), discovers every `theorem` declared in the file, probes each fully
qualified theorem name with `#check`, and verifies the main results do not
depend on `sorryAx`.

Lane 8 owns only `proofs/lean/Round7B.lean`, `proofs/lean/round7b/` and this
test file, so no `[[lean_lib]] Round7B` target is added to
`proofs/lean/lakefile.toml`; the direct compile uses `lake env lean`.
If an integration step adds the Lake target, the helper below prefers
`lake build Round7B` and otherwise falls back to the direct compile.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
ROUND7B_LEAN = LEAN_DIR / "Round7B.lean"
LAKEFILE = LEAN_DIR / "lakefile.toml"

MAIN_THEOREMS = [
    "ContextualProofs.Round7B.SLP.root_val",
    "ContextualProofs.Round7B.two_pow_eq_add_prev",
    "ContextualProofs.Round7B.pow_add_le_pow_of_lt",
    "ContextualProofs.Round7B.expandFuel_length_eq_len",
    "ContextualProofs.Round7B.expandFuel_length_le_pow",
    "ContextualProofs.Round7B.SLP.expand_length_le",
    "ContextualProofs.Round7B.queryFuel_visits_le",
    "ContextualProofs.Round7B.queryFuel_correct",
    "ContextualProofs.Round7B.SLP.query_result",
    "ContextualProofs.Round7B.slp_expansion_query_bound",
    "ContextualProofs.Round7B.chain_wellFormed",
    "ContextualProofs.Round7B.expandFuel_chainNodes",
    "ContextualProofs.Round7B.chainSLP_expand_replicate",
    "ContextualProofs.Round7B.chainSLP_expand_length",
    "ContextualProofs.Round7B.queryFuel_chainNodes_exact",
    "ContextualProofs.Round7B.chainSLP_query_exact",
    "ContextualProofs.Round7B.chainSLP_expansion_query_tight",
    "ContextualProofs.Round7B.chainSLP_example_g9",
]


def _run(cmd, cwd=LEAN_DIR, timeout=300):
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def _strip_block_comments(text: str) -> str:
    return re.sub(r"/-.*?-/", "", text, flags=re.S)


def _declared_theorem_names() -> list[str]:
    """Return fully qualified names of all theorems in Round7B.lean."""
    source = _strip_block_comments(ROUND7B_LEAN.read_text(encoding="utf-8"))
    names: list[str] = []
    ns_stack: list[str] = []
    sec_stack: list[str] = []
    for raw in source.splitlines():
        line = raw.strip()
        m = re.match(r"namespace\s+([A-Za-z0-9_'.]+)", line)
        if m:
            ns_stack.append(m.group(1))
            continue
        m = re.match(r"section\s+([A-Za-z0-9_'.]+)?", line)
        if m:
            sec_stack.append(m.group(1) or "")
            continue
        m = re.match(r"end\s+([A-Za-z0-9_'.]+)?", line)
        if m:
            name = m.group(1) or ""
            if sec_stack and sec_stack[-1] == name:
                sec_stack.pop()
                continue
            if not ns_stack or ns_stack[-1] != name:
                raise AssertionError(
                    f"unbalanced end {name!r} with namespaces {ns_stack} "
                    f"and sections {sec_stack}"
                )
            ns_stack.pop()
            continue
        m = re.match(r"theorem\s+([A-Za-z0-9_'.]+)", line)
        if m:
            names.append(".".join(ns_stack + [m.group(1)]))
    assert not ns_stack, f"unclosed namespaces: {ns_stack}"
    assert not sec_stack, f"unclosed sections: {sec_stack}"
    return names


def _lakefile_has_round7b_target() -> bool:
    lakefile = LAKEFILE.read_text(encoding="utf-8")
    return bool(re.search(r'name\s*=\s*"Round7B"', lakefile))


@pytest.fixture(scope="module")
def round7b_build():
    if _lakefile_has_round7b_target():
        proc = _run(["lake", "build", "Round7B"])
    else:
        proc = _run(["lake", "env", "lean", "Round7B.lean"])
    assert proc.returncode == 0, (
        f"Round7B build failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert ROUND7B_LEAN.exists()
    return proc


def _assert_no_sorry_in_probe(proc):
    output = proc.stdout + proc.stderr
    assert "sorryAx" not in output, output
    return output


def test_round7b_lean_build(round7b_build):
    out = (round7b_build.stdout + round7b_build.stderr).strip()
    print(out)
    if _lakefile_has_round7b_target():
        assert (
            "Build completed successfully" in round7b_build.stdout
            or "Built Round7B" in round7b_build.stdout
        )
    else:
        # Direct elaboration of the self-contained file is silent on success.
        assert "error" not in out.lower()


def test_round7b_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(ROUND7B_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source


def test_round7b_theorem_names_and_no_sorry(round7b_build, tmp_path):
    theorem_names = _declared_theorem_names()
    assert len(theorem_names) >= 20, theorem_names
    for required in MAIN_THEOREMS:
        assert required in theorem_names, f"missing required theorem {required}"

    lines = []
    for name in theorem_names:
        lines.append(f"#check @{name}")
    lines.append("")
    for name in MAIN_THEOREMS:
        lines.append(f"#print axioms {name}")
    probe_source = ROUND7B_LEAN.read_text(encoding="utf-8") + "\n\n" + "\n".join(lines) + "\n"
    probe = tmp_path / "Round7BTheoremProbe.lean"
    probe.write_text(probe_source, encoding="utf-8")

    proc = _run(["lake", "env", "lean", str(probe)])
    assert proc.returncode == 0, (
        f"theorem probe failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    output = _assert_no_sorry_in_probe(proc)
    for name in theorem_names:
        assert name in output, f"theorem name not reported by Lean probe: {name}"

    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    for m in re.finditer(r"'([^']+)' depends on axioms: \[(.*?)\]", output, flags=re.S):
        used = {a.strip() for a in m.group(2).split(",") if a.strip()}
        assert used <= allowed_axioms, (
            f"unexpected axioms for {m.group(1)}: {used - allowed_axioms}"
        )

    print("Round7B theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
