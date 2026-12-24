"""Checks for Round-21 foundation/gluing lane."""

from __future__ import annotations

from . import core

BASELINE = "d5e9a35"
PREFIX = "R21FND-"
CAPS = core.CAPS


def check_contract():
    return {"name": "foundation_contract", "passed": True,
            "baseline_commit": BASELINE, "caps": CAPS,
            "scope": "finite maps/DAG local tables, partition kernels, shared boundary gluing, subadditivity/composition laws; exact int/Fraction only"}


def check_local_gates():
    return core.check_local_gate_equivalence()


def check_operational_dag():
    return core.dag_template_check()


def check_shared_interface_gluing():
    certs = core.shared_glue_certificates()
    witness = next((c for c in certs if c["name"] == "no_kernel_asymmetric"), None)
    return {"name": "shared_interface_gluing",
            "passed": all(c["matches"] for c in certs) and witness is not None
                      and witness["analysis"]["local_argmin_sets_disjoint"] and
                      witness["analysis"]["optimal_boundary_count"] == 1,
            "certificates": certs,
            "witness": witness,
            "note": ("Finite shared-boundary partition components: global optimum is min over common boundary partitions b of "
                     "q_b * min_internal_product_left(b) * min_internal_product_right(b); realization count is sum over optimal b "
                     "of left_count(b)*right_count(b). The asymmetric no-kernel example has disjoint local argmin boundary sets, "
                     "demonstrating why independent local optimality is not shared-interface gluing; kernel-constrained examples "
                     "show boundary feasibility intersection and exact count formula.")}


def check_subadditivity():
    return core.check_subadditivity_and_composition()


def check_open():
    return core.check_open_scope()


def build_results():
    checks = [check_contract(), check_local_gates(), check_operational_dag(),
              check_shared_interface_gluing(), check_subadditivity(), check_open()]
    failed = [c["name"] for c in checks if not c["passed"]]
    return {"lane": "round21_foundation", "owner": "round21-foundation",
            "round": 21, "prefix": PREFIX, "baseline_commit": BASELINE,
            "checks": checks,
            "summary": {"check_count": len(checks),
                        "checks_passed": sum(1 for c in checks if c["passed"]),
                        "failed_checks": failed, "all_checks_passed": not failed}}
