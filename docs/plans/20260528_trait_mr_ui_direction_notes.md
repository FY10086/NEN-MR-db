# Bidirectional MR UI direction notes

Date: 2026-05-28
Context: NEN-MRdb `/trait-mr` module on sw2:18080. This note archives the current critique and proposed direction before code changes.

## Overall direction

Do not treat Bidirectional MR as only an eQTL module without the Gene page. Keep the useful eQTL shell — left query rail, selected-state sync, result summary, table, downloads, figure cards — but re-center the workflow around endpoint-pair MR evidence:

1. disease endpoint / dataset family
2. instrument threshold: 1e-6 vs 1e-8
3. direction: NEN -> trait vs trait -> NEN
4. MR estimate and OR/CI
5. sensitivity diagnostics

## Current major issues

- Search-page dataset cards are visually weaker than eQTL cards and are currently text-only.
- Several FinnGen cards show raw IDs such as `C3_LUNG_NEUROENDO_EXALLC`; these are truncated and do not communicate the data story.
- Cards use too many columns for long biomedical labels; this causes clipping.
- The card hierarchy is flat: source, endpoint, raw ID, IV thresholds, row counts, and signal counts are not separated.
- Results summary shows UI state (Rows / Methods / Threshold / Reading Window) instead of analytical findings.
- Default `significance=None` can render very large tables; default should be FDR-significant or top-ranked fallback.
- Result table exposes too many raw columns by default.
- Figures should be task-ordered: Forest / Sensitivity heatmap / Volcano, not necessarily volcano first.

## Card-specific redesign direction

### Fix truncation first

- Use a wider card grid: `repeat(auto-fit, minmax(320px, 1fr))` or fixed 3-column desktop layout.
- Increase card height; let content wrap naturally.
- Do not display raw dataset IDs as primary text.
- Put raw IDs in a small muted mono line, with max two-line clamp and full text in title/tooltip.
- Avoid single-line `white-space: nowrap` for endpoint IDs.

### Make cards more like eQTL cards

Each card should have:

- top-left source chip: `GWAS Catalog -> FinnGen` or `FinnGen -> UKB`
- title: clean endpoint name, e.g. `Lung neuroendocrine cancer`
- subtitle: project or cohort, e.g. `FinnGen R12 + UKB Neale`
- threshold chips: `1e-6`, `1e-8`
- compact metrics: rows, FDR hits, min FDR, direction split
- bottom action row: `Select` / `Selected`, matching eQTL selected-card treatment

### Suggested card copy

For FinnGen NEN endpoint cards:

- Title: `Lung neuroendocrine cancer`
- Chip: `FinnGen -> UKB`
- Subtitle: `C3_LUNG_NEUROENDO_EXALLC`
- Metrics: `17k rows`, `0 FDR hits`, `NEN->trait 2.8k`, `trait->NEN 14.2k`

For GWAS Catalog cards:

- Title: `Lung cancer`
- Chip: `GWAS Catalog -> FinnGen`
- Subtitle: `GCST004746`
- Metrics: `22k rows`, `6 FDR hits`, `NEN->trait 12.8k`, `trait->NEN 10.3k`

## Recommended priorities

P0. Default query should not return all rows; use `fdr < 0.05` by default or a top-ranked fallback.
P1. Redesign dataset cards for readable endpoint labels and selected-state parity with eQTL.
P2. Add dataset/card-level metrics from the CSV catalog: rows, FDR hits, min FDR, direction split.
P3. Results summary should become analytical: significant records, top signal, direction split, nsnp range, sensitivity alerts.
P4. Simplify the table to decision columns first: Direction, Feature, Method, OR (95% CI), Beta, P, FDR, nsnp, sensitivity flag.
P5. Reorder figure panels: Forest first, Sensitivity heatmap second, Volcano third.

## Design thesis

Trait MR cards should look like compact evidence tiles, not filename buttons. The visual priority should be: endpoint name -> source pair -> threshold/significance evidence -> action.
