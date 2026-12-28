"""Execute two real CPU workloads and predict later counts from calibration.

Run with the Python standard library: ``python task_replay.py``.
Nominal workload time is 2.10 seconds. There are no sleeps or network calls.
Input data and allocation weights are synthetic; completed work is measured.
This is an engineering demonstration, not human or AI cognitive evidence.
"""
from __future__ import annotations

import json
import platform
import random
from pathlib import Path
from time import get_clock_info, perf_counter_ns
from typing import Callable


ROOT = Path(__file__).resolve().parent
SEED = 20261228
CALIBRATION_NS = 300_000_000  # Per workload, excluding setup.
BLOCK_NS = 500_000_000


def workloads() -> tuple[dict[str, Callable[[], bool]], dict]:
    """Construct fixed inputs and independently checkable expected outputs."""
    order = list(range(512))
    random.Random(SEED).shuffle(order)
    sort_input = tuple(order)
    sort_expected = list(range(512))

    rng = random.Random(SEED + 1)
    expected = {
        "version": 1,
        "records": [
            {"index": i, "value": rng.randrange(-10_000, 10_001),
             "label": f"item_{i:03d}", "flags": [i % 2 == 0, i % 3 == 0]}
            for i in range(64)
        ],
    }
    payload = json.dumps(expected, sort_keys=True, separators=(",", ":"))

    def sort_and_check() -> bool:
        # Every call performs a fresh sort and checks the entire output.
        return sorted(sort_input) == sort_expected

    def parse_and_check() -> bool:
        # Every call parses the text anew and checks the full nested structure.
        return json.loads(payload) == expected

    manifest = {
        "sort_512": {
            "input_seed": SEED,
            "generation": "random.Random(seed).shuffle(list(range(512)))",
            "input_items": len(sort_input),
            "success_rule": "fresh sorted(input) equals list(range(512))",
        },
        "parse_json_64": {
            "input_seed": SEED + 1,
            "input_records": len(expected["records"]),
            "payload_bytes_utf8": len(payload.encode("utf-8")),
            "generation": "fixed schema and seeded integers; see workloads()",
            "success_rule": "fresh json.loads(payload) equals full original structure",
        },
    }
    return {"sort_512": sort_and_check, "parse_json_64": parse_and_check}, manifest


def run_segment(name: str, work: Callable[[], bool], budget_ns: int) -> dict:
    """Measure wall time including real work, full checking and loop overhead."""
    attempts = successes = 0
    exception_count = 0
    first_exceptions: list[str] = []
    start_ns = perf_counter_ns()
    deadline_ns = start_ns + budget_ns
    while perf_counter_ns() < deadline_ns:
        attempts += 1
        try:
            correct = work()
        except Exception as exc:
            correct = False
            exception_count += 1
            if len(first_exceptions) < 3:
                first_exceptions.append(f"{type(exc).__name__}: {exc}")
        successes += int(correct)
    end_ns = perf_counter_ns()
    elapsed_ns = end_ns - start_ns
    seconds = elapsed_ns / 1_000_000_000
    return {
        "task": name,
        "start_perf_counter_ns": start_ns,
        "end_perf_counter_ns": end_ns,
        "planned_active_ns": budget_ns,
        "active_elapsed_ns": elapsed_ns,
        "active_elapsed_seconds": seconds,
        "attempts": attempts,
        "successes": successes,
        "failures": attempts - successes,
        "exception_count": exception_count,
        "first_exceptions": first_exceptions,
        "attempts_per_active_second": attempts / seconds,
        "success_probability": successes / attempts if attempts else None,
        "successful_jobs_per_active_second": successes / seconds,
        "deadline_overshoot_ns": max(0, elapsed_ns - budget_ns),
    }


def prediction(observed: int, expected: float) -> dict:
    residual = observed - expected
    return {
        "predicted_successes": expected,
        "observed_successes": observed,
        "observed_minus_predicted_successes": residual,
        "relative_error_observed_minus_predicted_over_predicted": (
            residual / expected if expected else None
        ),
    }


def run_block(block_name: str, weights: dict[str, int], order: list[str],
              work: dict[str, Callable[[], bool]], calibration: dict) -> dict:
    # Weights and all budgets are fixed before either held-out result is seen.
    total_weight = sum(weights.values())
    budgets = {name: BLOCK_NS * weights[name] // total_weight for name in order}
    budgets[order[-1]] += BLOCK_NS - sum(budgets.values())
    start_ns = perf_counter_ns()
    segments = [run_segment(name, work[name], budgets[name]) for name in order]
    end_ns = perf_counter_ns()
    wall_ns = end_ns - start_ns
    available_ns = wall_ns  # No planned unavailable interval; not CPU utilization.
    active_ns = sum(s["active_elapsed_ns"] for s in segments)

    for segment in segments:
        name = segment["task"]
        baseline = calibration[name]
        # Never replace these frozen rates with this block's measured rates.
        r_cal = baseline["attempts_per_active_second"]
        p_cal = baseline["success_probability"]
        if p_cal is None:
            raise RuntimeError(f"No calibration attempts completed for {name}")
        baseline_success_rate = r_cal * p_cal
        planned_prediction = baseline_success_rate * budgets[name] / 1_000_000_000
        exposure_prediction = baseline_success_rate * segment["active_elapsed_seconds"]
        allocation = segment["active_elapsed_ns"] / available_ns
        observed_throughput = segment["successes"] / (wall_ns / 1_000_000_000)
        segment.update({
            "synthetic_allocation_weight": weights[name],
            "planned_allocation_fraction": weights[name] / total_weight,
            "actual_fraction_of_available_wall_time": allocation,
            "calibration_attempts_per_active_second_used": r_cal,
            "calibration_success_probability_used": p_cal,
            "prospective_prediction_from_planned_time": prediction(
                segment["successes"], planned_prediction),
            "calibration_prediction_conditioned_on_actual_exposure": prediction(
                segment["successes"], exposure_prediction),
            "observed_successes_per_block_wall_second": observed_throughput,
            "same_block_accounting_identity_only": {
                "a_times_q_times_observed_r_times_observed_p": (
                    allocation * segment["successful_jobs_per_active_second"]),
                "observed_successes_per_block_wall_second": observed_throughput,
                "is_out_of_sample_prediction": False,
            },
        })

    total_successes = sum(s["successes"] for s in segments)
    actual_prediction = sum(
        s["calibration_prediction_conditioned_on_actual_exposure"]["predicted_successes"]
        for s in segments
    )
    planned_prediction = sum(
        s["prospective_prediction_from_planned_time"]["predicted_successes"]
        for s in segments
    )
    return {
        "block": block_name,
        "synthetic_weights": weights,
        "task_execution_order": order,
        "planned_active_budget_ns": BLOCK_NS,
        "start_perf_counter_ns": start_ns,
        "end_perf_counter_ns": end_ns,
        "wall_elapsed_ns": wall_ns,
        "wall_elapsed_seconds": wall_ns / 1_000_000_000,
        "available_wall_time_ns": available_ns,
        "availability_fraction": 1.0,
        "planned_unavailable_ns": 0,
        "intentional_idle_ns": 0,
        "measured_task_active_ns": active_ns,
        "unassigned_scheduler_and_bookkeeping_overhead_ns": wall_ns - active_ns,
        "sum_actual_allocation_fractions": active_ns / available_ns,
        "segments": segments,
        "total_successes_bookkeeping_only": total_successes,
        "total_prediction_given_actual_exposure": prediction(
            total_successes, actual_prediction),
        "total_prediction_from_planned_time": prediction(
            total_successes, planned_prediction),
        "integrity": {
            "nonnegative_unassigned_time": wall_ns >= active_ns,
            "segments_nonoverlapping": all(
                left["end_perf_counter_ns"] <= right["start_perf_counter_ns"]
                for left, right in zip(segments, segments[1:])
            ),
            "all_outputs_correct": all(s["failures"] == 0 for s in segments),
        },
    }


def main() -> None:
    program_start_ns = perf_counter_ns()
    work, input_manifest = workloads()
    names = list(work)
    calibration = {
        name: run_segment(name, work[name], CALIBRATION_NS) for name in names
    }
    schedule = [
        ("equal", {names[0]: 1, names[1]: 1}, names),
        ("sort_priority", {names[0]: 3, names[1]: 1}, list(reversed(names))),
        ("parse_priority", {names[0]: 1, names[1]: 3}, names),
    ]
    blocks = [run_block(label, weights, order, work, calibration)
              for label, weights, order in schedule]
    measured_end_ns = perf_counter_ns()
    all_segments = list(calibration.values()) + [
        segment for block in blocks for segment in block["segments"]
    ]
    clock = get_clock_info("perf_counter")
    report = {
        "schema_version": "1.0",
        "scope": "Real nonhuman CPU execution using synthetic fixed inputs and allocation weights",
        "command": "python task_replay.py",
        "python_version": platform.python_version(),
        "input_reproducibility": "Fixed seeds and generation code; runtime rates are not deterministic",
        "input_manifest": input_manifest,
        "clock": {
            "all_timestamps_from": "time.perf_counter_ns",
            "unit": "nanoseconds",
            "monotonic": clock.monotonic,
            "nominal_resolution_seconds": clock.resolution,
            "resolution_is_not_an_accuracy_guarantee": True,
        },
        "timing": {
            "program_start_perf_counter_ns": program_start_ns,
            "measurement_end_perf_counter_ns": measured_end_ns,
            "elapsed_seconds_before_report_serialization": (
                measured_end_ns - program_start_ns) / 1_000_000_000,
            "nominal_workload_seconds": (
                len(names) * CALIBRATION_NS + len(schedule) * BLOCK_NS) / 1_000_000_000,
            "sleep_calls": 0,
            "scope": "Wall time includes work, correctness checks and timing-loop overhead; OS preemption is not removed",
            "availability_definition": "No intentionally unavailable interval within held-out blocks; a=1 is a schedule convention, not measured CPU utilization or human attention",
        },
        "calibration_segments": calibration,
        "held_out_blocks": blocks,
        "prediction_method": {
            "frozen_rates": "Each task uses only its preceding separate calibration segment's r and p",
            "prospective": "predicted successes = planned task seconds * calibration r * calibration p",
            "exposure_conditioned": "predicted successes = measured held-out active seconds * calibration r * calibration p; held-out successes are not used to fit rates",
            "identity": "Same-block a*q*r*p equals successes/wall seconds by definition and is not prediction evidence",
            "error_acceptance_threshold": None,
            "interpretation": "All errors are reported; no threshold is chosen to turn prediction quality into a pass",
        },
        "energy": {
            "measured": False,
            "joules": None,
            "successes_per_joule": None,
            "reason": "This run does not read energy counters or infer watts from execution time",
        },
        "aggregate_integrity": {
            "total_attempts": sum(s["attempts"] for s in all_segments),
            "total_successes": sum(s["successes"] for s in all_segments),
            "total_failures": sum(s["failures"] for s in all_segments),
            "total_exceptions": sum(s["exception_count"] for s in all_segments),
            "every_completed_attempt_was_checked": True,
            "all_block_integrity_checks_true": all(
                all(b["integrity"].values()) for b in blocks),
        },
        "limitations": [
            "One process, two fixed small workloads, one calibration per task and three sequential blocks; no population inference or confidence interval",
            "Repeated inputs remain cache-friendly; order, warm-up, clock frequency and competing load can change observed rates",
            "Active wall time includes correctness checking and bookkeeping; it is not CPU hardware-active time",
            "An in-flight job is completed and checked after a deadline, so measured active time may exceed its target",
            "Task job counts have different computational meanings; combined counts are bookkeeping, not a universal capability score",
            "Synthetic scheduling weights were not fitted to human or AI behavior; this does not test stress, cognition, emotion or consciousness",
            "No energy, brain metabolism, CPU utilization or physical display/input timing was measured",
        ],
    }
    output = ROOT / "reports" / "task-replay.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "report": str(output.relative_to(ROOT)),
        "elapsed_seconds": report["timing"]["elapsed_seconds_before_report_serialization"],
        "integrity": report["aggregate_integrity"],
        "blocks": [{"block": b["block"],
                    **b["total_prediction_given_actual_exposure"]} for b in blocks],
    }, indent=2))
    if (report["aggregate_integrity"]["total_failures"]
            or not report["aggregate_integrity"]["all_block_integrity_checks_true"]):
        raise SystemExit("Completed report contains workload or time-accounting failures")


if __name__ == "__main__":
    main()
