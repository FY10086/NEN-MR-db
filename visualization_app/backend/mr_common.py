"""
Shared data preparation helpers for MR figure rendering.
"""
from __future__ import annotations

from typing import Optional, Sequence

import numpy as np
import pandas as pd

from .render_core import _gene_labels, _numeric_series


def prepare_ranked_gene_frame(frame: pd.DataFrame) -> pd.DataFrame:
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


def rank_gene_rows(frame: pd.DataFrame, limit: Optional[int] = None) -> pd.DataFrame:
    ranked = frame.copy()
    ranked["_rank_fdr"] = ranked["_fdr_value"].fillna(1.0)
    ranked["_rank_pval"] = ranked["_pval"].fillna(1.0)
    ranked = ranked.sort_values(["_rank_fdr", "_rank_pval", "_gene_label"], kind="stable")
    ranked = ranked.drop_duplicates(subset=["_gene_label"], keep="first").copy()
    if limit is not None:
        ranked = ranked.head(limit).copy()
    return ranked


def normalize_gene_set(genes: Optional[Sequence[str]]) -> set[str]:
    return {str(gene).strip().upper() for gene in (genes or []) if str(gene).strip()}


def select_heatmap_rows(
    frame: pd.DataFrame,
    genes: Optional[Sequence[str]] = None,
    limit: int = 12,
) -> pd.DataFrame:
    selected = prepare_ranked_gene_frame(frame)
    if selected.empty:
        return selected

    normalized_genes = normalize_gene_set(genes)
    if normalized_genes:
        selected = selected.loc[selected["_gene_label"].str.upper().isin(normalized_genes)].copy()
    else:
        significant = selected.loc[selected["_pval"] < 0.05].copy()
        selected = significant if not significant.empty else selected
    if selected.empty:
        return selected
    return rank_gene_rows(selected, limit=None if normalized_genes else limit).reset_index(drop=True)


def select_volcano_rows(frame: pd.DataFrame) -> pd.DataFrame:
    selected = prepare_ranked_gene_frame(frame)
    if selected.empty:
        return selected
    selected = selected.dropna(subset=["_beta", "_pval"]).copy()
    selected = selected.loc[selected["_pval"] > 0].copy()
    if selected.empty:
        return selected
    selected = rank_gene_rows(selected)
    selected["_neg_log10_p"] = -np.log10(np.clip(selected["_pval"], 1e-300, None))
    return selected.reset_index(drop=True)
