"""Reanalyse published species aggregates, not individual cognition data.

Source: Herculano-Houzel (2011), doi:10.1371/journal.pone.0017514,
Table 1. The source article is CC BY; preserve its attribution in exports.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parent
SOURCE_SHA256 = "5bf59e15d6cb7a0a296fefa6e02572413186cc5c0677eb3505fa16bac4d8b9e1"
PROCESSED_SHA256 = "e94474ede9b0a592f4f8a8c44ba13bd8ea13133af183fd3414b13d2ed1cce8d5"
FIELDS = ["structure", "species", "mass_g", "glucose_umol_g_min",
          "total_glucose_umol_min", "neurons", "published_glucose_umol_neuron_min",
          "source_doi", "source_table"]
SPECIES = ("mouse", "rat", "squirrel", "monkey", "baboon", "human")


def cell_text(element: ET.Element) -> str:
    """Preserve superscript meaning; plain itertext loses the exponent boundary."""
    parts = [element.text or ""]
    for child in element:
        parts.append(("^" if child.tag == "sup" else "") + cell_text(child))
        parts.append(child.tail or "")
    return "".join(parts).strip()


def number(element: ET.Element) -> float:
    value = float(cell_text(element).replace("−", "-").replace("×10^", "e").replace(",", ""))
    if not np.isfinite(value) or value <= 0:
        raise ValueError("Source measurements must be finite and positive")
    return value


def extract_table(path: Path) -> list[dict]:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Source XML checksum changed; inspect before accepting new data")
    root = ET.fromstring(raw)
    table = root.find(".//table-wrap[@id='pone-0017514-t001']")
    if table is None:
        raise ValueError("Published Table 1 missing")
    subtables = table.findall("./alternatives/table")
    if len(subtables) != 3:
        raise ValueError("Unexpected Table 1 structure")
    rows = []
    for structure, subtable, expected in zip(
            ("whole_brain", "cerebral_cortex", "cerebellum"), subtables, (6, 5, 5)):
        count = 0
        for row in subtable.findall("./tbody/tr"):
            cells = row.findall("td")
            species = cell_text(cells[0])
            if species == "variation":
                continue  # Summary ratios are not additional observations.
            if species not in SPECIES or len(cells) != 8:
                raise ValueError("Unexpected species or source columns")
            vals = [number(c) for c in cells[1:6]]
            rows.append(dict(zip(FIELDS, [structure, species, *vals,
                                         "10.1371/journal.pone.0017514", "1"])))
            count += 1
        if count != expected:
            raise ValueError("Unexpected observation count")
    return rows


def log_fit(x, y, labels=None) -> dict:
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.shape != y.shape or x.ndim != 1 or len(x) < 4:
        raise ValueError("At least four paired observations required")
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)) or np.any(x <= 0) or np.any(y <= 0):
        raise ValueError("Positive finite measurements required")
    lx, ly = np.log10(x), np.log10(y)
    labels = list(range(len(x))) if labels is None else list(labels)
    if len(labels) != len(x) or len(set(labels)) != len(labels):
        raise ValueError("Leave-one-out labels must be unique and match observation count")
    fit = stats.linregress(lx, ly)
    critical = float(stats.t.ppf(.975, len(x) - 2))
    loo = []
    slopes = []
    for i in range(len(x)):
        mask = np.arange(len(x)) != i
        subfit = stats.linregress(lx[mask], ly[mask])
        loo.append(float(ly[i] - (subfit.intercept + subfit.slope * lx[i])))
        slopes.append(float(subfit.slope))
    return {"n_species": len(x), "log_base": 10, "slope": float(fit.slope),
            "intercept": float(fit.intercept), "slope_se": float(fit.stderr),
            "slope_95ci_t": [float(fit.slope - critical * fit.stderr),
                             float(fit.slope + critical * fit.stderr)],
            "r_squared_log_scale": float(fit.rvalue ** 2),
            "p_slope_zero_illustrative_iid": float(fit.pvalue),
            "loocv_log10_rmse": float(np.sqrt(np.mean(np.square(loo)))),
            "leave_one_species_out_slopes": dict(zip(labels, slopes)),
            "ci_assumptions": "OLS t interval, independent homoskedastic species residuals; no phylogenetic correction"}


def analyse(rows: list[dict]) -> dict:
    whole = [r for r in rows if r["structure"] == "whole_brain"]
    if tuple(r["species"] for r in whole) != SPECIES:
        raise ValueError("Whole-brain species ordering or completeness changed")
    y = [r["total_glucose_umol_min"] for r in whole]
    mass = log_fit([r["mass_g"] for r in whole], y, SPECIES)
    neurons = log_fit([r["neurons"] for r in whole], y, SPECIES)
    ratios = np.array([r["total_glucose_umol_min"] / r["neurons"] for r in whole])
    return {
        "analysis_version": "0.2.0", "analysis_date_kst": "2026-12-28",
        "source_doi": "10.1371/journal.pone.0017514", "source_table": 1,
        "source_sha256": SOURCE_SHA256, "extracted_rows": len(rows),
        "processed_csv_sha256": PROCESSED_SHA256,
        "unit_of_analysis": "published species aggregate; not individual animals or humans",
        "glucose_unit": "micromole per minute", "mass_unit": "gram",
        "neuron_count_unit": "neurons", "models": {"mass": mass, "neurons": neurons},
        "original_reported_slopes": {"mass": .873, "neurons": .988},
        "absolute_slope_difference_from_published": {
            "mass": abs(mass["slope"] - .873), "neurons": abs(neurons["slope"] - .988)},
        "per_neuron_glucose_umol_min": {"mean": float(ratios.mean()),
            "sd_across_six_species": float(ratios.std(ddof=1)),
            "minimum": float(ratios.min()), "maximum": float(ratios.max()),
            "max_min_ratio": float(ratios.max() / ratios.min())},
        "limitations": [
            "Six species only; no phylogenetic correction, sampling-error propagation or independent validation.",
            "Total glucose is constructed from published mass-specific metabolic rates and structure masses.",
            "Different source measurements were combined at species level, not paired in the same individual.",
            "Published rounded Table 1 values may not recover original unrounded estimates or interval method exactly.",
            "A slope compatible with one is not proof of a universal constant energy cost per neuron.",
            "No intelligence, subjective experience, acute stress or abstraction variable is measured here."]}


def make_figure(rows, result, output: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    whole = [r for r in rows if r["structure"] == "whole_brain"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), constrained_layout=True)
    for ax, key, field, label, colour in zip(axes, ("mass", "neurons"), ("mass_g", "neurons"),
            ("Whole-brain mass (g)", "Whole-brain neurons (count)"), ("#2563eb", "#087f8c")):
        x = np.array([r[field] for r in whole]); y = [r["total_glucose_umol_min"] for r in whole]
        fit = result["models"][key]
        grid = np.geomspace(x.min() * .8, x.max() * 1.2, 100)
        ax.loglog(grid, 10 ** fit["intercept"] * grid ** fit["slope"], color=colour, alpha=.7)
        ax.scatter(x, y, color=colour, zorder=3, s=40)
        for row in whole:
            ax.annotate(row["species"], (row[field], row["total_glucose_umol_min"]),
                        xytext=(4, 6), textcoords="offset points", fontsize=8)
        ci = fit["slope_95ci_t"]
        ax.set_title(f"Exponent {fit['slope']:.3f}  |  95% t CI [{ci[0]:.3f}, {ci[1]:.3f}]")
        ax.set_xlabel(label); ax.set_ylabel("Total glucose use (µmol/min)")
        ax.grid(alpha=.15, which="both")
        ax.margins(x=.2, y=.2)
    fig.suptitle("Published brain-metabolism data: six species, Table 1\nHerculano-Houzel (2011); descriptive reanalysis without phylogenetic correction", fontsize=12)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=180, metadata={"Description": "CC BY source data; doi:10.1371/journal.pone.0017514. Not an intelligence comparison."})
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", action="store_true", help="Extract Table 1 from the checksum-pinned downloaded XML")
    args = parser.parse_args()
    path = ROOT / "data/processed/brain_metabolism_table1.csv"
    if args.extract:
        rows = extract_table(ROOT / "data/raw/herculano_houzel_2011.xml")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
            writer.writeheader(); writer.writerows(rows)
    else:
        if hashlib.sha256(path.read_bytes()).hexdigest() != PROCESSED_SHA256:
            raise ValueError("Processed CSV checksum changed; re-extract from the verified source XML")
        with path.open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            for key in FIELDS[2:7]:
                row[key] = float(row[key])
    if hashlib.sha256(path.read_bytes()).hexdigest() != PROCESSED_SHA256:
        raise ValueError("Extracted CSV no longer matches the audited Table 1")
    result = analyse(rows)
    out = ROOT / "reports/brain-results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    make_figure(rows, result, ROOT / "figures/brain-scaling.png")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
