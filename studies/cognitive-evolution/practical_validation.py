"""Numerical cross-checks and local runtime measurements, not a human experiment.

The exact-real Lean theorems do not certify Python floating-point execution.
This script supplies independent SLSQP comparisons, measured solver latency,
and explicit checks for available energy counters. The reported KKT bounds
are floating-point diagnostics, not outward-rounded interval certificates.
"""
from __future__ import annotations

from decimal import Decimal, localcontext
import json
import math
import os
from pathlib import Path
import platform
import shutil
import statistics
import time

import numpy as np
import scipy
from scipy.optimize import minimize

from allocation_model import allocate

ROOT = Path(__file__).resolve().parent
SEED = 20261228


def diagnostics(utilities, penalties, budget, result):
    assigned = math.fsum(result.q)
    marginals = [u / (1 + q) - c
                 for u, c, q in zip(utilities, penalties, result.q)]
    nu = result.multiplier
    epsilon = max([0.0, *(m - nu for m in marginals)])
    deltas = [max(0.0, (nu - m) * q)
              for m, q in zip(marginals, result.q)]
    slack = budget - assigned
    return {
        "budget_violation": max(0.0, -slack),
        "minimum_allocation": min(result.q),
        "multiplier": nu,
        "complementarity_residual": nu * slack,
        "marginal_excess_epsilon": epsilon,
        "active_residual_sum": math.fsum(deltas),
        "objective_gap_bound_diagnostic":
            nu * slack + epsilon * budget + math.fsum(deltas),
        "certified_interval_arithmetic": False,
    }


def compare_independent_solver():
    rng = np.random.default_rng(SEED)
    records = []
    for dimension in (2, 4, 8, 16):
        for index in range(12):
            utilities = np.exp(rng.uniform(math.log(0.1), math.log(10), dimension))
            penalties = rng.uniform(0, 2, dimension)
            budget = float(rng.uniform(0.1, 1))
            ours = allocate(utilities, np.ones(dimension), penalties, 1, budget)

            # Independent constrained optimizer with the direct objective.
            def objective(q):
                return -float(np.sum(utilities * np.log1p(q) - penalties * q))

            def jacobian(q):
                return -(utilities / (1 + q) - penalties)

            reference = minimize(
                objective, np.full(dimension, budget / dimension),
                jac=jacobian, method="SLSQP", bounds=[(0, budget)] * dimension,
                constraints=[{"type": "ineq", "fun": lambda q: budget - np.sum(q),
                              "jac": lambda q: -np.ones(dimension)}],
                options={"ftol": 1e-12, "maxiter": 1000},
            )
            diagnostic = diagnostics(utilities, penalties, budget, ours)
            reference_budget_error = max(0.0, math.fsum(reference.x) - budget)
            signed_gap = float(-reference.fun - ours.objective)
            tolerance = 1e-8 * max(1.0, abs(ours.objective))
            passed = bool(reference.success and reference_budget_error <= 1e-8
                          and abs(signed_gap) <= tolerance
                          and diagnostic["budget_violation"] <= 1e-12
                          and diagnostic["minimum_allocation"] >= 0
                          and diagnostic["objective_gap_bound_diagnostic"] <= 1e-10)
            records.append({
                "id": f"n{dimension}-{index:02d}", "dimension": dimension,
                "utilities": utilities.tolist(), "penalties": penalties.tolist(),
                "budget": budget, "allocation": list(ours.q),
                "objective": ours.objective,
                "reference_objective": float(-reference.fun),
                "reference_success": bool(reference.success),
                "reference_message": str(reference.message),
                "reference_budget_violation": reference_budget_error,
                "signed_objective_difference_reference_minus_ours": signed_gap,
                "comparison_tolerance": tolerance,
                "diagnostics": diagnostic, "passed": passed,
            })
    return {
        "seed": SEED, "cases": len(records),
        "parameter_domain": "2/4/8/16 tasks, u in [0.1,10], c in [0,2], B in [0.1,1]",
        "reference": "SciPy SLSQP, analytic Jacobian, ftol=1e-12, maxiter=1000",
        "passed": sum(r["passed"] for r in records),
        "max_absolute_objective_difference": max(abs(r[
            "signed_objective_difference_reference_minus_ours"]) for r in records),
        "max_kkt_gap_bound_diagnostic": max(r["diagnostics"][
            "objective_gap_bound_diagnostic"] for r in records),
        "records": records,
    }


def regression_examples():
    records = []
    for utility in (1e100, 1e300):
        penalty = math.nextafter(utility, 0.0)
        result = allocate((utility, 1), (1, 1), (penalty, 0), 1, 1)
        with localcontext() as ctx:
            ctx.prec = 100
            q0, q1 = map(Decimal.from_float, result.q)
            u, c = map(Decimal.from_float, (utility, penalty))
            reference = float(u * (1 + q0).ln() - c * q0 + (1 + q1).ln())
        relative_error = abs(result.objective / reference - 1)
        records.append({
            "utility": utility, "penalty": penalty, "allocation": list(result.q),
            "multiplier": result.multiplier, "unused_budget": result.unused_budget,
            "objective": result.objective, "decimal_reference_at_returned_q": reference,
            "relative_objective_error": relative_error,
            "passed": bool(result.q[1] > 1 - 1e-12
                           and result.unused_budget < 1e-12 and relative_error < 1e-12),
            "scope": "Two specific regressions; not certification of all binary64 inputs",
        })
    return records


def benchmark():
    rng = np.random.default_rng(SEED + 1)
    rows = []
    for dimension in (2, 8, 32, 128, 512):
        utilities = np.exp(rng.uniform(-1, 1, dimension)).tolist()
        penalties = rng.uniform(0, 1, dimension).tolist()
        args = (utilities, [1.0] * dimension, penalties, 1.0, 1.0)
        for _ in range(5):
            allocate(*args)
        elapsed = []
        for _ in range(31):
            start = time.perf_counter_ns()
            allocate(*args)
            elapsed.append((time.perf_counter_ns() - start) / 1e6)
        rows.append({"dimension": dimension, "warmups": 5, "repeats": len(elapsed),
                     "median_ms": statistics.median(elapsed),
                     "p95_ms": sorted(elapsed)[math.ceil(0.95 * len(elapsed)) - 1],
                     "min_ms": min(elapsed), "max_ms": max(elapsed),
                     "all_elapsed_ms": elapsed})
    return rows


def environment():
    cpu_model = None
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        for line in cpuinfo.read_text().splitlines():
            if line.startswith("model name"):
                cpu_model = line.split(":", 1)[1].strip()
                break
    powercap = Path("/sys/class/powercap")
    energy_counters = []
    if powercap.exists():
        try:
            energy_counters = [str(p) for p in powercap.rglob("energy_uj") if p.is_file()]
        except OSError:
            pass
    return {
        "python": platform.python_version(), "numpy": np.__version__,
        "scipy": scipy.__version__, "platform": platform.platform(),
        "cpu_model": cpu_model, "logical_cpus_visible": os.cpu_count(),
        "clock_resolution_seconds": time.get_clock_info("perf_counter").resolution,
        "powercap_energy_counters_exposed": energy_counters,
        "nvidia_smi_available": shutil.which("nvidia-smi") is not None,
        "energy_joules_measured": None,
        "energy_note": "No energy consumption measurement was performed; elapsed time is not joules",
    }


def main():
    comparisons = compare_independent_solver()
    regressions = regression_examples()
    report = {
        "version": "0.3.0", "measurement_date_kst": "2026-12-28",
        "evidence_type": "synthetic_parameter_numerical_validation_and_local_runtime_measurement",
        "environment": environment(), "independent_solver_comparison": comparisons,
        "extreme_range_regressions": regressions, "runtime_benchmark": benchmark(),
        "all_numerical_checks_passed": comparisons["passed"] == comparisons["cases"]
            and all(r["passed"] for r in regressions),
        "limits": [
            "No human, animal, AI-consciousness, or neuroenergetic experiment was conducted",
            "The tested parameter domain and two regressions do not cover every binary64 input",
            "Exact-real Lean theorems do not prove the Python implementation or its rounding behavior",
            "The residual formula is evaluated in ordinary floating point, not interval arithmetic",
            "Runtime describes this shared execution environment, not a deployment guarantee",
        ],
    }
    destination = ROOT / "reports/practical-validation.json"
    destination.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({
        "comparison_cases_passed": f"{comparisons['passed']}/{comparisons['cases']}",
        "max_absolute_objective_difference": comparisons["max_absolute_objective_difference"],
        "max_kkt_gap_bound_diagnostic": comparisons["max_kkt_gap_bound_diagnostic"],
        "extreme_range_regressions_passed": sum(r["passed"] for r in regressions),
        "runtime_benchmark": [{k: r[k] for k in ("dimension", "median_ms", "p95_ms")}
                              for r in report["runtime_benchmark"]],
        "all_numerical_checks_passed": report["all_numerical_checks_passed"],
    }, indent=2))
    if not report["all_numerical_checks_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
