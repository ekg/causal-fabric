"""Exact source-ledger helpers for Round-22 provenance."""

from __future__ import annotations

import hashlib


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def q(text: str):
    return {"text": text, "sha256": sha256_text(text)}
