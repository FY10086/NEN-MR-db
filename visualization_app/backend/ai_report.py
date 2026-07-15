"""
Temporary AI-readable Markdown report generation for NEN-MRdb query results.

These helpers render on-demand Markdown downloads from the current query payload.
They do not persist user queries or generated reports in the database.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping, Sequence

import pandas as pd

SCHEMA_VERSION = "0.1.0"
DATA_RELEASE = "NEN-MRdb v1.0"
REPORT_TTL_HOURS = 24
TRAIT_AI_FDR_CUTOFF = 0.05
TRAIT_AI_OR_DIRECTION_LIMIT = 5
TRAIT_AI_DISCUSSION_FOCUS_LIMIT = 10
VISUALIZATION_ROOT = Path(__file__).resolve().parents[2]
MR_ROOT = Path(os.environ.get("SCMR_MR_ROOT", str(VISUALIZATION_ROOT.parent)))
FINNGEN_MANIFEST_PATHS = (
    Path(MR_ROOT / "MR_analysis/data/finngen_R12_manifest.csv"),
    Path(MR_ROOT / "MR-raw/linklist/finngen_R12_manifest.csv"),
)
NEN_ENDPOINT_SCOPE_NOTE = (
    "All outcomes/endpoints in this NEN-MRdb report are NEN-related outcomes. Labels such as Lung cancer, "
    "Pan-cancer, pancreatic cancer, gastrointestinal cancer, prostate cancer, colorectal cancer, small intestine cancer, "
    "or stomach cancer reflect source naming from FinnGen or GWAS Catalog, but they are used here as NEN endpoints, "
    "NEN subtypes, or neuroendocrine cancer contexts. Pan-cancer means NEN pan-cancer in this database. "
    "There are no non-NEN tumor outcomes in this report."
)


class _DefaultFormatDict(dict):
    def __missing__(self, key: str) -> str:
        return "Not available"


def render_template(template_path: Path, values: Mapping[str, Any]) -> str:
    template = template_path.read_text(encoding="utf-8")
    safe_values = _DefaultFormatDict({key: _stringify(value) for key, value in values.items()})
    return template.format_map(safe_values)


def base_report_values(module: str, entity: str, query_payload: Mapping[str, Any], source_url: str) -> dict[str, Any]:
    payload_hash = hashlib.sha256(json.dumps(query_payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()
    generated = datetime.now(timezone.utc)
    expires = generated + timedelta(hours=REPORT_TTL_HOURS)
    slug_entity = _slug(entity or "current-query")
    return {
        "schema_version": SCHEMA_VERSION,
        "job_id": "on_demand_export",
        "query_id": f"{module}:{slug_entity}:{payload_hash[:12]}",
        "query_payload_hash": payload_hash,
        "generated_at": generated.isoformat(timespec="seconds"),
        "expires_at": expires.isoformat(timespec="seconds"),
        "data_release": DATA_RELEASE,
        "source_url": source_url,
        "sorting_rule": "fdr and pval ascending within the current filter",
    }


def build_eqtl_single_cell_values(
    *,
    request: Mapping[str, Any],
    query: Mapping[str, Any],
    gene: str,
    gene_rows: Sequence[Mapping[str, Any]],
    expression_summary: Mapping[str, Any],
    source_url: str,
) -> dict[str, Any]:
    rows = list(gene_rows)
    top = _top_row(rows)
    gene_symbol = gene or _get(top, "gene", default="Current gene")
    nen_endpoint = _first_nonempty(_get(top, "nen_cancer_type"), _get(top, "outcome"), query.get("dataset_id"), request.get("dataset_id"))
    direction = _gene_direction(top, gene_symbol, nen_endpoint)
    robustness = _robustness(top, rows)
    risk = _risk_relevance(top, rows)
    table_tsv = rows_to_tsv(rows)
    values = base_report_values("eqtl_single_cell", gene_symbol, {**request, "gene": gene_symbol}, source_url)
    values.update(
        {
            "gene_symbol": gene_symbol,
            "nen_endpoint": nen_endpoint,
            "nen_endpoint_scope_note": NEN_ENDPOINT_SCOPE_NOTE,
            "eqtl_exposure_filter": _first_nonempty(_get(top, "exposure"), "All eQTL exposures in the selected dataset"),
            "dataset_id": request.get("dataset_id", ""),
            "mr_method_filter": _method_filter(request),
            "method_filter": _method_filter(request),
            "p_value_threshold": _threshold_label(request, "pval"),
            "fdr_threshold": _threshold_label(request, "fdr"),
            "instrument_threshold": "Dataset-defined instruments",
            "organ_filter": _multi_filter_label(request.get("organ")),
            "celltype_filter": _multi_filter_label(request.get("celltype")),
            "main_result_report": _gene_main_report(gene_symbol, nen_endpoint, top, risk),
            "mr_evidence_strength": risk["text"],
            "top_eqtl_exposure": _get(top, "exposure"),
            "top_eqtl_outcome": _get(top, "outcome", default=nen_endpoint),
            "top_mr_method": _get(top, "method"),
            "top_nsnp": _get(top, "nsnp"),
            "top_beta": _num(top, "beta"),
            "top_or": _num(top, "or", "odds_ratio"),
            "top_p_value": _num(top, "pval", "p_value"),
            "top_fdr": _num(top, "fdr"),
            "gene_nen_risk_answer": _gene_risk_answer(gene_symbol, nen_endpoint, risk),
            "mr_direction_answer": direction["answer"],
            "effect_metric": "odds_ratio" if _as_float(_get(top, "or", "odds_ratio", default="")) is not None else "beta",
            "direction_label": direction["label"],
            "mr_direction_interpretation": direction["text"],
            "sensitivity_robustness_answer": robustness["answer"],
            "robustness_level": robustness["level"],
            "heterogeneity_p": _num(top, "heterogeneity_pval", "heterogeneity_p"),
            "pleiotropy_p": _num(top, "pleiotropy_pval", "pleiotropy_p"),
            "mr_presso_global_p": _num(top, "mrpresso_pval", "mr_presso_global_p"),
            "leave_one_out_available": _leave_one_out_available(top),
            "robustness_explanation": robustness["explanation"],
            "expression_localization_answer": _expression_answer(gene_symbol, expression_summary),
            "risk_relevance": risk["label"],
            "integrated_summary": _integrated_gene_summary(gene_symbol, nen_endpoint, direction, robustness, expression_summary),
            "result_interpretation_text": _integrated_gene_summary(gene_symbol, nen_endpoint, direction, robustness, expression_summary),
            "biological_meaning_text": _biological_caution_gene(gene_symbol, nen_endpoint, expression_summary),
            "eqtl_mr_result_table_tsv": table_tsv,
            "forest_underlying_table_tsv": table_tsv,
            "additional_figure_underlying_table_tsv": "No image paths are exported; use the numeric MR table and expression summaries above.",
            "local_limitation_1": "This temporary report is generated from the current query parameters and is not persisted as a database record.",
            "local_limitation_2": "MR evidence should be interpreted as genetic association evidence, not direct functional proof.",
            "local_limitation_3": "Single-cell expression localization provides tissue and cell context, not causal evidence by itself.",
        }
    )
    values.update(_expression_values(expression_summary, prefix=""))
    return values


def build_gene_browse_values(
    *,
    request: Mapping[str, Any],
    query: Mapping[str, Any],
    expression_summary: Mapping[str, Any],
    source_url: str,
) -> dict[str, Any]:
    rows = list(query.get("rows") or [])
    top = _top_row(rows)
    gene_symbol = _first_nonempty(request.get("gene"), query.get("gene"), _get(top, "gene"), "Current gene")
    endpoint = _first_nonempty(_get(top, "nen_cancer_type"), _get(top, "outcome"), _get(top, "dataset_display_name"), "current endpoint")
    direction = _gene_direction(top, gene_symbol, endpoint)
    robustness = _robustness(top, rows)
    risk = _risk_relevance(top, rows)
    table_tsv = rows_to_tsv(rows)
    values = base_report_values("gene_browse", gene_symbol, request, source_url)
    values.update(
        {
            "gene_symbol": gene_symbol,
            "nen_endpoint_scope_note": NEN_ENDPOINT_SCOPE_NOTE,
            "dataset_filter": _first_nonempty(request.get("dataset_id"), "all"),
            "trait_or_endpoint_filter": "Current Gene browse result scope",
            "mr_method_filter": _method_filter(request),
            "method_filter": _method_filter(request),
            "p_value_threshold": _threshold_label(request, "pval"),
            "fdr_threshold": _threshold_label(request, "fdr"),
            "organ_filter": _multi_filter_label(request.get("organ")),
            "celltype_filter": _multi_filter_label(request.get("celltype")),
            "record_count": len(rows),
            "main_result_report": _browse_main_report(gene_symbol, top, len(rows), risk),
            "top_trait_or_endpoint": endpoint,
            "top_exposure": _get(top, "exposure"),
            "top_outcome": _get(top, "outcome", default=endpoint),
            "top_mr_method": _get(top, "method"),
            "top_nsnp": _get(top, "nsnp"),
            "top_beta": _num(top, "beta"),
            "top_or": _num(top, "or", "odds_ratio"),
            "top_p_value": _num(top, "pval", "p_value"),
            "top_fdr": _num(top, "fdr"),
            "gene_nen_risk_answer": _gene_risk_answer(gene_symbol, endpoint, risk),
            "mr_direction_answer": direction["answer"],
            "direction_label": direction["label"],
            "mr_direction_interpretation": direction["text"],
            "sensitivity_robustness_answer": robustness["answer"],
            "robustness_level": robustness["level"],
            "heterogeneity_p": _num(top, "heterogeneity_pval", "heterogeneity_p"),
            "pleiotropy_p": _num(top, "pleiotropy_pval", "pleiotropy_p"),
            "mr_presso_global_p": _num(top, "mrpresso_pval", "mr_presso_global_p"),
            "leave_one_out_available": _leave_one_out_available(top),
            "robustness_explanation": robustness["explanation"],
            "expression_localization_answer": _expression_answer(gene_symbol, expression_summary),
            "risk_relevance": risk["label"],
            "integrated_summary": _integrated_gene_summary(gene_symbol, endpoint, direction, robustness, expression_summary),
            "result_interpretation_text": _integrated_gene_summary(gene_symbol, endpoint, direction, robustness, expression_summary),
            "biological_meaning_text": _biological_caution_gene(gene_symbol, endpoint, expression_summary),
            "gene_browse_result_table_tsv": table_tsv,
            "additional_figure_underlying_table_tsv": "No image paths are exported; use the numeric MR table and expression summaries above.",
            "local_limitation_1": "This temporary report reflects only the current Gene browse query scope.",
            "local_limitation_2": "Multiple endpoints or datasets may have different directions and should not be merged into one causal claim.",
            "local_limitation_3": "Expression localization is contextual evidence and requires external validation.",
        }
    )
    values.update(_expression_values(expression_summary, prefix="browse_"))
    values.update(_expression_values(expression_summary, prefix=""))
    return values


def build_trait_mr_values(
    *,
    request: Mapping[str, Any],
    query: Mapping[str, Any],
    source_url: str,
) -> dict[str, Any]:
    rows = list(query.get("rows") or [])
    dataset_hint = _first_nonempty(query.get("dataset_id"), request.get("dataset_id"), query.get("dataset_family"))
    discussion_focus_rows = _trait_discussion_focus_rows(rows, dataset_hint=dataset_hint)
    top = _top_row(rows)
    trait_name = _first_nonempty(_trait_feature_readable_label(top) if top else "", _get(top, "feature"), _get(top, "exposure"), "Current trait")
    trait_scope_name = _first_nonempty(query.get("dataset_family"), request.get("dataset_id"), _get(top, "nen_cancer_type"), "Current clinical feature set")
    nen_endpoint = _first_nonempty(_get(top, "nen_cancer_type"), request.get("dataset_id"), query.get("dataset_family"), "NEN endpoint")
    direction = _trait_direction(top, trait_name, nen_endpoint)
    robustness = _robustness(top, rows)
    top_direction = _trait_direction_label(top)
    reverse_direction = "nen_to_trait" if top_direction == "trait_to_nen" else "trait_to_nen"
    reverse_rows = [row for row in rows if _trait_direction_label(row) == reverse_direction]
    reverse_top = _top_row(reverse_rows)
    table_tsv = rows_to_tsv(discussion_focus_rows)
    trait_to_nen = [row for row in discussion_focus_rows if _trait_direction_label(row) == "trait_to_nen"]
    nen_to_trait = [row for row in discussion_focus_rows if _trait_direction_label(row) == "nen_to_trait"]
    reverse_available = "true" if reverse_rows else "not_tested"
    reverse_text = _reverse_interpretation(reverse_direction, reverse_top, trait_name, nen_endpoint)
    focus_note = _trait_discussion_focus_note(discussion_focus_rows, rows)
    values = base_report_values("bidirectional_mr", trait_name, request, source_url)
    values.update(
        {
            "trait_name": trait_name,
            "trait_scope_name": trait_scope_name,
            "nen_endpoint": nen_endpoint,
            "nen_endpoint_scope_note": NEN_ENDPOINT_SCOPE_NOTE,
            "direction_filter": "Both available directions in the current result set",
            "dataset_id": query.get("dataset_id") or request.get("dataset_id", ""),
            "method_filter": _method_filter(request),
            "p_value_threshold": _threshold_label(request, "pval"),
            "fdr_threshold": _threshold_label(request, "fdr"),
            "instrument_threshold": request.get("iv_strength", "Dataset-defined instruments"),
            "minimum_nsnp": "No additional minimum beyond source result files",
            "record_count": len(rows),
            "representative_result_count": len(discussion_focus_rows),
            "representative_selection_note": focus_note,
            "discussion_focus_count": len(discussion_focus_rows),
            "discussion_focus_selection_note": focus_note,
            "main_result_report": _trait_main_report(trait_scope_name, nen_endpoint, top, len(rows)),
            "strongest_direction": top_direction,
            "strongest_method": _get(top, "method"),
            "strongest_nsnp": _get(top, "nsnp"),
            "strongest_beta": _num(top, "beta"),
            "strongest_or": _num(top, "or", "odds_ratio"),
            "strongest_p_value": _num(top, "pval", "p_value"),
            "strongest_fdr": _num(top, "fdr"),
            "strongest_exposure": _get(top, "exposure"),
            "strongest_outcome": _get(top, "outcome"),
            "trait_risk_direction_answer": direction["answer"],
            "direction_label": direction["label"],
            "direction_interpretation_text": direction["text"],
            "directionality_answer": f"The strongest evidence direction is {top_direction}. Interpret trait -> NEN and NEN -> trait separately; do not merge them into one causal claim.",
            "reverse_direction_answer": reverse_text,
            "reverse_direction_available": reverse_available,
            "reverse_direction": reverse_direction,
            "reverse_record_count": len(reverse_rows),
            "top_reverse_method": _get(reverse_top, "method"),
            "top_reverse_nsnp": _get(reverse_top, "nsnp"),
            "top_reverse_beta": _num(reverse_top, "beta"),
            "top_reverse_or": _num(reverse_top, "or", "odds_ratio"),
            "top_reverse_p_value": _num(reverse_top, "pval", "p_value"),
            "top_reverse_fdr": _num(reverse_top, "fdr"),
            "reverse_direction_interpretation": reverse_text,
            "sensitivity_robustness_answer": robustness["answer"],
            "robustness_level": robustness["level"],
            "heterogeneity_p": _num(top, "heterogeneity_pval", "heterogeneity_p"),
            "pleiotropy_p": _num(top, "pleiotropy_pval", "pleiotropy_p"),
            "mr_presso_global_p": _num(top, "mrpresso_pval", "mr_presso_global_p"),
            "leave_one_out_available": _leave_one_out_available(top),
            "method_concordance": _method_concordance(rows),
            "robustness_explanation": robustness["explanation"],
            "trait_limitation_1": "This report is generated from the current Bidirectional MR query and exports only the selected top risk/protective features, not the full result table.",
            "trait_limitation_2": "Trait -> NEN and NEN -> trait records must be interpreted separately.",
            "trait_limitation_3": "Limited instruments or incomplete sensitivity analyses reduce conclusion strength.",
            "trait_mr_result_table_tsv": table_tsv,
            "trait_to_nen_result_table_tsv": rows_to_tsv(trait_to_nen),
            "nen_to_trait_result_table_tsv": rows_to_tsv(nen_to_trait),
            "trait_mr_discussion_focus_table_tsv": rows_to_tsv(discussion_focus_rows),
            "forest_underlying_table_tsv": "Forest plot values are not exported in full in this compact Markdown report; use the selected top risk/protective records listed in Section 4 and return to the database for other features.",
            "scatter_underlying_snp_table_tsv": "SNP-level scatter data are not included in this temporary module export.",
            "sensitivity_underlying_table_tsv": _sensitivity_table(discussion_focus_rows),
            "result_interpretation_text": _trait_integrated_summary(trait_name, nen_endpoint, direction, reverse_text, robustness),
            "local_conclusion": _trait_integrated_summary(trait_name, nen_endpoint, direction, reverse_text, robustness),
            "biological_meaning_text": f"The local result suggests an exploratory genetic association direction between {trait_name} and {nen_endpoint}; interpret this cautiously with external epidemiology, genetics, and mechanistic evidence.",
        }
    )
    return values


def rows_to_tsv(rows: Sequence[Mapping[str, Any]], *, max_rows: int | None = None) -> str:
    rows = list(rows or [])
    if not rows:
        return "No records matched the current filter."
    frame = pd.DataFrame(rows[:max_rows] if max_rows else rows)
    return frame.to_csv(sep="\t", index=False).strip()


def _trait_discussion_focus_rows(rows: Sequence[Mapping[str, Any]], *, dataset_hint: str = "") -> list[Mapping[str, Any]]:
    indexed_rows = list(enumerate(rows or []))
    finite_or = [
        (index, row)
        for index, row in indexed_rows
        if _as_float(_get(row, "or", "odds_ratio", default="")) is not None
    ]
    if not finite_or:
        return []

    protective = [
        item for item in finite_or
        if (_as_float(_get(item[1], "or", "odds_ratio", default="")) or math.inf) < 1
    ]
    risk = [
        item for item in finite_or
        if (_as_float(_get(item[1], "or", "odds_ratio", default="")) or -math.inf) > 1
    ]
    low_or = sorted(protective, key=lambda item: (_sort_or(item[1]), _sort_fdr(item[1]), _sort_pval(item[1])))[:TRAIT_AI_OR_DIRECTION_LIMIT]
    high_or = sorted(risk, key=lambda item: (-_sort_or(item[1]), _sort_fdr(item[1]), _sort_pval(item[1])))[:TRAIT_AI_OR_DIRECTION_LIMIT]

    selected: list[Mapping[str, Any]] = []
    seen: set[int] = set()
    for group, candidates in (("protective_or_lt_1_lowest", low_or), ("risk_or_gt_1_highest", high_or)):
        for rank, (index, row) in enumerate(candidates, start=1):
            if index in seen:
                continue
            enriched = dict(row)
            enriched["discussion_focus_group"] = group
            enriched["discussion_focus_rank"] = rank
            enriched["clinical_feature_readable_label"] = _trait_feature_readable_label(row)
            enriched["clinical_feature_raw_label"] = _trait_feature_raw_label(row)
            enriched["clinical_feature_source"] = _trait_feature_source(row, dataset_hint=dataset_hint)
            enriched["clinical_feature_interpretation_note"] = _trait_feature_interpretation_note(row, dataset_hint=dataset_hint)
            selected.append(enriched)
            seen.add(index)
    return selected


def _trait_feature_raw_label(row: Mapping[str, Any]) -> str:
    direction = _trait_direction_label(row)
    if direction == "nen_to_trait":
        return _first_nonempty(_get(row, "outcome", default=""), _get(row, "feature", default=""))
    return _first_nonempty(_get(row, "exposure", default=""), _get(row, "feature", default=""))


def _trait_feature_readable_label(row: Mapping[str, Any]) -> str:
    raw_label = _trait_feature_raw_label(row)
    finngen = _finngen_phenotype(_finngen_phenocode(raw_label))
    if finngen:
        return finngen.get("phenotype") or raw_label
    ukb = _readable_ukb_label(raw_label)
    if ukb:
        return ukb
    if raw_label.isupper() and "_" in raw_label:
        return raw_label.replace("_", " ").title()
    return raw_label


def _trait_feature_source(row: Mapping[str, Any], *, dataset_hint: str = "") -> str:
    raw_label = _trait_feature_raw_label(row)
    raw_upper = raw_label.upper()
    hint_upper = str(dataset_hint or "").upper()
    if _looks_like_ukb_label(raw_upper):
        return "UK Biobank / UKB Neale clinical phenotype"
    if _looks_like_finngen_label(raw_upper):
        return "FinnGen phenotype label"
    if hint_upper.startswith("C3_") or "FINNGEN_UKB" in hint_upper:
        return "UK Biobank / UKB Neale clinical phenotype unless the raw label carries a FinnGen code"
    if hint_upper.startswith("GCST"):
        return "GWAS Catalog or source GWAS trait label; verify the raw label before expanding abbreviations"
    return "Source not explicit in exported row; verify the raw label in NEN-MRdb/source GWAS before translating"


def _trait_feature_interpretation_note(row: Mapping[str, Any], *, dataset_hint: str = "") -> str:
    raw_label = _trait_feature_raw_label(row)
    readable_label = _trait_feature_readable_label(row)
    source = _trait_feature_source(row, dataset_hint=dataset_hint)
    if source.startswith("FinnGen"):
        phenocode = _finngen_phenocode(raw_label)
        finngen = _finngen_phenotype(phenocode)
        if finngen:
            category = finngen.get("category") or "FinnGen endpoint"
            return (
                f"Use the readable phenotype '{readable_label}' in the final report. The raw FinnGen code is "
                f"'{phenocode}' and its FinnGen category is '{category}'. Keep the raw code only for traceability."
            )
        return (
            f"The raw label '{raw_label}' appears to be a FinnGen phenotype/code label. Expand it to a readable "
            "English phenotype definition using FinnGen/PheWeb before writing the final report; do not leave the raw code as the main feature name."
        )
    if source.startswith("UK Biobank"):
        return (
            f"Use the readable phenotype '{readable_label}' in the final report. The raw UKB/Neale label "
            f"'{raw_label}' is included for traceability and ICD/field verification."
        )
    return f"Use the readable label '{readable_label}' in the final report and keep raw label '{raw_label}' only for source verification."


def _readable_ukb_label(raw_label: str) -> str:
    match = re.match(r"^Diagnoses - ([^:]+):\s*([A-Z][A-Z0-9.]*)\s+(.+)$", raw_label)
    if match:
        field, code, description = match.groups()
        return f"{description} ({field}, ICD10 {code}, UK Biobank)"
    return ""


def _finngen_phenocode(raw_label: str) -> str:
    raw = str(raw_label or "").strip()
    if not raw:
        return ""
    manifest = _finngen_manifest()
    upper = raw.upper()
    if upper in manifest:
        return upper
    parts = re.split(r"[^A-Za-z0-9_]+", upper)
    for part in parts:
        if part in manifest:
            return part
    return upper if _looks_like_finngen_label(upper) else ""


def _finngen_phenotype(phenocode: str) -> Mapping[str, str]:
    if not phenocode:
        return {}
    return _finngen_manifest().get(phenocode.upper(), {})


@lru_cache(maxsize=1)
def _finngen_manifest() -> dict[str, dict[str, str]]:
    for path in FINNGEN_MANIFEST_PATHS:
        if not path.exists():
            continue
        try:
            frame = pd.read_csv(path, dtype=str).fillna("")
        except (OSError, ValueError):
            continue
        required = {"phenocode", "phenotype"}
        if not required.issubset(frame.columns):
            continue
        manifest: dict[str, dict[str, str]] = {}
        for row in frame.to_dict(orient="records"):
            code = str(row.get("phenocode") or "").upper()
            if not code:
                continue
            manifest[code] = {
                "phenotype": str(row.get("phenotype") or ""),
                "category": str(row.get("category") or ""),
            }
        if manifest:
            return manifest
    return {}


def _looks_like_ukb_label(raw_upper: str) -> bool:
    ukb_markers = (
        "DIAGNOSES - ",
        "NON-CANCER ILLNESS CODE",
        "OPERATION CODE",
        "TREATMENT/MEDICATION CODE",
        "SELF-REPORTED",
        "UK BIOBANK",
        "UKB",
        "FIELD ",
    )
    return any(marker in raw_upper for marker in ukb_markers)


def _looks_like_finngen_label(raw_upper: str) -> bool:
    if raw_upper.startswith("FINNGEN_"):
        return True
    if re.match(r"^[A-Z0-9]*\d[A-Z0-9]*_", raw_upper):
        return True
    compact_suffixes = ("DISNAS", "EXALLC", "BENIGN", "PANNICULITIS", "THYMUSDIS")
    return " " not in raw_upper and any(token in raw_upper for token in compact_suffixes)


def _trait_discussion_focus_note(selected_rows: Sequence[Mapping[str, Any]], rows: Sequence[Mapping[str, Any]]) -> str:
    if not rows:
        return "No Bidirectional MR records matched the current query."
    if not selected_rows:
        return "No records with finite OR < 1 or OR > 1 were available, so no risk/protective features are exported in this compact Markdown report."
    return (
        f"This compact Markdown exports {len(selected_rows)} selected clinical features from {len(rows)} current-query records: "
        f"up to {TRAIT_AI_OR_DIRECTION_LIMIT} risk-direction features with OR > 1 and the largest OR values, plus "
        f"up to {TRAIT_AI_OR_DIRECTION_LIMIT} protective-direction features with OR < 1 and the smallest OR values. "
        "It does not export the full Bidirectional MR table. If users care about other clinical features, they should return to the NEN-MRdb database and search/filter those features there."
    )


def _sort_fdr(row: Mapping[str, Any]) -> float:
    value = _as_float(_get(row, "fdr", default=""))
    return value if value is not None else math.inf


def _sort_pval(row: Mapping[str, Any]) -> float:
    value = _as_float(_get(row, "pval", "p_value", default=""))
    return value if value is not None else math.inf


def _sort_or(row: Mapping[str, Any]) -> float:
    value = _as_float(_get(row, "or", "odds_ratio", default=""))
    return value if value is not None else math.inf


def _or_extremeness(row: Mapping[str, Any]) -> float:
    odds = _as_float(_get(row, "or", "odds_ratio", default=""))
    if odds is None or odds <= 0:
        return 0
    return abs(math.log(odds))


def _expression_values(summary: Mapping[str, Any], prefix: str) -> dict[str, Any]:
    top_organ = summary.get("top_organ") or {}
    top_celltype = summary.get("top_celltype") or {}
    table_prefix = prefix or ""
    return {
        "top_organ": _get(top_organ, "organ", "name"),
        "top_organ_scaled_avg_expr": _num(top_organ, "scaled_avg_expr"),
        "top_organ_avg_expr": _num(top_organ, "avg_expr"),
        "top_organ_pct_expr": _num(top_organ, "pct_expr"),
        "top_organ_n_cells": _get(top_organ, "n_cells"),
        "top_organ_n_samples": _get(top_organ, "n_samples"),
        "top_celltype": _get(top_celltype, "celltype", "name"),
        "top_celltype_organ": _get(top_celltype, "organ"),
        "top_celltype_scaled_avg_expr": _num(top_celltype, "scaled_avg_expr"),
        "top_celltype_avg_expr": _num(top_celltype, "avg_expr"),
        "top_celltype_pct_expr": _num(top_celltype, "pct_expr"),
        "top_celltype_n_cells": _get(top_celltype, "n_cells"),
        "top_celltype_n_samples": _get(top_celltype, "n_samples"),
        f"{table_prefix}expression_by_organ_tsv": summary.get("organ_tsv") or "Expression summary is not available for this gene.",
        f"{table_prefix}expression_by_celltype_tsv": summary.get("celltype_tsv") or "Expression summary is not available for this gene.",
    }


def _top_row(rows: Sequence[Mapping[str, Any]]) -> Mapping[str, Any]:
    return rows[0] if rows else {}


def _get(row: Mapping[str, Any], *keys: str, default: str = "Not available") -> str:
    for key in keys:
        value = row.get(key)
        if value not in (None, "") and not _is_nan(value):
            return _stringify(value)
    return default


def _num(row: Mapping[str, Any], *keys: str) -> str:
    value = _get(row, *keys, default="")
    number = _as_float(value)
    if number is None:
        return value or "Not available"
    if number == 0:
        return "0"
    if abs(number) < 0.001 or abs(number) >= 10000:
        return f"{number:.3e}"
    return f"{number:.4g}"


def _as_float(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return number


def _is_nan(value: Any) -> bool:
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def _stringify(value: Any) -> str:
    if value is None or _is_nan(value):
        return "Not available"
    if isinstance(value, (list, tuple, set)):
        return ", ".join(_stringify(item) for item in value) or "Not available"
    text = str(value)
    return text.replace("|", "\\|")


def _first_nonempty(*values: Any) -> str:
    for value in values:
        text = _stringify(value)
        if text and text != "Not available":
            return text
    return "Not available"


def _slug(value: str) -> str:
    cleaned = "".join(ch.lower() if ch.isalnum() else "-" for ch in str(value))
    return "-".join(part for part in cleaned.split("-") if part)[:80] or "query"


def _method_filter(request: Mapping[str, Any]) -> str:
    methods = request.get("methods")
    if isinstance(methods, str):
        return methods
    if isinstance(methods, Sequence):
        return ", ".join(str(item) for item in methods) or "ALL"
    return "ALL"


def _threshold_label(request: Mapping[str, Any], field: str) -> str:
    mode = str(request.get("significance_mode") or "none")
    threshold = request.get("significance_threshold")
    if mode == field and threshold not in (None, ""):
        return str(threshold)
    if mode == "none":
        return "Not applied"
    return f"Not applied to {field}; current mode is {mode}"


def _multi_filter_label(values: Any) -> str:
    if values in (None, "", [], ["ALL"]):
        return "Any"
    if isinstance(values, str):
        return values or "Any"
    return ", ".join(str(value) for value in values if str(value).strip()) or "Any"


def _risk_relevance(top: Mapping[str, Any], rows: Sequence[Mapping[str, Any]]) -> dict[str, str]:
    if not rows:
        return {"label": "not_supported", "text": "no current MR evidence"}
    pval = _as_float(_get(top, "pval", "p_value", default=""))
    fdr = _as_float(_get(top, "fdr", default=""))
    if (fdr is not None and fdr <= 0.05) or (pval is not None and pval <= 0.05):
        return {"label": "supported", "text": "statistically supported"}
    return {"label": "weakly_supported", "text": "exploratory or weak"}


def _gene_direction(top: Mapping[str, Any], gene: str, endpoint: str) -> dict[str, str]:
    odds = _as_float(_get(top, "or", "odds_ratio", default=""))
    beta = _as_float(_get(top, "beta", default=""))
    metric = odds if odds is not None else beta
    if metric is None:
        label = "risk_decreasing"
        text = f"The current record lacks a usable OR/beta value, so the direction cannot be quantified; review the full table for the {gene} and {endpoint} effect columns."
    elif odds is not None:
        if odds >= 1:
            label = "risk_increasing"
            text = f"Genetically proxied higher {gene} expression or eQTL proxy is associated with increased {endpoint} risk."
        else:
            label = "risk_decreasing"
            text = f"Genetically proxied higher {gene} expression or eQTL proxy is associated with decreased {endpoint} risk."
    else:
        if beta >= 0:
            label = "risk_increasing"
            text = f"The beta for the {gene}-related exposure is positive, consistent with increased {endpoint} risk."
        else:
            label = "risk_decreasing"
            text = f"The beta for the {gene}-related exposure is negative, consistent with decreased {endpoint} risk."
    return {"label": label, "text": text, "answer": text}


def _trait_direction(top: Mapping[str, Any], trait: str, endpoint: str) -> dict[str, str]:
    direction = _trait_direction_label(top)
    odds = _as_float(_get(top, "or", "odds_ratio", default=""))
    beta = _as_float(_get(top, "beta", default=""))
    metric = odds if odds is not None else beta
    if direction == "nen_to_trait":
        if metric is not None and metric < 1:
            label = "nen_decreases_trait"
            text = f"The strongest record is NEN -> trait; genetically proxied higher {endpoint} liability is associated with lower {trait} level or risk."
        else:
            label = "nen_increases_trait"
            text = f"The strongest record is NEN -> trait; genetically proxied higher {endpoint} liability is associated with higher {trait} level or risk."
    else:
        if metric is not None and metric < 1:
            label = "risk_decreasing"
            text = f"The strongest record is trait -> NEN; genetically proxied higher {trait} is associated with decreased {endpoint} risk."
        else:
            label = "risk_increasing"
            text = f"The strongest record is trait -> NEN; genetically proxied higher {trait} is associated with increased {endpoint} risk."
    return {"label": label, "text": text, "answer": text}


def _trait_direction_label(row: Mapping[str, Any]) -> str:
    nen_role = str(row.get("nen_role") or "").strip().lower()
    if nen_role == "exposure":
        return "nen_to_trait"
    if nen_role == "outcome":
        return "trait_to_nen"
    direction = str(row.get("direction") or "").strip().lower()
    if direction in {"trait_to_nen", "nen_to_trait"}:
        return direction
    return "trait_to_nen"


def _robustness(top: Mapping[str, Any], rows: Sequence[Mapping[str, Any]]) -> dict[str, str]:
    nsnp = _as_float(_get(top, "nsnp", default=""))
    heterogeneity = _as_float(_get(top, "heterogeneity_pval", "heterogeneity_p", default=""))
    pleiotropy = _as_float(_get(top, "pleiotropy_pval", "pleiotropy_p", default=""))
    presso = _as_float(_get(top, "mrpresso_pval", "mr_presso_global_p", default=""))
    warnings = []
    if nsnp is None or nsnp < 3:
        warnings.append("few instruments or nsnp=1/2")
    if heterogeneity is not None and heterogeneity < 0.05:
        warnings.append("heterogeneity warning")
    if pleiotropy is not None and pleiotropy < 0.05:
        warnings.append("pleiotropy warning")
    if presso is not None and presso < 0.05:
        warnings.append("MR-PRESSO global warning")
    if warnings:
        level = "limited"
    elif nsnp is not None and nsnp >= 4 and len(rows) >= 2:
        level = "strong"
    else:
        level = "moderate" if rows else "limited"
    explanation = f"Robustness level is {level}; " + (", ".join(warnings) if warnings else "no major sensitivity warning was detected in the top record.")
    answer = f"The current sensitivity-analysis robustness level is {level}. {explanation}"
    return {"level": level, "explanation": explanation, "answer": answer}


def _leave_one_out_available(top: Mapping[str, Any]) -> str:
    nsnp = _as_float(_get(top, "nsnp", default=""))
    return "true" if nsnp is not None and nsnp >= 3 else "false"


def _method_concordance(rows: Sequence[Mapping[str, Any]]) -> str:
    if len(rows) < 2:
        return "Not evaluable from a single top-level record"
    signs = []
    for row in rows:
        beta = _as_float(_get(row, "beta", default=""))
        if beta is not None and beta != 0:
            signs.append(1 if beta > 0 else -1)
    if not signs:
        return "Not evaluable"
    return "concordant" if len(set(signs)) == 1 else "mixed"


def _gene_main_report(gene: str, endpoint: str, top: Mapping[str, Any], risk: Mapping[str, str]) -> str:
    if not top:
        return f"The current query returned no MR records linking {gene} with {endpoint}."
    return f"In the current result, {gene} shows {risk['text']} NEN-risk evidence; the strongest record uses {_get(top, 'method')}, OR={_num(top, 'or', 'odds_ratio')}, P={_num(top, 'pval', 'p_value')}, FDR={_num(top, 'fdr')}."


def _browse_main_report(gene: str, top: Mapping[str, Any], count: int, risk: Mapping[str, str]) -> str:
    if not top:
        return f"The current Gene browse query returned no MR records for {gene}."
    return f"The current Gene browse query returned {count} records for {gene}; the strongest record involves {_first_nonempty(_get(top, 'nen_cancer_type'), _get(top, 'outcome'))}, with {risk['text']} evidence strength."


def _gene_risk_answer(gene: str, endpoint: str, risk: Mapping[str, str]) -> str:
    if risk["label"] == "supported":
        return f"Yes. The current database result supports a statistical association signal between {gene} and {endpoint} NEN risk, but external evidence and experimental validation are still required."
    if risk["label"] == "weakly_supported":
        return f"The current result provides an exploratory signal for {gene} and {endpoint}, but it does not meet a strong statistical-evidence threshold."
    return f"The current query does not provide MR support for a risk association between {gene} and {endpoint}."


def _expression_answer(gene: str, summary: Mapping[str, Any]) -> str:
    top_organ = summary.get("top_organ") or {}
    top_celltype = summary.get("top_celltype") or {}
    organ = _get(top_organ, "organ", "name")
    celltype = _get(top_celltype, "celltype", "name")
    return f"In the current standardized average-expression matrix, {gene} has the highest expression in the organ {organ} and the highest expression in the cell type {celltype}. This localization describes tissue/cell context only and is not causal evidence."


def _integrated_gene_summary(gene: str, endpoint: str, direction: Mapping[str, str], robustness: Mapping[str, str], summary: Mapping[str, Any]) -> str:
    return f"The local MR direction for {gene} is {direction['label']} ({direction['text']}), with sensitivity robustness {robustness['level']}. {_expression_answer(gene, summary)}"


def _biological_caution_gene(gene: str, endpoint: str, summary: Mapping[str, Any]) -> str:
    return f"The local result suggests that {gene} may be related to {endpoint} and provides organ/cell-type expression context. Expression localization alone cannot be interpreted as a causal mechanism; external NEN literature, related-cancer evidence, colocalization, and functional experiments are needed for validation."


def _trait_main_report(trait_scope: str, endpoint: str, top: Mapping[str, Any], count: int) -> str:
    if not top:
        return f"The current query returned no bidirectional MR records for {trait_scope} and {endpoint}."
    return (
        f"The current Bidirectional MR query returned {count} clinical feature association records for {trait_scope} and {endpoint}; "
        f"the strongest record under the current sorting is feature {_get(top, 'feature')}, direction {_get(top, 'direction')}, method {_get(top, 'method')}, "
        f"nsnp={_get(top, 'nsnp')}, OR={_num(top, 'or', 'odds_ratio')}, P={_num(top, 'pval', 'p_value')}, FDR={_num(top, 'fdr')}."
    )


def _reverse_interpretation(direction: str, top: Mapping[str, Any], trait: str, endpoint: str) -> str:
    if not top:
        return f"No available {direction} record was found in the current result. If this direction is missing because instruments are insufficient, write that the reverse direction is not evaluable, not that no reverse effect exists."
    odds = _as_float(_get(top, "or", "odds_ratio", default=""))
    relation = "higher" if odds is None or odds >= 1 else "lower"
    return f"A {direction} record is available. The top reverse-direction record uses {_get(top, 'method')}, OR={_num(top, 'or', 'odds_ratio')}, suggesting {relation} level or risk in that direction; interpret it separately from the main direction."


def _trait_integrated_summary(trait: str, endpoint: str, direction: Mapping[str, str], reverse: str, robustness: Mapping[str, str]) -> str:
    return f"{direction['text']} Reverse-direction evidence: {reverse} Sensitivity robustness is {robustness['level']}, so the conclusion should be stated cautiously according to that strength."


def _sensitivity_table(rows: Sequence[Mapping[str, Any]]) -> str:
    if not rows:
        return "No sensitivity records matched the current filter."
    keep = [
        "feature", "direction", "method", "nsnp", "beta", "or", "pval", "fdr",
        "heterogeneity_pval", "pleiotropy_pval", "mrpresso_pval",
    ]
    reduced = [{key: row.get(key) for key in keep if key in row} for row in rows]
    return rows_to_tsv(reduced)
