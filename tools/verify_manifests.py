#!/usr/bin/env python3
"""Verify SHA-256 hashes recorded in the committed data manifests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_ring_atlas() -> int:
    base = ROOT / "experiments/ring_atlas/data"
    manifest = json.loads((base / "manifest.json").read_text())
    n = 0
    for name, meta in manifest["files"].items():
        path = base / name
        got = sha256(path)
        want = meta["sha256"]
        if got != want:
            raise SystemExit(f"ring_atlas hash mismatch {name}: {got} != {want}")
        n += 1
    return n


def verify_frames() -> int:
    base = ROOT / "experiments/frames/results"
    manifest = json.loads((base / "manifest.json").read_text())
    n = 0
    for name, want in manifest["sha256"].items():
        got = sha256(_existing(base, name))
        if got != want:
            raise SystemExit(f"frames hash mismatch {name}: {got} != {want}")
        n += 1
    return n


def verify_generic(base_rel: str, key: str) -> int:
    base = ROOT / base_rel
    manifest = json.loads((base / "manifest.json").read_text())
    n = 0
    for name, meta in manifest[key].items():
        got = sha256(_existing(base, name))
        want = meta["sha256"] if isinstance(meta, dict) else meta
        if got != want:
            raise SystemExit(f"hash mismatch {base_rel}/{name}: {got} != {want}")
        n += 1
    return n


def verify_context4_ca_partial() -> int:
    base = ROOT / "experiments/context4_ca_partial/data"
    manifest = json.loads((base / "manifest.json").read_text())
    name = manifest["results_file"]
    got = sha256(_existing(base, name))
    want = manifest["results_sha256"]
    if got != want:
        raise SystemExit(f"hash mismatch context4_ca_partial/{name}: {got} != {want}")
    return 1


def _existing(base: Path, name: str) -> Path:
    p = base / name
    if p.exists():
        return p
    p2 = base / "data" / name
    if p2.exists():
        return p2
    return p

def verify_auto_manifest(base_rel: str, manifest_rel: str | None = None) -> int:
    base = ROOT / base_rel
    mpath = (ROOT / manifest_rel) if manifest_rel else (base / "manifest.json")
    manifest = json.loads(mpath.read_text())
    n = 0
    if "results_sha256" in manifest:
        name = manifest.get("results_file", "results.json")
        got = sha256(_existing(base, name))
        if got != manifest["results_sha256"]:
            raise SystemExit(f"hash mismatch {base_rel}/{name}: {got} != {manifest['results_sha256']}")
        n += 1
    files = manifest.get("files")
    if isinstance(files, dict):
        for name, meta in files.items():
            got = sha256(_existing(base, name))
            want = meta["sha256"] if isinstance(meta, dict) else meta
            if got != want:
                raise SystemExit(f"hash mismatch {base_rel}/{name}: {got} != {want}")
            n += 1
    top_results = manifest.get("results.json")
    if isinstance(top_results, dict) and "sha256" in top_results:
        got = sha256(_existing(base, "results.json"))
        if got != top_results["sha256"]:
            raise SystemExit(f"hash mismatch {base_rel}/results.json: {got} != {top_results['sha256']}")
        n += 1
    elif isinstance(top_results, str):
        got = sha256(_existing(base, "results.json"))
        if got != top_results:
            raise SystemExit(f"hash mismatch {base_rel}/results.json: {got} != {top_results}")
        n += 1
    return n



def verify_round8() -> int:
    """Verify all Round-8 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round8_*/manifest.json"))
    if not manifests:
        raise SystemExit("no Round-8 manifests found")
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            candidates = [base / name, base / "data" / name, ROOT / name]
            for p in candidates:
                if p.exists():
                    return p
            raise SystemExit(f"missing Round-8 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(
                    f"Round-8 hash mismatch {label} ({path}): {got} != {want}"
                )
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])

        for key in ("source_files", "source_sha256", "sources", "files"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)

        if "test_sha256" in manifest:
            tfile = manifest.get("test_file", f"tests/test_{base.name}.py")
            check_hash(f"{base.name}/{tfile}", resolve(tfile), manifest["test_sha256"])
        if "test_file_sha256" in manifest:
            tfile = manifest.get("test_file", f"tests/test_{base.name}.py")
            check_hash(f"{base.name}/{tfile}", resolve(tfile), manifest["test_file_sha256"])
        if "claims_sha256" in manifest:
            check_hash(f"{base.name}/claims.tsv", resolve(manifest.get("claims_file", "claims.tsv")), manifest["claims_sha256"])
        if "notes_sha256" in manifest:
            check_hash(f"{base.name}/notes.md", resolve(manifest.get("notes_file", "notes.md")), manifest["notes_sha256"])
        if "registry_sha256" in manifest:
            check_hash(f"{base.name}/{manifest.get('registry_file','registry.json')}",
                       resolve(manifest.get("registry_file", "registry.json")), manifest["registry_sha256"])
        snap = manifest.get("claim_snapshot")
        if isinstance(snap, dict) and "sha256" in snap:
            sp = ROOT / snap["path"]
            check_hash(f"{base.name}/claim_snapshot", sp, snap["sha256"])
            if "row_count" in snap:
                with sp.open(newline="", encoding="utf-8") as f:
                    rows = sum(1 for _ in f) - 1
                if rows != snap["row_count"]:
                    raise SystemExit(f"claim_snapshot row count mismatch {sp}: {rows} != {snap['row_count']}")
    return checked



def verify_round9() -> int:
    """Verify Round-9 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round9_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-9 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(f"Round-9 hash mismatch {label} ({path}): {got} != {want}")
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "owned_source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
        snap = manifest.get("claim_snapshot")
        if isinstance(snap, dict) and "sha256" in snap:
            sp = ROOT / snap["path"]
            check_hash(f"{base.name}/claim_snapshot", sp, snap["sha256"])
    return checked


def verify_round10() -> int:
    """Verify Round-10 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round10_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-10 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(f"Round-10 hash mismatch {label} ({path}): {got} != {want}")
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
        snap = manifest.get("claim_snapshot")
        if isinstance(snap, dict) and "sha256" in snap:
            sp = ROOT / snap["path"]
            check_hash(f"{base.name}/claim_snapshot", sp, snap["sha256"])
    return checked


def verify_round11() -> int:
    """Verify Round-11 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round11_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-11 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(f"Round-11 hash mismatch {label} ({path}): {got} != {want}")
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
        snap = manifest.get("claim_snapshot")
        if isinstance(snap, dict) and "sha256" in snap:
            sp = ROOT / snap["path"]
            check_hash(f"{base.name}/claim_snapshot", sp, snap["sha256"])
    return checked


def verify_round12() -> int:
    """Verify Round-12 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round12_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-12 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(f"Round-12 hash mismatch {label} ({path}): {got} != {want}")
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
        snap = manifest.get("claim_snapshot")
        if isinstance(snap, dict) and "sha256" in snap:
            sp = ROOT / snap["path"]
            check_hash(f"{base.name}/claim_snapshot", sp, snap["sha256"])
    return checked


def verify_round13() -> int:
    """Verify Round-13 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round13_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-13 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(f"Round-13 hash mismatch {label} ({path}): {got} != {want}")
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
        snap = manifest.get("claim_snapshot")
        if isinstance(snap, dict) and "sha256" in snap:
            sp = ROOT / snap["path"]
            check_hash(f"{base.name}/claim_snapshot", sp, snap["sha256"])
    return checked


def verify_round14() -> int:
    """Verify Round-14 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round14_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-14 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(f"Round-14 hash mismatch {label} ({path}): {got} != {want}")
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
        snap = manifest.get("claim_snapshot")
        if isinstance(snap, dict) and "sha256" in snap:
            sp = ROOT / snap["path"]
            check_hash(f"{base.name}/claim_snapshot", sp, snap["sha256"])
    return checked


def verify_round15() -> int:
    """Verify Round-15 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round15_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-15 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(f"Round-15 hash mismatch {label} ({path}): {got} != {want}")
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
        snap = manifest.get("claim_snapshot")
        if isinstance(snap, dict) and "sha256" in snap:
            sp = ROOT / snap["path"]
            check_hash(f"{base.name}/claim_snapshot", sp, snap["sha256"])
    return checked


def verify_round16() -> int:
    """Verify Round-16 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round16_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-16 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(f"Round-16 hash mismatch {label} ({path}): {got} != {want}")
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
        snap = manifest.get("claim_snapshot")
        if isinstance(snap, dict) and "sha256" in snap:
            sp = ROOT / snap["path"]
            check_hash(f"{base.name}/claim_snapshot", sp, snap["sha256"])
    return checked


def verify_round17() -> int:
    """Verify Round-17 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round17_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-17 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(f"Round-17 hash mismatch {label} ({path}): {got} != {want}")
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
        snap = manifest.get("claim_snapshot")
        if isinstance(snap, dict) and "sha256" in snap:
            sp = ROOT / snap["path"]
            check_hash(f"{base.name}/claim_snapshot", sp, snap["sha256"])
    return checked


def verify_round18() -> int:
    """Verify Round-18 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round18_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-18 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(f"Round-18 hash mismatch {label} ({path}): {got} != {want}")
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
        snap = manifest.get("claim_snapshot")
        if isinstance(snap, dict) and "sha256" in snap:
            sp = ROOT / snap["path"]
            check_hash(f"{base.name}/claim_snapshot", sp, snap["sha256"])
    return checked


def verify_round19() -> int:
    """Verify Round-19 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round19_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-19 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(f"Round-19 hash mismatch {label} ({path}): {got} != {want}")
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
    return checked



def verify_round20() -> int:
    """Verify Round-20 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round20_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-20 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(
                    f"Round-20 hash mismatch {label} ({path}): {got} != {want}"
                )
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "owned_source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
    return checked


def verify_round21() -> int:
    """Verify Round-21 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round21_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-21 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(
                    f"Round-21 hash mismatch {label} ({path}): {got} != {want}"
                )
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "owned_source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
    return checked


def verify_round22() -> int:
    """Verify Round-22 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round22_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-22 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(
                    f"Round-22 hash mismatch {label} ({path}): {got} != {want}"
                )
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "owned_source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
    return checked


def verify_round23() -> int:
    """Verify Round-23 lane manifests without assuming one schema."""
    checked = 0
    manifests = sorted(ROOT.glob("experiments/round23_*/manifest.json"))
    for mpath in manifests:
        base = mpath.parent
        manifest = json.loads(mpath.read_text())

        def resolve(name: str) -> Path:
            for cand in (base / name, base / "data" / name, ROOT / name):
                if cand.exists():
                    return cand
            raise SystemExit(f"missing Round-23 manifest file {base.relative_to(ROOT)}/{name}")

        def check_hash(label: str, path: Path, want: str) -> None:
            nonlocal checked
            got = sha256(path)
            if got != want:
                raise SystemExit(
                    f"Round-23 hash mismatch {label} ({path}): {got} != {want}"
                )
            checked += 1

        if "results_sha256" in manifest:
            rfile = manifest.get("results_file", "results.json")
            check_hash(f"{base.name}/results", resolve(rfile), manifest["results_sha256"])
        for key in ("source_files", "source_sha256", "owned_source_sha256", "sources", "files", "source_hashes"):
            group = manifest.get(key)
            if isinstance(group, dict):
                for name, meta in group.items():
                    want = meta.get("sha256") if isinstance(meta, dict) else meta
                    if not isinstance(want, str):
                        raise SystemExit(f"bad hash entry {base.name}/{key}/{name}")
                    check_hash(f"{base.name}/{name}", resolve(name), want)
        for hkey, pkey, default in (
            ("test_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("test_file_sha256", "test_file", f"tests/test_{base.name}.py"),
            ("claims_sha256", "claims_file", "claims.tsv"),
            ("notes_sha256", "notes_file", "notes.md"),
            ("registry_sha256", "registry_file", "registry.json"),
            ("report_sha256", "report_file", "report.md"),
        ):
            if hkey in manifest:
                rel = manifest.get(pkey, default)
                check_hash(f"{base.name}/{rel}", resolve(rel), manifest[hkey])
    return checked


def verify_round24() -> int:
    """Verify Round-24 lane manifests without assuming one schema."""
    checked=0
    for mpath in sorted(ROOT.glob("experiments/round24_*/manifest.json")):
        base=mpath.parent; manifest=json.loads(mpath.read_text())
        def resolve(name: str) -> Path:
            for cand in (base/name, base/"data"/name, ROOT/name):
                if cand.exists(): return cand
            raise SystemExit(f"missing Round-24 manifest file {base.relative_to(ROOT)}/{name}")
        if "results_sha256" in manifest:
            rp=resolve(manifest.get("results_file","results.json"))
            if sha256(rp)!=manifest["results_sha256"]: raise SystemExit(f"Round-24 results mismatch {base}")
            checked+=1
        for key in ("source_sha256","owned_source_sha256","source_files"):
            g=manifest.get(key)
            if isinstance(g,dict):
                for name,meta in g.items():
                    want=meta.get("sha256") if isinstance(meta,dict) else meta
                    if not isinstance(want,str): raise SystemExit(f"bad hash {base.name}/{name}")
                    p=resolve(name)
                    if sha256(p)!=want: raise SystemExit(f"Round-24 hash mismatch {base.name}/{name}")
                    checked+=1
    return checked

def main() -> None:
    counts = {
        "ring_atlas": verify_ring_atlas(),
        "frames": verify_frames(),
        "contextual_ca": verify_generic("experiments/contextual_ca/data", "data_files"),
        "contextual_use": verify_generic("experiments/contextual_use", "files"),
        "context4_use": verify_generic("experiments/context4_use", "files"),
        "context4_ca_partial": verify_context4_ca_partial(),
        "round8_hashes": verify_round8(),
        "round9_hashes": verify_round9(),
        "round10_hashes": verify_round10(),
        "round11_hashes": verify_round11(),
        "round12_hashes": verify_round12(),
        "round13_hashes": verify_round13(),
        "round14_hashes": verify_round14(),
        "round15_hashes": verify_round15(),
        "round16_hashes": verify_round16(),
        "round17_hashes": verify_round17(),
        "round18_hashes": verify_round18(),
        "round19_hashes": verify_round19(),
        "round20_hashes": verify_round20(),
        "round21_hashes": verify_round21(),
        "round22_hashes": verify_round22(),
        "round23_hashes": verify_round23(),
        "round24_hashes": verify_round24(),
    }
    for item in [
        ("r5_amort", "experiments/round5_amortized_theory"),
        ("r5_shared", "experiments/round5_shared_program"),
        ("r5_boundary_ca", "experiments/round5_boundary_ca/data"),
        ("r5_hier_bench", "experiments/round5_hierarchy_bench/data", "experiments/round5_hierarchy_bench/manifest.json"),
        ("r5_use", "experiments/round5_use"),
        ("r5b_unknown", "experiments/r5b_unknown_env"),
        ("r5b_lower", "experiments/r5b_lower_bounds"),
        ("r5b_causal", "experiments/r5b_causal_stochastic"),
        ("r5b_library", "experiments/r5b_library"),
        ("r5b_grammar", "experiments/r5b_grammar_infer/data"),
        ("r5b_incompress", "experiments/r5b_incompressibility/data"),
        ("r6_invariant", "experiments/round6_invariant"),
        ("r6_feedback", "experiments/round6_feedback_bounds"),
        ("r6_query", "experiments/round6_query_bounds/data", "experiments/round6_query_bounds/manifest.json"),
        ("r6_library", "experiments/round6_library_hardness"),
        ("r6_causal", "experiments/round6_causal_generator"),
        ("round7_adversarial", "experiments/round7_adversarial"),
        ("round7_clockfree_models", "experiments/round7_clockfree_models"),
        ("round7_clockfree_theory", "experiments/round7_clockfree_theory"),
        ("round7_compressed_theory", "experiments/round7_compressed_theory"),
        ("round7_goal_bench", "experiments/round7_goal_bench"),
        ("round7_hardness", "experiments/round7_hardness"),
        ("round7_slp_algorithms", "experiments/round7_slp_algorithms"),
        ("round7b_async", "experiments/round7b_async"),
        ("round7b_bench", "experiments/round7b_bench"),
        ("round7b_clock_cost", "experiments/round7b_clock_cost"),
        ("round7b_hardness", "experiments/round7b_hardness"),
        ("r7b_nonlin_fam", "experiments/round7b_nonlinear_families/data"),
        ("round7b_observe", "experiments/round7b_observe"),
        ("round7b_slp_bounds", "experiments/round7b_slp_bounds"),
    ]:
        label, rel = item[0], item[1]
        mrel = item[2] if len(item) > 2 else None
        counts[label] = verify_auto_manifest(rel, mrel)
    print("Manifest hashes verified:", ", ".join(f"{k}={v}" for k, v in counts.items()))


if __name__ == "__main__":
    main()
