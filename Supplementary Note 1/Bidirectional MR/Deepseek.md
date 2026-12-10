# NENIA Bidirectional MR Biomedical Exploration Report

**Trait scope:** `GCST004746_Lung_cancer`  
**NEN endpoint:** Small-cell lung cancer  
**Module:** Bidirectional MR  
**Database/release:** NENIA v1.0  
**Query ID:** `bidirectional_mr:smoking-dependency:eb3a290c3c0e`  
**Generated at:** 2026-12-06T13:54:49+00:00  
**Document type:** Temporary AI-readable query report, not a persistent database record

> **Evidence boundary.** All results below are Mendelian randomization (MR) association estimates. MR cannot by itself establish causality, a disease mechanism, clinical actionability, or a treatment effect. OR directions are interpretable only within the exposure–outcome pair recorded for that row. The report does not summarize the full NENIA Bidirectional MR database table.

---

## 1. Executive summary

- The current Bidirectional MR query returned **5,523 clinical-feature association records** for `GCST004746_Lung_cancer` and the NEN endpoint **Small-cell lung cancer**.
- **27 records** met **FDR < 0.05** and are reported with complete MR statistics below. The export states that all 27 FDR-significant records are included; no FDR < 0.05 record was omitted from this file.
- The strongest record is **Smoking dependency → Small-cell lung cancer**: Wald ratio, 1 SNP, beta = 1.689, **OR = 5.415 (95% CI 3.800–7.718)**, **P = 9.13 × 10⁻²¹**, **FDR = 5.04 × 10⁻¹⁷**. The direction is risk-increasing, but robustness is **limited** because the estimate is based on a single instrument and no heterogeneity/pleiotropy statistics are available for that row.
- Additional FDR-significant signals involve **COPD and other respiratory/pleural diseases**, **NSCLC histologies and broad lung-cancer definitions**, **ever smoking**, **BMI**, **bullous disorders**, **temporal arteritis**, **necrotizing vasculopathy**, **bladder cancer**, and **acute/subacute iridocyclitis**.
- The top association in the **opposite analysis direction** is **NEN/SCLC → NSCLC squamous** (IVW, 2 SNPs, OR = 2.479, FDR = 1.68 × 10⁻¹⁶). This is a **different exposure–outcome pair** from Smoking dependency → SCLC, so it must not be called reverse-direction evidence for the smoking–SCLC record.
- Many FDR-significant rows have **1–6 instruments** and wide confidence intervals. The overall robustness of the strongest conclusion is **limited**.
- No FDR-significant record establishes a **risk factor** or **protective factor** for SCLC. The only FDR-significant OR < 1 record is **NEN/SCLC → acute/subacute iridocyclitis** (OR = 0.830), which means higher genetically proxied SCLC liability is associated with lower odds of that ocular outcome — **not** that SCLC is protective.
- Nominally significant records are listed separately. They are **not** established risk or protective factors for the NEN endpoint. The nominal OR > 1 and OR < 1 lists each contain at most 20 records and are **not the full nominal set**; the full results are on the NENIA platform.

---

## 2. NENIA FDR < 0.05 results

### 2.1 Complete MR results for the 27 FDR < 0.05 records

The table is sorted by FDR. “Trait → NEN” means the clinical feature is the exposure and SCLC is the outcome. “NEN → Trait” means the NEN/SCLC sample is the exposure and the named clinical feature is the outcome.

| # | Clinical feature | Direction | Method | nSNP | Beta (SE) | OR (95% CI) | P | FDR | Heterogeneity P | Pleiotropy P | MR-PRESSO P | n exposure / outcome |
|---:|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | Smoking dependency | Trait → NEN | Wald ratio | 1 | 1.689 (0.181) | **5.415 (3.800–7.718)** | 9.13e-21 | 5.04e-17 | NA | NA | NA | 498,623 / 24,108 |
| 2 | NSCLC, squamous, excluding all cancers | NEN → Trait | Inverse variance weighted | 2 | 0.908 (0.0993) | **2.479 (2.040–3.011)** | 6.10e-20 | 1.68e-16 | 0.375 | NA | NA | 24,108 / 380,647 |
| 3 | NSCLC, squamous, excluding all cancers | Trait → NEN | Wald ratio | 1 | 0.929 (0.103) | **2.533 (2.070–3.099)** | 1.72e-19 | 2.38e-16 | NA | NA | NA | 380,647 / 24,108 |
| 4 | Other diseases of the respiratory system | Trait → NEN | Wald ratio | 1 | 2.894 (0.320) | **18.062 (9.638–33.851)** | 1.72e-19 | 2.38e-16 | NA | NA | NA | 500,348 / 24,108 |
| 5 | NSCLC, adenocarcinoma, excluding all cancers | Trait → NEN | Wald ratio | 1 | 1.045 (0.117) | **2.844 (2.260–3.579)** | 5.25e-19 | 5.80e-16 | NA | NA | NA | 380,968 / 24,108 |
| 6 | Other diseases of pleura | Trait → NEN | Wald ratio | 1 | 3.427 (0.437) | **30.771 (13.062–72.489)** | 4.57e-15 | 3.71e-12 | NA | NA | NA | 500,348 / 24,108 |
| 7 | Pneumothorax | Trait → NEN | Wald ratio | 1 | 1.382 (0.176) | **3.984 (2.819–5.631)** | 4.70e-15 | 3.71e-12 | NA | NA | NA | 482,368 / 24,108 |
| 8 | Malignant neoplasm of bronchus and lung, excluding all cancers | NEN → Trait | Inverse variance weighted | 2 | 0.701 (0.107) | **2.016 (1.634–2.488)** | 6.11e-11 | 4.22e-08 | 0.0209 | NA | NA | 24,108 / 388,388 |
| 9 | Malignant neoplasm of bronchus and lung, excluding all cancers | Trait → NEN | Weighted median | 5 | 0.987 (0.153) | **2.683 (1.989–3.619)** | 1.03e-10 | 6.30e-08 | 0.0106 | 0.959 | 0.187 | 388,388 / 24,108 |
| 10 | Small cell lung cancer, excluding all cancers | NEN → Trait | Inverse variance weighted | 2 | 0.856 (0.139) | **2.353 (1.793–3.087)** | 6.51e-10 | 3.59e-07 | 0.459 | NA | NA | 24,108 / 379,658 |
| 11 | NSCLC, excluding all cancers | NEN → Trait | Inverse variance weighted | 2 | 0.746 (0.126) | **2.109 (1.647–2.701)** | 3.30e-09 | 1.66e-06 | 0.0235 | NA | NA | 24,108 / 385,195 |
| 12 | NSCLC, excluding all cancers | Trait → NEN | Weighted median | 6 | 0.887 (0.163) | **2.428 (1.763–3.346)** | 5.73e-08 | 2.64e-05 | 0.000604 | 0.737 | 0.06 | 385,195 / 24,108 |
| 13 | Ever smoker | Trait → NEN | Inverse variance weighted | 63 | 0.657 (0.123) | **1.930 (1.518–2.454)** | 8.14e-08 | 3.46e-05 | 0.185 | 0.252 | 0.206 | 295,764 / 24,108 |
| 14 | Malignant neoplasm of bronchus and lung, excluding all cancers | Trait → NEN | Inverse variance weighted | 5 | 0.955 (0.190) | **2.598 (1.792–3.768)** | 4.78e-07 | 1.88e-04 | 0.0106 | 0.959 | 0.187 | 388,388 / 24,108 |
| 15 | Bullous disorders | Trait → NEN | Inverse variance weighted | 4 | 0.201 (0.0421) | **1.222 (1.126–1.327)** | 1.80e-06 | 6.54e-04 | 0.537 | 0.364 | 0.517 | 500,348 / 24,108 |
| 16 | COPD | Trait → NEN | Weighted mode | 21 | 1.250 (0.189) | **3.492 (2.412–5.056)** | 1.90e-06 | 6.54e-04 | 4.39e-10 | 1.86e-04 | <0.001 | 433,208 / 24,108 |
| 17 | Early onset COPD | Trait → NEN | Weighted median | 6 | 1.105 (0.242) | **3.020 (1.881–4.848)** | 4.75e-06 | 1.54e-03 | 1.01e-10 | 0.153 | 0.002 | 486,813 / 24,108 |
| 18 | COPD | Trait → NEN | MR Egger | 21 | 1.746 (0.291) | **5.729 (3.239–10.134)** | 9.01e-06 | 2.76e-03 | 4.39e-10 | 1.86e-04 | <0.001 | 433,208 / 24,108 |
| 19 | Malignant neoplasm of bladder, excluding all cancers | NEN → Trait | Inverse variance weighted | 2 | 0.296 (0.0670) | **1.344 (1.179–1.533)** | 1.00e-05 | 2.78e-03 | 0.354 | NA | NA | 24,108 / 383,601 |
| 20 | Later onset COPD | Trait → NEN | Weighted median | 6 | 1.149 (0.260) | **3.155 (1.894–5.253)** | 1.01e-05 | 2.78e-03 | 1.46e-07 | 0.0827 | 0.013 | 229,120 / 24,108 |
| 21 | Bullous disorders | Trait → NEN | Weighted median | 4 | 0.202 (0.0476) | **1.224 (1.115–1.344)** | 2.16e-05 | 5.68e-03 | 0.537 | 0.364 | 0.517 | 500,348 / 24,108 |
| 22 | NSCLC, excluding all cancers | Trait → NEN | Inverse variance weighted | 6 | 0.760 (0.185) | **2.138 (1.487–3.076)** | 4.18e-05 | 1.01e-02 | 0.000604 | 0.737 | 0.06 | 385,195 / 24,108 |
| 23 | Other necrotizing vasculopathies | Trait → NEN | Wald ratio | 1 | 0.704 (0.172) | **2.021 (1.442–2.832)** | 4.38e-05 | 1.01e-02 | NA | NA | NA | 376,567 / 24,108 |
| 24 | Temporal arteritis | Trait → NEN | Wald ratio | 1 | 0.529 (0.129) | **1.697 (1.317–2.186)** | 4.38e-05 | 1.01e-02 | NA | NA | NA | 485,485 / 24,108 |
| 25 | Body-mass index, inverse-rank normalized | Trait → NEN | Inverse variance weighted | 325 | 0.444 (0.111) | **1.559 (1.255–1.937)** | 5.88e-05 | 1.30e-02 | 0.132 | 0.780 | 0.11 | 500,348 / 24,108 |
| 26 | NSCLC, adenocarcinoma, excluding all cancers | NEN → Trait | Inverse variance weighted | 2 | 0.777 (0.202) | **2.174 (1.463–3.231)** | 1.23e-04 | 2.62e-02 | 0.0356 | NA | NA | 24,108 / 380,968 |
| 27 | Acute and subacute iridocyclitis | NEN → Trait | Inverse variance weighted | 2 | −0.187 (0.0507) | **0.830 (0.751–0.916)** | 2.29e-04 | 4.68e-02 | 0.535 | NA | NA | 24,108 / 481,429 |

**Table notes**

- “NA” means the statistic was not available in the compact export.
- Row 10 uses an SCLC outcome definition closely related to the NEN endpoint. It should be treated as a same-disease consistency check, not as an independent causal effect.
- Rows involving broad lung-cancer labels and NSCLC categories may share cases, controls, or genetic architecture with the NEN endpoint. Their estimates should not be interpreted as independent causal effects without external replication and overlap diagnostics.

---

### 2.2 Nominally significant MR records: P < 0.05 but FDR ≥ 0.05

The export contains **231 nominally significant records**. For each feature and analysis direction, only the MR method with the **smallest P** is retained. The OR > 1 list contains 20 of **123** nominally significant records; the OR < 1 list contains 20 of **108**. These lists are **not the full nominal set**. Complete results are on the NENIA platform.

> These nominal records are **not established risk or protective factors** for the NEN endpoint. They are listed by readable feature name and analysis direction only. The method shown is the smallest-P method for that feature and direction.

#### 2.2.1 Trait → NEN, OR > 1

Higher genetically proxied trait is associated with higher odds of SCLC in the recorded analysis.

| Readable feature | Method (smallest P) | Direction |
|---|---|---|
| EVER_SMOKER | Weighted median | Trait → NEN |
| Non-small cell lung cancer, excluding all cancers (controls excluding all cancers) | Weighted mode | Trait → NEN |
| Early onset COPD | Weighted mode | Trait → NEN |
| Weight, inverse-rank normalized | Inverse variance weighted | Trait → NEN |
| Later onset COPD | Weighted mode | Trait → NEN |
| COPD | Weighted median | Trait → NEN |
| CURRENT_SMOKER | Weighted median | Trait → NEN |
| Pain (limb, back, neck, head abdominally) | Inverse variance weighted | Trait → NEN |
| Malignant neoplasm of bronchus and lung, excluding all cancers (controls excluding all cancers) | Weighted mode | Trait → NEN |
| Tobacco use | Wald ratio | Trait → NEN |
| Glaucoma, exfoliation | Weighted median | Trait → NEN |

#### 2.2.2 NEN → Trait, OR > 1

Higher genetically proxied NEN/SCLC liability is associated with higher odds of the named trait outcome. This is **not** evidence that the trait is a risk factor for SCLC.

| Readable feature | Method (smallest P) | Direction |
|---|---|---|
| Cluster headache, wide | Inverse variance weighted | NEN → Trait |
| Other diseases of blood and blood-forming organs, wide | Inverse variance weighted | NEN → Trait |
| Benign neoplasm: Bronchus and lung | Inverse variance weighted | NEN → Trait |
| Noninfective disorders of pinna | Inverse variance weighted | NEN → Trait |
| Unspecified chronic bronchitis | Inverse variance weighted | NEN → Trait |
| Carcinoma in situ of skin (controls excluding all cancers) | Inverse variance weighted | NEN → Trait |
| Cluster headache, strict, including avohilmo | Inverse variance weighted | NEN → Trait |
| Adrenogenital disorders | Inverse variance weighted | NEN → Trait |
| Respiratory tuberculosis | Inverse variance weighted | NEN → Trait |

#### 2.2.3 Trait → NEN, OR < 1

Higher genetically proxied trait is associated with lower odds of SCLC in the recorded analysis. These are nominal only and do not establish protection against SCLC.

| Readable feature | Method (smallest P) | Direction |
|---|---|---|
| Vascular dementia (undefined) | Inverse variance weighted | Trait → NEN |
| Alzheimer’s disease (Atypical or mixed) (more control exclusions) | Inverse variance weighted | Trait → NEN |
| Dementia due to Parkinson’s disease (more control exclusions) | Inverse variance weighted | Trait → NEN |
| Any dementia (more control exclusions) | Weighted median | Trait → NEN |
| Alzheimer disease | Weighted median | Trait → NEN |
| Alzheimer’s disease, wide definition | Weighted median | Trait → NEN |

#### 2.2.4 NEN → Trait, OR < 1

Higher genetically proxied NEN/SCLC liability is associated with lower odds of the named trait outcome. This is **not** evidence that SCLC is protective against that trait, nor that the trait protects against SCLC.

| Readable feature | Method (smallest P) | Direction |
|---|---|---|
| Iridocyclitis | Inverse variance weighted | NEN → Trait |
| Anterior Iridocyclitis | Inverse variance weighted | NEN → Trait |
| Hypertrophy of breast in women and men | Inverse variance weighted | NEN → Trait |
| Motor neuron disease | Inverse variance weighted | NEN → Trait |
| Hypertrophy of breast | Inverse variance weighted | NEN → Trait |
| Polyarthropathies | Inverse variance weighted | NEN → Trait |
| Codeine or tramadol medication | Inverse variance weighted | NEN → Trait |
| Gonarthrosis, primary, with knee surgery | Inverse variance weighted | NEN → Trait |
| Other specified and unspecified disorders of iris and ciliary body | Inverse variance weighted | NEN → Trait |
| Gout | Inverse variance weighted | NEN → Trait |
| Seronegative rheumatoid arthritis | Inverse variance weighted | NEN → Trait |
| Vascular dementia (undefined) | Inverse variance weighted | NEN → Trait |
| Benign neoplasm: Other and unspecified parts of mouth | Inverse variance weighted | NEN → Trait |
| Other (seronegative) rheumatoid arthritis, wide | Inverse variance weighted | NEN → Trait |

**Note:** “Vascular dementia (undefined)” appears in both directions because it was returned in different analyses. The two rows must not be merged into one causal statement.

---

## 3. Directionality and robustness interpretation

### 3.1 Strongest record and the opposite-direction record

The strongest FDR-significant record is:

- **Smoking dependency → Small-cell lung cancer**
- Method: Wald ratio
- nSNP: 1
- OR: 5.415 (95% CI 3.800–7.718)
- P: 9.13 × 10⁻²¹
- FDR: 5.04 × 10⁻¹⁷
- Direction call: **risk-increasing** within the Trait → NEN direction

The strongest record in the **opposite analysis direction** is:

- **NEN/SCLC → NSCLC squamous, excluding all cancers**
- Method: Inverse variance weighted
- nSNP: 2
- OR: 2.479 (95% CI 2.040–3.011)
- P: 6.10 × 10⁻²⁰
- FDR: 1.68 × 10⁻¹⁶

This opposite-direction record is **not reverse MR of Smoking dependency → SCLC**, because its exposure and outcome are not the swapped versions of the strongest record. It is a different exposure–outcome pair and should be interpreted separately.

There is, however, a **bidirectional pair within the NSCLC squamous–SCLC relationship**:

- NSCLC squamous → SCLC: OR = 2.533, Wald ratio, 1 SNP.
- NEN/SCLC → NSCLC squamous: OR = 2.479, IVW, 2 SNPs.

This bidirectionality may reflect shared smoking-related field cancerization, shared genetic architecture, outcome-definition overlap, or lineage plasticity. It should not be interpreted as proof that either cancer causes the other.

### 3.2 Sensitivity and robustness

The export labels the current robustness level as **limited**, primarily because the strongest record has **one instrument** and no heterogeneity, pleiotropy, or MR-PRESSO statistics.

Record-level patterns:

- **Strongest record:** 1 SNP; no sensitivity statistics; limited robustness.
- **Many FDR-significant rows:** 1–2 SNPs; limited robustness and wide confidence intervals.
- **Ever smoker → SCLC:** 63 SNPs; IVW; heterogeneity P = 0.185, pleiotropy P = 0.252, MR-PRESSO P = 0.206. This is comparatively more stable, but it remains an MR association and requires independent replication.
- **BMI → SCLC:** 325 SNPs; IVW; heterogeneity P = 0.132, pleiotropy P = 0.780, MR-PRESSO P = 0.11. This is comparatively more stable, but BMI–lung-cancer MR is sensitive to smoking adjustment and adiposity measurement.
- **COPD → SCLC:** 21 SNPs, but heterogeneity P = 4.39 × 10⁻¹⁰, pleiotropy P = 1.86 × 10⁻⁴, MR-PRESSO P < 0.001. The direction is consistent with external literature, but the local record has substantial pleiotropy/heterogeneity concerns.
- **NSCLC and broad lung-cancer rows:** often 2–6 SNPs and overlapping outcome definitions; bidirectional estimates may partly reflect sample overlap and shared genetic architecture.

### 3.3 What cannot be concluded

- MR alone cannot establish that smoking dependency causes SCLC.
- A single-instrument Wald ratio cannot establish a robust causal effect.
- A top opposite-direction association cannot be called “reverse-direction evidence” for the strongest pair unless the exposure and outcome are swapped.
- NEN → Trait OR > 1 does **not** mean the trait is a risk factor for SCLC.
- NEN → Trait OR < 1 does **not** mean SCLC is protective against that trait or that the trait protects against SCLC.
- The full Bidirectional MR database table has **not** been summarized here.

---

## 4. Deep dives for each focus feature

The following table covers every unique clinical feature that appears in the FDR < 0.05 results. “Direct NEN evidence” refers to evidence specifically linking the feature to SCLC or neuroendocrine lung cancer. Where direct evidence is absent, that is stated explicitly.

| Feature | Definition / phenotype | Direct NEN evidence | Local MR direction and interpretation |
|---|---|---|---|
| **Smoking dependency** | Genetic liability to nicotine/tobacco dependence, distinct from simple ever/never smoking or cigarettes per day. | Cigarette smoking is a major SCLC risk factor; pooled ILCCO data show dose–response relationships between smoking and SCLC, and COPD partially mediates the smoking effect [1]. Direct evidence for the specific “smoking dependency” construct is more limited. | Trait → NEN: OR = 5.415, 1 SNP, FDR = 5.04 × 10⁻¹⁷. Risk-increasing direction, but **limited robustness** because of one instrument. |
| **Ever smoker** | Binary ever/never cigarette smoking. | Smoking is an established SCLC risk factor; the pooled ILCCO analysis supports a strong smoking–SCLC relationship [1]. | Trait → NEN: OR = 1.930, 63 SNPs, FDR = 3.46 × 10⁻⁵. Direction is consistent with smoking epidemiology; comparatively more stable than the single-SNP smoking-dependency row, but still MR evidence only. |
| **COPD** | Chronic obstructive pulmonary disease, including chronic bronchitis/emphysema. | Pooled epidemiological data show COPD is associated with SCLC and partly mediates smoking effects [1]. MR evidence also reports COPD associated with increased risk of lung-cancer subtypes including SCLC [3]. | Trait → NEN: weighted mode OR = 3.492; MR Egger OR = 5.729. Direction is risk-increasing, but heterogeneity/pleiotropy are substantial. Not a causal proof. |
| **Early onset COPD** | COPD diagnosed at a younger age. | Specific direct evidence for early-onset COPD and SCLC is limited; it likely shares COPD/smoking pathways. | Trait → NEN: OR = 3.020, weighted median, 6 SNPs. Direction risk-increasing; high heterogeneity. |
| **Later onset COPD** | COPD diagnosed later in life. | Specific direct evidence is limited; likely shares COPD/smoking pathways. | Trait → NEN: OR = 3.155, weighted median, 6 SNPs. Direction risk-increasing; heterogeneity/pleiotropy concerns. |
| **Other diseases of the respiratory system** | Heterogeneous FinnGen respiratory category excluding the more specific COPD/pneumothorax/pleural labels. | No direct NEN evidence identified. | Trait → NEN: OR = 18.062, 1 SNP. Extreme effect estimate and wide CI; likely fragile and potentially pleiotropic. Do not interpret as a strong risk factor. |
| **Other diseases of pleura** | Pleural disorders other than the specified malignant neoplasm label. | No direct NEN evidence identified. Pleural effusion/metastasis can be a consequence of SCLC, raising reverse-causation concern. | Trait → NEN: OR = 30.771, 1 SNP. Very large estimate, limited robustness; reverse causation or pleiotropy is plausible. |
| **Pneumothorax** | Air in the pleural space. | SCLC can present with or complicate pneumothorax in case reports, suggesting possible reverse temporal ordering. | Trait → NEN: OR = 3.984, 1 SNP. Direction is trait → NEN, but reverse causation is clinically plausible; not an established risk factor. |
| **Bullous disorders** | Autoimmune blistering skin disorders, including bullous pemphigoid. | A case report describes SCLC associated with paraneoplastic bullous pemphigoid, with skin lesions regressing after cancer treatment [5]. This suggests SCLC → skin, not skin → SCLC. | Trait → NEN: OR = 1.222 (IVW) and 1.224 (weighted median). Direction is risk-increasing in the MR row, but the clinical literature raises reverse/paraneoplastic interpretation. Not established. |
| **NSCLC, squamous** | Non-small cell lung cancer with squamous histology, excluding all cancers. | NSCLC can undergo histological transformation to SCLC, especially after EGFR-TKI treatment; transformation is best documented for adenocarcinoma but can involve other histologies [7]. | Bidirectional: NSCLC squamous → SCLC OR = 2.533; NEN/SCLC → NSCLC squamous OR = 2.479. Shared smoking/field cancerization, outcome overlap, or lineage plasticity may explain the pair. Not independent causal proof. |
| **NSCLC, adenocarcinoma** | Non-small cell lung cancer with adenocarcinoma histology, excluding all cancers. | Adenocarcinoma is the histology most commonly reported to transform to SCLC after EGFR-TKI resistance [7]. | Bidirectional: NSCLC adenocarcinoma → SCLC OR = 2.844; NEN/SCLC → NSCLC adenocarcinoma OR = 2.174. Consistent with shared biology/transformation literature, but not a germline causal effect. |
| **NSCLC, excluding all cancers** | All non-small cell lung cancer, excluding all cancers. | Overlaps biologically and possibly by sample with the SCLC endpoint; transformation literature is relevant [7]. | Bidirectional: Trait → NEN OR = 2.428 (weighted median) and 2.138 (IVW); NEN → Trait OR = 2.109. Likely reflects shared architecture/outcome overlap rather than independent causation. |
| **Malignant neoplasm of bronchus and lung, excluding all cancers** | Broad lung-cancer category. | Overlaps with both NSCLC and SCLC definitions. | Bidirectional: Trait → NEN OR = 2.683/2.598; NEN → Trait OR = 2.016. Not independent of the NEN endpoint; interpret as consistency/shared-risk signal. |
| **Small cell lung cancer, excluding all cancers** | SCLC outcome definition closely related to the NEN endpoint. | This is essentially the same disease spectrum as the NEN endpoint. | NEN → Trait: OR = 2.353. This is a same-disease consistency check, not an independent causal effect. |
| **Bladder cancer** | Malignant neoplasm of the bladder, excluding all cancers. | Direct NEN evidence is limited to case reports of second primary cancers after SCLC [8]. | NEN → Trait: OR = 1.344. Higher SCLC liability associated with higher odds of bladder cancer; could reflect surveillance/detection, shared smoking, or chance. **Not** a risk factor for SCLC. |
| **Other necrotizing vasculopathies** | Rare inflammatory/necrotizing vasculitic disorders. | No direct NEN evidence identified. Paraneoplastic vasculitis can occur with malignancy but is rare. | Trait → NEN: OR = 2.021, 1 SNP. Very limited robustness; shared immune/inflammatory pathways or pleiotropy are plausible. Hypothesis only. |
| **Temporal arteritis** | Large-vessel vasculitis, also called giant-cell arteritis. | A prospective cohort found no increased frequency of malignant neoplasms in polymyalgia rheumatica/temporal arteritis compared with controls [6]. | Trait → NEN: OR = 1.697, 1 SNP. The local MR signal conflicts with stronger epidemiological evidence and may be a false positive/pleiotropic signal. Not established. |
| **Body-mass index, inverse-rank normalized** | Adiposity measure, inverse-rank normalized. | Published MR evidence reports a positive effect of higher BMI on SCLC (univariable OR ≈ 1.60; multivariable MR OR ≈ 1.28 after smoking adjustment) [2]. | Trait → NEN: OR = 1.559, 325 SNPs. Direction is consistent with published MR, and the instrument set is comparatively large. Still MR evidence, not causal proof; smoking adjustment is important. |
| **Acute and subacute iridocyclitis** | Inflammation of the iris and ciliary body. | Ocular involvement in lung cancer is usually metastatic/masquerade or paraneoplastic, not protective. No direct evidence that SCLC lowers iridocyclitis risk. | NEN → Trait: OR = 0.830. Higher SCLC liability associated with lower odds of iridocyclitis. This is **not** evidence that SCLC is protective; immune surveillance, detection bias, or chance may explain the inverse association. |

---

## 5. Cautious mechanism hypotheses if direct NEN evidence is absent

These are hypotheses, not established mechanisms. They are intended to guide validation, not to replace direct evidence.

| Hypothesis | Features it may relate to | Rationale | Key caveat |
|---|---|---|---|
| **Tobacco exposure and field cancerization** | Smoking dependency, ever smoker, COPD, other respiratory diseases | Smoking is the dominant SCLC risk factor [1]; COPD and smoking often co-occur and share airway injury/inflammation pathways. | MR cannot separate nicotine dependence from cumulative smoke exposure, and smoking-related pleiotropy is likely. |
| **Lineage plasticity and histological transformation** | NSCLC squamous, NSCLC adenocarcinoma, NSCLC/broad lung-cancer labels | NSCLC can transform to SCLC after treatment, especially EGFR-TKI-resistant adenocarcinoma [7]. | Transformation is usually treatment-associated and not a germline causal mechanism; MR signals may reflect shared genetic architecture or outcome overlap. |
| **Paraneoplastic/immune cross-reactivity** | Bullous disorders, acute/subacute iridocyclitis, necrotizing vasculopathy, temporal arteritis | SCLC is associated with paraneoplastic neurological and cutaneous syndromes [4,5]; immune cross-reactivity could link SCLC to inflammatory/autoimmune phenotypes. | Temporal ordering in paraneoplastic syndromes is usually SCLC → immune phenotype, not the reverse. MR direction alone cannot resolve this. |
| **Detection/surveillance bias** | Bladder cancer, second primary cancers, iridocyclitis, other cancers | Patients with SCLC undergo intensive imaging and follow-up, which may increase detection of second primaries or ocular findings. | Surveillance bias can create NEN → Trait associations without a biological causal effect. |
| **Adiposity/metabolic pathways** | BMI | Published MR supports a positive BMI–SCLC association, with attenuation after smoking adjustment [2]. | BMI is complex, pleiotropic, and influenced by smoking and reverse causation; MVMR is needed. |
| **Reverse causation from occult/early SCLC** | Pleural disease, pneumothorax, bullous disorders, iridocyclitis | SCLC can cause pleural effusion, pneumothorax, paraneoplastic skin disease, or ocular masquerade syndromes before diagnosis. | The MR direction may be opposite to clinical temporal ordering; Steiger filtering and longitudinal cohorts are needed. |
| **Shared genetic architecture/outcome overlap** | NSCLC categories, broad bronchus/lung cancer, SCLC excluding all cancers | The exposure and outcome GWAS may share cases, controls, or susceptibility loci. | Bidirectional MR signals may be inflated by sample overlap; this is not independent causal evidence. |

No single-cell expression data were provided in this export. Any single-cell or expression-based mechanism claim would be hypothesis-generating only and cannot establish a causal cell of origin or therapeutic target.

---

## 6. Risk/protective interpretation based on OR and exposure/outcome direction

| Pattern | Correct interpretation | Incorrect interpretation |
|---|---|---|
| **Trait → NEN, OR > 1** | Higher genetically proxied trait is associated with higher odds of SCLC. Exploratory risk-direction signal. | “The trait is an established risk factor for SCLC.” |
| **Trait → NEN, OR < 1** | Higher genetically proxied trait is associated with lower odds of SCLC. Exploratory protective-direction signal. | “The trait prevents SCLC.” |
| **NEN → Trait, OR > 1** | Higher genetically proxied NEN/SCLC liability is associated with higher odds of the trait outcome. | “The trait is a risk factor for SCLC.” |
| **NEN → Trait, OR < 1** | Higher genetically proxied NEN/SCLC liability is associated with lower odds of the trait outcome. | “SCLC is protective against the trait” or “the trait protects against SCLC.” |

Key points:

- **No FDR-significant record establishes a risk factor or protective factor for SCLC.** All FDR-significant estimates are MR associations and require independent replication and triangulation.
- The strongest **Trait → NEN OR > 1** signal is **smoking dependency** (OR = 5.415). It is directionally consistent with the known smoking–SCLC relationship, but its robustness is limited by a single instrument.
- **Ever smoker → SCLC** (OR = 1.930) and **BMI → SCLC** (OR = 1.559) are comparatively more stable because they use more instruments, but they remain MR associations.
- **COPD → SCLC** is directionally supported by external epidemiological and MR literature, but the local estimates have strong heterogeneity/pleiotropy.
- **NEN → Trait OR > 1** rows, such as NEN → NSCLC, NEN → bladder cancer, and NEN → bronchus/lung cancer, do **not** mean those traits are risk factors for SCLC. They describe higher odds of the trait outcome given higher SCLC liability.
- The only FDR-significant **OR < 1** record is **NEN → acute/subacute iridocyclitis** (OR = 0.830). This is **not** evidence that SCLC is protective. It describes an inverse association between SCLC liability and an ocular inflammatory outcome.
- Nominally significant OR < 1 records in **Trait → NEN** are not established protective factors. They are hypothesis-generating only.
- Nominally significant records should not be selected by extreme OR or presented as definitive risk/protective factors.

---

## 7. Research directions and validation ideas

1. **Independent replication in external SCLC GWAS**
   - Replicate the FDR-significant features in an independent, histologically confirmed SCLC cohort with non-overlapping samples.
   - Report Trait → NEN and NEN → Trait analyses separately.

2. **Strengthen instrument sets**
   - Replace single-SNP Wald ratios with multi-instrument analyses where possible.
   - Report IVW, weighted median, weighted mode, MR-Egger, and MR-PRESSO together.
   - Apply Steiger filtering to reduce reverse-causation artifacts.

3. **Address sample overlap and outcome-definition overlap**
   - Use non-overlapping lung-cancer GWAS for exposure and outcome.
   - For NSCLC/SCLC pairs, perform colocalization and sensitivity analyses excluding overlapping variants.
   - Treat same-disease rows such as SCLC → SCLC excluding all cancers as consistency checks, not independent discoveries.

4. **Multivariable MR**
   - Adjust smoking dependency/ever smoking, cigarettes per day, BMI, COPD, and socioeconomic/educational factors.
   - For BMI, use MVMR with smoking to test whether the BMI–SCLC signal is direct or mediated.
   - For COPD, adjust for smoking and lung function to separate COPD-specific effects from tobacco exposure.

5. **Histology-specific and treatment-aware designs**
   - Investigate NSCLC-to-SCLC transformation in treatment-naive and EGFR-TKI-treated cohorts.
   - Use longitudinal re-biopsy, circulating tumor DNA, and lineage-tracing models.
   - Distinguish shared genetic architecture from treatment-induced lineage plasticity.

6. **Paraneoplastic and immune-phenotype validation**
   - Prospective cohorts with standardized autoantibody profiling and temporal ordering for bullous disorders, iridocyclitis, vasculopathy, and neurological syndromes.
   - For ocular phenotypes, distinguish metastatic/masquerade presentations from immune-mediated inflammation.
   - Evaluate whether inverse associations reflect immune surveillance, detection bias, or treatment effects.

7. **Detection-bias and second-primary studies**
   - Use cancer-registry linkage with surveillance-intensity adjustment for bladder cancer and other second primaries.
   - Compare associations before and after SCLC diagnosis to assess reverse causation.

8. **Functional and expression follow-up**
   - Use single-cell and spatial transcriptomics as localization context, not as proof of mechanism.
   - Prioritize colocalized genes and pathways for functional validation.
   - Avoid claiming a causal cell of origin or therapeutic target from expression distribution alone.

---

## 8. References and verification targets

1. Huang R, Wei Y, Hung RJ, et al. **Associated links among smoking, chronic obstructive pulmonary disease, and small cell lung cancer: a pooled analysis in the International Lung Cancer Consortium.** *EBioMedicine.* 2015;2(11):1677–1685. doi:10.1016/j.ebiom.2015.09.031. PMCID: PMC4740296.  
2. Zhou W, et al. **Causal relationships between body mass index, smoking and lung cancer: Univariable and multivariable Mendelian randomization.** *Int J Cancer.* 2021;148(5):1077–1086. PMID: 32914876. doi:10.1002/ijc.33292.  
3. Zhang W, et al. **Association between common chronic pulmonary diseases and lung cancer: Mendelian randomization analysis.** *Discov Oncol.* 2024;15(1). PMID: 39212755.  
4. Zekeridou A, et al. **Paraneoplastic autoimmunity and small-cell lung cancer: Neurological and serological accompaniments.** *Thorac Cancer.* 2019;10(4):1001–1004. PMID: 30810271. doi:10.1111/1759-7714.13009.  
5. Lakhdar N, et al. **[Small cell lung cancer associated with paraneoplastic bullous pemphigoid].** *Rev Pneumol Clin.* 2014;70(3):169–172. PMID: 24874405. doi:10.1016/j.pneumo.2013.11.011.  
6. Myklebust G, Wilsgaard T, Jacobsen BK, Gran JT. **No increased frequency of malignant neoplasms in polymyalgia rheumatica and temporal arteritis. A prospective longitudinal study of 398 cases and matched population controls.** *J Rheumatol.* 2002;29(10):2143–2147. PMID: 12375324.  
7. **Histological transformation of non-small cell lung cancer: Clinical analysis of nine cases.** *World J Clin Cases.* 2021;9(18):4617–4626. doi:10.12998/wjcc.v9.i18.4617. PMCID: PMC8223818.  
8. Qiu Y, et al. **A case of bilateral synchronous double primary lung cancer secondary to bladder cancer: From the next-generation sequencing prospect.** *Thorac Cancer.* 2023;14(14):1316–1319. PMID: 36965139.  

**Verification targets not fully verified in this export**

- Case reports of SCLC presenting with pneumothorax or pleural involvement; these are relevant to reverse-causation hypotheses but were not systematically reviewed here.
- Ocular masquerade/iridocyclitis case literature in lung cancer; these reports support detection-bias/paraneoplastic hypotheses but do not establish protection.
- Instrument-level data, full sensitivity analyses, and SNP-level scatter plots for the local MR records are not included in this compact export and should be checked on the NENIA platform.

---

*Prepared from the temporary NENIA Bidirectional MR export. This report is exploratory, does not establish causality, and does not claim to summarize the full Bidirectional MR database table.*