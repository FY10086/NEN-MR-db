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
import uuid
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from html import unescape
from pathlib import Path
from threading import Lock
from typing import List, Optional, Sequence
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from openpyxl import Workbook
from PIL import Image
from pydantic import BaseModel

from . import r_worker_pool
from .ai_report import (
    build_eqtl_single_cell_values,
    build_gene_browse_values,
    build_trait_mr_values,
    render_template,
)
from .atlas_store import AtlasStore, normalize_celltype_label, normalize_celltype_series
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

RESULTS_ROOT = Path(os.environ.get("SCMR_RESULTS_ROOT", "/home/charles/MR/MR_analysis/results"))
TRAIT_RESULTS_ROOT = Path(os.environ.get("SCMR_TRAIT_RESULTS_ROOT", "/home/charles/MR/MR_analysis/results/双病"))
DEFAULT_TRAIT_EXTRA_RESULTS_ROOTS = ["/home/charles/MR/MR_analysis/results/finngen_ukb"]
TRAIT_EXTRA_RESULTS_ROOTS = [
    Path(root)
    for root in os.environ.get("SCMR_TRAIT_EXTRA_RESULTS_ROOTS", os.pathsep.join(DEFAULT_TRAIT_EXTRA_RESULTS_ROOTS)).split(os.pathsep)
    if root
]
GENE_PLOT_CACHE_LIMIT = int(os.environ.get("SCMR_GENE_PLOT_CACHE_LIMIT", "192"))
GENE_LITERATURE_CACHE_LIMIT = int(os.environ.get("SCMR_GENE_LITERATURE_CACHE_LIMIT", "128"))
LITERATURE_TIMEOUT_SECONDS = float(os.environ.get("SCMR_LITERATURE_TIMEOUT_SECONDS", "8"))
FINAL_H5AD_PATH = Path(
    "/home/charles/MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.h5ad"
)
LEGACY_H5AD_PATHS = {
    Path("/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad"),
    Path("/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno2/data/04_seurat_intermediate.h5ad"),
}
CONFIGURED_H5AD_PATH = Path(os.environ.get("SCMR_H5AD_PATH", str(FINAL_H5AD_PATH)))
H5AD_PATH = FINAL_H5AD_PATH if CONFIGURED_H5AD_PATH in LEGACY_H5AD_PATHS else CONFIGURED_H5AD_PATH
DOWNLOAD_RESOURCES = {
    "single-cell-final-qs": Path(
        "/home/charles/MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.qs"
    ),
    "single-cell-final-h5ad": Path(
        "/home/charles/MR/MR-scdata/four_organ_atlas/human/reannov4_final/data/seu.h5ad"
    ),
    "single-cell-prefiltered-qs": Path(
        "/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno2/data/04_seurat_intermediate.qs"
    ),
    "single-cell-prefiltered-h5ad": Path(
        "/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno2/data/04_seurat_intermediate.h5ad"
    ),
    "mr-eqtl-csv-bundle": Path(
        "/home/charles/MR/MR_analysis/results/downloads/NEN-MRdb_v1_eqtl_mr_result_tables_csv.zip"
    ),
    "mr-eqtl-xlsx": Path(
        "/home/charles/MR/MR_analysis/results/downloads/NEN-MRdb_v1_eqtl_mr_result_tables.xlsx"
    ),
    "mr-trait-csv-bundle": Path(
        "/home/charles/MR/MR_analysis/results/downloads/NEN-MRdb_v1_bidirectional_trait_mr_result_tables_csv.zip"
    ),
    "mr-trait-xlsx": Path(
        "/home/charles/MR/MR_analysis/results/downloads/NEN-MRdb_v1_bidirectional_trait_mr_result_tables.xlsx"
    ),
}
DOWNLOAD_FILENAMES = {
    "single-cell-final-qs": "NEN-MRdb_v1_single_cell_atlas_final_filtered_171430_cells.qs",
    "single-cell-final-h5ad": "NEN-MRdb_v1_single_cell_atlas_final_filtered_171430_cells.h5ad",
    "single-cell-prefiltered-qs": "NEN-MRdb_v1_single_cell_atlas_pre_filtered_282494_cells.qs",
    "single-cell-prefiltered-h5ad": "NEN-MRdb_v1_single_cell_atlas_pre_filtered_282494_cells.h5ad",
    "mr-eqtl-csv-bundle": "NEN-MRdb_v1_eqtl_mr_result_tables_csv.zip",
    "mr-eqtl-xlsx": "NEN-MRdb_v1_eqtl_mr_result_tables.xlsx",
    "mr-trait-csv-bundle": "NEN-MRdb_v1_bidirectional_trait_mr_result_tables_csv.zip",
    "mr-trait-xlsx": "NEN-MRdb_v1_bidirectional_trait_mr_result_tables.xlsx",
}
_gene_plot_cache: OrderedDict[tuple, bytes] = OrderedDict()
_gene_plot_cache_lock = Lock()
_gene_literature_cache: OrderedDict[str, dict] = OrderedDict()
_gene_literature_cache_lock = Lock()
_query_jobs: OrderedDict[str, dict] = OrderedDict()
_query_jobs_lock = Lock()
_query_job_executor = ThreadPoolExecutor(max_workers=int(os.environ.get("SCMR_QUERY_JOB_WORKERS", "4")))
QUERY_JOB_CACHE_LIMIT = int(os.environ.get("SCMR_QUERY_JOB_CACHE_LIMIT", "64"))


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
)


@app.middleware("http")
async def disable_client_cache(request, call_next):
    response = await call_next(request)
    path = request.url.path
    if (
        path in {"/", "/eqtl", "/eqtl/", "/browse", "/browse/", "/help", "/help/", "/about", "/about/", "/trait-mr", "/trait-mr/"}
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


def _gene_expression_summary(gene: str) -> dict:
    atlas = _atlas()
    if atlas.lookup_gene(gene) is None:
        return {"organ_tsv": "Gene is not available in the single-cell atlas.", "celltype_tsv": "Gene is not available in the single-cell atlas."}

    obs = atlas.get_obs_frame()
    expression = atlas.get_gene_expression(gene)
    celltype_column = resolve_celltype_source_column(obs.columns)
    celltype_series = normalize_celltype_series(_obs_string_series(obs, celltype_column))
    sample_column = next((column for column in ["sample_id", "patient_id", "orig.ident", "dataset"] if column in obs.columns), None)
    frame = pd.DataFrame(
        {
            "organ": obs["organ"].fillna("Unknown").astype(str) if "organ" in obs.columns else "Unknown",
            "celltype": celltype_series,
            "sample_id": _obs_string_series(obs, sample_column) if sample_column else pd.Series(["Unknown"] * len(obs), index=obs.index),
            "expression": expression,
        }
    )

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
        summary = summary.sort_values(["scaled_avg_expr", "avg_expr"], ascending=[False, False], kind="mergesort")
        return summary

    organ_summary = summarize(["organ"])
    celltype_summary = summarize(["celltype"])
    if not celltype_summary.empty:
        dominant_organs = (
            frame.groupby("celltype")["organ"]
            .agg(lambda values: values.value_counts().index[0] if len(values) else "Unknown")
            .to_dict()
        )
        celltype_summary.insert(1, "organ", celltype_summary["celltype"].map(dominant_organs).fillna("Unknown"))
    return {
        "top_organ": organ_summary.iloc[0].to_dict() if not organ_summary.empty else {},
        "top_celltype": celltype_summary.iloc[0].to_dict() if not celltype_summary.empty else {},
        "organ_tsv": organ_summary.to_csv(sep="\t", index=False).strip() if not organ_summary.empty else "No organ expression summary is available.",
        "celltype_tsv": celltype_summary.to_csv(sep="\t", index=False).strip() if not celltype_summary.empty else "No celltype expression summary is available.",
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


def _remember_query_job(job_id: str, job: dict):
    with _query_jobs_lock:
        _query_jobs[job_id] = job
        while len(_query_jobs) > QUERY_JOB_CACHE_LIMIT:
            _query_jobs.popitem(last=False)


def _update_query_job(job_id: str, **updates):
    with _query_jobs_lock:
        job = _query_jobs.get(job_id)
        if job is None:
            return
        job.update(updates)
        _query_jobs.move_to_end(job_id)


def _query_job_payload(job_id: str) -> dict:
    with _query_jobs_lock:
        job = _query_jobs.get(job_id)
        if job is None:
            raise HTTPException(status_code=404, detail="Query job not found")
        _query_jobs.move_to_end(job_id)
        payload = {"job_id": job_id, "status": job["status"], "kind": job["kind"]}
        if "result" in job:
            payload["result"] = job["result"]
        if "error" in job:
            payload["error"] = job["error"]
        return payload


def _start_query_job(kind: str, callback) -> dict:
    job_id = uuid.uuid4().hex
    _remember_query_job(job_id, {"kind": kind, "status": "queued"})

    def run():
        _update_query_job(job_id, status="running")
        try:
            _update_query_job(job_id, status="succeeded", result=callback())
        except Exception as exc:
            logger.exception("Async query job failed: %s", job_id)
            _update_query_job(job_id, status="failed", error=str(exc))

    _query_job_executor.submit(run)
    return {"job_id": job_id, "status": "queued", "kind": kind}


def _serve_static_page(filename: str):
    page_path = static_path / filename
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


@app.get("/")
def serve_frontend():
    return _serve_static_page("index.html")


@app.get("/eqtl")
@app.get("/eqtl/")
def serve_eqtl_workspace():
    return _serve_static_page("eqtl.html")


@app.get("/browse")
@app.get("/browse/")
def serve_browse_workspace():
    return _serve_static_page("browse.html")


@app.get("/about")
@app.get("/about/")
def serve_about_page():
    return _serve_static_page("about.html")


@app.get("/help")
@app.get("/help/")
def serve_help_page():
    return _serve_static_page("help.html")


@app.get("/trait-mr")
@app.get("/trait-mr/")
def serve_trait_mr_page():
    return _serve_static_page("trait-mr.html")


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
        "results_root": str(RESULTS_ROOT),
        "h5ad_path": str(H5AD_PATH),
        "n_cells": len(obs),
        "status_source_column": status_column,
        "status_options": status_options,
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
    return _start_query_job("mr", lambda: _run_mr_query(request))


@app.post("/api/browse/query")
def query_browse_table(request: BrowseMRQueryRequest):
    try:
        return _run_browse_query(request)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/browse/query-async")
def start_browse_query_job(request: BrowseMRQueryRequest):
    return _start_query_job("browse", lambda: _run_browse_query(request))


@app.post("/api/trait-mr/query")
def query_trait_mr_table(request: TraitMRQueryRequest):
    try:
        return _run_trait_mr_query(request)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/api/trait-mr/query-async")
def start_trait_mr_query_job(request: TraitMRQueryRequest):
    return _start_query_job("trait-mr", lambda: _run_trait_mr_query(request))


@app.get("/api/query-jobs/{job_id}")
def get_query_job(job_id: str):
    return _query_job_payload(job_id)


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
    request = {
        "dataset_id": dataset_id,
        "gene": gene,
        "significance_mode": significance_mode,
        "significance_threshold": significance_threshold,
        "methods": methods.split(","),
        "organ": organ or [],
        "status": status or "",
        "celltype": celltype or [],
    }
    query = _catalog().query_dataset(dataset_id, significance_mode, significance_threshold, methods.split(","))
    gene_upper = gene.strip().upper()
    gene_rows = [row for row in query.get("rows", []) if str(row.get("gene") or "").strip().upper() == gene_upper]
    values = build_eqtl_single_cell_values(
        request=request,
        query=query,
        gene=gene.strip(),
        gene_rows=gene_rows,
        expression_summary=_gene_expression_summary(gene),
        source_url="/static/eqtl.html",
    )
    markdown = render_template(_ai_template_path("eqtl_single_cell_ai_report_template.md"), values)
    return _markdown_response(markdown, f"NEN-MRdb_eqtl_single_cell_{_safe_download_token(gene)}.md")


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
    selected_dataset_ids = dataset_ids.split(",") if dataset_ids else []
    request = {
        "gene": gene,
        "dataset_id": dataset_id,
        "dataset_ids": selected_dataset_ids,
        "significance_mode": significance_mode,
        "significance_threshold": significance_threshold,
        "methods": methods.split(","),
        "organ": organ or [],
        "status": status or "",
        "celltype": celltype or [],
    }
    query = _catalog().query_gene_across_datasets(
        gene,
        _browse_dataset_scope(dataset_id, selected_dataset_ids),
        significance_mode,
        significance_threshold,
        methods.split(","),
    )
    values = build_gene_browse_values(
        request=request,
        query=query,
        expression_summary=_gene_expression_summary(gene),
        source_url="/static/browse.html",
    )
    markdown = render_template(_ai_template_path("gene_browse_ai_report_template.md"), values)
    return _markdown_response(markdown, f"NEN-MRdb_gene_browse_{_safe_download_token(gene)}.md")


@app.get("/api/trait-mr/export.md")
def export_trait_mr_ai_markdown(
    dataset_id: str = Query(...),
    iv_strength: str = Query("-6"),
    significance_mode: str = Query("none"),
    significance_threshold: Optional[float] = Query(None),
    methods: str = Query("ALL"),
):
    request = {
        "dataset_id": dataset_id,
        "iv_strength": iv_strength,
        "significance_mode": significance_mode,
        "significance_threshold": significance_threshold,
        "methods": methods.split(","),
    }
    query = _trait_catalog().query_dataset(
        dataset_id,
        significance_mode,
        significance_threshold,
        methods.split(","),
        iv_strength=iv_strength,
    )
    values = build_trait_mr_values(request=request, query=query, source_url="/static/trait-mr.html")
    report_scope = values.get("trait_scope_name") or dataset_id
    markdown = render_template(_ai_template_path("bidirectional_mr_ai_report_template.md"), values)
    return _markdown_response(markdown, f"NEN-MRdb_bidirectional_mr_{_safe_download_token(report_scope)}.md")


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
        "source": "Europe PMC",
        "error": "",
    }
    try:
        payload.update(_fetch_europe_pmc_literature(query, normalized_gene))
    except Exception as exc:
        logger.warning("Europe PMC literature lookup failed for %s: %s", normalized_gene, exc)
        try:
            payload.update(_fetch_crossref_literature(query, normalized_gene))
        except Exception as fallback_exc:
            logger.warning("Crossref literature lookup failed for %s: %s", normalized_gene, fallback_exc)
            payload["source"] = "Manual search"
            payload["error"] = "Automated lookup could not be completed from this server. Open the search link to review records manually."

    _write_gene_literature_cache(normalized_gene, payload)
    return payload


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
    request = Request(url, headers={"User-Agent": "NEN-MRdb/0.1 (literature-lookup)"})
    try:
        with urlopen(request, timeout=LITERATURE_TIMEOUT_SECONDS) as response:
            return json.loads(response.read().decode("utf-8"))
    except (TimeoutError, URLError, OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Literature request failed: {exc}") from exc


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
    render_fmt = "png"
    if plot_name == "feature":
        mask = _build_mask(frame, organ, status, celltype)
        payload = render_single_cell_feature_figure(frame.loc[mask].copy(), gene=gene, fmt=render_fmt)
    elif plot_name == "density":
        mask = _build_mask(frame, organ, status, celltype)
        payload = render_single_cell_density_figure(frame.loc[mask].copy(), gene=gene, fmt=render_fmt)
    elif plot_name in {"organ", "status", "celltype"}:
        selected_value = {
            "organ": organ[0] if len(organ) == 1 else "",
            "status": status or "",
            "celltype": normalize_celltype_label(celltype[0]) if len(celltype) == 1 else "",
        }[plot_name]
        mask = _build_mask(frame, organ, status, celltype)
        scoped = frame.loc[mask].copy()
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
        return png_to_pdf_bytes(payload)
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
    return f"{tumor} ({_browse_dataset_project_tag(dataset_id)})"


def _browse_dataset_project_tag(dataset_id: str) -> str:
    if "C3_" in dataset_id:
        return "FinnGen C3"
    gcst_match = re.search(r"GCST\d+", dataset_id, flags=re.IGNORECASE)
    if gcst_match:
        return gcst_match.group(0).upper()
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
