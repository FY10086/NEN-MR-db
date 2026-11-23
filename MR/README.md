# MR

Mendelian randomization analysis code for NENIA.

These scripts produce the result tables read directly by the platform:

- `eQTL_mr.R`: one-way MR from eQTL exposures to outcomes. Writes `MR_analysis/results/eQTL_*.csv`.
- `gwascatalog_vs_finngen_mr_batch.R`: bidirectional MR between a GWAS Catalog study and FinnGen. Writes files under `MR_analysis/results/双病/`.
- `finngen_vs_ukb_mr_batch.R`: bidirectional MR between FinnGen and UK Biobank. Writes files under `MR_analysis/results/finngen_ukb/`.

Set the input and output locations with environment variables or command-line arguments. Do not put private paths or credentials in these scripts.
