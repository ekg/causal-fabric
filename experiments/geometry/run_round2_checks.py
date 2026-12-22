#!/usr/bin/env python3
"""Deterministic JSON summary for the round-2 N=9,t=3 witness audit."""

import json
from fractions import Fraction

from .round2 import nine_witness_summary


def _default(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    return str(obj)


def main():
    print(json.dumps(nine_witness_summary(), indent=2, sort_keys=True, default=_default))


if __name__ == "__main__":
    main()
