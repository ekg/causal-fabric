"""Reference-free phase-domain segmentation and interface extraction.

Definitions (exact, finite caps):

- A **placement** of a rule-derived background orbit ``O`` on the
  ``N``-ring is a spatial alignment (and, for general temporal cycles, a
  temporal cycle index) that predicts the word ``B_t`` at every lab time
  ``t``.  For a shift orbit ``F_R(w) = shift_s(w)``,
  ``B_t[i] = w[(i - rho_abs - s*t) mod p]`` with ``rho_abs mod p`` the
  placement.  For a general temporal cycle ``word_cycle``,
  ``B_t[i] = word_cycle[(idx_abs + t) mod L][(i - rho_abs) mod p]``.
  ``rho_abs`` and ``idx_abs`` are constant in lab time for a fixed domain.

- A **consistent site** for placement ``q`` on the observation window
  ``[t0, t0+h]`` is a site ``i`` with ``X_{t0+k}[i] = B_{t0+k}[i]`` for all
  ``0 <= k <= h``.  The **support** is the set of consistent sites (a bitmask).

- A **candidate phase domain** is a maximal circular run of consistent sites of
  length at least ``min_domain`` for some placement.  Placements that predict
  identical ``N``-ring rows on the window are grouped into one *prediction
  class*; all of them are recorded as **explanations** of the domain (this is
  the exact observational-indistinguishability set on the declared footprint).

- The **canonical segmentation** is a deterministic maximal-coverage selection
  of pairwise-disjoint candidate domains (greedy by decreasing length, then
  start, then prediction-class key, then explanation key).  Any site not
  covered is an **interface/defect site**.

- An **interface** between consecutive selected domains ``L`` and ``R`` (left
  and right in increasing cell index) is the gap interval ``(L.end, R.start)``
  (possibly empty) together with the pair of explanation sets.  When both
  domains share a shift orbit, the **phase displacement charge**

      Q(L -- R) = phi_R - phi_L = (rho_abs_L - rho_abs_R) mod p

  in the phase coordinate ``phi_q(i) = (i - rho_abs) mod p``; it is invariant
  under spatial translation (both rho shift equally), temporal phase (for a
  shift orbit temporal shift moves both rho by -s*tau, cancelling), and under
  reflection only up to sign (and reflection is a declared symmetry only for
  reflection-symmetric rules).  Around the chromatic ring the oriented charges
  telescope to ``0 mod p``.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from . import core as C


# ---------------------------------------------------------------------------
# Placement library
# ---------------------------------------------------------------------------


def orbit_placements(orbits: List[Dict]) -> List[Tuple[Dict, Dict]]:
    """All placements of all orbits in the declared library.

    Placement dicts: ``{"kind": "shift", "rho": rho}`` for shift orbits and
    ``{"kind": "cycle", "idx": idx, "rho": rho}`` for general cycles.
    """
    out: List[Tuple[Dict, Dict]] = []
    for o in orbits:
        p = o["p"]
        if o["is_shift_orbit"]:
            for rho in range(p):
                out.append((o, {"kind": "shift", "rho": rho}))
        else:
            for idx in range(o["L"]):
                for rho in range(p):
                    out.append((o, {"kind": "cycle", "idx": idx, "rho": rho}))
    return out


def placement_label(o: Dict, pl: Dict) -> str:
    if pl["kind"] == "shift":
        return f"{C.orbit_label(o)}:s{pl['rho']}"
    return f"{C.orbit_label(o)}:c{pl['idx']}:r{pl['rho']}"


def tiled_row(word: str, rho: int, n: int) -> int:
    """Ring row ``i -> word[(i - rho) mod p]``."""
    p = len(word)
    x = 0
    for i in range(n):
        if word[(i - rho) % p] == "1":
            x |= 1 << i
    return x


def placement_row(o: Dict, pl: Dict, t: int, n: int) -> int:
    """Predicted ring row at absolute lab time ``t`` for placement ``pl``."""
    if pl["kind"] == "shift":
        rho_eff = (pl["rho"] + o["shift_s"] * t) % o["p"]
        return tiled_row(o["base_word"], rho_eff, n)
    idx_abs = (pl["idx"] + t) % o["L"]
    return tiled_row(o["word_cycle"][idx_abs], pl["rho"], n)


def placement_window_rows(
    o: Dict, pl: Dict, t0: int, h: int, n: int
) -> Tuple[int, ...]:
    """Predicted ring rows for ``t0 .. t0+h``."""
    return tuple(placement_row(o, pl, t, n) for t in range(t0, t0 + h + 1))


# ---------------------------------------------------------------------------
# Bitmask run helpers
# ---------------------------------------------------------------------------


def circular_runs(mask: int, n: int) -> List[Tuple[int, int, int]]:
    """Maximal circular runs of 1 bits as ``(start, end, length)``.

    ``start`` and ``end`` are cell indices with ``end = (start + length - 1)
    mod n``; if the mask is all ones the single run is ``(0, n-1, n)``.
    """
    full = (1 << n) - 1
    if mask == 0:
        return []
    if mask == full:
        return [(0, n - 1, n)]
    # find a zero site and walk from just after it
    z = 0
    while (mask >> z) & 1:
        z += 1
    runs: List[Tuple[int, int, int]] = []
    run_start: Optional[int] = None
    for k in range(1, n + 1):
        i = (z + k) % n
        bit = (mask >> i) & 1
        if bit and run_start is None:
            run_start = i
        elif not bit and run_start is not None:
            length = (i - run_start) % n
            runs.append((run_start, (i - 1) % n, length))
            run_start = None
    if run_start is not None:
        length = (z - run_start) % n
        runs.append((run_start, (z - 1) % n, length))
    return runs


def interval_contains(start: int, length: int, i: int, n: int) -> bool:
    return ((i - start) % n) < length


def overlap_of_intervals(
    s1: int, l1: int, s2: int, l2: int, n: int
) -> Dict:
    """Exact circular intersection of two intervals ``(start, length)``."""
    cells1 = {(s1 + k) % n for k in range(l1)}
    cells2 = {(s2 + k) % n for k in range(l2)}
    inter = cells1 & cells2
    return {
        "intersection_size": len(inter),
        "intersection_sites": sorted(inter),
        "left_contained_in_right": cells1 <= cells2,
        "right_contained_in_left": cells2 <= cells1,
    }


# ---------------------------------------------------------------------------
# Segmentation
# ---------------------------------------------------------------------------


def candidate_domains(
    rows: List[int],
    n: int,
    orbits: List[Dict],
    t0: int,
    h: int,
    min_domain: int,
) -> Dict:
    """All candidate phase domains for the observation window ``[t0,t0+h]``."""
    T = len(rows) - 1
    if t0 < 0 or t0 + h > T:
        raise ValueError("observation window outside trajectory")
    mask_n = (1 << n) - 1
    sig_groups: Dict[Tuple[int, ...], List[Tuple[Dict, Dict]]] = {}
    for o, pl in orbit_placements(orbits):
        sig = placement_window_rows(o, pl, t0, h, n)
        sig_groups.setdefault(sig, []).append((o, pl))
    candidates: List[Dict] = []
    class_info: List[Dict] = []
    for class_idx, (sig, expl) in enumerate(
        sorted(sig_groups.items(), key=lambda kv: kv[0])
    ):
        support = mask_n
        for k in range(h + 1):
            support &= ~(rows[t0 + k] ^ sig[k]) & mask_n
        if support == 0:
            continue
        canon_expl = sorted(
            (o["canonical_key"], o["p"], o["L"], C.orbit_label(o), placement_label(o, pl))
            for o, pl in expl
        )
        for start, end, length in circular_runs(support, n):
            if length >= min_domain:
                candidates.append(
                    {
                        "start": start,
                        "end": end,
                        "length": length,
                        "prediction_class": class_idx,
                        "explanations": [
                            {
                                "orbit": C.orbit_label(o),
                                "p": o["p"],
                                "L": o["L"],
                                "shift_s": o["shift_s"],
                                "is_shift_orbit": o["is_shift_orbit"],
                                "placement": pl,
                                "placement_label": placement_label(o, pl),
                            }
                            for o, pl in sorted(
                                expl, key=lambda op: placement_label(*op)
                            )
                        ],
                        "explanation_keys": [
                            placement_label(o, pl) for o, pl in expl
                        ],
                        "n_explanations": len(expl),
                        "support_sha256": C.sha256_json(
                            [f"{support:x}"]
                        ),
                    }
                )
        class_info.append(
            {
                "prediction_class": class_idx,
                "n_explanations": len(expl),
                "explanation_keys": [placement_label(o, pl) for o, pl in expl],
                "support_sha256": C.sha256_json([f"{support:x}"]),
                "n_support_sites": support.bit_count(),
                "signature_sha256": C.sha256_json(list(sig)),
            }
        )
    candidates.sort(key=lambda d: (-d["length"], d["start"], d["prediction_class"]))
    return {
        "t0": t0,
        "h": h,
        "min_domain": min_domain,
        "n_placements": sum(len(v) for v in sig_groups.values()),
        "n_prediction_classes": len(sig_groups),
        "n_candidate_domains": len(candidates),
        "candidate_length_histogram": _length_histogram(candidates),
        "candidates": candidates,
        "prediction_classes": class_info,
    }


def select_domains(candidates: List[Dict], n: int) -> List[Dict]:
    """Deterministic maximal-coverage greedy selection of disjoint domains.

    Retained for comparison with the overlap-aware site map; the primary
    intrinsic segmentation reports all maximal domains and the overlap/gap
    regions explicitly.
    """
    covered = 0
    selected: List[Dict] = []
    for dom in sorted(
        candidates,
        key=lambda d: (-d["length"], d["start"], d["prediction_class"]),
    ):
        dom_mask = 0
        for k in range(dom["length"]):
            dom_mask |= 1 << ((dom["start"] + k) % n)
        if dom_mask & covered:
            continue
        covered |= dom_mask
        selected.append(dom)
    selected.sort(key=lambda d: d["start"])
    return selected


def _canonical_explanation(dom: Dict) -> Dict:
    return sorted(
        dom["explanations"],
        key=lambda e: (e["orbit"], e["placement_label"]),
    )[0]


def charge_between(left_dom: Dict, right_dom: Dict) -> Dict:
    """Relative phase displacement/charge between two adjacent domains.

    Uses the canonical explanation of each domain.  For two shift-orbit
    explanations of the same orbit, returns
    ``Q = (rho_abs_L - rho_abs_R) mod p``; for general cycle orbits it returns
    the relative placement ``(delta_idx, delta_rho) mod (L, p)`` instead of a
    mod-``p`` charge.  Also reports all shared-orbit charges over explanation
    pairs (ambiguity when more than one orbit is shared).
    """
    eL = _canonical_explanation(left_dom)
    eR = _canonical_explanation(right_dom)
    out: Dict = {
        "left_orbit": eL["orbit"],
        "right_orbit": eR["orbit"],
        "left_placement": eL["placement_label"],
        "right_placement": eR["placement_label"],
    }
    if eL["orbit"] != eR["orbit"]:
        out["kind"] = "cross_orbit"
        out["Q"] = None
        out["qualitative"] = "cross_vacuum_interface"
        return out
    if eL["is_shift_orbit"]:
        p = eL["p"]
        q = (eL["placement"]["rho"] - eR["placement"]["rho"]) % p
        out["kind"] = "same_orbit_shift"
        out["Q"] = q
        out["p"] = p
        out["qualitative"] = "phase_displacement_charge"
        charges = set()
        for a in left_dom["explanations"]:
            for b in right_dom["explanations"]:
                if (
                    a["orbit"] == b["orbit"]
                    and a["is_shift_orbit"]
                    and b["is_shift_orbit"]
                ):
                    charges.add(
                        (
                            a["orbit"],
                            (a["placement"]["rho"] - b["placement"]["rho"])
                            % a["p"],
                        )
                    )
        out["all_shared_orbit_charges"] = sorted(
            [{"orbit": orb, "Q": qq} for orb, qq in charges],
            key=lambda z: (z["orbit"], z["Q"]),
        )
        return out
    L = eL["L"]
    p = eL["p"]
    out["kind"] = "same_orbit_cycle"
    out["delta_idx"] = (eL["placement"]["idx"] - eR["placement"]["idx"]) % L
    out["delta_rho"] = (eL["placement"]["rho"] - eR["placement"]["rho"]) % p
    out["Q"] = None
    out["qualitative"] = "relative_cycle_placement"
    return out


def _coverage_masks(candidates: List[Dict], n: int) -> Dict[int, int]:
    """Prediction-class -> bitmask of sites covered by its candidate domains."""
    out: Dict[int, int] = {}
    for d in candidates:
        mask = 0
        for k in range(d["length"]):
            mask |= 1 << ((d["start"] + k) % n)
        out[d["prediction_class"]] = out.get(d["prediction_class"], 0) | mask
    return out


def _mask_to_sorted_sites(mask: int, n: int) -> List[int]:
    return [i for i in range(n) if (mask >> i) & 1]


def _exclusive_and_overlap_regions(
    candidates: List[Dict], n: int, min_domain: int
) -> Dict:
    """Priority segmentation of sites by prediction-class coverage.

    Candidate prediction classes are ordered by descending maximum candidate
    domain length (tie: prediction-class id).  A class is *kept* if, after
    removing sites already claimed by higher-priority classes, it still owns a
    circular run of at least ``min_domain`` sites.  Kept classes claim all
    sites of their candidate domains.  Sites covered by exactly one kept class
    form exclusive phase regions; sites covered by several are exact boundary
    overlap regions; sites covered by none are gap/interface sites.  The
    priority order is a declared parsimony convention, not a dynamical
    consequence (Section notes): all candidate domains and their explanations
    remain recorded.
    """
    cov = _coverage_masks(candidates, n)
    max_len: Dict[int, int] = {}
    rep: Dict[int, Dict] = {}
    for d in candidates:
        c = d["prediction_class"]
        max_len[c] = max(max_len.get(c, 0), d["length"])
        key = (-d["length"], d["start"])
        if c not in rep or key < (-rep[c]["length"], rep[c]["start"]):
            rep[c] = d
    priority = sorted(cov, key=lambda c: (-max_len[c], c))
    claimed = 0
    kept: List[int] = []
    dropped: List[Dict] = []
    for c in priority:
        avail = cov[c] & ~claimed
        runs = circular_runs(avail, n)
        best = max((r[2] for r in runs), default=0)
        if best >= min_domain:
            kept.append(c)
            claimed |= cov[c]
        else:
            dropped.append(
                {
                    "prediction_class": c,
                    "max_candidate_length": max_len[c],
                    "max_available_run_after_higher_priority": best,
                    "orbit_labels": sorted(
                        {e["orbit"] for e in rep[c]["explanations"]}
                    ),
                    "placements": sorted(
                        {e["placement_label"] for e in rep[c]["explanations"]}
                    ),
                }
            )
    kept_set = set(kept)
    # label each site by the set of KEPT classes covering it (in priority order)
    labels: List[Tuple[int, ...]] = []
    for i in range(n):
        labels.append(
            tuple(c for c in kept if (cov[c] >> i) & 1)
        )
    def runs_of_equal() -> List[Dict]:
        if all(lab == labels[0] for lab in labels):
            return [
                {
                    "start": 0,
                    "end": n - 1,
                    "length": n,
                    "classes": list(labels[0]),
                }
            ]
        z = 0
        while labels[z] == labels[0]:
            z += 1
        origin = z
        out: List[Dict] = []
        region_start = origin
        cur = labels[origin]
        length = 1
        for step in range(1, n):
            i = (origin + step) % n
            if labels[i] == cur:
                length += 1
            else:
                out.append(
                    {
                        "start": region_start,
                        "end": (region_start + length - 1) % n,
                        "length": length,
                        "classes": list(cur),
                    }
                )
                region_start = i
                cur = labels[i]
                length = 1
        out.append(
            {
                "start": region_start,
                "end": (region_start + length - 1) % n,
                "length": length,
                "classes": list(cur),
            }
        )
        return out

    regions = runs_of_equal()
    exclusive = [r for r in regions if len(r["classes"]) == 1]
    overlap = [r for r in regions if len(r["classes"]) >= 2]
    gap = [r for r in regions if len(r["classes"]) == 0]
    for r in exclusive:
        d = rep[r["classes"][0]]
        r["orbit_labels"] = sorted({e["orbit"] for e in d["explanations"]})
        r["placements"] = sorted({e["placement_label"] for e in d["explanations"]})
        r["n_explanations"] = d["n_explanations"]
    for r in overlap:
        r["classes_present"] = [
            {
                "prediction_class": c,
                "orbit_labels": sorted({e["orbit"] for e in rep[c]["explanations"]}),
                "placements": sorted(
                    {e["placement_label"] for e in rep[c]["explanations"]}
                ),
            }
            for c in r["classes"]
        ]
    return {
        "site_regions": regions,
        "exclusive_regions": exclusive,
        "overlap_regions": overlap,
        "gap_regions": gap,
        "multiplicity_histogram": _histogram([len(x) for x in labels]),
        "classes_with_domains": kept,
        "dropped_prediction_classes": dropped,
        "n_dropped_prediction_classes": len(dropped),
        "representative_candidate": rep,
    }


def _histogram(vals: List[int]) -> Dict[str, int]:
    h: Dict[str, int] = {}
    for v in vals:
        h[str(v)] = h.get(str(v), 0) + 1
    return h


def interfaces_between_exclusive_regions(
    info: Dict, n: int
) -> List[Dict]:
    """Oriented interfaces between consecutive exclusive phase regions.

    The interval between consecutive exclusive regions is the union of the
    intervening overlap and gap regions; the charge is computed from the
    representative placements of the left and right exclusive regions and is
    independent of where inside an overlap the cut is placed.
    """
    excl = sorted(info["exclusive_regions"], key=lambda r: r["start"])
    if len(excl) < 2:
        return []
    rep = info["representative_candidate"]
    out: List[Dict] = []
    k = len(excl)
    for idx in range(k):
        L = excl[idx]
        R = excl[(idx + 1) % k]
        start = (L["start"] + L["length"]) % n
        gap_len = (R["start"] - start) % n
        dL = rep[L["classes"][0]]
        dR = rep[R["classes"][0]]
        out.append(
            {
                "left_region_start": L["start"],
                "left_region_end": L["end"],
                "right_region_start": R["start"],
                "right_region_end": R["end"],
                "between_start": start,
                "between_length": gap_len,
                "between_sites": [(start + j) % n for j in range(gap_len)],
                "charge": charge_between(dL, dR),
            }
        )
    return out


def segment_trajectory(
    rule: int,
    rows: List[int],
    n: int,
    orbits: List[Dict],
    t0: int,
    h: int,
    min_domain: int,
) -> Dict:
    """Full reference-free segmentation summary for one observation window.

    Reports all maximal placement-consistent domains of length >=
    ``min_domain``, the site map of exclusive/overlap/gap regions, and the
    oriented charges between consecutive exclusive phase regions.  Domains are
    not forced to be disjoint: overlap regions are the exact boundary gauge
    ambiguity, gap regions are sites matching no declared background template.
    """
    cand = candidate_domains(rows, n, orbits, t0, h, min_domain)
    info = _exclusive_and_overlap_regions(cand["candidates"], n, min_domain)
    itfs = interfaces_between_exclusive_regions(info, n)
    charges_closure = None
    if itfs and all(
        it["charge"]["kind"] == "same_orbit_shift"
        and it["charge"].get("Q") is not None
        and it["charge"].get("p") is not None
        for it in itfs
    ):
        p = itfs[0]["charge"]["p"]
        if all(it["charge"]["p"] == p for it in itfs):
            charges_closure = {
                "p": p,
                "sum_mod_p": sum(it["charge"]["Q"] for it in itfs) % p,
                "Q_values": [it["charge"]["Q"] for it in itfs],
            }
    dom_summaries = []
    for d in sorted(
        cand["candidates"],
        key=lambda d: (-d["length"], d["start"], d["prediction_class"]),
    ):
        expl = d["explanations"]
        dom_summaries.append(
            {
                "start": d["start"],
                "end": d["end"],
                "length": d["length"],
                "prediction_class": d["prediction_class"],
                "orbit_labels": sorted({e["orbit"] for e in expl}),
                "placements": sorted({e["placement_label"] for e in expl}),
                "n_explanations": d["n_explanations"],
                "explanation_orbit_p_L_s": sorted(
                    {
                        (e["orbit"], e["p"], e["L"], e["shift_s"])
                        for e in expl
                    }
                ),
            }
        )
    return {
        "rule": rule,
        "n": n,
        "t0": t0,
        "h": h,
        "min_domain": min_domain,
        "n_placements": cand["n_placements"],
        "n_prediction_classes": cand["n_prediction_classes"],
        "n_candidate_domains": cand["n_candidate_domains"],
        "candidate_length_histogram": cand["candidate_length_histogram"],
        "n_domains_listed": len(dom_summaries),
        "domains": dom_summaries[:40],
        "domains_truncated": max(0, len(dom_summaries) - 40),
        "exclusive_regions": info["exclusive_regions"],
        "overlap_regions": info["overlap_regions"],
        "gap_regions": info["gap_regions"],
        "multiplicity_histogram": info["multiplicity_histogram"],
        "n_classes_with_domains": len(info["classes_with_domains"]),
        "n_dropped_prediction_classes": info["n_dropped_prediction_classes"],
        "dropped_prediction_classes": info["dropped_prediction_classes"][:20],
        "interfaces": itfs,
        "charge_closure": charges_closure,
        "candidate_sha256": C.sha256_json(
            [
                [d["start"], d["length"], d["prediction_class"]]
                for d in cand["candidates"]
            ]
        ),
    }


def _length_histogram(cands: List[Dict]) -> Dict[str, int]:
    hist: Dict[str, int] = {}
    for d in cands:
        key = str(d["length"])
        hist[key] = hist.get(key, 0) + 1
    return hist
