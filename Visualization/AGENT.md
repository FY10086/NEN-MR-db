Follow these rules while developing:

- First principles
- Occam's razor

Goal:

Use the cellxgene project and `docs/scMR_streaming_MVP_technical_design_v3.md` as references. Provide a low-memory, near-immediate visualization of about 200,000 cells, linked to MR evidence. The public pages are in English.

Environment:

The default Python environment is `conda activate NEN`.

Required practice:

- Build an MVP first, then extend it. Keep modules separable. Do not design the full system before the first working slice.
- Each iteration introduces one main change.

Checks:

- After a feature change, update `README.md` and `TEST.md`.
- After a milestone, update the current progress section in the README.
- Before committing, run a CLI `--help` check and a workflow dry run.

Commit rules:

- State why the change was made, not only what changed.
- A commit message covers:
  1. Why: the problem or goal.
  2. What changed: modules, pages, interfaces, scripts, or tests.
  3. Scope and impact: which entry points or user paths are affected.
  4. Validation: what was checked, and which tests were not run.
- Do not use a vague one-line message such as "update", "fix bug", or "adjust style".
- One commit has one subject.
- Do not revert or overwrite changes that were not explicitly authorized. Confirm unexpected states first.

The core object is not a general single-cell atlas. It is a single-cell evidence view for genes supported by MR. A user should be able to:

- search for a gene
- read its MR evidence summary
- see its expression on a single-cell UMAP
- see expression and difference evidence by cell type, state, and comparison

The home page includes:

- a project introduction
- a tumor dataset selector. Read MR result files, skip names that start with `filter`, label files containing `C3` as FinnGen cancer types, and label the remaining files as GWAS Catalog cancer types. For the latter, take the text after `eQTL_` and before `_cancer`, and replace `Mix_cancer` with `Pan-cancer`.
- an MR method filter: all methods, or any of the five methods present in the `method` column
- a significance choice: p-value threshold, FDR threshold, or none

Apply the significance filter first, using the `pval` or `fdr` column. Then filter by `method`. Show the resulting table and eQTL figures, including a forest plot, with downloads.

Each gene in the table links to its single-cell distribution. Choose the cancer type by organ. `ALL` shows the full object. If no single-cell object exists for that cancer type, show that the data are not yet available.

The single-cell view has a feature plot and a density plot on one canvas. The default layout is two columns, with at most four plots. Controls below the canvas select observation fields (`organ`, `condition_group`, `celltype`) and export the figure as PDF or PNG.
