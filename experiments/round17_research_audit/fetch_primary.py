#!/usr/bin/env python3
"""Capture the network evidence used by the round17 research-lane audit.

This script is the *only* network-touching file of this lane.  It performs a
fresh, independent fetch (not reusing sibling downloads) of

* the 26 OpenAI tensor-geometry artifacts recorded in the ``openai`` lane
  provenance (PDFs, LaTeX build sources, Lean docs), verifying byte counts and
  SHA-256 against that lane's committed record;
* all 25 Euclidean ``build/`` files from both ``openai/math`` and
  ``mathcommunity/oai-math-revised`` (Dec-10 community revision diff);
* the 8 arXiv papers cited by the ``spectral``/``regular``/``realize`` lanes
  (abstract metadata plus full HTML text).

It writes ``data/primary_evidence.json`` and ``data/literature_evidence.json``
with URLs, versions, byte counts, hashes, whitespace-normalised quote windows
and PDF page locations.  ``core.py`` audits the committed snapshot offline.

Usage::

    python3 -m experiments.round17_research_audit.fetch_primary

Network failure is fatal here (by design); the committed snapshot is what
``run_all.py`` and the tests consume.
"""

from __future__ import annotations

import html
import json
import re
import subprocess
import sys
from pathlib import Path

from . import core

OPENAI_DIR = core.ROOT / "experiments/round17_openai"
OPENAI_RESULTS = OPENAI_DIR / "data/results.json"
EUC_SLUG = "Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026"
ARXIV_IDS = [
    "1709.07851",
    "2601.21553",
    "2604.01386",
    "2611.34664",
    "2604.18283",
    "2605.21738",
    "2009.11391",
    "2503.22633",
]


def curl_bytes(url: str, allow_empty: bool = False) -> bytes:
    proc = subprocess.run(
        ["curl", "-sSL", "-m", "180", "-w", "\n%{http_code}", url],
        capture_output=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"fetch failed: {url}: {proc.stderr[:200]!r}")
    body, code = proc.stdout.rsplit(b"\n", 1)
    if code.strip() != b"200":
        raise RuntimeError(f"fetch failed: {url}: HTTP {code!r}")
    if not body and not allow_empty:
        raise RuntimeError(f"fetch failed (empty body): {url}")
    return body


def window_around(text: str, phrase: str, before: int = 220, after: int = 220):
    """Return (start, end, phrase_start, text) for a whitespace-normalised match."""
    norm = core.norm_ws(text)
    needle = core.norm_ws(phrase)
    idx = norm.find(needle)
    if idx < 0:
        return None
    start = max(0, idx - before)
    end = min(len(norm), idx + len(needle) + after)
    return {
        "phrase_start": idx,
        "phrase_end": idx + len(needle),
        "window_start": start,
        "window_end": end,
        "window_text": norm[start:end],
    }


def pdf_text(data: bytes, tmpdir: Path, name: str):
    """Extract per-page text with PyMuPDF; returns (page_count, [texts]) or None."""
    try:
        import fitz  # type: ignore
    except Exception:
        return None
    path = tmpdir / name
    path.write_bytes(data)
    doc = fitz.open(path)
    texts = [doc[i].get_text() for i in range(doc.page_count)]
    return doc.page_count, texts


def capture_primary(tmpdir: Path) -> dict:
    openai = json.loads(OPENAI_RESULTS.read_text())
    provenance = openai["provenance"]
    artifacts = {}
    for name, meta in sorted(provenance.items()):
        data = curl_bytes(meta["url"])
        digest = core.sha256_bytes(data)
        record = {
            "url": meta["url"],
            "bytes": len(data),
            "sha256": digest,
            "fetched_on": core.AUDITED_ON,
            "kind": meta.get("kind"),
            "openai_lane_bytes": meta["bytes"],
            "openai_lane_sha256": meta["sha256"],
            "matches_openai_lane": (digest == meta["sha256"] and len(data) == meta["bytes"]),
        }
        is_pdf = meta.get("kind") == "pdf"
        if is_pdf:
            extracted = pdf_text(data, tmpdir, name + ".pdf")
            if extracted is not None:
                page_count, texts = extracted
                record["pdf_pages"] = page_count
                record["title_page"] = core.norm_ws(texts[0])[:400]
                pages_checked = []
                for printed, page in core.PDF_PAGE_EXPECTATIONS.get(name, []):
                    text = texts[page - 1] if page - 1 < len(texts) else ""
                    found = any(line.strip().startswith(printed) for line in text.split("\n"))
                    pages_checked.append({
                        "printed": printed,
                        "page": page,
                        "found_on_page": found,
                        "line": next((l.strip()[:160] for l in text.split("\n")
                                      if l.strip().startswith(printed)), ""),
                    })
                record["pages_checked"] = pages_checked
                full = core.norm_ws("\n".join(texts))
                record["phrases"] = {}
                for phrase in core.PHRASES.get(name, []):
                    win = window_around(full, phrase)
                    record["phrases"][phrase] = win
                if name in core.ABSENCE_CHECKS:
                    spec = core.ABSENCE_CHECKS[name]
                    hits = list(re.finditer(spec["regex"], full))
                    record["absence"] = {
                        "regex": spec["regex"],
                        "count": len(hits),
                        "contexts": [full[max(0, h.start() - 90):h.end() + 90] for h in hits[:12]],
                    }
                if name in ("euclid_original_pdf", "euclid_revised_pdf"):
                    matches = [m.group(0) for m in
                               re.finditer(core.PRINTED_LABEL_REGEX, full)]
                    record["printed_label_count"] = {
                        "regex": core.PRINTED_LABEL_REGEX,
                        "count": len(matches),
                        "matches": matches,
                    }
                if name == "euclid_revised_pdf":
                    sec16 = texts[77] if len(texts) > 77 else ""
                    record["section16_page"] = {
                        "page": 78,
                        "heading": next((l.strip()[:120] for l in sec16.split("\n")
                                         if l.strip()), ""),
                    }
        else:
            text = data.decode("utf-8", errors="replace")
            record["phrases"] = {}
            for phrase in core.PHRASES.get(name, []):
                record["phrases"][phrase] = window_around(text, phrase)
            if name in core.ABSENCE_CHECKS:
                spec = core.ABSENCE_CHECKS[name]
                norm = core.norm_ws(text)
                hits = list(re.finditer(spec["regex"], norm))
                record["absence"] = {
                    "regex": spec["regex"],
                    "count": len(hits),
                    "contexts": [norm[max(0, h.start() - 90):h.end() + 90] for h in hits[:12]],
                }
        artifacts[name] = record

    # Dec-10 community revision diff over the full build directory.
    listing = json.loads(curl_bytes(
        "https://api.github.com/repos/openai/math/contents/preprints/"
        f"{EUC_SLUG}/build").decode())
    names = sorted(entry["name"] for entry in listing)
    diff_summary = {"file_count": len(names), "changed": [], "identical": [], "details": {}}
    for fname in names:
        orig = curl_bytes(f"https://raw.githubusercontent.com/openai/math/main/preprints/{EUC_SLUG}/build/{fname}", allow_empty=True)
        rev = curl_bytes(
            "https://raw.githubusercontent.com/mathcommunity/oai-math-revised/main/preprints/"
            f"{EUC_SLUG}/build/{fname}", allow_empty=True)
        if orig == rev:
            diff_summary["identical"].append(fname)
            continue
        diff_summary["changed"].append(fname)
        tmp_o, tmp_r = tmpdir / ("o_" + fname), tmpdir / ("r_" + fname)
        tmp_o.write_bytes(orig)
        tmp_r.write_bytes(rev)
        unified = subprocess.run(["diff", "-u", str(tmp_o), str(tmp_r)],
                                 capture_output=True, text=True).stdout.splitlines()
        added = [l for l in unified if l.startswith("+") and not l.startswith("+++")]
        removed = [l for l in unified if l.startswith("-") and not l.startswith("---")]
        diff_summary["details"][fname] = {
            "orig_bytes": len(orig),
            "rev_bytes": len(rev),
            "unified_diff_lines": len(unified),
            "added_lines": len(added),
            "removed_lines": len(removed),
            "added_text": core.norm_ws(" ".join(l[1:] for l in added))[:1200],
        }
    return {"fetched_on": core.AUDITED_ON, "artifacts": artifacts,
            "build_dir_diff": diff_summary}


def capture_literature(tmpdir: Path) -> dict:
    papers = {}
    for aid in ARXIV_IDS:
        abs_html = curl_bytes(f"https://arxiv.org/abs/{aid}").decode("utf-8", errors="replace")
        meta: Dict[str, object] = {"arxiv_id": aid, "abs_url": f"https://arxiv.org/abs/{aid}"}
        for key in ("citation_title", "citation_author", "citation_date", "citation_online_date"):
            meta[key] = [
                core.norm_ws(v) for v in re.findall(
                    r'<meta name="%s" content="([^"]*)"' % key, abs_html)
            ]
        title = re.search(r"<title>(.*?)</title>", abs_html, re.S)
        meta["page_title"] = core.norm_ws(title.group(1)) if title else ""
        meta["authors"] = meta.pop("citation_author")
        meta["title"] = meta.pop("citation_title")
        comments = re.search(r"Comments:</td>\s*<td[^>]*>(.*?)</td>", abs_html, re.S)
        meta["comments"] = (re.sub(r"<[^>]+>", "", comments.group(1)).strip()
                            if comments else "")
        hist = re.search(r"Submission history(.*?)</div>", abs_html, re.S)
        hist_text = (core.norm_ws(re.sub(r"<[^>]+>", " ", hist.group(1)))
                     if hist else "")
        meta["submission_history"] = hist_text[:400]
        versions = re.findall(r"\[v(\d+)\]", abs_html)
        meta["versions"] = sorted(set(versions))
        version_dates = re.findall(r"\[v(\d+)\]\s+\w{3},\s+(\d+ \w{3} \d{4})", hist_text)
        meta["version_dates"] = {v: d for v, d in version_dates}
        html_bytes = curl_bytes(f"https://arxiv.org/html/{aid}")
        meta["html_url"] = f"https://arxiv.org/html/{aid}"
        meta["html_bytes"] = len(html_bytes)
        meta["html_sha256"] = core.sha256_bytes(html_bytes)
        # plain-text snapshot for quote location
        text = html_bytes.decode("utf-8", errors="replace")
        text = re.sub(r"<script.*?</script>", " ", text, flags=re.S)
        text = re.sub(r"<style.*?</style>", " ", text, flags=re.S)
        text = re.sub(r'<math.*?alttext="([^"]*)".*?</math>',
                      lambda m: " " + m.group(1) + " ", text, flags=re.S)
        text = re.sub(r"<[^>]+>", " ", text)
        text = html.unescape(text)
        plain = core.norm_ws(text)
        meta["plain_chars"] = len(plain)
        papers[aid] = {"meta": meta, "plain": plain}
    return papers


def main() -> int:
    tmpdir = core.DATA_DIR / "_tmp_fetch"
    tmpdir.mkdir(parents=True, exist_ok=True)
    primary = capture_primary(tmpdir)
    literatures_raw = capture_literature(tmpdir)

    missing = []
    for name, rec in primary["artifacts"].items():
        for phrase, win in (rec.get("phrases") or {}).items():
            if win is None:
                missing.append((name, phrase))
        for row in rec.get("pages_checked", []):
            if not row["found_on_page"]:
                missing.append((name, row["printed"] + f" p{row['page']}"))
    if missing:
        for item in missing:
            print("MISSING", item, file=sys.stderr)
        print(f"{len(missing)} required phrases/pages were not found", file=sys.stderr)

    (core.DATA_DIR / core.EVIDENCE_FILE).write_text(
        json.dumps(primary, indent=1, sort_keys=True) + "\n")

    # literature evidence: store plain text only for the quote windows required
    lit = {}
    for aid, rec in literatures_raw.items():
        plain = rec["plain"]
        lit[aid] = {"meta": rec["meta"],
                    "plain_chars": len(plain),
                    "plain_sha256": core.sha256_bytes(plain.encode())}
        for phrase in core.LITERATURE_PHRASES.get(aid, []):
            win = window_around(plain, phrase, 260, 260)
            lit[aid].setdefault("phrases", {})[phrase] = win
        for phrase, win in lit[aid].get("phrases", {}).items():
            if win is None:
                print("MISSING LIT", aid, phrase, file=sys.stderr)
    (core.DATA_DIR / core.LITERATURE_FILE).write_text(
        json.dumps(lit, indent=1, sort_keys=True) + "\n")
    print(f"wrote {core.EVIDENCE_FILE} ({len(primary['artifacts'])} artifacts) and "
          f"{core.LITERATURE_FILE} ({len(lit)} papers)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
