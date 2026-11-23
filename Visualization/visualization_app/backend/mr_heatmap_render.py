"""
Heatmap rendering for MR sensitivity summaries.
"""
from __future__ import annotations

from typing import Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from PIL import ImageDraw

from .mr_common import select_heatmap_rows
from .render_core import (
    R_UI_FAMILY,
    _coerce_metric_value,
    _draw_centered_text,
    _draw_text,
    _hex_to_rgb,
    _new_canvas,
    _render_r_figure,
    _save_png,
    logger,
    png_to_pdf_bytes,
)

HEATMAP_SIGNIFICANT_FILL = "#ccb28a"
HEATMAP_CONTINUOUS_LOW = "#4f7db8"
HEATMAP_CONTINUOUS_MID = "#f4f1ea"
HEATMAP_CONTINUOUS_HIGH = "#c94b4b"
HEATMAP_METRICS = [
    ("heterogeneity_pval", "Heterogeneity", "Robustness", 1.0),
    ("pleiotropy_pval", "MR Egger", "Robustness", 2.0),
    ("mrpresso_pval", "MR-PRESSO", "Robustness", 3.0),
]
HEATMAP_ROBUSTNESS_STATES = {
    "significant": (HEATMAP_SIGNIFICANT_FILL, "#111111"),
    "na": ("#d9ddd9", "#111111"),
}
HEATMAP_TEXT_COLOR = "#111111"


def select_robustness_rows(
    frame: pd.DataFrame,
    limit: int = 8,
    genes: Optional[Sequence[str]] = None,
) -> pd.DataFrame:
    return select_heatmap_rows(frame, genes=genes, limit=limit)


def render_mr_heatmap_png(
    frame: pd.DataFrame,
    width: int = 1200,
    height: int = 900,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> bytes:
    return render_mr_heatmap_figure(frame, width=width, height=height, genes=genes, limit=limit, fmt="png")


def render_mr_heatmap_pdf(
    frame: pd.DataFrame,
    width: int = 1200,
    height: int = 900,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> bytes:
    return render_mr_heatmap_figure(frame, width=width, height=height, genes=genes, limit=limit, fmt="pdf")


def render_mr_heatmap_figure(
    frame: pd.DataFrame,
    width: int,
    height: int,
    genes: Optional[Sequence[str]],
    limit: int,
    fmt: str,
) -> bytes:
    selected = select_heatmap_rows(frame, genes=genes, limit=limit)
    export = _build_heatmap_export(selected)
    try:
        return _render_mr_heatmap_with_r(export, width=width, height=height, fmt=fmt)
    except Exception as exc:
        logger.warning("R heatmap rendering failed, falling back to PIL renderer: %s", exc)
    png_payload = _render_mr_heatmap_png_with_pil(export, width=width, height=height)
    return png_payload if fmt == "png" else png_to_pdf_bytes(png_payload)


def render_mr_robustness_png(frame: pd.DataFrame, width: int = 960, height: int = 420) -> bytes:
    return render_mr_heatmap_png(frame, width=width, height=height, limit=8)


def _render_mr_heatmap_with_r(export: pd.DataFrame, width: int, height: int, fmt: str) -> bytes:
    r_script = """
        args <- commandArgs(trailingOnly = TRUE)
        data_path <- args[[1]]
        out_path <- args[[2]]
        width_px <- as.numeric(args[[3]])
        height_px <- as.numeric(args[[4]])
        file_format <- args[[5]]
        plot_title <- args[[6]]
        plot_subtitle <- args[[7]]
        suppressPackageStartupMessages(library(ggplot2))
        heatmap_data <- read.csv(data_path, stringsAsFactors = FALSE)
        save_plot <- function(plot_object) {
          if (file_format == "pdf") {
            ggsave(filename = out_path, plot = plot_object, device = "pdf", width = width_px / 100, height = height_px / 100, units = "in", bg = "white")
          } else {
            ggsave(filename = out_path, plot = plot_object, device = "png", width = width_px / 100, height = height_px / 100, units = "in", dpi = 100, bg = "white")
          }
        }
        if (nrow(heatmap_data) == 0) {
          p_empty <- ggplot() + annotate("text", x = 0, y = 0.1, label = plot_title, size = 8, family = "__R_UI_FAMILY__", fontface = "bold", colour = "#102033") + annotate("text", x = 0, y = -0.28, label = "No ranked genes are available for the current heatmap view.", size = 5.2, family = "__R_UI_FAMILY__", colour = "#64748b") + xlim(-1, 1) + ylim(-1, 1) + theme_void()
          save_plot(p_empty)
          quit(save = "no")
        }
        metric_table <- unique(heatmap_data[, c("metric", "metric_group", "x_position")])
        metric_table <- metric_table[order(metric_table$x_position), , drop = FALSE]
        metric_table$plot_x_position <- seq_len(nrow(metric_table))
        metric_levels <- metric_table$metric
        metric_positions <- metric_table$plot_x_position
        gene_levels <- unique(heatmap_data$gene_label)
        heatmap_data$metric <- factor(heatmap_data$metric, levels = metric_levels)
        heatmap_data$gene_label <- factor(heatmap_data$gene_label, levels = rev(gene_levels))
        heatmap_data$x_position <- metric_table$plot_x_position[match(heatmap_data$metric, metric_table$metric)]
        gene_count <- length(gene_levels)
        legend_gap <- 0.86
        legend_x <- max(metric_positions) + legend_gap
        gradient_height <- max(gene_count - 0.4, 1.8)
        gradient_steps <- 160
        legend_gradient <- data.frame(x = rep(legend_x, gradient_steps), y = seq(0.64, gene_count - 0.08, length.out = gradient_steps), score = seq(0, 1, length.out = gradient_steps))
        gradient_palette <- grDevices::colorRampPalette(c("__HEATMAP_CONTINUOUS_LOW__", "__HEATMAP_CONTINUOUS_MID__", "__HEATMAP_CONTINUOUS_HIGH__"))
        legend_gradient$fill_color <- gradient_palette(gradient_steps)
        caution_y <- gene_count + 0.62
        label_x <- legend_x + 0.23
        p_heatmap <- ggplot(heatmap_data, aes(x = x_position, y = gene_label)) +
          geom_tile(aes(fill = fill_color), colour = "#f5f2eb", linewidth = 0.6, width = 0.92, height = 1.0) +
          geom_text(aes(label = display_label), colour = "__HEATMAP_TEXT_COLOR__", size = 6.9, family = "__R_UI_FAMILY__", fontface = "plain") +
          geom_tile(data = legend_gradient, inherit.aes = FALSE, aes(x = x, y = y, fill = fill_color), colour = NA, width = 0.34, height = gradient_height / gradient_steps) +
          scale_fill_identity() +
          labs(title = plot_title, x = NULL, y = NULL) +
          scale_x_continuous(breaks = metric_positions, labels = metric_levels, expand = expansion(mult = c(0.02, 0.02))) +
          scale_y_discrete(expand = expansion(mult = c(0.0, 0.12))) +
          theme_minimal(base_size = 20, base_family = "__R_UI_FAMILY__") +
          coord_cartesian(clip = "off") +
          theme(text = element_text(family = "__R_UI_FAMILY__"), plot.title = element_text(size = 31, face = "bold", hjust = 0.5, colour = "#102033", margin = margin(6, 0, 0, 0)), panel.grid = element_blank(), axis.text.x = element_text(size = 17.5, angle = 0, hjust = 0.5, colour = "#22303c", face = "bold", margin = margin(2, 0, 0, 0)), axis.text.y = element_text(size = 18, colour = "#22303c", face = "plain"), plot.margin = margin(4, 122, 24, 22)) +
          annotate("rect", xmin = legend_x - 0.17, xmax = legend_x + 0.17, ymin = caution_y - 0.16, ymax = caution_y + 0.16, fill = "__HEATMAP_SIGNIFICANT_FILL__", colour = "#8d7048", linewidth = 0.45) +
          annotate("text", x = label_x, y = caution_y, label = "p<0.05", hjust = 0, vjust = 0.5, size = 6.9, family = "__R_UI_FAMILY__", colour = "#364152") +
          annotate("text", x = label_x, y = gene_count - 0.01, label = "1", hjust = 0, vjust = 0.5, size = 6.9, family = "__R_UI_FAMILY__", colour = "#364152") +
          annotate("text", x = label_x, y = 0.60, label = "0.05", hjust = 0, vjust = 0.5, size = 6.9, family = "__R_UI_FAMILY__", colour = "#364152")
        save_plot(p_heatmap)
    """.replace("__R_UI_FAMILY__", R_UI_FAMILY).replace("__HEATMAP_CONTINUOUS_LOW__", HEATMAP_CONTINUOUS_LOW).replace("__HEATMAP_CONTINUOUS_MID__", HEATMAP_CONTINUOUS_MID).replace("__HEATMAP_CONTINUOUS_HIGH__", HEATMAP_CONTINUOUS_HIGH).replace("__HEATMAP_TEXT_COLOR__", HEATMAP_TEXT_COLOR).replace("__HEATMAP_SIGNIFICANT_FILL__", HEATMAP_SIGNIFICANT_FILL)
    return _render_r_figure(export, r_script, width=width, height=height, fmt=fmt, title="MR Sensitivity Analysis", subtitle="", prefix="scmr_heatmap_")


def _render_mr_heatmap_png_with_pil(export: pd.DataFrame, width: int, height: int) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    _draw_centered_text(draw, width // 2, 72, "MR Sensitivity Analysis", fill="#102033", size=42, bold=True)
    if export.empty:
        _draw_centered_text(draw, width // 2, max(120, height // 2 - 12), "No ranked genes are available for the current heatmap view.", fill="#64748b", size=28)
        return _save_png(image)
    genes = export["gene_label"].drop_duplicates().tolist()
    metric_table = export[["metric", "metric_group", "x_position"]].drop_duplicates().sort_values("x_position")
    metrics = metric_table["metric"].tolist()
    legend_width = 132 if width >= 840 else 108
    compact_note = height < 520
    left = 210
    top = 96 if height >= 520 else 98
    cell_w = max(112, (width - left - 24 - legend_width) // max(len(metrics), 1))
    cell_h = max(28, min(82, (height - top - 26) // max(len(genes), 1)))
    x_lookup: dict[str, int] = {}
    x_cursor = left
    for _, metric_row in metric_table.iterrows():
        metric = str(metric_row["metric"])
        x_lookup[metric] = x_cursor
        x_cursor += cell_w
    for metric in metrics:
        _draw_centered_text(draw, x_lookup[metric] + (cell_w - 10) // 2, top - 6, metric, fill="#364152", size=20 if compact_note else 24, bold=True)
    lookup = {(str(row["gene_label"]), str(row["metric"])): row for _, row in export.iterrows()}
    for row_idx, gene in enumerate(genes):
        y0 = top + row_idx * cell_h
        _draw_text(draw, (28, y0 + cell_h // 3), gene, fill="#22303c", size=20 if compact_note else 28, bold=True)
        for metric in metrics:
            row = lookup[(gene, metric)]
            x0 = x_lookup[metric]
            draw.rectangle((x0, y0, x0 + cell_w - 10, y0 + cell_h), fill=row["fill_color"])
            _draw_text(draw, (x0 + 16, y0 + cell_h // 3), str(row["display_label"]), fill=HEATMAP_TEXT_COLOR, size=24 if compact_note else 34, bold=False)
    _draw_heatmap_note(draw, left=left + len(metrics) * cell_w + 6, top=top, width=legend_width - 20, body_bottom=top + len(genes) * cell_h - 10, compact=compact_note)
    return _save_png(image)


def _draw_heatmap_note(draw: ImageDraw.ImageDraw, left: int, top: int, width: int, body_bottom: int, compact: bool = False) -> None:
    bar_width = max(24, width // 2)
    bar_left = left + max((width - bar_width) // 2, 0)
    bar_top = top + (40 if compact else 52)
    bar_bottom = max(bar_top + 120, body_bottom - 44)
    steps = max(bar_bottom - bar_top, 1)
    for idx in range(steps):
        ratio = 1.0 - (idx / max(steps - 1, 1))
        fill_color, _ = _continuous_heatmap_color(ratio)
        draw.line((bar_left, bar_top + idx, bar_left + bar_width, bar_top + idx), fill=fill_color, width=1)
    draw.rounded_rectangle((bar_left, bar_top, bar_left + bar_width, bar_bottom), radius=10, outline="#d7d2c8", width=1)
    caution_size = 18 if compact else 22
    draw.rounded_rectangle((bar_left, top, bar_left + bar_width, top + caution_size), radius=5, fill=HEATMAP_SIGNIFICANT_FILL, outline="#8d7048", width=1)
    label_left = bar_left + bar_width + 4
    _draw_text(draw, (label_left, top), "p<0.05", fill="#4a5561", size=24 if compact else 30, bold=False)
    _draw_text(draw, (label_left, bar_top - 6), "1", fill="#4a5561", size=24 if compact else 30, bold=False)
    _draw_text(draw, (label_left, bar_bottom - 30), "0.05", fill="#4a5561", size=24 if compact else 30, bold=False)


def _build_heatmap_export(selected: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict] = []
    for _, row in selected.iterrows():
        gene_label = str(row["_gene_label"])
        for metric, label, metric_group, x_position in HEATMAP_METRICS:
            value = _coerce_metric_value(row.get(metric))
            semantics = _heatmap_cell_semantics(metric, value)
            rows.append(
                {
                    "gene_label": gene_label,
                    "metric_key": metric,
                    "metric": label,
                    "metric_group": metric_group,
                    "x_position": x_position,
                    "display_label": _format_heatmap_value(value),
                    "fill_color": semantics["fill_color"],
                    "text_color": semantics["text_color"],
                    "state_label": semantics["state_label"],
                    "state_kind": semantics["state_kind"],
                }
            )
    return pd.DataFrame(rows)


def _format_heatmap_value(value: Optional[float]) -> str:
    if value is None:
        return "NA"
    if value < 0.001:
        return f"{value:.1e}"
    if value < 0.01:
        return f"{value:.3f}"
    return f"{value:.2f}"


def _heatmap_cell_semantics(metric: str, value: Optional[float]) -> dict[str, str]:
    if value is None:
        fill_color, text_color = HEATMAP_ROBUSTNESS_STATES["na"]
        return {"fill_color": fill_color, "text_color": text_color, "state_label": "NA", "state_kind": "na"}
    if metric in {"pval", "fdr"}:
        if value > 0.05:
            return {"fill_color": "#a8adb3", "text_color": HEATMAP_TEXT_COLOR, "state_label": "Fail", "state_kind": "fail"}
        fill_color, text_color = _continuous_heatmap_color(1.0 - min(max(value, 0.0), 0.05) / 0.05)
        return {"fill_color": fill_color, "text_color": text_color, "state_label": "Continuous", "state_kind": "continuous"}
    if value < 0.05:
        fill_color, _ = HEATMAP_ROBUSTNESS_STATES["significant"]
        state_kind = "significant"
        state_label = "p<0.05"
    else:
        fill_color, _ = _continuous_heatmap_color(min(max((value - 0.05) / 0.95, 0.0), 1.0))
        state_kind = "continuous"
        state_label = "Continuous"
    return {"fill_color": fill_color, "text_color": HEATMAP_TEXT_COLOR, "state_label": state_label, "state_kind": state_kind}


def _heatmap_cell_style(metric: str, value: Optional[float]) -> Tuple[str, str]:
    semantics = _heatmap_cell_semantics(metric, value)
    return semantics["fill_color"], semantics["text_color"]


def _continuous_heatmap_color(ratio: float) -> Tuple[str, str]:
    ratio = min(max(float(ratio), 0.0), 1.0)
    if ratio <= 0.5:
        return _interpolate_color(HEATMAP_CONTINUOUS_LOW, HEATMAP_CONTINUOUS_MID, ratio / 0.5)
    return _interpolate_color(HEATMAP_CONTINUOUS_MID, HEATMAP_CONTINUOUS_HIGH, (ratio - 0.5) / 0.5)


def _interpolate_color(start: str, end: str, ratio: float) -> Tuple[str, str]:
    ratio = min(max(float(ratio), 0.0), 1.0)
    start_rgb = np.array(_hex_to_rgb(start), dtype=float)
    end_rgb = np.array(_hex_to_rgb(end), dtype=float)
    rgb = np.round(start_rgb + ratio * (end_rgb - start_rgb)).astype(int)
    return "#{:02x}{:02x}{:02x}".format(*rgb.tolist()), HEATMAP_TEXT_COLOR
