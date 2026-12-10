# NENIA eQTL & Single-Cell Biomedical Exploration Report: ORAI2 in Pancreatic NENs

**Report status.** Temporary NENIA v1.0 query `eqtl_single_cell:orai2:205d7938f13f`; generated 2026-12-06; expires 2026-12-07; not persisted as a database record. Local NENIA results are presented separately from external literature. MR estimates are genetic association evidence and cannot by themselves establish causality. Single-cell expression is localization context and cannot by itself establish a molecular mechanism.

---

## 1. Executive summary

- **Local NENIA eQTL-MR signal.** In the current query, genetically proxied higher *ORAI2* expression is associated with increased risk of pancreatic neuroendocrine neoplasms (NENs). The primary inverse-variance-weighted (IVW) estimate is **OR 1.899 (95% CI 1.464–2.463), beta 0.641, P = 1.315 × 10⁻⁶, FDR = 0.009056, 29 SNPs**.
- **Sensitivity analysis.** The NENIA robustness level is **strong**: heterogeneity P = 0.9748, pleiotropy P = 0.5786, MR-PRESSO global P = 0.982. All five MR estimators point in the same direction. However, only the IVW estimate individually passes FDR correction in the exported table; the secondary estimators are directionally concordant and nominally significant but have FDR values above 0.24.
- **Single-cell context.** *ORAI2* expression is highest at the organ level in **stomach** (average 0.2839), followed by lung, pancreas and small intestine. At the pooled cell-type level, the highest expression is in **B cells** (0.7127), followed by plasma cells (0.4553). The highest organ–cell-type combination is **pancreas / B cell** (0.7951), not pancreatic neuroendocrine cells. Pancreatic neuroendocrine cells show moderate expression (0.2524; 26.0% expressing).
- **Direct NEN evidence is limited.** *ORAI2* mRNA has been detected in gastroenteropancreatic NET/carcinoid cell lines, but at lower levels than *ORAI1* and *ORAI3*. *ORAI2* is among the highest-expressed genes in pheochromocytoma/paraganglioma TCGA data. No direct functional study of *ORAI2* in pancreatic NENs, and no *ORAI2*-specific small-cell lung cancer study, was identified.
- **Related-cancer evidence is context-dependent.** *ORAI2* promotes gastric cancer tumorigenicity and metastasis via PI3K/Akt and FAK/MAPK signalling, and high *ORAI2* is associated with poor prognosis in glioblastoma. In contrast, pan-cancer analyses suggest possible tumour-suppressor-like behaviour in some lineages, and HPA annotates *ORAI2* as a favourable prognostic marker in pancreatic adenocarcinoma (not pNET). This heterogeneity is important.
- **Bottom line.** The local NENIA result is a statistically supported genetic association signal, not proof that *ORAI2* causes pancreatic NENs. The single-cell data place *ORAI2* prominently in B cells/plasma cells and moderately in neuroendocrine cells. Direct functional validation in NEN models is required before any mechanistic or clinical claim is made.

---

## 2. NENIA eQTL-MR result interpretation

### 2.1 What the query tested

The NENIA query used *ORAI2* as the eQTL exposure and `C3_PANCREAS_NEUROENDOCRINE_EXALLC` as the NEN outcome, described as **pancreatic NENs**. The dataset is `eQTL_C3_PANCREAS_NEUROENDOCRINE_EXALLC.csv`. The MR method filter was `ALL`, with no P-value or FDR filter applied; instruments were dataset-defined. The reported exposure sample size is 27,855 and outcome sample size is 378,940.

### 2.2 Primary MR result

| Method | nsnp | Beta | OR (95% CI) | P | FDR |
|---|---:|---:|---:|---:|---:|
| **Inverse variance weighted** | 29 | 0.6413 | **1.899 (1.464–2.463)** | **1.315 × 10⁻⁶** | **0.009056** |
| Weighted mode | 29 | 0.6328 | 1.883 (1.342–2.641) | 0.001023 | 0.2429 |
| Weighted median | 29 | 0.5720 | 1.772 (1.253–2.505) | 0.001202 | 0.2623 |
| MR Egger | 29 | 0.5446 | 1.724 (1.126–2.639) | 0.01846 | 0.6843 |
| Simple mode | 29 | 0.7038 | 2.021 (1.129–3.620) | 0.02508 | 0.7451 |

The NENIA summary states: “In the current result, ORAI2 shows statistically supported NEN-risk evidence; the strongest record uses Inverse variance weighted, OR = 1.899, P = 1.315e-06, FDR = 0.009056.” The direction label is **risk_increasing**: “Genetically proxied higher ORAI2 expression or eQTL proxy is associated with increased Pancreatic NENs risk.”

The effect size should not be interpreted as “a 90% increase per 1-unit change in *ORAI2* mRNA.” It is an odds ratio per genetically predicted expression unit defined by the instrument set. The CI is moderately wide (1.46–2.46), consistent with a substantial but not extreme signal.

### 2.3 Sensitivity and robustness

| Metric | Value | Interpretation |
|---|---:|---|
| Heterogeneity P | 0.9748 | No evidence of heterogeneity across instruments |
| Pleiotropy P (MR-Egger intercept) | 0.5786 | No evidence of directional horizontal pleiotropy |
| MR-PRESSO global P | 0.982 | No evidence of outlier-driven pleiotropy |

The NENIA robustness level is **strong**, and the report states “no major sensitivity warning was detected in the top record.” This is reassuring for the internal consistency of the MR analysis.

However, several caveats remain:

1. **Single-method FDR pass.** Only the IVW estimate has FDR = 0.009. The weighted mode, weighted median, MR-Egger and simple mode have FDR values of 0.24–0.75. Their nominal P-values are all < 0.05 and their ORs are all > 1.7, which is directionally concordant, but they do not individually survive multiple-testing correction in the exported table. IVW is the conventional primary method, so this does not invalidate the result, but it should not be described as “all methods are FDR-significant.”
2. **Instrument details are incomplete.** The exported table does not show the F-statistic, LD clumping threshold, eQTL tissue/cell type, or the exact expression unit. The dataset name suggests a pancreatic neuroendocrine eQTL context, but the instrument’s tissue specificity and whether the SNPs are *cis* or *trans* should be verified.
3. **Outcome definition.** `C3_PANCREAS_NEUROENDOCRINE_EXALLC` should be mapped to the exact FinnGen/GWAS Catalog endpoint, including case count, ICD/ICD-O codes, and whether benign, borderline, and malignant pancreatic NETs are combined.
4. **Sample overlap and ancestry.** The exposure and outcome sample sizes are large; the degree of sample overlap and the ancestry composition are not shown. Two-sample MR assumptions require non-overlapping or minimally overlapping samples.
5. **MR-PRESSO outlier-corrected estimate and leave-one-out results are not exported.** These would strengthen the sensitivity assessment.
6. **MR cannot establish causality.** The result is compatible with a causal effect of *ORAI2* expression on pancreatic NEN risk, but also with pleiotropy through a nearby gene, immune-mediated effects, or confounding by population structure. The exclusion-restriction assumption is particularly important for eQTL MR because an eQTL instrument may affect multiple genes in the locus.

### 2.4 What the result does and does not mean

**It does mean:** in this NENIA dataset, germline variants that proxy higher *ORAI2* expression are statistically associated with higher odds of pancreatic NENs, with consistent direction across MR estimators and no detected heterogeneity or directional pleiotropy.

**It does not mean:** *ORAI2* is proven to cause pancreatic NENs; *ORAI2* is a validated therapeutic target; or *ORAI2* expression in pancreatic neuroendocrine cells is the relevant mechanism. The cell-type and tissue context must be established independently.

---

## 3. Single-cell expression and tissue/cell-type context

### 3.1 Organ-level expression

| Organ | Average expression | Percent expressing | n cells | n samples | Scaled average |
|---|---:|---:|---:|---:|---:|
| **Stomach** | **0.2839** | 17.89 | 24,304 | 7 | 1.559 |
| Lung | 0.2199 | 22.35 | 37,335 | 15 | 0.117 |
| Pancreas | 0.1897 | 15.72 | 78,650 | 24 | −0.565 |
| Small intestine | 0.1655 | 10.60 | 66,145 | 30 | −1.111 |

The highest organ-level average is **stomach**, not pancreas. This is an important discordance with the pancreatic NEN endpoint. It may reflect the stomach’s high content of B cells/plasma cells and glandular cells, or genuine expression in gastric neuroendocrine cells. It does not directly demonstrate a pancreatic NEN-specific expression pattern.

### 3.2 Cell-type expression

Cell-type rows pool organs within the current filter; `dominant_organ` is the organ contributing the most cells of that type, not a filter.

| Cell type | Dominant organ | Average expression | Percent expressing | n cells | n samples | Scaled average |
|---|---|---|---:|---:|---:|---:|---:|
| **B cell** | small intestine | **0.7127** | 38.57 | 16,872 | 59 | 3.151 |
| Plasma cell | small intestine | 0.4553 | 32.35 | 4,238 | 50 | 1.625 |
| Dendritic cell | lung | 0.3102 | 30.30 | 165 | 31 | 0.765 |
| **Neuroendocrine cell** | pancreas | **0.2151** | 22.43 | 68,754 | 73 | 0.201 |
| Innate lymphoid cell | small intestine | 0.1830 | 9.76 | 164 | 30 | 0.010 |
| Endothelial cell | pancreas | 0.1704 | 12.88 | 14,508 | 65 | −0.064 |
| NK cell | pancreas | 0.1551 | 9.36 | 2,202 | 57 | −0.155 |
| Mast cell | pancreas | 0.1477 | 8.73 | 1,695 | 53 | −0.199 |
| Monocyte | pancreas | 0.1395 | 10.16 | 3,071 | 62 | −0.248 |
| Macrophage | pancreas | 0.1253 | 12.14 | 15,826 | 68 | −0.332 |
| CD4 T cell | small intestine | 0.1164 | 6.74 | 17,937 | 68 | −0.384 |
| CD8 T cell | pancreas | 0.1113 | 6.53 | 25,399 | 70 | −0.415 |
| Pericyte | pancreas | 0.0839 | 6.33 | 5,278 | 56 | −0.577 |
| Fibroblast | small intestine | 0.0743 | 5.78 | 8,669 | 64 | −0.634 |
| Acinar cell | pancreas | 0.0317 | 1.45 | 5,365 | 14 | −0.887 |
| Epithelial cell | small intestine | 0.0309 | 2.86 | 16,168 | 49 | −0.891 |
| Glial cell | small intestine | 0.0183 | 1.63 | 123 | 3 | −0.966 |

The dominant cell-type signal is in **B cells and plasma cells**, not neuroendocrine cells. This is consistent with the known immune function of *ORAI2* and with Human Protein Atlas annotations describing *ORAI2* as cell-type enhanced in B cells and plasma cells.

### 3.3 Organ-by-cell-type expression

| Organ | Cell type | Average expression | Percent expressing | n cells | n samples | Scaled average |
|---|---|---|---:|---:|---:|---:|---:|
| **Pancreas** | **B cell** | **0.7951** | 41.50 | 3,171 | 19 | 3.352 |
| Lung | B cell | 0.7528 | 37.28 | 287 | 12 | 3.116 |
| Stomach | B cell | 0.7273 | 38.82 | 5,744 | 7 | 2.973 |
| Small intestine | B cell | 0.6662 | 37.22 | 7,670 | 21 | 2.632 |
| Pancreas | Plasma cell | 0.5302 | 37.01 | 127 | 14 | 1.871 |
| Stomach | Plasma cell | 0.4765 | 35.12 | 1,028 | 7 | 1.571 |
| Small intestine | Plasma cell | 0.4457 | 31.26 | 3,074 | 25 | 1.399 |
| Stomach | Neuroendocrine cell | 0.2833 | 35.93 | 963 | 7 | 0.492 |
| Lung | Neuroendocrine cell | 0.2595 | 29.11 | 21,862 | 15 | 0.359 |
| **Pancreas** | **Neuroendocrine cell** | **0.2524** | **25.96** | **28,693** | **24** | **0.319** |
| Small intestine | Neuroendocrine cell | 0.0927 | 7.34 | 17,236 | 27 | −0.574 |

The highest organ–cell-type combination is **pancreas / B cell** (0.7951), followed by lung / B cell, stomach / B cell and small intestine / B cell. This is a general B-cell pattern rather than a pancreas-specific pattern. Pancreatic neuroendocrine cells express *ORAI2* at a moderate level (0.2524; 26.0% expressing; 28,693 cells from 24 samples), comparable to lung neuroendocrine cells (0.2595) and slightly below stomach neuroendocrine cells (0.2833). Small-intestine neuroendocrine cells have lower expression (0.0927; 7.34%).

### 3.4 Interpretation and caveats

1. **The strongest pancreatic signal is in B cells, not neuroendocrine cells.** Pancreatic B cells may be part of normal pancreatic immune populations, tertiary lymphoid structures, or tumour-associated immune infiltrates. The data do not establish that *ORAI2* is expressed in malignant pancreatic neuroendocrine cells.
2. **The dataset appears to be a normal/reference tissue atlas, not a pNET tumour atlas.** Expression in normal pancreatic B cells and normal islet neuroendocrine cells cannot be directly extrapolated to tumour cells.
3. **`n_samples` counts samples containing the cell type, not samples in which *ORAI2* is detected.** For example, B cells have n_samples = 59, meaning 59 samples contained B cells, not 59 samples with *ORAI2*-positive B cells.
4. **Cell-type rows pool organs.** The pooled neuroendocrine cell average (0.2151) combines pancreatic, lung, stomach and small-intestinal neuroendocrine cells. The organ-specific rows show that pancreatic and lung neuroendocrine cells are the main contributors.
5. **Expression localization is not causal evidence.** The single-cell data provide tissue and cell context only. They do not establish a mechanism, a cell of origin, or a therapeutic target.

---

## 4. Gene background and biological function

### 4.1 Gene and protein facts

| Property | Detail |
|---|---|
| Official symbol | *ORAI2* |
| Full name | ORAI calcium release-activated calcium modulator 2 |
| Aliases | C7orf19, CBCIP2, TMEM142B |
| Cytogenetic location | 7q22.1 |
| Protein | 254-amino-acid tetraspanning plasma membrane protein; CRAC channel subunit |
| Molecular function | Store-operated calcium channel activity; Ca²⁺ release-activated Ca²⁺ (CRAC) channel subunit |
| Key partners | ORAI1, ORAI3, STIM1, STIM2 |
| Core process | Store-operated Ca²⁺ entry (SOCE) |

### 4.2 Molecular function

*ORAI2* encodes a subunit of the CRAC channel, the main Ca²⁺ influx pathway in non-excitable cells. CRAC channels are hexameric complexes of ORAI proteins that open after depletion of endoplasmic reticulum Ca²⁺ stores. The ER Ca²⁺ sensor STIM1 undergoes conformational change, binds ORAI subunits, and opens the channel pore.

*ORAI2* is not simply a redundant copy of *ORAI1*. In mouse T cells, deletion of *Orai1* reduces SOCE, whereas deletion of *Orai2* increases SOCE. This is because ORAI2 forms heteromeric channels with ORAI1 and attenuates CRAC channel function. Combined deletion of *Orai1* and *Orai2* abolishes SOCE and severely impairs T cell function. Thus, ORAI2 can act as a **fine-tuner or negative modulator** of ORAI1-mediated Ca²⁺ entry, depending on the ORAI1:ORAI2 ratio and cell context.

ORAI2 channels also have distinct biophysical properties, including slower Ca²⁺-dependent inactivation than ORAI1. When ORAI2 is co-expressed with ORAI1, the resulting heteromeric channels can have altered inactivation kinetics and current amplitude.

### 4.3 Expression and physiology

- In mice, *Orai2* mRNA is high in brain, lung, spleen and small intestine, whereas *Orai1* is particularly high in immune cells.
- In humans, *ORAI2* is cell-type enhanced in B cells, plasma cells, endometrial ciliated cells, and glandular/luminal cells. Human Protein Atlas single-cell data also indicate expression in pancreatic islets.
- *ORAI2* is involved in T cell-mediated immunity, T follicular helper cell and germinal-centre B cell responses, mast cell secretion, neuronal Ca²⁺ signalling, and apoptosis in some contexts.
- In B cells, SOCE is a major Ca²⁺ influx pathway downstream of B cell receptor activation and is required for B cell activation, proliferation and differentiation. ORAI1 is the dominant pore subunit in B cells, but ORAI2 may modulate the amplitude and kinetics of the response.

### 4.4 Disease associations

- **Immunodeficiency:** ORAI1 mutations cause severe combined immunodeficiency; ORAI2 variants are not a major monogenic immunodeficiency cause, but ORAI2 modulates immune responses in mice.
- **Cancer:** *ORAI2* is dysregulated in multiple cancers and has context-dependent roles. It can promote tumorigenicity and metastasis in gastric cancer, and high expression is associated with poor prognosis in glioblastoma. In other lineages, pan-cancer analyses suggest possible tumour-suppressor-like behaviour.
- **Neuroendocrine tumours:** *ORAI2* is highly expressed in pheochromocytoma/paraganglioma TCGA data and is present in GEP-NET cell lines, but direct functional evidence is sparse.

---

## 5. Previous evidence linking *ORAI2* to NEN, neuroendocrine tumours, or small-cell lung cancer

### 5.1 Direct NEN/NET evidence

| Evidence | System | Finding | Strength and limitation |
|---|---|---|---|
| Arunachalam et al., 2010 | Human GEP-NET/carcinoid cell lines (BON, H727, CNDT2.5, HC45, HC49) | STIM1 and ORAI1–3 transcripts are expressed; SOCE is functional and can be activated by neurotransmitters; SOCE inhibitors reduce Ca²⁺ entry | Direct evidence that the ORAI/STIM pathway is present in GEP-NET cells, but *ORAI2* is not the dominant isoform. No *ORAI2*-specific perturbation. |
| Same study, RT-PCR profiling | Carcinoid cell lines | Relative ORAI expression: **ORAI3 > ORAI1 > ORAI2** | *ORAI2* is expressed at lower levels than the other ORAI isoforms in these models. |
| Fiorio Pla & Gkika, 2020 | Review of Ca²⁺ channels in NETs | ORAI2 and ORAI3 do not mediate SOCE efficiently as homotetramers but can do so in heteromeric channels, particularly in neurons where ORAI2 may be the main candidate | Supports a plausible role for ORAI2 in neuroendocrine/neuronal Ca²⁺ signalling, but it is a review-level inference, not NEN-specific functional data. |
| Yuan et al., 2019 | TCGA pan-cancer expression | *ORAI2* is among the highest-expressed genes in pheochromocytoma/paraganglioma (PCPG), along with GBM, DLBCL, AML and thyroid carcinoma | Direct expression evidence in a neuroendocrine tumour type, but bioinformatic and not validated at protein level or by functional assay. |
| CAN-IMMUNE database | Neuroendocrine tumour mutation data | *ORAI2* mutation frequency 0/154 in neuroendocrine tumours | Suggests *ORAI2* is not a common somatic driver in NETs; the NENIA MR signal is therefore likely germline regulatory rather than somatic. |

**Key gap:** No published study was identified that directly manipulates *ORAI2* in pancreatic NEN cells, measures its effect on pNET proliferation, secretion or metastasis, or tests *ORAI2* protein in pNET tissue. The direct NEN evidence is therefore **expression- and pathway-level only**.

### 5.2 Small-cell lung cancer (SCLC)

No direct *ORAI2*-specific SCLC study was identified. The available lung-cancer evidence is broader:

- *ORAI2* is expressed in lung neuroendocrine cells in the single-cell data (average 0.2595; 29.1% expressing; 21,862 cells).
- *ORAI2* is highly expressed in lung B cells (0.7528), which may reflect immune context.
- Human Protein Atlas and Q-omics annotations suggest *ORAI2* protein may be a favourable prognostic marker in lung squamous cell carcinoma and lung adenocarcinoma, but these are non-small-cell lung cancers, not SCLC.
- *ORAI3*, rather than *ORAI2*, has been more strongly implicated in lung cancer aggressiveness in some studies.

**Conclusion:** There is no direct evidence that *ORAI2* plays a functional role in SCLC. Any SCLC hypothesis would be speculative and should be labelled as such.

### 5.3 Related-cancer evidence

| Cancer | Finding | Relevance to NEN |
|---|---|---|
| **Gastric cancer** | *ORAI2* is upregulated in lymph-node metastases, promotes proliferation, migration, tumorigenicity and metastasis via PI3K/Akt and FAK/MAPK-dependent focal adhesion disassembly; high *ORAI2* correlates with poor differentiation, invasion, lymph-node metastasis and worse prognosis | Strong functional evidence for an oncogenic role in a gastrointestinal cancer. Gastric NENs are a NEN subtype, but this is not direct pNET evidence. |
| **Glioblastoma** | *ORAI2* is upregulated in classical and mesenchymal subtypes; high expression is associated with shorter overall survival; *ORAI2* promotes self-renewal, apoptosis resistance and EMT-like phenotypes via JNK | Demonstrates that *ORAI2* can be oncogenic and prognostically adverse in a solid tumour, but lineage is unrelated to NEN. |
| **Pan-cancer TCGA** | *ORAI2* is downregulated in kidney chromophobe and pancreatic adenocarcinoma; exhibits higher mutation rates and copy-number gains in multiple cancers; negatively correlated with CD8⁺ T cell infiltration; possible tumour-suppressor role in certain contexts | Highlights context dependence. The pancreatic adenocarcinoma finding is not pNET, and “pan-cancer” here is external TCGA, not NENIA pan-cancer. |
| **Pancreatic adenocarcinoma (HPA)** | *ORAI2* is annotated as a favourable prognostic marker in pancreatic cancer | Different disease and different endpoint (prognosis vs NEN risk). Does not contradict the NENIA MR result, but cautions against assuming a uniform oncogenic direction. |
| **Colorectal cancer** | *ORAI2* is downregulated in proximal tumours; not prognostic in COAD | Further evidence of context-dependent expression. |

---

## 6. Cautious mechanism hypotheses if direct NEN evidence is absent

The following are **hypotheses**, not established mechanisms. They are ordered roughly by plausibility and by how directly they can be tested in NEN models.

### H1. ORAI2 alters CRAC/SOCE composition and Ca²⁺ dynamics in neuroendocrine cells

**Rationale:** *ORAI2* is expressed in pancreatic, lung and stomach neuroendocrine cells. ORAI2 forms heteromeric channels with ORAI1 and can attenuate CRAC channel function. Changing the ORAI1:ORAI2 ratio could alter the amplitude, duration and inactivation kinetics of SOCE, which in turn affects NFAT/calcineurin signalling, secretion and proliferation.

**Evidence strength:** Moderate for expression and channel biochemistry; absent for NEN function.

**Predicted direction:** Context-dependent. Higher *ORAI2* could reduce net SOCE in cells where ORAI1 is limiting, or could contribute to SOCE in cells where ORAI2-containing heteromers are the main channel. This ambiguity is important: the MR direction “higher expression → higher risk” does not necessarily mean “more Ca²⁺ entry → more tumour growth.”

**Test:** Fura-2 or patch-clamp measurement of SOCE in BON-1, QGP-1, NT-3 or P-STS cells after *ORAI2* knockout, knockdown or overexpression; manipulate ORAI1:ORAI2 ratio; measure NFAT reporter activity.

### H2. ORAI2 promotes PI3K/Akt and FAK/MAPK signalling

**Rationale:** In gastric cancer, *ORAI2* promotes tumorigenicity and metastasis through PI3K/Akt activation and FAK-mediated MAPK/ERK activation, leading to focal adhesion disassembly and migration. If a similar axis operates in NEN cells, higher *ORAI2* could promote survival, invasion or metastasis.

**Evidence strength:** Direct in gastric cancer; extrapolated to NEN.

**Predicted direction:** Higher *ORAI2* → increased p-Akt, p-ERK, migration and invasion.

**Test:** Phospho-Akt, phospho-ERK and phospho-FAK immunoblotting in pNET cell lines after *ORAI2* perturbation; transwell migration and invasion assays; PI3K or MEK inhibitors as rescue controls.

### H3. ORAI2 modulates hormone/amine secretion

**Rationale:** Ca²⁺ entry is a central trigger for secretory granule exocytosis in neuroendocrine cells. *ORAI2* is expressed in neuroendocrine cells and has been implicated in secretory regulation in other systems. Altered ORAI2-containing CRAC channels could change the magnitude or kinetics of the Ca²⁺ signal that drives secretion.

**Evidence strength:** Weak-to-moderate; general physiology plus expression data, but no NEN-specific secretion data.

**Predicted direction:** Higher *ORAI2* → altered chromogranin A, serotonin, insulin or other hormone release, depending on the cell type.

**Test:** Measure chromogranin A, serotonin, insulin or somatostatin release in pNET cell lines after *ORAI2* knockout/overexpression; combine with Ca²⁺ imaging and secretory granule markers.

### H4. ORAI2 dampens anti-tumour immunity

**Rationale:** *ORAI2* is highly expressed in B cells and plasma cells, and it negatively regulates SOCE in T cells. If higher *ORAI2* attenuates Ca²⁺ signalling in lymphocytes, it could impair T cell activation, germinal-centre B cell responses or antibody production, thereby weakening anti-tumour immunity. This would provide an immune-mediated explanation for the risk-increasing MR direction.

**Evidence strength:** Weak and speculative. The B-cell expression is robust, but there is no NEN-specific immune functional data.

**Predicted direction:** Higher *ORAI2* → reduced T cell/B cell activation → impaired tumour immune surveillance → higher NEN risk.

**Test:** Co-culture of pNET cells with autologous or allogeneic T cells/B cells; syngeneic mouse models with *Orai2* deletion in haematopoietic vs epithelial compartments; immune profiling of *Orai2* knockout tumours.

### H5. ORAI2 modulates apoptosis and cell death

**Rationale:** SOCE and ORAI2 have been implicated in Ca²⁺ overload, caspase-3 activation and apoptosis in some contexts, particularly neurons. In tumours, the balance between Ca²⁺-mediated survival signalling and Ca²⁺-mediated death signalling is context-dependent. *ORAI2* could therefore be pro-apoptotic in some cells and pro-survival in others.

**Evidence strength:** Weak-to-moderate and highly context-dependent.

**Predicted direction:** Biphasic; depends on ORAI1/ORAI2 ratio, STIM1 levels and cellular stress.

**Test:** Apoptosis assays (annexin V/PI, caspase-3/7) in pNET cells after *ORAI2* perturbation under basal and stressed conditions; Ca²⁺ overload experiments.

### H6. ORAI2 is a marker of a susceptible neuroendocrine cell state rather than a driver

**Rationale:** *ORAI2* is highly expressed in PCPG and neuroendocrine cells, but it is not commonly mutated in NETs (0/154 in one database). The MR signal could reflect germline regulatory variation that marks a susceptible cell state, or it could tag a nearby causal gene rather than *ORAI2* itself.

**Evidence strength:** Moderate for the absence of somatic mutations; speculative for the marker hypothesis.

**Predicted direction:** Association without a direct functional effect on tumour initiation.

**Test:** Colocalization and fine-mapping of the *ORAI2* eQTL with pNET risk; conditional analysis of nearby genes; CRISPR interference at the *ORAI2* promoter vs other genes in the locus.

### 6.1 The direction paradox

The MR result says “higher genetically proxied *ORAI2* expression → higher pancreatic NEN risk.” But the cell-biology literature says ORAI2 can **attenuate** SOCE in lymphocytes. These are not necessarily contradictory:

- In tumour cells, ORAI2 may promote PI3K/Akt and FAK/MAPK signalling, favouring growth and invasion.
- In immune cells, ORAI2 may dampen SOCE, reducing anti-tumour immunity.
- The eQTL instrument may act primarily in a specific tissue or cell type, not uniformly across all cells.
- The causal variant may affect a nearby gene, or the eQTL may be tagging a broader regulatory haplotype.

Therefore, the MR direction should not be mechanistically interpreted as “more calcium entry is bad.” The relevant cell type and the ORAI1:ORAI2 ratio must be determined experimentally.

---

## 7. Research directions and validation ideas

| Priority | Question | Design | Readout | Key caveat |
|---|---|---|---|---|
| **1** | Is the MR signal reproducible? | Independent pNET/GEP-NET GWAS; two-sample MR in different ancestries; sex-stratified analysis | OR, 95% CI, P, FDR | Case definition, sample overlap, winner’s curse |
| **2** | Is the signal colocalized with *ORAI2* expression? | Colocalization with pancreas eQTL (GTEx pancreas, eQTL Catalogue); SMR/HEIDI; fine-mapping | Posterior probability of a shared causal variant; conditional P-values | Power, LD, tissue match |
| **3** | Is the eQTL specific to *ORAI2*? | Cis-window analysis; conditional analysis of nearby genes; CRISPRi at the *ORAI2* promoter | Whether the risk variant affects *ORAI2* specifically | Regulatory complexity of the locus |
| **4** | Is *ORAI2* expressed in malignant pancreatic NE cells? | pNET scRNA-seq with CNV inference; spatial transcriptomics; IHC/IF on pNET tissue microarrays | *ORAI2* in malignant vs non-malignant NE cells; co-staining with synaptophysin, chromogranin A, INSM1, Ki-67, SSTR2A | Normal reference vs tumour; antibody specificity |
| **5** | Does *ORAI2* change pNET cell behaviour? | CRISPRi/knockout and overexpression in BON-1, QGP-1, NT-3, P-STS cells | SOCE (Fura-2/patch clamp), proliferation, apoptosis, migration/invasion, hormone secretion | Cell-line fidelity; redundancy with ORAI1/ORAI3 |
| **6** | Which pathway mediates the effect? | Phospho-proteomics; PI3K, MEK, FAK and calcineurin/NFAT inhibitors; rescue experiments | p-Akt, p-ERK, p-FAK, NFAT reporter, caspase-3/7 | Pathway redundancy; off-target inhibitor effects |
| **7** | Does *ORAI2* affect the immune microenvironment? | Co-culture with T/B cells; syngeneic models; *Orai2* deletion in haematopoietic vs epithelial compartments | T cell activation, B cell differentiation, tumour growth | Mouse–human differences; immune context |
| **8** | Is *ORAI2* a clinical biomarker? | TMA IHC; association with grade, stage, metastasis, SSTR2, response to everolimus/sunitinib/PRRT | PFS, OS, treatment response | Retrospective bias; confounding by treatment era |
| **9** | Does pharmacological ORAI inhibition affect pNET cells? | ORAI inhibitors (2-APB, Synta66, CM4620/Auxora, JPIII) in pNET cell lines and organoids | SOCE, viability, secretion | Isoform selectivity is poor; interpret with genetic controls |

### 7.1 Additional methodological recommendations

- **Use negative-control genes.** Test *ORAI1*, *ORAI3* and *STIM1* in the same MR and colocalization framework to determine whether the signal is specific to *ORAI2*.
- **Check instrument strength.** Report F-statistics and the variance explained by the 29 SNPs. Weak instruments can bias MR estimates.
- **Perform Steiger filtering.** Confirm that the instruments explain more variance in *ORAI2* expression than in the outcome.
- **Use bidirectional MR.** Test whether pancreatic NEN liability affects *ORAI2* expression, although reverse causation is less likely for a germline eQTL.
- **Consider multivariable MR.** Adjust for body mass index, type 2 diabetes, alcohol intake and smoking, which are potential confounders of NEN risk and may also affect *ORAI2* expression.
- **Use single-cell eQTL data if available.** Determine whether the *ORAI2* eQTL acts in neuroendocrine cells, B cells or other pancreatic cell types.
- **Validate antibodies.** *ORAI2* antibodies can cross-react with ORAI1/ORAI3; use knockout cell pellets as negative controls for IHC/IF.

---

## 8. References or verification targets

### 8.1 Peer-reviewed references

1. **Vaeth M, Yang J, Yamashita M, et al.** ORAI2 modulates store-operated calcium entry and T cell-mediated immunity. *Nature Communications*. 2017;8:14714. doi:10.1038/ncomms14714. PMID: 28294127.  
   *Supports:* ORAI2 as a negative modulator of ORAI1-mediated SOCE; ORAI1/ORAI2 heteromeric channels; T cell immunity; ORAI2 expression in brain, lung, spleen and small intestine.

2. **Wu S, Chen M, Huang J, et al.** ORAI2 Promotes Gastric Cancer Tumorigenicity and Metastasis through PI3K/Akt Signaling and MAPK-Dependent Focal Adhesion Disassembly. *Cancer Research*. 2021;81(4):986–1000. doi:10.1158/0008-5472.CAN-20-0049. PMID: 33310726.  
   *Supports:* ORAI2 oncogenic function in gastric cancer; PI3K/Akt and FAK/MAPK mechanisms; poor-prognosis association.

3. **Arunachalam S, Zhelay T, Giovannucci DR.** Molecular and functional characterization of non voltage-operated Ca²⁺ entry in gastrointestinal neuroendocrine tumor cells. *International Journal of Physiology, Pathophysiology and Pharmacology*. 2010;2(2):125–136. PMID: 21383891; PMCID: PMC3047263.  
   *Supports:* ORAI1–3 and STIM1 expression in GEP-NET/carcinoid cell lines; functional SOCE; ORAI3 > ORAI1 > ORAI2 expression pattern.

4. **Fiorio Pla A, Gkika D.** Ca²⁺ Channel Toolkit in Neuroendocrine Tumors. *Neuroendocrinology*. 2020;110(1–2):147–154. doi:10.1159/000501397. PMID: 31177261.  
   *Supports:* Review of Ca²⁺ channel families in NETs; ORAI2/ORAI3 heteromeric SOCE and neuronal relevance.

5. **Yuan F, Yi L, Hai L, et al.** Identification of Key Pathways and Genes in the Orai2 Mediated Classical and Mesenchymal Subtype of Glioblastoma by Bioinformatic Analyses. *Disease Markers*. 2019;2019:7049294. doi:10.1155/2019/7049294. PMID: 31772693.  
   *Supports:* High *ORAI2* expression in PCPG among TCGA tumours; *ORAI2* association with GBM classical/mesenchymal subtypes, JNK pathway and poor prognosis.

6. **Wu ZB, Zhang WS, Ren DY, Li X.** Pan-cancer analysis of ORAI family proteins and their genomic alterations. *Medical Data Mining*. 2024;7(4):26. doi:10.53388/MDM202407026.  
   *Supports:* Pan-cancer expression, mutation, copy-number and immune-infiltration analysis of ORAI family members; context-dependent *ORAI2* behaviour.

7. **OMIM 610929.** ORAI calcium release-activated calcium modulator 2; *ORAI2*. Cytogenetic location 7q22.1. https://omim.org/entry/610929.  
   *Supports:* Gene identity and chromosomal location.

### 8.2 Database and verification targets

8. **Human Protein Atlas.** *ORAI2* (ENSG00000160991). https://www.proteinatlas.org/ENSG00000160991-ORAI2.  
   *Used for:* cell-type enhanced expression (B cells, plasma cells), pancreatic islet expression, cancer prognostic annotations. **Verify** the specific normal-tissue and cancer annotations directly on the HPA page.

9. **CAN-IMMUNE ORAI2 cancer mutation database.** https://canelib.erc.monash.edu/genes/ORAI2.  
   *Used for:* 0/154 *ORAI2* mutations in neuroendocrine tumours. **Verify** the cohort composition and mutation-calling pipeline.

10. **Zhelay T, Arunachalam S, Giovannucci DR.** Voltage-operated and non-voltage-operated Ca²⁺ entry pathways in gastroenteropancreatic neuroendocrine tumor cell lines. In: *Neurophysiology* 2020;285–292.  
    *Used for:* ORAI3 > ORAI1 > ORAI2 expression in carcinoid cell lines. **Verify** the primary data and whether the transcript levels are quantitative.

11. **NENIA v1.0 temporary query result.** Query `eqtl_single_cell:orai2:205d7938f13f`, generated 2026-12-06, expires 2026-12-07.  
    *Used for:* local MR estimates, sensitivity metrics, and single-cell expression tables. This is a temporary query result, not a persistent database record. Re-query before citing in a manuscript.

### 8.3 Verification notes

- The outcome label `C3_PANCREAS_NEUROENDOCRINE_EXALLC` should be mapped to the exact FinnGen/GWAS Catalog endpoint, including case count, diagnostic codes, and whether benign/borderline/malignant pancreatic NETs are combined.
- The eQTL instrument tissue, cell type, expression unit and F-statistics are not shown in the exported table and should be obtained from the source dataset.
- The single-cell dataset appears to be a normal/reference tissue atlas; its tissue source, donor count and whether tumour samples are included should be confirmed.
- No direct functional study of *ORAI2* in pancreatic NENs, and no *ORAI2*-specific SCLC study, was identified in this search. If such studies exist, they should be added and evaluated before mechanistic conclusions are drawn.

---

**Final caution.** The NENIA eQTL-MR result is a statistical association signal linking genetically proxied *ORAI2* expression to pancreatic NEN risk. It is not proof of causality, not a validated mechanism, and not a clinical biomarker. The single-cell data place *ORAI2* most prominently in B cells and plasma cells and moderately in neuroendocrine cells, which should guide—but not substitute for—functional experiments in NEN models.