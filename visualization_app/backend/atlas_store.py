"""
Direct h5ad-backed atlas access for the visualization MVP.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Union

import h5py
import numpy as np
import pandas as pd


class AtlasStore:
    def __init__(self, h5ad_path: Union[Path, str]):
        self.h5ad_path = Path(h5ad_path)
        self._obs_frame: Optional[pd.DataFrame] = None
        self._gene_to_index: Optional[Dict[str, int]] = None
        self._umap_coords: Optional[np.ndarray] = None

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
        return self._obs_frame.copy()

    def get_umap_coords(self) -> np.ndarray:
        if self._umap_coords is None:
            with h5py.File(self.h5ad_path, "r") as handle:
                self._umap_coords = handle["obsm"]["X_umap"][:].astype(np.float32)
        return self._umap_coords.copy()

    def lookup_gene(self, gene_symbol: str) -> Optional[int]:
        return self._gene_index().get(gene_symbol.upper().strip())

    def get_gene_expression(self, gene_symbol: str) -> np.ndarray:
        var_idx = self.lookup_gene(gene_symbol)
        if var_idx is None:
            raise KeyError(f"Unknown gene: {gene_symbol}")
        with h5py.File(self.h5ad_path, "r") as handle:
            x = handle["X"]
            shape = tuple(int(v) for v in x.attrs["shape"])
            n_obs = shape[0]
            indptr = x["indptr"]
            indices = x["indices"]
            data = x["data"]
            start = int(indptr[var_idx])
            end = int(indptr[var_idx + 1])
            expr = np.zeros(n_obs, dtype=np.float32)
            expr[indices[start:end]] = data[start:end]
            return expr

    def _gene_index(self) -> Dict[str, int]:
        if self._gene_to_index is None:
            with h5py.File(self.h5ad_path, "r") as handle:
                gene_symbols = _decode_array(handle["var"]["gene_symbols"][:])
            self._gene_to_index = {symbol.upper(): idx for idx, symbol in enumerate(gene_symbols)}
        return self._gene_to_index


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
