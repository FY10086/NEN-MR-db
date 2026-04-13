"""
MR-specific rendering helpers extracted from simple_render.
"""
from __future__ import annotations

from typing import Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from .simple_render import (
    R_UI_FAMILY,
    _coerce_metric_value,
    _draw_centered_text,
    _draw_dashed_line,
    _draw_forest_grid,
    _draw_forest_legend,
    _draw_forest_ticks,
    _draw_right_aligned_text,
    _draw_text,
    _draw_volcano_asinh_x_ticks,
    _draw_volcano_y_ticks,
    _gene_labels,
    _hex_to_rgb,
    _map_linear,
    _new_canvas,
    _numeric_series,
    _render_r_figure,
    _save_png,
    logger,
    png_to_pdf_bytes,
)
from PIL import ImageDraw


FOREST_POINT_SIG_COLOR = "#c23b3b"
FOREST_POINT_NONSIG_COLOR = "#9aa0a6"
FOREST_ROW_LOWER_FILL = "#dbe9e1"
FOREST_ROW_HIGHER_FILL = "#efe2cf"
HEATMAP_NEUTRAL_FILL = "#93ad7a"
HEATMAP_CONTINUOUS_LOW = "#4f7db8"
HEATMAP_CONTINUOUS_MID = "#f4f1ea"
HEATMAP_CONTINUOUS_HIGH = "#c94b4b"
HEATMAP_METRICS = [
    ("heterogeneity_pval", "Heterogeneity", "Robustness", 1.0),
    ("pleiotropy_pval", "MR Egger", "Robustness", 2.0),
    ("mrpresso_pval", "MR-PRESSO", "Robustness", 3.0),
]
HEATMAP_ROBUSTNESS_STATES = {
    "caution": (HEATMAP_NEUTRAL_FILL, "#111111"),
    "na": ("#d9ddd9", "#111111"),
}
HEATMAP_TEXT_COLOR = "#111111"
VOLCANO_P_CUTOFF = 0.05
VOLCANO_ABS_BETA_CUTOFF = 0.10
VOLCANO_TOP_N = 10
VOLCANO_X_CAP_QUANTILE = 0.995
VOLCANO_LABELS_PER_SIDE = 5


def select_forest_rows(
    frame: pd.DataFrame,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> pd.DataFrame:
    selected = _prepare_ranked_gene_frame(frame)
    if selected.empty:
        return selected

    normalized_genes = _normalize_gene_set(genes)
    selected = selected.loc[
        (selected["_or"] > 0)
        & (selected["_or_lci95"] > 0)
        & (selected["_or_uci95"] > 0)
    ].copy()
    if normalized_genes:
        selected = selected.loc[selected["_gene_label"].str.upper().isin(normalized_genes)].copy()
    else:
        selected = selected.loc[selected["_pval"] < 0.05].copy()
    if selected.empty:
        return selected

    selected = _rank_gene_rows(selected, limit=None if normalized_genes else limit)
    selected["_forest_fdr_group"] = selected.apply(_forest_fdr_group, axis=1)
    selected["_forest_or_group"] = selected.apply(_forest_or_group, axis=1)
    selected["_forest_row_fill"] = selected["_forest_or_group"].map(_forest_row_fill)
    return selected.sort_values(["_or", "_gene_label"], kind="stable").reset_index(drop=True)


def select_heatmap_rows(
    frame: pd.DataFrame,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> pd.DataFrame:
    selected = _prepare_ranked_gene_frame(frame)
    if selected.empty:
        return selected

    normalized_genes = _normalize_gene_set(genes)
    if normalized_genes:
        selected = selected.loc[selected["_gene_label"].str.upper().isin(normalized_genes)].copy()
    else:
        selected = selected.loc[selected["_pval"] < 0.05].copy()
    if selected.empty:
        return selected
    return _rank_gene_rows(selected, limit=None if normalized_genes else limit).reset_index(drop=True)


def select_volcano_rows(frame: pd.DataFrame) -> pd.DataFrame:
    selected = _prepare_ranked_gene_frame(frame)
    if selected.empty:
        return selected
    selected = selected.dropna(subset=["_beta", "_pval"]).copy()
    selected = selected.loc[selected["_pval"] > 0].copy()
    if selected.empty:
        return selected
    selected = _rank_gene_rows(selected)
    selected["_neg_log10_p"] = -np.log10(np.clip(selected["_pval"], 1e-300, None))
    return selected.reset_index(drop=True)


def select_robustness_rows(
    frame: pd.DataFrame,
    limit: int = 8,
    genes: Optional[Sequence[str]] = None,
) -> pd.DataFrame:
    return select_heatmap_rows(frame, genes=genes, limit=limit)


def render_mr_forest_png(
    frame: pd.DataFrame,
    width: int = 1800,
    height: int = 1300,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> bytes:
    return render_mr_forest_figure(frame, width=width, height=height, genes=genes, limit=limit, fmt="png")


def render_mr_forest_pdf(
    frame: pd.DataFrame,
    width: int = 1800,
    height: int = 1300,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> bytes:
    return render_mr_forest_figure(frame, width=width, height=height, genes=genes, limit=limit, fmt="pdf")


def render_mr_forest_figure(
    frame: pd.DataFrame,
    width: int,
    height: int,
    genes: Optional[Sequence[str]],
    limit: int,
    fmt: str,
) -> bytes:
    selected = select_forest_rows(frame, genes=genes, limit=limit)
    title = "MR Forest Plot"
    subtitle = ""

    export = selected.loc[
        :,
        [
            "_gene_label",
            "_or",
            "_or_lci95",
            "_or_uci95",
            "_forest_fdr_group",
            "_forest_or_group",
            "_forest_row_fill",
        ],
    ].copy()
    export.columns = ["gene_label", "or", "or_lci95", "or_uci95", "point_group", "row_group", "row_fill"]
    try:
        return _render_mr_forest_with_r(export, width=width, height=height, fmt=fmt, title=title, subtitle=subtitle)
    except (Exception,) as exc:
        logger.warning("R forest rendering failed, falling back to PIL renderer: %s", exc)
    png_payload = _render_mr_forest_png_with_pil(selected, width=width, height=height, title=title, subtitle=subtitle)
    return png_payload if fmt == "png" else png_to_pdf_bytes(png_payload)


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
    normalized_highlights = _normalize_gene_set(highlight_genes)
    selected["_volcano_base_category"] = selected.apply(_volcano_category, axis=1)
    selected["_volcano_category"] = selected["_volcano_base_category"]
    if normalized_highlights:
        highlight_mask = selected["_gene_label"].str.upper().isin(normalized_highlights)
        selected.loc[highlight_mask, "_volcano_category"] = "User selected"
    selected = _attach_volcano_labels(selected, normalized_highlights)
    auto_label_mask = selected["_volcano_label_group"] == "auto"
    selected.loc[auto_label_mask, "_volcano_category"] = "Top hits"
    selected.loc[selected["_volcano_label_group"] == "highlight", "_volcano_category"] = "User selected"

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
    export.columns = [
        "gene_label",
        "beta",
        "pval",
        "neg_log10_p",
        "category",
        "label",
        "label_x",
        "label_y",
        "label_group",
        "label_hjust",
    ]
    title = "MR Volcano Plot"
    subtitle = ""
    try:
        return _render_mr_volcano_with_r(export, width=width, height=height, fmt=fmt, title=title, subtitle=subtitle)
    except (Exception,) as exc:
        logger.warning("R volcano rendering failed, falling back to PIL renderer: %s", exc)
    png_payload = _render_mr_volcano_png_with_pil(selected, width=width, height=height, title=title, subtitle=subtitle)
    return png_payload if fmt == "png" else png_to_pdf_bytes(png_payload)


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
    title = "MR Sensitivity Analysis"
    subtitle = ""
    try:
        return _render_mr_heatmap_with_r(export, width=width, height=height, fmt=fmt, title=title, subtitle=subtitle)
    except (Exception,) as exc:
        logger.warning("R heatmap rendering failed, falling back to PIL renderer: %s", exc)
    png_payload = _render_mr_heatmap_png_with_pil(export, width=width, height=height, title=title, subtitle=subtitle)
    return png_payload if fmt == "png" else png_to_pdf_bytes(png_payload)


def render_mr_robustness_png(frame: pd.DataFrame, width: int = 960, height: int = 420) -> bytes:
    return render_mr_heatmap_png(frame, width=width, height=height, limit=8)


def _render_mr_forest_png_with_pil(
    selected: pd.DataFrame,
    width: int,
    height: int,
    title: str,
    subtitle: str,
) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    _draw_centered_text(draw, width // 2, 20, title, fill="#102033", size=40, bold=True)

    if selected.empty:
        _draw_centered_text(draw, width // 2, max(120, height // 2 - 12), "No eligible OR records are available for the current forest view.", fill="#64748b", size=28)
        return _save_png(image)

    plot_left = max(220, int(width * 0.17))
    plot_right = width - max(90, int(width * 0.09))
    top = max(138, int(height * 0.13))
    bottom = height - max(250, int(height * 0.22))
    row_height = max(34, min(78, (bottom - top) // max(len(selected), 1)))

    x_min = min(float(selected["_or_lci95"].min()), 1.0)
    x_max = max(float(selected["_or_uci95"].max()), 1.0)
    span = max(x_max - x_min, 0.25)
    padding = span * 0.08
    axis_min = max(0.01, x_min - padding)
    axis_max = x_max + padding

    one_x = _map_linear(1.0, axis_min, axis_max, plot_left, plot_right)
    _draw_dashed_line(draw, one_x, top - 10, one_x, bottom + 10, fill="#8b98a8")
    _draw_forest_grid(draw, plot_left, plot_right, top, bottom, axis_min, axis_max, len(selected), row_height)
    draw.line((plot_left, bottom + 10, plot_right, bottom + 10), fill="#b8c1cc", width=2)
    _draw_forest_ticks(draw, plot_left, plot_right, bottom + 10, axis_min, axis_max)

    for idx, (_, row) in enumerate(selected.reset_index(drop=True).iterrows()):
        y = top + idx * row_height
        point_x = _map_linear(float(row["_or"]), axis_min, axis_max, plot_left, plot_right)
        low_x = _map_linear(float(row["_or_lci95"]), axis_min, axis_max, plot_left, plot_right)
        high_x = _map_linear(float(row["_or_uci95"]), axis_min, axis_max, plot_left, plot_right)
        fill_color = row.get("_forest_row_fill", "#f2f4f7")
        point_color = _forest_point_color(row)

        draw.rounded_rectangle((26, y - row_height // 2 + 2, width - 24, y + row_height // 2 - 2), radius=16, fill=fill_color)
        _draw_right_aligned_text(draw, plot_left - 18, y - 15, str(row["_gene_label"]), fill="#364152", size=28, bold=True)
        draw.line((low_x, y, high_x, y), fill="#2c3e50", width=3)
        draw.line((low_x, y - 6, low_x, y + 6), fill="#314252", width=2)
        draw.line((high_x, y - 6, high_x, y + 6), fill="#314252", width=2)
        draw.ellipse((point_x - 9, y - 9, point_x + 9, y + 9), fill=point_color, outline=point_color)

    _draw_forest_legend(draw, width // 2 - 300, height - 166)
    _draw_centered_text(draw, (plot_left + plot_right) // 2, height - 224, "Odds Ratio (95% CI)", fill="#1a1a1a", size=30, bold=True)
    _draw_text(draw, (26, top - 46), "Gene", fill="#1a1a1a", size=30, bold=True)
    return _save_png(image)


def _render_mr_forest_with_r(
    export: pd.DataFrame,
    width: int,
    height: int,
    fmt: str,
    title: str,
    subtitle: str,
) -> bytes:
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

        forest_data <- read.csv(data_path, stringsAsFactors = FALSE)

        save_plot <- function(plot_object) {
          if (file_format == "pdf") {
            ggsave(filename = out_path, plot = plot_object, device = "pdf", width = width_px / 100, height = height_px / 100, units = "in", bg = "white")
          } else {
            ggsave(filename = out_path, plot = plot_object, device = "png", width = width_px / 100, height = height_px / 100, units = "in", dpi = 100, bg = "white")
          }
        }

        if (nrow(forest_data) == 0) {
          p_empty <- ggplot() +
            annotate("text", x = 0, y = 0.1, label = plot_title, size = 8, family = "__R_UI_FAMILY__", fontface = "bold", colour = "#102033") +
            annotate("text", x = 0, y = -0.28, label = "No eligible OR records are available for the current forest view.", size = 5.2, family = "__R_UI_FAMILY__", colour = "#64748b") +
            xlim(-1, 1) + ylim(-1, 1) +
            theme_void()
          save_plot(p_empty)
          quit(save = "no")
        }

        forest_data$row_id <- seq_len(nrow(forest_data))
        forest_data$point_group <- factor(
          forest_data$point_group,
          levels = c("FDR < 0.05", "FDR >= 0.05")
        )
        forest_data$row_group <- factor(
          forest_data$row_group,
          levels = c("OR <= 1", "OR > 1")
        )

        p_forest <- ggplot(forest_data, aes(x = or, y = row_id)) +
          geom_rect(
            aes(xmin = -Inf, xmax = Inf, ymin = row_id - 0.46, ymax = row_id + 0.46, fill = row_group),
            alpha = 1,
            colour = NA
          ) +
          geom_vline(xintercept = 1, linetype = "dashed", colour = "#778392", linewidth = 0.65) +
          geom_segment(aes(x = or_lci95, xend = or_uci95, y = row_id, yend = row_id), linewidth = 0.8, colour = "#22303c") +
          geom_segment(aes(x = or_lci95, xend = or_lci95, y = row_id - 0.13, yend = row_id + 0.13), linewidth = 0.55, colour = "#22303c") +
          geom_segment(aes(x = or_uci95, xend = or_uci95, y = row_id - 0.13, yend = row_id + 0.13), linewidth = 0.55, colour = "#22303c") +
          geom_point(aes(colour = point_group), size = 3.9) +
          scale_fill_manual(values = c("OR <= 1" = "#dbe9e1", "OR > 1" = "#efe2cf")) +
          scale_color_manual(values = c("FDR < 0.05" = "#c23b3b", "FDR >= 0.05" = "#9aa0a6")) +
          scale_y_continuous(breaks = forest_data$row_id, labels = forest_data$gene_label, expand = expansion(mult = c(0.02, 0.04))) +
          labs(title = plot_title, x = "Odds Ratio (95% CI)", y = NULL, colour = "FDR", fill = "OR") +
          guides(colour = guide_legend(order = 1, override.aes = list(size = 5)), fill = guide_legend(order = 2)) +
          theme_minimal(base_size = 18, base_family = "__R_UI_FAMILY__") +
          theme(
            text = element_text(family = "__R_UI_FAMILY__"),
            plot.title = element_text(size = 28, face = "bold", hjust = 0.5, colour = "#102033"),
            panel.grid.major.y = element_blank(),
            panel.grid.minor = element_blank(),
            panel.grid.major.x = element_line(colour = "#dde2e7", linewidth = 0.45),
            axis.text.y = element_text(size = 16.5, colour = "#22303c"),
            axis.text.x = element_text(size = 15.5, colour = "#22303c"),
            axis.title.x = element_text(size = 18.5, colour = "#102033", margin = margin(t = 10)),
            legend.position = "bottom",
            legend.box = "horizontal",
            legend.title = element_text(size = 14.5, face = "bold"),
            legend.text = element_text(size = 13.2),
            plot.margin = margin(18, 24, 28, 18)
          )

        save_plot(p_forest)
    """.replace("__R_UI_FAMILY__", R_UI_FAMILY)
    return _render_r_figure(export, r_script, width=width, height=height, fmt=fmt, title=title, subtitle=subtitle, prefix="scmr_forest_")


def _render_mr_volcano_with_r(
    export: pd.DataFrame,
    width: int,
    height: int,
    fmt: str,
    title: str,
    subtitle: str,
) -> bytes:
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
            ggsave(filename = out_path, plot = plot_object, device = "pdf", width = width_px / 100, height = height_px / 100, units = "in", bg = "white")
          } else {
            ggsave(filename = out_path, plot = plot_object, device = "png", width = width_px / 100, height = height_px / 100, units = "in", dpi = 100, bg = "white")
          }
        }

        if (nrow(volcano_data) == 0) {
          p_empty <- ggplot() +
            annotate("text", x = 0, y = 0.1, label = plot_title, size = 10, family = "__R_UI_FAMILY__", fontface = "bold", colour = "#102033") +
            annotate("text", x = 0, y = -0.28, label = "No eligible MR effect-size rows are available for the current volcano view.", size = 6.2, family = "__R_UI_FAMILY__", colour = "#64748b") +
            xlim(-1, 1) + ylim(-1, 1) +
            theme_void()
          save_plot(p_empty)
          quit(save = "no")
        }

        volcano_data$category <- factor(volcano_data$category, levels = c("NS", "Negative", "Positive", "Top hits", "User selected"))
        abs_beta <- abs(volcano_data$beta)
        x_cap <- as.numeric(stats::quantile(abs_beta, probs = __VOLCANO_X_CAP_QUANTILE__, na.rm = TRUE, names = FALSE))
        if (!is.finite(x_cap) || x_cap <= 0) {
          x_cap <- max(abs_beta, na.rm = TRUE)
        }
        x_cap <- max(x_cap, __VOLCANO_ABS_BETA_CUTOFF__ * 1.5, 0.2)
        x_limit <- asinh(x_cap)
        volcano_data$beta_plot <- asinh(volcano_data$beta)
        label_data <- subset(volcano_data, nzchar(label))
        label_data$label_x_plot <- asinh(label_data$label_x)
        label_data$nudge_x_plot <- label_data$label_x_plot - label_data$beta_plot
        label_data$nudge_y <- label_data$label_y - label_data$neg_log10_p
        auto_label_data <- subset(label_data, label_group == "auto")
        highlight_label_data <- subset(label_data, label_group == "highlight")
        top_hit_data <- subset(volcano_data, category == "Top hits")
        highlight_point_data <- subset(volcano_data, category == "User selected")
        beta_breaks <- sort(unique(c(-x_cap, -x_cap / 2, -__VOLCANO_ABS_BETA_CUTOFF__, 0, __VOLCANO_ABS_BETA_CUTOFF__, x_cap / 2, x_cap)))
        beta_breaks <- beta_breaks[is.finite(beta_breaks)]
        beta_break_labels <- sprintf("%.2f", beta_breaks)

        add_label_layer <- function(plot_object, data_frame, label_colour, label_fill, label_size) {
          if (nrow(data_frame) == 0) {
            return(plot_object)
          }
          plot_object +
            geom_label_repel(
              data = data_frame,
              aes(x = beta_plot, y = neg_log10_p, label = label),
              inherit.aes = FALSE,
              size = label_size,
              family = "__R_UI_FAMILY__",
              fontface = "italic",
              colour = label_colour,
              fill = label_fill,
              direction = "y",
              nudge_x = data_frame$nudge_x_plot,
              nudge_y = data_frame$nudge_y,
              box.padding = 0.09,
              point.padding = 0.025,
              force = 0.22,
              force_pull = 2.8,
              max.overlaps = 20,
              max.iter = 40000,
              min.segment.length = 0,
              segment.color = NA,
              label.size = 0.22,
              seed = 42,
              show.legend = FALSE
            )
        }

        p_volcano <- ggplot(volcano_data, aes(x = beta_plot, y = neg_log10_p)) +
          geom_vline(xintercept = c(asinh(-__VOLCANO_ABS_BETA_CUTOFF__), asinh(__VOLCANO_ABS_BETA_CUTOFF__)), linetype = "dashed", linewidth = 0.65, colour = "#98A2B3") +
          geom_hline(yintercept = -log10(__VOLCANO_P_CUTOFF__), linetype = "dashed", linewidth = 0.65, colour = "#98A2B3") +
          geom_point(aes(colour = category), size = 2.2, alpha = 0.82) +
          geom_point(data = top_hit_data, inherit.aes = FALSE, aes(x = beta_plot, y = neg_log10_p), size = 3.5, shape = 21, stroke = 0.6, fill = "#e6dcc8", colour = "#9d8969", alpha = 0.95, show.legend = FALSE) +
          geom_point(data = highlight_point_data, inherit.aes = FALSE, aes(x = beta_plot, y = neg_log10_p), size = 4.4, shape = 21, stroke = 0.9, fill = "#d7e6de", colour = "#5d7f72", alpha = 1.0, show.legend = FALSE) +
          scale_color_manual(values = c("NS" = "#C7CDD4", "Negative" = "#8EA6C9", "Positive" = "#D3A27F", "Top hits" = "#9d8969", "User selected" = "#5d7f72")) +
          scale_x_continuous(breaks = asinh(beta_breaks), labels = beta_break_labels, expand = expansion(mult = c(0.02, 0.03))) +
          scale_y_continuous(expand = expansion(mult = c(0.04, 0.12))) +
          labs(title = plot_title, x = "Beta", y = expression(-log[10](P)), colour = NULL) +
          coord_cartesian(xlim = c(-x_limit, x_limit), clip = "off") +
          theme_minimal(base_size = 22, base_family = "__R_UI_FAMILY__") +
          theme(
            text = element_text(family = "__R_UI_FAMILY__"),
            plot.title = element_text(size = 32, face = "bold", hjust = 0.5, colour = "#102033", margin = margin(0, 0, 2, 0)),
            panel.grid.minor = element_blank(),
            panel.grid.major = element_line(colour = "#e6e9ee", linewidth = 0.42),
            axis.text = element_text(size = 20.5, colour = "#22303c"),
            axis.title = element_text(size = 24.5, colour = "#102033"),
            legend.position = "bottom",
            legend.text = element_text(size = 18),
            plot.margin = margin(16, 68, 18, 68)
          )

        p_volcano <- add_label_layer(p_volcano, auto_label_data, "#364152", "#ffffff", 6.0)
        p_volcano <- add_label_layer(p_volcano, highlight_label_data, "#2f5d50", "#eef5f1", 6.3)

        save_plot(p_volcano)
    """
    r_script = r_script.replace("__R_UI_FAMILY__", R_UI_FAMILY)
    r_script = r_script.replace("__VOLCANO_P_CUTOFF__", f"{VOLCANO_P_CUTOFF:.2f}")
    r_script = r_script.replace("__VOLCANO_ABS_BETA_CUTOFF__", f"{VOLCANO_ABS_BETA_CUTOFF:.2f}")
    r_script = r_script.replace("__VOLCANO_X_CAP_QUANTILE__", f"{VOLCANO_X_CAP_QUANTILE:.3f}")
    return _render_r_figure(export, r_script, width=width, height=height, fmt=fmt, title=title, subtitle=subtitle, prefix="scmr_volcano_")


def _render_mr_heatmap_with_r(
    export: pd.DataFrame,
    width: int,
    height: int,
    fmt: str,
    title: str,
    subtitle: str,
) -> bytes:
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
          p_empty <- ggplot() +
            annotate("text", x = 0, y = 0.1, label = plot_title, size = 8, family = "__R_UI_FAMILY__", fontface = "bold", colour = "#102033") +
            annotate("text", x = 0, y = -0.28, label = "No ranked genes are available for the current heatmap view.", size = 5.2, family = "__R_UI_FAMILY__", colour = "#64748b") +
            xlim(-1, 1) + ylim(-1, 1) +
            theme_void()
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
        legend_gradient <- data.frame(
          x = rep(legend_x, gradient_steps),
          y = seq(0.64, gene_count - 0.08, length.out = gradient_steps),
          score = seq(0, 1, length.out = gradient_steps)
        )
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
          theme(
            text = element_text(family = "__R_UI_FAMILY__"),
            plot.title = element_text(size = 31, face = "bold", hjust = 0.5, colour = "#102033", margin = margin(6, 0, 0, 0)),
            panel.grid = element_blank(),
            axis.text.x = element_text(size = 17.5, angle = 0, hjust = 0.5, colour = "#22303c", face = "bold", margin = margin(2, 0, 0, 0)),
            axis.text.y = element_text(size = 18, colour = "#22303c", face = "plain"),
            plot.margin = margin(4, 122, 24, 22)
          ) +
          annotate("rect", xmin = legend_x - 0.17, xmax = legend_x + 0.17, ymin = caution_y - 0.16, ymax = caution_y + 0.16, fill = "__HEATMAP_NEUTRAL_FILL__", colour = "#6f8660", linewidth = 0.45) +
          annotate("text", x = label_x, y = caution_y, label = "Caution", hjust = 0, vjust = 0.5, size = 6.9, family = "__R_UI_FAMILY__", colour = "#364152") +
          annotate("text", x = label_x, y = gene_count - 0.01, label = "1", hjust = 0, vjust = 0.5, size = 6.9, family = "__R_UI_FAMILY__", colour = "#364152") +
          annotate("text", x = label_x, y = 0.60, label = "0.05", hjust = 0, vjust = 0.5, size = 6.9, family = "__R_UI_FAMILY__", colour = "#364152")

        save_plot(p_heatmap)
    """
    r_script = r_script.replace("__R_UI_FAMILY__", R_UI_FAMILY)
    r_script = r_script.replace("__HEATMAP_CONTINUOUS_LOW__", HEATMAP_CONTINUOUS_LOW)
    r_script = r_script.replace("__HEATMAP_CONTINUOUS_MID__", HEATMAP_CONTINUOUS_MID)
    r_script = r_script.replace("__HEATMAP_CONTINUOUS_HIGH__", HEATMAP_CONTINUOUS_HIGH)
    r_script = r_script.replace("__HEATMAP_TEXT_COLOR__", HEATMAP_TEXT_COLOR)
    r_script = r_script.replace("__HEATMAP_NEUTRAL_FILL__", HEATMAP_NEUTRAL_FILL)
    return _render_r_figure(export, r_script, width=width, height=height, fmt=fmt, title=title, subtitle=subtitle, prefix="scmr_heatmap_")


def _render_mr_volcano_png_with_pil(
    selected: pd.DataFrame,
    width: int,
    height: int,
    title: str,
    subtitle: str,
) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    _draw_centered_text(draw, width // 2, 18, title, fill="#102033", size=44, bold=True)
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
    x_cap = max(x_cap, VOLCANO_ABS_BETA_CUTOFF * 1.5, 0.2)
    x_min = -np.arcsinh(x_cap)
    x_max = np.arcsinh(x_cap)
    y_max = max(float(selected["_neg_log10_p"].max()) * 1.08, 1.6)
    sig_y = _map_linear(-np.log10(VOLCANO_P_CUTOFF), 0.0, y_max, bottom, top)
    left_cut = _map_linear(-np.arcsinh(VOLCANO_ABS_BETA_CUTOFF), x_min, x_max, left, right)
    right_cut = _map_linear(np.arcsinh(VOLCANO_ABS_BETA_CUTOFF), x_min, x_max, left, right)
    _draw_dashed_line(draw, left, sig_y, right, sig_y, fill="#98A2B3")
    _draw_dashed_line(draw, left_cut, top, left_cut, bottom, fill="#98A2B3")
    _draw_dashed_line(draw, right_cut, top, right_cut, bottom, fill="#98A2B3")
    draw.line((left, bottom, right, bottom), fill="#b8c1cc", width=2)
    draw.line((left, top, left, bottom), fill="#b8c1cc", width=2)
    _draw_volcano_asinh_x_ticks(draw, left, right, bottom, x_cap)
    _draw_volcano_y_ticks(draw, left, top, bottom, 0.0, y_max)

    for _, row in selected.iterrows():
        x = _map_linear(float(np.arcsinh(float(row["_beta"]))), x_min, x_max, left, right)
        y = _map_linear(float(row["_neg_log10_p"]), 0.0, y_max, bottom, top)
        color = _volcano_point_color(row.get("_volcano_category", "NS"))
        category = row.get("_volcano_category", "NS")
        if category == "User selected":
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


def _render_mr_heatmap_png_with_pil(
    export: pd.DataFrame,
    width: int,
    height: int,
    title: str,
    subtitle: str,
) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    _draw_centered_text(draw, width // 2, 72, title, fill="#102033", size=42, bold=True)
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
    heatmap_right_padding = 24
    cell_w = max(112, (width - left - heatmap_right_padding - legend_width) // max(len(metrics), 1))
    cell_h = max(28, min(82, (height - top - 26) // max(len(genes), 1)))
    x_lookup: dict[str, int] = {}
    x_cursor = left

    for _, metric_row in metric_table.iterrows():
        metric = str(metric_row["metric"])
        x_lookup[metric] = x_cursor
        x_cursor += cell_w

    for metric in metrics:
        metric_size = 20 if compact_note else 24
        _draw_centered_text(draw, x_lookup[metric] + (cell_w - 10) // 2, top - 6, metric, fill="#364152", size=metric_size, bold=True)

    lookup = {
        (str(row["gene_label"]), str(row["metric"])): row
        for _, row in export.iterrows()
    }
    for row_idx, gene in enumerate(genes):
        y0 = top + row_idx * cell_h
        gene_size = 20 if compact_note else 28
        value_size = 24 if compact_note else 34
        _draw_text(draw, (28, y0 + cell_h // 3), gene, fill="#22303c", size=gene_size, bold=True)
        for metric in metrics:
            row = lookup[(gene, metric)]
            x0 = x_lookup[metric]
            draw.rectangle((x0, y0, x0 + cell_w - 10, y0 + cell_h), fill=row["fill_color"])
            _draw_text(draw, (x0 + 16, y0 + cell_h // 3), str(row["display_label"]), fill=HEATMAP_TEXT_COLOR, size=value_size, bold=False)
    body_right = left + len(metrics) * cell_w - 10
    _draw_heatmap_note(draw, left=body_right + 16, top=top, width=legend_width - 20, body_bottom=top + len(genes) * cell_h - 10, compact=compact_note)
    return _save_png(image)


def _draw_heatmap_note(
    draw: ImageDraw.ImageDraw,
    left: int,
    top: int,
    width: int,
    body_bottom: int,
    compact: bool = False,
) -> None:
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
    caution_top = top
    draw.rounded_rectangle(
        (bar_left, caution_top, bar_left + bar_width, caution_top + caution_size),
        radius=5,
        fill=HEATMAP_NEUTRAL_FILL,
        outline="#6f8660",
        width=1,
    )
    label_left = bar_left + bar_width + 4
    _draw_text(draw, (label_left, caution_top), "Caution", fill="#4a5561", size=24 if compact else 30, bold=False)
    _draw_text(draw, (label_left, bar_top - 6), "1", fill="#4a5561", size=24 if compact else 30, bold=False)
    _draw_text(draw, (label_left, bar_bottom - 30), "0.05", fill="#4a5561", size=24 if compact else 30, bold=False)


def _prepare_ranked_gene_frame(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return frame.copy()
    selected = frame.copy()
    selected["_gene_label"] = _gene_labels(selected)
    selected["_beta"] = _numeric_series(selected, "beta")
    selected["_se"] = _numeric_series(selected, "se")
    selected["_or"] = _numeric_series(selected, "or")
    selected["_or_lci95"] = _numeric_series(selected, "or_lci95")
    selected["_or_uci95"] = _numeric_series(selected, "or_uci95")
    selected["_pval"] = _numeric_series(selected, "pval")
    selected["_fdr_value"] = _numeric_series(selected, "fdr")
    fallback_or = np.exp(selected["_beta"])
    fallback_lci = np.exp(selected["_beta"] - 1.96 * selected["_se"])
    fallback_uci = np.exp(selected["_beta"] + 1.96 * selected["_se"])
    selected["_or"] = selected["_or"].fillna(fallback_or)
    selected["_or_lci95"] = selected["_or_lci95"].fillna(fallback_lci)
    selected["_or_uci95"] = selected["_or_uci95"].fillna(fallback_uci)
    selected = selected.loc[selected["_gene_label"].str.strip() != ""].copy()
    return selected


def _rank_gene_rows(frame: pd.DataFrame, limit: Optional[int] = None) -> pd.DataFrame:
    ranked = frame.copy()
    ranked["_rank_fdr"] = ranked["_fdr_value"].fillna(1.0)
    ranked["_rank_pval"] = ranked["_pval"].fillna(1.0)
    ranked = ranked.sort_values(["_rank_fdr", "_rank_pval", "_gene_label"], kind="stable")
    ranked = ranked.drop_duplicates(subset=["_gene_label"], keep="first").copy()
    if limit is not None:
        ranked = ranked.head(limit).copy()
    return ranked


def _normalize_gene_set(genes: Optional[Sequence[str]]) -> set[str]:
    return {str(gene).strip().upper() for gene in (genes or []) if str(gene).strip()}


def _forest_fdr_group(row: pd.Series) -> str:
    is_sig = row["_fdr_value"] < 0.05 if not pd.isna(row["_fdr_value"]) else False
    return "FDR < 0.05" if is_sig else "FDR >= 0.05"


def _forest_or_group(row: pd.Series) -> str:
    return "OR > 1" if float(row["_or"]) > 1 else "OR <= 1"


def _forest_row_fill(group: str) -> str:
    return {
        "OR <= 1": FOREST_ROW_LOWER_FILL,
        "OR > 1": FOREST_ROW_HIGHER_FILL,
    }.get(group, "#f4f5f6")


def _forest_point_color(row: pd.Series) -> str:
    return {
        "FDR < 0.05": FOREST_POINT_SIG_COLOR,
        "FDR >= 0.05": FOREST_POINT_NONSIG_COLOR,
    }.get(str(row.get("_forest_fdr_group", "")), "#607080")


def _volcano_category(row: pd.Series) -> str:
    is_significant = row["_pval"] <= VOLCANO_P_CUTOFF and abs(float(row["_beta"])) >= VOLCANO_ABS_BETA_CUTOFF
    if not is_significant:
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
    remaining_highlights = [
        idx
        for idx in labeled.sort_values(["_pval", "_gene_label"], kind="stable").index.tolist()
        if idx in highlight_index
    ]
    remaining_negative_highlights = []
    remaining_positive_highlights = []
    for idx in remaining_highlights:
        beta_value = float(labeled.at[idx, "_beta"])
        if beta_value < 0:
            remaining_negative_highlights.append(idx)
        else:
            remaining_positive_highlights.append(idx)

    left_used = _assign_volcano_side_labels(
        labeled,
        side="left",
        indices=remaining_negative_highlights,
        group="highlight",
        x_span=x_span,
        y_max=y_max,
        limit=VOLCANO_LABELS_PER_SIDE,
    )
    remaining_slots = max(VOLCANO_LABELS_PER_SIDE - left_used, 0)
    if remaining_slots > 0:
        _assign_volcano_side_labels(
            labeled,
            side="left",
            indices=auto_negative.index.tolist(),
            group="auto",
            x_span=x_span,
            y_max=y_max,
            start_rank=left_used,
            limit=remaining_slots,
        )

    right_used = _assign_volcano_side_labels(
        labeled,
        side="right",
        indices=remaining_positive_highlights,
        group="highlight",
        x_span=x_span,
        y_max=y_max,
        limit=VOLCANO_LABELS_PER_SIDE,
    )
    remaining_slots = max(VOLCANO_LABELS_PER_SIDE - right_used, 0)
    if remaining_slots > 0:
        _assign_volcano_side_labels(
            labeled,
            side="right",
            indices=auto_positive.index.tolist(),
            group="auto",
            x_span=x_span,
            y_max=y_max,
            start_rank=right_used,
            limit=remaining_slots,
        )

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
        beta_value = float(frame.at[idx, "_beta"])
        neg_log10_value = float(frame.at[idx, "_neg_log10_p"])
        x_offset = base_x_offsets[rank % len(base_x_offsets)] * x_span
        y_offset = base_y_offsets[min(rank, len(base_y_offsets) - 1)] * max(y_max, 1.0)
        label_x = beta_value - x_offset if side == "left" else beta_value + x_offset
        label_y = min(neg_log10_value + y_offset, y_max * 0.97)
        frame.at[idx, "_volcano_label"] = str(frame.at[idx, "_gene_label"])
        frame.at[idx, "_volcano_label_group"] = group
        frame.at[idx, "_volcano_label_x"] = label_x
        frame.at[idx, "_volcano_label_y"] = label_y
        frame.at[idx, "_volcano_label_hjust"] = hjust
        count += 1
    return count


def _spread_volcano_side_labels(frame: pd.DataFrame, side: str, y_max: float) -> None:
    if frame.empty:
        return
    mask = (frame["_volcano_label"] != "") & (
        (frame["_volcano_label_hjust"] == 1.0 if side == "left" else frame["_volcano_label_hjust"] == 0.0)
    )
    side_frame = frame.loc[mask].sort_values("_volcano_label_y", ascending=False)
    if side_frame.empty:
        return

    min_gap = max(y_max * 0.025, 0.14)
    upper = y_max * 0.97
    lower = y_max * 0.10
    previous_y = upper + min_gap
    for idx, row in side_frame.iterrows():
        desired = min(float(row["_volcano_label_y"]), upper)
        adjusted = min(desired, previous_y - min_gap)
        adjusted = max(adjusted, lower)
        frame.at[idx, "_volcano_label_y"] = adjusted
        previous_y = adjusted


def _volcano_point_color(category: str) -> str:
    return {
        "NS": "#C7CDD4",
        "Negative": "#8EA6C9",
        "Positive": "#D3A27F",
        "Top hits": "#9d8969",
        "User selected": "#5d7f72",
    }.get(category, "#607080")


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
    return pd.DataFrame(
        rows,
        columns=[
            "gene_label",
            "metric_key",
            "metric",
            "metric_group",
            "x_position",
            "display_label",
            "fill_color",
            "text_color",
            "state_label",
            "state_kind",
        ],
    )


def _format_heatmap_value(value: Optional[float]) -> str:
    if value is None:
        return "NA"
    if value < 0.001:
        return f"{value:.1e}"
    if value < 0.01:
        return f"{value:.3f}"
    if value < 0.1:
        return f"{value:.2f}"
    return f"{value:.2f}"


def _heatmap_cell_semantics(metric: str, value: Optional[float]) -> dict[str, str]:
    neutral_fail = "#a8adb3"
    if value is None:
        fill_color, text_color = HEATMAP_ROBUSTNESS_STATES["na"]
        return {
            "fill_color": fill_color,
            "text_color": text_color,
            "state_label": "NA",
            "state_kind": "na",
        }

    if metric in {"pval", "fdr"}:
        if value > 0.05:
            return {
                "fill_color": neutral_fail,
                "text_color": HEATMAP_TEXT_COLOR,
                "state_label": "Fail",
                "state_kind": "fail",
            }
        ratio = 1.0 - min(max(value, 0.0), 0.05) / 0.05
        fill_color, text_color = _continuous_heatmap_color(ratio)
        return {
            "fill_color": fill_color,
            "text_color": text_color,
            "state_label": "Continuous",
            "state_kind": "continuous",
        }

    if value < 0.05:
        fill_color = neutral_fail
        state_kind = "fail"
        state_label = "Fail"
    elif value < 0.10:
        fill_color, _ = HEATMAP_ROBUSTNESS_STATES["caution"]
        state_kind = "caution"
        state_label = "Caution"
    else:
        ratio = min(max((value - 0.10) / 0.90, 0.0), 1.0)
        fill_color, _ = _continuous_heatmap_color(ratio)
        state_kind = "continuous"
        state_label = "Continuous"
    return {
        "fill_color": fill_color,
        "text_color": HEATMAP_TEXT_COLOR,
        "state_label": state_label,
        "state_kind": state_kind,
    }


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
    hex_color = "#{:02x}{:02x}{:02x}".format(*rgb.tolist())
    return hex_color, HEATMAP_TEXT_COLOR
