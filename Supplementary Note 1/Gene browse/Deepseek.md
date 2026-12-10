# NENIA Gene Browse Biomedical Exploration Report: **ORAI2**

**Database:** NENIA v1.0  
**Module:** Gene browse  
**Query ID:** `gene_browse:orai2:fef347fd737d`  
**Primary entity:** Gene `ORAI2`  
**Report generated:** 2026-12-06  
**Record status:** Temporary, non-persistent query export; expires 2026-12-07  

> **Evidence-use statement.** This report treats all table values as data. Mendelian randomization (MR) is genetic association evidence and cannot by itself establish causality, disease mechanism, clinical actionability, or treatment effect. Single-cell expression localization is contextual and cannot by itself establish a molecular mechanism or a causal cell of origin. All NENIA outcomes are interpreted as NEN-related endpoints according to the NENIA endpoint rule; source labels such as “Lung cancer,” “Pan-cancer,” and “Mix_cancer” are treated as NEN/neuroendocrine contexts, not as non-NEN tumors.

---

## 1. Executive summary

The current NENIA Gene browse query returned **50 MR records** for `ORAI2`, comprising **10 endpoint/dataset groups** with **5 MR methods per group** (inverse-variance weighted [IVW], weighted mode, weighted median, MR Egger, and simple mode). The strongest and only FDR-significant signal is for **pancreatic NENs**:

- **Pancreatic NENs, IVW:** nSNP = 29; beta = **0.6413**; OR = **1.899** (95% CI **1.464–2.463**); P = **1.315 × 10⁻⁶**; FDR = **0.009056**.
- All five pancreatic NEN methods are directionally positive and nominally significant, with ORs from 1.724 to 2.021. Sensitivity metrics for the top record are favorable: heterogeneity P = 0.9748; pleiotropy P = 0.5786; MR-PRESSO global P = 0.982. NENIA labels the robustness level **strong**.
- **Only 1 of 50 records passes FDR < 0.05.** Nine records are nominally significant (P < 0.05), but the other eight do not survive multiple-testing correction.

Other notable but non-FDR-significant findings:

- **Small-cell lung cancer context** (source label `Lung_cancer`): IVW OR **0.846** (0.765–0.935), P = 0.00108, FDR = 0.156. The direction is inverse, and the signal does not survive FDR correction.
- **Rectal NENs:** IVW OR 1.513 (1.091–2.099), P = 0.0131, FDR = 0.646. Nominal only; other methods are null.
- **Small-intestinal NENs:** MR Egger OR 1.390 (1.048–1.842), P = 0.0301, but the MR Egger pleiotropy P = 0.038 raises caution; IVW is null.
- **Lung NENs, gastric NENs, colorectal NENs, and both pan-NEN datasets** show no clear association.

Expression localization shows that `ORAI2` is broadly expressed, with the highest organ-level average in **stomach**, the highest pooled cell-type average in **B cells**, and the highest organ–cell combination in **pancreas / B cell**. Pancreatic neuroendocrine cells themselves express `ORAI2` at a moderate level. These data provide tissue/cell context but do not identify the causal cell type.

External literature on `ORAI2` in NEN is sparse. Direct NEN evidence is limited to a review of Ca²⁺ channels in NET and a study of carcinoid/GEP-NET cell lines showing that `ORAI2` is expressed, but at lower relative mRNA levels than `ORAI1` and `ORAI3`. No peer-reviewed functional study specifically testing `ORAI2` in pancreatic NEN or SCLC was retrieved. Related-cancer evidence in gastric and breast cancer supports a plausible pro-tumor role for `ORAI2` through store-operated Ca²⁺ entry (SOCE), PI3K/Akt, and MAPK/FAK signaling, but these are non-NEN cancers and cannot be directly extrapolated.

**Bottom line:** The local NENIA result is a strong, hypothesis-generating statistical signal linking genetically proxied higher `ORAI2` expression to pancreatic NEN risk. It is not causal proof, and it requires independent replication, colocalization, tumor-cell-specific expression validation, and functional perturbation.

---

## 2. Scope, data, and evidence rules

### 2.1 Query scope

| Item | Value |
|---|---|
| Gene | `ORAI2` |
| Dataset filter | All |
| Trait/endpoint filter | Current Gene browse scope |
| MR method filter | All |
| P-value threshold | Not applied |
| FDR threshold | Not applied |
| Organ filter | Any |
| Cell-type filter | Any |
| Sorting rule | FDR and P ascending within the current filter |
| Total MR records | 50 |
| Endpoint/dataset groups | 10 |
| Methods per group | 5 |

### 2.2 Endpoint interpretation

All outcomes are NEN-related per the NENIA endpoint rule. “Lung cancer” is the source label for the small-cell lung cancer/neuroendocrine lung cancer context. “Pan-cancer” and “Mix_cancer” are interpreted as **pan-NEN**. The report does not treat any outcome as a non-NEN tumor.

### 2.3 Evidence hierarchy used in this report

1. **Local NENIA MR evidence:** statistical genetic associations from the current query.
2. **Direct NEN evidence:** published data in NEN/NET/carcinoid/SCLC contexts.
3. **Related-cancer evidence:** mechanistic and expression studies in non-NEN cancers.
4. **Hypotheses:** mechanistic proposals that are not established by the current evidence.

---

## 3. Full local NENIA MR evidence

### 3.1 Record inventory

- **50 records** = 10 endpoint/dataset groups × 5 methods.
- Instrument size: **29 SNPs** for FinnGen NEN and pan-NEN datasets; **23 SNPs** for SCLC and SCLC African American datasets.
- **9/50 records** have nominal P < 0.05.
- **1/50 records** has FDR < 0.05: pancreatic NENs, IVW.

### 3.2 Primary IVW result per endpoint/dataset

| Endpoint/dataset | nSNP | OR (95% CI) | P | FDR | Direction |
|---|---:|---:|---:|---:|---|
| **Pancreatic NENs** (FinnGen) | 29 | **1.899 (1.464–2.463)** | **1.32 × 10⁻⁶** | **9.06 × 10⁻³** | Positive |
| SCLC (source: `Lung_cancer`) | 23 | 0.846 (0.765–0.935) | 1.08 × 10⁻³ | 1.56 × 10⁻¹ | Inverse |
| Rectal NENs | 29 | 1.513 (1.091–2.099) | 1.31 × 10⁻² | 6.46 × 10⁻¹ | Positive |
| Small-intestinal NENs | 29 | 1.084 (0.905–1.299) | 3.81 × 10⁻¹ | 9.81 × 10⁻¹ | Null |
| Lung NENs | 29 | 0.890 (0.710–1.117) | 3.14 × 10⁻¹ | 9.85 × 10⁻¹ | Null |
| Gastric NENs | 29 | 0.942 (0.691–1.285) | 7.05 × 10⁻¹ | 9.98 × 10⁻¹ | Null |
| Colorectal NENs | 29 | 1.110 (0.941–1.310) | 2.15 × 10⁻¹ | 9.98 × 10⁻¹ | Null |
| Pan-NENs (GCST90477252) | 29 | 1.010 (0.843–1.209) | 9.15 × 10⁻¹ | 9.98 × 10⁻¹ | Null |
| Pan-NENs (GCST90479836) | 29 | 0.983 (0.836–1.155) | 8.33 × 10⁻¹ | 9.997 × 10⁻¹ | Null |
| SCLC African American | 23 | 1.106 (0.728–1.679) | 6.38 × 10⁻¹ | 9.999 × 10⁻¹ | Null/underpowered |

### 3.3 Complete 50-record MR inventory

#### Table 3A. Pancreatic, rectal, small-intestinal, gastric, and colorectal NENs

| Endpoint | Method | nSNP | Beta | OR (95% CI) | P | FDR |
|---|---|---:|---:|---:|---:|---:|
| Pancreatic NENs | IVW | 29 | 0.641 | **1.899 (1.464–2.463)** | **1.32 × 10⁻⁶** | **9.06 × 10⁻³** |
| Pancreatic NENs | Weighted mode | 29 | 0.633 | 1.883 (1.342–2.641) | 1.02 × 10⁻³ | 2.43 × 10⁻¹ |
| Pancreatic NENs | Weighted median | 29 | 0.572 | 1.772 (1.253–2.505) | 1.20 × 10⁻³ | 2.62 × 10⁻¹ |
| Pancreatic NENs | MR Egger | 29 | 0.545 | 1.724 (1.126–2.639) | 1.85 × 10⁻² | 6.84 × 10⁻¹ |
| Pancreatic NENs | Simple mode | 29 | 0.704 | 2.021 (1.129–3.620) | 2.51 × 10⁻² | 7.45 × 10⁻¹ |
| Rectal NENs | IVW | 29 | 0.414 | 1.513 (1.091–2.099) | 1.31 × 10⁻² | 6.46 × 10⁻¹ |
| Rectal NENs | Weighted median | 29 | 0.351 | 1.421 (0.911–2.217) | 1.22 × 10⁻¹ | 9.80 × 10⁻¹ |
| Rectal NENs | Weighted mode | 29 | 0.334 | 1.397 (0.885–2.203) | 1.62 × 10⁻¹ | 9.90 × 10⁻¹ |
| Rectal NENs | Simple mode | 29 | 0.488 | 1.629 (0.721–3.683) | 2.51 × 10⁻¹ | 9.98 × 10⁻¹ |
| Rectal NENs | MR Egger | 29 | 0.165 | 1.180 (0.690–2.017) | 5.51 × 10⁻¹ | 9.98 × 10⁻¹ |
| Small-intestinal NENs | MR Egger | 29 | 0.329 | 1.390 (1.048–1.842) | 3.01 × 10⁻² | 7.12 × 10⁻¹ |
| Small-intestinal NENs | Weighted median | 29 | 0.210 | 1.234 (0.970–1.570) | 8.65 × 10⁻² | 8.85 × 10⁻¹ |
| Small-intestinal NENs | Weighted mode | 29 | 0.156 | 1.169 (0.938–1.456) | 1.75 × 10⁻¹ | 9.62 × 10⁻¹ |
| Small-intestinal NENs | IVW | 29 | 0.081 | 1.084 (0.905–1.299) | 3.81 × 10⁻¹ | 9.81 × 10⁻¹ |
| Small-intestinal NENs | Simple mode | 29 | −0.082 | 0.921 (0.604–1.404) | 7.05 × 10⁻¹ | 9.92 × 10⁻¹ |
| Gastric NENs | Weighted median | 29 | −0.194 | 0.824 (0.542–1.253) | 3.65 × 10⁻¹ | 9.95 × 10⁻¹ |
| Gastric NENs | Weighted mode | 29 | −0.194 | 0.824 (0.540–1.256) | 3.75 × 10⁻¹ | 9.95 × 10⁻¹ |
| Gastric NENs | Simple mode | 29 | −0.318 | 0.728 (0.351–1.509) | 4.00 × 10⁻¹ | 9.96 × 10⁻¹ |
| Gastric NENs | IVW | 29 | −0.060 | 0.942 (0.691–1.285) | 7.05 × 10⁻¹ | 9.98 × 10⁻¹ |
| Gastric NENs | MR Egger | 29 | 0.012 | 1.012 (0.603–1.698) | 9.64 × 10⁻¹ | 9.99 × 10⁻¹ |
| Colorectal NENs | IVW | 29 | 0.105 | 1.110 (0.941–1.310) | 2.15 × 10⁻¹ | 9.98 × 10⁻¹ |
| Colorectal NENs | Weighted median | 29 | 0.089 | 1.093 (0.861–1.387) | 4.64 × 10⁻¹ | 9.98 × 10⁻¹ |
| Colorectal NENs | Weighted mode | 29 | 0.061 | 1.062 (0.859–1.315) | 5.82 × 10⁻¹ | 9.98 × 10⁻¹ |
| Colorectal NENs | Simple mode | 29 | −0.082 | 0.921 (0.633–1.339) | 6.70 × 10⁻¹ | 9.98 × 10⁻¹ |
| Colorectal NENs | MR Egger | 29 | 0.020 | 1.020 (0.778–1.338) | 8.87 × 10⁻¹ | 9.98 × 10⁻¹ |

#### Table 3B. SCLC, lung NEN, and pan-NEN datasets

| Endpoint | Method | nSNP | Beta | OR (95% CI) | P | FDR |
|---|---|---:|---:|---:|---:|---:|
| SCLC | IVW | 23 | −0.167 | 0.846 (0.765–0.935) | 1.08 × 10⁻³ | 1.56 × 10⁻¹ |
| SCLC | Weighted mode | 23 | −0.140 | 0.870 (0.765–0.988) | 4.37 × 10⁻² | 7.26 × 10⁻¹ |
| SCLC | Weighted median | 23 | −0.136 | 0.873 (0.761–1.002) | 5.32 × 10⁻² | 7.64 × 10⁻¹ |
| SCLC | Simple mode | 23 | −0.209 | 0.812 (0.646–1.020) | 8.69 × 10⁻² | 8.29 × 10⁻¹ |
| SCLC | MR Egger | 23 | −0.143 | 0.866 (0.731–1.027) | 1.13 × 10⁻¹ | 8.59 × 10⁻¹ |
| SCLC African American | Simple mode | 23 | −0.249 | 0.780 (0.331–1.835) | 5.74 × 10⁻¹ | 9.999 × 10⁻¹ |
| SCLC African American | IVW | 23 | 0.100 | 1.106 (0.728–1.679) | 6.38 × 10⁻¹ | 9.999 × 10⁻¹ |
| SCLC African American | Weighted mode | 23 | −0.086 | 0.918 (0.518–1.626) | 7.72 × 10⁻¹ | 9.999 × 10⁻¹ |
| SCLC African American | MR Egger | 23 | −0.104 | 0.901 (0.438–1.856) | 7.81 × 10⁻¹ | 9.999 × 10⁻¹ |
| SCLC African American | Weighted median | 23 | −0.063 | 0.939 (0.531–1.658) | 8.27 × 10⁻¹ | 9.999 × 10⁻¹ |
| Lung NENs | IVW | 29 | −0.116 | 0.890 (0.710–1.117) | 3.14 × 10⁻¹ | 9.85 × 10⁻¹ |
| Lung NENs | MR Egger | 29 | 0.137 | 1.147 (0.791–1.662) | 4.76 × 10⁻¹ | 9.85 × 10⁻¹ |
| Lung NENs | Weighted median | 29 | −0.106 | 0.899 (0.665–1.217) | 4.91 × 10⁻¹ | 9.86 × 10⁻¹ |
| Lung NENs | Weighted mode | 29 | −0.057 | 0.944 (0.712–1.252) | 6.94 × 10⁻¹ | 9.91 × 10⁻¹ |
| Lung NENs | Simple mode | 29 | 0.007 | 1.007 (0.633–1.602) | 9.76 × 10⁻¹ | 9.99 × 10⁻¹ |
| Pan-NENs (GCST90477252) | Weighted median | 29 | 0.129 | 1.137 (0.861–1.502) | 3.65 × 10⁻¹ | 9.90 × 10⁻¹ |
| Pan-NENs (GCST90477252) | Simple mode | 29 | 0.139 | 1.149 (0.709–1.863) | 5.77 × 10⁻¹ | 9.90 × 10⁻¹ |
| Pan-NENs (GCST90477252) | MR Egger | 29 | 0.065 | 1.067 (0.794–1.433) | 6.70 × 10⁻¹ | 9.90 × 10⁻¹ |
| Pan-NENs (GCST90477252) | Weighted mode | 29 | 0.051 | 1.052 (0.828–1.338) | 6.80 × 10⁻¹ | 9.91 × 10⁻¹ |
| Pan-NENs (GCST90477252) | IVW | 29 | 0.010 | 1.010 (0.843–1.209) | 9.15 × 10⁻¹ | 9.98 × 10⁻¹ |
| Pan-NENs (GCST90479836) | Weighted mode | 29 | 0.139 | 1.149 (0.919–1.437) | 2.33 × 10⁻¹ | 9.997 × 10⁻¹ |
| Pan-NENs (GCST90479836) | Weighted median | 29 | 0.148 | 1.160 (0.903–1.490) | 2.46 × 10⁻¹ | 9.997 × 10⁻¹ |
| Pan-NENs (GCST90479836) | MR Egger | 29 | 0.136 | 1.146 (0.878–1.496) | 3.25 × 10⁻¹ | 9.997 × 10⁻¹ |
| Pan-NENs (GCST90479836) | Simple mode | 29 | 0.124 | 1.132 (0.764–1.677) | 5.42 × 10⁻¹ | 9.997 × 10⁻¹ |
| Pan-NENs (GCST90479836) | IVW | 29 | −0.017 | 0.983 (0.836–1.155) | 8.33 × 10⁻¹ | 9.997 × 10⁻¹ |

### 3.4 Direction and robustness across endpoints

| Endpoint group | Direction pattern | Nominal P < 0.05? | FDR < 0.05? | Interpretation |
|---|---|---|---|---|
| **Pancreatic NENs** | Positive across all methods | **Yes, all 5 methods** | **Yes, IVW only** | Strongest and only FDR-significant signal |
| SCLC | Inverse in IVW and weighted mode | Yes, 2/5 methods | No | Nominal inverse signal; not robust to FDR |
| Rectal NENs | Positive in all methods; IVW nominal | Yes, 1/5 | No | Weak, method-inconsistent |
| Small-intestinal NENs | Positive in MR Egger/weighted median; IVW null | Yes, MR Egger only | No | Pleiotropy caution |
| Lung NENs | Mixed/null | No | No | Null |
| Gastric NENs | Inverse/null | No | No | Null |
| Colorectal NENs | Positive/null | No | No | Null |
| Pan-NENs (both datasets) | Null/mixed | No | No | No broad pan-NEN effect |
| SCLC African American | Null | No | No | Underpowered; wide CIs |

Key sensitivity details:

- **Pancreatic NENs:** heterogeneity P = 0.9748; pleiotropy P = 0.5786; MR-PRESSO global P = 0.982. NENIA robustness label: **strong**. The MR Egger intercept shows no evidence of directional pleiotropy. All five methods are directionally consistent.
- **SCLC:** heterogeneity P = 0.9509; pleiotropy P = 0.7401; MR-PRESSO P = 0.96. Sensitivity is favorable, but the result does not survive FDR correction.
- **Rectal NENs:** heterogeneity P = 0.9741; pleiotropy P = 0.2614; MR-PRESSO P = 0.976. Sensitivity is favorable, but only IVW is nominally significant and FDR is 0.646.
- **Small-intestinal NENs:** heterogeneity P = 0.3155; MR Egger pleiotropy P = **0.0383**, indicating possible directional pleiotropy. The MR Egger nominal signal should be regarded as **limited** evidence.
- **Other endpoints:** no consistent signal; sensitivity metrics do not rescue null associations.

### 3.5 What the local evidence does and does not show

**Supports:**

- A statistical association between genetically proxied higher `ORAI2` expression/eQTL proxy and **pancreatic NEN** risk in the current NENIA dataset.
- Directional consistency across pancreatic NEN MR methods.
- No major heterogeneity or pleiotropy warning in the top record.

**Does not support:**

- A conclusion that `ORAI2` causes pancreatic NEN.
- A conclusion that `ORAI2` is a pan-NEN risk gene.
- A conclusion that the SCLC inverse signal is robust; it is nominal only and not FDR-significant.
- A conclusion that blood or tumor-cell `ORAI2` expression is the relevant exposure; the eQTL tissue/cell source is not specified in the report.

---

## 4. Single-cell expression localization

### 4.1 Organ-level expression

| Organ | Average expression | Percent expressing | Cells | Samples | Scaled average |
|---|---:|---:|---:|---:|---:|
| **Stomach** | **0.2839** | **17.89%** | 24,304 | 7 | **1.559** |
| Lung | 0.2199 | 22.35% | 37,335 | 15 | 0.117 |
| Pancreas | 0.1897 | 15.72% | 78,650 | 24 | −0.565 |
| Small intestine | 0.1655 | 10.60% | 66,145 | 30 | −1.111 |

The highest organ-level average is **stomach**, but the differences across organs are modest. Pancreas has the largest number of cells and samples among the four organs.

### 4.2 Cell-type expression

Cell-type rows pool organs within the current filter. `dominant_organ` indicates the organ contributing the most cells of that type, not a filter.

| Cell type | Dominant organ | Average expression | Percent expressing | Cells | Samples | Scaled average |
|---|---|---|---:|---:|---:|---:|---:|
| **B cell** | Small intestine | **0.7127** | **38.57%** | 16,872 | 59 | **3.151** |
| Plasma cell | Small intestine | 0.4553 | 32.35% | 4,238 | 50 | 1.625 |
| Dendritic cell | Lung | 0.3102 | 30.30% | 165 | 31 | 0.765 |
| **Neuroendocrine cell** | Pancreas | **0.2151** | **22.43%** | 68,754 | 73 | 0.201 |
| Innate lymphoid cell | Small intestine | 0.1830 | 9.76% | 164 | 30 | 0.010 |
| Endothelial cell | Pancreas | 0.1704 | 12.88% | 14,508 | 65 | −0.064 |
| NK cell | Pancreas | 0.1551 | 9.36% | 2,202 | 57 | −0.155 |
| Mast cell | Pancreas | 0.1477 | 8.73% | 1,695 | 53 | −0.199 |
| Monocyte | Pancreas | 0.1395 | 10.16% | 3,071 | 62 | −0.248 |
| Macrophage | Pancreas | 0.1253 | 12.14% | 15,826 | 68 | −0.332 |
| CD4 T cell | Small intestine | 0.1164 | 6.74% | 17,937 | 68 | −0.384 |
| CD8 T cell | Pancreas | 0.1113 | 6.53% | 25,399 | 70 | −0.415 |
| Pericyte | Pancreas | 0.0839 | 6.33% | 5,278 | 56 | −0.577 |
| Fibroblast | Small intestine | 0.0743 | 5.78% | 8,669 | 64 | −0.634 |
| Acinar cell | Pancreas | 0.0317 | 1.45% | 5,365 | 14 | −0.887 |
| Epithelial cell | Small intestine | 0.0309 | 2.86% | 16,168 | 49 | −0.891 |
| Glial cell | Small intestine | 0.0183 | 1.63% | 123 | 3 | −0.966 |

The highest pooled cell-type average is **B cell**, followed by plasma cell and dendritic cell. **Neuroendocrine cells** show moderate expression, with an average of 0.2151 and 22.43% of cells expressing.

### 4.3 Organ–cell-type combinations

| Organ | Cell type | Average expression | Percent expressing | Cells | Samples |
|---|---|---|---:|---:|---:|---:|
| **Pancreas** | **B cell** | **0.7951** | **41.50%** | 3,171 | 19 |
| Lung | B cell | 0.7528 | 37.28% | 287 | 12 |
| Stomach | B cell | 0.7273 | 38.82% | 5,744 | 7 |
| Small intestine | B cell | 0.6662 | 37.22% | 7,670 | 21 |
| Pancreas | Plasma cell | 0.5302 | 37.01% | 127 | 14 |
| Stomach | Plasma cell | 0.4765 | 35.12% | 1,028 | 7 |
| Small intestine | Plasma cell | 0.4457 | 31.26% | 3,074 | 25 |
| Small intestine | Dendritic cell | 0.3586 | 52.94% | 34 | 9 |
| Pancreas | Innate lymphoid cell | 0.3562 | 20.59% | 34 | 12 |
| Lung | Dendritic cell | 0.3137 | 25.81% | 93 | 9 |
| Stomach | Neuroendocrine cell | 0.2833 | 35.93% | 963 | 7 |
| Lung | Neuroendocrine cell | 0.2595 | 29.11% | 21,862 | 15 |
| **Pancreas** | **Neuroendocrine cell** | **0.2524** | **25.96%** | **28,693** | **24** |
| Small intestine | Neuroendocrine cell | 0.0927 | 7.34% | 17,236 | 27 |

**Interpretation:**

- `ORAI2` is expressed in **pancreatic neuroendocrine cells** (average 0.2524; 25.96% expressing; 28,693 cells), so a tumor-cell-intrinsic hypothesis is biologically plausible.
- However, the highest expression is in **B cells**, including **pancreas/B cell** (0.7951). This may reflect immune infiltration or tertiary lymphoid structures rather than NEN-cell-intrinsic expression.
- `n_samples` counts samples containing the organ/cell type, not samples in which the gene is detected. Cell-type rows pool organs. These statistics provide localization context only and cannot establish a mechanism or causal cell of origin.

---

## 5. External literature and database evidence

Web search was used for this report. The literature below is separated into direct NEN evidence, related-cancer evidence, and general gene biology.

### 5.1 Direct NEN/NET/SCLC evidence

#### 5.1.1 Ca²⁺ channel review in NET

A review of the Ca²⁺ channel toolkit in neuroendocrine tumors discusses ORAI-family channels in NET biology. It notes that ORAI2 and ORAI3 do not mediate SOCE efficiently as homotetramers but can contribute to SOCE in heteromeric channels, particularly in neurons where ORAI2 may be a main SOCE candidate. The review supports the general relevance of SOCE in NET but does not establish ORAI2 as a driver or validate it in pancreatic NEN.  
**Citation:** Fiorio Pla A, Gkika D. *Ca2+ Channel Toolkit in Neuroendocrine Tumors.* Neuroendocrinology. 2020;110(1-2):147–154. doi:10.1159/000501397. PMID: **31177261**.

#### 5.1.2 Carcinoid/GEP-NET cell-line expression

A study of non-voltage-operated Ca²⁺ entry in gastrointestinal neuroendocrine tumor/carcinoid cell lines found that STIM1 and all three ORAI paralogues were expressed. Relative mRNA levels were **ORAI3 > ORAI1 > ORAI2**. Functional SOCE was demonstrated, but the study focused mainly on STIM1/ORAI1 and did not report ORAI2-specific silencing or rescue. This is direct expression evidence in GEP-NET cell lines, but it does not show that ORAI2 drives SOCE or tumor growth in NEN.  
**Citation:** Arunachalam S, Giovannucci DR, Zhelay T. *Molecular and functional characterization of non voltage-operated Ca2+ entry in gastrointestinal neuroendocrine tumor cells.* Int J Physiol Pathophysiol Pharmacol. 2010;2(2):125–136. PMCID: **PMC3047263**. URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC3047263/

#### 5.1.3 Exploratory mutation database context

An exploratory cancer-mutation database lists ORAI2 missense/complex mutations in **4/577 (1%) NET tissue samples** and **0/154 NET cell lines**. In SCLC, it lists **1/752 tissue samples** and **2/9 cell lines**. These are not described as recurrent hotspots. This database context suggests that the NENIA signal is more likely expression/regulatory than coding-mutation-driven, but the database is exploratory and not a substitute for peer-reviewed functional evidence.  
**Citation:** CAN-IMMUNE ORAI2 page. URL: https://canelib.erc.monash.edu/gene/ORAI2

#### 5.1.4 Direct evidence gap

No peer-reviewed functional study specifically testing `ORAI2` in **pancreatic NEN**, **SCLC**, or other NEN subtypes was retrieved. The direct NEN evidence is therefore **sparse and indirect**. The pancreatic NEN MR signal should be treated as hypothesis-generating, not as confirmation of a known ORAI2–NEN mechanism.

### 5.2 Related-cancer evidence

#### 5.2.1 Gastric cancer

Two studies support a pro-tumor role for ORAI2 in gastric cancer:

- ORAI2 promotes gastric cancer tumorigenicity and metastasis through SOCE, PI3K/Akt signaling, and FAK-mediated MAPK/ERK activation. High ORAI2-positive cell frequency correlated with poor differentiation, invasion, lymph-node metastasis, and worse prognosis.  
  **Citation:** Wu S, et al. *ORAI2 Promotes Gastric Cancer Tumorigenicity and Metastasis through PI3K/Akt Signaling and MAPK-Dependent Focal Adhesion Disassembly.* Cancer Res. 2021;81(4):986–1000. PMID: **33310726**.
- A high-fat peritoneal environment promotes gastric cancer peritoneal metastasis through NSUN2-mediated m5C modification of ORAI2, increasing ORAI2 mRNA stability and expression.  
  **Citation:** Liu K, et al. *Peritoneal high-fat environment promotes peritoneal metastasis of gastric cancer cells through activation of NSUN2-mediated ORAI2 m5C modification.* Oncogene. 2023;42(24):1980–1993. doi:10.1038/s41388-023-02707-5. PMID: **37130916**.

These are gastric adenocarcinoma studies, not NEN. They establish biological plausibility for ORAI2 in Ca²⁺-dependent tumor progression but cannot be directly extrapolated to pancreatic NEN.

#### 5.2.2 Breast cancer

In breast cancer cell lines, ORAI2 expression is heterogeneous and modulates SOCE and cell-cycle progression. ORAI2 knockdown can alter SOCE magnitude and cell-cycle distribution depending on the cellular context.  
**Citation:** Sanchez-Collado J, et al. *Orai2 Modulates Store-Operated Ca2+ Entry and Cell Cycle Progression in Breast Cancer Cells.* Cancers (Basel). 2021;14(1):114. doi:10.3390/cancers14010114. PMID: **35008277**.

#### 5.2.3 Immune-cell biology

ORAI2 is best characterized in immune cells:

- ORAI2 modulates SOCE and T-cell-mediated immunity in mice.  
  **Citation:** Vaeth M, et al. *ORAI2 modulates store-operated calcium entry and T cell-mediated immunity.* Nat Commun. 2017;8:14714. doi:10.1038/ncomms14714. PMID: **28294127**.
- ORAI1 and ORAI2 are primary components of the neutrophil CRAC channel and modulate neutrophil calcium signaling, activation, and host defense.  
  **Citation:** Grimes D, et al. *ORAI1 and ORAI2 modulate murine neutrophil calcium signaling, cellular activation, and host defense.* Proc Natl Acad Sci U S A. 2020;117(39):24403–24414. doi:10.1073/pnas.2008032117. PMID: **32929002**.

These findings are relevant to the B-cell/T-cell/neutrophil expression signals in the NENIA atlas and support an immune-microenvironment hypothesis, but they do not show that ORAI2 acts in NEN cells.

#### 5.2.4 General cancer review

A recent review summarizes ORAI channels as pore-forming CRAC channel subunits with roles in cancer initiation and progression and discusses pharmacological and optical tools for ORAI modulation.  
**Citation:** Zhang Q, Wang C, He L. *ORAI Ca2+ Channels in Cancers and Therapeutic Interventions.* Biomolecules. 2024;14(4):417. doi:10.3390/biom14040417. PMID: **38672434**.

### 5.3 General gene biology

`ORAI2` encodes a plasma membrane protein that is a pore-forming subunit of Ca²⁺ release-activated Ca²⁺ (CRAC) channels. ORAI2 can heteromerize with ORAI1 and ORAI3 and modulate SOCE magnitude and kinetics. Downstream Ca²⁺ signaling can activate calcineurin/NFAT, NF-κB, PI3K/Akt, and MAPK/FAK pathways, influencing proliferation, migration, survival, and secretion. ORAI2 is less studied than ORAI1 and ORAI3, and its role is highly cell-type- and context-dependent.

---

## 6. Mechanistic hypotheses

> These are hypotheses, not established mechanisms. Direct NEN functional evidence is absent.

### Hypothesis 1: Tumor-cell-intrinsic SOCE promotes pancreatic NEN growth or survival

ORAI2-containing CRAC channels in pancreatic NEN cells could enhance Ca²⁺ influx and activate pro-proliferative or pro-survival pathways. This is supported indirectly by:
- ORAI2 expression in pancreatic neuroendocrine cells in the NENIA atlas.
- Pro-tumor ORAI2/SOCE evidence in gastric and breast cancer.
- The general dependence of neuroendocrine cells on Ca²⁺ signaling for secretion and growth.

**Counterpoints:** In carcinoid cell lines, ORAI2 mRNA is lower than ORAI1 and ORAI3, so ORAI2 may be modulatory rather than the dominant SOCE subunit. No ORAI2-specific NEN perturbation has been reported.

### Hypothesis 2: Immune-microenvironment effect

The high B-cell expression and the known immune functions of ORAI2 suggest that the MR signal could partly reflect immune-cell biology rather than tumor-cell-intrinsic ORAI2. ORAI2 regulates T-cell and neutrophil Ca²⁺ signaling, and B cells are the highest-expressing cell type in the atlas. A genetically proxied increase in ORAI2 expression could alter immune surveillance, B-cell function, or inflammatory tone in the pancreatic microenvironment.

**Counterpoints:** The eQTL tissue/cell source is unspecified. B-cell expression may be a passenger rather than a cause. No mediation analysis by immune-cell traits is available.

### Hypothesis 3: Neuroendocrine secretion or differentiation

Ca²⁺ is central to hormone secretion and neuroendocrine vesicle release. ORAI2-mediated SOCE could modulate secretory capacity or neuroendocrine differentiation. This is biologically plausible but untested in NEN.

**Counterpoints:** No NEN secretion assay or ORAI2 perturbation data were retrieved.

### Hypothesis 4: Context-dependent direction

The positive pancreatic NEN signal and the nominal inverse SCLC signal may reflect tissue-specific biology, different immune microenvironments, or different dependencies on ORAI2-containing CRAC channels.

**Counterpoints:** The SCLC signal is not FDR-significant and could be noise. The pancreatic and SCLC datasets differ in instrument size, outcome sample size, and phenotype definition.

### Hypothesis 5: Regulatory/expression-mediated risk rather than coding mutation

ORAI2 mutations are uncommon in NET according to exploratory database context. The MR signal is based on an eQTL proxy, suggesting that regulatory variation or expression level—rather than recurrent coding mutation—may be relevant.

**Counterpoints:** Colocalization between the ORAI2 eQTL and pancreatic NEN GWAS has not been performed. The eQTL may tag nearby genes or pleiotropic pathways.

---

## 7. Practical validation and follow-up plan

### 7.1 Genetic and causal-inference validation

1. **Independent replication** in a larger pancreatic NEN GWAS, preferably with harmonized phenotype definitions and ancestry-specific analyses.
2. **Colocalization** between the ORAI2 eQTL and the pancreatic NEN GWAS signal to test whether the same causal variant drives both.
3. **Tissue-specific eQTL analysis** using pancreas, pancreatic islet, neuroendocrine tumor, or blood eQTL resources to determine whether the instrument reflects tumor-cell or immune-cell expression.
4. **Sensitivity analyses:** Steiger filtering, bidirectional MR, multivariable MR for relevant confounders, MR-PRESSO, MR-Egger, weighted median/mode, and leave-one-out.
5. **Replication across NEN subtypes** (rectal, small-intestinal, lung, gastric, colorectal) and SCLC, with random-effects meta-analysis and clear separation of subtype-specific effects.
6. **Fine-mapping and LD checks** to exclude nearby genes at 7q22.1 as drivers of the signal.

### 7.2 Expression and localization validation

1. **Single-cell/nucleus RNA-seq and spatial transcriptomics** of pancreatic NEN, SCLC, and GI NEN, with explicit separation of tumor cells from B cells, plasma cells, T cells, and myeloid cells.
2. **Multiplex immunohistochemistry/immunofluorescence** for ORAI2, ORAI1, ORAI3, STIM1, neuroendocrine markers (CHGA, SYP, INSM1), Ki-67, and immune markers (CD20, CD3, CD68).
3. Comparison of tumor vs adjacent tissue, grade, stage, lymph-node metastasis, and survival.
4. Co-localization analysis with `STIM1`, `ORAI1`, and `ORAI3` to determine whether ORAI2 participates in heteromeric CRAC complexes in NEN cells.

### 7.3 Functional validation

1. **CRISPR/Cas9 knockout or CRISPRi knockdown** of ORAI2 in authenticated pancreatic NEN cell models (e.g., BON-1, QGP-1) and SCLC models.
2. Measure SOCE by Ca²⁺ imaging, store depletion with thapsigargin or cyclopiazonic acid, and rescue with wild-type vs pore-dead ORAI2.
3. Assays for proliferation, apoptosis, migration/invasion, colony formation, and hormone secretion.
4. Pathway readouts: NFAT, NF-κB, PI3K/Akt, MAPK/ERK, FAK phosphorylation.
5. Use genetic perturbation rather than pharmacological CRAC inhibitors alone, because available inhibitors are not ORAI2-selective.

### 7.4 Immune-microenvironment validation

1. Conditional ORAI2 deletion in B cells, T cells, or myeloid cells in syngeneic tumor models.
2. Co-culture of NEN cells with immune cells and ORAI2 perturbation.
3. MR mediation analysis using immune-cell traits (e.g., B-cell count, T-cell subsets) as potential mediators, interpreted cautiously.

### 7.5 Clinical and translational follow-up

1. Evaluate ORAI2 protein in NEN tissue microarrays and correlate with outcome.
2. Test whether ORAI2 expression or SOCE activity predicts response to Ca²⁺-pathway inhibitors in preclinical NEN models.
3. Do not use the current MR result for clinical decision-making or patient stratification.

---

## 8. Limitations

1. **MR cannot establish causality.** The pancreatic NEN result is a genetic association, not proof of a causal effect.
2. **Only one FDR-significant record.** The remaining nominal signals may be false positives.
3. **Instrument biology is unresolved.** The eQTL tissue and cell-type source are not specified; a blood eQTL may reflect immune-cell expression rather than tumor-cell expression.
4. **Instrument strength and MR assumptions were not fully reported.** F-statistics, weak-instrument bias, and exclusion-restriction validity cannot be fully assessed.
5. **No colocalization.** The signal may tag nearby genes or pleiotropic pathways at 7q22.1.
6. **Direct NEN functional evidence is absent.** The carcinoid cell-line study shows expression but not ORAI2 dependence.
7. **Single-cell localization is not causal.** B-cell expression may dominate the atlas without being mechanistically relevant.
8. **External cancer evidence is mostly non-NEN.** Gastric and breast cancer findings support plausibility but cannot be directly extrapolated.
9. **SCLC and pan-NEN results are null or non-FDR-significant.** The SCLC inverse signal is hypothesis-generating only.
10. **Some NEN subtype GWAS may be underpowered.** The SCLC African American analysis has a much smaller outcome sample and wide confidence intervals.

---

## 9. Conclusion

The current NENIA Gene browse query identifies a strong, directionally consistent, and sensitivity-robust MR signal between genetically proxied higher `ORAI2` expression and **pancreatic NEN** risk. This is the only FDR-significant result among 50 records and is the main local finding. However, the signal is subtype-specific, not pan-NEN, and is not supported by direct functional NEN literature. Expression data show that `ORAI2` is present in pancreatic neuroendocrine cells but is highest in B cells, raising the possibility that immune-cell biology contributes to the signal.

The most defensible interpretation is **hypothesis-generating**: `ORAI2`-containing SOCE complexes may influence pancreatic NEN biology through tumor-cell-intrinsic Ca²⁺ signaling, immune-microenvironment effects, or both. Independent replication, colocalization, cell-type-resolved expression validation, and functional perturbation are required before any causal or clinical claim can be made.

---

## 10. References and verification targets

1. **NENIA v1.0 Gene browse query** for `ORAI2`, query ID `gene_browse:orai2:fef347fd737d`, generated 2026-12-06. Temporary local report.
2. Fiorio Pla A, Gkika D. **Ca2+ Channel Toolkit in Neuroendocrine Tumors.** *Neuroendocrinology.* 2020;110(1-2):147–154. doi:10.1159/000501397. PMID: **31177261**.
3. Arunachalam S, Giovannucci DR, Zhelay T. **Molecular and functional characterization of non voltage-operated Ca2+ entry in gastrointestinal neuroendocrine tumor cells.** *Int J Physiol Pathophysiol Pharmacol.* 2010;2(2):125–136. PMCID: **PMC3047263**. https://pmc.ncbi.nlm.nih.gov/articles/PMC3047263/
4. Wu S, et al. **ORAI2 Promotes Gastric Cancer Tumorigenicity and Metastasis through PI3K/Akt Signaling and MAPK-Dependent Focal Adhesion Disassembly.** *Cancer Res.* 2021;81(4):986–1000. PMID: **33310726**.
5. Liu K, et al. **Peritoneal high-fat environment promotes peritoneal metastasis of gastric cancer cells through activation of NSUN2-mediated ORAI2 m5C modification.** *Oncogene.* 2023;42(24):1980–1993. doi:10.1038/s41388-023-02707-5. PMID: **37130916**.
6. Sanchez-Collado J, et al. **Orai2 Modulates Store-Operated Ca2+ Entry and Cell Cycle Progression in Breast Cancer Cells.** *Cancers (Basel).* 2021;14(1):114. doi:10.3390/cancers14010114. PMID: **35008277**.
7. Vaeth M, et al. **ORAI2 modulates store-operated calcium entry and T cell-mediated immunity.** *Nat Commun.* 2017;8:14714. doi:10.1038/ncomms14714. PMID: **28294127**.
8. Grimes D, et al. **ORAI1 and ORAI2 modulate murine neutrophil calcium signaling, cellular activation, and host defense.** *Proc Natl Acad Sci U S A.* 2020;117(39):24403–24414. doi:10.1073/pnas.2008032117. PMID: **32929002**.
9. Zhang Q, Wang C, He L. **ORAI Ca2+ Channels in Cancers and Therapeutic Interventions.** *Biomolecules.* 2024;14(4):417. doi:10.3390/biom14040417. PMID: **38672434**.
10. **CAN-IMMUNE ORAI2 mutation database.** https://canelib.erc.monash.edu/gene/ORAI2 — exploratory database context; not peer-reviewed.