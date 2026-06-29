# NEN-MRdb 项目组成、当前进度与 Figure 1A workflow 绘图说明

更新日期：2026-06-29
项目服务器路径：`/home/charles/MR`
网站工程路径：`/home/charles/MR/visualization`
当前在线服务：`http://127.0.0.1:18080/`（服务器内访问）

---

## 1. 项目一句话概括

NEN-MRdb 是一个面向神经内分泌肿瘤（neuroendocrine neoplasms, NENs）的 MR 结果整合与单细胞证据联动数据库。项目把 NEN 相关 GWAS/FinnGen 结局、eQTL 暴露、双向表型 MR 结果，以及四器官 NEN/normal 单细胞图谱整合到一个可交互网站中，使用户可以从“候选基因/表型因果证据”继续追踪到“器官、肿瘤状态、细胞类型中的表达证据”，并可以导出机器可读的 Markdown 报告给下游 LLM 辅助解释。

核心定位不是单纯保存表格，而是构建一个从数据来源、MR 分析、敏感性检验、单细胞表达、可视化与报告导出的连续证据链。

---

## 2. 项目总体组成

项目根目录 `/home/charles/MR` 下主要分为四部分：

| 模块 | 路径 | 作用 | 当前状态 |
|---|---|---|---|
| 原始数据与规范层 | `/home/charles/MR/MR-raw` | 记录数据源、NEN outcome 定义、数据许可、manifest、pipeline 规范、FinnGen 接入 runbook | 已有完整规范文档和配置基线 |
| MR 结果层 | `/home/charles/MR/MR_analysis` | 保存 eQTL-MR、双向 trait MR、FinnGen+UKB MR、release 下载包等结果 | 已有可被网站读取的结果表和发布包 |
| 单细胞图谱层 | `/home/charles/MR/MR-scdata` | 保存四器官 NEN/normal 单细胞 atlas、Seurat/H5AD 对象、QC 与注释过程 | final atlas 已完成并接入网站 |
| 网站与交互展示层 | `/home/charles/MR/visualization` | FastAPI 后端、静态前端、图形渲染、下载接口、帮助页、AI 报告导出 | 已形成可运行 v1/MVP 数据库网站 |

---

## 3. 原始数据与标准化设计层：`MR-raw`

`MR-raw` 是项目的规范与数据接入设计层，核心目标是保证后续每个 MR 结果都能追溯到原始来源、表型定义、参数版本和数据许可。

### 3.1 关键文档

路径：`/home/charles/MR/MR-raw/docs`

重要文档包括：

- `00_scope.md`：定义项目范围。目标是构建 NEN MR 结果整合数据库，提供统一 outcome registry、exposure panels、可重复 MR 分析、敏感性分析、多重检验、证据分级和溯源。
- `01_data_sources_and_licenses.md`：定义数据源许可矩阵，区分可公开再分发、可下载但不可再分发、受控访问数据。
- `02_outcome_definition_NET.md`：定义 NEN outcome registry，强调不同对照定义、不同 histology、不同来源不能硬合并。
- `04_methods_and_parameters.md`：固化 MR 方法学参数，包括 IVW 主分析、Weighted median 稳健分析、MR-Egger 诊断、5e-8 和 1e-6 工具变量阈值、clumping、harmonization、palindromic SNP 处理、Steiger filtering 等。
- `12_merge_strategy.md`：定义多来源整合策略，强调 canonical registry 优先、source-specific ingest 不丢信息、版本并存而非覆盖。
- `13_finngen_ingestion_runbook.md`：定义 FinnGen R12/DF12 作为启动源的接入流程。

### 3.2 配置与 pipeline

路径：`/home/charles/MR/MR-raw/configs` 和 `/home/charles/MR/MR-raw/pipelines`

已存在的配置类别：

- `configs/phenotypes/net_outcomes.yaml`：NEN 相关 outcome 定义。
- `configs/sources/*.yaml`：FinnGen、GWAS Catalog、OpenGWAS、GTEx、UKB 等数据源配置。
- `configs/analysis/*.yaml`：MR 默认参数、多重检验、敏感性分析、coloc、Tier 规则。
- `configs/merge/*.yaml`：canonical traits 与来源映射策略。

pipeline 文档从 `00_bootstrap` 到 `90_publish`，覆盖获取、标准化、工具变量构建、harmonization、MR 运行、敏感性分析、coloc、postprocess 和发布。

### 3.3 这部分在 Figure 1A 中对应的元素

建议在 Figure 1A 最左侧画为“Data source and registry layer”：

- FinnGen R12 / DF12 endpoints
- GWAS Catalog / OpenGWAS / UKB Neale / QTL resources
- NEN outcome registry
- Exposure and trait panels
- Manifest, license and provenance records

---

## 4. MR 结果层：`MR_analysis`

`MR_analysis` 是网站当前直接读取的 MR 结果来源。

### 4.1 eQTL-MR 结果

路径：`/home/charles/MR/MR_analysis/results`

当前根目录下有 10 个 eQTL-MR 主结果 CSV，每个约 5.9–6.2 万行，字段包括：

- `gene`
- `exposure`
- `outcome`
- `sample_exposure`
- `sample_outcome`
- `method`
- `nsnp`
- `beta`
- `se`
- `pval`
- `fdr`
- sensitivity-related columns

已接入网站的 eQTL-MR dataset 数量：10 个。

主要包括两类：

1. FinnGen NEN endpoints：
   - colorectal neuroendocrine
   - lung neuroendocrine
   - pancreas neuroendocrine
   - rectum neuroendocrine
   - small intestine neuroendocrine
   - stomach neuroendocrine

2. GWAS Catalog / pan-cancer / lung cancer datasets：
   - lung cancer
   - pan-cancer mixed cancer datasets
   - lung cancer African American dataset

同时存在 `filter_*_fdr0.05.csv` 文件，作为 FDR 过滤后的显著结果表。

### 4.2 双向 trait MR 结果

路径：

- `/home/charles/MR/MR_analysis/results/双病`
- `/home/charles/MR/MR_analysis/results/finngen_ukb`

当前网站接入的双向 MR dataset family 数量：10 个。

双向 MR 结果支持两种工具变量阈值：

- genome-wide threshold：`5e-8` / 文件后缀 `-8` 或 `1e-08`
- exploratory threshold：`1e-6` / 文件后缀 `-6` 或 `1e-06`

结果表字段包括：

- `exposure`
- `outcome`
- `sample_exposure`
- `sample_outcome`
- `direction`
- `method`
- `nsnp`
- `beta`
- `se`
- `pval`
- `fdr`
- heterogeneity / pleiotropy / MR-PRESSO 相关字段

当前结果范围包括：

- GWAS trait -> FinnGen NEN endpoint
- FinnGen NEN endpoint -> UKB Neale trait
- NEN 作为 exposure 与 NEN 作为 outcome 的双向方向信息

### 4.3 发布下载包

路径：`/home/charles/MR/MR_analysis/results/downloads`

当前已有发布包：

| 文件 | 大小 | 用途 |
|---|---:|---|
| `NEN-MRdb_v1_eqtl_mr_result_tables_csv.zip` | 40.88 MB | eQTL-MR release CSV 包 |
| `NEN-MRdb_v1_eqtl_mr_result_tables.xlsx` | 81.27 MB | eQTL-MR Excel 工作簿 |
| `NEN-MRdb_v1_bidirectional_trait_mr_result_tables_csv.zip` | 18.74 MB | 双向 trait MR release CSV 包 |
| `NEN-MRdb_v1_bidirectional_trait_mr_result_tables.xlsx` | 35.93 MB | 双向 trait MR Excel 工作簿 |

网站 Download 页面目前公开展示时优先暴露 CSV 下载选项；XLSX 作为后端已有等价发布工件保留。

---

## 5. 单细胞图谱层：`MR-scdata`

### 5.1 final atlas 对象

final atlas 路径：

- QS：`/home/charles/MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.qs`
- H5AD：`/home/charles/MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.h5ad`

当前网站实际读取 H5AD：

`/home/charles/MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.h5ad`

服务健康检查显示：

- cells：171,430
- status options：Normal / Tumor
- 当前 status 字段：`status`

### 5.2 final atlas 组成

整体规模：

- 171,430 cells
- 88 samples
- 45,004 genes
- 4 organs
- 2 statuses：Tumor / Normal
- 12 broad cell types

按器官：

| Organ | Cells | Samples | Normal cells | Tumor cells |
|---|---:|---:|---:|---:|
| Lung | 75,344 | 35 | 36,289 | 39,055 |
| Pancreas | 46,739 | 26 | 11,281 | 35,458 |
| Small intestine | 32,869 | 22 | 15,712 | 17,157 |
| Stomach | 16,478 | 5 | 10,919 | 5,559 |
| Total | 171,430 | 88 | 74,201 | 97,229 |

按 broad cell type：

| Cell type | Cells |
|---|---:|
| Neuroendocrine cell | 43,759 |
| CD4 T cell | 32,625 |
| Macrophage | 22,247 |
| Luminal-like epithelial cell | 20,418 |
| Fibroblast | 14,615 |
| CD8 T cell | 11,659 |
| Endothelial cell | 9,452 |
| B cell | 6,689 |
| Plasma | 3,687 |
| Smooth muscle cell | 2,831 |
| Mast cell | 2,541 |
| Natural killer cell | 907 |

网站展示层会把 `Natural killer cell` 合并显示到 `CD8 T cell` 相关标签中，但 source H5AD 不被修改。

### 5.3 单细胞图谱在网站中的用途

单细胞图谱并不是作为独立展示，而是作为 MR 证据的 downstream context：

- 用户从 eQTL-MR 显著基因进入 gene-level single-cell evidence。
- 用户也可以在 Gene browse 中直接输入基因，跨多个 MR dataset 汇总证据后查看单细胞表达。
- 单细胞图包括：feature plot、density plot、organ categorical plot、celltype categorical plot、status comparison、violin/dot/composition 类视图。
- gene expression summary 会生成按 organ 和 celltype 聚合的 avg expression、pct expressed、scaled avg expression、n_cells、n_samples 表格，并进入 AI-readable Markdown 报告。

### 5.4 单细胞发布文件

| Resource | 后端路径 | 对外下载文件名 | 大小 |
|---|---|---|---:|
| Final atlas QS | `reannov4_final/data/seu.qs` | `NEN-MRdb_v1_single_cell_atlas_final_filtered_171430_cells.qs` | 1.18 GB |
| Final atlas H5AD | `reannov4_final/data/seu.h5ad` | `NEN-MRdb_v1_single_cell_atlas_final_filtered_171430_cells.h5ad` | 0.99 GB |
| Pre-filtered QS | `reanno2/data/04_seurat_intermediate.qs` | `NEN-MRdb_v1_single_cell_atlas_pre_filtered_282494_cells.qs` | 1.73 GB |

下载通过 FastAPI 白名单接口 `/api/downloads/{resource_id}` 暴露，避免把 GB 级大文件直接复制到 static 目录，也避免任意路径暴露。

---

## 6. 网站与交互展示层：`visualization`

### 6.1 技术结构

网站工程路径：`/home/charles/MR/visualization`

核心组成：

| 部分 | 路径 | 内容 |
|---|---|---|
| FastAPI 入口 | `visualization_app/run.py` | 启动服务 |
| 后端 API | `visualization_app/backend/api.py` | 路由、查询、下载、导出、gene context |
| MR catalog | `backend/mr_catalog.py` | 结果文件扫描、dataset family 组织 |
| Atlas store | `backend/atlas_store.py` | H5AD 读取、obs/UMAP/gene expression 缓存 |
| MR plot renderer | `backend/mr_*_render.py` | volcano、forest、heatmap、robustness 图 |
| Single-cell renderer | `backend/single_cell_render.py` | feature/density/status/categorical single-cell 图 |
| AI report | `backend/ai_report.py` + `docs/ai-context-templates` | Markdown 报告模板与导出 |
| Static pages | `visualization_app/static/*.html` | Home、eQTL、Gene browse、Bidirectional MR、Download、Help、About |
| Static JS/CSS | `static/js`、`static/css` | 页面交互与视觉样式 |
| Tests | `tests/*.py` | API、catalog、atlas、frontend contract、renderer、AI report 测试 |

当前后端 Python 文件：14 个。
当前前端主要 JS 文件：6 个。
当前 CSS 文件：3 个。
Help 页面截图素材：32 个。

### 6.2 当前主要页面

| 页面 | 路由 | 功能 |
|---|---|---|
| Home | `/` 或 `/static/index.html` | 数据库 landing page，模块入口，项目概览 |
| eQTL & SC | `/eqtl` 或 `/static/eqtl.html` | 选择 eQTL-MR dataset，筛选 MR 结果，查看 volcano/forest/sensitivity，进入 single-cell gene evidence |
| Gene browse | `/browse` 或 `/static/browse.html` | 输入单个 gene，跨 dataset 汇总 MR 证据并连接单细胞图谱 |
| Bidirectional MR | `/trait-mr` 或 `/static/trait-mr.html` | 选择 phenotype/NEN 双向 MR dataset，切换工具变量阈值，查看表型 MR 结果和图 |
| Download | `/static/download.html` | 下载 single-cell atlas、MR release tables、外部数据源链接 |
| Help | `/help` 或 `/static/help.html` | 三条 workflow 的截图式教程，包括 AI report export |
| About | `/about` 或 `/static/about.html` | 项目信息、统计概览、联系方式 |

### 6.3 已实现的 API 能力

主要 API 包括：

- `/health`：服务健康检查，返回 atlas 路径、n_cells、status options。
- `/api/mr/datasets`：eQTL-MR dataset catalog。
- `/api/mr/methods`：MR 方法列表。
- `/api/mr/query` 与 `/api/mr/query-async`：eQTL-MR 查询。
- `/api/browse/query` 与 `/api/browse/query-async`：gene browse 查询。
- `/api/trait-mr/datasets`：双向 MR dataset catalog。
- `/api/trait-mr/query` 与 `/api/trait-mr/query-async`：双向 MR 查询。
- `/api/query-jobs/{job_id}`：异步查询状态。
- `/api/mr/plots/{plot_type}.{fmt}`、`/api/browse/plots/{plot_type}.{fmt}`、`/api/trait-mr/plots/{plot_type}.{fmt}`：MR 图导出。
- `/api/gene/{gene}/context`：gene single-cell context。
- `/api/gene/{gene}/literature`：gene + NEN literature lookup。
- `/api/gene/{gene}/plots/{plot_name}.{fmt}`：single-cell gene figures。
- `/api/*/export.xlsx`、`/api/*/export.csv`、`/api/*/export.md`：表格和 AI-readable Markdown 导出。
- `/api/downloads/{resource_id}`：白名单大文件下载。

### 6.4 当前服务状态

健康检查结果显示服务正常：

```json
{
  "status": "ok",
  "results_root": "/home/charles/MR/MR_analysis/results",
  "h5ad_path": "/home/charles/MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.h5ad",
  "n_cells": 171430,
  "status_source_column": "status",
  "status_options": ["Normal", "Tumor"]
}
```

当前 git 状态：

- branch：`master`
- 相对 `origin/master`：ahead 2 commits
- 最近进度包括 sticky navigation、Help 页面说明更新、AI report 直接执行指令、Download 页面发布资源整理、single-cell density Nebulosa 渲染修复、Home 页面视觉优化等。

---

## 7. 当前项目进度总结

### 7.1 已完成 / 基本可用

1. 数据库基础框架
   - 已有 NEN-MRdb portal 式网站。
   - Home、About、Help、Download、eQTL & SC、Gene browse、Bidirectional MR 页面已形成完整导航。
   - 顶部导航已改为 sticky，滚动时保持可见。

2. eQTL-MR evidence workflow
   - 10 个 eQTL-MR result datasets 已接入。
   - 支持 dataset 选择、significance filter、MR method filter。
   - 支持 ranked MR table、volcano plot、forest plot、sensitivity heatmap。
   - 支持 CSV/Excel/Markdown 导出。
   - 支持从 MR table 进入 gene-level single-cell evidence。

3. Gene browse workflow
   - 支持输入 gene，选择一个或多个 dataset。
   - 支持跨 dataset 汇总 gene-level MR evidence。
   - 支持进入同一个 single-cell atlas evidence panel。
   - 支持 gene-level AI-readable Markdown export。

4. Bidirectional MR workflow
   - 已从 placeholder 变为 active workspace。
   - 支持 GWAS -> FinnGen 与 FinnGen -> UKB 方向的双向 MR 结果。
   - 支持 `1e-6` 与 `5e-8` instrument threshold 切换。
   - 支持 table、volcano、forest、sensitivity heatmap、CSV/Excel/Markdown 导出。
   - MR-PRESSO 与 sensitivity 解释规则已在页面中说明。

5. Single-cell atlas integration
   - final 171,430-cell atlas 已接入。
   - 支持 organ/status/celltype context filters。
   - 支持 gene feature、density、organ、celltype、status comparison 等图。
   - atlas metadata 启动时 warm-up，gene plot frames 有缓存，减轻大图渲染压力。
   - density plot 已改为 gene-specific Nebulosa renderer 逻辑，而不是普通 UMAP cell-density contour。

6. Download and release layer
   - final QS/H5AD atlas 文件已通过白名单下载接口暴露。
   - MR result release CSV ZIP 和 XLSX 工作簿已生成。
   - Download 页面已整理为 compact/table-first 风格。
   - prominent quick-download 使用确认 modal，避免误触发 GB 级下载。

7. AI-readable report export
   - eQTL & SC、Gene browse、Bidirectional MR 均支持 `.md` 导出。
   - 模板要求下游 LLM 直接生成英文 biomedical report，不再反问用户要做什么。
   - 报告包含当前 query、MR evidence、single-cell summary、figure-underlying tables 和后续文献检索提示。

8. Help/tutorial layer
   - Help 页面已包含三条 walkthrough：eQTL & SC、Gene browse、Bidirectional MR。
   - 包含截图式 step-by-step 说明和 AI export 使用说明。

### 7.2 仍需继续完善 / 后续可做

1. 公开发布前的文字统一
   - 需要最终统一数据库命名、版本号、citation、contact、terms of use。
   - About/Download 页面还需要在正式投稿前补齐正式 release metadata。

2. 数据源与许可最终审查
   - MR-raw 已有许可矩阵和 manifest 设计，但正式 release 前仍需逐项确认 raw data 是否可再分发，尤其 FinnGen 和外部 summary stats。
   - 对外发布应优先发布 derived MR results 和 source pointers，而不是受限 raw summary stats。

3. 结果解释与 evidence tier
   - 目前网站已支持 FDR、sensitivity、MR-PRESSO 等展示。
   - 如果论文或数据库正式版本需要 evidence tier，需要把 Tier 规则从配置层进一步落到网站排序/标签/下载表中。

4. Figure 和论文材料
   - Figure 1A 需要把“数据源 -> registry/QC -> MR 分析 -> 单细胞图谱 -> web portal -> export/report”画成一个总 workflow。
   - Figure 1B/1C 后续可考虑展示 atlas 组成、数据库页面截图或代表性 gene evidence case。

5. 部署层
   - systemd service 模板已存在，当前本机服务可用。
   - 如果给外部用户访问，需要正式域名、HTTPS、反向代理、访问控制和日志策略。

---

## 8. Figure 1A workflow 绘图说明

Figure 1A 建议画成从左到右的 6 个主模块，强调“数据来源—分析—整合—网站—输出”的证据流。不要画成单纯网站截图；Figure 1A 应该是整个 NEN-MRdb 的 project workflow。

### 8.1 推荐主标题

**Figure 1A. Overview of the NEN-MRdb construction and evidence workflow**

或更简洁：

**NEN-MRdb workflow**

### 8.2 推荐整体结构

建议采用横向流程图，6 个大块：

1. Public genetic and molecular resources
2. NEN trait registry and data harmonization
3. Mendelian randomization analysis
4. Four-organ single-cell atlas
5. Interactive NEN-MRdb portal
6. User-facing outputs

### 8.3 每个图块应包含的内容

#### Block 1：Public genetic and molecular resources

视觉元素：数据库/文件图标。

建议写入：

- FinnGen R12 NEN endpoints
- GWAS Catalog / OpenGWAS cancer traits
- UKB Neale traits
- eQTL resources
- External source manifests

含义：项目首先从公开 summary statistics 和 QTL 资源中整理 NEN 相关 outcome、trait 和 gene-expression exposure。

#### Block 2：NEN registry and harmonization

视觉元素：清单、标准化、QC funnel。

建议写入：

- NEN outcome registry
- Organ / histology / control definition
- Trait mapping and source-specific IDs
- Allele harmonization
- Instrument selection: 5e-8 and 1e-6
- Provenance and license checks

含义：NEN 表型不能简单合并，需要区分器官、histology、对照定义、来源版本和许可边界。

#### Block 3：MR analysis layer

视觉元素：分析 pipeline、因果箭头、统计图标。

建议写入：

- eQTL -> NEN MR
- Trait -> NEN and NEN -> Trait bidirectional MR
- IVW / MR-Egger / Weighted median / mode methods
- Sensitivity: heterogeneity, pleiotropy, MR-PRESSO
- FDR and ranked evidence tables

含义：这里产生网站中的核心 MR result tables 和 volcano/forest/sensitivity figures。

#### Block 4：Four-organ NEN single-cell atlas

视觉元素：UMAP、细胞点图、四器官图标。

建议写入：

- 171,430 cells
- 88 samples
- Lung, pancreas, small intestine, stomach
- Tumor and normal tissues
- 12 broad cell types
- Gene expression by organ/status/cell type

含义：单细胞 atlas 用于给 MR 候选基因提供组织和细胞类型层面的表达背景。

#### Block 5：Interactive NEN-MRdb portal

视觉元素：网页窗口/portal 图标。

建议写入：

- eQTL & SC workspace
- Gene browse
- Bidirectional MR
- Download
- Help / About
- FastAPI + interactive frontend

含义：网站把 MR 结果和单细胞证据整合为可检索、可交互、可下载的数据库界面。

#### Block 6：User-facing outputs

视觉元素：下载、报告、图表图标。

建议写入：

- Ranked MR tables
- Volcano / forest / sensitivity plots
- Single-cell gene figures
- CSV / XLSX / QS / H5AD downloads
- AI-readable Markdown reports
- Literature-search prompts

含义：用户最终获得可读、可下载、可复用的证据结果，既可用于人工解读，也可用于 LLM 辅助报告生成。

### 8.4 推荐图中关键箭头

主线箭头：

`Public data resources -> Registry and harmonization -> MR analysis -> NEN-MRdb portal -> Tables/Figures/Reports`

并行输入箭头：

`Four-organ single-cell atlas -> NEN-MRdb portal`

从 MR 到单细胞的连接箭头：

`Significant MR genes -> Gene-level single-cell evidence`

从 portal 到输出：

`Interactive query -> downloadable results and AI-readable report`

### 8.5 Mermaid 草图，可给绘图人员参考

```mermaid
flowchart LR
    A[Public genetic and molecular resources\nFinnGen R12 NEN endpoints\nGWAS Catalog / OpenGWAS cancer traits\nUKB Neale traits\neQTL resources] --> B[NEN registry and harmonization\nOutcome registry\nOrgan / histology / control definition\nTrait mapping\nAllele harmonization\nInstrument selection: 5e-8 and 1e-6]

    B --> C[MR analysis layer\neQTL -> NEN MR\nTrait -> NEN MR\nNEN -> Trait MR\nIVW / MR-Egger / Weighted median\nHeterogeneity / pleiotropy / MR-PRESSO\nFDR-ranked evidence tables]

    D[Four-organ single-cell atlas\n171,430 cells; 88 samples\nLung / pancreas / small intestine / stomach\nTumor and normal tissues\n12 broad cell types] --> E[Interactive NEN-MRdb portal\neQTL & SC\nGene browse\nBidirectional MR\nDownload\nHelp / About]

    C --> E

    E --> F[User-facing outputs\nRanked MR tables\nVolcano / forest / sensitivity plots\nSingle-cell gene figures\nCSV / XLSX / QS / H5AD downloads\nAI-readable Markdown reports]

    C -. significant MR genes .-> D
```

### 8.6 画图风格建议

- 整体用简洁的 publication workflow，而不是复杂软件架构图。
- 左侧用浅蓝/灰色表示 public genetic resources。
- 中间 MR analysis 用橙色或紫色强调 causal inference。
- 单细胞 atlas 用绿色或青色，配 UMAP/细胞点元素。
- Web portal 用深蓝或墨绿色，突出 NEN-MRdb。
- 输出层用中性灰 + 高亮按钮式图标，表示 download/report。
- 尽量避免过多技术路径名；路径可以放在本文档，不建议放进 Figure 1A。
- Figure 1A 中的数字建议只放最重要的：`171,430 cells`、`88 samples`、`4 organs`、`10 eQTL-MR datasets`、`10 bidirectional MR dataset families`。

---

## 9. 可直接给绘图人员的简短版本

请画一个从左到右的 NEN-MRdb workflow。左侧是公开数据来源，包括 FinnGen R12 NEN endpoints、GWAS Catalog/OpenGWAS cancer traits、UKB Neale traits 和 eQTL resources。第二步是 NEN trait registry 和 harmonization，突出 organ、histology、control definition、trait mapping、allele harmonization、instrument selection（5e-8 and 1e-6）和 provenance/license checks。第三步是 MR analysis，包括 eQTL -> NEN MR、Trait -> NEN MR、NEN -> Trait MR、IVW/MR-Egger/Weighted median、heterogeneity、pleiotropy、MR-PRESSO 和 FDR-ranked tables。并行输入一个 four-organ single-cell atlas，标注 171,430 cells、88 samples、lung/pancreas/small intestine/stomach、tumor and normal tissues、12 broad cell types。MR 结果和单细胞 atlas 一起进入 Interactive NEN-MRdb portal，portal 包含 eQTL & SC、Gene browse、Bidirectional MR、Download、Help/About。最右侧输出 ranked MR tables、volcano/forest/sensitivity plots、single-cell gene figures、CSV/XLSX/QS/H5AD downloads 和 AI-readable Markdown reports。

---

## 10. 本文档依据的当前文件与接口

本说明主要依据以下当前项目文件与接口整理：

- `/home/charles/MR/visualization/README.md`
- `/home/charles/MR/MR-raw/docs/*.md`
- `/home/charles/MR/MR_analysis/results/*.csv`
- `/home/charles/MR/MR_analysis/results/双病/*.csv`
- `/home/charles/MR/MR_analysis/results/finngen_ukb/*.csv`
- `/home/charles/MR/MR_analysis/results/downloads/*`
- `/home/charles/MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.h5ad`
- `/home/charles/MR/visualization/visualization_app/backend/api.py`
- `/home/charles/MR/visualization/visualization_app/static/*.html`
- `/home/charles/MR/visualization/tests/*.py`
- 服务健康检查：`http://127.0.0.1:18080/health`
