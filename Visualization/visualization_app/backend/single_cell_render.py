"""
Single-cell rendering helpers extracted from simple_render.
"""
from __future__ import annotations

import subprocess
import textwrap
from typing import Iterable, Optional, Sequence

import numpy as np
import pandas as pd

from .render_core import (
    CELLTYPE_PALETTE,
    PALETTE,
    R_UI_FAMILY,
    _draw_text,
    _hex_to_rgb,
    _new_canvas,
    _render_r_figure,
    _save_png,
    logger,
    png_to_pdf_bytes,
)
from PIL import Image, ImageDraw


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
    _draw_text(draw, (16, 12), "Feature Plot", fill="#102033", size=24, bold=True)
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
        _draw_text(draw, (16, 12), title, fill="#102033", size=24, bold=True)
        _draw_text(draw, (16, 42), "No cells in current selection", fill="#64748b", size=18)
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
    _draw_text(draw, (16, 12), title, fill="#102033", size=24, bold=True)
    _draw_density_legend(draw, right + 18, top + 24, bottom - top - 48, max_val=max(float(expr.max()) if len(expr) else 0.0, max_val))
    return _save_png(image)


def render_categorical_plot_png(
    coords: np.ndarray,
    categories: Iterable[str],
    title: str,
    legend_title: str,
    point_sizes: Optional[Sequence[float]] = None,
    point_alphas: Optional[Sequence[float]] = None,
    color_map: Optional[dict[str, str]] = None,
    draw_order: Optional[Sequence[float]] = None,
    width: int = 640,
    height: int = 640,
) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    left, top, right, bottom = _plot_bounds(width, height, legend_width=170)
    normalized = _normalize_coords_into_bounds(coords, left, top, right, bottom)
    values = [str(value) if value not in (None, "") else "Unknown" for value in categories]
    color_map = color_map or _categorical_color_map(values, group_key="category")
    point_sizes = np.asarray(point_sizes if point_sizes is not None else np.full(len(values), 0.14), dtype=float)
    point_alphas = np.asarray(point_alphas if point_alphas is not None else np.full(len(values), 0.88), dtype=float)
    draw_order = np.asarray(draw_order if draw_order is not None else np.arange(len(values)), dtype=float)
    for idx in np.argsort(draw_order):
        x, y = normalized[idx]
        color = color_map.get(values[idx], "#64748b")
        blended = _blend_hex_to_background(color, float(point_alphas[idx]))
        radius = max(1, int(round(1 + float(point_sizes[idx]) * 18)))
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=blended, outline=None)
    draw.rounded_rectangle((left, top, right, bottom), radius=18, outline="#d9d8d1", width=2)
    _draw_text(draw, (16, 12), title, fill="#102033", size=24, bold=True)
    _draw_category_legend(draw, right + 18, top + 12, legend_title, color_map)
    return _save_png(image)


def render_density_plot_png(coords: np.ndarray, categories: Iterable[str], width: int = 640, height: int = 640) -> bytes:
    return render_categorical_plot_png(coords, categories, title="Density Plot", legend_title="Group", width=width, height=height)


def render_single_cell_feature_figure(
    frame: pd.DataFrame,
    gene: str,
    width: int = 920,
    height: int = 760,
    fmt: str = "png",
) -> bytes:
    export = frame.loc[:, ["umap_1", "umap_2", "expression"]].copy()
    r_script = textwrap.dedent(
        """
        args <- commandArgs(trailingOnly = TRUE)
        data_path <- args[[1]]
        out_path <- args[[2]]
        width_px <- as.numeric(args[[3]])
        height_px <- as.numeric(args[[4]])
        fmt <- args[[5]]

        suppressPackageStartupMessages(library(ggplot2))
        plot_data <- read.csv(data_path, stringsAsFactors = FALSE)

        save_plot <- function(plot_object) {
          if (fmt == "pdf") {
            cairo_pdf(out_path, width = width_px / 100, height = height_px / 100, bg = "white")
          } else {
            png(out_path, width = width_px, height = height_px, units = "px", res = 100, bg = "white")
          }
          print(plot_object)
          dev.off()
        }

        if (!nrow(plot_data)) {
          p <- ggplot() +
            annotate("text", x = 0, y = 0, label = "No cells in current selection", family = "__R_UI_FAMILY__", size = 7, colour = "#64748b") +
            theme_void()
        } else {
          plot_data <- plot_data[order(plot_data$expression), ]
          point_layer <- if (fmt == "pdf") {
            ggrastr::geom_point_rast(size = 0.24, alpha = 0.95, raster.dpi = 200)
          } else {
            geom_point(size = 0.24, alpha = 0.95)
          }
          p <- ggplot(plot_data, aes(x = umap_1, y = umap_2, colour = expression)) +
            point_layer +
            scale_colour_gradientn(colours = c("#f4f1ea", "#efc2b3", "#A50F15")) +
            coord_equal() +
            guides(colour = guide_colourbar(raster = FALSE)) +
            labs(title = "__GENE__", x = "UMAP 1", y = "UMAP 2", colour = "__GENE__") +
            theme_minimal(base_size = 16, base_family = "__R_UI_FAMILY__") +
            theme(
              text = element_text(family = "__R_UI_FAMILY__"),
              plot.title = element_text(face = "bold", hjust = 0.5, colour = "#102033", size = 18),
              panel.grid = element_blank(),
              axis.line = element_line(colour = "#22303c", linewidth = 0.4),
              axis.text = element_text(colour = "#1f2933"),
              axis.title = element_text(colour = "#1f2933", face = "bold"),
              legend.title = element_text(face = "bold"),
              legend.text = element_text(colour = "#364152"),
              legend.box.margin = margin(t = 0, r = 0, b = 0, l = 20),
              legend.margin = margin(t = 0, r = 0, b = 0, l = 8),
              plot.margin = margin(t = 10, r = 38, b = 10, l = 14),
              panel.border = element_blank()
            )
        }
        save_plot(p)
        """
    ).replace("__R_UI_FAMILY__", R_UI_FAMILY).replace("__GENE__", gene)
    try:
        return _render_r_figure(export, r_script, width=width, height=height, fmt=fmt, title="", subtitle="", prefix="scmr_sc_feature_")
    except Exception:
        logger.warning("R feature plot failed; falling back to lightweight renderer", exc_info=True)
        coords = frame.loc[:, ["umap_1", "umap_2"]].to_numpy(dtype=float)
        expression = pd.to_numeric(frame["expression"], errors="coerce").fillna(0).to_numpy(dtype=float)
        return render_feature_plot_png(coords, expression, width=width, height=height)


def render_single_cell_density_figure(
    frame: pd.DataFrame,
    gene: str,
    width: int = 920,
    height: int = 760,
    fmt: str = "png",
) -> bytes:
    export = frame.loc[:, ["umap_1", "umap_2", "expression"]].copy()
    r_script = textwrap.dedent(
        """
        args <- commandArgs(trailingOnly = TRUE)
        data_path <- args[[1]]
        out_path <- args[[2]]
        width_px <- as.numeric(args[[3]])
        height_px <- as.numeric(args[[4]])
        fmt <- args[[5]]

        suppressPackageStartupMessages(library(ggplot2))

        plot_data <- read.csv(data_path, stringsAsFactors = FALSE)

        save_plot <- function(plot_object) {
          if (fmt == "pdf") {
            cairo_pdf(out_path, width = width_px / 100, height = height_px / 100, bg = "white")
          } else {
            png(out_path, width = width_px, height = height_px, units = "px", res = 100, bg = "white")
          }
          print(plot_object)
          dev.off()
        }

        if (!nrow(plot_data)) {
          p <- ggplot() +
            annotate("text", x = 0, y = 0, label = "No cells in current selection", family = "__R_UI_FAMILY__", size = 7, colour = "#64748b") +
            theme_void()
        } else {
          plot_data$expression <- pmax(as.numeric(plot_data$expression), 0)
          grid_n <- 170L
          x_min <- min(plot_data$umap_1, na.rm = TRUE)
          x_max <- max(plot_data$umap_1, na.rm = TRUE)
          y_min <- min(plot_data$umap_2, na.rm = TRUE)
          y_max <- max(plot_data$umap_2, na.rm = TRUE)
          x_span <- max(x_max - x_min, 1e-6)
          y_span <- max(y_max - y_min, 1e-6)
          plot_data$gx <- pmin(pmax(floor((plot_data$umap_1 - x_min) / x_span * (grid_n - 1L)) + 1L, 1L), grid_n)
          plot_data$gy <- pmin(pmax(floor((plot_data$umap_2 - y_min) / y_span * (grid_n - 1L)) + 1L, 1L), grid_n)
          binned <- aggregate(expression ~ gx + gy, data = plot_data, FUN = sum)
          heat <- matrix(0, nrow = grid_n, ncol = grid_n)
          heat[cbind(binned$gy, binned$gx)] <- binned$expression
          smooth_grid <- function(mat) {
            padded <- matrix(0, nrow = nrow(mat) + 2L, ncol = ncol(mat) + 2L)
            padded[2:(nrow(mat) + 1L), 2:(ncol(mat) + 1L)] <- mat
            (
              padded[1:nrow(mat), 1:ncol(mat)] +
              padded[1:nrow(mat), 2:(ncol(mat) + 1L)] +
              padded[1:nrow(mat), 3:(ncol(mat) + 2L)] +
              padded[2:(nrow(mat) + 1L), 1:ncol(mat)] +
              padded[2:(nrow(mat) + 1L), 2:(ncol(mat) + 1L)] +
              padded[2:(nrow(mat) + 1L), 3:(ncol(mat) + 2L)] +
              padded[3:(nrow(mat) + 2L), 1:ncol(mat)] +
              padded[3:(nrow(mat) + 2L), 2:(ncol(mat) + 1L)] +
              padded[3:(nrow(mat) + 2L), 3:(ncol(mat) + 2L)]
            ) / 9
          }
          heat <- smooth_grid(smooth_grid(smooth_grid(heat)))
          heat_df <- expand.grid(gy = seq_len(grid_n), gx = seq_len(grid_n))
          heat_df$density <- as.vector(heat)
          heat_df$umap_1 <- x_min + (heat_df$gx - 0.5) / grid_n * x_span
          heat_df$umap_2 <- y_min + (heat_df$gy - 0.5) / grid_n * y_span
          heat_df <- heat_df[heat_df$density > 0, , drop = FALSE]
          density_layer <- geom_raster(interpolate = TRUE)
          p <- ggplot(heat_df, aes(x = umap_1, y = umap_2, fill = density)) +
            density_layer +
            scale_fill_gradientn(
              colours = c("#dfe7ee", "#f5b8a9", "#d95f4e", "#A50F15"),
              name = "__GENE__"
            ) +
            coord_equal() +
            guides(fill = guide_colourbar(raster = FALSE)) +
            labs(title = "__GENE__", x = "UMAP 1", y = "UMAP 2", fill = "__GENE__") +
            theme_minimal(base_size = 16, base_family = "__R_UI_FAMILY__") +
            theme(
              text = element_text(family = "__R_UI_FAMILY__"),
              plot.title = element_text(face = "bold", hjust = 0.5, colour = "#102033", size = 18),
              panel.grid = element_blank(),
              axis.line = element_line(colour = "#22303c", linewidth = 0.4),
              axis.text = element_text(colour = "#1f2933"),
              axis.title = element_text(colour = "#1f2933", face = "bold"),
              legend.title = element_text(face = "bold"),
              legend.text = element_text(colour = "#364152"),
              panel.border = element_blank()
            )
        }
        save_plot(p)
        """
    ).replace("__R_UI_FAMILY__", R_UI_FAMILY).replace("__GENE__", gene)
    try:
        return _render_r_figure(export, r_script, width=width, height=height, fmt=fmt, title="", subtitle="", prefix="scmr_sc_density_")
    except Exception:
        logger.warning("R density plot failed; falling back to lightweight renderer", exc_info=True)
        coords = frame.loc[:, ["umap_1", "umap_2"]].to_numpy(dtype=float)
        expression = pd.to_numeric(frame["expression"], errors="coerce").fillna(0).to_numpy(dtype=float)
        return render_expression_density_png(coords, expression, width=width, height=height, title=gene)


def render_single_cell_categorical_figure(
    frame: pd.DataFrame,
    group_key: str,
    group_label: str,
    plot_title: str,
    selected_value: Optional[str] = None,
    width: int = 920,
    height: int = 760,
    fmt: str = "png",
) -> bytes:
    export = frame.loc[:, ["umap_1", "umap_2", group_key] + (["is_selected"] if "is_selected" in frame.columns else [])].copy()
    export, _ = _attach_categorical_render_style(export, group_key=group_key, selected_value=selected_value)
    if "is_selected" in export.columns:
        export["is_selected"] = export["is_selected"].astype(int)
    export["point_size"] = export["_point_size"]
    export["point_alpha"] = export["_point_alpha"]
    export["draw_order"] = export["_draw_order"]
    r_script = textwrap.dedent(
        """
        args <- commandArgs(trailingOnly = TRUE)
        data_path <- args[[1]]
        out_path <- args[[2]]
        width_px <- as.numeric(args[[3]])
        height_px <- as.numeric(args[[4]])
        fmt <- args[[5]]

        suppressPackageStartupMessages(library(ggplot2))

        plot_data <- read.csv(data_path, stringsAsFactors = FALSE)

        save_plot <- function(plot_object) {
          if (fmt == "pdf") {
            cairo_pdf(out_path, width = width_px / 100, height = height_px / 100, bg = "white")
          } else {
            png(out_path, width = width_px, height = height_px, units = "px", res = 100, bg = "white")
          }
          print(plot_object)
          dev.off()
        }

        if (!nrow(plot_data)) {
          p <- ggplot() +
            annotate("text", x = 0, y = 0, label = "No cells in current selection", family = "__R_UI_FAMILY__", size = 7, colour = "#64748b") +
            theme_void()
        } else {
          plot_data$group_value <- plot_data[["__GROUP_KEY__"]]
          if ("_group_color" %in% colnames(plot_data)) {
            plot_data$group_color <- plot_data[["_group_color"]]
          } else if ("X_group_color" %in% colnames(plot_data)) {
            plot_data$group_color <- plot_data[["X_group_color"]]
          } else {
            plot_data$group_color <- "#64748b"
          }
          plot_data <- plot_data[order(plot_data$draw_order), ]
          plot_data$group_value <- factor(plot_data$group_value, levels = unique(plot_data$group_value))
          if ("is_selected" %in% colnames(plot_data) && any(plot_data$is_selected)) {
            plot_data$is_selected <- plot_data$is_selected > 0
            bg <- subset(plot_data, !is_selected)
            fg <- subset(plot_data, is_selected)
            selected_label <- "__SELECTED_VALUE__"
            fg$highlight_group <- selected_label
            title_label <- "__PLOT_TITLE__"
            bg_layer <- if (fmt == "pdf") {
              ggrastr::geom_point_rast(data = bg, aes(size = point_size, alpha = point_alpha), colour = "#d2d7dd", stroke = 0, raster.dpi = 200)
            } else {
              geom_point(data = bg, aes(size = point_size, alpha = point_alpha), colour = "#d2d7dd", stroke = 0)
            }
            fg_layer <- if (fmt == "pdf") {
              ggrastr::geom_point_rast(data = fg, aes(size = point_size, alpha = point_alpha, colour = highlight_group), stroke = 0, raster.dpi = 200)
            } else {
              geom_point(data = fg, aes(size = point_size, alpha = point_alpha, colour = highlight_group), stroke = 0)
            }
            p <- ggplot(plot_data, aes(x = umap_1, y = umap_2)) +
              bg_layer +
              fg_layer +
              scale_colour_manual(values = setNames("#A50F15", selected_label), breaks = c(selected_label), labels = c(selected_label), na.value = "grey80") +
              scale_size_identity() +
              scale_alpha_identity() +
              coord_equal() +
              guides(colour = guide_legend(override.aes = list(size = 3.8, alpha = 1))) +
              labs(x = "UMAP 1", y = "UMAP 2", title = title_label, colour = "__GROUP_LABEL__") +
              theme_minimal(base_size = 16, base_family = "__R_UI_FAMILY__") +
              theme(
                text = element_text(family = "__R_UI_FAMILY__"),
                plot.title = element_text(face = "bold", hjust = 0.5, colour = "#102033", size = 18),
                panel.grid = element_blank(),
                axis.line = element_line(colour = "#22303c", linewidth = 0.4),
                axis.text = element_text(colour = "#1f2933"),
                axis.title = element_text(colour = "#1f2933", face = "bold"),
                legend.title = element_text(face = "bold"),
                legend.text = element_text(colour = "#364152", size = 9.8),
                legend.box.margin = margin(t = 0, r = 0, b = 0, l = 20),
                legend.margin = margin(t = 0, r = 0, b = 0, l = 8),
                plot.margin = margin(t = 10, r = 38, b = 10, l = 14),
                panel.border = element_blank()
              )
          } else {
            point_layer <- if (fmt == "pdf") {
              ggrastr::geom_point_rast(aes(size = point_size, alpha = point_alpha), stroke = 0, raster.dpi = 200)
            } else {
              geom_point(aes(size = point_size, alpha = point_alpha), stroke = 0)
            }
            p <- ggplot(plot_data, aes(x = umap_1, y = umap_2, colour = group_value)) +
              point_layer +
              scale_colour_manual(values = unique(setNames(plot_data$group_color, plot_data$group_value)), na.value = "grey80") +
              scale_size_identity() +
              scale_alpha_identity() +
              coord_equal() +
              guides(colour = guide_legend(override.aes = list(size = 3.8, alpha = 1))) +
              labs(title = "__PLOT_TITLE__", x = "UMAP 1", y = "UMAP 2", colour = "__GROUP_LABEL__") +
              theme_minimal(base_size = 16, base_family = "__R_UI_FAMILY__") +
              theme(
                text = element_text(family = "__R_UI_FAMILY__"),
                plot.title = element_text(face = "bold", hjust = 0.5, colour = "#102033", size = 18),
                panel.grid = element_blank(),
                axis.line = element_line(colour = "#22303c", linewidth = 0.4),
                axis.text = element_text(colour = "#1f2933"),
                axis.title = element_text(colour = "#1f2933", face = "bold"),
                legend.title = element_text(face = "bold"),
                legend.text = element_text(colour = "#364152", size = 9.8),
                legend.box.margin = margin(t = 0, r = 0, b = 0, l = 20),
                legend.margin = margin(t = 0, r = 0, b = 0, l = 8),
                plot.margin = margin(t = 10, r = 38, b = 10, l = 14),
                panel.border = element_blank()
              )
          }
        }
        save_plot(p)
        """
    ).replace("__R_UI_FAMILY__", R_UI_FAMILY).replace("__GROUP_KEY__", group_key).replace("__GROUP_LABEL__", group_label).replace("__SELECTED_VALUE__", selected_value or "").replace("__PLOT_TITLE__", plot_title)
    try:
        return _render_r_figure(export, r_script, width=width, height=height, fmt=fmt, title="", subtitle="", prefix=f"scmr_sc_{group_key}_")
    except Exception:
        logger.warning("R categorical plot failed; falling back to lightweight renderer", exc_info=True)
        scoped = frame.loc[:, ["umap_1", "umap_2", group_key] + (["is_selected"] if "is_selected" in frame.columns else [])].copy()
        styled, color_map = _attach_categorical_render_style(scoped, group_key=group_key, selected_value=selected_value)
        coords = styled.loc[:, ["umap_1", "umap_2"]].to_numpy(dtype=float)
        return render_categorical_plot_png(
            coords,
            styled[group_key].tolist(),
            title=plot_title,
            legend_title=group_label,
            point_sizes=styled["_point_size"].to_numpy(dtype=float),
            point_alphas=styled["_point_alpha"].to_numpy(dtype=float),
            color_map=color_map,
            draw_order=styled["_draw_order"].to_numpy(dtype=float),
            width=width,
            height=height,
        )


def render_single_cell_status_compare_figure(
    frame: pd.DataFrame,
    gene: str,
    width: int = 920,
    height: int = 760,
    fmt: str = "png",
) -> bytes:
    export = frame.loc[:, ["status", "expression"]].copy()
    expr = export["expression"].clip(lower=0)
    export["expression_plot"] = expr if frame.attrs.get("expression_is_log1p", False) else np.log1p(expr)
    r_script = textwrap.dedent(
        """
        args <- commandArgs(trailingOnly = TRUE)
        data_path <- args[[1]]
        out_path <- args[[2]]
        width_px <- as.numeric(args[[3]])
        height_px <- as.numeric(args[[4]])
        fmt <- args[[5]]

        suppressPackageStartupMessages(library(ggplot2))

        plot_data <- read.csv(data_path, stringsAsFactors = FALSE)
        plot_data <- subset(plot_data, !is.na(status) & status != "")

        save_plot <- function(plot_object) {
          if (fmt == "pdf") {
            cairo_pdf(out_path, width = width_px / 100, height = height_px / 100, bg = "white")
          } else {
            png(out_path, width = width_px, height = height_px, units = "px", res = 100, bg = "white")
          }
          print(plot_object)
          dev.off()
        }

        if (!nrow(plot_data)) {
          p <- ggplot() +
            annotate("text", x = 0, y = 0, label = "No status-stratified cells are available", family = "__R_UI_FAMILY__", size = 7, colour = "#64748b") +
            theme_void()
        } else {
          preferred_levels <- c("Normal", "Tumor")
          status_levels <- c(intersect(preferred_levels, unique(plot_data$status)), setdiff(unique(plot_data$status), preferred_levels))
          plot_data$status <- factor(plot_data$status, levels = status_levels)
          status_levels <- levels(plot_data$status)
          set.seed(42)
          scale_fill_layer <- scale_fill_manual(values = c("Tumor" = "#e7b8ad", "Normal" = "#b7d6cf"))
          scale_colour_layer <- scale_colour_manual(values = c("Tumor" = "#8f3b2f", "Normal" = "#2f6f66"))

          point_data <- do.call(
            rbind,
            lapply(split(plot_data, plot_data$status), function(df) {
              df[sample(seq_len(nrow(df)), size = min(nrow(df), 1200)), , drop = FALSE]
            })
          )
          summary_data <- do.call(
            rbind,
            lapply(split(plot_data, plot_data$status), function(df) {
              data.frame(
                status = df$status[1],
                mean_expr = mean(df$expression_plot, na.rm = TRUE),
                detect_rate = mean(df$expression > 0, na.rm = TRUE)
              )
            })
          )

          expr_top <- max(plot_data$expression_plot, na.rm = TRUE)
          expr_bottom <- 0
          expr_span <- max(expr_top - expr_bottom, 1e-6)
          y_lower <- 0
          y_upper <- max(expr_top + 0.16 * expr_span + 0.18, 4.55)
          axis_label_lookup <- setNames(
            sprintf("%s\\nmean %.2f | exp %.0f%%", as.character(summary_data$status), summary_data$mean_expr, summary_data$detect_rate * 100),
            as.character(summary_data$status)
          )
          plot_data$status_axis <- factor(
            as.character(plot_data$status),
            levels = status_levels,
            labels = unname(axis_label_lookup[status_levels])
          )
          point_data$status_axis <- factor(
            as.character(point_data$status),
            levels = status_levels,
            labels = unname(axis_label_lookup[status_levels])
          )

          annotation_label <- ""
          annotation_y <- y_upper - 0.04
          bracket_y <- y_upper - 0.17
          if (length(status_levels) == 2) {
            p_value <- tryCatch(wilcox.test(expression_plot ~ status, data = plot_data)$p.value, error = function(e) NA_real_)
            if (!is.na(p_value)) {
              if (p_value < 0.001) {
                annotation_label <- "***"
              } else if (p_value < 0.01) {
                annotation_label <- "**"
              } else if (p_value < 0.05) {
                annotation_label <- "*"
              } else {
                annotation_label <- "ns"
              }
            }
          }

          jitter_layer <- if (fmt == "pdf") {
            ggrastr::geom_jitter_rast(
              data = point_data,
              width = 0.12,
              size = 0.55,
              alpha = 0.20,
              stroke = 0,
              inherit.aes = TRUE,
              raster.dpi = 200
            )
          } else {
            geom_jitter(
              data = point_data,
              width = 0.12,
              size = 0.55,
              alpha = 0.20,
              stroke = 0,
              inherit.aes = TRUE
            )
          }
          p <- ggplot(plot_data, aes(x = status_axis, y = expression_plot, fill = status, colour = status)) +
            geom_violin(
              trim = TRUE,
              alpha = 0.52,
              linewidth = 0.52,
              width = 0.94,
              scale = "width",
              adjust = 1.05,
              draw_quantiles = c(0.25, 0.5, 0.75)
            ) +
            geom_boxplot(
              width = 0.14,
              alpha = 0.78,
              outlier.shape = NA,
              linewidth = 0.42,
              fill = "#f8f4ec",
              colour = "#243137"
            ) +
            jitter_layer +
            stat_summary(
              fun = mean,
              geom = "point",
              shape = 21,
              size = 2.4,
              stroke = 0.45,
              fill = "white",
              colour = "#102033"
            ) +
            scale_fill_layer +
            scale_colour_layer +
            coord_cartesian(ylim = c(y_lower, y_upper), clip = "off") +
            labs(title = "__GENE__", x = "Status", y = "log1p(normalized expression)", fill = "Status") +
            theme_classic(base_size = 16, base_family = "__R_UI_FAMILY__") +
            theme(
              text = element_text(family = "__R_UI_FAMILY__"),
              plot.title = element_text(face = "bold", hjust = 0.5, colour = "#102033", size = 18),
              axis.text = element_text(colour = "#102033"),
              axis.text.x = element_text(margin = margin(t = 10), lineheight = 1.24, size = 11.2),
              axis.title = element_text(colour = "#102033", face = "bold"),
              legend.position = "none",
              panel.grid.minor = element_blank(),
              panel.grid.major.x = element_blank(),
              panel.grid.major.y = element_line(colour = "#ece7de", linewidth = 0.34),
              axis.line = element_line(colour = "#22303c", linewidth = 0.42),
              plot.margin = margin(t = 10, r = 18, b = 20, l = 14)
            )
          if (annotation_label != "") {
            p <- p +
              annotate("segment", x = 1.25, xend = 1.25, y = bracket_y - 0.03 * expr_span, yend = bracket_y, linewidth = 0.42, colour = "#102033") +
              annotate("segment", x = 1.25, xend = 1.75, y = bracket_y, yend = bracket_y, linewidth = 0.42, colour = "#102033") +
              annotate("segment", x = 1.75, xend = 1.75, y = bracket_y - 0.03 * expr_span, yend = bracket_y, linewidth = 0.42, colour = "#102033") +
              annotate("text", x = 1.5, y = annotation_y, label = annotation_label, family = "__R_UI_FAMILY__", fontface = "bold", size = 5.8, colour = "#102033")
          }
        }
        save_plot(p)
        """
    ).replace("__R_UI_FAMILY__", R_UI_FAMILY).replace("__GENE__", gene)
    try:
        return _render_r_figure(export, r_script, width=width, height=height, fmt=fmt, title="", subtitle="", prefix="scmr_sc_status_compare_")
    except Exception:
        logger.warning("R status comparison plot failed; falling back to lightweight renderer", exc_info=True)
        return _render_status_compare_png(frame, gene=gene, width=width, height=height)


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


def _categorical_color_map(values: Sequence[str], group_key: str) -> dict[str, str]:
    unique_values = sorted({str(value) if value not in (None, "") else "Unknown" for value in values})
    palette = CELLTYPE_PALETTE if group_key == "celltype" else PALETTE
    return {name: palette[idx % len(palette)] for idx, name in enumerate(unique_values)}


def _compute_local_category_purity(coords: np.ndarray, categories: Sequence[str]) -> np.ndarray:
    total = len(coords)
    if total == 0:
        return np.zeros(0, dtype=float)
    if total == 1:
        return np.ones(1, dtype=float)

    xs = coords[:, 0].astype(float)
    ys = coords[:, 1].astype(float)
    x_span = max(float(xs.max() - xs.min()), 1e-6)
    y_span = max(float(ys.max() - ys.min()), 1e-6)
    bins = int(np.clip(np.sqrt(total) / 5, 18, 52))
    bin_x = np.minimum(((xs - xs.min()) / x_span * (bins - 1)).astype(int), bins - 1)
    bin_y = np.minimum(((ys - ys.min()) / y_span * (bins - 1)).astype(int), bins - 1)
    total_grid = np.zeros((bins, bins), dtype=np.int32)
    np.add.at(total_grid, (bin_x, bin_y), 1)

    category_codes, _ = pd.factorize(pd.Series(categories, dtype="object").fillna("Unknown").astype(str), sort=True)
    category_grids: dict[int, np.ndarray] = {}
    for code in np.unique(category_codes):
        grid = np.zeros((bins, bins), dtype=np.int32)
        mask = category_codes == code
        np.add.at(grid, (bin_x[mask], bin_y[mask]), 1)
        category_grids[int(code)] = grid

    purity = np.zeros(total, dtype=float)
    for idx in range(total):
        x0 = max(bin_x[idx] - 1, 0)
        x1 = min(bin_x[idx] + 2, bins)
        y0 = max(bin_y[idx] - 1, 0)
        y1 = min(bin_y[idx] + 2, bins)
        local_total = int(total_grid[x0:x1, y0:y1].sum())
        local_same = int(category_grids[int(category_codes[idx])][x0:x1, y0:y1].sum())
        purity[idx] = local_same / max(local_total, 1)
    return np.clip(purity, 0.0, 1.0)


def _attach_categorical_render_style(frame: pd.DataFrame, group_key: str, selected_value: Optional[str] = None) -> tuple[pd.DataFrame, dict[str, str]]:
    styled = frame.copy()
    styled[group_key] = styled[group_key].fillna("Unknown").astype(str)
    color_map = _categorical_color_map(styled[group_key].tolist(), group_key)
    if selected_value and styled[group_key].nunique(dropna=False) == 1 and styled[group_key].iloc[0] == str(selected_value):
        color_map = {str(selected_value): "#A50F15"}
    purity = _compute_local_category_purity(styled.loc[:, ["umap_1", "umap_2"]].to_numpy(dtype=float), styled[group_key].tolist())
    styled["_point_purity"] = purity
    styled["_group_color"] = styled[group_key].map(color_map)

    if selected_value:
        selected_mask = styled.get("is_selected", False)
        if not isinstance(selected_mask, pd.Series):
            selected_mask = pd.Series(False, index=styled.index)
        selected_mask = selected_mask.astype(bool)
        styled["_point_size"] = np.where(selected_mask, 0.12 + 0.10 * purity, 0.03 + 0.035 * purity)
        styled["_point_alpha"] = np.where(selected_mask, 0.50 + 0.28 * purity, 0.05 + 0.12 * purity)
        styled["_draw_order"] = np.where(selected_mask, 1.0 + purity, purity * 0.45)
    else:
        styled["_point_size"] = 0.045 + 0.095 * purity
        styled["_point_alpha"] = 0.12 + 0.68 * purity
        styled["_draw_order"] = purity

    return styled, color_map


def _render_status_compare_png(frame: pd.DataFrame, gene: str, width: int, height: int) -> bytes:
    image = _new_canvas(width, height)
    draw = ImageDraw.Draw(image)
    left, top, right, bottom = 92, 78, width - 42, height - 86
    _draw_text(draw, (16, 12), gene, fill="#102033", size=24, bold=True)

    data = frame.loc[:, ["status", "expression"]].copy() if {"status", "expression"}.issubset(frame.columns) else pd.DataFrame(columns=["status", "expression"])
    data["status"] = data["status"].fillna("").astype(str)
    data["expression"] = pd.to_numeric(data["expression"], errors="coerce").fillna(0).clip(lower=0)
    data = data.loc[data["status"] != ""].copy()
    if data.empty:
        _draw_text(draw, (left, top + 20), "No status-stratified cells are available", fill="#64748b", size=20)
        return _save_png(image)

    data["expression_plot"] = data["expression"] if frame.attrs.get("expression_is_log1p", False) else np.log1p(data["expression"].to_numpy(dtype=float))
    preferred = ["Normal", "Tumor"]
    observed = data["status"].drop_duplicates().tolist()
    statuses = [value for value in preferred if value in observed] + [value for value in observed if value not in preferred]
    statuses = statuses[:4]
    data = data.loc[data["status"].isin(statuses)]
    max_expr = max(float(data["expression_plot"].max()), 1e-6)
    y_top = max_expr * 1.12
    y_bottom = 0.0
    y_span = max(y_top - y_bottom, 1e-6)

    draw.line((left, bottom, right, bottom), fill="#22303c", width=2)
    draw.line((left, top, left, bottom), fill="#22303c", width=2)
    for tick in range(5):
        value = y_bottom + y_span * tick / 4
        y = bottom - int((value - y_bottom) / y_span * (bottom - top))
        draw.line((left - 5, y, right, y), fill="#ece7de" if tick else "#22303c", width=1)
        _draw_text(draw, (24, y - 8), f"{value:.1f}", fill="#364152", size=14)

    rng = np.random.default_rng(42)
    colors = {"Tumor": "#8f3b2f", "Normal": "#2f6f66"}
    fills = {"Tumor": "#e7b8ad", "Normal": "#b7d6cf"}
    slot_width = (right - left) / max(len(statuses), 1)
    for idx, status_value in enumerate(statuses):
        values = data.loc[data["status"] == status_value, "expression_plot"].to_numpy(dtype=float)
        raw_values = data.loc[data["status"] == status_value, "expression"].to_numpy(dtype=float)
        if len(values) == 0:
            continue
        center_x = int(left + slot_width * (idx + 0.5))
        box_w = int(min(92, slot_width * 0.34))
        q1, median, q3 = np.percentile(values, [25, 50, 75])
        low, high = np.percentile(values, [5, 95])

        def y_for(value: float) -> int:
            return bottom - int((float(value) - y_bottom) / y_span * (bottom - top))

        y_low, y_high = y_for(low), y_for(high)
        y_q1, y_med, y_q3 = y_for(q1), y_for(median), y_for(q3)
        color = colors.get(status_value, "#5F8FA8")
        fill = fills.get(status_value, "#d2d7dd")

        density_bins = np.linspace(y_bottom, y_top, 28)
        hist, edges = np.histogram(values, bins=density_bins)
        max_hist = max(int(hist.max()), 1)
        points_left = []
        points_right = []
        for count, lo, hi in zip(hist, edges[:-1], edges[1:]):
            y_mid = y_for((lo + hi) / 2)
            half = int((count / max_hist) * min(slot_width * 0.28, 72))
            points_left.append((center_x - half, y_mid))
            points_right.append((center_x + half, y_mid))
        if points_left and points_right:
            draw.polygon(points_left + points_right[::-1], fill=fill, outline=color)

        draw.line((center_x, y_low, center_x, y_high), fill="#243137", width=2)
        draw.rectangle((center_x - box_w // 2, y_q3, center_x + box_w // 2, y_q1), fill="#f8f4ec", outline="#243137", width=2)
        draw.line((center_x - box_w // 2, y_med, center_x + box_w // 2, y_med), fill="#102033", width=3)

        sample_size = min(len(values), 1200)
        if sample_size:
            sample = rng.choice(values, size=sample_size, replace=False)
            jitter = rng.uniform(-slot_width * 0.18, slot_width * 0.18, size=sample_size)
            for x_offset, value in zip(jitter, sample):
                x = int(center_x + x_offset)
                y = y_for(value)
                draw.ellipse((x - 1, y - 1, x + 1, y + 1), fill=_blend_hex_to_background(color, 0.38), outline=None)

        detect_rate = float((raw_values > 0).mean() * 100)
        mean_value = float(np.mean(values))
        label = f"{status_value}\nmean {mean_value:.2f} | exp {detect_rate:.0f}%"
        lines = label.split("\n")
        _draw_text(draw, (center_x - int(slot_width * 0.34), bottom + 12), lines[0], fill="#102033", size=15, bold=True)
        _draw_text(draw, (center_x - int(slot_width * 0.34), bottom + 32), lines[1], fill="#364152", size=13)

    _draw_text(draw, (left + (right - left) // 2 - 28, height - 28), "Status", fill="#102033", size=16, bold=True)
    _draw_text(draw, (10, top - 30), "log1p(normalized expression)", fill="#102033", size=15, bold=True)
    return _save_png(image)


def _blend_hex_to_background(color: str, alpha: float, background: str = "#f7f5ef") -> str:
    fg = np.array(_hex_to_rgb(color), dtype=float)
    bg = np.array(_hex_to_rgb(background), dtype=float)
    mixed = np.round(bg + np.clip(alpha, 0.0, 1.0) * (fg - bg)).astype(int)
    return "#{:02x}{:02x}{:02x}".format(*mixed.tolist())


def _plot_bounds(width: int, height: int, legend_width: int) -> tuple[int, int, int, int]:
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
    color_map: dict[str, str],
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
