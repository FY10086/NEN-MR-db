"""
Shared rendering primitives for MR and single-cell figures.
"""
from __future__ import annotations

import io
import logging
import os
import subprocess
import sys
import tempfile
import time
from typing import List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

from . import r_worker_pool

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
CELLTYPE_PALETTE = [
    "#5F8FA8",
    "#D28C6E",
    "#7BA287",
    "#9B8FBC",
    "#C96C78",
    "#8B9A63",
    "#6FA7A2",
    "#C7A35C",
    "#8C78A8",
    "#D07F9C",
    "#5F9B83",
    "#A78B6D",
    "#6D8FC7",
    "#B999C8",
    "#D28F56",
    "#7396A4",
    "#C47A6B",
    "#879C7D",
    "#6D7FA6",
    "#B9877B",
    "#7AA5BF",
    "#A67F98",
    "#8FA86E",
    "#B47E56",
]

logger = logging.getLogger(__name__)

FONT_THEME = os.environ.get("SCMR_FONT_THEME", "times").strip().lower()
R_RENDER_TIMEOUT_SECONDS = float(os.environ.get("SCMR_R_RENDER_TIMEOUT_SECONDS", "45"))
DEFAULT_RSCRIPT = os.path.join(os.path.dirname(sys.executable), "Rscript")
RSCRIPT_BIN = os.environ.get("SCMR_RSCRIPT", DEFAULT_RSCRIPT if os.path.exists(DEFAULT_RSCRIPT) else "Rscript")
if FONT_THEME == "times":
    PIL_UI_FONT = "/usr/share/fonts/opentype/urw-base35/NimbusRoman-Regular.otf"
    PIL_UI_BOLD_FONT = "/usr/share/fonts/opentype/urw-base35/NimbusRoman-Bold.otf"
    R_UI_FAMILY = "serif"
else:
    PIL_UI_FONT = "/usr/share/fonts/opentype/urw-base35/NimbusSans-Regular.otf"
    PIL_UI_BOLD_FONT = "/usr/share/fonts/opentype/urw-base35/NimbusSans-Bold.otf"
    R_UI_FAMILY = "sans"


def compose_dashboard_png(tiles: List[Tuple[str, bytes]], width: int = 1280, height: int = 1280, columns: int = 2) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    _draw_text(draw, (24, 12), "scMR Gene Evidence Canvas", fill="#102033", size=26, bold=True)
    columns = max(1, columns)
    rows = max(1, int(np.ceil(len(tiles) / columns)))
    card_w = (width - 24 * (columns + 1)) // columns
    card_h = (height - 48 - 24 * rows) // rows
    for idx, (title, payload) in enumerate(tiles):
        col = idx % columns
        row = idx // columns
        x0 = 24 + col * (card_w + 24)
        y0 = 48 + row * (card_h + 24)
        draw.rounded_rectangle((x0, y0, x0 + card_w, y0 + card_h), radius=20, fill="#ffffff", outline="#d4d8e1")
        _draw_text(draw, (x0 + 16, y0 + 14), title, fill="#102033", size=22, bold=True)
        tile_image = Image.open(io.BytesIO(payload)).convert("RGB")
        tile_image.thumbnail((card_w - 32, card_h - 48))
        image.paste(tile_image, (x0 + 16, y0 + 40))
    return _save_png(image)


def png_to_pdf_bytes(payload: bytes) -> bytes:
    image = Image.open(io.BytesIO(payload)).convert("RGB")
    buf = io.BytesIO()
    image.save(buf, format="PDF")
    return buf.getvalue()


def _render_r_figure(
    export: pd.DataFrame,
    r_script: str,
    width: int,
    height: int,
    fmt: str,
    title: str,
    subtitle: str,
    prefix: str,
) -> bytes:
    pool = r_worker_pool.get_pool()
    with tempfile.TemporaryDirectory(prefix=prefix) as tmpdir:
        out_path = os.path.join(tmpdir, f"figure.{fmt}")
        script_path = os.path.join(tmpdir, "figure.R")
        with open(script_path, "w", encoding="utf-8") as handle:
            handle.write(r_script)

        if pool is not None:
            data_path = os.path.join(tmpdir, "figure.feather")
            try:
                export.reset_index(drop=True).to_feather(data_path)
            except Exception:
                logger.warning("Feather serialization failed; falling back to CSV", exc_info=True)
                pool = None

        if pool is not None:
            job = {
                "job_id": os.path.basename(tmpdir),
                "script_path": script_path,
                "data_path": data_path,
                "out_path": out_path,
                "args": [data_path, out_path, str(width), str(height), fmt, title, subtitle],
            }
            timeout = R_RENDER_TIMEOUT_SECONDS if R_RENDER_TIMEOUT_SECONDS > 0 else 120.0
            start = time.monotonic()
            try:
                pool.submit(job, timeout=timeout)
                logger.debug(
                    "R pool render %s rows=%d took %.2fs",
                    prefix,
                    len(export),
                    time.monotonic() - start,
                )
                with open(out_path, "rb") as handle:
                    return handle.read()
            except Exception:
                logger.warning(
                    "R worker pool render failed for %s; falling back to one-shot Rscript",
                    prefix,
                    exc_info=True,
                )

        data_path = os.path.join(tmpdir, "figure.csv")
        export.to_csv(data_path, index=False)
        try:
            completed = subprocess.run(
                [RSCRIPT_BIN, script_path, data_path, out_path, str(width), str(height), fmt, title, subtitle],
                check=True,
                capture_output=True,
                text=True,
                timeout=R_RENDER_TIMEOUT_SECONDS if R_RENDER_TIMEOUT_SECONDS > 0 else None,
            )
        except subprocess.CalledProcessError as exc:
            stderr = exc.stderr.strip()
            stdout = exc.stdout.strip()
            message = stderr or stdout or str(exc)
            raise subprocess.CalledProcessError(exc.returncode, exc.cmd, output=stdout, stderr=message) from exc
        except subprocess.TimeoutExpired as exc:
            raise subprocess.TimeoutExpired(exc.cmd, exc.timeout, output=exc.output, stderr=exc.stderr) from exc
        if completed.stderr.strip():
            logger.debug("R figure renderer stderr: %s", completed.stderr.strip())
        with open(out_path, "rb") as handle:
            return handle.read()


def _new_canvas(width: int, height: int) -> Image.Image:
    return Image.new("RGB", (width, height), color="#f7f5ef")


def _save_png(image: Image.Image) -> bytes:
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return buf.getvalue()


def _gene_labels(frame: pd.DataFrame) -> pd.Series:
    for column in ("feature", "gene", "gene_symbol"):
        if column in frame.columns:
            return frame[column].fillna("").astype(str)
    if "direction" in frame.columns:
        return frame["direction"].fillna("").astype(str)
    if {"exposure", "outcome"}.issubset(frame.columns):
        exposure = frame["exposure"].fillna("").astype(str).str.strip()
        outcome = frame["outcome"].fillna("").astype(str).str.strip()
        return (exposure + " -> " + outcome).str.strip(" ->")
    return pd.Series([""] * len(frame), index=frame.index, dtype="object")


def _numeric_series(frame: pd.DataFrame, column: str) -> pd.Series:
    if column not in frame.columns:
        return pd.Series(np.nan, index=frame.index, dtype=float)
    return pd.to_numeric(frame[column], errors="coerce")


def _coerce_metric_value(value: object) -> Optional[float]:
    if value is None or pd.isna(value):
        return None
    if isinstance(value, str):
        token = value.strip()
        if not token:
            return None
        if token.startswith("<"):
            token = token[1:].strip()
        value = token
    return float(value)


def _hex_to_rgb(color: str) -> Tuple[int, int, int]:
    color = color.lstrip("#")
    return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)


def _font(size: int = 24, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = PIL_UI_BOLD_FONT if bold else PIL_UI_FONT
    try:
        return ImageFont.truetype(path, size=size)
    except OSError:
        return ImageFont.load_default()


def _draw_text(draw: ImageDraw.ImageDraw, xy: Tuple[int, int], text: str, fill: str, size: int = 24, bold: bool = False) -> None:
    draw.text(xy, text, fill=fill, font=_font(size=size, bold=bold))


def _draw_centered_text(
    draw: ImageDraw.ImageDraw,
    center_x: int,
    y: int,
    text: str,
    fill: str,
    size: int = 24,
    bold: bool = False,
) -> None:
    font = _font(size=size, bold=bold)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    draw.text((center_x - text_width // 2, y), text, fill=fill, font=font)


def _draw_right_aligned_text(
    draw: ImageDraw.ImageDraw,
    right_x: int,
    y: int,
    text: str,
    fill: str,
    size: int = 24,
    bold: bool = False,
) -> None:
    font = _font(size=size, bold=bold)
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    draw.text((right_x - text_width, y), text, fill=fill, font=font)


def _map_linear(value: float, source_min: float, source_max: float, target_min: int, target_max: int) -> int:
    if source_max <= source_min:
        return (target_min + target_max) // 2
    normalized = (value - source_min) / (source_max - source_min)
    normalized = max(0.0, min(1.0, normalized))
    return int(target_min + normalized * (target_max - target_min))


def _draw_dashed_line(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    fill: str,
    dash: int = 8,
    gap: int = 6,
) -> None:
    if x0 == x1:
        cursor = min(y0, y1)
        end = max(y0, y1)
        while cursor < end:
            draw.line((x0, cursor, x1, min(cursor + dash, end)), fill=fill, width=2)
            cursor += dash + gap
        return
    cursor = min(x0, x1)
    end = max(x0, x1)
    while cursor < end:
        draw.line((cursor, y0, min(cursor + dash, end), y1), fill=fill, width=2)
        cursor += dash + gap


def _draw_forest_ticks(
    draw: ImageDraw.ImageDraw,
    left: int,
    right: int,
    baseline_y: int,
    axis_min: float,
    axis_max: float,
) -> None:
    tick_count = 5
    for idx in range(tick_count):
        fraction = idx / max(tick_count - 1, 1)
        value = axis_min + (axis_max - axis_min) * fraction
        x = int(left + (right - left) * fraction)
        draw.line((x, baseline_y - 5, x, baseline_y + 5), fill="#8b98a8", width=1)
        _draw_centered_text(draw, x, baseline_y + 14, f"{value:.2f}", fill="#425466", size=22)


def _draw_volcano_y_ticks(
    draw: ImageDraw.ImageDraw,
    axis_x: int,
    top: int,
    bottom: int,
    axis_min: float,
    axis_max: float,
) -> None:
    tick_count = 5
    axis_span = max(axis_max - axis_min, 0.1)
    for idx in range(tick_count):
        fraction = idx / max(tick_count - 1, 1)
        value = axis_min + axis_span * fraction
        y = int(bottom - (bottom - top) * fraction)
        draw.line((axis_x - 6, y, axis_x + 6, y), fill="#8b98a8", width=1)
        _draw_right_aligned_text(draw, axis_x - 12, y - 14, f"{value:.2f}", fill="#425466", size=22)


def _draw_forest_grid(
    draw: ImageDraw.ImageDraw,
    left: int,
    right: int,
    top: int,
    bottom: int,
    axis_min: float,
    axis_max: float,
    row_count: int,
    row_height: int,
) -> None:
    tick_count = 5
    for idx in range(tick_count):
        fraction = idx / max(tick_count - 1, 1)
        value = axis_min + (axis_max - axis_min) * fraction
        x = _map_linear(value, axis_min, axis_max, left, right)
        draw.line((x, top - 8, x, bottom + 8), fill="#e3e5e8", width=1)
    for idx in range(row_count):
        y = top + idx * row_height
        draw.line((left, y, right, y), fill="#ececec", width=1)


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
    _draw_text(draw, (x, y - 18), "Expression", fill="#425466", size=18, bold=True)
    bar_height = max(height, 120)
    for step in range(bar_height):
        ratio = 1.0 - (step / max(bar_height - 1, 1))
        color = tuple(_density_colormap(np.array([[ratio]], dtype=np.float32))[0, 0].tolist())
        draw.line((x, y + step, x + 22, y + step), fill=color, width=1)
    draw.rounded_rectangle((x, y, x + 22, y + bar_height), radius=8, outline="#d9d8d1", width=1)
    _draw_text(draw, (x + 30, y), "High", fill="#1a1a1a", size=16, bold=True)
    _draw_text(draw, (x + 30, y + bar_height - 14), "Low", fill="#1a1a1a", size=16, bold=True)
    _draw_text(draw, (x, y + bar_height + 12), f"max={max_val:.2f}", fill="#64748b", size=14)


def _draw_category_legend(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    legend_title: str,
    color_map: dict,
) -> None:
    _draw_text(draw, (x, y), legend_title, fill="#425466", size=18, bold=True)
    entries = list(color_map.items())
    visible = entries[:10]
    for idx, (label, color) in enumerate(visible):
        item_y = y + 28 + idx * 24
        draw.ellipse((x, item_y, x + 12, item_y + 12), fill=color)
        _draw_text(draw, (x + 20, item_y - 2), str(label), fill="#1a1a1a", size=15)
    remaining = len(entries) - len(visible)
    if remaining > 0:
        _draw_text(draw, (x, y + 28 + len(visible) * 24), f"+{remaining} more", fill="#64748b", size=14)
