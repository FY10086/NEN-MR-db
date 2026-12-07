"""
Direct h5ad-backed atlas access for the visualization MVP.
"""
from __future__ import annotations

from collections import OrderedDict
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import h5py
import numpy as np
import pandas as pd


CELLTYPE_LABEL_ALIASES = {
    "Natural killer cell": "CD8 T cell",
}


class AtlasStore:
    def __init__(self, h5ad_path: Union[Path, str]):
        self.h5ad_path = Path(h5ad_path)
        self.is_release_atlas = self.h5ad_path.name == "NENIA_v1_final.h5ad"
        self.expression_path = (self.h5ad_path.parent.parent / "browser_v1" / self.h5ad_path.with_suffix(".columns.h5").name) if self.is_release_atlas else self.h5ad_path
        self._obs_frame: Optional[pd.DataFrame] = None
        self._gene_to_index: Optional[Dict[str, int]] = None
        self._umap_coords: Optional[np.ndarray] = None
        self._gene_expression_cache: OrderedDict[str, np.ndarray] = OrderedDict()
        self._gene_plot_frame_cache: OrderedDict[Tuple[str, str, str], pd.DataFrame] = OrderedDict()
        self._gene_cache_limit = 24
        self._frame_cache_limit = 8

    def get_obs_frame(self) -> pd.DataFrame:
        if self._obs_frame is None:
            with h5py.File(self.h5ad_path, "r") as handle:
                obs = handle["obs"]
                data = {}
                for key in obs.keys():
                    if key == "_index":
                        data[key] = _decode_array(obs[key][:])
                        continue
                    if isinstance(obs[key], h5py.Group) and {"categories", "codes"} <= set(obs[key].keys()):
                        data[key] = _decode_categorical_group(obs[key])
                self._obs_frame = pd.DataFrame(data)
                if self.is_release_atlas:
                    frame = self._obs_frame
                    frame["status"] = frame["tissue_origin"].map({"NEN": "Tumor", "normal": "Normal", "adjacent": "Normal"})
                    frame["organ"] = frame["organ"].map({"Lung":"lung", "Stomach":"stomach", "Pancreas":"pancreas", "Small intestine":"small_intestine"})
                    if frame[["status","organ","celltype"]].isna().any().any():
                        raise ValueError("Incomplete atlas metadata")
        return self._obs_frame

    def get_umap_coords(self) -> np.ndarray:
        if self._umap_coords is None:
            with h5py.File(self.h5ad_path, "r") as handle:
                self._umap_coords = handle["obsm"]["X_umap"][:]
            self._umap_coords.flags.writeable = False
        return self._umap_coords

    def lookup_gene(self, gene_symbol: str) -> Optional[int]:
        return self._gene_index().get(self._normalize_gene_symbol(gene_symbol))

    def get_gene_expression(self, gene_symbol: str) -> np.ndarray:
        normalized_gene = self._normalize_gene_symbol(gene_symbol)
        if normalized_gene in self._gene_expression_cache:
            cached = self._gene_expression_cache.pop(normalized_gene)
            self._gene_expression_cache[normalized_gene] = cached
            return cached

        var_idx = self.lookup_gene(normalized_gene)
        if var_idx is None:
            raise KeyError(f"Unknown gene: {gene_symbol}")
        with h5py.File(self.expression_path, "r") as handle:
            x = handle["X"]
            if self.is_release_atlas and (handle.attrs.get("source_name") != self.h5ad_path.name or x.attrs.get("encoding-type") != "csc_matrix"):
                raise ValueError("Invalid atlas expression index")
            shape = tuple(int(v) for v in x.attrs["shape"])
            n_obs = shape[0]
            indptr = x["indptr"]
            indices = x["indices"]
            data = x["data"]
            start = int(indptr[var_idx])
            end = int(indptr[var_idx + 1])
            expr = np.zeros(n_obs, dtype=data.dtype if self.is_release_atlas else np.float32)
            expr[indices[start:end]] = data[start:end]
            expr.flags.writeable = False
            self._remember_cached_array(self._gene_expression_cache, normalized_gene, expr, self._gene_cache_limit)
            return expr

    def get_gene_plot_frame(
        self,
        gene_symbol: str,
        *,
        status_column: str,
        celltype_column: str,
    ) -> pd.DataFrame:
        normalized_gene = self._normalize_gene_symbol(gene_symbol)
        cache_key = (normalized_gene, status_column, celltype_column)
        if cache_key in self._gene_plot_frame_cache:
            cached = self._gene_plot_frame_cache.pop(cache_key)
            self._gene_plot_frame_cache[cache_key] = cached
            return cached

        obs = self.get_obs_frame()
        coords = self.get_umap_coords()
        expression = self.get_gene_expression(normalized_gene)
        frame = pd.DataFrame(
            {
                "umap_1": coords[:, 0],
                "umap_2": coords[:, 1],
                "expression": expression,
                "organ": obs["organ"].fillna("Unknown").astype(str),
                "status": _series_or_unknown(obs, status_column),
                "celltype": normalize_celltype_series(_series_or_unknown(obs, celltype_column)),
            }
        )
        frame.attrs["expression_is_log1p"] = self.is_release_atlas
        self._remember_cached_frame(cache_key, frame)
        return frame

    def _gene_index(self) -> Dict[str, int]:
        if self._gene_to_index is None:
            with h5py.File(self.h5ad_path, "r") as handle:
                var = handle["var"]
                if self.is_release_atlas:
                    col = var["gene_symbol"]
                    symbols = _decode_categorical_group(col) if isinstance(col, h5py.Group) else _decode_array(col[:])
                    ids = _decode_array(var[var.attrs["_index"]][:])
                    self._gene_to_index = {gene.upper(): i for i, gene in enumerate(ids)}
                    self._gene_to_index.update({symbol.upper(): i for i, symbol in enumerate(symbols) if symbol})
                else:
                    self._gene_to_index = {symbol.upper(): i for i, symbol in enumerate(_decode_array(var["gene_symbols"][:]))}
        return self._gene_to_index

    @staticmethod
    def _normalize_gene_symbol(gene_symbol: str) -> str:
        return str(gene_symbol).upper().strip()

    @staticmethod
    def _remember_cached_array(
        cache: OrderedDict[str, np.ndarray],
        key: str,
        value: np.ndarray,
        limit: int,
    ) -> None:
        cache[key] = value
        while len(cache) > limit:
            cache.popitem(last=False)

    def _remember_cached_frame(self, key: Tuple[str, str, str], frame: pd.DataFrame) -> None:
        self._gene_plot_frame_cache[key] = frame
        while len(self._gene_plot_frame_cache) > self._frame_cache_limit:
            self._gene_plot_frame_cache.popitem(last=False)


def _decode_array(values: np.ndarray) -> List[str]:
    decoded = []
    for value in values:
        if isinstance(value, bytes):
            decoded.append(value.decode())
        else:
            decoded.append(str(value))
    return decoded


def _decode_categorical_group(group: h5py.Group) -> List[Optional[str]]:
    categories = _decode_array(group["categories"][:])
    decoded = []
    for code in group["codes"][:]:
        index = int(code)
        decoded.append(categories[index] if index >= 0 else None)
    return decoded


def _series_or_unknown(obs: pd.DataFrame, column: str) -> pd.Series:
    if column in obs.columns:
        return obs[column].fillna("Unknown").astype(str)
    lowered = {str(name).strip().lower(): name for name in obs.columns}
    actual = lowered.get(str(column).strip().lower())
    if actual is not None:
        return obs[actual].fillna("Unknown").astype(str)
    return pd.Series(["Unknown"] * len(obs), index=obs.index, dtype="object")


def normalize_celltype_label(value: object) -> str:
    label = "Unknown" if value in (None, "") else str(value)
    return CELLTYPE_LABEL_ALIASES.get(label, label)


def normalize_celltype_series(values: pd.Series) -> pd.Series:
    return values.fillna("Unknown").astype(str).map(normalize_celltype_label)
