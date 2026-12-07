"""
Forest plot rendering for MR results.
"""
from __future__ import annotations

from typing import Optional, Sequence

import pandas as pd
from PIL import ImageDraw

from .mr_common import normalize_gene_set, prepare_ranked_gene_frame, rank_gene_rows
from .render_core import (
    R_UI_FAMILY,
    _draw_centered_text,
    _draw_dashed_line,
    _draw_forest_grid,
    _draw_forest_ticks,
    _draw_right_aligned_text,
    _draw_text,
    _map_linear,
    _new_canvas,
    _render_r_figure,
    _save_png,
    logger,
    png_to_pdf_bytes,
)

FOREST_POINT_SIG_COLOR = "#c23b3b"
FOREST_POINT_NONSIG_COLOR = "#9aa0a6"
FOREST_ROW_LOWER_FILL = "#dbe9e1"
FOREST_ROW_HIGHER_FILL = "#efe2cf"
FOREST_LABEL_EXPOSURE_COLOR = "#b04d2e"
FOREST_LABEL_OUTCOME_COLOR = "#285f89"
FOREST_DEFAULT_OR_MAX = 10.0


def select_forest_rows(
    frame: pd.DataFrame,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> pd.DataFrame:
    selected = prepare_ranked_gene_frame(frame)
    if selected.empty:
        return selected
    normalized_genes = normalize_gene_set(genes)
    selected = selected.loc[
        (selected["_or"] > 0)
        & (selected["_or_lci95"] > 0)
        & (selected["_or_uci95"] > 0)
    ].copy()
    if normalized_genes:
        selected = selected.loc[selected["_gene_label"].str.upper().isin(normalized_genes)].copy()
    else:
        selected = selected.loc[selected["_pval"] < 0.05].copy()
        selected = selected.loc[
            (selected["_or"] <= FOREST_DEFAULT_OR_MAX)
            & (selected["_or_lci95"] <= FOREST_DEFAULT_OR_MAX)
            & (selected["_or_uci95"] <= FOREST_DEFAULT_OR_MAX)
        ].copy()
    if selected.empty:
        return selected
    selected = rank_gene_rows(selected, limit=None if normalized_genes else limit)
    selected["_forest_fdr_group"] = selected.apply(_forest_fdr_group, axis=1)
    selected["_forest_or_group"] = selected.apply(_forest_or_group, axis=1)
    selected["_forest_row_fill"] = selected["_forest_or_group"].map(_forest_row_fill)
    return selected.sort_values(["_or", "_gene_label"], kind="stable").reset_index(drop=True)


def _select_trait_forest_rows(
    frame: pd.DataFrame,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> pd.DataFrame:
    selected = select_forest_rows(frame, genes=genes, limit=limit)
    if selected.empty:
        return selected
    selected["_forest_label_group"] = selected.apply(_forest_label_group, axis=1)
    selected["_forest_label_color"] = selected["_forest_label_group"].map(_forest_label_color)
    return selected


def render_mr_forest_png(
    frame: pd.DataFrame,
    width: int = 1800,
    height: int = 1300,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> bytes:
    return _render_mr_forest_figure(frame, width=width, height=height, genes=genes, limit=limit, fmt="png")


def render_mr_forest_pdf(
    frame: pd.DataFrame,
    width: int = 1800,
    height: int = 1300,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> bytes:
    return _render_mr_forest_figure(frame, width=width, height=height, genes=genes, limit=limit, fmt="pdf")


def render_trait_mr_forest_png(
    frame: pd.DataFrame,
    width: int = 1800,
    height: int = 1300,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> bytes:
    selected = _select_trait_forest_rows(frame, genes=genes, limit=limit)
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
            "_forest_label_group",
            "_forest_label_color",
        ],
    ].copy()
    export.columns = ["gene_label", "or", "or_lci95", "or_uci95", "point_group", "row_group", "row_fill", "label_group", "label_color"]
    try:
        return _render_trait_mr_forest_with_r(export, width=width, height=height, fmt="png", title="MR Forest Plot", subtitle="")
    except Exception as exc:
        logger.warning("Trait R forest rendering failed, falling back to PIL renderer: %s", exc)
    return _render_trait_mr_forest_png_with_pil(selected, width=width, height=height)


def render_trait_mr_forest_pdf(
    frame: pd.DataFrame,
    width: int = 1800,
    height: int = 1300,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> bytes:
    selected = _select_trait_forest_rows(frame, genes=genes, limit=limit)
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
            "_forest_label_group",
            "_forest_label_color",
        ],
    ].copy()
    export.columns = ["gene_label", "or", "or_lci95", "or_uci95", "point_group", "row_group", "row_fill", "label_group", "label_color"]
    try:
        return _render_trait_mr_forest_with_r(export, width=width, height=height, fmt="pdf", title="MR Forest Plot", subtitle="")
    except Exception as exc:
        logger.warning("Trait R forest rendering failed, falling back to PIL renderer: %s", exc)
    payload = _render_trait_mr_forest_png_with_pil(selected, width=width, height=height)
    return png_to_pdf_bytes(payload)


def _render_mr_forest_figure(
    frame: pd.DataFrame,
    width: int,
    height: int,
    genes: Optional[Sequence[str]],
    limit: int,
    fmt: str,
) -> bytes:
    selected = select_forest_rows(frame, genes=genes, limit=limit)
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
        return _render_mr_forest_with_r(export, width=width, height=height, fmt=fmt, title="MR Forest Plot", subtitle="")
    except Exception as exc:
        logger.warning("R forest rendering failed, falling back to PIL renderer: %s", exc)
    png_payload = _render_mr_forest_png_with_pil(selected, width=width, height=height)
    return png_payload if fmt == "png" else png_to_pdf_bytes(png_payload)


def _render_mr_forest_png_with_pil(selected: pd.DataFrame, width: int, height: int) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    _draw_centered_text(draw, width // 2, 20, "MR Forest Plot", fill="#102033", size=40, bold=True)
    if selected.empty:
        _draw_centered_text(draw, width // 2, max(120, height // 2 - 12), "No eligible OR records are available for the current forest view.", fill="#64748b", size=28)
        return _save_png(image)
    plot_left = max(220, int(width * 0.17))
    plot_right = width - max(90, int(width * 0.09))
    top = max(138, int(height * 0.13))
    bottom = height - max(250, int(height * 0.22))
    row_height = max(34, min(78, (bottom - top) // max(len(selected), 1)))
    axis_min, axis_max = _resolve_forest_axis(selected)
    one_x = _map_linear(1.0, axis_min, axis_max, plot_left, plot_right)
    _draw_dashed_line(draw, one_x, top - 10, one_x, bottom + 10, fill="#8b98a8")
    _draw_forest_grid(draw, plot_left, plot_right, top, bottom, axis_min, axis_max, len(selected), row_height)
    draw.line((plot_left, bottom + 10, plot_right, bottom + 10), fill="#b8c1cc", width=2)
    _draw_forest_ticks(draw, plot_left, plot_right, bottom + 10, axis_min, axis_max)
    for idx, (_, row) in enumerate(selected.reset_index(drop=True).iterrows()):
        y = top + idx * row_height
        point_x = _map_forest_x(float(row["_or"]), axis_min, axis_max, plot_left, plot_right)
        low_x = _map_forest_x(float(row["_or_lci95"]), axis_min, axis_max, plot_left, plot_right)
        high_x = _map_forest_x(float(row["_or_uci95"]), axis_min, axis_max, plot_left, plot_right)
        fill_color = row.get("_forest_row_fill", "#f2f4f7")
        point_color = _forest_point_color(row)
        draw.rounded_rectangle((26, y - row_height // 2 + 2, width - 24, y + row_height // 2 - 2), radius=16, fill=fill_color)
        _draw_right_aligned_text(draw, plot_left - 18, y - 15, str(row["_gene_label"]), fill="#364152", size=28, bold=True)
        draw.line((low_x, y, high_x, y), fill="#2c3e50", width=3)
        draw.line((low_x, y - 6, low_x, y + 6), fill="#314252", width=2)
        draw.line((high_x, y - 6, high_x, y + 6), fill="#314252", width=2)
        draw.ellipse((point_x - 9, y - 9, point_x + 9, y + 9), fill=point_color, outline=point_color)
    _draw_generic_forest_legend(draw, width // 2 - 300, height - 166, stacked=False)
    _draw_centered_text(draw, (plot_left + plot_right) // 2, height - 224, "Odds Ratio (95% CI)", fill="#1a1a1a", size=30, bold=True)
    _draw_text(draw, (26, top - 46), "Gene", fill="#1a1a1a", size=30, bold=True)
    return _save_png(image)


def _render_trait_mr_forest_png_with_pil(selected: pd.DataFrame, width: int, height: int) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    _draw_centered_text(draw, width // 2, 20, "MR Forest Plot", fill="#102033", size=40, bold=True)
    if selected.empty:
        _draw_centered_text(draw, width // 2, max(120, height // 2 - 12), "No eligible OR records are available for the current forest view.", fill="#64748b", size=28)
        return _save_png(image)
    plot_left = max(280, int(width * 0.205))
    plot_right = width - max(90, int(width * 0.09))
    top = max(138, int(height * 0.13))
    bottom = height - max(250, int(height * 0.22))
    row_height = max(34, min(78, (bottom - top) // max(len(selected), 1)))
    axis_min, axis_max = _resolve_forest_axis(selected)
    one_x = _map_linear(1.0, axis_min, axis_max, plot_left, plot_right)
    _draw_dashed_line(draw, one_x, top - 10, one_x, bottom + 10, fill="#8b98a8")
    _draw_forest_grid(draw, plot_left, plot_right, top, bottom, axis_min, axis_max, len(selected), row_height)
    draw.line((plot_left, bottom + 10, plot_right, bottom + 10), fill="#b8c1cc", width=2)
    _draw_forest_ticks(draw, plot_left, plot_right, bottom + 10, axis_min, axis_max)
    label_colors = selected["_forest_label_color"].tolist()
    for idx, (_, row) in enumerate(selected.reset_index(drop=True).iterrows()):
        y = top + idx * row_height
        point_x = _map_forest_x(float(row["_or"]), axis_min, axis_max, plot_left, plot_right)
        low_x = _map_forest_x(float(row["_or_lci95"]), axis_min, axis_max, plot_left, plot_right)
        high_x = _map_forest_x(float(row["_or_uci95"]), axis_min, axis_max, plot_left, plot_right)
        fill_color = row.get("_forest_row_fill", "#f2f4f7")
        point_color = _forest_point_color(row)
        label_color = label_colors[idx] if idx < len(label_colors) else "#364152"
        label_size = _trait_forest_label_size(str(row["_gene_label"]))
        draw.rounded_rectangle((26, y - row_height // 2 + 2, width - 24, y + row_height // 2 - 2), radius=16, fill=fill_color)
        _draw_right_aligned_text(draw, plot_left - 18, y - (label_size // 2), str(row["_gene_label"]), fill=label_color, size=label_size, bold=True)
        draw.line((low_x, y, high_x, y), fill="#2c3e50", width=3)
        draw.line((low_x, y - 6, low_x, y + 6), fill="#314252", width=2)
        draw.line((high_x, y - 6, high_x, y + 6), fill="#314252", width=2)
        draw.ellipse((point_x - 9, y - 9, point_x + 9, y + 9), fill=point_color, outline=point_color)
    _draw_trait_forest_legend(draw, width // 2 - 520, height - 166)
    _draw_centered_text(draw, (plot_left + plot_right) // 2, height - 224, "Odds Ratio (95% CI)", fill="#1a1a1a", size=30, bold=True)
    return _save_png(image)


def _render_trait_mr_forest_with_r(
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
        forest_data$point_group <- factor(forest_data$point_group, levels = c("FDR < 0.05", "FDR >= 0.05"))
        forest_data$row_group <- factor(forest_data$row_group, levels = c("OR <= 1", "OR > 1"))
        forest_data$label_size <- pmax(3.0, pmin(5.0, 5.0 - pmax(nchar(forest_data$gene_label) - 26, 0) * 0.08))

        axis_min_raw <- min(forest_data$or_lci95, na.rm = TRUE)
        axis_max_raw <- max(forest_data$or_uci95, na.rm = TRUE)

        display_max <- min(10, ceiling(max(axis_max_raw, 1.5)))
        display_min <- min(axis_min_raw, 0)

        mid1 <- round((1 + (display_max - 1) / 3) * 2) / 2
        mid2 <- round((1 + 2 * (display_max - 1) / 3) * 2) / 2

        x_span <- display_max - display_min
        if (!is.finite(x_span) || x_span <= 0) {
          x_span <- 1
        }
        label_x <- display_min - x_span * 0.04

        forest_data$ci_overflow <- forest_data$or_uci95 > display_max
        forest_data$display_uci <- pmin(forest_data$or_uci95, display_max)
        forest_data$display_or <- pmin(forest_data$or, display_max)
        ci_normal <- forest_data[!forest_data$ci_overflow, , drop = FALSE]
        ci_overflow <- forest_data[forest_data$ci_overflow, , drop = FALSE]

        axis_breaks <- sort(unique(c(0, 1, mid1, mid2, display_max)))
        axis_breaks <- axis_breaks[axis_breaks >= display_min - 1e-6 & axis_breaks <= display_max + 1e-6]

        direction_levels <- c("NENs as exposure", "NENs as outcome")
        direction_palette <- c("NENs as exposure" = "#b04d2e", "NENs as outcome" = "#285f89")
        direction_frame <- data.frame(direction = factor(direction_levels, levels = direction_levels), x = NA_real_, y = NA_real_)

        p_forest <- ggplot(forest_data, aes(y = row_id)) +
          geom_rect(
            aes(ymin = row_id - 0.46, ymax = row_id + 0.46, fill = row_group),
            xmin = display_min, xmax = display_max,
            alpha = 1,
            colour = NA
          ) +
          geom_vline(xintercept = 1, linetype = "dashed", colour = "#778392", linewidth = 0.65) +
          geom_segment(data = ci_normal, aes(x = or_lci95, xend = or_uci95, y = row_id, yend = row_id), linewidth = 0.8, colour = "#22303c") +
          geom_segment(data = ci_overflow, aes(x = or_lci95, xend = display_uci, y = row_id, yend = row_id), linewidth = 0.8, colour = "#22303c", arrow = arrow(length = unit(0.22, "cm"), type = "closed", ends = "last")) +
          geom_segment(aes(x = or_lci95, xend = or_lci95, y = row_id - 0.13, yend = row_id + 0.13), linewidth = 0.55, colour = "#22303c") +
          geom_segment(data = ci_normal, aes(x = or_uci95, xend = or_uci95, y = row_id - 0.13, yend = row_id + 0.13), linewidth = 0.55, colour = "#22303c") +
          geom_point(aes(x = display_or, colour = point_group), size = 3.9) +
          geom_text(aes(x = label_x, y = row_id, label = gene_label, size = label_size), inherit.aes = FALSE, hjust = 1, family = "__R_UI_FAMILY__", fontface = "bold", colour = forest_data$label_color, show.legend = FALSE) +
          geom_point(data = direction_frame, aes(x = x, y = y, shape = direction), inherit.aes = FALSE, size = 4, na.rm = TRUE) +
          scale_fill_manual(values = c("OR <= 1" = "#dbe9e1", "OR > 1" = "#efe2cf"), name = "OR") +
          scale_color_manual(values = c("FDR < 0.05" = "#c23b3b", "FDR >= 0.05" = "#9aa0a6"), name = "FDR") +
          scale_shape_manual(
            name = "Direction",
            values = c("NENs as exposure" = 16, "NENs as outcome" = 16),
            guide = guide_legend(order = 1, override.aes = list(colour = direction_palette[direction_levels], size = 4))
          ) +
          scale_size_identity() +
          scale_x_continuous(breaks = axis_breaks, expand = expansion(mult = c(0.01, 0.02))) +
          scale_y_continuous(breaks = forest_data$row_id, labels = rep("", nrow(forest_data)), expand = expansion(mult = c(0.02, 0.04))) +
          labs(title = plot_title, x = "Odds Ratio (95% CI)", y = NULL) +
          guides(
            colour = guide_legend(order = 2, override.aes = list(size = 4)),
            fill = guide_legend(order = 3, override.aes = list(colour = "#cbd3d9"))
          ) +
          theme_minimal(base_size = 18, base_family = "__R_UI_FAMILY__") +
          coord_cartesian(xlim = c(display_min, display_max), clip = "off") +
          theme(
            text = element_text(family = "__R_UI_FAMILY__"),
            plot.title = element_text(size = 28, face = "bold", hjust = 0.5, colour = "#102033"),
            panel.grid.major.y = element_blank(),
            panel.grid.minor = element_blank(),
            panel.grid.major.x = element_line(colour = "#dde2e7", linewidth = 0.45),
            axis.text.y = element_text(size = 16.5, colour = "#22303c"),
            axis.text.x = element_text(size = 15.5, colour = "#22303c"),
            axis.title.x = element_text(size = 18.5, colour = "#102033", margin = margin(t = 10, b = 4)),
            legend.position = "bottom",
            legend.box = "horizontal",
            legend.direction = "horizontal",
            legend.title = element_text(size = 14.8, face = "bold", colour = "#102033"),
            legend.text = element_text(size = 13.2, colour = "#425466"),
            legend.spacing.x = unit(32, "pt"),
            legend.spacing.y = unit(0, "pt"),
            legend.box.spacing = unit(6, "pt"),
            legend.margin = margin(0, 20, 0, 20),
            legend.key.width = unit(14, "pt"),
            legend.key.height = unit(14, "pt"),
            plot.margin = margin(18, 24, 28, 360)
          )

        save_plot(p_forest)
    """.replace("__R_UI_FAMILY__", R_UI_FAMILY)
    return _render_r_figure(export, r_script, width=width, height=height, fmt=fmt, title=title, subtitle=subtitle, prefix="scmr_trait_forest_")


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

        axis_min_raw <- min(forest_data$or_lci95, na.rm = TRUE)
        axis_max_raw <- max(forest_data$or_uci95, na.rm = TRUE)
        display_max <- min(10, ceiling(max(axis_max_raw, 1.5)))
        display_min <- min(axis_min_raw, 0)
        mid1 <- round((1 + (display_max - 1) / 3) * 2) / 2
        mid2 <- round((1 + 2 * (display_max - 1) / 3) * 2) / 2
        axis_breaks <- sort(unique(c(0, 1, mid1, mid2, display_max)))
        axis_breaks <- axis_breaks[axis_breaks >= display_min - 1e-6 & axis_breaks <= display_max + 1e-6]

        p_forest <- ggplot(forest_data, aes(x = or, y = row_id)) +
          geom_rect(
            aes(xmin = display_min, xmax = display_max, ymin = row_id - 0.46, ymax = row_id + 0.46, fill = row_group),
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
          scale_x_continuous(breaks = axis_breaks, expand = expansion(mult = c(0.01, 0.02))) +
          scale_y_continuous(breaks = forest_data$row_id, labels = forest_data$gene_label, expand = expansion(mult = c(0.02, 0.04))) +
          coord_cartesian(xlim = c(display_min, display_max)) +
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
            legend.spacing.x = unit(32, "pt"),
            legend.margin = margin(0, 20, 0, 20),
            plot.margin = margin(18, 24, 28, 18)
          )

        save_plot(p_forest)
    """.replace("__R_UI_FAMILY__", R_UI_FAMILY)
    return _render_r_figure(export, r_script, width=width, height=height, fmt=fmt, title=title, subtitle=subtitle, prefix="scmr_forest_")


def _resolve_forest_axis(selected: pd.DataFrame) -> tuple[float, float]:
    x_min = min(float(selected["_or_lci95"].min()), 1.0)
    x_max = max(float(selected["_or_uci95"].max()), 1.0)
    span = max(x_max - x_min, 0.25)
    padding = span * 0.08
    axis_min = max(0.01, x_min - padding)
    axis_max = min(FOREST_DEFAULT_OR_MAX, x_max + padding)
    if axis_min >= axis_max:
        axis_min = max(0.01, axis_max - 0.25)
    return axis_min, axis_max


def _map_forest_x(value: float, axis_min: float, axis_max: float, plot_left: int, plot_right: int) -> float:
    clipped = min(max(value, axis_min), axis_max)
    return _map_linear(clipped, axis_min, axis_max, plot_left, plot_right)


def _forest_fdr_group(row: pd.Series) -> str:
    is_sig = row["_fdr_value"] < 0.05 if not pd.isna(row["_fdr_value"]) else False
    return "FDR < 0.05" if is_sig else "FDR >= 0.05"


def _forest_or_group(row: pd.Series) -> str:
    return "OR > 1" if float(row["_or"]) > 1 else "OR <= 1"


def _forest_row_fill(group: str) -> str:
    return {"OR <= 1": FOREST_ROW_LOWER_FILL, "OR > 1": FOREST_ROW_HIGHER_FILL}.get(group, "#f4f5f6")


def _forest_point_color(row: pd.Series) -> str:
    return {"FDR < 0.05": FOREST_POINT_SIG_COLOR, "FDR >= 0.05": FOREST_POINT_NONSIG_COLOR}.get(str(row.get("_forest_fdr_group", "")), "#607080")


def _forest_label_group(row: pd.Series) -> str:
    role = str(row.get("nen_role", "")).strip().lower()
    if role == "exposure":
        return "NENs as exposure"
    if role == "outcome":
        return "NENs as outcome"
    return "Neutral"


def _forest_label_color(group: str) -> str:
    return {
        "NENs as exposure": FOREST_LABEL_EXPOSURE_COLOR,
        "NENs as outcome": FOREST_LABEL_OUTCOME_COLOR,
        "Neutral": "#364152",
    }.get(group, "#364152")


def _trait_forest_label_size(label: str) -> int:
    overflow = max(len(label) - 26, 0)
    return max(18, min(28, 28 - overflow // 2))


def _draw_generic_forest_legend(draw: ImageDraw.ImageDraw, x: int, y: int, stacked: bool = True) -> None:
    title_size = 22
    text_size = 20
    if not stacked:
        _draw_text(draw, (x, y), "FDR", fill="#1a1a1a", size=title_size, bold=True)
        for idx, (label, color) in enumerate([("FDR < 0.05", FOREST_POINT_SIG_COLOR), ("FDR >= 0.05", FOREST_POINT_NONSIG_COLOR)]):
            row_y = y + 28 + idx * 26
            draw.ellipse((x + 4, row_y + 4, x + 20, row_y + 20), fill=color, outline=color)
            _draw_text(draw, (x + 32, row_y), label, fill="#425466", size=text_size)
        column_x = x + 240
        _draw_text(draw, (column_x, y), "OR", fill="#1a1a1a", size=title_size, bold=True)
        for idx, (label, color) in enumerate([("OR <= 1", FOREST_ROW_LOWER_FILL), ("OR > 1", FOREST_ROW_HIGHER_FILL)]):
            row_y = y + 28 + idx * 26
            draw.rounded_rectangle((column_x + 4, row_y + 2, column_x + 28, row_y + 22), radius=6, fill=color, outline="#cbd3d9")
            _draw_text(draw, (column_x + 40, row_y), label, fill="#425466", size=text_size)
        return

    section_gap = 88
    _draw_text(draw, (x, y), "OR", fill="#1a1a1a", size=title_size, bold=True)
    draw.rounded_rectangle((x + 4, y + 32, x + 28, y + 52), radius=6, fill=FOREST_ROW_LOWER_FILL, outline="#cbd3d9")
    _draw_text(draw, (x + 40, y + 28), "OR <= 1", fill="#425466", size=text_size)
    draw.rounded_rectangle((x + 4, y + 60, x + 28, y + 80), radius=6, fill=FOREST_ROW_HIGHER_FILL, outline="#cbd3d9")
    _draw_text(draw, (x + 40, y + 56), "OR > 1", fill="#425466", size=text_size)
    fdr_y = y + section_gap
    _draw_text(draw, (x, fdr_y), "FDR", fill="#1a1a1a", size=title_size, bold=True)
    draw.ellipse((x + 4, fdr_y + 34, x + 20, fdr_y + 50), fill=FOREST_POINT_SIG_COLOR, outline=FOREST_POINT_SIG_COLOR)
    _draw_text(draw, (x + 32, fdr_y + 28), "FDR < 0.05", fill="#425466", size=text_size)
    draw.ellipse((x + 4, fdr_y + 62, x + 20, fdr_y + 78), fill=FOREST_POINT_NONSIG_COLOR, outline=FOREST_POINT_NONSIG_COLOR)
    _draw_text(draw, (x + 32, fdr_y + 56), "FDR >= 0.05", fill="#425466", size=text_size)


def _draw_trait_forest_legend(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    title_size = 22
    text_size = 20
    column_gap = 410

    _draw_text(draw, (x, y), "Direction", fill="#1a1a1a", size=title_size, bold=True)
    draw.ellipse((x + 110, y + 6, x + 126, y + 22), fill=FOREST_LABEL_EXPOSURE_COLOR, outline=FOREST_LABEL_EXPOSURE_COLOR)
    _draw_text(draw, (x + 136, y), "NENs as exposure", fill="#425466", size=text_size)
    draw.ellipse((x + 340, y + 6, x + 356, y + 22), fill=FOREST_LABEL_OUTCOME_COLOR, outline=FOREST_LABEL_OUTCOME_COLOR)
    _draw_text(draw, (x + 366, y), "NENs as outcome", fill="#425466", size=text_size)

    or_x = x + column_gap
    _draw_text(draw, (or_x, y), "OR", fill="#1a1a1a", size=title_size, bold=True)
    draw.rounded_rectangle((or_x + 54, y + 4, or_x + 78, y + 24), radius=6, fill=FOREST_ROW_LOWER_FILL, outline="#cbd3d9")
    _draw_text(draw, (or_x + 90, y), "OR <= 1", fill="#425466", size=text_size)
    draw.rounded_rectangle((or_x + 248, y + 4, or_x + 272, y + 24), radius=6, fill=FOREST_ROW_HIGHER_FILL, outline="#cbd3d9")
    _draw_text(draw, (or_x + 284, y), "OR > 1", fill="#425466", size=text_size)

    fdr_x = or_x + column_gap
    _draw_text(draw, (fdr_x, y), "FDR", fill="#1a1a1a", size=title_size, bold=True)
    draw.ellipse((fdr_x + 64, y + 6, fdr_x + 80, y + 22), fill=FOREST_POINT_SIG_COLOR, outline=FOREST_POINT_SIG_COLOR)
    _draw_text(draw, (fdr_x + 92, y), "FDR < 0.05", fill="#425466", size=text_size)
    draw.ellipse((fdr_x + 250, y + 6, fdr_x + 266, y + 22), fill=FOREST_POINT_NONSIG_COLOR, outline=FOREST_POINT_NONSIG_COLOR)
    _draw_text(draw, (fdr_x + 278, y), "FDR >= 0.05", fill="#425466", size=text_size)
