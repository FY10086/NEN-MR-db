# scMR Viewer MVP（streaming版）技术设计文档

## 1. 文档目的

本文档定义 **scMR Viewer MVP（streaming版）** 的技术方案，用于在 **A 存储服务器 + B 服务服务器** 架构下，为约 **20 万细胞** 的单细胞数据提供低内存、近即时响应的可视化与 MR 证据联动展示能力。

本文档聚焦于可落地实现，不讨论远期多租户、复杂权限系统和在线分析平台化。

---

## 2. 背景与设计原则

### 2.1 背景

当前项目的核心对象不是通用单细胞 atlas，而是 **MR 命中基因的单细胞证据视图**。目标是让用户能够：

- 检索一个基因
- 查看其 MR 证据摘要
- 查看其在单细胞 UMAP 中的表达分布
- 查看其在 cell type / state / comparison 维度上的表达与差异证据

已有综述与 benchmark 表明，web 单细胞可视化在细胞数增大时，数据准备时间与内存开销会迅速增加；同时，支持 **按需加载** 的方案更适合大规模数据分享。citeturn841725view0turn931323view6

### 2.2 设计原则

本系统遵循以下原则：

1. **离线重、在线轻**：重计算、格式转换、多分辨率索引、常用图层渲染都在离线阶段完成。
2. **按需读取**：在线请求只读取当前基因、当前视窗、当前筛选条件所需的数据。
3. **A 存储 / B 服务分层**：A 保存原始对象与大文件，B 保存热数据、索引、缓存和网站服务。
4. **低内存优先**：B 在 4G 内存内稳定运行，不依赖全对象常驻内存。
5. **基因中心（gene-centric）**：前端交互围绕 gene 和 evidence 展开，而不是完整重建一个通用 atlas 平台。
6. **可渐进升级**：V1 即可用；V2 可增加更多图层、更多数据集与更强缓存策略。

---

## 3. 系统范围

### 3.1 In Scope

- 单数据域或少量数据集（建议 1–5 个）
- 约 20 万细胞量级
- UMAP 平面瓦片化展示
- 基因表达按需渲染
- 元数据筛选（如 sample / tissue / status / celltype）
- 与 MR 结果联动的 gene 详情页
- A→B 离线同步与增量更新

### 3.2 Out of Scope（MVP 不做）

- 在线差异分析
- 在线 marker 重算
- lasso 选点与复杂 brush analytics
- 多用户编辑工作流
- 细粒度权限系统
- 实时双向写入 A
- trait–trait MR 独立模块

---

## 4. 总体架构

```mermaid
flowchart LR
    subgraph A[服务器 A：存储/离线计算]
        A1[原始 h5ad]
        A2[MR 结果表]
        A3[离线预处理脚本]
        A4[TileDB-SOMA]
        A5[多分辨率 UMAP bins / Zarr]
        A6[预生成静态图片]
    end

    subgraph Sync[同步层]
        S1[rsync over SSH]
        S2[manifest / checksum]
    end

    subgraph B[服务器 B：服务/缓存]
        B1[FastAPI]
        B2[Nginx]
        B3[SQLite or DuckDB]
        B4[Tile cache / PNG tiles]
        B5[Parquet / JSON 索引]
        B6[Leaflet 前端]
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

### 4.1 架构说明

- **A**：负责保存原始 `.h5ad`、离线格式转换、SOMA 数据构建、多分辨率 UMAP bins 构建、常用图层预渲染。
- **B**：负责 API 服务、静态文件服务、缓存命中、轻量动态渲染。
- **同步层**：通过 SSH 进行单向同步；B 不依赖在线跨机读取作为主路径。

---

## 5. 技术选型

### 5.1 数据对象与存储

#### 原始对象
- 格式：`h5ad`
- 用途：分析输出冻结、审计回溯、再次预处理的上游输入

AnnData 官方文档明确描述了其 on-disk 格式支持 HDF5 和 zarr 容器。citeturn931323view6

#### 主服务数据层
- 格式：**TileDB-SOMA**
- 内容：`X`、`obs`、`var`、`obsm['X_umap']`
- 理由：TileDB-SOMA 提供 larger-than-core 数据存取能力，并支持 single-cell biology use cases。citeturn931323view0turn931323view1

#### 多分辨率索引层
- 格式：`zarr` 或 `parquet`
- 内容：每个 zoom level 的 UMAP bins、tile 映射、cell/bin membership

#### 元数据与业务表
- 格式：`SQLite` 或 `DuckDB`
- 内容：MR summary、gene meta、dataset meta、precomputed gene summaries、filter 索引

### 5.2 在线渲染

- 引擎：**Datashader**
- 用途：服务端将当前视窗内数据 rasterize / aggregate 成图像 tile

Datashader 官方将其定位为把大数据集 rasterize 或 aggregate 到规则网格后展示为图像的工具。citeturn931323view2

### 5.3 前端视图

- 地图框架：**Leaflet**
- 坐标系：`L.CRS.Simple`

Leaflet 官方提供 `CRS.Simple` 用于非地理二维平面，可直接把 UMAP 平面当成地图坐标系使用。citeturn931323view4

### 5.4 Web 服务

- API：FastAPI
- 静态文件：Nginx
- 前端：HTML + JS 或轻量前端框架（可后续替换为 Vue/React）

---

## 6. 服务器职责划分

## 6.1 A 服务器职责（存储/预处理）

### 负责内容
- 原始 `.h5ad`
- 预处理脚本与环境
- SOMA 构建产物
- 多分辨率 bins
- 常用基因/图层的预渲染 tiles
- MR 静态图（forest / scatter / leave-one-out 等）
- 数据版本 manifest

### 不负责内容
- 对外 web 服务
- 高频在线查询
- 前端会话状态

### 设计要求
- A 可被 B 通过 SSH 访问
- A 不要求额外开放 NFS/HTTP 端口
- A 支持定时批处理和增量导出

## 6.2 B 服务器职责（在线服务）

### 负责内容
- API 服务
- 静态 tiles 分发
- 动态 gene overlay 渲染
- 列表页 / gene 页数据查询
- 缓存命中与过期管理

### 不负责内容
- 长时重计算
- 全量对象重建
- 原始数据主存储

### 设计要求
- 4G RAM 稳定运行
- Nginx + API 常驻
- 缓存目录可清理可重建

---

## 7. 数据模型

## 7.1 目录结构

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

## 7.2 关键表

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

## 8. 多分辨率 UMAP 设计

## 8.1 目标

降低每次请求中：
- 数据扫描范围
- 点云栅格化计算量
- 前端传输体积

## 8.2 分层

建议 8 层：`L0`–`L7`

- `L0`：总览
- `L1-L2`：粗粒度
- `L3-L4`：中粒度
- `L5-L6`：细粒度
- `L7`：近局部视图

## 8.3 每层保存内容

每个 level 至少保存：
- tile bbox
- bin id
- bin 内 cell 数
- bin 内 cluster / celltype 组成
- bin 对应 cell 索引范围或压缩后的 cell id 列表引用
- 当前 level 的默认底图 tile

## 8.4 设计要求

- 远景以 bin 为主
- 近景可切到更细粒度 bin
- MVP 不要求还原逐细胞 hover

---

## 9. 在线请求流程

## 9.1 默认底图

### 请求
前端进入页面时请求：
- 默认 layer（cluster / celltype / sample）
- 当前 zoom / tile 坐标

### 处理
- 由 Nginx 直接返回静态 PNG tile
- 不经 SOMA

### 目标
- 首屏响应快
- 降低 API 压力

## 9.2 动态基因表达图层

### 输入参数
- `dataset_id`
- `gene`
- `z`
- `x`
- `y`
- `filters`
- `color_map`
- `quantile_clip`

### 服务端处理流程

```mermaid
sequenceDiagram
    participant UI as Leaflet UI
    participant API as FastAPI
    participant IDX as Tile/Level Index
    participant SOMA as TileDB-SOMA
    participant DS as Datashader
    participant CACHE as Tile Cache

    UI->>API: /tiles/gene/{gene}?z=&x=&y=&filters=
    API->>CACHE: 查询缓存键
    alt cache hit
        CACHE-->>API: PNG + legend
        API-->>UI: 返回结果
    else cache miss
        API->>IDX: 解析 tile 对应 bbox / cell subset
        API->>SOMA: 读取 gene 列切片（当前数据集）
        API->>DS: 按 bbox 和 filter 聚合并渲染
        DS-->>API: PNG / stats
        API->>CACHE: 写入缓存
        API-->>UI: 返回 PNG + legend JSON
    end
```

### 关键点
- 只读取当前 gene 的单列数据
- 只对当前视图相关的 subset 渲染
- 结果缓存到 B 本地

## 9.3 图例与色标

每次基因渲染同时返回：
- `min`
- `max`
- `q01`
- `q99`
- `clip_low`
- `clip_high`
- `palette`

前端根据 legend JSON 渲染颜色条与说明。

---

## 10. API 设计

## 10.1 元数据接口

### `GET /api/health`
返回服务状态。

### `GET /api/datasets`
返回数据集列表。

### `GET /api/genes/search?q=...`
返回基因搜索候选。

### `GET /api/gene/{gene}/summary`
返回 gene 的 MR + sc 摘要。

返回示例：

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
返回 evidence matrix。

### `GET /api/gene/{gene}/plots`
返回静态图路径：
- forest
- scatter
- loo
- dotplot
- violin
- umap snapshot

## 10.2 瓦片接口

### `GET /tiles/static/{layer}/{dataset_id}/{z}/{x}/{y}.png`
返回静态 layer tile。

### `GET /tiles/gene/{dataset_id}/{gene}/{z}/{x}/{y}.png`
按需生成 gene expression tile。

参数：
- `filters`
- `palette`
- `clip`

### `GET /tiles/gene/{dataset_id}/{gene}/legend.json`
返回该 gene 当前 filter 条件下的 legend。

## 10.3 筛选接口

### `POST /api/filter/resolve`
输入：
- dataset_id
- tissue
- sample
- status
- celltype

输出：
- filter id
- subset size
- cache key fragment

这样可避免把复杂筛选逻辑在所有接口重复展开。

---

## 11. 缓存设计

## 11.1 缓存目标

减少：
- 重复 gene 切片
- 重复 datashader 聚合
- 重复图例统计

## 11.2 缓存位置

B 本地磁盘：

```text
/srv/scmr/cache/
  tiles/
  legends/
  query/
```

## 11.3 缓存键

### Tile 缓存键

```text
{dataset_id}:{gene}:{filter_hash}:{z}:{x}:{y}:{palette}:{clip}
```

### Legend 缓存键

```text
{dataset_id}:{gene}:{filter_hash}:{palette}:{clip}
```

## 11.4 失效策略

- 数据版本变更后整体失效
- LRU + 最大磁盘容量阈值清理
- 热门 marker 可预热缓存

## 11.5 预热策略

系统上线前预热：
- 热门基因
- 首页推荐基因
- 默认筛选条件下的 gene overlays

---

## 12. A→B 同步设计

## 12.1 原则

- 同步使用 `rsync over SSH`
- B 不以 sshfs 作为主在线查询路径
- 所有服务依赖文件均在 B 本地可读

## 12.2 同步内容

- `metadata.db`
- `parquet/json` 索引
- `static tiles`
- `mr plots`
- `sc snapshots`
- `manifest.json`
- 可选：局部 SOMA 副本或 API-ready 子集

## 12.3 同步脚本示例

```bash
#!/usr/bin/env bash
set -euo pipefail

SRC="usera@A_HOST:/data/scmr/service_bundle/api_ready/"
DST="/srv/scmr/current/"

rsync -avz --delete "$SRC" "$DST"
```

## 12.4 manifest 示例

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

## 12.5 发布流程

1. A 上完成离线预处理
2. 生成 `service_bundle`
3. 生成 `manifest + checksums`
4. `rsync` 到 B
5. B 进行健康检查
6. 软链接切换当前版本
7. 清理旧缓存或按版本隔离缓存

---

## 13. 前端页面与交互

## 13.1 首页

- 搜索框
- 数据集选择器
- Featured genes
- Top evidence 表
- 进入 gene 页

## 13.2 Gene 详情页

分为两栏：

### 上半部分：静态证据
- MR summary cards
- forest / scatter / loo 图
- dotplot / violin / UMAP snapshot
- evidence table

### 下半部分：动态 UMAP 视图
- Leaflet 平面
- layer 切换（cluster / sample / gene）
- filter 控件
- legend

## 13.3 动态视图交互

支持：
- zoom
- pan
- layer switch
- gene search
- metadata filter

MVP 不支持：
- 单点 hover
- lasso 选群
- 在线 DE

---

## 14. 资源预算

## 14.1 B 服务器内存预算（4G）

建议：
- OS + Nginx + FastAPI：0.7–1.2G
- API 工作集：0.5–1.0G
- Datashader 临时峰值：0.5–1.0G
- 文件缓存 / 页缓存：剩余部分

### 控制手段
- 限制 worker 数
- 限制并发动态图层请求
- 静态层全部走 Nginx
- 过滤与图例尽量结果缓存

## 14.2 A 服务器预算

A 可承担更高内存和更长离线任务时长；A 的瓶颈主要是离线转换与预渲染，不影响前台用户体验。

---

## 15. 风险与应对

## 15.1 风险：动态 gene tile 首次渲染偏慢

### 应对
- 预热热门基因
- 仅渲染当前 tile
- 限制高频重复请求
- 使用 bins 缩小扫描范围

## 15.2 风险：SOMA 切片性能不达预期

### 应对
- 对热点基因构建单独摘要缓存
- 把热点 gene 的表达向量导出到独立列式文件
- V1 保留回退方案：从 parquet/zarr 热缓存读取

## 15.3 风险：缓存膨胀

### 应对
- 加 TTL 或版本前缀
- 控制缓存磁盘上限
- 只缓存成功渲染结果

## 15.4 风险：A/B 同步失败导致版本不一致

### 应对
- manifest + checksum
- 版本目录 + 软链接原子切换
- 健康检查通过后再切换 current

## 15.5 风险：筛选组合过多导致缓存碎片化

### 应对
- MVP 仅支持有限筛选字段
- 统一 filter 规范化顺序
- subset 过小或过大时采用退化渲染策略

---

## 16. 验收标准

## 16.1 产品验收

- 可搜索基因
- 可打开 gene 详情页
- 可显示 MR 静态证据
- 可显示默认 UMAP 静态 layer
- 可在给定基因下显示动态 expression overlay
- 可按元数据筛选

## 16.2 技术验收

- B 在 4G 内存内稳定运行
- 首屏静态底图响应 < 1 秒（局域网络或同机房条件）
- 热门 gene overlay 响应 < 2 秒
- 冷门 gene overlay 首次响应 < 5 秒
- A→B 发布流程可重复执行
- 数据版本可回滚

## 16.3 科学展示验收

- 至少 20–50 个 gene 页面完整可展示
- 至少 3 个 gene 具备 MR + 单细胞双证据故事
- 至少 1 个 disease 场景可连贯演示

---

## 17. 开发顺序

## Phase 1：离线产物打通
- 从 h5ad 抽取 obs/var/UMAP
- 构建 SOMA
- 生成多分辨率 bins
- 输出 MR / sc summary 表
- 生成 3–5 个基因的静态图

## Phase 2：服务最小闭环
- 部署 FastAPI
- 部署 Nginx
- 接通静态 tile
- 接通 gene summary API
- 接通单个 gene 动态 tile

## Phase 3：前端闭环
- Leaflet 视图
- 搜索框
- gene 页布局
- legend / filter 控件

## Phase 4：缓存与发布
- 加 tile cache
- 加 A→B rsync 发布脚本
- 加 manifest / checksum / 回滚机制

---

## 18. V2 演进方向

- 增加多数据集联合视图
- 增加热点 gene 预渲染批量任务
- 增加 cell state 专题页
- 增加更多 MR 结果联动组件
- 增加对象存储替代本地磁盘

---

## 19. 结论

本设计将系统明确限定为：

**一个在 A/B 分层部署下，通过离线统一格式、在线按需切片与服务端瓦片渲染，实现 MR-guided 单细胞证据查看的 streaming MVP。**

这份方案的核心不是复刻通用单细胞分析平台，而是在 4G 内存约束下，用最少的在线计算，稳定提供：

- 基因检索
- MR 证据展示
- 单细胞 UMAP 视图
- 元数据筛选
- 动态表达图层

从而支撑对外演示、论文补充站点和后续扩展。

---

## 20. 参考依据

1. Cakir B, et al. Comparison of visualization tools for single-cell RNAseq data. *NAR Genomics and Bioinformatics* (2020). https://academic.oup.com/nargab/article/2/3/lqaa052/5877814
2. TileDB-SOMA Python docs. https://tiledbsoma.readthedocs.io/en/1.16.0/python-tiledbsoma.html
3. Datashader Introduction. https://datashader.org/getting_started/Introduction.html
4. Leaflet CRS.Simple docs. https://leafletjs.com/examples/crs-simple/crs-simple.html
5. AnnData on-disk format docs. https://anndata.readthedocs.io/en/latest/fileformat-prose.html
