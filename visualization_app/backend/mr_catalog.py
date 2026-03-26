"""
MR dataset discovery and query helpers for the visualization MVP.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Union

import pandas as pd


DEFAULT_METHOD_SOURCE = "eQTL_GCST004746_Lung_cancer.csv"


def build_dataset_display_name(filename: str) -> str:
    if "C3" in filename:
        return "finngen-cancertype"
    if "Mix_cancer" in filename:
        return "GWAScatalog-Pan-cancer"
    marker = "eQTL_"
    end = "_cancer"
    if marker in filename and end in filename:
        start_idx = filename.index(marker) + len(marker)
        end_idx = filename.index(end) + len(end)
        cancer_label = filename[start_idx:end_idx]
    else:
        cancer_label = filename.replace(".csv", "")
    cancer_label = cancer_label.replace("Mix_cancer", "Pan-cancer")
    return f"GWAScatalog-{cancer_label}"


def discover_methods(csv_path: Path) -> List[str]:
    table = pd.read_csv(csv_path, usecols=["method"])
    methods: List[str] = []
    seen: Set[str] = set()
    for method in table["method"].dropna().astype(str):
        if method not in seen:
            seen.add(method)
            methods.append(method)
    return methods


def default_organ_for_dataset(filename: str) -> Optional[str]:
    upper_name = filename.upper()
    if "MIX_CANCER" in upper_name:
        return "ALL"
    if "LUNG_CANCER" in upper_name:
        return "lung"
    if "PANCREAS" in upper_name:
        return "pancreas"
    if "STOMACH" in upper_name:
        return "stomach"
    if "SMALL_INTESTINE" in upper_name:
        return "small_intestine"
    return None


def resolve_celltype_source_column() -> str:
    return "celltype_manual"


class MRCatalog:
    def __init__(self, results_root: Union[Path, str]):
        self.results_root = Path(results_root)

    def list_datasets(self) -> List[Dict[str, str]]:
        datasets = []
        for csv_path in sorted(self.results_root.glob("*.csv")):
            if csv_path.name.startswith("filter"):
                continue
            datasets.append(
                {
                    "dataset_id": csv_path.name,
                    "display_name": build_dataset_display_name(csv_path.name),
                    "default_organ": default_organ_for_dataset(csv_path.name) or "",
                }
            )
        return datasets

    def available_methods(self, source_filename: str = DEFAULT_METHOD_SOURCE) -> List[str]:
        return discover_methods(self.results_root / source_filename)

    def query_dataset(
        self,
        dataset_id: str,
        significance_mode: str,
        significance_threshold: Optional[float],
        methods: Iterable[str],
    ) -> dict:
        dataset_path = self.results_root / dataset_id
        frame = pd.read_csv(dataset_path)
        filtered = self._apply_significance(frame, significance_mode, significance_threshold)
        filtered = self._apply_methods(filtered, methods)
        filtered = filtered.sort_values(by=["fdr", "pval"], ascending=[True, True], kind="mergesort")
        rows = [
            {key: self._sanitize_value(value) for key, value in row.items()}
            for row in filtered.to_dict(orient="records")
        ]
        return {
            "dataset_id": dataset_id,
            "row_count": len(rows),
            "rows": rows,
            "default_organ": default_organ_for_dataset(dataset_id),
        }

    @staticmethod
    def _apply_significance(
        frame: pd.DataFrame,
        significance_mode: str,
        threshold: Optional[float],
    ) -> pd.DataFrame:
        mode = (significance_mode or "none").lower()
        if mode == "none" or threshold is None:
            return frame.copy()
        if mode not in {"pval", "fdr"}:
            raise ValueError(f"Unsupported significance mode: {significance_mode}")
        return frame.loc[frame[mode] < float(threshold)].copy()

    @staticmethod
    def _apply_methods(frame: pd.DataFrame, methods: Iterable[str]) -> pd.DataFrame:
        normalized = [method for method in methods if method]
        if not normalized or "ALL" in normalized:
            return frame
        return frame.loc[frame["method"].isin(normalized)].copy()

    @staticmethod
    def _sanitize_value(value: Any) -> Any:
        if value is None:
            return None
        if pd.isna(value):
            return None
        if isinstance(value, float) and not math.isfinite(value):
            return None
        return value
