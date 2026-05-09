# Subset UMAP Dataset Statistics

Date: 2026-04-24
Dataset: `/home/charles/MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.h5ad`
Purpose: quantify the current single-cell atlas before deciding Global UMAP / Subset UMAP behavior.

## Dataset Shape

- File size: 0.991 GB
- Cells: 171,430
- Genes: 45,004
- Existing embeddings: `X_harmony`, `X_pca`, `X_umap`
- Existing UMAP shape: 171,430 x 2
- UMAP 1 range: -16.01 to 14.37
- UMAP 2 range: -15.71 to 16.89
- `obs` columns: 32

## Main Categorical Columns

The current app should use `cell_type` as the celltype source for this h5ad.

Low-cardinality columns useful for filtering or stratification:

- `organ`: 4 values
- `status`: 2 values
- `cell_type`: 12 values
- `Phase`: 3 values
- `dataset`: 10 values
- `group`: 4 values
- `histology`: 5 values
- `organ_status`: 8 values
- `seurat_cluster`: 37 values

## Celltype Distribution

| Celltype | Cells | Share |
| --- | ---: | ---: |
| Neuroendocrine cell | 43,759 | 25.53% |
| CD4 T cell | 32,625 | 19.03% |
| Macrophage | 22,247 | 12.98% |
| Luminal-like epithelial cell | 20,418 | 11.91% |
| Fibroblast | 14,615 | 8.53% |
| CD8 T cell | 11,659 | 6.80% |
| Endothelial cell | 9,452 | 5.51% |
| B cell | 6,689 | 3.90% |
| Plasma | 3,687 | 2.15% |
| Smooth muscle cell | 2,831 | 1.65% |
| Mast cell | 2,541 | 1.48% |
| Natural killer cell | 907 | 0.53% |

Important correction: the current dataset has 12 celltype labels, not 10.

## Organ And Status Distribution

| Organ | Cells | Share |
| --- | ---: | ---: |
| lung | 75,344 | 43.95% |
| pancreas | 46,739 | 27.26% |
| small_intestine | 32,869 | 19.17% |
| stomach | 16,478 | 9.61% |

| Status | Cells | Share |
| --- | ---: | ---: |
| Tumor | 97,229 | 56.72% |
| Normal | 74,201 | 43.28% |

## Celltype Combination Sizes

All non-empty celltype combinations: 4,095.

| Selected celltypes | Combinations | Min cells | Median cells | Max cells | <= 20k cells | > 100k cells |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 12 | 907 | 10,555 | 43,759 | 8 | 0 |
| 2 | 66 | 3,448 | 24,933 | 76,384 | 24 | 0 |
| 3 | 220 | 6,279 | 40,572 | 98,631 | 31 | 0 |
| 4 | 495 | 9,966 | 56,676 | 119,049 | 14 | 16 |
| 5 | 792 | 16,655 | 71,247 | 133,664 | 2 | 97 |
| 6 | 924 | 26,107 | 85,715 | 145,323 | 0 | 258 |
| 7 | 792 | 37,766 | 100,183 | 154,775 | 0 | 401 |
| 8 | 495 | 52,381 | 114,754 | 161,464 | 0 | 368 |
| 9 | 220 | 72,799 | 130,858 | 165,151 | 0 | 201 |
| 10 | 66 | 95,046 | 146,497 | 167,982 | 0 | 65 |
| 11 | 12 | 127,671 | 160,874 | 170,523 | 0 | 12 |
| 12 | 1 | 171,430 | 171,430 | 171,430 | 0 | 1 |

## Small Combinations Worth Precomputing First

Cheap single-celltype Subset UMAP candidates under 20k cells:

- Natural killer cell: 907
- Mast cell: 2,541
- Smooth muscle cell: 2,831
- Plasma: 3,687
- B cell: 6,689
- Endothelial cell: 9,452
- CD8 T cell: 11,659
- Fibroblast: 14,615

Cheap pair candidates under 20k cells: 24 combinations.

Smallest pairs:

- Mast cell + Natural killer cell: 3,448
- Smooth muscle cell + Natural killer cell: 3,738
- Plasma + Natural killer cell: 4,594
- Smooth muscle cell + Mast cell: 5,372
- Plasma + Mast cell: 6,228
- Plasma + Smooth muscle cell: 6,518
- B cell + Natural killer cell: 7,596
- B cell + Mast cell: 9,230
- B cell + Smooth muscle cell: 9,520
- Endothelial cell + Natural killer cell: 10,359

Cheap triple candidates under 20k cells: 31 combinations.

Smallest triples:

- Smooth muscle cell + Mast cell + Natural killer cell: 6,279
- Plasma + Mast cell + Natural killer cell: 7,135
- Plasma + Smooth muscle cell + Natural killer cell: 7,425
- Plasma + Smooth muscle cell + Mast cell: 9,059
- B cell + Mast cell + Natural killer cell: 10,137
- B cell + Smooth muscle cell + Natural killer cell: 10,427
- B cell + Plasma + Natural killer cell: 11,283
- B cell + Smooth muscle cell + Mast cell: 12,061
- Endothelial cell + Mast cell + Natural killer cell: 12,900
- B cell + Plasma + Mast cell: 12,917

## Implications For Global / Subset UMAP

- Global UMAP should remain the default because it answers atlas location and avoids expensive recomputation.
- Subset UMAP is most valuable for small-to-medium selections where global coordinates make cells look artificially scattered.
- A practical first cache policy is to precompute all single celltypes plus pair/triple combinations under 20k cells. That is 63 total layouts: 8 singles, 24 pairs, and 31 triples.
- Any combination above roughly 50k cells should be generated on demand, with a downsampled preview first if runtime becomes slow.
- Combinations above 100k cells should usually stay Global UMAP by default; a Subset UMAP button can still exist, but the UI should warn that generation may take longer.
- Cache keys should normalize selected labels by sorting them and joining with a stable separator, for example `cell_type=B cell|CD8 T cell|Natural killer cell`.
