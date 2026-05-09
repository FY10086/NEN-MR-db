"""
Legacy compatibility layer for shared rendering helpers.

New code should import from `render_core`, `mr_render`, or `single_cell_render`.
"""
from __future__ import annotations

from .render_core import CELLTYPE_PALETTE, PALETTE, R_UI_FAMILY, compose_dashboard_png, logger, png_to_pdf_bytes

__all__ = [
    "CELLTYPE_PALETTE",
    "PALETTE",
    "R_UI_FAMILY",
    "compose_dashboard_png",
    "logger",
    "png_to_pdf_bytes",
]
