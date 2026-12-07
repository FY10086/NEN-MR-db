"""MR dataset discovery and query helpers for the visualization MVP."""
from __future__ import annotations

import math
import re
from collections import OrderedDict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Union

import pandas as pd


DEFAULT_METHOD_SOURCE = "eQTL_GCST004746_Lung_cancer.csv"
DEFAULT_TRAIT_METHOD_SOURCE = "GCST004746_Lung_cancer_-6.csv"
TRAIT_IV_PATTERN = re.compile(r"_(?P<iv>(?:-?\d+)|(?:1e-\d+))\.csv$", re.IGNORECASE)
TRAIT_PREFIX_PATTERN = re.compile(r"^[A-Za-z]+\d+_")

TRAIT_CANCER_TOKEN_MAP = {
    "SCLC": "LUNG_CANCER",
    "LUNG": "LUNG_CANCER",
    "PANCREAS": "PANCREAS_CANCER",
    "PANCREATIC": "PANCREAS_CANCER",
    "STOMACH": "STOMACH_CANCER",
    "GASTRIC": "STOMACH_CANCER",
    "SMALL_INTESTINE": "SMALL_INTESTINE_CANCER",
    "COLORECTAL": "COLORECTAL_CANCER",
    "COLON": "COLORECTAL_CANCER",
    "RECTAL": "RECTUM_CANCER",
    "RECTUM": "RECTUM_CANCER",
    "BREAST": "BREAST_CANCER",
    "PROSTATE": "PROSTATE_CANCER",
    "THYROID": "THYROID_CANCER",
    "BLADDER": "BLADDER_CANCER",
    "KIDNEY": "KIDNEY_CANCER",
}

TRAIT_DISPLAY_TOKEN_MAP = {
    "C3_LUNG_NEUROENDO_EXALLC": "Lung NENs",
    "C3_PANCREAS_NEUROENDOCRINE_EXALLC": "Pancreatic NENs",
    "C3_STOMACH_NEUROENDOCRINE_EXALLC": "Gastric NENs",
    "C3_SMALL_INTESTINE_NEUROENDOCRINE_EXALLC": "Small intestinal NENs",
    "C3_COLORECTAL_NEUROENDO_EXALLC": "Colorectal NENs",
    "C3_RECTUM_NEUROENDOCRINE_EXALLC": "Rectal NENs",
}


def nen_type_display_name(dataset_id: str) -> str:
    """User-facing NEN endpoint name. Clinical trait labels are not rewritten here."""
    upper = str(dataset_id or "").upper()
    if not upper:
        return ""
    if "GCST90624810" in upper or "AFRICAN_AMERICAN" in upper:
        return "Small-cell lung cancer (African American)"
    if "GCST004746" in upper:
        return "Small-cell lung cancer"
    if "MIX_CANCER" in upper or "PAN_CANCER" in upper or "PAN-CANCER" in upper:
        return "Pan-NENs"
    for key, label in TRAIT_DISPLAY_TOKEN_MAP.items():
        if key in upper:
            return label
    if "SMALL_INTESTINE" in upper:
        return "Small intestinal NENs"
    if "COLORECTAL" in upper:
        return "Colorectal NENs"
    if "RECTUM" in upper or "RECTAL" in upper:
        return "Rectal NENs"
    if "PANCREA" in upper:
        return "Pancreatic NENs"
    if "STOMACH" in upper or "GASTRIC" in upper:
        return "Gastric NENs"
    if "LUNG_NEUROENDO" in upper or "C3_LUNG" in upper:
        return "Lung NENs"
    return ""


def build_dataset_display_name(filename: str) -> str:
    label = nen_type_display_name(filename)
    if "C3_" in str(filename or ""):
        return f"FinnGen {label or 'NEN'}"
    if label:
        return f"GWAS {label}"
    return str(filename or "").replace(".csv", "") or "Dataset"


def dataset_source_label(dataset_id: str) -> str:
    token = str(dataset_id or "")
    if "C3_" in token:
        return "FinnGen"
    if "GCST" in token.upper() or "Mix_cancer" in token:
        return "GWAS Catalog"
    return "GWAS Catalog"


def dataset_project_tag(dataset_id: str) -> str:
    source = dataset_source_label(dataset_id)
    if source == "FinnGen":
        return "FinnGen C3"
    return "GWAS Catalog"


def split_trait_dataset_filename(filename: str) -> tuple[str, str]:
    match = TRAIT_IV_PATTERN.search(filename)
    if not match:
        return filename.replace(".csv", ""), ""
    base = filename[: match.start()]
    return base, match.group("iv")


def build_trait_dataset_display_name(filename: str) -> str:
    base_name, _ = split_trait_dataset_filename(filename)
    return nen_type_display_name(base_name) or nen_type_display_name(filename) or base_name.replace("_", " ")


def strip_trait_prefix(value: Any) -> str:
    token = str(value or "").strip()
    if not token:
        return ""
    return TRAIT_PREFIX_PATTERN.sub("", token)


def canonical_cancer_label(value: Any) -> str:
    token = strip_trait_prefix(value).upper()
    if not token:
        return ""
    if "MIX_CANCER" in token or "PAN_CANCER" in token:
        return "PAN_CANCER"
    cancer_match = re.search(r"([A-Z]+(?:_[A-Z]+)*)_CANCER", token)
    if cancer_match:
        return f"{cancer_match.group(1)}_CANCER"
    for needle, label in TRAIT_CANCER_TOKEN_MAP.items():
        if needle in token:
            return label
    return ""


def canonical_dataset_side_label(value: Any) -> str:
    raw_token = str(value or "").strip().upper()
    if not raw_token:
        return ""
    if raw_token in TRAIT_DISPLAY_TOKEN_MAP or re.match(r"^C3_[A-Z_]+NEUROENDO", raw_token):
        return canonical_cancer_label(raw_token)
    if "MIX_CANCER" in raw_token or "PAN_CANCER" in raw_token:
        return "PAN_CANCER"
    cancer_match = re.search(r"([A-Z]+(?:_[A-Z]+)*)_CANCER", raw_token)
    if cancer_match:
        return f"{cancer_match.group(1)}_CANCER"
    return ""


def normalize_trait_feature_label(value: Any) -> str:
    token = strip_trait_prefix(value)
    return token.strip().upper()


def resolve_trait_feature(exposure: Any, outcome: Any, nen_label: str) -> str:
    exposure_label = canonical_dataset_side_label(exposure)
    outcome_label = canonical_dataset_side_label(outcome)
    exposure_feature = normalize_trait_feature_label(exposure)
    outcome_feature = normalize_trait_feature_label(outcome)
    if nen_label:
        if exposure_label == nen_label and outcome_feature:
            return outcome_feature
        if outcome_label == nen_label and exposure_feature:
            return exposure_feature
    if exposure_label and not outcome_label:
        return outcome_feature
    if outcome_label and not exposure_label:
        return exposure_feature
    return outcome_feature or exposure_feature


def resolve_trait_nen_role(exposure: Any, outcome: Any, nen_label: str) -> str:
    if not nen_label:
        return ""
    if canonical_dataset_side_label(exposure) == nen_label:
        return "exposure"
    if canonical_dataset_side_label(outcome) == nen_label:
        return "outcome"
    return ""


def build_trait_direction(exposure: Any, outcome: Any) -> str:
    exposure_label = canonical_dataset_side_label(exposure) or normalize_trait_feature_label(exposure)
    outcome_label = canonical_dataset_side_label(outcome) or normalize_trait_feature_label(outcome)
    if not exposure_label and not outcome_label:
        return ""
    return f"{exposure_label or '-'} -> {outcome_label or '-'}"


def display_trait_direction(exposure: Any, outcome: Any, nen_label: str, nen_display: str) -> str:
    """Show the dataset NEN endpoint by its display name and leave the clinical trait unchanged."""
    role = resolve_trait_nen_role(exposure, outcome, nen_label)
    left = normalize_trait_feature_label(exposure) or "-"
    right = normalize_trait_feature_label(outcome) or "-"
    if role == "exposure" and nen_display:
        left = nen_display
    elif role == "outcome" and nen_display:
        right = nen_display
    return f"{left} -> {right}"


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
    if "C3_LUNG" in upper_name:
        return "lung"
    if "C3_PANCREAS" in upper_name:
        return "pancreas"
    if "C3_STOMACH" in upper_name:
        return "stomach"
    if "C3_SMALL_INTESTINE" in upper_name:
        return "small_intestine"
    # The current single-cell atlas does not include colon/rectum-specific data.
    # Keep these eQTL datasets selectable for MR, but mark their SC badge as unavailable.
    if "C3_COLORECTAL" in upper_name or "C3_RECTUM" in upper_name:
        return None
    if "LUNG_CANCER" in upper_name:
        return "lung"
    if "PANCREAS" in upper_name:
        return "pancreas"
    if "STOMACH" in upper_name:
        return "stomach"
    if "SMALL_INTESTINE" in upper_name:
        return "small_intestine"
    return None


PREFERRED_CELLTYPE_COLUMNS: Sequence[str] = ("celltype", "cell_type", "celltype_manual")
PREFERRED_STATUS_COLUMNS: Sequence[str] = ("status", "condition_group", "group", "organ_status")


def resolve_celltype_source_column(columns: Optional[Iterable[str]] = None) -> str:
    if columns is None:
        return PREFERRED_CELLTYPE_COLUMNS[-1]
    lookup = {str(column).strip().lower(): str(column) for column in columns}
    for column in PREFERRED_CELLTYPE_COLUMNS:
        if column in lookup:
            return lookup[column]
    return PREFERRED_CELLTYPE_COLUMNS[-1]


def resolve_status_source_column(columns: Optional[Iterable[str]] = None) -> Optional[str]:
    if columns is None:
        return PREFERRED_STATUS_COLUMNS[0]
    lookup = {str(column).strip().lower(): str(column) for column in columns}
    for column in PREFERRED_STATUS_COLUMNS:
        if column in lookup:
            return lookup[column]
    return None


class MRCatalog:
    def __init__(self, results_root: Union[Path, str], extra_results_roots: Optional[Sequence[Union[Path, str]]] = None):
        self.results_root = Path(results_root)
        self.results_roots = [self.results_root]
        for root in extra_results_roots or []:
            root_path = Path(root)
            if root_path not in self.results_roots:
                self.results_roots.append(root_path)
        self._dataset_cache: OrderedDict[str, pd.DataFrame] = OrderedDict()
        self._dataset_cache_limit = 12

    def list_datasets(self) -> List[Dict[str, str]]:
        datasets = []
        for root in self.results_roots:
            for csv_path in sorted(root.glob("*.csv")):
                if csv_path.name.startswith("filter"):
                    continue
                datasets.append(
                    {
                        "dataset_id": csv_path.name,
                        "display_name": build_dataset_display_name(csv_path.name),
                        "dataset_source": dataset_source_label(csv_path.name),
                        "dataset_project_tag": dataset_project_tag(csv_path.name),
                        "default_organ": default_organ_for_dataset(csv_path.name) or "",
                    }
                )
        return datasets

    def available_methods(self, source_filename: str = DEFAULT_METHOD_SOURCE) -> List[str]:
        return discover_methods(self._dataset_file_path(source_filename))

    def query_dataset(
        self,
        dataset_id: str,
        significance_mode: str,
        significance_threshold: Optional[float],
        methods: Iterable[str],
    ) -> dict:
        frame = self._load_dataset(dataset_id)
        filtered = self._apply_significance(frame, significance_mode, significance_threshold)
        filtered = self._apply_methods(filtered, methods)
        filtered = filtered.sort_values(by=["fdr", "pval"], ascending=[True, True], kind="mergesort")
        dataset_nen_label = canonical_cancer_label(dataset_id)
        nen_display = nen_type_display_name(dataset_id)
        rows = []
        for row in filtered.to_dict(orient="records"):
            sanitized = {key: self._sanitize_value(value) for key, value in row.items()}
            if "outcome" in sanitized:
                sanitized["nen_cancer_type"] = nen_display or canonical_cancer_label(sanitized.get("outcome")) or dataset_nen_label
            rows.append(sanitized)
        return {
            "dataset_id": dataset_id,
            "row_count": len(rows),
            "rows": rows,
            "default_organ": default_organ_for_dataset(dataset_id),
        }

    def query_gene_across_datasets(
        self,
        gene: str,
        dataset_scope,
        significance_mode: str,
        significance_threshold: Optional[float],
        methods: Iterable[str],
    ) -> dict:
        normalized_gene = str(gene or "").strip()
        if not normalized_gene:
            return {"gene": "", "dataset_scope": dataset_scope or "all", "row_count": 0, "rows": []}

        datasets = self.list_datasets()
        dataset_ids = _normalize_dataset_scope(dataset_scope)
        selected_scope = "all" if not dataset_ids else ",".join(dataset_ids)
        if not dataset_ids:
            selected_datasets = datasets
        else:
            available = {dataset["dataset_id"]: dataset for dataset in datasets}
            missing = [dataset_id for dataset_id in dataset_ids if dataset_id not in available]
            if missing:
                raise FileNotFoundError(f"MR dataset not found: {', '.join(missing)}")
            selected_datasets = [available[dataset_id] for dataset_id in dataset_ids]

        rows: list[dict] = []
        gene_upper = normalized_gene.upper()
        for dataset in selected_datasets:
            frame = self._load_dataset(dataset["dataset_id"])
            if "gene" not in frame.columns:
                continue
            gene_frame = frame.loc[frame["gene"].astype(str).str.upper() == gene_upper].copy()
            if gene_frame.empty:
                continue
            gene_frame = self._apply_significance(gene_frame, significance_mode, significance_threshold)
            gene_frame = self._apply_methods(gene_frame, methods)
            if gene_frame.empty:
                continue
            gene_frame = gene_frame.sort_values(by=["fdr", "pval"], ascending=[True, True], kind="mergesort")
            dataset_nen_label = canonical_cancer_label(dataset["dataset_id"])
            nen_display = nen_type_display_name(dataset["dataset_id"])
            for row in gene_frame.to_dict(orient="records"):
                sanitized = {key: self._sanitize_value(value) for key, value in row.items()}
                sanitized["dataset_id"] = dataset["dataset_id"]
                sanitized["dataset_display_name"] = dataset.get("display_name") or build_dataset_display_name(dataset["dataset_id"])
                sanitized["dataset_source"] = dataset.get("dataset_source") or dataset_source_label(dataset["dataset_id"])
                sanitized["dataset_project_tag"] = dataset.get("dataset_project_tag") or dataset_project_tag(dataset["dataset_id"])
                sanitized["project"] = _browse_project_label(dataset["dataset_id"], sanitized["dataset_display_name"])
                sanitized["default_organ"] = dataset.get("default_organ") or default_organ_for_dataset(dataset["dataset_id"]) or ""
                if "outcome" in sanitized:
                    sanitized["nen_cancer_type"] = nen_display or canonical_cancer_label(sanitized.get("outcome")) or dataset_nen_label
                rows.append(sanitized)

        rows = _sort_browse_rows(rows)
        return {
            "gene": normalized_gene,
            "dataset_scope": selected_scope or "all",
            "row_count": len(rows),
            "rows": rows,
        }

    def _load_dataset(self, dataset_id: str) -> pd.DataFrame:
        normalized = str(dataset_id).strip()
        if normalized in self._dataset_cache:
            cached = self._dataset_cache.pop(normalized)
            self._dataset_cache[normalized] = cached
            return cached
        dataset_path = self._dataset_file_path(normalized)
        frame = pd.read_csv(dataset_path)
        self._dataset_cache[normalized] = frame
        while len(self._dataset_cache) > self._dataset_cache_limit:
            self._dataset_cache.popitem(last=False)
        return frame

    def _dataset_file_path(self, dataset_id: str) -> Path:
        for root in self.results_roots:
            candidate = root / dataset_id
            if candidate.exists():
                return candidate
        return self.results_root / dataset_id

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
        if value is None or isinstance(value, bool):
            return value
        if isinstance(value, int):
            return value
        if isinstance(value, float):
            return value if math.isfinite(value) else None
        # DataFrame.to_dict can hand back numpy scalars. JSON only accepts plain numbers.
        type_name = type(value).__name__
        if type_name.startswith("float"):
            number = float(value)
            return number if math.isfinite(number) else None
        if type_name.startswith("int"):
            return int(value)
        try:
            missing = pd.isna(value)
        except (TypeError, ValueError):
            return value
        if getattr(missing, "ndim", 0) == 0 and bool(missing):
            return None
        return value


class TraitMRCatalog(MRCatalog):
    def list_datasets(self) -> List[Dict[str, Any]]:
        dataset_map: Dict[str, Dict[str, Any]] = {}
        for root in self.results_roots:
            for csv_path in sorted(root.glob("*.csv")):
                if csv_path.name.startswith("filter"):
                    continue
                dataset_id, iv_strength = split_trait_dataset_filename(csv_path.name)
                entry = dataset_map.setdefault(
                    dataset_id,
                    {
                        "dataset_id": dataset_id,
                        "display_name": build_trait_dataset_display_name(csv_path.name),
                        "dataset_source": dataset_source_label(dataset_id),
                        "dataset_project_tag": dataset_project_tag(dataset_id),
                        "default_organ": default_organ_for_dataset(dataset_id) or "",
                        "iv_strength_options": [],
                        "dataset_files": {},
                    },
                )
                if iv_strength and iv_strength not in entry["iv_strength_options"]:
                    entry["iv_strength_options"].append(iv_strength)
                entry["dataset_files"][iv_strength] = csv_path.name
        datasets = list(dataset_map.values())
        for dataset in datasets:
            dataset["iv_strength_options"].sort(key=_trait_iv_sort_key)
        datasets.sort(key=_trait_dataset_sort_key)
        return datasets

    def available_methods(self, source_filename: str = DEFAULT_TRAIT_METHOD_SOURCE) -> List[str]:
        return discover_methods(self._dataset_file_path(source_filename))

    def resolve_dataset_filename(self, dataset_id: str, iv_strength: Optional[str]) -> str:
        normalized_dataset_id = (dataset_id or "").strip()
        normalized_iv = (iv_strength or "").strip()
        if normalized_dataset_id.endswith(".csv"):
            return normalized_dataset_id
        if normalized_dataset_id and normalized_iv:
            candidate = f"{normalized_dataset_id}_{normalized_iv}.csv"
            if self._dataset_file_path(candidate).exists():
                return candidate
        raise FileNotFoundError(f"Trait MR dataset not found for dataset_id={dataset_id!r} iv_strength={iv_strength!r}")

    def query_dataset(
        self,
        dataset_id: str,
        significance_mode: str,
        significance_threshold: Optional[float],
        methods: Iterable[str],
        iv_strength: Optional[str] = None,
    ) -> dict:
        dataset_filename = self.resolve_dataset_filename(dataset_id, iv_strength)
        payload = super().query_dataset(dataset_filename, significance_mode, significance_threshold, methods)
        dataset_nen_label = canonical_cancer_label(dataset_id) or canonical_cancer_label(dataset_filename)
        nen_display = nen_type_display_name(dataset_id) or nen_type_display_name(dataset_filename)
        normalized_rows = []
        for row in payload["rows"]:
            normalized = dict(row)
            normalized["feature"] = resolve_trait_feature(row.get("exposure"), row.get("outcome"), dataset_nen_label)
            normalized["nen_cancer_type"] = nen_display or dataset_nen_label
            normalized["nen_role"] = resolve_trait_nen_role(row.get("exposure"), row.get("outcome"), dataset_nen_label)
            normalized["direction"] = display_trait_direction(
                row.get("exposure"),
                row.get("outcome"),
                dataset_nen_label,
                nen_display,
            )
            normalized_rows.append(normalized)
        payload["rows"] = normalized_rows
        payload["dataset_family"] = dataset_id
        payload["dataset_id"] = dataset_filename
        payload["iv_strength"] = iv_strength or ""
        return payload


def _trait_dataset_sort_key(dataset: Dict[str, Any]) -> tuple[int, str]:
    dataset_id = str(dataset.get("dataset_id") or "")
    source = dataset.get("dataset_source") or dataset_source_label(dataset_id)
    source_rank = 0 if source == "FinnGen" else 1
    return (source_rank, dataset_id)


def _trait_iv_sort_key(value: str) -> tuple[int, float, str]:
    text = str(value)
    if text.startswith("1e-"):
        return (0, float(text.replace("1e", "1e")), text)
    try:
        return (0, float(f"1e{text}"), text)
    except ValueError:
        return (1, 0.0, text)


def _browse_project_label(dataset_id: str, display_name: str) -> str:
    label = (display_name or dataset_id or "").replace("GWAScatalog-", "").replace("finngen-", "FinnGen ")
    label = label.replace("_", " ").replace(".csv", "")
    return re.sub(r"\s+", " ", label).strip()


def _sort_browse_rows(rows: list[dict]) -> list[dict]:
    if len(rows) < 2:
        return rows
    ordered = pd.DataFrame(rows)
    ordered["_sort_fdr"] = pd.to_numeric(ordered["fdr"], errors="coerce") if "fdr" in ordered.columns else pd.NA
    ordered["_sort_pval"] = pd.to_numeric(ordered["pval"], errors="coerce") if "pval" in ordered.columns else pd.NA
    ordered = ordered.sort_values(
        by=["_sort_fdr", "_sort_pval"],
        ascending=[True, True],
        kind="mergesort",
        na_position="last",
    ).drop(columns=["_sort_fdr", "_sort_pval"])
    # Sorting rebuilds a DataFrame, which turns missing numbers back into NaN.
    return [
        {key: MRCatalog._sanitize_value(value) for key, value in row.items()}
        for row in ordered.to_dict(orient="records")
    ]


def _normalize_dataset_scope(dataset_scope) -> list[str]:
    if dataset_scope is None:
        return []
    if isinstance(dataset_scope, str):
        text = dataset_scope.strip()
        if not text or text.lower() == "all":
            return []
        return [part.strip() for part in text.split(",") if part.strip()]
    return [str(item).strip() for item in dataset_scope if str(item).strip()]
