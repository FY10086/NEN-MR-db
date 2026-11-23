# scMR Viewer MVP (streaming version) Technical Design Document

## 1. Purpose of this document

This document defines the technical design of the **scMR Viewer MVP (streaming version)**. Under an **A storage server + B service server** architecture, it provides low-memory, near-immediate visualization and MR-evidence linkage for single-cell data of about **200,000 cells**. The viewer is a component of the NENIA project.

This document focuses on an implementable design. It does not discuss later multi-tenancy, a complex permission system, or turning the site into an online analysis platform.

---

## 2. Background and design principles

### 2.1 Background

The core object of the current project is the **single-cell evidence view of MR hit genes**. The goal is to let a user:

- search for a gene
- view an MR evidence summary
- view the expression distribution on a single-cell UMAP
- view expression and differential evidence across cell type, state, and comparison

Existing reviews and benchmarks show that, as cell counts grow, web single-cell visualization quickly increases data-preparation time and memory cost. Designs that support **on-demand loading** are better suited to sharing large-scale data.citeturn841725view0turn931323view6

### 2.2 Design principles

The system follows these principles:

1. **Heavy offline, light online**: heavy computation, format conversion, multi-resolution indexing, and rendering of common layers are all finished offline.
2. **On-demand reads**: an online request reads only the data required for the current gene, the current viewport, and the current filters.
3. **A storage / B service split**: A stores original objects and large files. B stores hot data, indexes, caches, and the website service.
4. **Low memory first**: B runs stably within 4 GB of memory and does not depend on keeping the full object resident in memory.
5. **Gene-centric**: frontend interaction is organized around genes and evidence. The interface stays a gene-and-evidence viewer.
6. **Incremental upgrade**: V1 is usable on its own. V2 can add more layers, more datasets, and a stronger cache strategy.

---

## 3. System scope

### 3.1 In scope

- A single data domain or a small number of datasets (1–5 recommended)
- On the order of 200,000 cells
- Tiled display of the UMAP plane
- On-demand rendering of gene expression
- Metadata filters (for example sample / tissue / status / cell type)
- A gene detail page linked to MR results
- Offline A→B synchronization and incremental updates

### 3.2 Out of scope (not in the MVP)

- Online differential analysis
- Online marker recomputation
- Lasso selection and complex brush analytics
- Multi-user editing workflows
- Fine-grained permission systems
- Real-time bidirectional writes back to A
- A standalone trait–trait MR module

---

## 4. Overall architecture

```mermaid
flowchart LR
    subgraph A[Server A: storage / offline compute]
        A1[Original h5ad]
        A2[MR result tables]
        A3[Offline preprocessing scripts]
        A4[TileDB-SOMA]
        A5[Multi-resolution UMAP bins / Zarr]
        A6[Pre-generated static images]
    end

    subgraph Sync[Sync layer]
        S1[rsync over SSH]
        S2[manifest / checksum]
    end

    subgraph B[Server B: service / cache]
        B1[FastAPI]
        B2[Nginx]
        B3[SQLite or DuckDB]
        B4[Tile cache / PNG tiles]
        B5[Parquet / JSON indexes]
        B6[Leaflet frontend]
    end

    A1 --> A3
    A2 --> A3
    A3 --> A4
    A3 --> A5
    A3 --> A6
    A4 --> S1
    A5 --> S1
    A6 --> S1
    A2 --> S1
    S1 --> B3
    S1 --> B4
    S1 --> B5
    B1 --> B3
    B1 --> B4
    B1 --> B5
    B2 --> B6
    B6 --> B1
```

### 4.1 Architecture notes

- **A**: stores the original `.h5ad`, performs offline format conversion, builds SOMA data, builds multi-resolution UMAP bins, and pre-renders common layers.
- **B**: serves the API, serves static files, handles cache hits, and performs lightweight dynamic rendering.
- **Sync layer**: one-way synchronization over SSH. B does not use live cross-machine reads as the primary path.

---

## 5. Technology choices

### 5.1 Data objects and storage

#### Original objects
- Format: `h5ad`
- Role: freeze the analysis output, support audit and traceback, and serve as the upstream input for another preprocessing run

The official AnnData documentation states that its on-disk format supports HDF5 and zarr containers.citeturn931323view6

#### Primary service data layer
- Format: **TileDB-SOMA**
- Contents: `X`, `obs`, `var`, `obsm['X_umap']`
- Rationale: TileDB-SOMA provides larger-than-core data access and supports single-cell biology use cases.citeturn931323view0turn931323view1

#### Multi-resolution index layer
- Format: `zarr` or `parquet`
- Contents: UMAP bins at each zoom level, tile mapping, and cell/bin membership

#### Metadata and application tables
- Format: `SQLite` or `DuckDB`
- Contents: MR summaries, gene metadata, dataset metadata, precomputed gene summaries, and filter indexes

### 5.2 Online rendering

- Engine: **Datashader**
- Role: on the server, rasterize or aggregate the data inside the current viewport into an image tile

The Datashader documentation positions it as a tool that rasterizes or aggregates large datasets onto a regular grid and then displays them as images.citeturn931323view2

### 5.3 Frontend view

- Map framework: **Leaflet**
- Coordinate system: `L.CRS.Simple`

Leaflet provides `CRS.Simple` for non-geographic two-dimensional planes, so the UMAP plane can be used directly as the map coordinate system.citeturn931323view4

### 5.4 Web service

- API: FastAPI
- Static files: Nginx
- Frontend: HTML + JS, or a lightweight frontend framework (it can later be replaced by Vue/React)

---

## 6. Server responsibilities

## 6.1 Responsibilities of server A (storage / preprocessing)

### Responsible for
- Original `.h5ad` files
- Preprocessing scripts and the environment
- SOMA build products
- Multi-resolution bins
- Pre-rendered tiles for common genes and layers
- Static MR figures (forest / scatter / leave-one-out, and similar figures)
- Data-version manifests

### Not responsible for
- The public web service
- High-frequency online queries
- Frontend session state

### Design requirements
- A is reachable from B over SSH
- A does not need extra NFS or HTTP ports opened
- A supports scheduled batch processing and incremental export

## 6.2 Responsibilities of server B (online service)

### Responsible for
- The API service
- Distribution of static tiles
- Dynamic gene-overlay rendering
- Data queries for the list page and the gene page
- Cache hits and expiration

### Not responsible for
- Long-running heavy computation
- Rebuilding the full object
- Primary storage of the original data

### Design requirements
- Stable operation in 4 GB of RAM
- Nginx and the API stay resident
- The cache directory can be cleared and rebuilt

---

## 7. Data model

## 7.1 Directory layout

```text
project/
  data_raw/
    dataset_A.h5ad
    dataset_B.h5ad
  soma/
    dataset_A/
    dataset_B/
  multires/
    dataset_A/
      level_0.zarr
      level_1.zarr
      ...
      level_7.zarr
      tiles_index.parquet
    dataset_B/
  static_assets/
    mr_plots/
      GENE1/
        forest.png
        scatter.png
        loo.png
    sc_snapshots/
      GENE1/
        dotplot.png
        violin.png
        umap_snapshot.png
  exports/
    gene_meta.parquet
    dataset_meta.parquet
    mr_gene_result.parquet
    sc_gene_summary.parquet
    evidence_matrix.parquet
    manifest.json
  service_bundle/
    api_ready/
      metadata.db
      multires/
      static/
      cache_seed/
```

## 7.2 Key tables

### `gene_meta`
- `gene_symbol`
- `ensembl_id`
- `full_name`
- `biotype`
- `druggable_flag`

### `dataset_meta`
- `dataset_id`
- `source`
- `platform`
- `sample_n`
- `cell_n`
- `tissue`
- `disease_group`

### `mr_gene_result`
- `gene_symbol`
- `outcome`
- `qtl_source`
- `beta_or_or`
- `se`
- `p_ivw`
- `p_wm`
- `p_egger`
- `nsnp`
- `direction`
- `coloc_pp4`
- `mr_score`
- `mr_label`

### `sc_gene_summary`
- `gene_symbol`
- `dataset_id`
- `cell_type`
- `cell_state`
- `avg_expr`
- `pct_expr`
- `logfc`
- `padj`
- `comparison`
- `replication_flag`
- `sc_score`

### `evidence_matrix`
- `gene_symbol`
- `dataset_id`
- `outcome`
- `top_cell_type`
- `top_comparison`
- `mr_score`
- `sc_score`
- `total_score`
- `summary_text`

---

## 8. Multi-resolution UMAP design

## 8.1 Goal

Reduce, on every request:

- the data scan range
- the point-cloud rasterization cost
- the payload sent to the frontend

## 8.2 Levels

Eight levels are recommended: `L0`–`L7`

- `L0`: overview
- `L1-L2`: coarse
- `L3-L4`: medium
- `L5-L6`: fine
- `L7`: near-local view

## 8.3 Contents stored at each level

Each level stores at least:

- tile bounding box
- bin id
- cell count inside the bin
- cluster / cell-type composition inside the bin
- the cell-index range for the bin, or a reference to a compressed cell-id list
- the default base-map tile for the current level

## 8.4 Design requirements

- Distant views are bin-based
- Close views can switch to finer bins
- The MVP does not need to restore per-cell hover

---

## 9. Online request flow

## 9.1 Default base map

### Request
When the frontend enters the page, it requests:

- the default layer (cluster / cell type / sample)
- the current zoom / tile coordinates

### Handling
- Nginx returns the static PNG tile directly
- the request does not go through SOMA

### Goal
- a fast first screen
- less pressure on the API

## 9.2 Dynamic gene-expression layer

### Input parameters
- `dataset_id`
- `gene`
- `z`
- `x`
- `y`
- `filters`
- `color_map`
- `quantile_clip`

### Server-side flow

```mermaid
sequenceDiagram
    participant UI as Leaflet UI
    participant API as FastAPI
    participant IDX as Tile/Level Index
    participant SOMA as TileDB-SOMA
    participant DS as Datashader
    participant CACHE as Tile Cache

    UI->>API: /tiles/gene/{gene}?z=&x=&y=&filters=
    API->>CACHE: look up cache key
    alt cache hit
        CACHE-->>API: PNG + legend
        API-->>UI: return result
    else cache miss
        API->>IDX: resolve tile bbox / cell subset
        API->>SOMA: read the gene column slice (current dataset)
        API->>DS: aggregate and render by bbox and filter
        DS-->>API: PNG / stats
        API->>CACHE: write cache
        API-->>UI: return PNG + legend JSON
    end
```

### Key points
- Read only the single column for the current gene
- Render only the subset relevant to the current view
- Cache the result on local disk on B

## 9.3 Legend and color scale

Each gene render also returns:

- `min`
- `max`
- `q01`
- `q99`
- `clip_low`
- `clip_high`
- `palette`

The frontend renders the color bar and its caption from the legend JSON.

---

## 10. API design

## 10.1 Metadata endpoints

### `GET /api/health`
Returns service status.

### `GET /api/datasets`
Returns the dataset list.

### `GET /api/genes/search?q=...`
Returns gene-search candidates.

### `GET /api/gene/{gene}/summary`
Returns the MR plus single-cell summary for a gene.

Example response:

```json
{
  "gene": "GENE1",
  "summary_text": "MR supports GENE1...",
  "mr": {
    "outcome": "traitA",
    "p_ivw": 1.2e-6,
    "direction": "risk_increasing",
    "nsnp": 12
  },
  "single_cell": {
    "top_cell_type": "CAF",
    "top_comparison": "Primary_vs_Metastasis",
    "dataset_count": 3
  }
}
```

### `GET /api/gene/{gene}/evidence`
Returns the evidence matrix.

### `GET /api/gene/{gene}/plots`
Returns static figure paths:

- forest
- scatter
- loo
- dotplot
- violin
- umap snapshot

## 10.2 Tile endpoints

### `GET /tiles/static/{layer}/{dataset_id}/{z}/{x}/{y}.png`
Returns a static layer tile.

### `GET /tiles/gene/{dataset_id}/{gene}/{z}/{x}/{y}.png`
Generates a gene-expression tile on demand.

Parameters:

- `filters`
- `palette`
- `clip`

### `GET /tiles/gene/{dataset_id}/{gene}/legend.json`
Returns the legend for that gene under the current filter.

## 10.3 Filter endpoint

### `POST /api/filter/resolve`
Input:

- dataset_id
- tissue
- sample
- status
- celltype

Output:

- filter id
- subset size
- cache key fragment

This avoids repeating complex filter logic across every endpoint.

## 10.4 Home-page MR dataset and filter endpoints

### Data source

- The data directory is fixed at: `/data/NEN-MR/MR_analysis/results`
- The home-page dataset list includes only result files whose **filename prefix is not `filter`**
- The current MVP treats one MR result file as one selectable dataset

### Home-page dataset display-name rules

- If the filename contains `C3`, the display name is uniformly `finngen-cancertype`
- Other files are displayed as `GWAScatalog-{cancer_label}`
- `cancer_label` extraction rule:
  - take the part of the filename after `eQTL_` and before the ending `_cancer`
  - if that part matches `Mix_cancer`, replace the display name with `Pan-cancer`
- If several files produce the same display name, the UI subtitle keeps the original filename so the entries stay distinct

### Method filter rules

- The home-page method filter always offers 7 options:
  - `ALL`
  - `Inverse variance weighted`
  - `MR Egger`
  - `Weighted median`
  - `Simple mode`
  - `Weighted mode`
  - `Wald ratio`
- The option list is the distinct values of the `method` column in `/data/NEN-MR/MR_analysis/results/eQTL_GCST004746_Lung_cancer.csv`
- `ALL` is mutually exclusive. Once `ALL` is selected, the other 6 methods no longer apply on their own

### Significance filter rules

- The significance filter is single-select:
  - `p < threshold`
  - `fdr < threshold`
  - `None`
- The allowed range for `threshold` is `0 < threshold <= 1`
- Home-page filtering order is fixed:
  1. filter by the significance condition first
  2. then filter by `method`
- If significance is `None`, use the contents of the original non-`filter` file directly as `result1`
- If the method is `ALL`, output the significance-filtered `result1` directly

### `GET /api/mr/datasets`

Returns the home-page dataset list and the display-name mapping.

Example response:

```json
[
  {
    "dataset_id": "eQTL_GCST004746_Lung_cancer.csv",
    "display_name": "GWAScatalog-GCST004746_Lung",
    "source_family": "GWAScatalog",
    "raw_filename": "eQTL_GCST004746_Lung_cancer.csv"
  }
]
```

### `POST /api/mr/query`

Input:

- `dataset_id`
- `significance_mode`: `pval` / `fdr` / `none`
- `significance_threshold`
- `methods`

Output:

- `query_summary`
- `row_count`
- `rows`

Example response:

```json
{
  "query_summary": {
    "dataset_id": "eQTL_GCST004746_Lung_cancer.csv",
    "significance_mode": "fdr",
    "significance_threshold": 0.05,
    "methods": ["Inverse variance weighted", "Weighted median"]
  },
  "row_count": 128,
  "rows": [
    {
      "gene": "RET",
      "method": "Inverse variance weighted",
      "beta": 0.31,
      "se": 0.08,
      "pval": 0.0004,
      "fdr": 0.0031,
      "outcome": "Lung cancer",
      "detail_href": "/gene/RET?dataset_id=eQTL_GCST004746_Lung_cancer.csv"
    }
  ]
}
```

## 10.5 Result-table and gene-route contract

### Minimum result-table columns

The MVP result table shows at least:

- `gene`
- `method`
- `beta`
- `se`
- `pval`
- `fdr`
- `nsnp`
- `outcome`
- forest plots for all genes under the current filter, and Mendelian randomization validation figures (for example, multi-method checks of MR robustness metrics)
- download entry points (figure download and Excel download)

### Gene link rules

- The `gene` column in the table must be clickable
- A click navigates to the `GET /gene/{gene}` page
- The page must keep the current query context:
  - `dataset_id`
  - `significance_mode`
  - `significance_threshold`
  - `methods`

### Default single-cell organ mapping rules

- Infer the default `organ` from the MR filename:
  - `*Lung_cancer*` → `lung`
  - `*PANCREAS*` or `*Pancreas*` → `pancreas`
  - `*STOMACH*` or `*Stomach*` → `stomach`
  - `*SMALL_INTESTINE*` or `*Small_intestine*` → `small_intestine`
- `*Mix_cancer*` or the frontend display name `(Mixed) Pan-cancer` → `ALL`
- The following filenames currently have no automatic organ mapping:
  - `*RECTUM*`
  - `*COLORECTAL*`
- If the value cannot be mapped to an existing `organ` value in `/data/NEN-MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad`, the single-cell area first shows:
  - `Single-cell data for this cancer type is not available yet.`
- For `(Mixed) Pan-cancer`, `ALL` is the formal default organ scope
- Other unmapped cases still keep a manual switch to `organ = ALL`, but they **do not automatically fall back to ALL**, so a cross-organ figure is not mistaken for cancer-type-specific evidence

## 10.6 Single-cell view data contract

### Single-cell data source

- Fixed object: `/data/NEN-MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad`
- The current MVP depends only on these `obs` fields:
  - `organ`
  - `condition_group`
  - `celltype_manual`
- The page shows them to the user as:
  - `organ`
  - `condition_group`
  - `celltype`
- In the MVP, `celltype` is temporarily mapped to `celltype_manual`. After the object column name is restored, switch back to the formal `celltype`

### `GET /api/sc/metadata`

Returns the default filter information required by the single-cell page.

```json
{
  "organ_options": ["ALL", "lung", "pancreas", "small_intestine", "stomach"],
  "obs_fields": ["organ", "condition_group", "celltype"],
  "celltype_source_column": "celltype_manual"
}
```

### `GET /api/sc/gene/{gene}/view`

Input:

- `gene`
- `organ`
- `condition_group`
- `celltype`
- `panel_mode`

Output:

- `feature_plot_url`
- `density_plot_url`
- `overlay_options`
- `download_urls`

## 10.7 Download contract

- The MR results page can download the currently filtered table as:
  - `CSV`
  - `TSV`
- The single-cell page can download the current canvas as:
  - `PNG`
  - `PDF`
- Download filenames must carry the minimum traceable context:
  - `dataset_id`
  - `gene`
  - `organ`
  - a timestamp

## 10.8 Empty states and error states

- MR query with no results:
  - `No MR hits match the current filters.`
- The gene exists in the MR table but not in the single-cell object:
  - `This gene is not available in the current single-cell atlas release.`
- The default cancer-type organ has no matching single-cell data:
  - `Single-cell data for this cancer type is not available yet.`
- Download failure:
  - `Export failed. Please retry with the current filters.`

---

## 11. Cache design

## 11.1 Cache goals

Reduce:

- repeated gene slices
- repeated Datashader aggregation
- repeated legend statistics

## 11.2 Cache location

Local disk on B:

```text
/srv/scmr/cache/
  tiles/
  legends/
  query/
```

## 11.3 Cache keys

### Tile cache key

```text
{dataset_id}:{gene}:{filter_hash}:{z}:{x}:{y}:{palette}:{clip}
```

### Legend cache key

```text
{dataset_id}:{gene}:{filter_hash}:{palette}:{clip}
```

## 11.4 Invalidation

- Invalidate the whole cache when the data version changes
- Evict with LRU plus a maximum disk capacity threshold
- Popular markers can be warmed into the cache

## 11.5 Warm-up

Before the system goes live, warm:

- popular genes
- genes featured on the home page
- gene overlays under the default filters

---

## 12. A→B synchronization design

## 12.1 Principles

- Synchronization uses `rsync over SSH`
- B does not use sshfs as the primary online query path
- Every file the service depends on is readable on local disk on B

## 12.2 What is synchronized

- `metadata.db`
- `parquet/json` indexes
- `static tiles`
- `mr plots`
- `sc snapshots`
- `manifest.json`
- Optional: a partial SOMA copy or an API-ready subset

## 12.3 Example sync script

```bash
#!/usr/bin/env bash
set -euo pipefail

SRC="<account>@<server-a>:/data/scmr/service_bundle/api_ready/"
DST="/srv/scmr/current/"

rsync -avz --delete "$SRC" "$DST"
```

## 12.4 Example manifest

```json
{
  "release_id": "2026-03-22-r1",
  "datasets": ["dataset_A"],
  "gene_count": 320,
  "generated_at": "2026-03-22T12:00:00Z",
  "checksums": {
    "metadata.db": "sha256:...",
    "mr_gene_result.parquet": "sha256:..."
  }
}
```

## 12.5 Release procedure

1. Finish offline preprocessing on A
2. Generate `service_bundle`
3. Generate `manifest + checksums`
4. `rsync` to B
5. Run a health check on B
6. Switch the current version with a symlink
7. Clear the old cache, or isolate caches by version

---

## 13. Frontend pages and interaction

## 13.1 Home page

- All page copy is in English
- The upper half of the home page keeps only 3 primary filter groups, so the MVP stays a viewer and does not become an analysis platform:
  - MR dataset selector
  - MR method multi-select
  - significance single-select plus threshold
- After the home-page query button is clicked, generate the MR result table first, then allow navigation to the gene page
- Featured genes / Top evidence can remain as a later enhancement and are not required for the first MVP release

### Home-page interaction order

1. The user selects a dataset
2. The user selects a significance mode and a threshold
3. The user selects a method (`ALL` or one of the 6 specific methods)
4. The system returns the MR result table
5. The user clicks a gene to enter the gene page

### Home-page result table

- The result table is sorted by default:
  1. `fdr` ascending
  2. `pval` ascending
- Limit each page to 50 rows so the first screen stays light
- The gene column is shown as a blue hyperlink
- Keep a button at the top right of the table to download the current result
- Show the current query summary above the table:
  - dataset name
  - significance mode
  - threshold
  - selected methods
  - matched rows

## 13.2 Gene detail page

Two regions:

### Upper region: static evidence
- MR summary cards
- forest / scatter / loo figures
- dotplot / violin / UMAP snapshot
- evidence table

### Lower region: dynamic UMAP view
- Leaflet plane
- layer switch (feature / density / organ / condition_group / celltype)
- filter controls
- legend

### First-screen layout of the gene page

- The first screen shows the MR evidence summary for that gene, then the single-cell section
- The single-cell area is one large canvas container, with a two-column layout by default
- The default first row has two figures:
  - left: feature plot
  - right: density plot
- If the user also selects an `organ`, `condition_group`, or `celltype` overlay, expand to at most 4 figures (`2 x 2`)
- Combinations beyond 4 figures are not supported in the MVP. The user must be told to reduce the overlay selection first

### Single-cell filter controls

- The control area sits below the canvas
- The first group is `obs` information:
  - `organ`
  - `condition_group`
  - `celltype`
- The second group is export:
  - `Save as PNG`
  - `Save as PDF`
- The `celltype` control is bound underneath to `celltype_manual`

### Default behavior

- If the MR dataset can be mapped to a single-cell organ, `organ` defaults to that organ
- If the MR dataset is `(Mixed) Pan-cancer`, `organ` defaults to `ALL`
- If it cannot be mapped, show the missing-data message and do not automatically render a cross-organ figure
- `ALL` shows the full object only when the user selects it explicitly
- When the gene changes, keep the current `organ / condition_group / celltype` selection so the user does not have to click them again

## 13.3 Dynamic view interaction

Supported:

- zoom
- pan
- layer switch
- gene search
- metadata filter
- export the current canvas
- update the legend with the current panel

Not supported in the MVP:

- single-point hover
- lasso selection of groups
- online differential expression
- free arrangement of arbitrary panels
- loading a complete h5ad directly in the browser

## 13.4 Visual and copy constraints

- The display language is fixed as English
- The MR page prefers tables plus simple cards, and it does not stack complex statistical explanations
- The single-cell page keeps the first screen readable and does not show too many controls at once
- If a panel has no data yet, keep the panel frame and show an English empty state, and do not collapse the layout

## 13.5 MVP non-goals

- Do not reproduce every cellxgene interaction in the MVP
- Do not provide per-cell tooltips, point-selection analysis, or online differential analysis in the MVP
- Do not support side-by-side multi-cancer comparison views in the MVP
- Do not add user upload or free querying of arbitrary AnnData objects in the MVP

---

## 14. Resource budget

## 14.1 Memory budget for server B (4 GB)

Suggested split:

- OS + Nginx + FastAPI: 0.7–1.2 GB
- API working set: 0.5–1.0 GB
- Datashader temporary peak: 0.5–1.0 GB
- file cache / page cache: the remainder

### Controls
- Limit the worker count
- Limit concurrent dynamic-layer requests
- Serve every static layer through Nginx
- Cache filter and legend results whenever possible

## 14.2 Budget for server A

A can take more memory and longer offline jobs. The bottleneck on A is offline conversion and pre-rendering, and it does not affect the foreground user experience.

---

## 15. Risks and responses

## 15.1 Risk: the first render of a dynamic gene tile is slow

### Response
- Warm popular genes
- Render only the current tile
- Limit high-frequency repeated requests
- Use bins to shrink the scan range

## 15.2 Risk: SOMA slice performance is below expectation

### Response
- Build a separate summary cache for hotspot genes
- Export expression vectors of hotspot genes to separate columnar files
- Keep a V1 fallback: read from a parquet/zarr hot cache

## 15.3 Risk: cache growth

### Response
- Add a TTL or a version prefix
- Cap cache disk usage
- Cache only successful renders

## 15.4 Risk: an A/B sync failure leaves versions inconsistent

### Response
- manifest + checksum
- version directories plus an atomic symlink switch
- switch current only after the health check passes

## 15.5 Risk: too many filter combinations fragment the cache

### Response
- The MVP supports only a limited set of filter fields
- Use one canonical filter order
- Use a degraded rendering strategy when the subset is too small or too large

## 15.6 Risk: MR filenames and display names collide

### Response
- Use the backend `dataset_id = original filename` as the only primary key
- `display_name` is for frontend display only and does not participate in internal joins
- If several files map to the same `display_name`, the frontend subtitle must include the original filename

## 15.7 Risk: single-cell fields are in a transitional naming stage

### Response
- Expose `celltype_source_column = celltype_manual` explicitly in the API response
- The frontend always displays `celltype`, so UI copy does not have to change when the object field is restored later
- List this mapping as a known constraint of the current milestone in the README and in TEST

## 15.8 Risk: cancer type and organ are not one-to-one

### Response
- Automatically set a default organ only for cancer types that map unambiguously
- Fix `(Mixed) Pan-cancer` to `ALL`
- For cancer types that cannot be mapped, show an empty-state message first
- Do not use `ALL` as an implicit fallback, so evidence interpretation is not widened by mistake

---

## 16. Acceptance criteria

## 16.1 Product acceptance

- A non-`filter` MR data file can be selected from the home page
- Significance can be filtered in one of the three modes `pval / fdr / none`
- Methods can be filtered with `ALL + 6 methods`, including `Wald ratio`
- An MR result table can be generated, and the current result can be downloaded
- Every gene in the table can open the gene detail page
- The gene page can show static MR evidence
- The gene page can show the default feature plot and density plot
- The gene page can filter by `organ / condition_group / celltype`
- In the MVP, `celltype` maps correctly to `celltype_manual`
- The gene page can export the current canvas as `PNG` and `PDF`
- When a cancer type has no matching single-cell organ, the page shows a clear English message and does not raise an error

## 16.2 Technical acceptance

- B runs stably within 4 GB of memory
- The first-screen static base map responds in < 1 second (local network or same data-center conditions)
- A popular gene overlay responds in < 2 seconds
- The first response for an uncommon gene overlay is < 5 seconds
- The A→B release procedure can be repeated
- A data version can be rolled back
- The dataset primary key is fixed as the original filename, so display names do not collide
- The default single-cell organ mapping is reproducible, including `(Mixed) Pan-cancer -> ALL`

## 16.3 Scientific display acceptance

- At least 20–50 gene pages can be displayed in full
- At least 3 genes have a dual-evidence story of MR plus single-cell data
- At least 1 disease scenario can be demonstrated as a continuous story

---

## 17. Development order

## Phase 1: Offline products end to end
- Extract obs/var/UMAP from h5ad
- Build SOMA
- Generate multi-resolution bins
- Write MR / single-cell summary tables
- Generate static figures for 3–5 genes

## Phase 2: Minimum service loop
- Deploy FastAPI
- Deploy Nginx
- Connect static tiles
- Connect the gene summary API
- Connect a dynamic tile for a single gene

## Phase 3: Frontend loop
- Three-part filter on the home page
- MR result table
- Gene page layout
- Two-column large single-cell canvas
- Legend / filter / export controls

## Phase 4: Cache and release
- Add the tile cache
- Add the A→B rsync release script
- Add manifest / checksum / rollback

## Phase 5: Checks before design freeze
- Update the README with current progress and the current milestone
- Update TEST.md so CLI `--help` stays consistent with the documentation
- Recheck whether the temporary `celltype -> celltype_manual` mapping still holds
- Recheck whether the 6 method options still match the source file

---

## 18. V2 directions

- Add a joint view across multiple datasets
- Add a batch pre-render job for hotspot genes
- Add a cell-state topic page
- Add more MR-result linkage components
- Replace local disk with object storage

---

## 19. Conclusion

This design limits the system to the following:

**A streaming MVP that, under an A/B split deployment, uses a unified offline format, on-demand online slices, and server-side tile rendering to view MR-guided single-cell evidence.**

Under a 4 GB memory constraint, this plan uses as little online computation as possible to provide, stably:

- gene search
- MR evidence display
- a single-cell UMAP view
- metadata filters
- a dynamic expression layer

That supports external demonstrations, a manuscript companion site, and later extension.

---

## 20. References

1. Cakir B, et al. Comparison of visualization tools for single-cell RNAseq data. *NAR Genomics and Bioinformatics* (2020). https://academic.oup.com/nargab/article/2/3/lqaa052/5877814
2. TileDB-SOMA Python docs. https://tiledbsoma.readthedocs.io/en/1.16.0/python-tiledbsoma.html
3. Datashader Introduction. https://datashader.org/getting_started/Introduction.html
4. Leaflet CRS.Simple docs. https://leafletjs.com/examples/crs-simple/crs-simple.html
5. AnnData on-disk format docs. https://anndata.readthedocs.io/en/latest/fileformat-prose.html
