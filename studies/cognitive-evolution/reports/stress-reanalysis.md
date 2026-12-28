# Acute-stress data audit and independent reanalysis

Audit date: 2026-12-28. Source: Shields et al. (2024), [DOI 10.1016/j.psyneuen.2023.106942](https://doi.org/10.1016/j.psyneuen.2023.106942); [author data and R syntax](https://osf.io/pfa7v/).

## What was verified

Both author files were downloaded and their byte sizes and SHA-256 values matched the OSF metadata. The CSV contains 155 participant summaries: Stress 76, Control 79. It does not contain trial-level responses. The analysis below is newly calculated from those summaries. It is not a rerun of the paper's Bayesian model.

The study used a randomized, laboratory Zoom-adapted stress manipulation and a modified Stroop task. Its four outcomes are interference, post-error slowing, conflict-related affect, and error-related affect. Affect ratings run from 1 (less pleasant) to 6 (more pleasant); negative affect differences therefore indicate lower pleasantness. Cortisol uses nmol/L; PANAS negative-affect averages use a 1–5 scale. [Methods, pp. 2–5](https://ascanlab.org/wp-content/uploads/2024/02/1-s2.0-S0306453023009204-main.pdf).

## Independent primary contrasts

Every contrast is Stress minus Control. We use endpoint-specific available cases, unequal-variance Welch tests, arithmetic means, and two-sided pointwise 95% confidence intervals. No outcome values were discarded as outliers and no missing values were imputed. Holm p values cover the four endpoints as one family. This analysis was designed after reading the paper and is exploratory.

| Outcome | n Stress / Control | Mean difference | Pointwise 95% CI | Welch df | p | Holm p | Hedges g |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stroop interference (ms) | 76 / 79 | 3.83554 | [-15.31665, 22.98773] | 152.908 | 0.692918 | 1 | 0.0632 |
| Post-error slowing (ms) | 60 / 59 | 100.27477 | [26.74472, 173.80481] | 92.142 | 0.00805943 | 0.0322377 | 0.4912 |
| Conflict-related affect difference (affect-scale points) | 76 / 79 | -0.07352 | [-0.18183, 0.03478] | 127.326 | 0.181566 | 0.544698 | -0.2165 |
| Error-related affect difference (affect-scale points) | 74 / 75 | 0.04054 | [-0.19436, 0.27544] | 145.653 | 0.733514 | 1 | 0.0556 |

Hedges g is a descriptive pooled-SD standardized contrast with the exact normal-theory small-sample correction. Its point estimate does not replace the unequal-variance interval for the raw-unit mean difference.

## Estimator sensitivity

For each endpoint we also apply Yuen's unequal-variance test after trimming 20% from each tail within each group. The integer trim count is floor(0.2 × observed n) per tail. These are trimmed-mean estimates, not the same estimand as arithmetic means. The same four endpoints form a separate exploratory sensitivity family; these results do not provide an additional independent confirmation. The source paper used robust Bayesian estimation, so neither calculation reproduces its posterior.

| Outcome | Effective n Stress / Control | Trimmed difference | Pointwise 95% CI | Yuen df | p | Holm p |
|---|---:|---:|---:|---:|---:|---:|
| Stroop interference | 46 / 49 | 5.07337 | [-14.56903, 24.71577] | 88.787 | 0.609067 | 1 |
| Post-error slowing | 36 / 37 | 58.30571 | [2.75373, 113.85769] | 67.992 | 0.0399549 | 0.119865 |
| Conflict-related affect difference | 46 / 49 | -0.08823 | [-0.15554, -0.02092] | 71.510 | 0.0109192 | 0.043677 |
| Error-related affect difference | 46 / 45 | -0.01977 | [-0.24911, 0.20957] | 88.410 | 0.864354 | 1 |

![Estimator sensitivity](../figures/stress-effects.png)

The post-error-slowing contrast passes the four-endpoint Holm threshold under the arithmetic-mean analysis, while the conflict-related-affect contrast passes it under the trimmed-mean analysis. The other version of each contrast does not pass its family's threshold. Therefore, the evidence is sensitive to the chosen estimand and distributional treatment. This is a methodological finding of this reanalysis, not proof that one analysis is the true effect or that the publication is incorrect.

## Manipulation checks

We first subtract each participant's pre value from the post value, then compare those changes between groups using Welch tests. This is a difference in mean changes, not the paper's Bayesian repeated-measures model. The two checks form their own Holm family.

| Change measure | n Stress / Control | Difference in changes | Pointwise 95% CI | df | Holm p |
|---|---:|---:|---:|---:|---:|
| PANAS negative affect change (PANAS points) | 76 / 79 | 0.77480 | [0.58930, 0.96030] | 103.043 | 9.29298e-13 |
| Salivary cortisol change (nmol/L) | 72 / 75 | 4.12788 | [2.43377, 5.82198] | 92.717 | 5.18754e-06 |

## Missingness and inferential limits

Post-error slowing has 36 missing values (16 Stress, 20 Control), leaving 119 observations. Error-related affect has six missing values (2 Stress, 4 Control). The other two task endpoints use all 155 observations. Cortisol has eight missing paired measurements (4 in each group), leaving 147. Missing endpoints are never treated as zero. Their mechanisms cannot be independently verified from the summary CSV. Complete-case contrasts may be affected by post-randomization selection; they are not intention-to-treat estimates for all randomized participants.

These measurements do not test abstract reasoning, historical shifts in humanity, default-mode-network activity, hunger, chronic poverty, or AI feelings. A task effect in a selected undergraduate sample cannot identify those mechanisms. Null-compatible intervals are also not evidence of exact equivalence. No causal claim about cortisol itself follows from its association with task outcomes.

## Reproduction boundary

The paper's reported Bayesian differences were +55.40 ms for post-error slowing and −0.09 affect points for conflict-related affect; these are published estimates, not rerun results. [Results §3.2.1](https://doi.org/10.1016/j.psyneuen.2023.106942). Our raw arithmetic-mean contrasts and trimmed-mean contrasts target different quantities. We did not execute BEST, BANOVA, rstanarm, brms, cluster fitting, or mediation; Rscript was unavailable. Trial preprocessing cannot be checked without trial data.

Static inspection of the downloaded R file also found that the cortisol plotting block creates s02 but references s2. That plotting block was not executed here, and an external workspace object could change its behavior. We preserve the original file and record this as a potential clean-session plotting obstacle, not an established cause of statistical error.

## Data rights and reproducibility

The OSF node is publicly readable, but its API returned node_license=null at audit time. Public access is not treated as a redistribution license. Participant summaries, identifiers, demographic fields, and the author R script remain local and excluded from the public repository. Published outputs contain aggregate results and original analysis code. See `stress-provenance.json` for source URLs, versions, sizes, and hashes.

From this study directory, after fetching the two source files: `python stress_analysis.py`. Tests: `python -m unittest test_stress_analysis.py`. The JSON and this report are generated by the same computation, avoiding manual transcription of new estimates.
