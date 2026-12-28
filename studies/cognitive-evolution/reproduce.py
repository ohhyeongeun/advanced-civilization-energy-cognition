"""Run the paper's computations and tests; optionally fetch pinned public sources."""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import platform
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent


def run(script, *arguments, output=None):
    command = [sys.executable, str(ROOT / script), *arguments]
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(f"{script} failed\n{result.stdout}\n{result.stderr}")
    if output:
        (ROOT / output).write_text(result.stdout, encoding="utf-8")
    print(f"PASS {script}")


def tests(folder):
    stream = io.StringIO()
    loader = unittest.TestLoader()
    suite = loader.discover(str(folder), pattern="test_*.py")
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    print(stream.getvalue())
    return {"tests_run": result.testsRun, "skipped": len(result.skipped),
            "skip_reasons": [{"test": t.id(), "reason": reason} for t, reason in result.skipped],
            "failures": len(result.failures), "errors": len(result.errors),
            "successful": result.wasSuccessful()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="Download and verify small original sources, then execute the full reanalysis")
    args = parser.parse_args()
    if args.fetch:
        run("fetch_data.py")
    run("model.py", output="results.csv")
    run("allocation_model.py", output="simulation_results.csv")
    run("brain_analysis.py", *(["--extract"] if args.fetch else []))
    has_stress_data = all((ROOT / "data/raw" / filename).exists() for filename in (
        "stressAffectAndECData.csv", "stressAffectAndECSyntax.R"))
    if has_stress_data:
        run("stress_analysis.py")
    else:
        print("SKIP stress reanalysis: original files absent; use --fetch. Stored results were not recomputed.")
    study = tests(ROOT)
    parent = tests(ROOT.parents[1] / "tests")
    receipt = {
        "version": "0.3.0", "source_audit_date": "2026-12-28",
        "python": platform.python_version(), "fetch_requested": args.fetch,
        "brain_table_reextracted": args.fetch, "stress_reanalysis_executed": has_stress_data,
        "study_tests": study, "parent_tests": parent,
        "total_tests_run": study["tests_run"] + parent["tests_run"],
        "total_skipped": study["skipped"] + parent["skipped"],
        "all_tests_successful": study["successful"] and parent["successful"],
        "outputs_sha256": {},
        "scope": "Executed numerical checks and secondary-data analyses; not independent experimental replication or peer review",
    }
    outputs = ["results.csv", "simulation_results.csv", "data/processed/brain_metabolism_table1.csv",
               "reports/brain-results.json", "figures/brain-scaling.png"]
    if has_stress_data:
        outputs += ["reports/stress-results.json", "reports/stress-provenance.json",
                    "reports/stress-reanalysis.md", "figures/stress-effects.png"]
    for path in outputs:
        receipt["outputs_sha256"][path] = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
    (ROOT / "reports/validation.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))
    if not receipt["all_tests_successful"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
