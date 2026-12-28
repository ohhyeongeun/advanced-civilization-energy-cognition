# Source data and permitted reuse

## What is included

`processed/brain_metabolism_table1.csv` is a deterministic numeric extraction of
Table 1 in Suzana Herculano-Houzel (2011), *Scaling of Brain Metabolism with a Fixed
Energy Budget per Neuron*, PLOS ONE 6(3):e17514.
Source: https://doi.org/10.1371/journal.pone.0017514 . The article states a
Creative Commons Attribution license. The downloaded XML does not state the
version, so this repository does not invent one. Preserve attribution on reuse.
The repository's Apache-2.0 license covers our code and writing, not ownership of
third-party articles or datasets.

There are 16 structure-by-species rows: six whole brains, five cerebral cortices,
and five cerebella. These are **six species, not 16 independent species or 16
individual experimental subjects**. `monkey` preserves the table's label; the
article identifies it as a macaque. Cortex masses include both hemispheres and
the hippocampal formation and exclude subcortical white matter in primates.
Squirrel cortex/cerebellum rows were not supplied; they are not imputed.

| Column | Definition | Unit |
|---|---|---|
| structure | Source anatomical structure | category |
| species | Source common species label | category |
| mass_g | Published structure mass | g |
| glucose_umol_g_min | Published mass-specific glucose use | µmol/(g·min) |
| total_glucose_umol_min | Published total glucose use, constructed from mass and mass-specific rate | µmol/min |
| neurons | Published neuron count for that structure | count |
| published_glucose_umol_neuron_min | Published average tissue glucose use divided by neuron count | µmol/(neuron·min) |
| source_doi, source_table | Provenance identifiers | identifiers |

The measurements combine previously published metabolic rates and anatomical
estimates for awake adult animals. They are not simultaneous measurements in the
same individuals, individual neuron power measurements, or intelligence scores.
Source values retain displayed rounding. Ratios recomputed from rounded columns
may differ slightly from the published per-neuron column. Tables 3 and 4 of the
article contain predictions and are deliberately excluded from empirical rows.

## What is downloaded locally

Run `python fetch_data.py`. `sources.json` specifies source URLs, file versions,
byte counts, SHA-256 integrity checks and license status. Files go to `raw/`, which
is excluded from Git. Existing files must pass the same checks. An upstream
change requires inspection and an explicit manifest revision; HTML error pages
cannot silently become data.

The Shields et al. (2024) source is https://osf.io/pfa7v/ (article DOI
https://doi.org/10.1016/j.psyneuen.2023.106942). It supplies a CSV with 155
participant-level summaries and the original R script. These are not the raw
trial event stream. The OSF node did not declare a reuse license when checked.
We retrieved and analysed the public files, but do not relicense or redistribute
participant rows or the original R code. Public outputs contain aggregate
statistics only. The original R script is downloaded for inspection and **never
executed by the download tool**.

Missing observations and analysis-specific sample sizes are documented in
`../reports/stress-reanalysis.md`. No participant identifiers or chat transcript
are included in the published analysis outputs.

## Existence is not access or replication

The audit also identifies literature whose data exist but were not acquired:
the Szecsi et al. meta-analysis OSF archive is approximately 3.29 GB and was not
downloaded; the Willett speech-BCI dataset has a large, versioned Dryad release.
Neither is counted among the two executed analyses. Raw activations and the
specific closed-model variants in the 2026 AI emotion papers were not obtained.
