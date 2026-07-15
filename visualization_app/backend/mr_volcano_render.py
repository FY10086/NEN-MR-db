"""
Volcano plot rendering for MR results.
"""
from __future__ import annotations

from typing import Optional, Sequence

import numpy as np
import pandas as pd
from PIL import ImageDraw

from .mr_common import normalize_gene_set, select_volcano_rows
from .render_core import (
    R_UI_FAMILY,
    _draw_centered_text,
    _draw_dashed_line,
    _draw_right_aligned_text,
    _draw_text,
    _draw_volcano_y_ticks,
    _map_linear,
    _new_canvas,
    _render_r_figure,
    _save_png,
    logger,
    png_to_pdf_bytes,
)

VOLCANO_P_CUTOFF = 0.05
VOLCANO_TOP_N = 10
VOLCANO_X_CAP_QUANTILE = 0.995
VOLCANO_LABELS_PER_SIDE = 5


def render_mr_volcano_png(
    frame: pd.DataFrame,
    width: int = 1800,
    height: int = 1300,
    highlight_genes: Optional[Sequence[str]] = None,
) -> bytes:
    return render_mr_volcano_figure(frame, width=width, height=height, highlight_genes=highlight_genes, fmt="png")


def render_mr_volcano_pdf(
    frame: pd.DataFrame,
    width: int = 1800,
    height: int = 1300,
    highlight_genes: Optional[Sequence[str]] = None,
) -> bytes:
    return render_mr_volcano_figure(frame, width=width, height=height, highlight_genes=highlight_genes, fmt="pdf")


def render_mr_volcano_figure(
    frame: pd.DataFrame,
    width: int,
    height: int,
    highlight_genes: Optional[Sequence[str]],
    fmt: str,
) -> bytes:
    selected = select_volcano_rows(frame)
    normalized_highlights = normalize_gene_set(highlight_genes)
    selected["_volcano_base_category"] = selected.apply(_volcano_category, axis=1)
    selected["_volcano_category"] = selected["_volcano_base_category"]
    if normalized_highlights:
        highlight_mask = selected["_gene_label"].str.upper().isin(normalized_highlights)
        selected.loc[highlight_mask, "_volcano_category"] = "Selected"
    selected = _attach_volcano_labels(selected, normalized_highlights)
    auto_label_mask = selected["_volcano_label_group"] == "auto"
    selected.loc[auto_label_mask, "_volcano_category"] = "Top hits"
    selected.loc[selected["_volcano_label_group"] == "highlight", "_volcano_category"] = "Selected"

    export = selected.loc[
        :,
        [
            "_gene_label",
            "_beta",
            "_pval",
            "_neg_log10_p",
            "_volcano_category",
            "_volcano_label",
            "_volcano_label_x",
            "_volcano_label_y",
            "_volcano_label_group",
            "_volcano_label_hjust",
        ],
    ].copy()
    export.columns = ["gene_label", "beta", "pval", "neg_log10_p", "category", "label", "label_x", "label_y", "label_group", "label_hjust"]
    try:
        return _render_mr_volcano_with_r(export, width=width, height=height, fmt=fmt)
    except Exception as exc:
        logger.warning("R volcano rendering failed, falling back to PIL renderer: %s", exc)
    png_payload = _render_mr_volcano_png_with_pil(selected, width=width, height=height)
    return png_payload if fmt == "png" else png_to_pdf_bytes(png_payload)


def _render_mr_volcano_with_r(export: pd.DataFrame, width: int, height: int, fmt: str) -> bytes:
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
        suppressPackageStartupMessages(library(ggrepel))
        volcano_data <- read.csv(data_path, stringsAsFactors = FALSE)
        save_plot <- function(plot_object) {
          if (file_format == "pdf") {
            cairo_pdf(out_path, width = width_px / 100, height = height_px / 100, bg = "white")
          } else {
            png(out_path, width = width_px, height = height_px, units = "px", res = 100, bg = "white")
          }
          print(plot_object)
          dev.off()
        }
        if (nrow(volcano_data) == 0) {
          p_empty <- ggplot() + annotate("text", x = 0, y = 0.1, label = plot_title, size = 10, family = "__R_UI_FAMILY__", fontface = "bold", colour = "#102033") + annotate("text", x = 0, y = -0.28, label = "No eligible MR effect-size rows are available for the current volcano view.", size = 6.2, family = "__R_UI_FAMILY__", colour = "#64748b") + xlim(-1, 1) + ylim(-1, 1) + theme_void()
          save_plot(p_empty)
          quit(save = "no")
        }
        volcano_data$category <- factor(volcano_data$category, levels = c("NS", "Negative", "Positive", "Top hits", "Selected"))
        abs_beta <- abs(volcano_data$beta)
        clean_number <- function(value) {
          formatted <- format(round(value, 2), nsmall = 2, trim = TRUE, scientific = FALSE)
          formatted <- sub("0+$", "", formatted)
          formatted <- sub("\\\\.$", "", formatted)
          ifelse(formatted == "-0", "0", formatted)
        }
        nice_axis_cap <- function(value) {
          if (!is.finite(value) || value <= 0) return(0.2)
          steps <- c(0.05, 0.1, 0.2, 0.25, 0.5, 1, 2, 5, 10)
          for (step in steps) {
            cap <- ceiling(value / step) * step
            if (cap / step <= 10) return(max(cap, 0.2))
          }
          magnitude <- 10 ^ floor(log10(value))
          ceiling(value / magnitude) * magnitude
        }
        x_cap <- as.numeric(stats::quantile(abs_beta, probs = __VOLCANO_X_CAP_QUANTILE__, na.rm = TRUE, names = FALSE))
        if (!is.finite(x_cap) || x_cap <= 0) x_cap <- max(abs_beta, na.rm = TRUE)
        x_cap <- nice_axis_cap(max(x_cap, 0.2))
        x_limit <- asinh(x_cap)
        volcano_data$beta_plot <- asinh(volcano_data$beta)
        label_data <- subset(volcano_data, nzchar(label))
        label_data$label_x_plot <- asinh(label_data$label_x)
        label_data$nudge_x_plot <- label_data$label_x_plot - label_data$beta_plot
        label_data$nudge_y <- label_data$label_y - label_data$neg_log10_p
        auto_label_data <- subset(label_data, label_group == "auto")
        highlight_label_data <- subset(label_data, label_group == "highlight")
        top_hit_data <- subset(volcano_data, category == "Top hits")
        highlight_point_data <- subset(volcano_data, category == "Selected")
        if (file_format == "pdf" && !requireNamespace("ggrastr", quietly = TRUE)) {
          stop("ggrastr is required for rasterized MR volcano PDF point layers")
        }
        base_point_layer <- if (file_format == "pdf") {
          ggrastr::geom_point_rast(aes(colour = category), size = 2.2, alpha = 0.82, raster.dpi = 120)
        } else {
          geom_point(aes(colour = category), size = 2.2, alpha = 0.82)
        }
        beta_breaks <- seq(-x_cap, x_cap, length.out = 5)
        beta_break_labels <- vapply(beta_breaks, clean_number, character(1))
        add_label_layer <- function(plot_object, data_frame, label_colour, label_fill, label_size) {
          if (nrow(data_frame) == 0) return(plot_object)
          plot_object + geom_label_repel(data = data_frame, aes(x = beta_plot, y = neg_log10_p, label = label), inherit.aes = FALSE, size = label_size, family = "__R_UI_FAMILY__", fontface = "italic", colour = label_colour, fill = label_fill, direction = "y", nudge_x = data_frame$nudge_x_plot, nudge_y = data_frame$nudge_y, box.padding = 0.09, point.padding = 0.025, force = 0.22, force_pull = 2.8, max.overlaps = 20, max.iter = 40000, min.segment.length = 0, segment.color = NA, label.size = 0.22, seed = 42, show.legend = FALSE)
        }
        p_volcano <- ggplot(volcano_data, aes(x = beta_plot, y = neg_log10_p)) +
          geom_hline(yintercept = -log10(__VOLCANO_P_CUTOFF__), linetype = "dashed", linewidth = 0.65, colour = "#98A2B3") +
          base_point_layer +
          geom_point(data = top_hit_data, inherit.aes = FALSE, aes(x = beta_plot, y = neg_log10_p), size = 3.5, shape = 21, stroke = 0.6, fill = "#e6dcc8", colour = "#9d8969", alpha = 0.95, show.legend = FALSE) +
          geom_point(data = highlight_point_data, inherit.aes = FALSE, aes(x = beta_plot, y = neg_log10_p), size = 4.4, shape = 21, stroke = 0.9, fill = "#d7e6de", colour = "#5d7f72", alpha = 1.0, show.legend = FALSE) +
          scale_color_manual(values = c("NS" = "#C7CDD4", "Negative" = "#8EA6C9", "Positive" = "#D3A27F", "Top hits" = "#9d8969", "Selected" = "#5d7f72")) +
          scale_x_continuous(breaks = asinh(beta_breaks), labels = beta_break_labels, expand = expansion(mult = c(0.02, 0.03))) +
          scale_y_continuous(expand = expansion(mult = c(0.04, 0.12))) +
          labs(title = plot_title, x = "Beta", y = expression(-log[10](P)), colour = NULL) +
          coord_cartesian(xlim = c(-x_limit, x_limit), clip = "off") +
          theme_minimal(base_size = 22, base_family = "__R_UI_FAMILY__") +
          theme(text = element_text(family = "__R_UI_FAMILY__"), plot.title = element_text(size = 32, face = "bold", hjust = 0.5, colour = "#102033", margin = margin(0, 0, 2, 0)), panel.grid.minor = element_blank(), panel.grid.major = element_line(colour = "#e6e9ee", linewidth = 0.42), axis.text = element_text(size = 20.5, colour = "#22303c"), axis.title = element_text(size = 24.5, colour = "#102033"), legend.position = "bottom", legend.text = element_text(size = 18), plot.margin = margin(16, 68, 18, 68))
        p_volcano <- add_label_layer(p_volcano, auto_label_data, "#364152", "#ffffff", 6.0)
        p_volcano <- add_label_layer(p_volcano, highlight_label_data, "#2f5d50", "#eef5f1", 6.3)
        save_plot(p_volcano)
    """.replace("__R_UI_FAMILY__", R_UI_FAMILY).replace("__VOLCANO_P_CUTOFF__", f"{VOLCANO_P_CUTOFF:.2f}").replace("__VOLCANO_X_CAP_QUANTILE__", f"{VOLCANO_X_CAP_QUANTILE:.3f}")
    return _render_r_figure(export, r_script, width=width, height=height, fmt=fmt, title="MR Volcano Plot", subtitle="", prefix="scmr_volcano_")


def _render_mr_volcano_png_with_pil(selected: pd.DataFrame, width: int, height: int) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    _draw_centered_text(draw, width // 2, 18, "MR Volcano Plot", fill="#102033", size=44, bold=True)
    if selected.empty:
        _draw_centered_text(draw, width // 2, max(120, height // 2 - 12), "No eligible MR effect-size rows are available for the current volcano view.", fill="#64748b", size=28)
        return _save_png(image)

    left = 150
    top = 92
    right = width - 110
    bottom = height - 170
    abs_beta = np.abs(selected["_beta"].to_numpy(dtype=float))
    x_cap = float(np.nanquantile(abs_beta, VOLCANO_X_CAP_QUANTILE)) if abs_beta.size else 0.0
    if not np.isfinite(x_cap) or x_cap <= 0:
        x_cap = float(np.nanmax(abs_beta)) if abs_beta.size else 0.0
    x_cap = _nice_volcano_axis_cap(max(x_cap, 0.2))
    x_min = -np.arcsinh(x_cap)
    x_max = np.arcsinh(x_cap)
    y_max = max(float(selected["_neg_log10_p"].max()) * 1.08, 1.6)
    sig_y = _map_linear(-np.log10(VOLCANO_P_CUTOFF), 0.0, y_max, bottom, top)
    _draw_dashed_line(draw, left, sig_y, right, sig_y, fill="#98A2B3")
    draw.line((left, bottom, right, bottom), fill="#b8c1cc", width=2)
    draw.line((left, top, left, bottom), fill="#b8c1cc", width=2)
    _draw_volcano_asinh_x_ticks(draw, left, right, bottom, x_cap)
    _draw_volcano_y_ticks(draw, left, top, bottom, 0.0, y_max)

    for _, row in selected.iterrows():
        x = _map_linear(float(np.arcsinh(float(row["_beta"]))), x_min, x_max, left, right)
        y = _map_linear(float(row["_neg_log10_p"]), 0.0, y_max, bottom, top)
        color = _volcano_point_color(row.get("_volcano_category", "NS"))
        category = row.get("_volcano_category", "NS")
        if category == "Selected":
            radius = 12
            outline = "#5d7f72"
            width_px = 3
        elif category == "Top hits":
            radius = 10
            outline = "#9d8969"
            width_px = 2
        else:
            radius = 6
            outline = color
            width_px = 1
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color, outline=outline, width=width_px)
        label = str(row.get("_volcano_label", "")).strip()
        if label:
            label_x = _map_linear(float(np.arcsinh(float(row["_volcano_label_x"]))), x_min, x_max, left, right)
            label_y = _map_linear(float(row["_volcano_label_y"]), 0.0, y_max, bottom, top)
            delta = np.hypot(label_x - x, label_y - y)
            if delta > 26:
                draw.line((x, y, label_x, label_y), fill="#98A2B3", width=2)
            if row.get("_volcano_label_group") == "highlight":
                text_fill = "#2f5d50"
                font_size = 38
            else:
                text_fill = "#364152"
                font_size = 34
            if float(row.get("_volcano_label_hjust", 0.0)) >= 1.0:
                _draw_right_aligned_text(draw, label_x, label_y - 12, label, fill=text_fill, size=font_size, bold=True)
            else:
                _draw_text(draw, (label_x, label_y - 12), label, fill=text_fill, size=font_size, bold=True)

    _draw_centered_text(draw, (left + right) // 2, height - 112, "Beta", fill="#1a1a1a", size=36, bold=True)
    _draw_text(draw, (24, top - 30), "-log10(P)", fill="#1a1a1a", size=36, bold=True)
    return _save_png(image)


def _volcano_category(row: pd.Series) -> str:
    if row["_pval"] > VOLCANO_P_CUTOFF:
        return "NS"
    return "Negative" if row["_beta"] < 0 else "Positive"


def _attach_volcano_labels(selected: pd.DataFrame, highlight_genes: set[str]) -> pd.DataFrame:
    labeled = selected.copy()
    labeled["_volcano_label"] = ""
    labeled["_volcano_label_group"] = ""
    labeled["_volcano_label_x"] = np.nan
    labeled["_volcano_label_y"] = np.nan
    labeled["_volcano_label_hjust"] = np.nan
    if labeled.empty:
        return labeled

    y_max = max(float(labeled["_neg_log10_p"].max()) * 1.08, 1.6)
    x_span = max(float(labeled["_beta"].max()) - float(labeled["_beta"].min()), 0.35)
    auto_negative = labeled.loc[labeled["_volcano_base_category"] == "Negative"].sort_values(["_pval", "_gene_label"], kind="stable").head(VOLCANO_TOP_N)
    auto_positive = labeled.loc[labeled["_volcano_base_category"] == "Positive"].sort_values(["_pval", "_gene_label"], kind="stable").head(VOLCANO_TOP_N)
    auto_index = set(auto_negative.index.tolist() + auto_positive.index.tolist())
    highlight_index = set(labeled.index[labeled["_gene_label"].str.upper().isin(highlight_genes)].tolist())
    remaining_highlights = [idx for idx in labeled.sort_values(["_pval", "_gene_label"], kind="stable").index.tolist() if idx in highlight_index]
    remaining_negative_highlights = []
    remaining_positive_highlights = []
    for idx in remaining_highlights:
        if float(labeled.at[idx, "_beta"]) < 0:
            remaining_negative_highlights.append(idx)
        else:
            remaining_positive_highlights.append(idx)
    left_used = _assign_volcano_side_labels(labeled, side="left", indices=remaining_negative_highlights, group="highlight", x_span=x_span, y_max=y_max, limit=VOLCANO_LABELS_PER_SIDE)
    if VOLCANO_LABELS_PER_SIDE - left_used > 0:
        _assign_volcano_side_labels(labeled, side="left", indices=auto_negative.index.tolist(), group="auto", x_span=x_span, y_max=y_max, start_rank=left_used, limit=VOLCANO_LABELS_PER_SIDE - left_used)
    right_used = _assign_volcano_side_labels(labeled, side="right", indices=remaining_positive_highlights, group="highlight", x_span=x_span, y_max=y_max, limit=VOLCANO_LABELS_PER_SIDE)
    if VOLCANO_LABELS_PER_SIDE - right_used > 0:
        _assign_volcano_side_labels(labeled, side="right", indices=auto_positive.index.tolist(), group="auto", x_span=x_span, y_max=y_max, start_rank=right_used, limit=VOLCANO_LABELS_PER_SIDE - right_used)
    overlap_highlights = auto_index & highlight_index
    if overlap_highlights:
        labeled.loc[list(overlap_highlights), "_volcano_label_group"] = "highlight"
    _spread_volcano_side_labels(labeled, side="left", y_max=y_max)
    _spread_volcano_side_labels(labeled, side="right", y_max=y_max)
    return labeled


def _assign_volcano_side_labels(
    frame: pd.DataFrame,
    side: str,
    indices: Sequence[int],
    group: str,
    x_span: float,
    y_max: float,
    start_rank: int = 0,
    limit: Optional[int] = None,
) -> int:
    valid_indices = [idx for idx in indices if idx in frame.index]
    if not valid_indices:
        return 0
    base_x_offsets = [0.0018, 0.0026, 0.0033, 0.0022, 0.0029]
    base_y_offsets = [0.0010, 0.0028, 0.0055, 0.0082, 0.0115]
    hjust = 1.0 if side == "left" else 0.0
    count = 0
    for offset, idx in enumerate(valid_indices):
        if limit is not None and count >= limit:
            break
        rank = start_rank + offset
        x_offset = base_x_offsets[rank % len(base_x_offsets)] * x_span
        y_offset = base_y_offsets[min(rank, len(base_y_offsets) - 1)] * max(y_max, 1.0)
        beta_value = float(frame.at[idx, "_beta"])
        neg_log10_value = float(frame.at[idx, "_neg_log10_p"])
        frame.at[idx, "_volcano_label"] = str(frame.at[idx, "_gene_label"])
        frame.at[idx, "_volcano_label_group"] = group
        frame.at[idx, "_volcano_label_x"] = beta_value - x_offset if side == "left" else beta_value + x_offset
        frame.at[idx, "_volcano_label_y"] = min(neg_log10_value + y_offset, y_max * 0.97)
        frame.at[idx, "_volcano_label_hjust"] = hjust
        count += 1
    return count


def _spread_volcano_side_labels(frame: pd.DataFrame, side: str, y_max: float) -> None:
    mask = (frame["_volcano_label"] != "") & ((frame["_volcano_label_hjust"] == 1.0) if side == "left" else (frame["_volcano_label_hjust"] == 0.0))
    side_frame = frame.loc[mask].sort_values("_volcano_label_y", ascending=False)
    if side_frame.empty:
        return
    min_gap = max(y_max * 0.025, 0.14)
    upper = y_max * 0.97
    lower = y_max * 0.10
    previous_y = upper + min_gap
    for idx, row in side_frame.iterrows():
        adjusted = min(min(float(row["_volcano_label_y"]), upper), previous_y - min_gap)
        adjusted = max(adjusted, lower)
        frame.at[idx, "_volcano_label_y"] = adjusted
        previous_y = adjusted


def _volcano_point_color(category: str) -> str:
    return {"NS": "#C7CDD4", "Negative": "#8EA6C9", "Positive": "#D3A27F", "Top hits": "#9d8969", "Selected": "#5d7f72"}.get(category, "#607080")


def _draw_volcano_asinh_x_ticks(draw: ImageDraw.ImageDraw, left: int, right: int, baseline_y: int, axis_cap: float) -> None:
    breaks = np.linspace(-axis_cap, axis_cap, 5)
    x_min = -float(np.arcsinh(axis_cap))
    x_max = float(np.arcsinh(axis_cap))
    for value in breaks:
        x = int(_map_linear(float(np.arcsinh(value)), x_min, x_max, left, right))
        draw.line((x, baseline_y - 6, x, baseline_y + 6), fill="#8b98a8", width=1)
        _draw_centered_text(draw, x, baseline_y + 14, _format_volcano_tick(float(value)), fill="#425466", size=22)


def _nice_volcano_axis_cap(value: float) -> float:
    if not np.isfinite(value) or value <= 0:
        return 0.2
    for step in (0.05, 0.1, 0.2, 0.25, 0.5, 1.0, 2.0, 5.0, 10.0):
        cap = float(np.ceil(value / step) * step)
        if cap / step <= 10:
            return max(cap, 0.2)
    magnitude = 10 ** np.floor(np.log10(value))
    return float(np.ceil(value / magnitude) * magnitude)


def _format_volcano_tick(value: float) -> str:
    if abs(value) < 0.005:
        value = 0.0
    return f"{value:.2f}".rstrip("0").rstrip(".")
