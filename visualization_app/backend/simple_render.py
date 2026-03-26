"""
Minimal image rendering helpers for the visualization MVP.
"""
from __future__ import annotations

import io
from typing import Iterable, List, Optional, Tuple

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw


PALETTE = [
    "#1f77b4",
    "#ff7f0e",
    "#2ca02c",
    "#d62728",
    "#9467bd",
    "#8c564b",
    "#e377c2",
    "#7f7f7f",
]


def render_mr_forest_png(frame: pd.DataFrame, width: int = 960, height: int = 540) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    row_height = max(36, (height - 80) // max(len(frame), 1))
    center_x = width // 2
    draw.line((center_x, 40, center_x, height - 30), fill="#b0b4c0", width=2)
    draw.text((24, 12), "Current Filtered Gene Forest Overview", fill="#102033")
    for idx, (_, row) in enumerate(frame.reset_index(drop=True).iterrows()):
        y = 60 + idx * row_height
        beta = float(row.get("beta", 0.0))
        se = float(row.get("se", 0.0))
        ci_low = beta - 1.96 * se
        ci_high = beta + 1.96 * se
        x_low = _map_signed(ci_low, width)
        x_high = _map_signed(ci_high, width)
        x_beta = _map_signed(beta, width)
        draw.text((24, y - 8), str(row.get("gene", "")), fill="#1a1a1a")
        draw.line((x_low, y, x_high, y), fill="#3a506b", width=3)
        draw.ellipse((x_beta - 5, y - 5, x_beta + 5, y + 5), fill="#ef476f")
    return _save_png(image)


def select_robustness_rows(frame: pd.DataFrame, limit: int = 8) -> pd.DataFrame:
    if frame.empty:
        return frame.copy()
    ranked = frame.copy()
    ranked["_rank_pval"] = pd.to_numeric(ranked.get("pval"), errors="coerce").fillna(1.0)
    ranked["_rank_fdr"] = pd.to_numeric(ranked.get("fdr"), errors="coerce").fillna(1.0)
    ranked = ranked.sort_values(["_rank_pval", "_rank_fdr", "gene"], kind="stable")
    return ranked.head(limit).drop(columns=["_rank_pval", "_rank_fdr"])


def render_mr_robustness_png(frame: pd.DataFrame, width: int = 960, height: int = 420) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    metrics = [
        ("pval", "P"),
        ("fdr", "FDR"),
        ("heterogeneity_pval", "Het"),
        ("pleiotropy_pval", "Egger"),
        ("mrpresso_pval", "PRESSO"),
    ]
    selected = select_robustness_rows(frame)
    draw.text((24, 12), "MR Robustness Summary", fill="#102033")
    draw.text((24, 34), f"Showing top {len(selected)} genes ranked by pval/fdr", fill="#425466")
    label_w = 176
    top_y = 64
    available_h = max(height - top_y - 24, 1)
    row_h = max(24, min(40, available_h // max(len(selected), 1)))
    cell_w = max(82, (width - label_w - 40) // max(len(metrics), 1))
    for col_idx, (_, header) in enumerate(metrics):
        draw.text((label_w + col_idx * cell_w, top_y - 20), header, fill="#425466")
    for row_idx, (_, row) in enumerate(selected.reset_index(drop=True).iterrows()):
        y = top_y + row_idx * row_h
        if y + row_h > height - 10:
            break
        draw.text((24, y + 6), str(row.get("gene", "")), fill="#1a1a1a")
        for col_idx, (metric, _) in enumerate(metrics):
            value = _coerce_metric_value(row.get(metric))
            label = "NA" if value is None else f"{value:.3g}"
            color = "#e5e7eb" if value is None else _score_color(value)
            x0 = label_w + col_idx * cell_w
            draw.rounded_rectangle((x0, y, x0 + cell_w - 10, y + row_h - 6), radius=8, fill=color)
            draw.text((x0 + 10, y + 6), label, fill="#0f172a")
    return _save_png(image)


def render_feature_plot_png(coords: np.ndarray, expression: np.ndarray, width: int = 640, height: int = 640) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    normalized = _normalize_coords(coords, width, height)
    expr_max = float(np.max(expression)) if len(expression) else 0.0
    for idx, (x, y) in enumerate(normalized):
        value = float(expression[idx])
        intensity = 0 if expr_max <= 0 else int(255 * min(value / expr_max, 1.0))
        color = (255, 255 - intensity, 255 - intensity)
        draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=color, outline=None)
    draw.text((16, 12), "Feature Plot", fill="#102033")
    return _save_png(image)


def render_expression_density_png(
    coords: np.ndarray,
    expression: np.ndarray,
    width: int = 640,
    height: int = 640,
    title: str = "Expression Density Plot",
) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    left, top, right, bottom = _plot_bounds(width, height, legend_width=96)
    if len(coords) == 0:
        draw.text((16, 12), title, fill="#102033")
        draw.text((16, 38), "No cells in current selection", fill="#64748b")
        return _save_png(image)

    grid_w = 120
    grid_h = 120
    expr = np.clip(np.asarray(expression, dtype=np.float32), a_min=0.0, a_max=None)
    bins = _coords_to_grid(coords, grid_w, grid_h)
    heat = np.zeros((grid_h, grid_w), dtype=np.float32)
    for idx, (gx, gy) in enumerate(bins):
        heat[gy, gx] += float(expr[idx])
    heat = _smooth_grid(heat, passes=3)
    max_val = float(heat.max()) if heat.size else 0.0
    normalized = np.zeros_like(heat) if max_val <= 0 else heat / max_val
    rgb = _density_colormap(normalized)
    heat_image = Image.fromarray(rgb).resize((right - left, bottom - top))
    image.paste(heat_image, (left, top))
    draw.rounded_rectangle((left, top, right, bottom), radius=18, outline="#d9d8d1", width=2)
    draw.text((16, 12), title, fill="#102033")
    _draw_density_legend(draw, right + 18, top + 24, bottom - top - 48, max_val=max(float(expr.max()) if len(expr) else 0.0, max_val))
    return _save_png(image)


def render_categorical_plot_png(
    coords: np.ndarray,
    categories: Iterable[str],
    title: str,
    legend_title: str,
    width: int = 640,
    height: int = 640,
) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    left, top, right, bottom = _plot_bounds(width, height, legend_width=170)
    normalized = _normalize_coords_into_bounds(coords, left, top, right, bottom)
    values = [str(value) if value not in (None, "") else "Unknown" for value in categories]
    unique_values = sorted(set(values))
    color_map = {name: PALETTE[idx % len(PALETTE)] for idx, name in enumerate(unique_values)}
    for idx, (x, y) in enumerate(normalized):
        color = color_map.get(values[idx], "#64748b")
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=color, outline=None)
    draw.rounded_rectangle((left, top, right, bottom), radius=18, outline="#d9d8d1", width=2)
    draw.text((16, 12), title, fill="#102033")
    _draw_category_legend(draw, right + 18, top + 12, legend_title, color_map)
    return _save_png(image)


def render_density_plot_png(coords: np.ndarray, categories: Iterable[str], width: int = 640, height: int = 640) -> bytes:
    return render_categorical_plot_png(coords, categories, title="Density Plot", legend_title="Group", width=width, height=height)


def compose_dashboard_png(tiles: List[Tuple[str, bytes]], width: int = 1280, height: int = 1280) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    draw.text((24, 12), "scMR Gene Evidence Canvas", fill="#102033")
    card_w = (width - 72) // 2
    card_h = (height - 96) // 2
    for idx, (title, payload) in enumerate(tiles[:4]):
        col = idx % 2
        row = idx // 2
        x0 = 24 + col * (card_w + 24)
        y0 = 48 + row * (card_h + 24)
        draw.rounded_rectangle((x0, y0, x0 + card_w, y0 + card_h), radius=20, fill="#ffffff", outline="#d4d8e1")
        draw.text((x0 + 16, y0 + 14), title, fill="#102033")
        tile_image = Image.open(io.BytesIO(payload)).convert("RGB")
        tile_image.thumbnail((card_w - 32, card_h - 48))
        image.paste(tile_image, (x0 + 16, y0 + 40))
    return _save_png(image)


def png_to_pdf_bytes(payload: bytes) -> bytes:
    image = Image.open(io.BytesIO(payload)).convert("RGB")
    buf = io.BytesIO()
    image.save(buf, format="PDF")
    return buf.getvalue()


def _new_canvas(width: int, height: int) -> Image.Image:
    return Image.new("RGB", (width, height), color="#f7f5ef")


def _save_png(image: Image.Image) -> bytes:
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()


def _normalize_coords(coords: np.ndarray, width: int, height: int) -> np.ndarray:
    return _normalize_coords_into_bounds(coords, 40, 40, width - 40, height - 40)


def _normalize_coords_into_bounds(coords: np.ndarray, left: int, top: int, right: int, bottom: int) -> np.ndarray:
    if len(coords) == 0:
        return np.zeros((0, 2), dtype=np.int32)
    xs = coords[:, 0]
    ys = coords[:, 1]
    x_min, x_max = float(xs.min()), float(xs.max())
    y_min, y_max = float(ys.min()), float(ys.max())
    x_span = max(x_max - x_min, 1e-6)
    y_span = max(y_max - y_min, 1e-6)
    out = np.zeros_like(coords, dtype=np.int32)
    out[:, 0] = left + ((xs - x_min) / x_span * max(right - left, 1)).astype(np.int32)
    out[:, 1] = top + ((y_max - ys) / y_span * max(bottom - top, 1)).astype(np.int32)
    return out


def _map_signed(value: float, width: int) -> int:
    clamped = max(-1.5, min(1.5, value))
    return int(120 + ((clamped + 1.5) / 3.0) * (width - 180))


def _score_color(value: float) -> str:
    if value <= 0.01:
        return "#93c5fd"
    if value <= 0.05:
        return "#fcd34d"
    return "#fecaca"


def _coerce_metric_value(value: object) -> Optional[float]:
    if value is None or pd.isna(value):
        return None
    return float(value)


def _plot_bounds(width: int, height: int, legend_width: int) -> Tuple[int, int, int, int]:
    return 32, 48, width - legend_width - 24, height - 28


def _coords_to_grid(coords: np.ndarray, grid_w: int, grid_h: int) -> np.ndarray:
    if len(coords) == 0:
        return np.zeros((0, 2), dtype=np.int32)
    xs = coords[:, 0]
    ys = coords[:, 1]
    x_min, x_max = float(xs.min()), float(xs.max())
    y_min, y_max = float(ys.min()), float(ys.max())
    x_span = max(x_max - x_min, 1e-6)
    y_span = max(y_max - y_min, 1e-6)
    grid = np.zeros((len(coords), 2), dtype=np.int32)
    grid[:, 0] = np.clip(((xs - x_min) / x_span * (grid_w - 1)).astype(np.int32), 0, grid_w - 1)
    grid[:, 1] = np.clip(((y_max - ys) / y_span * (grid_h - 1)).astype(np.int32), 0, grid_h - 1)
    return grid


def _smooth_grid(grid: np.ndarray, passes: int = 2) -> np.ndarray:
    out = grid.astype(np.float32, copy=True)
    for _ in range(max(passes, 0)):
        padded = np.pad(out, 1, mode="edge")
        out = (
            padded[:-2, :-2]
            + padded[:-2, 1:-1]
            + padded[:-2, 2:]
            + padded[1:-1, :-2]
            + padded[1:-1, 1:-1]
            + padded[1:-1, 2:]
            + padded[2:, :-2]
            + padded[2:, 1:-1]
            + padded[2:, 2:]
        ) / 9.0
    return out


def _density_colormap(normalized: np.ndarray) -> np.ndarray:
    normalized = np.clip(normalized, 0.0, 1.0)
    low = np.array([244, 241, 233], dtype=np.float32)
    high = np.array([150, 30, 55], dtype=np.float32)
    rgb = low + normalized[..., None] * (high - low)
    return rgb.astype(np.uint8)


def _draw_density_legend(draw: ImageDraw.ImageDraw, x: int, y: int, height: int, max_val: float) -> None:
    draw.text((x, y - 18), "Expression", fill="#425466")
    bar_height = max(height, 120)
    for step in range(bar_height):
        ratio = 1.0 - (step / max(bar_height - 1, 1))
        color = tuple(_density_colormap(np.array([[ratio]], dtype=np.float32))[0, 0].tolist())
        draw.line((x, y + step, x + 22, y + step), fill=color, width=1)
    draw.rounded_rectangle((x, y, x + 22, y + bar_height), radius=8, outline="#d9d8d1", width=1)
    draw.text((x + 30, y), "High", fill="#1a1a1a")
    draw.text((x + 30, y + bar_height - 14), "Low", fill="#1a1a1a")
    draw.text((x, y + bar_height + 12), f"max={max_val:.2f}", fill="#64748b")


def _draw_category_legend(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    legend_title: str,
    color_map: dict,
) -> None:
    draw.text((x, y), legend_title, fill="#425466")
    entries = list(color_map.items())
    visible = entries[:10]
    for idx, (label, color) in enumerate(visible):
        item_y = y + 28 + idx * 24
        draw.ellipse((x, item_y, x + 12, item_y + 12), fill=color)
        draw.text((x + 20, item_y - 2), str(label), fill="#1a1a1a")
    remaining = len(entries) - len(visible)
    if remaining > 0:
        draw.text((x, y + 28 + len(visible) * 24), f"+{remaining} more", fill="#64748b")
