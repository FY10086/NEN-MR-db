# Clinical features associated with small-cell lung cancer: bidirectional Mendelian randomization exploration

**Source:** NENIA v1.0, Bidirectional MR module. Query generated 6 December 2026, 13:54:49 UTC. Index GWAS: GCST004746. Instrument threshold label: −8. All methods and both analysis directions were eligible. No additional minimum instrument count was imposed.

## 1. Executive summary

The supplied query reports 5,523 MR records, of which all 27 FDR-significant records are exported. These comprise 20 trait-to-SCLC and seven SCLC-to-trait records. Twenty-six estimates are positive and one is negative. These are method-level records, not independent discoveries. Smoking dependency is the strongest association (Wald ratio OR 5.415, 95% CI 3.800–7.718; P = 9.127 × 10⁻²¹; FDR = 5.041 × 10⁻¹⁷), but relies on one genetic instrument. Its statistical strength therefore substantially exceeds its independently assessable robustness.

Ever-smoking and inverse-rank-normalized BMI provide noteworthy multi-instrument signals with no detected warnings in the supplied sensitivity tests. COPD-related estimates are positive but exhibit marked heterogeneity and/or pleiotropy. Bullous disorders show closely concordant IVW and weighted median estimates, but only four instruments are available. Bidirectional associations with other lung cancer phenotypes suggest shared genetic susceptibility rather than evidence that one histological cancer directly causes another. A negative SCLC-to-iridocyclitis estimate warrants particularly cautious interpretation because it uses two instruments and is not evidence that SCLC protects patients from ocular inflammation.

External evidence supports smoking as a major SCLC risk determinant and provides epidemiological or genetic support for COPD and BMI associations. For the remaining features, evidence ranges from shared cancer susceptibility to isolated clinical reports and unresolved hypotheses. No clinical intervention or prediction model is validated by this export.

## 2. Local NENIA evidence

### 2.1 Scope and data interpretation

The index endpoint is SCLC rather than unselected lung cancer. The feature phenotypes include non-neuroendocrine cancers and nonmalignant diseases, notwithstanding the general NEN endpoint description in the export. The index GWAS is identified as SCLC in an external GWAS summary [1,2]. The numbers in the sample columns are reported sample sizes, not case counts. The instrument threshold label −8 is retained as supplied; confirm its exact operational meaning, clumping and harmonization before reproduction. FDR values are used as supplied, not recalculated; the correction family cannot be independently reconstructed from this compact export.

### 2.2 All 27 FDR-significant records

The following tables use the same row numbers and order as the supplied export. IVW = inverse variance weighted; NA = not available, not a negative test. ORs represent the specified genetically proxied exposure–outcome association, not an absolute probability or a clinical intervention effect. Readable abbreviated cancer names are expanded in the phenotype discussion and full-precision appendix.

| ID | Feature | Direction | Method | SNPs | Beta | SE | OR (95% CI) | P | FDR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Smoking dependency | Trait → SCLC | Wald ratio | 1 | 1.68924 | 0.18075 | 5.41535 (3.79987–7.71763) | 9.12697e-21 | 5.04083e-17 |
| 2 | Squamous NSCLC | SCLC → trait | Inverse variance weighted | 2 | 0.907703 | 0.0992826 | 2.47862 (2.04032–3.01107) | 6.09593e-20 | 1.68339e-16 |
| 3 | Squamous NSCLC | Trait → SCLC | Wald ratio | 1 | 0.929235 | 0.10291 | 2.53257 (2.06997–3.09856) | 1.72266e-19 | 2.37856e-16 |
| 4 | Other diseases of the respiratory system | Trait → SCLC | Wald ratio | 1 | 2.89382 | 0.320481 | 18.0622 (9.63767–33.8509) | 1.72266e-19 | 2.37856e-16 |
| 5 | Lung adenocarcinoma | Trait → SCLC | Wald ratio | 1 | 1.04521 | 0.117348 | 2.84399 (2.25964–3.57945) | 5.24913e-19 | 5.79819e-16 |
| 6 | Other diseases of pleura | Trait → SCLC | Wald ratio | 1 | 3.42659 | 0.437171 | 30.7714 (13.0623–72.4895) | 4.57409e-15 | 3.7052e-12 |
| 7 | Pneumothorax | Trait → SCLC | Wald ratio | 1 | 1.38238 | 0.176441 | 3.98436 (2.81948–5.63051) | 4.69607e-15 | 3.7052e-12 |
| 8 | Bronchus/lung malignancy | SCLC → trait | Inverse variance weighted | 2 | 0.70125 | 0.107209 | 2.01627 (1.63414–2.48775) | 6.11334e-11 | 4.2205e-08 |
| 9 | Bronchus/lung malignancy | Trait → SCLC | Weighted median | 5 | 0.986921 | 0.152705 | 2.68296 (1.98897–3.61909) | 1.02701e-10 | 6.30243e-08 |
| 10 | FinnGen SCLC | SCLC → trait | Inverse variance weighted | 2 | 0.855626 | 0.138504 | 2.35285 (1.79348–3.08667) | 6.5071e-10 | 3.59387e-07 |
| 11 | NSCLC | SCLC → trait | Inverse variance weighted | 2 | 0.746318 | 0.126156 | 2.10922 (1.64716–2.70089) | 3.30167e-09 | 1.65774e-06 |
| 12 | NSCLC | Trait → SCLC | Weighted median | 6 | 0.887224 | 0.163487 | 2.42838 (1.7626–3.34564) | 5.73441e-08 | 2.63926e-05 |
| 13 | EVER_SMOKER | Trait → SCLC | Inverse variance weighted | 63 | 0.657384 | 0.122554 | 1.92974 (1.51767–2.45368) | 8.13869e-08 | 3.45769e-05 |
| 14 | Bronchus/lung malignancy | Trait → SCLC | Inverse variance weighted | 5 | 0.954772 | 0.189625 | 2.59808 (1.7916–3.7676) | 4.77706e-07 | 0.000188455 |
| 15 | Bullous disorders | Trait → SCLC | Inverse variance weighted | 4 | 0.200803 | 0.0420587 | 1.22238 (1.12566–1.32742) | 1.80288e-06 | 0.000654134 |
| 16 | COPD | Trait → SCLC | Weighted mode | 21 | 1.25043 | 0.188829 | 3.49184 (2.41168–5.05579) | 1.89501e-06 | 0.000654134 |
| 17 | Early onset COPD | Trait → SCLC | Weighted median | 6 | 1.10515 | 0.241535 | 3.01967 (1.88088–4.84795) | 4.75029e-06 | 0.00154328 |
| 18 | COPD | Trait → SCLC | MR Egger | 21 | 1.74557 | 0.290996 | 5.72918 (3.23886–10.1343) | 9.0056e-06 | 0.00276322 |
| 19 | Bladder malignancy | SCLC → trait | Inverse variance weighted | 2 | 0.295755 | 0.0669666 | 1.34414 (1.1788–1.53267) | 1.00333e-05 | 0.0027769 |
| 20 | Later onset COPD | Trait → SCLC | Weighted median | 6 | 1.14886 | 0.26016 | 3.15459 (1.89448–5.25286) | 1.00558e-05 | 0.0027769 |
| 21 | Bullous disorders | Trait → SCLC | Weighted median | 4 | 0.202142 | 0.0475879 | 1.22402 (1.11502–1.34368) | 2.15925e-05 | 0.00567884 |
| 22 | NSCLC | Trait → SCLC | Inverse variance weighted | 6 | 0.760028 | 0.185499 | 2.13834 (1.48654–3.07592) | 4.18154e-05 | 0.0100876 |
| 23 | Other necrotizing vasculopathies (FG) | Trait → SCLC | Wald ratio | 1 | 0.703582 | 0.172182 | 2.02098 (1.44211–2.83221) | 4.38354e-05 | 0.0100876 |
| 24 | Temporal arteritis | Trait → SCLC | Wald ratio | 1 | 0.528689 | 0.129382 | 1.69671 (1.31666–2.18645) | 4.38354e-05 | 0.0100876 |
| 25 | Body-mass index, inverse-rank normalized | Trait → SCLC | Inverse variance weighted | 325 | 0.44421 | 0.110562 | 1.55926 (1.25547–1.93656) | 5.8753e-05 | 0.0129797 |
| 26 | Lung adenocarcinoma | SCLC → trait | Inverse variance weighted | 2 | 0.776551 | 0.202236 | 2.17396 (1.46253–3.23146) | 0.000123125 | 0.0261547 |
| 27 | Acute and subacute iridocyclitis | SCLC → trait | Inverse variance weighted | 2 | -0.186873 | 0.0507103 | 0.829549 (0.751063–0.916236) | 0.000228603 | 0.046762 |

### 2.3 Sensitivity statistics and reported sample sizes

The robustness classification below is a conservative interpretation for this report, not an additional database calculation. One or two instruments, very small instrument sets, or detected sensitivity warnings warrant a limited rating. For larger sets without detected warnings, moderate is used because SNP-level information and independent replication are unavailable.

| ID | Exposure N | Outcome N | Heterogeneity P | Pleiotropy P | MR-PRESSO global P | Robustness |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 498623 | 24108 | NA | NA | NA | limited |
| 2 | 24108 | 380647 | 0.374687672053137 | NA | NA | limited |
| 3 | 380647 | 24108 | NA | NA | NA | limited |
| 4 | 500348 | 24108 | NA | NA | NA | limited |
| 5 | 380968 | 24108 | NA | NA | NA | limited |
| 6 | 500348 | 24108 | NA | NA | NA | limited |
| 7 | 482368 | 24108 | NA | NA | NA | limited |
| 8 | 24108 | 388388 | 0.0209299112627298 | NA | NA | limited |
| 9 | 388388 | 24108 | 0.0106251890173988 | 0.958893909310367 | 0.187 | limited |
| 10 | 24108 | 379658 | 0.459410118670484 | NA | NA | limited |
| 11 | 24108 | 385195 | 0.0234812898650625 | NA | NA | limited |
| 12 | 385195 | 24108 | 0.0006040109528335 | 0.736856482322558 | 0.06 | limited |
| 13 | 295764 | 24108 | 0.185274679482726 | 0.25161635699231 | 0.206 | moderate |
| 14 | 388388 | 24108 | 0.0106251890173988 | 0.958893909310367 | 0.187 | limited |
| 15 | 500348 | 24108 | 0.537340266412349 | 0.364363115659024 | 0.517 | limited |
| 16 | 433208 | 24108 | 4.39069639174676e-10 | 0.0001862713827597 | <0.001 | limited |
| 17 | 486813 | 24108 | 1.00609649992724e-10 | 0.153445243041199 | 0.002 | limited |
| 18 | 433208 | 24108 | 4.39069639174676e-10 | 0.0001862713827597 | <0.001 | limited |
| 19 | 24108 | 383601 | 0.354285798139564 | NA | NA | limited |
| 20 | 229120 | 24108 | 1.45676714346823e-07 | 0.0826835155844693 | 0.013 | limited |
| 21 | 500348 | 24108 | 0.537340266412349 | 0.364363115659024 | 0.517 | limited |
| 22 | 385195 | 24108 | 0.0006040109528335 | 0.736856482322558 | 0.06 | limited |
| 23 | 376567 | 24108 | NA | NA | NA | limited |
| 24 | 485485 | 24108 | NA | NA | NA | limited |
| 25 | 500348 | 24108 | 0.131962175075794 | 0.780491155254572 | 0.11 | moderate |
| 26 | 24108 | 380968 | 0.0356066227699951 | NA | NA | limited |
| 27 | 24108 | 481429 | 0.534669191280927 | NA | NA | limited |

### 2.4 Selected nominally significant records

The source reports 231 nominally significant records (P < 0.05 and FDR ≥ 0.05), with 123 positive-OR and 108 negative-OR records. Only 20 from each OR direction are listed. The export states that the smallest-P method was retained for each feature and analysis direction in this nominal selection. The method is not an independently validated best estimator. The lists below reproduce the readable labels and their analysis direction only; they do not establish risk or protective factors. Other nominal records and features meeting neither threshold can be retrieved by searching or filtering the NENIA platform (https://www.nendb.cn/). The unexported records cannot be independently checked here.

#### Trait -> NEN (OR > 1) — 11 listed records

- EVER_SMOKER
- Non-small cell lung cancer, excluding all cancers (controls excluding all cancers)
- Early onset COPD
- Weight, inverse-rank normalized
- Later onset COPD
- COPD
- CURRENT_SMOKER
- Pain (limb, back, neck, head abdominally)
- Malignant neoplasm of bronchus and lung, excluding all cancers (controls excluding all cancers)
- Tobacco use
- Glaucoma, exfoliation

#### Trait -> NEN (OR < 1) — 6 listed records

- Vascular dementia (undefined)
- Alzheimer’s disease (Atypical or mixed) (more control exclusions)
- Dementia due to Parkinson's disease (more control exclusions)
- Any dementia (more control exclusions)
- Alzheimer disease
- Alzheimer’s disease, wide definition

#### NEN -> Trait (OR > 1) — 9 listed records

- Cluster headache, wide
- Other diseases of blood and blood-forming organs, wide
- Benign neoplasm: Bronchus and lung
- Noninfective disorders of pinna
- Unspecified chronic bronchitis
- Carcinoma in situ of skin (controls excluding all cancers)
- Cluster headache, strict, including avohilmo
- Adrenogenital disorders
- Respiratory tuberculosis

#### NEN -> Trait (OR < 1) — 14 listed records

- Iridocyclitis
- Anterior Iridocyclitis
- Hypertrophy of breast in women and men
- Motor neuron disease
- Hypertrophy of breast
- Polyarthropathies
- Codeine or tramadol medication
- Gonarthrosis, primary, with knee surgery
- Other specified and unspecified disorders of iris and ciliary body
- Gout
- Seronegative rheumatoid arthritis
- Vascular dementia (undefined)
- Benign neoplasm: Other and unspecified parts of mouth
- Other (seronegative) rheumatoid arthritis, wide

## 3. Directionality and robustness

The top association in the opposite analysis direction is SCLC liability → squamous NSCLC (record 2; two-SNP IVW OR 2.479, FDR 1.683 × 10⁻¹⁶). This is not reverse MR of smoking dependency → SCLC. No FDR-significant SCLC → smoking dependency record is provided, which does not establish a null reverse association.

Actual swapped-pair associations are present for squamous NSCLC (2, 3), lung adenocarcinoma (5, 26), bronchus/lung malignancy (8, 9, 14), and aggregate NSCLC (11, 12, 22). The two-SNP SCLC exposure estimates share an instrument count, but the underlying SNP identities are not provided. Cross-phenotype similarity may reflect smoking-related loci, correlated cancer susceptibility, nested definitions or shared controls. Even genuine bidirectional MR results can arise from shared genetic architecture and should not be treated as proof of reciprocal causation.

Eight Wald-ratio records use one SNP and seven IVW records use two SNPs. The single-SNP results cannot be subjected to standard multi-instrument heterogeneity, MR-Egger intercept or MR-PRESSO tests. Two-SNP heterogeneity tests have little power, and the absence of an intercept or MR-PRESSO result is expected but leaves assumptions untested. The very similar P values for squamous NSCLC and other respiratory diseases, and for necrotizing vasculopathies and temporal arteritis, motivate checking whether the same genetic variant or correlated phenotypes account for the estimates; the supplied data cannot establish that this is the explanation.

COPD (records 16 and 18) shows heterogeneity P = 4.39 × 10⁻¹⁰, pleiotropy P = 0.000186 and MR-PRESSO P < 0.001. Early and later onset COPD also show heterogeneity and MR-PRESSO warnings. Significant alternative estimators do not eliminate these concerns. Bronchus/lung malignancy and aggregate NSCLC show heterogeneity in both directions; lung adenocarcinoma shows heterogeneity in the SCLC-to-trait direction. Non-significant sensitivity tests in other rows are not evidence that all instruments satisfy exclusion restriction. The supplied records do not permit full method concordance assessment or leave-one-out verification. General methodological principles and interpretation of binary exposure liability are discussed in [12,13].

## 4. Feature-by-feature clinical meaning and external evidence

This targeted literature search focused on SCLC, lung cancer histology, smoking, COPD, BMI, pneumothorax, pleural disease, bullous disorders, vasculitis and ocular inflammation. It is not a systematic review. Related-cancer and clinical case evidence are distinguished from risk evidence; external studies may reuse GWAS cohorts and are not automatically independent replications.

### 4.1 Smoking dependency (record 1) and ever-smoking (record 13)

Smoking dependency denotes liability to a dependence phenotype; EVER_SMOKER denotes a smoking-history phenotype, whose exact ascertainment and units require the original GWAS. Both point toward higher SCLC odds. The one-SNP dependency OR is 5.415; the 63-SNP ever-smoking IVW OR is 1.930. Direct SCLC epidemiology from the International Lung Cancer Consortium documents smoking-associated risk and evaluates COPD alongside smoking [3]. This is strong external contextual support for the direction, but does not validate the particular dependency instrument or numerical MR magnitude. Dependency and ever-smoking are distinct, correlated exposures. Confirm ascertainment and whether the dependence GWAS was conditioned on smokers, assess selection bias and test independent smoking instruments. Current smoking is only in the listed nominal tier, not a separately FDR-significant result in this export.

### 4.2 Squamous NSCLC (records 2, 3)

Squamous carcinoma is a non-small-cell histological lung cancer subtype. The exported FinnGen phenotype excludes other cancers from controls as described in its label. SCLC → squamous NSCLC (OR 2.479) and squamous NSCLC → SCLC (OR 2.533) both use very few instruments. Lung cancer GWAS evidence documents both shared and histology-dependent susceptibility [1,4]. Common smoking-related predisposition is a plausible explanation; the estimates do not demonstrate transformation of squamous tumors into SCLC or vice versa. Examine locus-level overlap and smoking-independent associations.

### 4.3 Other diseases of the respiratory system (record 4)

This is a broad respiratory phenotype, not a single disease. Its one-SNP OR of 18.062 is large but cannot be interpreted as a general effect of respiratory illness. The search identified direct SCLC evidence for specific respiratory conditions such as COPD [3], not evidence validating this composite phenotype as a cause of SCLC. Obtain constituent diagnostic codes and disaggregate them; investigate whether a single shared smoking-associated locus drives the result.

### 4.4 Lung adenocarcinoma (records 5, 26)

Adenocarcinoma is a gland-forming NSCLC subtype. The two directions yield OR 2.844 (trait → SCLC) and 2.174 (SCLC → trait). GWAS studies report histological differences in lung cancer susceptibility [1]. The associations cannot establish a lineage transition, second primary cancer or metastatic process. The two-instrument reverse analysis also has significant heterogeneity. Compare distinct histological case definitions and independent cohorts, and assess cross-trait genetic correlation and locus sharing.

### 4.5 Other diseases of pleura (record 6)

Pleural disorders involve the membranes surrounding the lung; the exact source phenotype may cover heterogeneous conditions. The single-SNP OR of 30.771 has a wide interval (13.062–72.489). SCLC-related pleural complications have been reported, including malignant tension hydrothorax [5]. This clinical evidence concerns cancer-associated pleural disease, not a demonstrated antecedent genetic risk mechanism. Validate component diagnoses and distinguish pre-existing pleural disease from tumor-related or treatment-related findings.

### 4.6 Pneumothorax (record 7)

Pneumothorax is air within the pleural space. Its single-instrument association points toward higher SCLC odds (OR 3.984). A published SCLC case presented with recurrent pneumothoraces, with coexisting COPD as an alternative explanation [6]. Such a case establishes possible co-occurrence, not that pneumothorax increases future cancer risk. Separate spontaneous, secondary and procedure-related pneumothorax; assess smoking, emphysema and genetic locus overlap.

### 4.7 Bronchus/lung malignancy (records 8, 9, 14)

This broad malignant-neoplasm phenotype potentially includes SCLC itself; the source label indicates cancer-free control exclusions. Estimates are positive in both directions (OR 2.016, 2.683 and 2.598). Multiple estimators support the positive direction on the trait-to-SCLC side but heterogeneity remains. Broad lung cancer GWAS studies include multiple histologies [1]. Phenotype nesting can produce large associations even without a causal effect between distinct diseases. Verify exact registry coding and overlapping cases; avoid interpreting this comparison as a novel etiological risk factor.

### 4.8 FinnGen SCLC (record 10)

This is a second SCLC phenotype from a cancer registry, not a biologically distinct exposure. SCLC liability predicts higher odds of the FinnGen SCLC endpoint (OR 2.353, two SNPs). Treat this as a cross-dataset genetic consistency signal. It does not demonstrate SCLC causing itself or independent replication of a causal exposure. Confirm sample independence, phenotype definitions and allele alignment.

### 4.9 Aggregate NSCLC (records 11, 12, 22)

NSCLC is an umbrella category that includes squamous and adenocarcinoma subtypes. Positive estimates occur in both directions (OR 2.109 for SCLC → NSCLC, 2.428 and 2.138 for NSCLC → SCLC). Histology-dependent and shared susceptibility are documented in lung cancer GWAS [1,4]. This is not independent of the subtype-specific results, and heterogeneity is detected in both directions. Investigate shared controls, tobacco-associated variants and nonoverlapping subtype definitions.

### 4.10 Bullous disorders (records 15, 21)

Bullous disorders are blistering skin disorders; this broad phenotype should not be equated with bullous pemphigoid or pulmonary bullae. Four-SNP IVW and weighted median estimates are closely aligned (OR 1.222 and 1.224), without detected sensitivity warnings. A case report describes paraneoplastic bullous pemphigoid associated with SCLC [7]. That is direct clinical co-occurrence evidence but does not establish the trait-to-SCLC genetic risk direction. The small instrument set limits confidence. Replicate with subtype-specific GWAS, investigate HLA and non-HLA signals, and distinguish autoimmune predisposition from paraneoplastic manifestations.

### 4.11 COPD (records 16, 18), early onset COPD (17), later onset COPD (20)

COPD is chronic obstructive pulmonary disease, characterized by persistent airflow obstruction. Age-stratified source phenotypes require verification of onset cutoffs. All four estimates point toward higher SCLC odds (OR 3.492 and 5.729 for COPD, 3.020 for early onset, 3.155 for later onset). The direct SCLC pooled analysis [3] supports studying COPD jointly with tobacco exposure. Another MR study reports that the COPD–lung cancer association attenuated when smoking, alcohol and BMI were modeled together [8]; this is relevant methodological context rather than proof of the same SCLC-specific direct effect. Marked local heterogeneity, pleiotropy and outlier signals make these estimates limited despite FDR significance. The two onset groups cannot be declared different without a formal comparison and exact phenotype definitions. Evaluate multivariable MR with smoking and BMI, outlier influence and spirometry-defined COPD.

### 4.12 Bladder malignancy (record 19)

The source phenotype refers to malignant neoplasm of the bladder with cancer-free control exclusions, not specifically bladder NEN. SCLC liability is associated with higher bladder cancer odds (OR 1.344, two SNPs). Smoking-related shared susceptibility is a plausible alternative to a direct causal pathway between the two malignancies. The search did not identify evidence directly validating this direction. Test cross-cancer genetic correlation and exclude smoking-related loci; distinguish second primary disease from a genetic liability association.

### 4.13 Other necrotizing vasculopathies (FG) (record 23)

This is a vascular inflammatory or injury-related composite label; constituent diagnoses and the FG definition need verification. Its one-SNP estimate points toward higher SCLC odds (OR 2.021). A published report describes systemic vasculitis in a patient with small-cell neuroendocrine bronchial cancer [9], but does not establish this composite phenotype or the forward genetic direction. Investigate immune-related loci and phenotype overlap with other vasculitis definitions before proposing a mechanism.

### 4.14 Temporal arteritis (record 24)

Temporal arteritis commonly refers to giant cell arteritis, an inflammatory large-vessel disorder. The one-SNP estimate points toward higher SCLC odds (OR 1.697). The targeted search identified a case report linking giant cell arteritis/polymyalgia rheumatica to a pulmonary neuroendocrine malignancy [10]; its title describes atypical pulmonary carcinoid, so it is not treated here as unequivocal SCLC-specific evidence. The report concerns possible paraneoplastic co-occurrence, not antecedent vasculitis causing cancer. Check the instrument against the necrotizing vasculopathy result and assess alternative immune-mediated pathways.

### 4.15 Body-mass index, inverse-rank normalized (record 25)

BMI is body mass divided by squared height. Inverse-rank normalization changes the exposure scale; the OR of 1.559 from 325 instruments must not be interpreted per kg/m². No supplied sensitivity test flags heterogeneity or pleiotropy. Published MR studies report positive BMI–SCLC associations, including an analysis jointly modeling smoking [11,14]. This supports further investigation, not direct replication of this estimate: exposure scaling, data overlap and adjustment strategies can differ. Use independent BMI and SCLC GWAS, conditional instrument-strength assessment, and multivariable MR incorporating smoking. Distinguish lifelong liability from changes in weight after cancer onset.

### 4.16 Acute and subacute iridocyclitis (record 27)

Iridocyclitis denotes inflammation of the iris and ciliary body, generally an anterior uveitis phenotype. The SCLC-to-trait association is negative (OR 0.830, two SNPs; FDR 0.04676), not a trait-to-SCLC protective association. Published rare SCLC-associated inflammatory uveitis cases [15] demonstrate that ocular inflammation can accompany SCLC; they do not validate a protective genetic effect and may represent a distinct phenotype. The local result has limited robustness and sits close to the FDR threshold. Replicate in independently defined uveitis datasets, test competing survival/ascertainment effects, and separate treatment-induced or paraneoplastic inflammation from primary iridocyclitis.

## 5. Cautious mechanistic hypotheses

- **Shared smoking liability:** Smoking-associated genetic variation may influence dependence, pulmonary injury and susceptibility to multiple lung cancer histologies and bladder cancer. This can yield positive cross-trait MR estimates through mediated or horizontal pleiotropic pathways. Test whether the results persist after modeling smoking and removing known tobacco-associated loci; no specific variant is identifiable in this export.
- **Chronic lung injury and repair:** In COPD and related respiratory disorders, chronic inflammatory injury, altered epithelial repair and tobacco exposure could contribute to cancer susceptibility. This is biologically plausible and supported indirectly by epidemiology, but the highly heterogeneous COPD instruments prevent attribution to an independent mechanism. Test smoking-adjusted genetic models and longitudinal lung disease cohorts.
- **Immune susceptibility:** Bullous skin disorders and vasculitis might share immunoregulatory genetic variation with SCLC susceptibility, or represent entirely separate clinical processes. Paraneoplastic cases establish that immune manifestations can accompany tumors, not that they mediate inherited susceptibility. Test HLA and non-HLA loci separately, and distinguish prediagnostic immune disease from cancer-associated autoimmunity.
- **Metabolic susceptibility:** Genetically proxied BMI may influence smoking behavior or metabolic and inflammatory pathways associated with SCLC. A direct metabolic mechanism is unproven; distinguish direct and mediated estimates in multivariable MR and evaluate independent metabolic phenotypes.
- **Ocular inflammation:** The negative two-SNP iridocyclitis signal may reflect shared immune variation, selection or chance. It is not grounds to propose a protective effect of cancer on the eye. No mechanistic conclusion is justified before replication.

## 6. Risk/protective interpretation

All 20 FDR-significant trait-to-SCLC records have OR > 1, indicating positive genetic association with SCLC odds for their specified exposures. Six SCLC-to-trait records have OR > 1, indicating higher odds of the specified trait outcomes; the seventh indicates lower iridocyclitis odds. None of these SCLC-to-trait records is evidence of a clinical risk factor for developing SCLC. For binary disease exposures, MR estimates generally refer to genetically influenced liability on the source scale, not the effect of acquiring the disease itself [13]. Do not rank clinical importance by the largest OR, as exposures and scales differ. The nominal tier is hypothesis-generating only and includes selected records of features that may also have a significant result under another estimator.

## 7. Practical validation and follow-up plan

1. **Reconstruct the analysis:** Retrieve original GWAS accession, ancestry, case/control definitions and exposure scales; verify threshold −8, LD clumping, allele harmonization, palindromic variants, instrument F statistics, sample overlap and FDR family. Retrieve SNP-level data rather than assuming a particular locus from identical P values.
2. **Prioritize established and reproducible signals:** Use ever-smoking as a positive-control direction; evaluate smoking dependency with independent instruments. Replicate BMI with matched scaling. Assess whether the independent GWAS actually avoids overlap with published studies.
3. **Assess shared genetic architecture:** Compare SCLC, squamous NSCLC, adenocarcinoma, aggregate NSCLC and bladder cancer with genetic correlation, locus-level colocalization where appropriate, and sensitivity analyses excluding shared smoking-associated variants. Verify cancer-free control definitions and phenotype nesting.
4. **Resolve COPD sensitivity warnings:** Use multivariable MR incorporating smoking and BMI, conditional F statistics, outlier and influence analyses, and independent spirometry-based definitions. Do not select an estimator merely because its P value is smaller.
5. **Investigate immune candidates:** Replicate bullous disorders, specific pemphigoid/pemphigus, temporal arteritis and vasculopathy phenotypes, then evaluate HLA-dependent signals and longitudinal temporal ordering. Compare prediagnostic disease with paraneoplastic and treatment-related manifestations.
6. **Investigate respiratory and ocular candidates:** Decompose broad respiratory/pleural categories; distinguish spontaneous from secondary pneumothorax. Replicate iridocyclitis with more instruments and assess ascertainment or survival bias. Collect clinically adjudicated phenotypes before proposing biological experiments.
7. **Evidence integration:** If genetic evidence survives replication and sensitivity analyses, pursue pathway-specific functional models appropriate to the implicated biology. This export supplies no single-cell, molecular or patient-level measurements, so no cell type or pathway is established here. Use the NENIA platform to retrieve additional features and full method results.

## 8. References

Targeted literature and database sources consulted for this report (6 December 2026). Links identify the actual publications; no unverified citation placeholders are included.

1. McKay JD et al. Large-scale association analysis identifies new lung cancer susceptibility loci and heterogeneity in genetic susceptibility across histological subtypes. *Nature Genetics* (2017). [DOI: 10.1038/ng.3892](https://doi.org/10.1038/ng.3892).
2. Causal relationships between lung cancer and sepsis: a genetic correlation and multivariate mendelian randomization analysis. [PMC11239446](https://pmc.ncbi.nlm.nih.gov/articles/PMC11239446/). Source for mapping GCST004746 to SCLC (2,664 cases and 21,444 controls), not validation of the present feature associations.
3. Associated Links Among Smoking, Chronic Obstructive Pulmonary Disease, and Small Cell Lung Cancer: A Pooled Analysis in the International Lung Cancer Consortium. [PMID: 26870794](https://pubmed.ncbi.nlm.nih.gov/26870794/).
4. The Shared Genetic Architectures Between Lung Cancer and Multiple Polygenic Phenotypes in Genome-Wide Association Studies. [PMID: 33771847](https://pubmed.ncbi.nlm.nih.gov/33771847/).
5. Tension hydrothorax secondary to small cell lung cancer. [DOI: 10.1002/rcr2.420](https://doi.org/10.1002/rcr2.420).
6. Small cell lung carcinoma presenting initially with recurrent pneumothoraces: a case report. [PMID: 38907267](https://pubmed.ncbi.nlm.nih.gov/38907267/); [DOI: 10.1186/s13019-024-02857-x](https://doi.org/10.1186/s13019-024-02857-x).
7. Small cell lung cancer associated with paraneoplastic bullous pemphigoid. [PMID: 24874405](https://pubmed.ncbi.nlm.nih.gov/24874405/).
8. Association between common chronic pulmonary diseases and lung cancer: Mendelian randomization analysis. [DOI: 10.1007/s12672-024-01274-9](https://doi.org/10.1007/s12672-024-01274-9).
9. Systemic vasculitis in a patient with small-cell neuroendocrine bronchial cancer. [PMID: 9864025](https://pubmed.ncbi.nlm.nih.gov/9864025/).
10. Giant Cell Arteritis/Polymyalgia Rheumatica and Atypical Pulmonary Carcinoid Tumor: A Paraneoplastic Syndrome? [PMID: 41640080](https://pubmed.ncbi.nlm.nih.gov/41640080/).
11. Obesity, metabolic factors and risk of different histological types of lung cancer: A Mendelian randomization study. [PMID: 28594918](https://pubmed.ncbi.nlm.nih.gov/28594918/).
12. Guidelines for performing Mendelian randomization investigations. [PMC7384151](https://pmc.ncbi.nlm.nih.gov/articles/PMC7384151/).
13. Mendelian randomization with a binary exposure variable: interpretation and presentation of causal estimates. [PMC6153517](https://pmc.ncbi.nlm.nih.gov/articles/PMC6153517/).
14. Causal relationships between body mass index, smoking and lung cancer: Univariable and multivariable Mendelian randomization. [PMID: 32914876](https://pubmed.ncbi.nlm.nih.gov/32914876/); [DOI: 10.1002/ijc.33292](https://doi.org/10.1002/ijc.33292).
15. Clinical and Histological Features of Small Cell Lung Cancer Paraneoplastic Inflammatory Uveitis. [PMID: 26173097](https://pubmed.ncbi.nlm.nih.gov/26173097/).

## Appendix: Full-precision exported FDR-significant statistics

All 27 records are reproduced with their original numeric strings. Missing tests are represented as NA. Feature names retain the source readable labels; the index endpoint is SCLC (GCST004746).

| ID | Feature | Direction | sample_exposure | sample_outcome | method | nsnp | beta | se | pval | fdr | or | or_lci95 | or_uci95 | heterogeneity_pval | pleiotropy_pval | mrpresso_pval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Smoking dependency | Trait → SCLC | 498623 | 24108 | Wald ratio | 1 | 1.68923775297901 | 0.180749952714205 | 9.126969306630161e-21 | 5.0408251480518403e-17 | 5.41535129612318 | 3.79987376201882 | 7.71763261020609 | NA | NA | NA |
| 2 | Non-small cell lung cancer, squamous, excluding all cancers (controls excluding all cancers) | SCLC → trait | 24108 | 380647 | Inverse variance weighted | 2 | 0.907703081805429 | 0.0992826394849861 | 6.09593386133907e-20 | 1.68339213580878e-16 | 2.47862279617765 | 2.04032499902539 | 3.01107469087825 | 0.374687672053137 | NA | NA |
| 3 | Non-small cell lung cancer, squamous, excluding all cancers (controls excluding all cancers) | Trait → SCLC | 380647 | 24108 | Wald ratio | 1 | 0.929234763275818 | 0.102909598083283 | 1.7226592054648702e-19 | 2.37856169794562e-16 | 2.53257042001623 | 2.06996552186062 | 3.09856027291505 | NA | NA | NA |
| 4 | Other diseases of the respiratory system | Trait → SCLC | 500348 | 24108 | Wald ratio | 1 | 2.89382271137569 | 0.320481049484321 | 1.7226592054648702e-19 | 2.37856169794562e-16 | 18.0622244677501 | 9.63767458968341 | 33.8508993728235 | NA | NA | NA |
| 5 | Non-small cell lung cancer, adenocarcinoma, excluding all cancers (controls excluding all cancers) | Trait → SCLC | 380968 | 24108 | Wald ratio | 1 | 1.04520703969002 | 0.11734834810972 | 5.24913000625337e-19 | 5.798189004907469e-16 | 2.84398728094666 | 2.25963721801089 | 3.57945230752852 | NA | NA | NA |
| 6 | Other diseases of pleura | Trait → SCLC | 500348 | 24108 | Wald ratio | 1 | 3.42658683594443 | 0.437170512240774 | 4.57409323772313e-15 | 3.7051968928144895e-12 | 30.7714353496813 | 13.062331523933 | 72.4894504281053 | NA | NA | NA |
| 7 | Pneumothorax | Trait → SCLC | 482368 | 24108 | Wald ratio | 1 | 1.38237672253474 | 0.176440691670613 | 4.6960670377877e-15 | 3.7051968928144895e-12 | 3.9843601013978 | 2.81948139867863 | 5.63051255633416 | NA | NA | NA |
| 8 | Malignant neoplasm of bronchus and lung, excluding all cancers (controls excluding all cancers) | SCLC → trait | 24108 | 388388 | Inverse variance weighted | 2 | 0.701249691508616 | 0.107209316966961 | 6.11334256291911e-11 | 4.22049887187528e-08 | 2.01627085025256 | 1.6341445072442 | 2.48775314762948 | 0.0209299112627298 | NA | NA |
| 9 | Malignant neoplasm of bronchus and lung, excluding all cancers (controls excluding all cancers) | Trait → SCLC | 388388 | 24108 | Weighted median | 5 | 0.986921246201386 | 0.15270514842874 | 1.0270120259081501e-10 | 6.30243046565632e-08 | 2.68296156565073 | 1.98897445227302 | 3.61909262058785 | 0.0106251890173988 | 0.958893909310367 | 0.187 |
| 10 | Small cell lung cancer, excluding all cancers (controls excluding all cancers) | SCLC → trait | 24108 | 379658 | Inverse variance weighted | 2 | 0.855626389354535 | 0.138503987571701 | 6.50709887567178e-10 | 3.59387070903353e-07 | 2.35284771784864 | 1.79348126828846 | 3.0866742135916 | 0.459410118670484 | NA | NA |
| 11 | Non-small cell lung cancer, excluding all cancers (controls excluding all cancers) | SCLC → trait | 24108 | 385195 | Inverse variance weighted | 2 | 0.746317767845784 | 0.126155634260807 | 3.3016666104848704e-09 | 1.65773678997345e-06 | 2.10921906550692 | 1.64716021724534 | 2.70089395052167 | 0.0234812898650625 | NA | NA |
| 12 | Non-small cell lung cancer, excluding all cancers (controls excluding all cancers) | Trait → SCLC | 385195 | 24108 | Weighted median | 6 | 0.887224420365529 | 0.16348668170626 | 5.73440861821054e-08 | 2.6392615665314e-05 | 2.42838012627765 | 1.76260093865144 | 3.34564104011657 | 0.0006040109528335 | 0.736856482322558 | 0.06 |
| 13 | EVER_SMOKER | Trait → SCLC | 295764 | 24108 | Inverse variance weighted | 63 | 0.657384456809087 | 0.12255428814746 | 8.13869281066839e-08 | 3.45769233794781e-05 | 1.92973841374102 | 1.51767271360229 | 2.453684718775 | 0.185274679482726 | 0.25161635699231 | 0.206 |
| 14 | Malignant neoplasm of bronchus and lung, excluding all cancers (controls excluding all cancers) | Trait → SCLC | 388388 | 24108 | Inverse variance weighted | 5 | 0.954772190373818 | 0.189624886982857 | 4.77705667778148e-07 | 0.0001884548859384 | 2.59807864817223 | 1.79159701974111 | 3.7675953842923 | 0.0106251890173988 | 0.958893909310367 | 0.187 |
| 15 | Bullous disorders | Trait → SCLC | 500348 | 24108 | Inverse variance weighted | 4 | 0.200803093253604 | 0.0420587240873542 | 1.80288091160482e-06 | 0.0006541341130534 | 1.22238405245786 | 1.12565827069597 | 1.3274213059168 | 0.537340266412349 | 0.364363115659024 | 0.517 |
| 16 | COPD | Trait → SCLC | 433208 | 24108 | Weighted mode | 21 | 1.25042816727492 | 0.188829494748162 | 1.89501101011308e-06 | 0.0006541341130534 | 3.49183772807756 | 2.41167700346158 | 5.05578927100307 | 4.39069639174676e-10 | 0.0001862713827597 | <0.001 |
| 17 | Early onset COPD | Trait → SCLC | 486813 | 24108 | Weighted median | 6 | 1.10514765269944 | 0.241534646500114 | 4.75028743850933e-06 | 0.0015432845601698 | 3.01967029836278 | 1.8808799870758 | 4.84794818035718 | 1.00609649992724e-10 | 0.153445243041199 | 0.002 |
| 18 | COPD | Trait → SCLC | 433208 | 24108 | MR Egger | 21 | 1.74557155719507 | 0.290995567702112 | 9.00559686694995e-06 | 0.0027632173053424 | 5.72917509104799 | 3.23885620555119 | 10.1342712182244 | 4.39069639174676e-10 | 0.0001862713827597 | <0.001 |
| 19 | Malignant neoplasm of bladder, excluding all cancers (controls excluding all cancers) | SCLC → trait | 24108 | 383601 | Inverse variance weighted | 2 | 0.295755017579779 | 0.0669666006486662 | 1.00332504053654e-05 | 0.0027768961552482 | 1.34414082562094 | 1.17880413574099 | 1.53266730606205 | 0.354285798139564 | NA | NA |
| 20 | Later onset COPD | Trait → SCLC | 229120 | 24108 | Weighted median | 6 | 1.14885894516756 | 0.260159979360772 | 1.00557528707161e-05 | 0.0027768961552482 | 3.15459129361987 | 1.89448187757235 | 5.25285902577987 | 1.45676714346823e-07 | 0.0826835155844693 | 0.013 |
| 21 | Bullous disorders | Trait → SCLC | 500348 | 24108 | Weighted median | 4 | 0.202141565688267 | 0.0475878818446986 | 2.15925305646503e-05 | 0.005678835538503 | 1.22402127526101 | 1.11501662740602 | 1.34368227833255 | 0.537340266412349 | 0.364363115659024 | 0.517 |
| 22 | Non-small cell lung cancer, excluding all cancers (controls excluding all cancers) | Trait → SCLC | 385195 | 24108 | Inverse variance weighted | 6 | 0.760027755036944 | 0.185498725160312 | 4.1815443449311e-05 | 0.0100876187500919 | 2.13833556925592 | 1.48653848637968 | 3.07592373062663 | 0.0006040109528335 | 0.736856482322558 | 0.06 |
| 23 | Other necrotizing vasculopathies (FG) | Trait → SCLC | 376567 | 24108 | Wald ratio | 1 | 0.703581674098901 | 0.172181668418212 | 4.3835388376282e-05 | 0.0100876187500919 | 2.02097824542115 | 1.44210752693559 | 2.83221118548947 | NA | NA | NA |
| 24 | Temporal arteritis | Trait → SCLC | 485485 | 24108 | Wald ratio | 1 | 0.52868936431779 | 0.129381733740844 | 4.38353883762821e-05 | 0.0100876187500919 | 1.69670708585992 | 1.31666386999171 | 2.18644636707879 | NA | NA | NA |
| 25 | Body-mass index, inverse-rank normalized | Trait → SCLC | 500348 | 24108 | Inverse variance weighted | 325 | 0.444210364679 | 0.110561591637021 | 5.87530357645508e-05 | 0.0129797206611046 | 1.55925846402943 | 1.25546954878796 | 1.93655589655249 | 0.131962175075794 | 0.780491155254572 | 0.11 |
| 26 | Non-small cell lung cancer, adenocarcinoma, excluding all cancers (controls excluding all cancers) | SCLC → trait | 24108 | 380968 | Inverse variance weighted | 2 | 0.776550518702886 | 0.202236272957819 | 0.0001231254596917 | 0.0261546889952987 | 2.17396028139124 | 1.46252943103434 | 3.23145859822065 | 0.0356066227699951 | NA | NA |
| 27 | Acute and subacute iridocyclitis | SCLC → trait | 24108 | 481429 | Inverse variance weighted | 2 | -0.186873202313138 | 0.0507103308330098 | 0.0002286029121414 | 0.0467619956947115 | 0.829548914600596 | 0.751063219191343 | 0.916236322231234 | 0.534669191280927 | NA | NA |
