"""Compile the research proofs and audit their transitive axiom dependencies.

Run after installing the pinned Lean toolchain and Mathlib dependencies.
This checks exact-real mathematical statements, not empirical truth, Python
rounding correctness, or the physical realizability of assumed technologies.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import time

STUDY = Path(__file__).resolve().parent
REPOSITORY = STUDY.parents[1]
FORMAL = STUDY / "formal"
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
MATHLIB_REV = "c44e0c8ee63ca166450922a373c7409c5d26b00b"
FORBIDDEN = re.compile(
    r"\b(?:sorry|admit|axiom|native_decide|unsafe|implemented_by|extern|"
    r"ofReduceBool|trustCompiler|skipKernelTC)\b"
)


def without_comments_and_strings(source):
    """Retain code tokens while handling Lean's nested block comments."""
    output = []
    index = 0
    depth = 0
    quoted = False
    while index < len(source):
        pair = source[index:index + 2]
        if depth:
            if pair == "/-":
                depth += 1
                index += 2
            elif pair == "-/":
                depth -= 1
                index += 2
            else:
                output.append("\n" if source[index] == "\n" else " ")
                index += 1
        elif quoted:
            if source[index] == "\\":
                index += 2
            elif source[index] == '"':
                quoted = False
                index += 1
                output.append(" ")
            else:
                output.append("\n" if source[index] == "\n" else " ")
                index += 1
        elif pair == "/-":
            depth = 1
            index += 2
            output.append(" ")
        elif pair == "--":
            newline = source.find("\n", index)
            index = len(source) if newline < 0 else newline
        elif source[index] == '"':
            quoted = True
            index += 1
            output.append(" ")
        else:
            output.append(source[index])
            index += 1
    if depth or quoted:
        raise ValueError("Unterminated Lean comment or string")
    return "".join(output)


def execute(command, label, records):
    start = time.perf_counter()
    result = subprocess.run(command, cwd=FORMAL, text=True, capture_output=True)
    elapsed = time.perf_counter() - start
    log = result.stdout + result.stderr
    (FORMAL / ".build" / f"{label}.log").write_text(log, encoding="utf-8")
    records.append({"stage": label, "exit_code": result.returncode,
                    "seconds": elapsed})
    if result.returncode:
        raise RuntimeError(f"{label} failed\n{log}")
    return log


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lake", default="lake", help="Lake executable or absolute path")
    args = parser.parse_args()
    lake = shutil.which(args.lake)
    if not lake:
        raise SystemExit("Lake is unavailable. Install the pinned Lean toolchain first.")
    (FORMAL / ".build").mkdir(exist_ok=True)
    receipt = {
        "version": "0.3.0",
        "execution_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "passed": False,
        "allowed_axioms": sorted(ALLOWED_AXIOMS),
        "stages": [],
        "source_sha256": {},
        "scope": "Exact-real mathematical model and original algebra; no empirical validation or Python refinement proof",
        "trust": "Pinned Lean 4 kernel and Mathlib; standard axioms allowed; no external independent kernel run",
    }
    try:
        toolchain = (FORMAL / "lean-toolchain").read_text().strip()
        if toolchain != "leanprover/lean4:v4.19.0":
            raise RuntimeError("Unexpected Lean toolchain")
        manifest = json.loads((FORMAL / "lake-manifest.json").read_text())
        mathlib = next(p for p in manifest["packages"] if p["name"] == "mathlib")
        if mathlib["rev"] != MATHLIB_REV:
            raise RuntimeError("Unexpected Mathlib revision")
        receipt["toolchain"] = toolchain
        receipt["mathlib_revision"] = mathlib["rev"]
        receipt["dependency_revisions"] = {p["name"]: p["rev"] for p in manifest["packages"]}
        receipt["lake_manifest_sha256"] = hashlib.sha256(
            (FORMAL / "lake-manifest.json").read_bytes()).hexdigest()
        version = execute([lake, "env", "lean", "--version"], "lean-version", receipt["stages"])
        if "version 4.19.0," not in version:
            raise RuntimeError("Executed Lean version differs from pinned version")
        receipt["lean_version_output"] = version.strip()

        sources = [REPOSITORY / "CivilizationModel.lean", FORMAL / "CognitiveEvolution.lean",
                   *sorted((FORMAL / "CognitiveEvolution").glob("*.lean"))]
        named_counts = {}
        for path in sources:
            relative = str(path.relative_to(REPOSITORY))
            code = without_comments_and_strings(path.read_text())
            found = FORBIDDEN.search(code)
            if found:
                raise RuntimeError(f"Disallowed proof token {found.group()} in {relative}")
            named_counts[relative] = len(re.findall(r"\b(?:theorem|lemma)\s+[A-Za-z_]", code))
            receipt["source_sha256"][relative] = hashlib.sha256(path.read_bytes()).hexdigest()
        receipt["named_theorems_by_source"] = named_counts
        receipt["named_theorems_total"] = sum(named_counts.values())
        receipt["source_guard_passed"] = True

        execute([lake, "build"], "lake-build", receipt["stages"])
        # Re-elaborate every proof-bearing source even if Lake's build was cached.
        execute([lake, "env", "lean", "-DwarningAsError=true", "-R", "../../..",
                 "../../../CivilizationModel.lean"], "parent-fresh-check", receipt["stages"])
        for path in sorted((FORMAL / "CognitiveEvolution").glob("*.lean")):
            execute([lake, "env", "lean", "-DwarningAsError=true", str(path.relative_to(FORMAL))],
                    "fresh-" + path.stem.lower(), receipt["stages"])

        audit = execute([lake, "env", "lean", "-DwarningAsError=true", "Audit.lean"],
                        "axiom-audit", receipt["stages"])
        declarations = []
        count = None
        for line in audit.splitlines():
            if line.startswith("AUDIT|"):
                _, name, kind, dependencies = line.split("|", 3)
                axioms = dependencies.split(",") if dependencies else []
                if set(axioms) - ALLOWED_AXIOMS:
                    raise RuntimeError(f"Unexpected axiom dependency for {name}")
                declarations.append({"name": name, "kind": kind, "axioms": axioms})
            elif line.startswith("AUDIT_COUNT|"):
                count = int(line.split("|", 1)[1])
        if count is None or count == 0 or len(declarations) != count:
            raise RuntimeError("Axiom audit count is missing or incomplete")
        if len({row["name"] for row in declarations}) != count:
            raise RuntimeError("Duplicate audited declaration")
        receipt["audited_declarations"] = sorted(declarations, key=lambda row: row["name"])
        receipt["audited_declaration_count"] = count
        receipt["axiom_audit_passed"] = True
        receipt["audit_source_sha256"] = hashlib.sha256((FORMAL / "Audit.lean").read_bytes()).hexdigest()
        receipt["passed"] = True
    except Exception as error:
        receipt["error"] = str(error)
    destination = STUDY / "reports/formal-validation.json"
    destination.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: receipt.get(key) for key in (
        "passed", "toolchain", "mathlib_revision", "named_theorems_total",
        "audited_declaration_count", "source_guard_passed", "axiom_audit_passed", "error"
    )}, indent=2))
    if not receipt["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
