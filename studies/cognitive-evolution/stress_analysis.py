#!/usr/bin/env python3
"""Independent complete-case reanalysis of Shields et al. (2024) OSF data.

The authors' Bayesian models are NOT reproduced by this script. We reproduce
sample accounting and compute new Welch contrasts plus Yuen sensitivity checks.
No participant records or identifiers are written to the public outputs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
from scipy import special, stats

ROOT = Path(__file__).resolve().parent
SOURCES = [
    {
        "filename": "stressAffectAndECData.csv",
        "url": "https://osf.io/download/zxtev/",
        "metadata_url": "https://api.osf.io/v2/files/64ce7c72c7ab29320ad4df9f/",
        "size_bytes": 26920,
        "sha256": "4e7cc409136616628dcf80635a9cdc05e292a1c698ac4c84610fb9b551fde67c",
    },
    {
        "filename": "stressAffectAndECSyntax.R",
        "url": "https://osf.io/download/rjybn/",
        "metadata_url": "https://api.osf.io/v2/files/64ce7c699cbf0343b91e4710/",
        "size_bytes": 43423,
        "sha256": "a2a5540362a97237b660d60e7ffaea7161d4de017f9cc439ed7a83d0c50b1a85",
    },
]
OUTCOMES = {
    "stroopEffect": ("Stroop interference", "ms"),
    "postErrorSlowing": ("Post-error slowing", "ms"),
    "conflictDeltaAffect": ("Conflict-related affect difference", "affect-scale points"),
    "errorDeltaAffect": ("Error-related affect difference", "affect-scale points"),
}
MANIPULATIONS = {
    "panas_change": ("PANAS negative affect change", "PANAS points", "panasNegPre", "panasNegPost"),
    "cortisol_change": ("Salivary cortisol change", "nmol/L", "cort.t1", "cort.t2"),
}


def verify_file(path: Path, source: dict) -> dict:
    """Reject silent upstream changes before any statistical analysis."""
    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    if actual != source["sha256"] or len(raw) != source["size_bytes"]:
        raise ValueError(f"Source integrity mismatch for {path.name}; re-audit the upstream version.")
    return {**source, "verified_size_bytes": len(raw), "verified_sha256": actual, "verified": True}


def read_source(path: Path) -> pd.DataFrame:
    verify_file(path, SOURCES[0])
    frame = pd.read_csv(path)
    required = {"id", "condition", *OUTCOMES}
    required.update(v for entry in MANIPULATIONS.values() for v in entry[2:])
    if not required.issubset(frame.columns):
        raise ValueError("Missing required analysis columns")
    if frame["id"].isna().any() or frame["id"].duplicated().any():
        raise ValueError("Missing or duplicated subject identifiers; do not treat duplicate rows as independent")
    if set(frame["condition"]) != {"Stress", "Control"}:
        raise ValueError("Unexpected condition coding")
    for name in required - {"id", "condition"}:
        frame[name] = pd.to_numeric(frame[name], errors="raise")
        if np.isinf(frame[name].to_numpy(dtype=float)).any():
            raise ValueError(f"Non-finite value in {name}")
    return frame


def holm_adjust(p_values: list[float]) -> list[float]:
    """Holm step-down adjusted p values, returned in original endpoint order."""
    p = np.asarray(p_values, dtype=float)
    if p.ndim != 1 or not np.isfinite(p).all() or ((p < 0) | (p > 1)).any():
        raise ValueError("p values must be finite numbers in [0, 1]")
    order = np.argsort(p, kind="stable")
    adjusted = np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1))
    result = np.empty_like(p)
    result[order] = np.minimum(adjusted, 1.0)
    return result.tolist()


def clean_values(values) -> np.ndarray:
    values = np.asarray(values, dtype=float)
    if np.isinf(values).any():
        raise ValueError("Infinite observations are invalid")
    values = values[~np.isnan(values)]
    if len(values) < 3:
        raise ValueError("Each group requires at least three observed values")
    return values


def contrast(stress_values, control_values, trim: float = 0.0) -> dict:
    """Stress minus Control; missing values removed separately per endpoint/group."""
    s, c = clean_values(stress_values), clean_values(control_values)
    result = stats.ttest_ind(s, c, equal_var=False, trim=trim)
    interval = result.confidence_interval(confidence_level=0.95)
    difference = float(stats.trim_mean(s, trim) - stats.trim_mean(c, trim))
    output = {
        "method": "Welch unequal-variance t" if trim == 0 else "Yuen unequal-variance trimmed-mean t",
        "estimand": "arithmetic mean difference" if trim == 0 else "20%-per-tail trimmed mean difference",
        "contrast": "Stress minus Control",
        "trim_per_tail": trim,
        "n_stress_observed": len(s),
        "n_control_observed": len(c),
        "n_stress_after_trimming": len(s) - 2 * math.floor(trim * len(s)),
        "n_control_after_trimming": len(c) - 2 * math.floor(trim * len(c)),
        "stress_mean": float(stats.trim_mean(s, trim)),
        "control_mean": float(stats.trim_mean(c, trim)),
        "mean_difference": difference,
        "ci95_low": float(interval.low),
        "ci95_high": float(interval.high),
        "interval_type": "pointwise frequentist confidence interval, not multiplicity-adjusted",
        "t": float(result.statistic),
        "df": float(result.df),
        "p_two_sided": float(result.pvalue),
    }
    if trim == 0:
        df = len(s) + len(c) - 2
        pooled_sd = math.sqrt(((len(s) - 1) * s.var(ddof=1) + (len(c) - 1) * c.var(ddof=1)) / df)
        correction = math.exp(special.gammaln(df / 2) - 0.5 * math.log(df / 2) - special.gammaln((df - 1) / 2))
        output.update({
            "stress_sd": float(s.std(ddof=1)),
            "control_sd": float(c.std(ddof=1)),
            "hedges_g": correction * difference / pooled_sd,
            "hedges_g_definition": "descriptive pooled-SD standardized mean difference with exact normal-theory J correction; no g interval reported",
        })
    return output


def analyze(frame: pd.DataFrame) -> dict:
    groups = {group: int((frame.condition == group).sum()) for group in ("Stress", "Control")}
    endpoints, trimmed = [], []
    for key, (label, unit) in OUTCOMES.items():
        s = frame.loc[frame.condition == "Stress", key]
        c = frame.loc[frame.condition == "Control", key]
        base = {"variable": key, "label": label, "unit": unit,
                "missing_stress": int(s.isna().sum()), "missing_control": int(c.isna().sum())}
        endpoints.append({**base, **contrast(s, c)})
        trimmed.append({**base, **contrast(s, c, trim=0.2)})
    for rows in (endpoints, trimmed):
        for row, p in zip(rows, holm_adjust([r["p_two_sided"] for r in rows])):
            row["holm_p_four_endpoints"] = p
    checks = []
    for key, (label, unit, pre, post) in MANIPULATIONS.items():
        change = frame[post] - frame[pre]  # paired within-person subtraction before group comparison
        checks.append({"variable": key, "label": label, "unit": unit,
                       "definition": f"({post} - {pre}) in Stress minus the same change in Control",
                       **contrast(change[frame.condition == "Stress"], change[frame.condition == "Control"])})
    for row, p in zip(checks, holm_adjust([r["p_two_sided"] for r in checks])):
        row["holm_p_two_manipulation_checks"] = p
    return {
        "analysis_status": "independent_frequentist_reanalysis_not_original_Bayesian_reproduction",
        "audit_date": "2026-12-28",
        "data_type": "author-shared participant-level summary data; not trial-level measurements",
        "sample_size": len(frame),
        "group_counts": groups,
        "missingness_rule": "available cases separately per endpoint; no imputation, global complete-case deletion, or outcome outlier removal",
        "inference_scope": "contrasts among observed participants, not an intention-to-treat estimate; post-randomization missingness may select the sample",
        "multiplicity": {
            "primary_family": "four supplied task endpoints; Holm step-down adjustment",
            "sensitivity_family": "same four endpoints under a different trimmed-mean estimand; separate Holm adjustment, exploratory only",
            "manipulation_family": "two changes (negative affect and cortisol); separate Holm adjustment",
            "intervals": "all plotted/tabulated 95% intervals are pointwise and not familywise",
        },
        "primary_contrasts": endpoints,
        "trimmed_sensitivity": trimmed,
        "manipulation_checks": checks,
        "original_analysis_reproduction": {
            "status": "not_run",
            "reason": "Rscript/Stan/JAGS Bayesian execution not available in this validation environment; independent tests estimate different quantities",
            "author_script_available": True,
            "trial_aggregation_reproduced": False,
            "limits": "No trial-level records are supplied by this OSF CSV. Original preprocessing, excluded participants, latent clusters, mediation, and Bayesian posteriors have not been reproduced.",
        },
        "interpretation": "Task-specific, estimator-sensitive effects cannot validate a general survival-mode, abstract-thought, humanity, consciousness, or AI-emotion hypothesis.",
        "runtime": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__, "scipy": scipy.__version__, "Rscript_available": shutil.which("Rscript") is not None},
    }


def draw_figure(results: dict, target: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(11.6, 7.2), constrained_layout=True)
    for ax, raw, trim in zip(axes.flat, results["primary_contrasts"], results["trimmed_sensitivity"]):
        for row, y, color in ((raw, 1, "#245a81"), (trim, 0, "#b55d23")):
            x = row["mean_difference"]
            ax.errorbar(x, y, xerr=[[x-row["ci95_low"]], [row["ci95_high"]-x]],
                        fmt="o", color=color, capsize=5, lw=2, markersize=7)
        ax.axvline(0, color="#6c757d", linewidth=1, linestyle="--")
        ax.set_yticks([1, 0], ["Arithmetic mean\nWelch", "20% trimmed mean\nYuen"])
        ax.set_ylim(-0.65, 1.65)
        ax.set_title(raw["label"], fontweight="bold", fontsize=11)
        ax.set_xlabel(f"Stress − Control ({raw['unit']})")
        ax.grid(axis="x", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Independent reanalysis: estimator sensitivity\nPointwise 95% confidence intervals; different estimands", fontsize=15, fontweight="bold")
    fig.savefig(target, dpi=180)
    plt.close(fig)


def write_report(results: dict, report_path: Path) -> None:
    lines = [
        "# Acute-stress data audit and independent reanalysis", "",
        "Audit date: 2026-12-28. Source: Shields et al. (2024), [DOI 10.1016/j.psyneuen.2023.106942](https://doi.org/10.1016/j.psyneuen.2023.106942); [author data and R syntax](https://osf.io/pfa7v/).", "",
        "## What was verified", "",
        "Both author files were downloaded and their byte sizes and SHA-256 values matched the OSF metadata. The CSV contains 155 participant summaries: Stress 76, Control 79. It does not contain trial-level responses. The analysis below is newly calculated from those summaries. It is not a rerun of the paper's Bayesian model.", "",
        "The study used a randomized, laboratory Zoom-adapted stress manipulation and a modified Stroop task. Its four outcomes are interference, post-error slowing, conflict-related affect, and error-related affect. Affect ratings run from 1 (less pleasant) to 6 (more pleasant); negative affect differences therefore indicate lower pleasantness. Cortisol uses nmol/L; PANAS negative-affect averages use a 1–5 scale. [Methods, pp. 2–5](https://ascanlab.org/wp-content/uploads/2024/02/1-s2.0-S0306453023009204-main.pdf).", "",
        "## Independent primary contrasts", "",
        "Every contrast is Stress minus Control. We use endpoint-specific available cases, unequal-variance Welch tests, arithmetic means, and two-sided pointwise 95% confidence intervals. No outcome values were discarded as outliers and no missing values were imputed. Holm p values cover the four endpoints as one family. This analysis was designed after reading the paper and is exploratory.", "",
        "| Outcome | n Stress / Control | Mean difference | Pointwise 95% CI | Welch df | p | Holm p | Hedges g |", "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results["primary_contrasts"]:
        lines.append(f"| {r['label']} ({r['unit']}) | {r['n_stress_observed']} / {r['n_control_observed']} | {r['mean_difference']:.5f} | [{r['ci95_low']:.5f}, {r['ci95_high']:.5f}] | {r['df']:.3f} | {r['p_two_sided']:.6g} | {r['holm_p_four_endpoints']:.6g} | {r['hedges_g']:.4f} |")
    lines += ["", "Hedges g is a descriptive pooled-SD standardized contrast with the exact normal-theory small-sample correction. Its point estimate does not replace the unequal-variance interval for the raw-unit mean difference.", "",
        "## Estimator sensitivity", "",
        "For each endpoint we also apply Yuen's unequal-variance test after trimming 20% from each tail within each group. The integer trim count is floor(0.2 × observed n) per tail. These are trimmed-mean estimates, not the same estimand as arithmetic means. The same four endpoints form a separate exploratory sensitivity family; these results do not provide an additional independent confirmation. The source paper used robust Bayesian estimation, so neither calculation reproduces its posterior.", "",
        "| Outcome | Effective n Stress / Control | Trimmed difference | Pointwise 95% CI | Yuen df | p | Holm p |", "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results["trimmed_sensitivity"]:
        lines.append(f"| {r['label']} | {r['n_stress_after_trimming']} / {r['n_control_after_trimming']} | {r['mean_difference']:.5f} | [{r['ci95_low']:.5f}, {r['ci95_high']:.5f}] | {r['df']:.3f} | {r['p_two_sided']:.6g} | {r['holm_p_four_endpoints']:.6g} |")
    lines += ["", "![Estimator sensitivity](../figures/stress-effects.png)", "",
        "The post-error-slowing contrast passes the four-endpoint Holm threshold under the arithmetic-mean analysis, while the conflict-related-affect contrast passes it under the trimmed-mean analysis. The other version of each contrast does not pass its family's threshold. Therefore, the evidence is sensitive to the chosen estimand and distributional treatment. This is a methodological finding of this reanalysis, not proof that one analysis is the true effect or that the publication is incorrect.", "",
        "## Manipulation checks", "",
        "We first subtract each participant's pre value from the post value, then compare those changes between groups using Welch tests. This is a difference in mean changes, not the paper's Bayesian repeated-measures model. The two checks form their own Holm family.", "",
        "| Change measure | n Stress / Control | Difference in changes | Pointwise 95% CI | df | Holm p |", "|---|---:|---:|---:|---:|---:|",
    ]
    for r in results["manipulation_checks"]:
        lines.append(f"| {r['label']} ({r['unit']}) | {r['n_stress_observed']} / {r['n_control_observed']} | {r['mean_difference']:.5f} | [{r['ci95_low']:.5f}, {r['ci95_high']:.5f}] | {r['df']:.3f} | {r['holm_p_two_manipulation_checks']:.6g} |")
    lines += ["", "## Missingness and inferential limits", "",
        "Post-error slowing has 36 missing values (16 Stress, 20 Control), leaving 119 observations. Error-related affect has six missing values (2 Stress, 4 Control). The other two task endpoints use all 155 observations. Cortisol has eight missing paired measurements (4 in each group), leaving 147. Missing endpoints are never treated as zero. Their mechanisms cannot be independently verified from the summary CSV. Complete-case contrasts may be affected by post-randomization selection; they are not intention-to-treat estimates for all randomized participants.", "",
        "These measurements do not test abstract reasoning, historical shifts in humanity, default-mode-network activity, hunger, chronic poverty, or AI feelings. A task effect in a selected undergraduate sample cannot identify those mechanisms. Null-compatible intervals are also not evidence of exact equivalence. No causal claim about cortisol itself follows from its association with task outcomes.", "",
        "## Reproduction boundary", "",
        "The paper's reported Bayesian differences were +55.40 ms for post-error slowing and −0.09 affect points for conflict-related affect; these are published estimates, not rerun results. [Results §3.2.1](https://doi.org/10.1016/j.psyneuen.2023.106942). Our raw arithmetic-mean contrasts and trimmed-mean contrasts target different quantities. We did not execute BEST, BANOVA, rstanarm, brms, cluster fitting, or mediation; Rscript was unavailable. Trial preprocessing cannot be checked without trial data.", "",
        "Static inspection of the downloaded R file also found that the cortisol plotting block creates s02 but references s2. That plotting block was not executed here, and an external workspace object could change its behavior. We preserve the original file and record this as a potential clean-session plotting obstacle, not an established cause of statistical error.", "",
        "## Data rights and reproducibility", "",
        "The OSF node is publicly readable, but its API returned node_license=null at audit time. Public access is not treated as a redistribution license. Participant summaries, identifiers, demographic fields, and the author R script remain local and excluded from the public repository. Published outputs contain aggregate results and original analysis code. See `stress-provenance.json` for source URLs, versions, sizes, and hashes.", "",
        "From this study directory, after fetching the two source files: `python stress_analysis.py`. Tests: `python -m unittest test_stress_analysis.py`. The JSON and this report are generated by the same computation, avoiding manual transcription of new estimates.", "",
    ]
    report_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data/raw/stressAffectAndECData.csv")
    args = parser.parse_args()
    receipts = [verify_file(args.data, SOURCES[0]), verify_file(args.data.parent / SOURCES[1]["filename"], SOURCES[1])]
    frame = read_source(args.data)
    results = analyze(frame)
    reports, figures = ROOT / "reports", ROOT / "figures"
    reports.mkdir(exist_ok=True, parents=True)
    figures.mkdir(exist_ok=True, parents=True)
    provenance = {
        "audit_date": "2026-12-28", "study_doi": "10.1016/j.psyneuen.2023.106942",
        "osf_node": "pfa7v", "node_metadata_url": "https://api.osf.io/v2/nodes/pfa7v/",
        "file_version": 1, "node_public": True, "node_license": None,
        "redistribution_decision": "do_not_commit_author_files; provide verified fetch URLs and aggregate derivatives",
        "files": receipts,
        "data_status": "downloaded_and_integrity_verified; participant-level summary data only",
        "reanalysis_status": results["analysis_status"],
    }
    (reports / "stress-results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    (reports / "stress-provenance.json").write_text(json.dumps(provenance, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    draw_figure(results, figures / "stress-effects.png")
    write_report(results, reports / "stress-reanalysis.md")
    print(json.dumps({"status": results["analysis_status"], "n": len(frame), "outcomes": len(OUTCOMES), "outputs": ["reports/stress-results.json", "reports/stress-provenance.json", "reports/stress-reanalysis.md", "figures/stress-effects.png"]}))


if __name__ == "__main__":
    main()
