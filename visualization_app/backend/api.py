"""
FastAPI application for the MR-guided visualization MVP.
"""
from __future__ import annotations

import io
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import List, Optional
from urllib.parse import urlencode

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from openpyxl import Workbook
from pydantic import BaseModel

from .atlas_store import AtlasStore
from .mr_catalog import MRCatalog, default_organ_for_dataset, resolve_celltype_source_column
from .simple_render import (
    compose_dashboard_png,
    png_to_pdf_bytes,
    render_categorical_plot_png,
    render_expression_density_png,
    render_feature_plot_png,
    render_mr_heatmap_pdf,
    render_mr_heatmap_png,
    render_mr_forest_png,
    render_mr_forest_pdf,
    render_mr_robustness_png,
    render_mr_volcano_pdf,
    render_mr_volcano_png,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

RESULTS_ROOT = Path(os.environ.get("SCMR_RESULTS_ROOT", "/home/charles/MR/MR_analysis/results"))
H5AD_PATH = Path(
    os.environ.get(
        "SCMR_H5AD_PATH",
        "/home/charles/MR/MR-scdata/four_organ_atlas/human/reanno/04reanno_r2_counts_only_v3.h5ad",
    )
)


class MRQueryRequest(BaseModel):
    dataset_id: str
    significance_mode: str = "none"
    significance_threshold: Optional[float] = None
    methods: List[str] = ["ALL"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing visualization MVP resources")
    app.state.catalog = MRCatalog(RESULTS_ROOT)
    app.state.atlas = AtlasStore(H5AD_PATH)
    yield
    logger.info("Shutting down visualization MVP resources")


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
        path in {"/", "/eqtl", "/eqtl/", "/about", "/about/", "/trait-mr", "/trait-mr/"}
        or path.startswith("/static/")
        or path.startswith("/api/mr/")
        or path.startswith("/api/gene/")
    ):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

APP_ROOT = Path(__file__).resolve().parent.parent
static_path = APP_ROOT / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")


def _catalog() -> MRCatalog:
    if not hasattr(app.state, "catalog"):
        app.state.catalog = MRCatalog(RESULTS_ROOT)
    return app.state.catalog


def _atlas() -> AtlasStore:
    if not hasattr(app.state, "atlas"):
        app.state.atlas = AtlasStore(H5AD_PATH)
    return app.state.atlas


def _serve_static_page(filename: str):
    page_path = static_path / filename
    if page_path.exists():
        return FileResponse(page_path)
    raise HTTPException(status_code=404, detail=f"Frontend page not found: {filename}")


@app.get("/")
async def serve_frontend():
    return _serve_static_page("index.html")


@app.get("/eqtl")
@app.get("/eqtl/")
async def serve_eqtl_workspace():
    return _serve_static_page("eqtl.html")


@app.get("/about")
@app.get("/about/")
async def serve_about_page():
    return _serve_static_page("about.html")


@app.get("/trait-mr")
@app.get("/trait-mr/")
async def serve_trait_mr_page():
    return _serve_static_page("trait-mr.html")


@app.get("/health")
async def health():
    atlas = _atlas()
    obs = atlas.get_obs_frame()
    return {
        "status": "ok",
        "results_root": str(RESULTS_ROOT),
        "h5ad_path": str(H5AD_PATH),
        "n_cells": len(obs),
    }


@app.get("/api/mr/datasets")
async def list_mr_datasets():
    return {"datasets": _catalog().list_datasets()}


@app.get("/api/mr/methods")
async def list_mr_methods():
    return {"methods": _catalog().available_methods()}


@app.post("/api/mr/query")
async def query_mr_table(request: MRQueryRequest):
    try:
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
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/api/mr/plots/{plot_type}.{fmt}")
async def mr_plot(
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
    if fmt not in {"png", "pdf"}:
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
        if plot_type == "robustness" and fmt == "png" and not selected_genes:
            payload = render_mr_robustness_png(frame, width=width or 1200, height=height or 900)
        else:
            renderer = render_mr_heatmap_pdf if fmt == "pdf" else render_mr_heatmap_png
            payload = renderer(frame, width=width or 1200, height=height or 900, genes=selected_genes or None)
    else:
        raise HTTPException(status_code=404, detail=f"Unknown plot type: {plot_type}")
    media_type = "application/pdf" if fmt == "pdf" else "image/png"
    return Response(content=payload, media_type=media_type)


@app.get("/api/mr/export.xlsx")
async def export_mr_excel(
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
async def export_mr_csv(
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


@app.get("/api/gene/{gene}/context")
async def gene_context(gene: str, dataset_id: str = Query(...)):
    atlas = _atlas()
    obs = atlas.get_obs_frame()
    if atlas.lookup_gene(gene) is None:
        raise HTTPException(status_code=404, detail=f"Gene not found in atlas: {gene}")
    return {
        "gene": gene,
        "dataset_id": dataset_id,
        "default_organ": default_organ_for_dataset(dataset_id),
        "organ_options": ["ALL"] + sorted(obs["organ"].dropna().unique().tolist()),
        "condition_group_options": sorted(obs["condition_group"].dropna().unique().tolist()),
        "celltype_options": sorted(obs[resolve_celltype_source_column()].dropna().unique().tolist()),
        "celltype_source_column": resolve_celltype_source_column(),
    }


@app.get("/api/gene/{gene}/plots/{plot_name}.png")
async def gene_plot(
    gene: str,
    plot_name: str,
    organ: str = Query("ALL"),
    condition_group: Optional[str] = Query(None),
    celltype: Optional[str] = Query(None),
):
    atlas = _atlas()
    coords = atlas.get_umap_coords()
    expression = atlas.get_gene_expression(gene)
    obs = atlas.get_obs_frame()
    mask = _build_mask(obs, organ, condition_group, celltype)
    masked_coords = coords[mask]
    if plot_name == "feature":
        payload = render_feature_plot_png(masked_coords, expression[mask])
    elif plot_name == "density":
        payload = render_expression_density_png(masked_coords, expression[mask], title="Expression Density Plot")
    else:
        categories = _plot_categories(obs, plot_name)[mask]
        payload = render_categorical_plot_png(
            masked_coords,
            categories,
            title=_plot_title(plot_name),
            legend_title=_plot_legend_title(plot_name),
        )
    return Response(content=payload, media_type="image/png")


@app.get("/api/gene/{gene}/export.png")
async def export_gene_canvas_png(
    gene: str,
    organ: str = Query("ALL"),
    condition_group: Optional[str] = Query(None),
    celltype: Optional[str] = Query(None),
):
    payload = _build_gene_canvas(gene, organ, condition_group, celltype)
    return Response(content=payload, media_type="image/png")


@app.get("/api/gene/{gene}/export.pdf")
async def export_gene_canvas_pdf(
    gene: str,
    organ: str = Query("ALL"),
    condition_group: Optional[str] = Query(None),
    celltype: Optional[str] = Query(None),
):
    png_payload = _build_gene_canvas(gene, organ, condition_group, celltype)
    return Response(content=png_to_pdf_bytes(png_payload), media_type="application/pdf")


def _build_mask(
    obs: pd.DataFrame,
    organ: str,
    condition_group: Optional[str],
    celltype: Optional[str],
) -> pd.Series:
    mask = pd.Series([True] * len(obs))
    if organ and organ != "ALL":
        mask &= obs["organ"] == organ
    if condition_group:
        mask &= obs["condition_group"] == condition_group
    if celltype:
        mask &= obs[resolve_celltype_source_column()] == celltype
    return mask


def _plot_categories(obs: pd.DataFrame, plot_name: str) -> pd.Series:
    if plot_name == "density":
        return obs["organ"]
    if plot_name == "organ":
        return obs["organ"]
    if plot_name == "condition_group":
        return obs["condition_group"]
    if plot_name == "celltype":
        return obs[resolve_celltype_source_column()]
    raise HTTPException(status_code=404, detail=f"Unknown plot name: {plot_name}")


def _build_gene_canvas(
    gene: str,
    organ: str,
    condition_group: Optional[str],
    celltype: Optional[str],
) -> bytes:
    atlas = _atlas()
    coords = atlas.get_umap_coords()
    expression = atlas.get_gene_expression(gene)
    obs = atlas.get_obs_frame()
    mask = _build_mask(obs, organ, condition_group, celltype)
    masked_coords = coords[mask]
    tiles = [
        ("Feature Plot", render_feature_plot_png(masked_coords, expression[mask])),
        ("Expression Density", render_expression_density_png(masked_coords, expression[mask], title="Expression Density Plot")),
        (
            "Organ View",
            render_categorical_plot_png(masked_coords, obs["organ"][mask], title="Organ View", legend_title="Organ"),
        ),
        (
            "Celltype View",
            render_categorical_plot_png(
                masked_coords,
                obs[resolve_celltype_source_column()][mask],
                title="Celltype View",
                legend_title="Celltype",
            ),
        ),
    ]
    return compose_dashboard_png(tiles)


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


def create_app():
    return app


def _plot_title(plot_name: str) -> str:
    titles = {
        "organ": "Organ View",
        "condition_group": "Condition Group",
        "celltype": "Celltype View",
    }
    return titles.get(plot_name, "Category View")


def _plot_legend_title(plot_name: str) -> str:
    titles = {
        "organ": "Organ",
        "condition_group": "Condition",
        "celltype": "Celltype",
    }
    return titles.get(plot_name, "Group")
