"""
FastAPI application for the MR-guided visualization MVP.
"""
from __future__ import annotations

import io
import json
import logging
import mimetypes
import os
import re
import fcntl
import time
from collections import OrderedDict
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from html import unescape
from pathlib import Path
from threading import Lock
from typing import Any, List, Mapping, Optional, Sequence
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, unquote, urlencode, urlsplit
from urllib.request import ProxyHandler, Request, build_opener, urlopen

import pandas as pd
from fastapi import FastAPI, HTTPException, Query, Request as FastAPIRequest
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from openpyxl import Workbook
from PIL import Image
from pydantic import BaseModel, Field

from . import r_worker_pool
from .ai_report import (
    build_eqtl_single_cell_values,
    build_gene_browse_values,
    build_trait_mr_values,
    render_template,
)
from .atlas_store import AtlasStore, normalize_celltype_label, normalize_celltype_series
from .job_store import JobAssetResult, JobNotFound, JobResultNotReady, JobStore
from .mr_catalog import (
    MRCatalog,
    TraitMRCatalog,
    default_organ_for_dataset,
    resolve_celltype_source_column,
    resolve_status_source_column,
)
from .mr_render import (
    render_mr_forest_pdf,
    render_mr_forest_png,
    render_mr_heatmap_pdf,
    render_mr_heatmap_png,
    render_mr_robustness_png,
    render_mr_volcano_pdf,
    render_mr_volcano_png,
    render_trait_mr_forest_pdf,
    render_trait_mr_forest_png,
)
from .render_core import compose_dashboard_png, png_to_pdf_bytes
from .single_cell_render import (
    render_single_cell_categorical_figure,
    render_single_cell_density_figure,
    render_single_cell_feature_figure,
    render_single_cell_status_compare_figure,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
mimetypes.add_type("image/webp", ".webp")

VISUALIZATION_ROOT = Path(__file__).resolve().parents[2]
MR_ROOT = Path(os.environ.get("SCMR_MR_ROOT", str(VISUALIZATION_ROOT.parent)))

RESULTS_ROOT = Path(os.environ.get("SCMR_RESULTS_ROOT", str(MR_ROOT / "MR_analysis/results")))
DEFAULT_TRAIT_RESULTS_ROOT = MR_ROOT / "MR_analysis/results/双病"
TRAIT_RESULTS_ROOT = Path(os.environ.get("SCMR_TRAIT_RESULTS_ROOT", str(DEFAULT_TRAIT_RESULTS_ROOT)))
if not TRAIT_RESULTS_ROOT.exists() and DEFAULT_TRAIT_RESULTS_ROOT.exists():
    TRAIT_RESULTS_ROOT = DEFAULT_TRAIT_RESULTS_ROOT
DEFAULT_TRAIT_EXTRA_RESULTS_ROOTS = [str(MR_ROOT / "MR_analysis/results/finngen_ukb")]
TRAIT_EXTRA_RESULTS_ROOTS = [
    Path(root)
    for root in os.environ.get("SCMR_TRAIT_EXTRA_RESULTS_ROOTS", os.pathsep.join(DEFAULT_TRAIT_EXTRA_RESULTS_ROOTS)).split(os.pathsep)
    if root
]
GENE_PLOT_CACHE_LIMIT = int(os.environ.get("SCMR_GENE_PLOT_CACHE_LIMIT", "192"))
GENE_LITERATURE_CACHE_LIMIT = int(os.environ.get("SCMR_GENE_LITERATURE_CACHE_LIMIT", "128"))
LITERATURE_TIMEOUT_SECONDS = float(os.environ.get("SCMR_LITERATURE_TIMEOUT_SECONDS", "8"))
PUBLIC_SINGLE_CELL_ROOT = MR_ROOT / "MR-scdata/four_organ_atlas/human/download_release_v1"
FINAL_H5AD_PATH = PUBLIC_SINGLE_CELL_ROOT.with_name("download_counts_v1_76samples") / "NENIA_v1_final.h5ad"
LEGACY_H5AD_PATHS = {
    PUBLIC_SINGLE_CELL_ROOT.with_name("download_release_v2") / "NENIA_v2_final_206434_cells.h5ad",
    PUBLIC_SINGLE_CELL_ROOT / "final.h5ad",
    MR_ROOT / "MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.h5ad",
    MR_ROOT / "MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad",
    MR_ROOT / "MR-scdata/four_organ_atlas/human/reanno2/data/04_seurat_intermediate.h5ad",
}
CONFIGURED_H5AD_PATH = Path(os.environ.get("SCMR_H5AD_PATH", str(FINAL_H5AD_PATH)))
H5AD_PATH = FINAL_H5AD_PATH if CONFIGURED_H5AD_PATH in LEGACY_H5AD_PATHS else CONFIGURED_H5AD_PATH
DOWNLOAD_SINGLE_CELL_ROOT = PUBLIC_SINGLE_CELL_ROOT.with_name("download_counts_v1_76samples")
DOWNLOAD_RESOURCES = {
    "single-cell-final-qs": DOWNLOAD_SINGLE_CELL_ROOT / "NENIA_v1_final.qs",
    "single-cell-final-h5ad": DOWNLOAD_SINGLE_CELL_ROOT / "NENIA_v1_final.h5ad",
    "single-cell-intermediate-qs": DOWNLOAD_SINGLE_CELL_ROOT / "NENIA_v1_input.qs",
    "single-cell-intermediate-h5ad": DOWNLOAD_SINGLE_CELL_ROOT / "NENIA_v1_input.h5ad",
    # Backward-compatible aliases for links published before the QC-level rename.
    "single-cell-prefiltered-qs": DOWNLOAD_SINGLE_CELL_ROOT / "NENIA_v1_input.qs",
    "single-cell-prefiltered-h5ad": DOWNLOAD_SINGLE_CELL_ROOT / "NENIA_v1_input.h5ad",
    "mr-eqtl-csv-bundle": Path(
        MR_ROOT / "MR_analysis/results/downloads/NEN-MRdb_v1_eqtl_mr_result_tables_csv.zip"
    ),
    "mr-eqtl-xlsx": Path(
        MR_ROOT / "MR_analysis/results/downloads/NEN-MRdb_v1_eqtl_mr_result_tables.xlsx"
    ),
    "mr-trait-csv-bundle": Path(
        MR_ROOT / "MR_analysis/results/downloads/NEN-MRdb_v1_bidirectional_trait_mr_result_tables_csv.zip"
    ),
    "mr-trait-xlsx": Path(
        MR_ROOT / "MR_analysis/results/downloads/NEN-MRdb_v1_bidirectional_trait_mr_result_tables.xlsx"
    ),
}
DOWNLOAD_FILENAMES = {
    "single-cell-final-qs": "NENIA_v1_final.qs",
    "single-cell-final-h5ad": "NENIA_v1_final.h5ad",
    "single-cell-intermediate-qs": "NENIA_v1_input.qs",
    "single-cell-intermediate-h5ad": "NENIA_v1_input.h5ad",
    "single-cell-prefiltered-qs": "NENIA_v1_input.qs",
    "single-cell-prefiltered-h5ad": "NENIA_v1_input.h5ad",
    "mr-eqtl-csv-bundle": "NENIA_v1_eqtl_mr_result_tables_csv.zip",
    "mr-eqtl-xlsx": "NENIA_v1_eqtl_mr_result_tables.xlsx",
    "mr-trait-csv-bundle": "NENIA_v1_bidirectional_trait_mr_result_tables_csv.zip",
    "mr-trait-xlsx": "NENIA_v1_bidirectional_trait_mr_result_tables.xlsx",
}
_gene_plot_cache: OrderedDict[tuple, bytes] = OrderedDict()
_gene_plot_cache_lock = Lock()
_gene_literature_cache: OrderedDict[str, dict] = OrderedDict()
_gene_literature_cache_lock = Lock()
_job_store_instance: JobStore | None = None
_job_store_lock = Lock()
LLM_CONTEXT_CHAR_LIMIT = int(os.environ.get("SCMR_LLM_CONTEXT_CHAR_LIMIT", "0"))
LLM_TIMEOUT_SECONDS = float(os.environ.get("SCMR_LLM_TIMEOUT_SECONDS", "0")) or None
LLM_MAX_HISTORY_MESSAGES = int(os.environ.get("SCMR_LLM_MAX_HISTORY_MESSAGES", "8"))
try:
    LLM_DAILY_IP_LIMIT = int((Path.home() / ".config/nen-model/daily-limit").read_text().strip())
except FileNotFoundError:
    LLM_DAILY_IP_LIMIT = int(os.environ.get("SCMR_LLM_DAILY_IP_LIMIT", "5"))
LLM_MAX_TOKENS = int(os.environ.get("SCMR_LLM_MAX_TOKENS", "0"))
INTERPRETATION_PROMPT = Path(__file__).with_name("interpretation-prompt.txt").read_text(encoding="utf-8").strip()
LLM_REASONING_EFFORT = os.environ.get("SCMR_LLM_REASONING_EFFORT", "")
LLM_MAX_RETRIES = int(os.environ.get("SCMR_LLM_MAX_RETRIES", "3"))
LLM_RETRYABLE_HTTP_STATUS_CODES = frozenset({408, 429, 500, 502, 504, 524})
LLM_COMPACT_RETRY_STATUS_CODES = frozenset({408, 504, 524})
LLM_RETRY_CONTEXT_CHAR_LIMITS = (
    int(os.environ.get("SCMR_LLM_RETRY_CONTEXT_CHAR_LIMIT", "24000")),
    int(os.environ.get("SCMR_LLM_FINAL_RETRY_CONTEXT_CHAR_LIMIT", "12000")),
)
LLM_PROXY_URL = os.environ.get("SCMR_LLM_PROXY_URL", "")
LLM_QUOTA_PATH = Path(os.environ.get("SCMR_LLM_QUOTA_PATH", "/tmp/scmr_visualization_ai_quota.json"))
LLM_QUOTA_LOCK_PATH = Path(os.environ.get("SCMR_LLM_QUOTA_LOCK_PATH", str(LLM_QUOTA_PATH) + ".lock"))
LLM_QUOTA_EXEMPTIONS_PATH = Path(
    os.environ.get(
        "SCMR_LLM_QUOTA_EXEMPTIONS_PATH",
        str(LLM_QUOTA_PATH.with_name("ai_quota_exemptions.json")),
    )
)


class MRQueryRequest(BaseModel):
    dataset_id: str
    significance_mode: str = "none"
    significance_threshold: Optional[float] = None
    methods: List[str] = ["ALL"]


class BrowseMRQueryRequest(BaseModel):
    gene: str
    dataset_id: str = "all"
    dataset_ids: List[str] = []
    significance_mode: str = "none"
    significance_threshold: Optional[float] = None
    methods: List[str] = ["ALL"]


class TraitMRQueryRequest(MRQueryRequest):
    iv_strength: str = "-6"


class PlotJobRequest(BaseModel):
    href: str


class AIChatMessage(BaseModel):
    role: str
    content: str


class AIChatRequest(BaseModel):
    module: str
    params: dict[str, Any] = Field(default_factory=dict)
    messages: List[AIChatMessage] = Field(default_factory=list)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing visualization MVP resources")
    app.state.catalog = MRCatalog(RESULTS_ROOT)
    app.state.trait_catalog = TraitMRCatalog(TRAIT_RESULTS_ROOT, TRAIT_EXTRA_RESULTS_ROOTS)
    app.state.atlas = AtlasStore(H5AD_PATH)
    try:
        app.state.atlas.get_obs_frame()
        app.state.atlas.get_umap_coords()
        logger.info("Atlas metadata warmed: obs and UMAP coordinates cached")
    except Exception:
        logger.exception("Atlas warm-up failed during startup")
    pool = r_worker_pool.start_pool()
    if pool is not None:
        logger.info("R worker pool active with %d workers", pool.size)
    else:
        logger.info("R worker pool unavailable; single-cell plots will spawn Rscript per call")
    yield
    logger.info("Shutting down visualization MVP resources")
    r_worker_pool.stop_pool()


app = FastAPI(
    title="scMR Visualization MVP",
    description="MR-guided single-cell visualization MVP",
    version="0.1.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
app.add_middleware(GZipMiddleware, minimum_size=1024)


@app.middleware("http")
async def disable_client_cache(request, call_next):
    response = await call_next(request)
    path = request.url.path
    if (
        path in {"/", "/eqtl", "/eqtl/", "/browse", "/browse/", "/download", "/download/", "/help", "/help/", "/about", "/about/", "/trait-mr", "/trait-mr/"}
        or path.startswith("/static/")
        or path.startswith("/api/mr/")
        or path.startswith("/api/browse/")
        or path.startswith("/api/trait-mr/")
        or path.startswith("/api/gene/")
        or path.startswith("/api/downloads/")
    ):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

APP_ROOT = Path(__file__).resolve().parent.parent
static_path = APP_ROOT / "static"
LEGACY_PAGE_REDIRECTS = {
    "/static/index.html": "/",
    "/static/eqtl.html": "/eqtl",
    "/static/browse.html": "/browse",
    "/static/trait-mr.html": "/trait-mr",
    "/static/download.html": "/download",
    "/static/help.html": "/help",
    "/static/about.html": "/about",
}


@app.api_route("/static/{page_name}.html", methods=["GET", "HEAD"], include_in_schema=False)
def redirect_legacy_page(request: FastAPIRequest, page_name: str):
    canonical_path = LEGACY_PAGE_REDIRECTS.get(request.url.path)
    if canonical_path is None:
        raise HTTPException(status_code=404, detail="Frontend page not found")
    return RedirectResponse(url=canonical_path, status_code=308)


if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")


AI_TEMPLATE_ROOT = APP_ROOT / "docs" / "ai-context-templates"


def _ai_template_path(filename: str) -> Path:
    path = AI_TEMPLATE_ROOT / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"AI report template not found: {filename}")
    return path


def _markdown_response(markdown: str, filename: str) -> Response:
    return Response(
        content=markdown,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _safe_download_token(value: object) -> str:
    token = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(value or "query")).strip("_")
    return token[:80] or "query"


def _split_methods(value: object) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value if str(item)]
    return [item for item in str(value or "ALL").split(",") if item]


def _split_csv(value: object) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value if str(item)]
    if value is None:
        return []
    return [item for item in str(value).split(",") if item]


def _list_param(params: Mapping[str, Any], key: str) -> list[str]:
    value = params.get(key)
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value if str(item)]
    if isinstance(value, str):
        return [item for item in value.split(",") if item]
    return [str(value)]


def _optional_float_param(params: Mapping[str, Any], key: str) -> Optional[float]:
    value = params.get(key)
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail=f"Invalid numeric parameter: {key}")


def _build_mr_ai_markdown(
    *,
    dataset_id: str,
    gene: str,
    significance_mode: str = "none",
    significance_threshold: Optional[float] = None,
    methods: str | list[str] = "ALL",
    organ: Optional[list[str]] = None,
    status: Optional[str] = None,
    celltype: Optional[list[str]] = None,
) -> str:
    method_list = _split_methods(methods)
    request = {
        "dataset_id": dataset_id,
        "gene": gene,
        "significance_mode": significance_mode,
        "significance_threshold": significance_threshold,
        "methods": method_list,
        "organ": organ or [],
        "status": status or "",
        "celltype": celltype or [],
    }
    query = _catalog().query_dataset(dataset_id, significance_mode, significance_threshold, method_list)
    gene_upper = gene.strip().upper()
    gene_rows = [row for row in query.get("rows", []) if str(row.get("gene") or "").strip().upper() == gene_upper]
    values = build_eqtl_single_cell_values(
        request=request,
        query=query,
        gene=gene.strip(),
        gene_rows=gene_rows,
        expression_summary=_gene_expression_summary(gene, organ=organ, status=status, celltype=celltype),
        source_url="/eqtl",
    )
    return render_template(_ai_template_path("eqtl_single_cell_ai_report_template.md"), values)


def _build_browse_ai_markdown(
    *,
    gene: str,
    dataset_id: str = "all",
    dataset_ids: str | list[str] = "",
    significance_mode: str = "none",
    significance_threshold: Optional[float] = None,
    methods: str | list[str] = "ALL",
    organ: Optional[list[str]] = None,
    status: Optional[str] = None,
    celltype: Optional[list[str]] = None,
) -> str:
    selected_dataset_ids = _split_csv(dataset_ids)
    method_list = _split_methods(methods)
    request = {
        "gene": gene,
        "dataset_id": dataset_id,
        "dataset_ids": selected_dataset_ids,
        "significance_mode": significance_mode,
        "significance_threshold": significance_threshold,
        "methods": method_list,
        "organ": organ or [],
        "status": status or "",
        "celltype": celltype or [],
    }
    query = _catalog().query_gene_across_datasets(
        gene,
        _browse_dataset_scope(dataset_id, selected_dataset_ids),
        significance_mode,
        significance_threshold,
        method_list,
    )
    values = build_gene_browse_values(
        request=request,
        query=query,
        expression_summary=_gene_expression_summary(gene, organ=organ, status=status, celltype=celltype),
        source_url="/browse",
    )
    return render_template(_ai_template_path("gene_browse_ai_report_template.md"), values)


def _build_trait_mr_ai_markdown(
    *,
    dataset_id: str,
    iv_strength: str = "-6",
    significance_mode: str = "none",
    significance_threshold: Optional[float] = None,
    methods: str | list[str] = "ALL",
) -> tuple[str, str]:
    method_list = _split_methods(methods)
    request = {
        "dataset_id": dataset_id,
        "iv_strength": iv_strength,
        "significance_mode": significance_mode,
        "significance_threshold": significance_threshold,
        "methods": method_list,
    }
    query = _trait_catalog().query_dataset(
        dataset_id,
        significance_mode,
        significance_threshold,
        method_list,
        iv_strength=iv_strength,
    )
    values = build_trait_mr_values(request=request, query=query, source_url="/trait-mr")
    markdown = render_template(_ai_template_path("bidirectional_mr_ai_report_template.md"), values)
    return markdown, str(values.get("trait_scope_name") or dataset_id)


def _build_ai_chat_context(module: str, params: Mapping[str, Any]) -> str:
    if module == "eqtl":
        return _build_mr_ai_markdown(
            dataset_id=str(params.get("dataset_id") or ""),
            gene=str(params.get("gene") or ""),
            significance_mode=str(params.get("significance_mode") or "none"),
            significance_threshold=_optional_float_param(params, "significance_threshold"),
            methods=params.get("methods") or "ALL",
            organ=_list_param(params, "organ"),
            status=str(params.get("status") or ""),
            celltype=_list_param(params, "celltype"),
        )
    if module == "browse":
        return _build_browse_ai_markdown(
            gene=str(params.get("gene") or ""),
            dataset_id=str(params.get("dataset_id") or "all"),
            dataset_ids=params.get("dataset_ids") or "",
            significance_mode=str(params.get("significance_mode") or "none"),
            significance_threshold=_optional_float_param(params, "significance_threshold"),
            methods=params.get("methods") or "ALL",
            organ=_list_param(params, "organ"),
            status=str(params.get("status") or ""),
            celltype=_list_param(params, "celltype"),
        )
    if module == "trait-mr":
        markdown, _ = _build_trait_mr_ai_markdown(
            dataset_id=str(params.get("dataset_id") or ""),
            iv_strength=str(params.get("iv_strength") or "-6"),
            significance_mode=str(params.get("significance_mode") or "none"),
            significance_threshold=_optional_float_param(params, "significance_threshold"),
            methods=params.get("methods") or "ALL",
        )
        return markdown
    raise HTTPException(status_code=400, detail="Unsupported AI chat module.")


def _truncate_context(markdown: str) -> str:
    if LLM_CONTEXT_CHAR_LIMIT <= 0:
        return markdown
    if len(markdown) <= LLM_CONTEXT_CHAR_LIMIT:
        return markdown
    return markdown[:LLM_CONTEXT_CHAR_LIMIT] + "\n\n[Context truncated for the AI chat panel.]"


def _trim_tsv_fences(markdown: str, max_data_rows: int) -> str:
    def trim(match: re.Match[str]) -> str:
        lines = match.group(1).strip().splitlines()
        if len(lines) <= max_data_rows + 1:
            return match.group(0)
        omitted = len(lines) - max_data_rows - 1
        kept = lines[: max_data_rows + 1]
        kept.append(f"[{omitted} lower-ranked rows omitted after adaptive timeout compaction]")
        return "```tsv\n" + "\n".join(kept) + "\n```"

    return re.sub(r"```tsv\s*\n(.*?)\n```", trim, markdown, flags=re.DOTALL)


def _reduce_tsv_columns(markdown: str) -> str:
    priority_columns = {
        "gene",
        "exposure",
        "outcome",
        "direction",
        "method",
        "nsnp",
        "beta",
        "pval",
        "p_value",
        "fdr",
        "or",
        "odds_ratio",
        "or_lci95",
        "or_uci95",
        "heterogeneity_pval",
        "pleiotropy_pval",
        "mrpresso_pval",
        "nen_cancer_type",
        "discussion_focus_group",
        "direction_call",
        "clinical_feature_readable_label",
    }

    def reduce(match: re.Match[str]) -> str:
        lines = match.group(1).strip().splitlines()
        if not lines:
            return match.group(0)
        headers = lines[0].split("\t")
        indices = [index for index, header in enumerate(headers) if header.strip().lower() in priority_columns]
        if not indices or len(indices) == len(headers):
            return match.group(0)
        reduced = ["\t".join(headers[index] for index in indices)]
        for line in lines[1:]:
            if line.startswith("[") and "omitted after adaptive" in line:
                reduced.append(line)
                continue
            fields = line.split("\t")
            reduced.append("\t".join(fields[index] if index < len(fields) else "" for index in indices))
        return "```tsv\n" + "\n".join(reduced) + "\n```"

    return re.sub(r"```tsv\s*\n(.*?)\n```", reduce, markdown, flags=re.DOTALL)


def _clip_context_section(section: str, max_chars: int) -> str:
    if max_chars <= 0 or len(section) <= max_chars:
        return section.strip()
    marker = "\n\n[Lower-priority details omitted after upstream timeout.]\n\n"
    available = max(max_chars - len(marker), 200)
    head_chars = int(available * 0.8)
    tail_chars = available - head_chars
    clipped = section[:head_chars].rstrip() + marker + section[-tail_chars:].lstrip()
    # A clipped prose section can otherwise retain only one side of a fenced
    # block. Removing fence markers keeps the retained evidence readable and
    # guarantees structurally balanced Markdown.
    return re.sub(r"```(?:text|tsv)?\s*", "", clipped).strip()


def _compact_result_table_section(
    section: str,
    max_data_rows: int,
    max_chars: int,
    *,
    reduce_columns: bool,
) -> str:
    subsections = re.split(r"(?m)(?=^###\s+)", section)
    if len(subsections) > 2:
        # Bidirectional MR repeats the same selected records across direction-
        # specific and "full compact" tables. The first subsection is the
        # canonical discussion-focus table and already contains both directions.
        section = subsections[0] + subsections[1]
    if reduce_columns:
        section = _reduce_tsv_columns(section)
    for row_limit in range(max_data_rows, -1, -1):
        candidate = _trim_tsv_fences(section, row_limit).strip()
        if len(candidate) <= max_chars:
            return candidate
    return _trim_tsv_fences(section, 0).strip()


def _compact_context_for_retry(markdown: str, compaction_level: int) -> str:
    if compaction_level <= 0:
        return markdown
    level = min(compaction_level, len(LLM_RETRY_CONTEXT_CHAR_LIMITS))
    target_chars = max(2000, LLM_RETRY_CONTEXT_CHAR_LIMITS[level - 1])
    max_table_rows = 10

    cleaned = re.sub(r"\A\s*<!--.*?-->\s*", "", markdown, count=1, flags=re.DOTALL)
    cleaned = re.sub(r"\A\s*---\s*\n.*?\n---\s*", "", cleaned, count=1, flags=re.DOTALL)
    matches = list(re.finditer(r"(?m)^##\s+(.+?)\s*$", cleaned))
    if not matches:
        return _clip_context_section(cleaned, target_chars)

    sections: list[tuple[str, str]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(cleaned)
        sections.append((match.group(1).strip().lower(), cleaned[match.start():end].strip()))

    budgets = (
        {
            "evidence bounds": 2400,
            "metadata": 2400,
            "query conditions": 2800,
            "complete result report": 7000,
            "result table": 8000,
            "result interpretation": 2500,
            "biological meaning": 1200,
        }
        if level == 1
        else {
            "evidence bounds": 2000,
            "metadata": 1000,
            "query conditions": 1400,
            "complete result report": 3400,
            "result table": 5000,
            "result interpretation": 1300,
            "biological meaning": 800,
        }
    )
    selected: list[str] = []
    for label, budget in budgets.items():
        section = next((body for title, body in sections if label in title), "")
        if not section:
            continue
        if label == "result table":
            selected.append(
                _compact_result_table_section(
                    section,
                    max_table_rows,
                    budget,
                    reduce_columns=level >= 2,
                )
            )
        else:
            selected.append(_clip_context_section(section, budget))

    if not selected:
        return _clip_context_section(_trim_tsv_fences(cleaned, max_table_rows), target_chars)

    compacted = (
        "# NENIA adaptive retry context\n\n"
        f"This is compaction level {level} after an upstream timeout. "
        "It preserves evidence bounds, query scope, strongest numeric evidence, sensitivity measures, expression localization, "
        "limitations, and interpretation cautions. Lower-ranked or duplicated details may be omitted; do not infer "
        "that omitted records were absent from the original query.\n\n"
        + "\n\n---\n\n".join(selected)
    )
    return _clip_context_section(compacted, target_chars)


def _history_for_retry(history: Sequence[dict[str, str]], compaction_level: int) -> list[dict[str, str]]:
    if compaction_level <= 0:
        return list(history)
    keep_messages = 4 if compaction_level == 1 else 2
    content_limit = 2000 if compaction_level == 1 else 1200
    compacted: list[dict[str, str]] = []
    for message in history[-keep_messages:]:
        content = message["content"]
        if len(content) > content_limit:
            content = _clip_context_section(content, content_limit)
        compacted.append({"role": message["role"], "content": content})
    return compacted


def _chat_settings():
    from .model_selector import website_config

    try:
        return (*website_config(), "high", None, 0)
    except (OSError, ValueError) as exc:
        raise HTTPException(status_code=503, detail="Website AI chat is awaiting its OpenAI credential.") from exc


def _client_ip(request: FastAPIRequest) -> str:
    forwarded_for = request.headers.get("x-forwarded-for", "")
    if forwarded_for:
        return forwarded_for.split(",", 1)[0].strip() or "unknown"
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def _is_ai_chat_quota_exempt(request: FastAPIRequest, today: str) -> bool:
    try:
        exemptions = json.loads(LLM_QUOTA_EXEMPTIONS_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return False
    except (json.JSONDecodeError, OSError, TypeError) as exc:
        logger.warning("Failed to read AI quota exemptions: %s", exc)
        return False
    exempt_ips = exemptions.get(today, []) if isinstance(exemptions, dict) else []
    return _client_ip(request) in {str(ip).strip() for ip in exempt_ips}


def _consume_ai_chat_quota(request: FastAPIRequest) -> int:
    if LLM_DAILY_IP_LIMIT <= 0:
        return -1
    today = datetime.now(timezone.utc).date().isoformat()
    if _is_ai_chat_quota_exempt(request, today):
        return -1
    ip = _client_ip(request)
    key = f"{today}|{ip}"
    LLM_QUOTA_PATH.parent.mkdir(parents=True, exist_ok=True)
    LLM_QUOTA_LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    with LLM_QUOTA_LOCK_PATH.open("a+") as lock_file:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
        try:
            usage = json.loads(LLM_QUOTA_PATH.read_text()) if LLM_QUOTA_PATH.exists() else {}
        except (json.JSONDecodeError, OSError):
            usage = {}
        usage = {usage_key: int(count) for usage_key, count in usage.items() if usage_key.startswith(today + "|")}
        used = usage.get(key, 0)
        if used >= LLM_DAILY_IP_LIMIT:
            raise HTTPException(
                status_code=429,
                detail="Daily limit reached. Your quota resets at 00:00 UTC. You can still download the report using Export AI report (.md).",
            )
        used += 1
        usage[key] = used
        temp_path = LLM_QUOTA_PATH.with_name(LLM_QUOTA_PATH.name + ".tmp")
        temp_path.write_text(json.dumps(usage, sort_keys=True), encoding="utf-8")
        temp_path.replace(LLM_QUOTA_PATH)
        return max(LLM_DAILY_IP_LIMIT - used, 0)


def _refund_ai_chat_quota(request: FastAPIRequest) -> None:
    if LLM_DAILY_IP_LIMIT <= 0:
        return
    today = datetime.now(timezone.utc).date().isoformat()
    if _is_ai_chat_quota_exempt(request, today):
        return
    ip = _client_ip(request)
    key = f"{today}|{ip}"
    try:
        LLM_QUOTA_PATH.parent.mkdir(parents=True, exist_ok=True)
        LLM_QUOTA_LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LLM_QUOTA_LOCK_PATH.open("a+") as lock_file:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            usage = json.loads(LLM_QUOTA_PATH.read_text()) if LLM_QUOTA_PATH.exists() else {}
            usage = {usage_key: int(count) for usage_key, count in usage.items() if usage_key.startswith(today + "|")}
            if key in usage:
                usage[key] = max(usage[key] - 1, 0)
                if usage[key] == 0:
                    usage.pop(key, None)
            temp_path = LLM_QUOTA_PATH.with_name(LLM_QUOTA_PATH.name + ".tmp")
            temp_path.write_text(json.dumps(usage, sort_keys=True), encoding="utf-8")
            temp_path.replace(LLM_QUOTA_PATH)
    except Exception as exc:
        logger.warning("Failed to refund AI chat quota: %s", exc)


def _validate_follow_up_messages(messages: Sequence[AIChatMessage]) -> None:
    if not messages:
        return
    sanitized = _sanitize_chat_messages(messages)
    if not sanitized or sanitized[-1]["role"] != "user":
        raise HTTPException(status_code=422, detail="A follow-up question must end with a user message.")
    if not any(message["role"] == "assistant" for message in sanitized[:-1]):
        raise HTTPException(status_code=422, detail="The first request for a result must be the fixed interpretation.")


def _sanitize_chat_messages(messages: Sequence[AIChatMessage]) -> list[dict[str, str]]:
    sanitized: list[dict[str, str]] = []
    for message in messages[-LLM_MAX_HISTORY_MESSAGES:]:
        role = message.role if message.role in {"user", "assistant"} else "user"
        content = str(message.content or "").strip()
        if content:
            sanitized.append({"role": role, "content": content[:4000]})
    return sanitized


def _extract_chat_completion_content(response_payload: dict) -> str:
    try:
        content = response_payload["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise HTTPException(status_code=502, detail="AI service returned an unexpected response.")
    if isinstance(content, list):
        content = "\n".join(str(part.get("text") or part.get("content") or "") if isinstance(part, dict) else str(part) for part in content)
    content = "" if content is None else str(content).strip()
    if not content or content.lower() == "none":
        raise HTTPException(status_code=502, detail="AI provider returned an empty response. Please try again.")
    return content


def _call_chat_completion(context_markdown: str, messages: Sequence[AIChatMessage]) -> dict:
    base_url, api_key, model, effort, timeout, max_tokens = _chat_settings()
    full_context = _truncate_context(context_markdown)
    history = _sanitize_chat_messages(messages)
    opener = (
        build_opener(ProxyHandler({"http": LLM_PROXY_URL, "https": LLM_PROXY_URL}))
        if LLM_PROXY_URL
        else None
    )
    open_request = opener.open if opener else urlopen
    last_empty_response: HTTPException | None = None
    max_attempts = max(1, LLM_MAX_RETRIES)
    compaction_level = 0
    for attempt in range(max_attempts):
        attempt_number = attempt + 1
        last_attempt = attempt_number >= max_attempts
        context = _compact_context_for_retry(full_context, compaction_level)
        attempt_history = _history_for_retry(history, compaction_level)
        chat_messages: list[dict[str, str]] = [{"role": "system", "content": INTERPRETATION_PROMPT}]
        if attempt_history:
            chat_messages.append(
                {
                    "role": "user",
                    "content": "Use this Export AI report as the fixed context for the following conversation:\n\n" + context,
                }
            )
            chat_messages.extend(attempt_history)
        else:
            chat_messages.append({"role": "user", "content": context})
        payload = json.dumps(
            {
                "model": model,
                "messages": chat_messages,
                **({"reasoning_effort": effort} if effort else {"temperature": 0.2}),
                **({"max_tokens": max_tokens} if max_tokens > 0 else {}),
            }
        ).encode("utf-8")
        started_at = time.monotonic()
        logger.info(
            "AI chat provider request started: model=%s context_chars=%s payload_bytes=%s proxy=%s attempt=%s/%s context_mode=%s",
            model,
            len(context),
            len(payload),
            "enabled" if LLM_PROXY_URL else "disabled",
            attempt_number,
            max_attempts,
            "full" if compaction_level == 0 else f"compact-{compaction_level}",
        )
        request = Request(
            f"{base_url}/chat/completions",
            data=payload,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
                "Content-Type": "application/json",
                "User-Agent": "curl/8.5.0",
            },
            method="POST",
        )
        try:
            with open_request(request, timeout=timeout) as response:
                response_payload = json.loads(response.read().decode("utf-8"))
            logger.info("AI chat provider request completed in %.2fs", time.monotonic() - started_at)
            try:
                content = _extract_chat_completion_content(response_payload)
                return {"message": content, "model": model}
            except HTTPException as exc:
                last_empty_response = exc
                logger.warning("AI chat provider returned empty content on attempt %s/%s", attempt_number, max_attempts)
                if not last_attempt:
                    time.sleep(min(1.5 * attempt_number, 5.0))
                    continue
                raise
        except HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="replace")
            provider_code = ""
            try:
                provider_payload = json.loads(error_body)
                provider_code = str(provider_payload.get("code") or provider_payload.get("error") or "")
            except (json.JSONDecodeError, TypeError):
                provider_code = ""
            logger.warning("AI chat provider request failed with HTTP %s: %s", exc.code, provider_code or error_body[:200])
            if exc.code in {401, 403}:
                raise HTTPException(status_code=502, detail="AI provider authentication failed. Please check the configured API key.")
            if exc.code == 400 and provider_code:
                raise HTTPException(status_code=502, detail=f"AI provider rejected the configured model ({provider_code}). Please check SCMR_LLM_MODEL.")
            if exc.code == 503 and provider_code:
                raise HTTPException(status_code=502, detail=f"AI provider could not run the configured model ({provider_code}). Please check SCMR_LLM_MODEL or the provider pricing configuration.")
            if exc.code == 413:
                raise HTTPException(status_code=502, detail="AI report context is too large for the AI model. Please narrow the query or use Export AI report with an advanced model.")
            if exc.code in LLM_RETRYABLE_HTTP_STATUS_CODES and not last_attempt:
                if exc.code in LLM_COMPACT_RETRY_STATUS_CODES:
                    compaction_level = min(compaction_level + 1, len(LLM_RETRY_CONTEXT_CHAR_LIMITS))
                time.sleep(min(1.5 * attempt_number, 5.0))
                continue
            raise HTTPException(status_code=502, detail="AI service request failed. Please try again later.")
        except Exception as exc:
            if isinstance(exc, HTTPException):
                raise
            logger.warning(
                "AI chat provider request failed on attempt %s/%s after %.2fs: %s",
                attempt_number,
                max_attempts,
                time.monotonic() - started_at,
                exc,
            )
            if not last_attempt:
                error_text = str(exc).lower()
                if "timed out" in error_text or "timeout" in error_text:
                    compaction_level = min(compaction_level + 1, len(LLM_RETRY_CONTEXT_CHAR_LIMITS))
                time.sleep(min(1.5 * attempt_number, 5.0))
                continue
            if "timed out" in str(exc).lower():
                raise HTTPException(status_code=502, detail="AI provider timed out while generating the response. Please try again.")
            raise HTTPException(status_code=502, detail="AI service request failed. Please try again later.")
    if last_empty_response:
        raise last_empty_response
    raise HTTPException(status_code=502, detail="AI service returned an unexpected response.")


def _gene_expression_summary(
    gene: str,
    organ: Optional[Sequence[str]] = None,
    status: Optional[str] = None,
    celltype: Optional[Sequence[str]] = None,
) -> dict:
    atlas = _atlas()
    if atlas.lookup_gene(gene) is None:
        return {
            "organ_tsv": "Gene is not available in the single-cell atlas.",
            "celltype_tsv": "Gene is not available in the single-cell atlas.",
            "organ_celltype_tsv": "Gene is not available in the single-cell atlas.",
            "expression_scope_note": "No expression summary is available for this gene.",
        }

    obs = atlas.get_obs_frame()
    plot_frame = _build_gene_plot_frame(atlas, gene)
    sample_column = next((column for column in ["sample_id", "patient_id", "orig.ident", "dataset"] if column in obs.columns), None)
    frame = plot_frame.loc[:, ["organ", "status", "celltype", "expression"]].copy()
    if sample_column and len(obs) == len(frame):
        frame["sample_id"] = _obs_string_series(obs, sample_column).to_numpy()
    else:
        frame["sample_id"] = "Unknown"
    frame = frame.loc[_build_mask(frame, organ or [], status or None, celltype or [])].copy()

    def summarize(keys: list[str]) -> pd.DataFrame:
        grouped = frame.groupby(keys, dropna=False)
        summary = grouped.agg(
            avg_expr=("expression", "mean"),
            pct_expr=("expression", lambda values: float((values > 0).mean() * 100.0)),
            n_cells=("expression", "size"),
            n_samples=("sample_id", "nunique"),
        ).reset_index()
        if summary.empty:
            return summary
        mean_value = float(summary["avg_expr"].mean())
        std_value = float(summary["avg_expr"].std(ddof=0))
        summary["scaled_avg_expr"] = 0.0 if std_value == 0 else (summary["avg_expr"] - mean_value) / std_value
        numeric_cols = ["avg_expr", "pct_expr", "scaled_avg_expr"]
        for column in numeric_cols:
            summary[column] = summary[column].astype(float).round(4)
        summary = summary.sort_values(["avg_expr", "scaled_avg_expr"], ascending=[False, False], kind="mergesort")
        return summary

    organ_summary = summarize(["organ"])
    celltype_summary = summarize(["celltype"])
    organ_celltype_summary = summarize(["organ", "celltype"])
    if not celltype_summary.empty and not frame.empty:
        dominant_organs = (
            frame.groupby("celltype")["organ"]
            .agg(lambda values: values.value_counts().index[0] if len(values) else "Unknown")
            .to_dict()
        )
        celltype_summary.insert(1, "dominant_organ", celltype_summary["celltype"].map(dominant_organs).fillna("Unknown"))
    top_pair = organ_celltype_summary.iloc[0].to_dict() if not organ_celltype_summary.empty else {}
    pair_organ = str(top_pair.get("organ") or "Not available")
    pair_celltype = str(top_pair.get("celltype") or "Not available")
    scope_note = (
        "Expression statistics use the current organ, cell-type, and tissue-status filters. "
        "The organ table pools cell types. The cell-type table pools organs, and dominant_organ is only the organ contributing the most cells of that cell type. "
        "n_samples counts samples that contain the organ or cell type, not samples in which the gene is detected. "
        f"The highest average expression in the organ-by-cell-type table is {pair_organ} / {pair_celltype}."
    )
    return {
        "top_organ": organ_summary.iloc[0].to_dict() if not organ_summary.empty else {},
        "top_celltype": celltype_summary.iloc[0].to_dict() if not celltype_summary.empty else {},
        "top_organ_celltype": top_pair,
        "expression_scope_note": scope_note,
        "organ_tsv": organ_summary.to_csv(sep="\t", index=False).strip() if not organ_summary.empty else "No organ expression summary is available.",
        "celltype_tsv": celltype_summary.to_csv(sep="\t", index=False).strip() if not celltype_summary.empty else "No celltype expression summary is available.",
        "organ_celltype_tsv": organ_celltype_summary.to_csv(sep="\t", index=False).strip() if not organ_celltype_summary.empty else "No organ-by-cell-type expression summary is available.",
    }


def _catalog() -> MRCatalog:
    if not hasattr(app.state, "catalog"):
        app.state.catalog = MRCatalog(RESULTS_ROOT)
    return app.state.catalog


def _atlas() -> AtlasStore:
    if not hasattr(app.state, "atlas"):
        app.state.atlas = AtlasStore(H5AD_PATH)
    return app.state.atlas


def _trait_catalog() -> TraitMRCatalog:
    if not hasattr(app.state, "trait_catalog"):
        app.state.trait_catalog = TraitMRCatalog(TRAIT_RESULTS_ROOT, TRAIT_EXTRA_RESULTS_ROOTS)
    return app.state.trait_catalog


def _job_store() -> JobStore:
    global _job_store_instance
    with _job_store_lock:
        if _job_store_instance is None:
            _job_store_instance = JobStore.from_env()
        return _job_store_instance


def _request_payload(request: BaseModel) -> dict:
    if hasattr(request, "model_dump"):
        return request.model_dump()
    return request.dict()


def _start_query_job(kind: str, request: BaseModel) -> dict:
    job = _job_store().create_job(kind, _request_payload(request))
    return job.status_payload()


def _start_plot_job(request: PlotJobRequest) -> dict:
    payload = _plot_job_payload_from_href(request.href)
    job = _job_store().create_or_reuse_job(
        "plot_render",
        payload,
        cache_key=str(payload["cache_key"]),
        require_asset_result=True,
    )
    return job.status_payload()


def _query_job_payload(job_id: str) -> dict:
    try:
        return _job_store().get_job(job_id).status_payload()
    except JobNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


def _plot_job_payload_from_href(href: str) -> dict[str, Any]:
    parsed = urlsplit(str(href or "").strip())
    if parsed.scheme or parsed.netloc:
        raise HTTPException(status_code=400, detail="Plot job href must be a same-origin path")
    path = unquote(parsed.path)
    query = parse_qs(parsed.query, keep_blank_values=True)
    query.pop("_ts", None)

    simple_match = re.fullmatch(r"/api/(mr|browse|trait-mr)/plots/([A-Za-z_]+)\.(png|pdf|webp)", path)
    if simple_match:
        module, plot_type, fmt = simple_match.groups()
        if module == "mr":
            args = {
                "plot_type": plot_type,
                "fmt": fmt,
                "dataset_id": _query_value(query, "dataset_id", required=True),
                "significance_mode": _query_value(query, "significance_mode", "none"),
                "significance_threshold": _query_float(query, "significance_threshold"),
                "methods": _query_value(query, "methods", "ALL"),
                "genes": _query_value(query, "genes"),
                "highlight_genes": _query_value(query, "highlight_genes"),
                "width": _query_int(query, "width"),
                "height": _query_int(query, "height"),
            }
            return _plot_job_payload("mr_plot", args, href)
        if module == "browse":
            args = {
                "plot_type": plot_type,
                "fmt": fmt,
                "gene": _query_value(query, "gene", required=True),
                "dataset_id": _query_value(query, "dataset_id", "all"),
                "dataset_ids": _query_value(query, "dataset_ids", ""),
                "significance_mode": _query_value(query, "significance_mode", "none"),
                "significance_threshold": _query_float(query, "significance_threshold"),
                "methods": _query_value(query, "methods", "ALL"),
                "width": _query_int(query, "width"),
                "height": _query_int(query, "height"),
            }
            return _plot_job_payload("browse_plot", args, href)
        args = {
            "plot_type": plot_type,
            "fmt": fmt,
            "dataset_id": _query_value(query, "dataset_id", required=True),
            "iv_strength": _query_value(query, "iv_strength", "-6"),
            "significance_mode": _query_value(query, "significance_mode", "none"),
            "significance_threshold": _query_float(query, "significance_threshold"),
            "methods": _query_value(query, "methods", "ALL"),
            "genes": _query_value(query, "genes"),
            "highlight_genes": _query_value(query, "highlight_genes"),
            "width": _query_int(query, "width"),
            "height": _query_int(query, "height"),
        }
        return _plot_job_payload("trait_mr_plot", args, href)

    gene_match = re.fullmatch(r"/api/gene/([^/]+)/plots/([A-Za-z_]+)\.(png|pdf|webp)", path)
    if gene_match:
        gene, plot_name, fmt = gene_match.groups()
        args = {
            "gene": gene,
            "plot_name": plot_name,
            "fmt": fmt,
            "organ": _query_values(query, "organ"),
            "status": _query_value(query, "status"),
            "celltype": _query_values(query, "celltype"),
        }
        return _plot_job_payload("gene_plot", args, href)

    raise HTTPException(status_code=400, detail="Unsupported plot job href")


def _plot_job_payload(route: str, args: dict[str, Any], source_href: str) -> dict[str, Any]:
    return {
        "route": route,
        "args": args,
        "filename": _plot_job_filename(route, args),
        "source_href": source_href,
        "cache_key": _plot_job_cache_key(route, args),
    }


def _query_value(query: dict[str, list[str]], name: str, default: Any = None, *, required: bool = False) -> Any:
    values = [value for value in query.get(name, []) if value != ""]
    if not values:
        if required:
            raise HTTPException(status_code=400, detail=f"Missing plot parameter: {name}")
        return default
    return values[-1]


def _query_values(query: dict[str, list[str]], name: str) -> Optional[list[str]]:
    values = [value for value in query.get(name, []) if value != ""]
    return values or None


def _query_float(query: dict[str, list[str]], name: str) -> Optional[float]:
    value = _query_value(query, name)
    if value in (None, ""):
        return None
    try:
        return float(value)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid numeric plot parameter: {name}") from exc


def _query_int(query: dict[str, list[str]], name: str) -> Optional[int]:
    value = _query_value(query, name)
    if value in (None, ""):
        return None
    try:
        return int(value)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid integer plot parameter: {name}") from exc


def _plot_job_filename(route: str, args: dict[str, Any]) -> str:
    fmt = str(args.get("fmt") or "png")
    if route == "gene_plot":
        stem = f"gene_{args.get('gene', 'plot')}_{args.get('plot_name', 'plot')}"
    else:
        stem = f"{route}_{args.get('plot_type', 'plot')}"
    safe_stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", stem).strip("_")[:120] or "plot"
    return f"{safe_stem}.{fmt}"


def _plot_job_cache_key(route: str, args: dict[str, Any]) -> str:
    stable_args = {
        key: value
        for key, value in args.items()
        if value not in (None, "", [])
    }
    payload = {"route": route, "args": stable_args}
    if route == "gene_plot":
        payload["atlas_release"] = "NENIA_v1_final_20261203"
        if stable_args.get("plot_name") == "status_compare":
            payload["status_summary"] = "mean"
    return json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)


def _run_plot_render_job(payload: dict[str, Any]) -> JobAssetResult:
    route = str(payload.get("route") or "")
    args = payload.get("args") or {}
    if not isinstance(args, dict):
        raise ValueError("Plot job args must be an object")
    if route == "mr_plot":
        response = mr_plot(**args)
    elif route == "browse_plot":
        response = browse_plot(**args)
    elif route == "trait_mr_plot":
        response = trait_mr_plot(**args)
    elif route == "gene_plot":
        response = gene_plot(**args)
    else:
        raise ValueError(f"Unsupported plot job route: {route}")
    return _response_asset_result(response, payload)


def _response_asset_result(response: Response, payload: dict[str, Any]) -> JobAssetResult:
    body = getattr(response, "body", b"")
    if not isinstance(body, (bytes, bytearray)):
        body = bytes(body)
    return JobAssetResult(
        content=bytes(body),
        filename=str(payload.get("filename") or "plot.bin"),
        media_type=response.media_type or "application/octet-stream",
        metadata={"source_href": str(payload.get("source_href") or "")},
    )


def _serve_static_page(filename: str):
    page_path = static_path / filename
    if filename in {"eqtl.html", "browse.html", "trait-mr.html"} and page_path.exists():
        notice = ("A daily limit applies per IP address. Resets at 00:00 UTC."
                  if LLM_DAILY_IP_LIMIT > 0 else "")
        html = page_path.read_text(encoding="utf-8").replace("<!-- AI_DAILY_QUOTA -->", notice)
        return Response(content=html, media_type="text/html", headers={"Cache-Control": "no-cache"})
    if page_path.exists():
        return FileResponse(page_path)
    raise HTTPException(status_code=404, detail=f"Frontend page not found: {filename}")


def _png_to_webp_bytes(payload: bytes, *, quality: int = 84) -> bytes:
    image = Image.open(io.BytesIO(payload))
    if image.mode not in {"RGB", "RGBA"}:
        image = image.convert("RGBA")
    output = io.BytesIO()
    image.save(output, format="WEBP", quality=quality, method=6)
    return output.getvalue()


def _maybe_webp_payload(payload: bytes, fmt: str) -> bytes:
    return _png_to_webp_bytes(payload) if fmt == "webp" else payload


def _image_payload_as_format(payload: bytes, source_media_type: str, fmt: str) -> bytes:
    if fmt == "pdf":
        if source_media_type == "application/pdf":
            return payload
        return png_to_pdf_bytes(_image_payload_as_png(payload))
    if fmt == "webp":
        if source_media_type == "image/webp":
            return payload
        return _png_to_webp_bytes(_image_payload_as_png(payload))
    if source_media_type == "image/png":
        return payload
    return _image_payload_as_png(payload)


def _image_payload_as_png(payload: bytes) -> bytes:
    image = Image.open(io.BytesIO(payload))
    if image.mode not in {"RGB", "RGBA"}:
        image = image.convert("RGBA")
    output = io.BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def _image_media_type(fmt: str) -> str:
    if fmt == "pdf":
        return "application/pdf"
    if fmt == "webp":
        return "image/webp"
    return "image/png"


@app.get("/api/downloads/{resource_id}")
def download_resource(resource_id: str):
    resource_path = DOWNLOAD_RESOURCES.get(resource_id)
    if resource_path is None:
        raise HTTPException(status_code=404, detail="Download resource not found")
    if not resource_path.exists() or not resource_path.is_file():
        raise HTTPException(status_code=404, detail=f"Download file is not available: {resource_id}")
    return FileResponse(
        resource_path,
        filename=DOWNLOAD_FILENAMES.get(resource_id, resource_path.name),
        media_type="application/octet-stream",
    )


@app.head("/")
@app.get("/")
def serve_frontend():
    return _serve_static_page("index.html")


@app.head("/eqtl")
@app.head("/eqtl/")
@app.get("/eqtl")
@app.get("/eqtl/")
def serve_eqtl_workspace():
    return _serve_static_page("eqtl.html")


@app.head("/browse")
@app.head("/browse/")
@app.get("/browse")
@app.get("/browse/")
def serve_browse_workspace():
    return _serve_static_page("browse.html")


@app.head("/about")
@app.head("/about/")
@app.get("/about")
@app.get("/about/")
def serve_about_page():
    return _serve_static_page("about.html")


@app.head("/download")
@app.head("/download/")
@app.get("/download")
@app.get("/download/")
def serve_download_page():
    return _serve_static_page("download.html")


@app.head("/help")
@app.head("/help/")
@app.get("/help")
@app.get("/help/")
def serve_help_page():
    return _serve_static_page("help.html")


@app.head("/trait-mr")
@app.head("/trait-mr/")
@app.get("/trait-mr")
@app.get("/trait-mr/")
def serve_trait_mr_page():
    return _serve_static_page("trait-mr.html")


@app.head("/health")
@app.get("/health")
def health():
    atlas = _atlas()
    obs = atlas.get_obs_frame()
    status_column = resolve_status_source_column(obs.columns)
    status_options = []
    if status_column:
        status_options = sorted(_obs_string_series(obs, status_column).dropna().unique().tolist())
    return {
        "status": "ok",
        "n_cells": len(obs),
        "status_source_column_available": bool(status_column),
        "status_option_count": len(status_options),
    }


@app.get("/api/mr/datasets")
def list_mr_datasets():
    return {"datasets": _catalog().list_datasets()}


@app.get("/api/mr/methods")
def list_mr_methods():
    return {"methods": _catalog().available_methods()}


@app.get("/api/trait-mr/datasets")
def list_trait_mr_datasets():
    return {"datasets": _trait_catalog().list_datasets()}


@app.get("/api/trait-mr/methods")
def list_trait_mr_methods():
    return {"methods": _trait_catalog().available_methods()}


@app.post("/api/mr/query")
def query_mr_table(request: MRQueryRequest):
    try:
        return _run_mr_query(request)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/mr/query-async")
def start_mr_query_job(request: MRQueryRequest):
    return _start_query_job("mr_query", request)


@app.post("/api/browse/query")
def query_browse_table(request: BrowseMRQueryRequest):
    try:
        return _run_browse_query(request)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/browse/query-async")
def start_browse_query_job(request: BrowseMRQueryRequest):
    return _start_query_job("browse_query", request)


@app.post("/api/trait-mr/query")
def query_trait_mr_table(request: TraitMRQueryRequest):
    try:
        return _run_trait_mr_query(request)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/trait-mr/query-async")
def start_trait_mr_query_job(request: TraitMRQueryRequest):
    return _start_query_job("trait_mr_query", request)


@app.get("/api/query-jobs/{job_id}")
def get_query_job(job_id: str):
    return _query_job_payload(job_id)


def _json_safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    return MRCatalog._sanitize_value(value)


@app.get("/api/query-jobs/{job_id}/result")
def get_query_job_result(job_id: str):
    try:
        payload = _job_store().read_result(job_id)
    except JobNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except JobResultNotReady as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return JSONResponse(
        _json_safe(payload),
        headers={"Cache-Control": "private, max-age=86400, immutable"},
    )


@app.post("/api/plot-jobs")
def start_plot_render_job(request: PlotJobRequest):
    return _start_plot_job(request)


@app.get("/api/plot-jobs/{job_id}")
def get_plot_render_job(job_id: str):
    return _query_job_payload(job_id)


@app.get("/api/plot-jobs/{job_id}/asset")
def get_plot_render_job_asset(job_id: str, fmt: Optional[str] = Query(None)):
    try:
        content, media_type, _filename = _job_store().read_asset_result(job_id)
    except JobNotFound as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except JobResultNotReady as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if fmt:
        if fmt not in {"png", "pdf", "webp"}:
            raise HTTPException(status_code=404, detail=f"Unsupported plot format: {fmt}")
        content = _image_payload_as_format(content, media_type, fmt)
        media_type = _image_media_type(fmt)
    return Response(content=content, media_type=media_type, headers={"Cache-Control": "private, max-age=86400"})


def _run_mr_query(request: MRQueryRequest) -> dict:
    payload = _catalog().query_dataset(
        request.dataset_id,
        request.significance_mode,
        request.significance_threshold,
        request.methods,
    )
    payload["forest_plot_href"] = _mr_plot_href("forest", request)
    payload["volcano_plot_href"] = _mr_plot_href("volcano", request)
    payload["heatmap_plot_href"] = _mr_plot_href("heatmap", request)
    payload["robustness_plot_href"] = payload["heatmap_plot_href"]
    payload["excel_href"] = f"/api/mr/export.xlsx?{_mr_query_string(request)}"
    payload["csv_href"] = f"/api/mr/export.csv?{_mr_query_string(request)}"
    return payload


def _run_browse_query(request: BrowseMRQueryRequest) -> dict:
    payload = _catalog().query_gene_across_datasets(
        request.gene,
        _browse_dataset_scope(request.dataset_id, request.dataset_ids),
        request.significance_mode,
        request.significance_threshold,
        request.methods,
    )
    payload["forest_plot_href"] = _browse_plot_href("forest", request)
    payload["heatmap_plot_href"] = _browse_plot_href("heatmap", request)
    payload["excel_href"] = f"/api/browse/export.xlsx?{_browse_query_string(request)}"
    payload["csv_href"] = f"/api/browse/export.csv?{_browse_query_string(request)}"
    return payload


def _run_trait_mr_query(request: TraitMRQueryRequest) -> dict:
    payload = _trait_catalog().query_dataset(
        request.dataset_id,
        request.significance_mode,
        request.significance_threshold,
        request.methods,
        iv_strength=request.iv_strength,
    )
    payload["forest_plot_href"] = _trait_mr_plot_href("forest", request)
    payload["volcano_plot_href"] = _trait_mr_plot_href("volcano", request)
    payload["heatmap_plot_href"] = _trait_mr_plot_href("heatmap", request)
    payload["robustness_plot_href"] = payload["heatmap_plot_href"]
    payload["excel_href"] = f"/api/trait-mr/export.xlsx?{_trait_mr_query_string(request)}"
    payload["csv_href"] = f"/api/trait-mr/export.csv?{_trait_mr_query_string(request)}"
    return payload


@app.get("/api/mr/plots/{plot_type}.{fmt}")
def mr_plot(
    plot_type: str,
    fmt: str,
    dataset_id: str = Query(...),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
    genes: Optional[str] = Query(None),
    highlight_genes: Optional[str] = Query(None),
    width: Optional[int] = Query(None),
    height: Optional[int] = Query(None),
):
    if fmt not in {"png", "pdf", "webp"}:
        raise HTTPException(status_code=404, detail=f"Unsupported plot format: {fmt}")

    if plot_type == "forest":
        query = _catalog().query_dataset(
            dataset_id,
            "none",
            None,
            methods.split(","),
        )
        frame = pd.DataFrame(query["rows"])
        selected_genes = [gene.strip() for gene in (genes or "").split(",") if gene.strip()]
        renderer = render_mr_forest_pdf if fmt == "pdf" else render_mr_forest_png
        payload = renderer(frame, width=width or 1800, height=height or 1300, genes=selected_genes or None)
    elif plot_type == "volcano":
        query = _catalog().query_dataset(
            dataset_id,
            significance_mode,
            significance_threshold,
            methods.split(","),
        )
        frame = pd.DataFrame(query["rows"])
        highlighted = [gene.strip() for gene in (highlight_genes or "").split(",") if gene.strip()]
        renderer = render_mr_volcano_pdf if fmt == "pdf" else render_mr_volcano_png
        payload = renderer(frame, width=width or 1800, height=height or 1300, highlight_genes=highlighted or None)
    elif plot_type in {"heatmap", "robustness"}:
        query = _catalog().query_dataset(
            dataset_id,
            significance_mode,
            significance_threshold,
            methods.split(","),
        )
        frame = pd.DataFrame(query["rows"])
        selected_genes = [gene.strip() for gene in (genes or "").split(",") if gene.strip()]
        if plot_type == "robustness" and fmt in {"png", "webp"} and not selected_genes:
            payload = render_mr_robustness_png(frame, width=width or 1200, height=height or 900)
        else:
            renderer = render_mr_heatmap_pdf if fmt == "pdf" else render_mr_heatmap_png
            payload = renderer(frame, width=width or 1200, height=height or 900, genes=selected_genes or None)
    else:
        raise HTTPException(status_code=404, detail=f"Unknown plot type: {plot_type}")
    payload = _maybe_webp_payload(payload, fmt)
    media_type = _image_media_type(fmt)
    return Response(content=payload, media_type=media_type)


@app.get("/api/browse/plots/{plot_type}.{fmt}")
def browse_plot(
    plot_type: str,
    fmt: str,
    gene: str = Query(...),
    dataset_id: str = Query("all"),
    dataset_ids: str = Query(""),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
    width: Optional[int] = Query(None),
    height: Optional[int] = Query(None),
):
    if fmt not in {"png", "pdf", "webp"}:
        raise HTTPException(status_code=404, detail=f"Unsupported plot format: {fmt}")

    query = _catalog().query_gene_across_datasets(
        gene,
        _browse_dataset_scope(dataset_id, dataset_ids.split(",") if dataset_ids else []),
        significance_mode,
        significance_threshold,
        methods.split(","),
    )
    frame = _browse_plot_frame(pd.DataFrame(query["rows"]))
    plot_labels = _browse_plot_labels(frame)
    plot_limit = max(len(plot_labels), 1)

    if plot_type == "forest":
        renderer = render_mr_forest_pdf if fmt == "pdf" else render_mr_forest_png
        payload = renderer(frame, width=width or 1800, height=height or 1300, genes=plot_labels, limit=plot_limit)
    elif plot_type in {"heatmap", "robustness"}:
        renderer = render_mr_heatmap_pdf if fmt == "pdf" else render_mr_heatmap_png
        payload = renderer(frame, width=width or 1600, height=height or 1180, genes=plot_labels, limit=plot_limit)
    else:
        raise HTTPException(status_code=404, detail=f"Unknown plot type: {plot_type}")
    payload = _maybe_webp_payload(payload, fmt)
    media_type = _image_media_type(fmt)
    return Response(content=payload, media_type=media_type)


@app.get("/api/trait-mr/plots/{plot_type}.{fmt}")
def trait_mr_plot(
    plot_type: str,
    fmt: str,
    dataset_id: str = Query(...),
    iv_strength: str = Query("-6"),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
    genes: Optional[str] = Query(None),
    highlight_genes: Optional[str] = Query(None),
    width: Optional[int] = Query(None),
    height: Optional[int] = Query(None),
):
    if fmt not in {"png", "pdf", "webp"}:
        raise HTTPException(status_code=404, detail=f"Unsupported plot format: {fmt}")

    query = _trait_catalog().query_dataset(
        dataset_id,
        significance_mode if plot_type != "forest" else "none",
        significance_threshold if plot_type != "forest" else None,
        methods.split(","),
        iv_strength=iv_strength,
    )
    frame = pd.DataFrame(query["rows"])

    if plot_type == "forest":
        selected = [gene.strip() for gene in (genes or "").split(",") if gene.strip()]
        renderer = render_trait_mr_forest_pdf if fmt == "pdf" else render_trait_mr_forest_png
        payload = renderer(frame, width=width or 1800, height=height or 1300, genes=selected or None)
    elif plot_type == "volcano":
        highlighted = [gene.strip() for gene in (highlight_genes or "").split(",") if gene.strip()]
        renderer = render_mr_volcano_pdf if fmt == "pdf" else render_mr_volcano_png
        payload = renderer(frame, width=width or 1800, height=height or 1300, highlight_genes=highlighted or None)
    elif plot_type in {"heatmap", "robustness"}:
        selected = [gene.strip() for gene in (genes or "").split(",") if gene.strip()]
        if plot_type == "robustness" and fmt == "png" and not selected:
            payload = render_mr_robustness_png(frame, width=width or 1200, height=height or 900)
        else:
            renderer = render_mr_heatmap_pdf if fmt == "pdf" else render_mr_heatmap_png
            payload = renderer(frame, width=width or 1200, height=height or 900, genes=selected or None)
    else:
        raise HTTPException(status_code=404, detail=f"Unknown plot type: {plot_type}")
    payload = _maybe_webp_payload(payload, fmt)
    media_type = _image_media_type(fmt)
    return Response(content=payload, media_type=media_type)


@app.get("/api/mr/export.xlsx")
def export_mr_excel(
    dataset_id: str = Query(...),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
):
    query = _catalog().query_dataset(
        dataset_id,
        significance_mode,
        significance_threshold,
        methods.split(","),
    )
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "MR Results"
    rows = query["rows"]
    headers = list(rows[0].keys()) if rows else ["gene"]
    sheet.append(headers)
    for row in rows:
        sheet.append([row.get(header) for header in headers])
    buffer = io.BytesIO()
    workbook.save(buffer)
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="mr_results.xlsx"'},
    )


@app.get("/api/mr/export.csv")
def export_mr_csv(
    dataset_id: str = Query(...),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
):
    query = _catalog().query_dataset(
        dataset_id,
        significance_mode,
        significance_threshold,
        methods.split(","),
    )
    rows = query["rows"]
    frame = pd.DataFrame(rows)
    payload = frame.to_csv(index=False)
    return Response(
        content=payload,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="mr_results.csv"'},
    )


@app.get("/api/browse/export.xlsx")
def export_browse_excel(
    gene: str = Query(...),
    dataset_id: str = Query("all"),
    dataset_ids: str = Query(""),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
):
    query = _catalog().query_gene_across_datasets(
        gene,
        _browse_dataset_scope(dataset_id, dataset_ids.split(",") if dataset_ids else []),
        significance_mode,
        significance_threshold,
        methods.split(","),
    )
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Browse MR Results"
    rows = query["rows"]
    headers = list(rows[0].keys()) if rows else ["dataset_id", "gene"]
    sheet.append(headers)
    for row in rows:
        sheet.append([row.get(header) for header in headers])
    buffer = io.BytesIO()
    workbook.save(buffer)
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="browse_mr_results.xlsx"'},
    )


@app.get("/api/browse/export.csv")
def export_browse_csv(
    gene: str = Query(...),
    dataset_id: str = Query("all"),
    dataset_ids: str = Query(""),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
):
    query = _catalog().query_gene_across_datasets(
        gene,
        _browse_dataset_scope(dataset_id, dataset_ids.split(",") if dataset_ids else []),
        significance_mode,
        significance_threshold,
        methods.split(","),
    )
    payload = pd.DataFrame(query["rows"]).to_csv(index=False)
    return Response(
        content=payload,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="browse_mr_results.csv"'},
    )


@app.get("/api/trait-mr/export.xlsx")
def export_trait_mr_excel(
    dataset_id: str = Query(...),
    iv_strength: str = Query("-6"),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
):
    query = _trait_catalog().query_dataset(
        dataset_id,
        significance_mode,
        significance_threshold,
        methods.split(","),
        iv_strength=iv_strength,
    )
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Trait MR Results"
    rows = query["rows"]
    headers = list(rows[0].keys()) if rows else ["direction"]
    sheet.append(headers)
    for row in rows:
        sheet.append([row.get(header) for header in headers])
    buffer = io.BytesIO()
    workbook.save(buffer)
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="trait_mr_results.xlsx"'},
    )


@app.get("/api/trait-mr/export.csv")
def export_trait_mr_csv(
    dataset_id: str = Query(...),
    iv_strength: str = Query("-6"),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
):
    query = _trait_catalog().query_dataset(
        dataset_id,
        significance_mode,
        significance_threshold,
        methods.split(","),
        iv_strength=iv_strength,
    )
    rows = query["rows"]
    frame = pd.DataFrame(rows)
    payload = frame.to_csv(index=False)
    return Response(
        content=payload,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="trait_mr_results.csv"'},
    )


@app.get("/api/mr/export.md")
def export_mr_ai_markdown(
    dataset_id: str = Query(...),
    gene: str = Query(...),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
    organ: Optional[List[str]] = Query(None),
    status: Optional[str] = Query(None),
    celltype: Optional[List[str]] = Query(None),
):
    markdown = _build_mr_ai_markdown(
        dataset_id=dataset_id,
        gene=gene,
        significance_mode=significance_mode,
        significance_threshold=significance_threshold,
        methods=methods,
        organ=organ,
        status=status,
        celltype=celltype,
    )
    return _markdown_response(markdown, f"NENIA_eqtl_single_cell_{_safe_download_token(gene)}.md")


@app.get("/api/browse/export.md")
def export_browse_ai_markdown(
    gene: str = Query(...),
    dataset_id: str = Query("all"),
    dataset_ids: str = Query(""),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
    organ: Optional[List[str]] = Query(None),
    status: Optional[str] = Query(None),
    celltype: Optional[List[str]] = Query(None),
):
    markdown = _build_browse_ai_markdown(
        gene=gene,
        dataset_id=dataset_id,
        dataset_ids=dataset_ids,
        significance_mode=significance_mode,
        significance_threshold=significance_threshold,
        methods=methods,
        organ=organ,
        status=status,
        celltype=celltype,
    )
    return _markdown_response(markdown, f"NENIA_gene_browse_{_safe_download_token(gene)}.md")


@app.get("/api/trait-mr/export.md")
def export_trait_mr_ai_markdown(
    dataset_id: str = Query(...),
    iv_strength: str = Query("-6"),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
):
    markdown, report_scope = _build_trait_mr_ai_markdown(
        dataset_id=dataset_id,
        iv_strength=iv_strength,
        significance_mode=significance_mode,
        significance_threshold=significance_threshold,
        methods=methods,
    )
    return _markdown_response(markdown, f"NENIA_bidirectional_mr_{_safe_download_token(report_scope)}.md")


@app.post("/api/ai-chat")
def ai_chat(payload: AIChatRequest, request: FastAPIRequest):
    _validate_follow_up_messages(payload.messages)
    _chat_settings()
    context_markdown = _build_ai_chat_context(payload.module, payload.params)
    remaining = _consume_ai_chat_quota(request)
    try:
        result = _call_chat_completion(context_markdown, payload.messages)
    except Exception:
        _refund_ai_chat_quota(request)
        raise
    return {
        "message": result["message"],
        "model": result["model"],
        "module": payload.module,
        "remaining": remaining,
        "daily_limit": LLM_DAILY_IP_LIMIT,
    }


@app.get("/api/gene/{gene}/context")
def gene_context(gene: str, dataset_id: str = Query(...)):
    atlas = _atlas()
    obs = atlas.get_obs_frame()
    celltype_column = resolve_celltype_source_column(obs.columns)
    status_column = resolve_status_source_column(obs.columns)
    status_series = _obs_string_series(obs, status_column)
    celltype_series = normalize_celltype_series(_obs_string_series(obs, celltype_column))
    gene_available = atlas.lookup_gene(gene) is not None
    return {
        "gene": gene,
        "dataset_id": dataset_id,
        "gene_available": gene_available,
        "message": "" if gene_available else "Single-cell atlas does not contain this gene.",
        "default_organ": default_organ_for_dataset(dataset_id),
        "organ_options": sorted(obs["organ"].dropna().unique().tolist()) if gene_available else [],
        "status_options": sorted(status_series.dropna().unique().tolist()) if gene_available else [],
        "celltype_options": sorted(celltype_series.dropna().unique().tolist()) if gene_available else [],
        "celltype_source_column": celltype_column,
        "status_source_column": status_column,
    }


@app.get("/api/gene/{gene}/literature")
def gene_literature(gene: str):
    return _get_gene_literature(gene)


@app.get("/api/gene/{gene}/plots/{plot_name}.{fmt}")
def gene_plot(
    gene: str,
    plot_name: str,
    fmt: str,
    organ: Optional[List[str]] = Query(None),
    status: Optional[str] = Query(None),
    celltype: Optional[List[str]] = Query(None),
):
    if fmt not in {"png", "pdf", "webp"}:
        raise HTTPException(status_code=404, detail=f"Unsupported plot format: {fmt}")
    atlas = _atlas()
    frame = _build_gene_plot_frame(atlas, gene)
    organ_values = organ or ["ALL"]
    celltype_values = celltype or []
    payload = _render_gene_plot_cached(
        frame,
        gene,
        plot_name,
        fmt,
        organ=organ_values,
        status=status,
        celltype=celltype_values,
    )
    media_type = _image_media_type(fmt)
    return Response(content=payload, media_type=media_type)


@app.get("/api/gene/{gene}/export.png")
def export_gene_canvas_png(
    gene: str,
    organ: Optional[List[str]] = Query(None),
    status: Optional[str] = Query(None),
    celltype: Optional[List[str]] = Query(None),
):
    payload = _build_gene_canvas_cached(gene, "png", organ or ["ALL"], status, celltype or [])
    return Response(content=payload, media_type="image/png")


@app.get("/api/gene/{gene}/export.pdf")
def export_gene_canvas_pdf(
    gene: str,
    organ: Optional[List[str]] = Query(None),
    status: Optional[str] = Query(None),
    celltype: Optional[List[str]] = Query(None),
):
    pdf_payload = _build_gene_canvas_cached(gene, "pdf", organ or ["ALL"], status, celltype or [])
    return Response(content=pdf_payload, media_type="application/pdf")


def _build_gene_plot_frame(atlas: AtlasStore, gene: str) -> pd.DataFrame:
    obs = atlas.get_obs_frame()
    celltype_column = resolve_celltype_source_column(obs.columns)
    status_column = resolve_status_source_column(obs.columns)
    return atlas.get_gene_plot_frame(
        gene,
        status_column=status_column or "status",
        celltype_column=celltype_column,
    )


def _get_gene_literature(gene: str) -> dict:
    normalized_gene = str(gene).strip().upper()
    if not normalized_gene:
        raise HTTPException(status_code=400, detail="Gene is required")
    cached = _read_gene_literature_cache(normalized_gene)
    if cached is not None:
        return cached

    query = f"Neuroendocrine AND {normalized_gene}"
    pubmed_url = "https://pubmed.ncbi.nlm.nih.gov/?" + urlencode({"term": query})
    payload = {
        "gene": normalized_gene,
        "query": query,
        "count": None,
        "pubmed_url": pubmed_url,
        "articles": [],
        "source": "PubMed",
        "error": "",
    }
    try:
        payload.update(_fetch_pubmed_literature(query))
    except Exception as exc:
        logger.warning("PubMed literature lookup failed for %s: %s", normalized_gene, exc)
        try:
            payload.update(_fetch_europe_pmc_literature(query, normalized_gene))
        except Exception as fallback_exc:
            logger.warning("Europe PMC literature lookup failed for %s: %s", normalized_gene, fallback_exc)
            try:
                payload.update(_fetch_crossref_literature(query, normalized_gene))
            except Exception as crossref_exc:
                logger.warning("Crossref literature lookup failed for %s: %s", normalized_gene, crossref_exc)
                payload["source"] = "Manual search"
                payload["error"] = "Automated lookup could not be completed from this server. Open the search link to review records manually."

    _write_gene_literature_cache(normalized_gene, payload)
    return payload


def _fetch_pubmed_literature(query: str) -> dict:
    search_params = urlencode(
        {
            "db": "pubmed",
            "term": query,
            "retmode": "json",
            "retmax": "8",
            "sort": "relevance",
        }
    )
    search_payload = _fetch_literature_json(
        f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?{search_params}"
    )
    search_result = search_payload.get("esearchresult", {})
    ids = [str(pmid) for pmid in search_result.get("idlist", []) if str(pmid)]
    count = int(search_result.get("count") or 0)
    articles: list[dict] = []
    if ids:
        summary_params = urlencode(
            {
                "db": "pubmed",
                "id": ",".join(ids),
                "retmode": "json",
            }
        )
        summary_payload = _fetch_literature_json(
            f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?{summary_params}"
        )
        result = summary_payload.get("result", {})
        articles = [
            _parse_pubmed_article(result.get(pmid) or {})
            for pmid in ids
            if _parse_pubmed_article(result.get(pmid) or {})
        ]
    return {
        "count": count,
        "source": "PubMed",
        "articles": articles,
    }


def _read_gene_literature_cache(gene: str) -> Optional[dict]:
    with _gene_literature_cache_lock:
        if gene not in _gene_literature_cache:
            return None
        cached = _gene_literature_cache.pop(gene)
        _gene_literature_cache[gene] = cached
        return cached


def _write_gene_literature_cache(gene: str, payload: dict) -> None:
    with _gene_literature_cache_lock:
        _gene_literature_cache[gene] = payload
        while len(_gene_literature_cache) > GENE_LITERATURE_CACHE_LIMIT:
            _gene_literature_cache.popitem(last=False)


def _fetch_europe_pmc_literature(query: str, gene: str) -> dict:
    params = urlencode(
        {
            "query": query,
            "format": "json",
            "pageSize": "25",
            "resultType": "core",
        }
    )
    payload = _fetch_literature_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?{params}")
    results = payload.get("resultList", {}).get("result", [])
    filtered_results = _filter_literature_items_for_gene_and_nen(results, gene)
    return {
        "count": len(filtered_results),
        "source": "Europe PMC",
        "articles": [_parse_europe_pmc_article(item) for item in filtered_results[:8] if _parse_europe_pmc_article(item)],
    }


def _fetch_crossref_literature(query: str, gene: str) -> dict:
    params = urlencode(
        {
            "query": query,
            "rows": "25",
            "select": "DOI,title,abstract,container-title,published-print,published-online,issued,URL,author",
        }
    )
    payload = _fetch_literature_json(f"https://api.crossref.org/works?{params}")
    message = payload.get("message", {})
    items = message.get("items", [])
    filtered_items = _filter_literature_items_for_gene_and_nen(items, gene)
    return {
        "count": len(filtered_items),
        "source": "Crossref",
        "articles": [_parse_crossref_article(item) for item in filtered_items[:8] if _parse_crossref_article(item)],
    }


def _fetch_literature_json(url: str) -> dict:
    request = Request(url, headers={"User-Agent": "NENIA/0.1 (literature-lookup)"})
    try:
        with urlopen(request, timeout=LITERATURE_TIMEOUT_SECONDS) as response:
            return json.loads(response.read().decode("utf-8"))
    except (TimeoutError, URLError, OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Literature request failed: {exc}") from exc


def _parse_pubmed_article(item: dict) -> Optional[dict]:
    pmid = str(item.get("uid") or "").strip()
    title = _clean_literature_text(item.get("title") or "")
    if not title:
        return None
    doi = ""
    article_ids = item.get("articleids") or []
    if isinstance(article_ids, list):
        for article_id in article_ids:
            if isinstance(article_id, dict) and str(article_id.get("idtype") or "").lower() == "doi":
                doi = str(article_id.get("value") or "").strip()
                break
    return {
        "pmid": pmid,
        "pmcid": "",
        "doi": doi,
        "title": title,
        "journal": str(item.get("fulljournalname") or item.get("source") or "").strip(),
        "year": _extract_year(str(item.get("pubdate") or item.get("epubdate") or "")),
        "authors": _parse_pubmed_authors(item.get("authors") or [])[:3],
        "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else (f"https://doi.org/{doi}" if doi else ""),
        "source": "PubMed",
    }


def _parse_europe_pmc_article(item: dict) -> Optional[dict]:
    title = _clean_literature_text(item.get("title") or "")
    if not title:
        return None
    doi = str(item.get("doi") or "").strip()
    pmid = str(item.get("pmid") or "").strip()
    pmcid = str(item.get("pmcid") or "").strip()
    journal_info = item.get("journalInfo") or {}
    journal_obj = journal_info.get("journal") or {}
    journal = str(journal_obj.get("title") or item.get("journalTitle") or "").strip()
    pubdate = str(item.get("firstPublicationDate") or item.get("pubYear") or "")
    url = _first_fulltext_url(item) or (f"https://doi.org/{doi}" if doi else "")
    if not url and pmid:
        url = f"https://europepmc.org/article/MED/{pmid}"
    return {
        "pmid": pmid,
        "pmcid": pmcid,
        "doi": doi,
        "title": title,
        "journal": journal,
        "year": _extract_year(pubdate),
        "authors": _split_europe_authors(item.get("authorString", ""))[:3],
        "url": url,
        "source": "Europe PMC",
    }


def _parse_crossref_article(item: dict) -> Optional[dict]:
    title = _clean_literature_text(_first_value(item.get("title", [])))
    if not title:
        return None
    doi = str(item.get("DOI") or "").strip()
    return {
        "pmid": "",
        "pmcid": "",
        "doi": doi,
        "title": title,
        "journal": _first_value(item.get("container-title", [])),
        "year": _extract_crossref_year(item),
        "authors": _parse_crossref_authors(item.get("author", []))[:3],
        "url": str(item.get("URL") or "").strip() or (f"https://doi.org/{doi}" if doi else ""),
        "source": "Crossref",
    }


def _filter_literature_items_for_gene_and_nen(items: list[dict], gene: str) -> list[dict]:
    gene_patterns = _gene_match_patterns(gene)
    nen_patterns = _nen_match_patterns()
    if not gene_patterns:
        return items
    filtered = []
    for item in items:
        text = _literature_title_abstract_text(item)
        if any(pattern.search(text) for pattern in gene_patterns) and any(pattern.search(text) for pattern in nen_patterns):
            filtered.append(item)
    return filtered


def _gene_match_patterns(gene: str) -> list[re.Pattern]:
    normalized = str(gene).strip().upper()
    if not normalized:
        return []
    variants = {normalized}
    match = re.match(r"^([A-Z]+)([0-9]+[A-Z0-9]*)$", normalized)
    if match:
        variants.add(f"{match.group(1)}-{match.group(2)}")
    return [re.compile(r"(?<![A-Z0-9])" + re.escape(variant) + r"(?![A-Z0-9])", re.IGNORECASE) for variant in variants]


def _nen_match_patterns() -> list[re.Pattern]:
    terms = [
        r"NENs?",
        r"neuroendocrine",
        r"neuro-endocrine",
    ]
    return [re.compile(r"(?<![A-Z0-9])" + term + r"(?![A-Z0-9])", re.IGNORECASE) for term in terms]


def _literature_title_abstract_text(item: dict) -> str:
    values = [
        item.get("title"),
        item.get("abstractText"),
        _first_value(item.get("title", [])),
        item.get("abstract"),
    ]
    return _clean_literature_text(" ".join(str(value or "") for value in values))


def _clean_literature_text(text: str) -> str:
    raw = unescape(str(text))
    no_tags = re.sub(r"<[^>]+>", " ", raw)
    return " ".join(no_tags.split())


def _first_fulltext_url(item: dict) -> str:
    full_text = item.get("fullTextUrlList", {}).get("fullTextUrl", [])
    if isinstance(full_text, dict):
        full_text = [full_text]
    if not isinstance(full_text, list):
        return ""
    for entry in full_text:
        if isinstance(entry, dict) and entry.get("url"):
            return str(entry.get("url")).strip()
    return ""


def _first_value(values: object) -> str:
    if isinstance(values, list) and values:
        return str(values[0]).strip()
    return ""


def _split_europe_authors(author_string: str) -> list[str]:
    if not author_string:
        return []
    return [part.strip() for part in str(author_string).split(",") if part.strip()]


def _parse_crossref_authors(raw_authors: object) -> list[str]:
    if not isinstance(raw_authors, list):
        return []
    names = []
    for item in raw_authors:
        if not isinstance(item, dict):
            continue
        given = str(item.get("given") or "").strip()
        family = str(item.get("family") or "").strip()
        name = " ".join(part for part in [given, family] if part)
        if name:
            names.append(name)
    return names


def _parse_pubmed_authors(raw_authors: object) -> list[str]:
    if not isinstance(raw_authors, list):
        return []
    names = []
    for item in raw_authors:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        if name:
            names.append(name)
    return names


def _extract_year(value: str) -> str:
    text = str(value or "")
    match = re.search(r"\b(19|20)\d{2}\b", text)
    return match.group(0) if match else ""


def _extract_crossref_year(item: dict) -> str:
    for field in ("published-print", "published-online", "issued"):
        parts = item.get(field, {}).get("date-parts", [])
        if parts and parts[0]:
            return str(parts[0][0])
    return ""


def _safe_int(value: object) -> int:
    try:
        return int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return 0


def _obs_string_series(obs: pd.DataFrame, column: Optional[str]) -> pd.Series:
    if column and column in obs.columns:
        return obs[column].fillna("Unknown").astype(str)
    if column:
        lowered = {str(name).strip().lower(): name for name in obs.columns}
        actual = lowered.get(str(column).strip().lower())
        if actual is not None:
            return obs[actual].fillna("Unknown").astype(str)
    return pd.Series(["Unknown"] * len(obs), index=obs.index, dtype="object")


def _normalize_multi_filter(values: Optional[Sequence[str]], any_token: str = "ALL") -> List[str]:
    if not values:
        return []
    normalized = []
    for value in values:
        if value in (None, "", any_token):
            continue
        normalized.append(str(value))
    return normalized


def _build_mask(
    frame: pd.DataFrame,
    organ: Sequence[str],
    status: Optional[str],
    celltype: Sequence[str],
    ignore: Optional[set[str]] = None,
) -> pd.Series:
    ignore = ignore or set()
    mask = pd.Series([True] * len(frame), index=frame.index)
    organ_values = _normalize_multi_filter(organ)
    celltype_values = _normalize_multi_filter(celltype)
    if "organ" not in ignore and organ_values:
        mask &= frame["organ"].isin(organ_values)
    if "status" not in ignore and status:
        mask &= frame["status"] == status
    if "celltype" not in ignore and celltype_values:
        celltype_values = [normalize_celltype_label(value) for value in celltype_values]
        mask &= frame["celltype"].isin(celltype_values)
    return mask


def _plot_categories(frame: pd.DataFrame, plot_name: str) -> pd.Series:
    if plot_name in {"organ", "status", "celltype"}:
        return frame[plot_name]
    raise HTTPException(status_code=404, detail=f"Unknown plot name: {plot_name}")


def _build_gene_canvas(
    gene: str,
    organ: Sequence[str],
    status: Optional[str],
    celltype: Sequence[str],
) -> bytes:
    frame = _build_gene_plot_frame(_atlas(), gene)
    tiles = [
        (
            "Feature Plot",
            _render_gene_plot(frame, gene, "feature", "png", organ=organ, status=status, celltype=celltype),
        ),
        (
            "Expression Density",
            _render_gene_plot(frame, gene, "density", "png", organ=organ, status=status, celltype=celltype),
        ),
        ("Organ View", _render_gene_plot(frame, gene, "organ", "png", organ=organ, status=status, celltype=celltype)),
        ("Status View", _render_gene_plot(frame, gene, "status", "png", organ=organ, status=status, celltype=celltype)),
        ("Celltype View", _render_gene_plot(frame, gene, "celltype", "png", organ=organ, status=status, celltype=celltype)),
        (
            "Status Comparison",
            _render_gene_plot(frame, gene, "status_compare", "png", organ=organ, status=status, celltype=celltype),
        ),
    ]
    return compose_dashboard_png(tiles, width=1920, height=1320, columns=3)


def _normalize_filter_key(values: Sequence[str], *, any_token: str = "ALL") -> tuple[str, ...]:
    normalized = []
    for value in values:
        token = str(value).strip()
        if not token or token == any_token:
            continue
        normalized.append(token)
    return tuple(sorted(normalized))


def _gene_plot_cache_key(
    gene: str,
    plot_name: str,
    fmt: str,
    *,
    organ: Sequence[str],
    status: Optional[str],
    celltype: Sequence[str],
) -> tuple:
    return (
        str(H5AD_PATH),
        gene.upper().strip(),
        plot_name,
        fmt,
        _normalize_filter_key(organ),
        str(status or ""),
        _normalize_filter_key([normalize_celltype_label(value) for value in celltype], any_token=""),
    )


def _cache_get(cache_key: tuple) -> Optional[bytes]:
    with _gene_plot_cache_lock:
        if cache_key not in _gene_plot_cache:
            return None
        payload = _gene_plot_cache.pop(cache_key)
        _gene_plot_cache[cache_key] = payload
        return payload


def _cache_set(cache_key: tuple, payload: bytes) -> bytes:
    with _gene_plot_cache_lock:
        _gene_plot_cache[cache_key] = payload
        while len(_gene_plot_cache) > GENE_PLOT_CACHE_LIMIT:
            _gene_plot_cache.popitem(last=False)
    return payload


def _render_gene_plot_cached(
    frame: pd.DataFrame,
    gene: str,
    plot_name: str,
    fmt: str,
    *,
    organ: Sequence[str],
    status: Optional[str],
    celltype: Sequence[str],
) -> bytes:
    cache_key = _gene_plot_cache_key(
        gene,
        plot_name,
        fmt,
        organ=organ,
        status=status,
        celltype=celltype,
    )
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached
    payload = _render_gene_plot(frame, gene, plot_name, fmt, organ=organ, status=status, celltype=celltype)
    return _cache_set(cache_key, payload)


def _build_gene_canvas_cached(
    gene: str,
    fmt: str,
    organ: Sequence[str],
    status: Optional[str],
    celltype: Sequence[str],
) -> bytes:
    cache_key = _gene_plot_cache_key(
        gene,
        "gene_canvas",
        fmt,
        organ=organ,
        status=status,
        celltype=celltype,
    )
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached
    png_payload = _build_gene_canvas(gene, organ, status, celltype)
    payload = png_payload if fmt == "png" else png_to_pdf_bytes(png_payload)
    return _cache_set(cache_key, payload)


def _render_gene_plot(
    frame: pd.DataFrame,
    gene: str,
    plot_name: str,
    fmt: str,
    *,
    organ: Sequence[str],
    status: Optional[str],
    celltype: Sequence[str],
) -> bytes:
    render_fmt = "pdf" if fmt == "pdf" else "png"
    if plot_name == "feature":
        mask = _build_mask(frame, organ, status, celltype)
        payload = render_single_cell_feature_figure(frame.loc[mask].copy(), gene=gene, fmt=render_fmt)
    elif plot_name == "density":
        mask = _build_mask(frame, organ, status, celltype)
        payload = render_single_cell_density_figure(frame.loc[mask].copy(), gene=gene, fmt=render_fmt)
    elif plot_name in {"organ", "status", "celltype"}:
        selected_value = {
            "organ": organ[0] if len(organ) == 1 and organ[0] not in {"", "ALL"} else "",
            "status": status or "",
            "celltype": normalize_celltype_label(celltype[0]) if len(celltype) == 1 else "",
        }[plot_name]
        mask = _build_mask(frame, organ, status, celltype)
        scoped = frame.loc[mask].copy()
        if selected_value and plot_name in scoped.columns:
            scoped["is_selected"] = scoped[plot_name].fillna("").astype(str) == str(selected_value)
        payload = render_single_cell_categorical_figure(
            scoped,
            group_key=plot_name,
            group_label=_plot_legend_title(plot_name),
            plot_title=_plot_legend_title(plot_name),
            selected_value=selected_value or None,
            fmt=render_fmt,
        )
    elif plot_name == "status_compare":
        mask = _build_mask(frame, organ, status=None, celltype=celltype)
        payload = render_single_cell_status_compare_figure(frame.loc[mask].copy(), gene=gene, fmt=render_fmt)
    else:
        raise HTTPException(status_code=404, detail=f"Unknown plot name: {plot_name}")
    if fmt == "pdf":
        return payload if payload.startswith(b"%PDF") else png_to_pdf_bytes(payload)
    if fmt == "webp":
        return _png_to_webp_bytes(payload)
    return payload


def _mr_plot_href(plot_type: str, request: MRQueryRequest) -> str:
    return f"/api/mr/plots/{plot_type}.png?{_mr_query_string(request)}"


def _mr_query_string(request: MRQueryRequest) -> str:
    params = {
        "dataset_id": request.dataset_id,
        "significance_mode": request.significance_mode,
        "methods": ",".join(request.methods),
    }
    if request.significance_threshold is not None:
        params["significance_threshold"] = request.significance_threshold
    return urlencode(params)


def _browse_plot_href(plot_type: str, request: BrowseMRQueryRequest) -> str:
    return f"/api/browse/plots/{plot_type}.png?{_browse_query_string(request)}"


def _browse_query_string(request: BrowseMRQueryRequest) -> str:
    params = {
        "gene": request.gene,
        "dataset_id": request.dataset_id,
        "significance_mode": request.significance_mode,
        "methods": ",".join(request.methods),
    }
    dataset_ids = [dataset_id for dataset_id in request.dataset_ids if dataset_id]
    if dataset_ids:
        params["dataset_ids"] = ",".join(dataset_ids)
    if request.significance_threshold is not None:
        params["significance_threshold"] = request.significance_threshold
    return urlencode(params)


def _browse_dataset_scope(dataset_id: str, dataset_ids: Sequence[str]) -> str | list[str]:
    cleaned = [str(value).strip() for value in dataset_ids if str(value).strip()]
    if cleaned:
        return cleaned
    return dataset_id or "all"


def _browse_plot_frame(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return frame
    plot_frame = frame.copy()
    plot_frame["gene"] = plot_frame.apply(_browse_dataset_plot_label, axis=1)
    return plot_frame


def _browse_plot_labels(frame: pd.DataFrame) -> list[str]:
    if frame.empty or "gene" not in frame.columns:
        return []
    return [str(value) for value in frame["gene"].dropna().tolist() if str(value).strip()]


def _browse_dataset_plot_label(row: pd.Series) -> str:
    dataset_id = str(row.get("dataset_id") or "")
    tumor = str(row.get("nen_cancer_type") or row.get("outcome") or "").strip()
    if not tumor:
        tumor = str(row.get("dataset_display_name") or row.get("project") or dataset_id or "Dataset").strip()
    project_tag = str(row.get("dataset_project_tag") or "").strip() or _browse_dataset_project_tag(dataset_id)
    return f"{tumor} ({project_tag})"


def _browse_dataset_project_tag(dataset_id: str) -> str:
    if "C3_" in dataset_id:
        return "FinnGen C3"
    gcst_match = re.search(r"GCST\d+", dataset_id, flags=re.IGNORECASE)
    if gcst_match:
        return "GWAS Catalog"
    if "Mix_cancer" in dataset_id:
        return "GWAS Catalog"
    return dataset_id.replace(".csv", "") or "Dataset"


def _trait_mr_plot_href(plot_type: str, request: TraitMRQueryRequest) -> str:
    return f"/api/trait-mr/plots/{plot_type}.png?{_trait_mr_query_string(request)}"


def _trait_mr_query_string(request: TraitMRQueryRequest) -> str:
    params = {
        "dataset_id": request.dataset_id,
        "iv_strength": request.iv_strength,
        "significance_mode": request.significance_mode,
        "methods": ",".join(request.methods),
    }
    if request.significance_threshold is not None:
        params["significance_threshold"] = request.significance_threshold
    return urlencode(params)


def create_app():
    return app


def _plot_title(plot_name: str) -> str:
    titles = {
        "organ": "Organ View",
        "status": "Status View",
        "celltype": "Celltype View",
    }
    return titles.get(plot_name, "Category View")


def _plot_legend_title(plot_name: str) -> str:
    titles = {
        "organ": "Organ",
        "status": "Status",
        "celltype": "Celltype",
    }
    return titles.get(plot_name, "Group")
