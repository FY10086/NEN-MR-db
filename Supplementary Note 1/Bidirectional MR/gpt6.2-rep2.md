# NENIA bidirectional MR exploration of small-cell lung cancer

## 1. Executive summary

**Smoking dependency was the strongest association in the NENIA v1.0 query for `GCST004746_Lung_cancer`.** Genetically proxied smoking dependency was associated with higher odds of small-cell lung cancer (SCLC) in a one-SNP Wald ratio analysis (OR 5.415, 95% CI 3.800–7.718, P = 9.127 × 10⁻²¹, FDR = 5.041 × 10⁻¹⁷). Robustness was **limited** because the estimate depended on a single instrument. External SCLC epidemiology supports the broader association with cigarette smoking. The magnitude and specificity of the smoking-dependency estimate remain uncertain. [International Lung Cancer Consortium pooled analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC4740296/)

The export contains all 27 records with FDR < 0.05 from the 5,523-record query, including 20 Trait → NEN and seven NEN → Trait records. The strongest association in the opposite analysis direction was SCLC liability → squamous non-small cell lung cancer. The same-pair reverse analysis for smoking dependency cannot be evaluated from this export. The GWAS Catalog accession and source study identify the query endpoint as SCLC. [GWAS Catalog GCST004746](https://www.ebi.ac.uk/gwas/studies/GCST004746), [McKay et al., PMID 28604730](https://pubmed.ncbi.nlm.nih.gov/28604730/)

## 2. NENIA MR results

### FDR < 0.05

Rows are in ascending FDR order. **T→N** means the listed trait is the exposure and SCLC is the outcome. **N→T** means SCLC liability is the exposure and the listed trait is the outcome. *N* is the reported exposure/outcome GWAS sample size. Beta is the log-odds estimate and SE is its standard error. **H / Pl / MP** are the reported heterogeneity, pleiotropy, and MR-PRESSO global P values, respectively. A dash indicates an unavailable statistic. Values are rounded for readability.

**IVW** = inverse variance weighted. In the trait column, **†** denotes the source label’s “excluding all cancers (controls excluding all cancers)” qualifier. It describes the control definition.

| # | Clinical feature | Direction | Method | SNPs | N exposure/outcome | Beta (SE) | OR (95% CI) | P | FDR | H / Pl / MP |
|---:|---|:---:|---|---:|---:|---:|---|---:|---:|---|
| 1 | Smoking dependency | T→N | Wald ratio | 1 | 498,623 / 24,108 | 1.6892 (0.1807) | 5.415 (3.800–7.718) | 9.127e−21 | 5.041e−17 | — / — / — |
| 2 | Non-small cell lung cancer, squamous† | N→T | IVW | 2 | 24,108 / 380,647 | 0.9077 (0.0993) | 2.479 (2.040–3.011) | 6.096e−20 | 1.683e−16 | 0.3747 / — / — |
| 3 | Non-small cell lung cancer, squamous† | T→N | Wald ratio | 1 | 380,647 / 24,108 | 0.9292 (0.1029) | 2.533 (2.070–3.099) | 1.723e−19 | 2.379e−16 | — / — / — |
| 4 | Other diseases of the respiratory system | T→N | Wald ratio | 1 | 500,348 / 24,108 | 2.8938 (0.3205) | 18.062 (9.638–33.851) | 1.723e−19 | 2.379e−16 | — / — / — |
| 5 | Non-small cell lung cancer, adenocarcinoma† | T→N | Wald ratio | 1 | 380,968 / 24,108 | 1.0452 (0.1173) | 2.844 (2.260–3.579) | 5.249e−19 | 5.798e−16 | — / — / — |
| 6 | Other diseases of pleura | T→N | Wald ratio | 1 | 500,348 / 24,108 | 3.4266 (0.4372) | 30.771 (13.062–72.489) | 4.574e−15 | 3.705e−12 | — / — / — |
| 7 | Pneumothorax | T→N | Wald ratio | 1 | 482,368 / 24,108 | 1.3824 (0.1764) | 3.984 (2.819–5.631) | 4.696e−15 | 3.705e−12 | — / — / — |
| 8 | Malignant neoplasm of bronchus and lung† | N→T | IVW | 2 | 24,108 / 388,388 | 0.7012 (0.1072) | 2.016 (1.634–2.488) | 6.113e−11 | 4.220e−08 | 0.02093 / — / — |
| 9 | Malignant neoplasm of bronchus and lung† | T→N | Weighted median | 5 | 388,388 / 24,108 | 0.9869 (0.1527) | 2.683 (1.989–3.619) | 1.027e−10 | 6.302e−08 | 0.01063 / 0.9589 / 0.187 |
| 10 | Small cell lung cancer† | N→T | IVW | 2 | 24,108 / 379,658 | 0.8556 (0.1385) | 2.353 (1.793–3.087) | 6.507e−10 | 3.594e−07 | 0.4594 / — / — |
| 11 | Non-small cell lung cancer† | N→T | IVW | 2 | 24,108 / 385,195 | 0.7463 (0.1262) | 2.109 (1.647–2.701) | 3.302e−09 | 1.658e−06 | 0.02348 / — / — |
| 12 | Non-small cell lung cancer† | T→N | Weighted median | 6 | 385,195 / 24,108 | 0.8872 (0.1635) | 2.428 (1.763–3.346) | 5.734e−08 | 2.639e−05 | 0.0006040 / 0.7369 / 0.060 |
| 13 | EVER_SMOKER | T→N | IVW | 63 | 295,764 / 24,108 | 0.6574 (0.1226) | 1.930 (1.518–2.454) | 8.139e−08 | 3.458e−05 | 0.1853 / 0.2516 / 0.206 |
| 14 | Malignant neoplasm of bronchus and lung† | T→N | IVW | 5 | 388,388 / 24,108 | 0.9548 (0.1896) | 2.598 (1.792–3.768) | 4.777e−07 | 0.0001885 | 0.01063 / 0.9589 / 0.187 |
| 15 | Bullous disorders | T→N | IVW | 4 | 500,348 / 24,108 | 0.2008 (0.0421) | 1.222 (1.126–1.327) | 1.803e−06 | 0.0006541 | 0.5373 / 0.3644 / 0.517 |
| 16 | COPD | T→N | Weighted mode | 21 | 433,208 / 24,108 | 1.2504 (0.1888) | 3.492 (2.412–5.056) | 1.895e−06 | 0.0006541 | 4.391e−10 / 0.0001863 / <0.001 |
| 17 | Early onset COPD | T→N | Weighted median | 6 | 486,813 / 24,108 | 1.1051 (0.2415) | 3.020 (1.881–4.848) | 4.750e−06 | 0.001543 | 1.006e−10 / 0.1534 / 0.002 |
| 18 | COPD | T→N | MR Egger | 21 | 433,208 / 24,108 | 1.7456 (0.2910) | 5.729 (3.239–10.134) | 9.006e−06 | 0.002763 | 4.391e−10 / 0.0001863 / <0.001 |
| 19 | Malignant neoplasm of bladder† | N→T | IVW | 2 | 24,108 / 383,601 | 0.2958 (0.0670) | 1.344 (1.179–1.533) | 1.003e−05 | 0.002777 | 0.3543 / — / — |
| 20 | Later onset COPD | T→N | Weighted median | 6 | 229,120 / 24,108 | 1.1489 (0.2602) | 3.155 (1.894–5.253) | 1.006e−05 | 0.002777 | 1.457e−07 / 0.08268 / 0.013 |
| 21 | Bullous disorders | T→N | Weighted median | 4 | 500,348 / 24,108 | 0.2021 (0.0476) | 1.224 (1.115–1.344) | 2.159e−05 | 0.005679 | 0.5373 / 0.3644 / 0.517 |
| 22 | Non-small cell lung cancer† | T→N | IVW | 6 | 385,195 / 24,108 | 0.7600 (0.1855) | 2.138 (1.487–3.076) | 4.182e−05 | 0.01009 | 0.0006040 / 0.7369 / 0.060 |
| 23 | Other necrotizing vasculopathies (FG) | T→N | Wald ratio | 1 | 376,567 / 24,108 | 0.7036 (0.1722) | 2.021 (1.442–2.832) | 4.384e−05 | 0.01009 | — / — / — |
| 24 | Temporal arteritis | T→N | Wald ratio | 1 | 485,485 / 24,108 | 0.5287 (0.1294) | 1.697 (1.317–2.186) | 4.384e−05 | 0.01009 | — / — / — |
| 25 | Body-mass index, inverse-rank normalized | T→N | IVW | 325 | 500,348 / 24,108 | 0.4442 (0.1106) | 1.559 (1.255–1.937) | 5.875e−05 | 0.01298 | 0.1320 / 0.7805 / 0.110 |
| 26 | Non-small cell lung cancer, adenocarcinoma† | N→T | IVW | 2 | 24,108 / 380,968 | 0.7766 (0.2022) | 2.174 (1.463–3.231) | 1.231e−04 | 0.02615 | 0.03561 / — / — |
| 27 | Acute and subacute iridocyclitis | N→T | IVW | 2 | 24,108 / 481,429 | −0.1869 (0.0507) | 0.830 (0.751–0.916) | 2.286e−04 | 0.04676 | 0.5347 / — / — |

### Nominally significant records

The export reports 231 records with P < 0.05 and FDR ≥ 0.05, including 123 with OR > 1 and 108 with OR < 1. The lists below contain 20 per OR category. Each listed feature represents the method with the smallest P for that feature and analysis direction. The NENIA platform provides the remaining nominal records and lets users search or filter features that met neither threshold.

**Trait → NEN, OR > 1**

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

**NEN → Trait, OR > 1**

- Cluster headache, wide
- Other diseases of blood and blood-forming organs, wide
- Benign neoplasm: Bronchus and lung
- Noninfective disorders of pinna
- Unspecified chronic bronchitis
- Carcinoma in situ of skin (controls excluding all cancers)
- Cluster headache, strict, including avohilmo
- Adrenogenital disorders
- Respiratory tuberculosis

**Trait → NEN, OR < 1**

- Vascular dementia (undefined)
- Alzheimer’s disease (Atypical or mixed) (more control exclusions)
- Dementia due to Parkinson's disease (more control exclusions)
- Any dementia (more control exclusions)
- Alzheimer disease
- Alzheimer’s disease, wide definition

**NEN → Trait, OR < 1**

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

- **Smoking dependency → SCLC.** The single-SNP estimate has **limited** robustness. Heterogeneity, pleiotropy, MR-PRESSO and same-pair method concordance are unavailable. Without variant-level data, the instrument’s strength, specificity to smoking dependency, and possible effects through smoking intensity or other pathways remain uncertain.
- **Top association in the opposite analysis direction.** SCLC liability → squamous non-small cell lung cancer used two SNPs (IVW OR 2.479, 95% CI 2.040–3.011). It addresses a different exposure–outcome pair. The squamous → SCLC row does swap the phenotypes for the squamous pair. Both directions have **limited** robustness, and shared genetic susceptibility can produce positive estimates in both.
- **COPD and broad lung cancer phenotypes.** Multiple methods gave positive estimates for some pairs. The COPD results show strong heterogeneity signals and small pleiotropy and MR-PRESSO P values. Both onset-specific COPD phenotypes also show heterogeneity and small MR-PRESSO P values. Broad bronchus/lung cancer and broad NSCLC show heterogeneity in both directions. Estimates from methods using the same instruments are correlated.
- **EVER_SMOKER and BMI.** These analyses used 63 and 325 SNPs, respectively. The available diagnostics provide less evidence of instrument inconsistency than in the COPD analyses. Instrument validity, exposure scaling, and independence from published samples still require verification. MR alone cannot establish causality, a mechanism, or an intervention effect.

## 4. Feature definitions, direct SCLC evidence, and local MR direction

Direct SCLC evidence below ranges from case reports to pooled epidemiology, subtype genetics, and prior MR. “Unverified” means that the targeted literature search did not establish direct evidence for the specific phenotype and direction.

| Focus feature | Phenotype and external evidence | Local MR direction |
|---|---|---|
| Smoking dependency | Liability to dependence on smoking. The source instrument and dependence measure require verification. Pooled SCLC data show associations with smoking history and exposure intensity, providing direct SCLC evidence for tobacco exposure. The specific dependency phenotype remains unverified. [ILCCO pooled analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC4740296/) | Dependency → higher SCLC odds, row 1 |
| Non-small cell lung cancer, squamous† | A histology-specific squamous carcinoma phenotype. The lung cancer GWAS directly compares genetic susceptibility across histologies, including SCLC. The FinnGen definition documents the cancer exclusions among controls. [McKay et al.](https://pubmed.ncbi.nlm.nih.gov/28604730/), [FinnGen endpoint](https://r9.risteys.finngen.fi/endpoints/C3_NSCLC_SQUAM_EXALLC) | Higher odds in both analysis directions, rows 2–3 |
| Other diseases of the respiratory system | A broad respiratory registry category. Direct evidence linking the exact composite to incident SCLC is unverified. COPD epidemiology covers a different phenotype. [ILCCO pooled analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC4740296/) | Respiratory composite → higher SCLC odds, row 4 |
| Non-small cell lung cancer, adenocarcinoma† | A histology-specific lung adenocarcinoma phenotype. Subtype GWAS evidence supports studying shared and distinct susceptibility with SCLC. Evidence that either diagnosis produces the other is unverified. [McKay et al.](https://pubmed.ncbi.nlm.nih.gov/28604730/) | Higher odds in both analysis directions, rows 5 and 26 |
| Other diseases of pleura | A composite of conditions affecting the pleural membranes. Pleural effusion has been documented in SCLC cohorts. That evidence concerns presentation and prognosis, and the exact registry composite as an antecedent exposure remains unverified. [SCLC pleural-effusion cohort, PMID 26323029](https://pubmed.ncbi.nlm.nih.gov/26323029/) | Pleural composite → higher SCLC odds, row 6 |
| Pneumothorax | Air in the pleural space. SCLC case reports describe recurrent pneumothorax at presentation and pneumothorax during chemotherapy. They establish co-occurrence and leave antecedent susceptibility uncertain. [PMID 38907267](https://pubmed.ncbi.nlm.nih.gov/38907267/), [PMID 1322814](https://pubmed.ncbi.nlm.nih.gov/1322814/) | Pneumothorax → higher SCLC odds, row 7 |
| Malignant neoplasm of bronchus and lung† | A site-based cancer phenotype. SCLC is a bronchopulmonary malignancy, making case-definition overlap plausible. The extent of participant and case overlap is unverified. [McKay et al.](https://pubmed.ncbi.nlm.nih.gov/28604730/), [FinnGen endpoint browser](https://geneviz.aalto.fi/endpoint_browser_2.0/?endpoint=C3_CANCER_EXALLC) | Higher odds in both analysis directions, rows 8, 9 and 14 |
| Small cell lung cancer† | A FinnGen registry phenotype for the same disease as the query SCLC endpoint, with a cancer-excluded control group. The association is consistent with shared disease liability across two ascertainment schemes. Sample independence requires verification. [GWAS Catalog](https://www.ebi.ac.uk/gwas/studies/GCST004746), [FinnGen SCLC endpoint](https://r9.risteys.finngen.fi/endpoints/C3_SCLC_EXALLC) | Query SCLC → higher odds of FinnGen SCLC, row 10 |
| Non-small cell lung cancer† | An aggregate of non-small cell histologies. Subtype genetics provides direct SCLC comparison data. The aggregate may obscure histology-specific overlap, and a disease-to-disease effect is unverified. [McKay et al.](https://pubmed.ncbi.nlm.nih.gov/28604730/) | Higher odds in both analysis directions, rows 11, 12 and 22 |
| EVER_SMOKER | An ever-smoking phenotype. The survey wording and minimum exposure threshold require source verification. Pooled case–control evidence directly links smoking history to SCLC. [ILCCO pooled analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC4740296/) | Ever-smoking liability → higher SCLC odds, row 13 |
| Bullous disorders | A skin and subcutaneous tissue category covering blistering disorders. A paraneoplastic bullous pemphigoid case documents SCLC co-occurrence for one subtype. Evidence for a prediagnostic association across the broader category is unverified. [PMID 24874405](https://pubmed.ncbi.nlm.nih.gov/24874405/) | Bullous disorders → higher SCLC odds, rows 15 and 21 |
| COPD | Chronic obstructive pulmonary disease. A pooled analysis directly examined physician-diagnosed COPD, smoking, and SCLC in 4,346 SCLC cases and 37,942 cancer-free controls. The NENIA diagnostics leave the smoking-independent genetic estimate uncertain. [ILCCO pooled analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC4740296/) | COPD → higher SCLC odds, rows 16 and 18 |
| Early onset COPD | COPD classified by an earlier age at onset or diagnosis in the source GWAS. The cutoff requires verification. Direct SCLC data for the exact onset stratum are unverified. [All-onset COPD and SCLC evidence](https://pmc.ncbi.nlm.nih.gov/articles/PMC4740296/) | Early onset COPD → higher SCLC odds, row 17 |
| Malignant neoplasm of bladder† | A site-based bladder malignancy phenotype. SCLC survivor studies provide context on second primary malignancies. A bladder-specific association in the exported liability direction remains unverified. The export supplies no bladder histology restriction. [SCLC survivor registry study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9907942/) | SCLC liability → higher bladder cancer odds, row 19 |
| Later onset COPD | COPD classified by a later age at onset or diagnosis. The cutoff requires verification. Direct SCLC data for the exact onset stratum are unverified. [All-onset COPD and SCLC evidence](https://pmc.ncbi.nlm.nih.gov/articles/PMC4740296/) | Later onset COPD → higher SCLC odds, row 20 |
| Other necrotizing vasculopathies (FG) | A grouped vascular phenotype whose component diagnoses require source verification. A report of cutaneous vasculitis during SCLC chemoradiotherapy supplies treatment-related context. Direct evidence for the exported antecedent phenotype is unverified. [PMID 36812276](https://pubmed.ncbi.nlm.nih.gov/36812276/) | Necrotizing vasculopathies → higher SCLC odds, row 23 |
| Temporal arteritis | An inflammatory arterial phenotype commonly associated with giant cell arteritis. Direct evidence for the coded phenotype as an antecedent of SCLC is unverified. | Temporal arteritis → higher SCLC odds, row 24 |
| Body-mass index, inverse-rank normalized | BMI expressed on a transformed rank scale. Prior SCLC-specific MR reported a positive association that attenuated after jointly modeling smoking behaviors. The studies may share outcome data, so this is corroboration in the literature with uncertain replication independence. [Zhou et al., PMID 32914876](https://pubmed.ncbi.nlm.nih.gov/32914876/) | Transformed BMI → higher SCLC odds, row 25 |
| Acute and subacute iridocyclitis | Inflammation of the iris and ciliary body, a form of anterior uveitis. Anterior uveitis has been reported in an SCLC case with a suspected paraneoplastic syndrome. That observation does not establish the inverse population-level association in NENIA. [SCLC case with anterior uveitis](https://pmc.ncbi.nlm.nih.gov/articles/PMC3603971/) | SCLC liability → lower iridocyclitis odds, row 27 |

## 5. Cautious mechanism hypotheses

- **Tobacco exposure and lung injury.** Smoking dependency may increase cumulative smoke exposure, which could account for part of the SCLC signal. Shared smoking-related liability could also contribute to COPD, some pleural or respiratory diagnoses, pneumothorax, and multiple lung cancer histologies. The current data leave the contributions of cumulative exposure, underlying lung injury, and instrument pleiotropy unresolved.
- **Cancer phenotype overlap and ascertainment.** Shared risk variants, overlapping bronchopulmonary case definitions, or the use of cancer-excluded controls could contribute to the lung cancer associations. For bladder cancer, shared smoking exposure and selection related to survival or cancer ascertainment are testable explanations.
- **Inflammatory and ocular phenotypes.** Immune-related variants could influence both cancer susceptibility and inflammatory diagnoses. Diagnosis around cancer workup or therapy could also help explain clinical co-occurrence in case reports. For iridocyclitis, the two-SNP signal leaves pleiotropy and ascertainment plausible explanations for the inverse estimate.
- **Adiposity.** Smoking behavior may account for part of the BMI association. Metabolic or inflammatory pathways are additional hypotheses, with no mediator identified by this export.

The export contains no single-cell measurements. If expression data are added, they can help localize a candidate signal to a cell population. Establishing a molecular mechanism requires independent functional evidence.

## 6. Risk and protective interpretation

All 20 FDR-significant **Trait → NEN** estimates point toward higher modeled odds of SCLC. Six of the seven **NEN → Trait** estimates point toward higher odds of the corresponding trait outcome. The seventh points toward lower odds of acute and subacute iridocyclitis. That inverse estimate concerns an ocular outcome and provides no evidence that iridocyclitis reduces SCLC odds.

For binary GWAS exposures, the OR concerns genetically proxied liability on the source model’s scale. For inverse-rank-normalized BMI, the OR applies to the transformed exposure scale. The estimates cannot be read as changes in absolute risk, compared as a ranking of clinical effect sizes, or used to predict the effect of treatment. The nominal records are exploratory.

## 7. Research directions and validation

1. **Audit the smoking-dependency instrument.** Recover its variant ID, effect allele, exposure effect and SE, instrument strength, and phenotype definition. Check allele harmonization and associations with smoking initiation, intensity and cessation. Test locus colocalization where summary statistics support it, then seek independent SCLC replication.
2. **Run the same-pair reverse analysis.** Use SCLC liability as exposure and the same smoking-dependency phenotype as outcome. Report instrument strength, power, and uncertainty in both directions. An underpowered result leaves direction unresolved.
3. **Resolve cancer endpoint overlap.** Verify case definitions, histology, control exclusions, ancestry and participant overlap for each source GWAS. Repeat comparisons using independent, histologically defined datasets and inspect whether individual shared loci drive the estimates.
4. **Separate COPD, tobacco exposure and adiposity.** Verify the onset cutoffs and compare onset strata on compatible scales. Where conditional instrument strength supports it, fit multivariable models with smoking traits, COPD and BMI. Use leave-one-out and locus-level checks to investigate the COPD diagnostic signals.
5. **Validate the sparse signals with diagnosis timing.** For pleural disease, pneumothorax, bullous disorders, vasculopathies, and iridocyclitis, distinguish diagnoses recorded before SCLC from those recorded during workup or after treatment. For bladder cancer, separate incident second primaries from synchronous diagnoses and account for smoking and competing mortality.

## 8. References and verification targets

- **Endpoint identity and histology.** Check the accession and source study for the case–control composition, then match each FinnGen definition to the release used by NENIA. [GWAS Catalog GCST004746](https://www.ebi.ac.uk/gwas/studies/GCST004746), [McKay et al., PMID 28604730](https://pubmed.ncbi.nlm.nih.gov/28604730/), [FinnGen phenotype example](https://r9.risteys.finngen.fi/endpoints/C3_NSCLC_SQUAM_EXALLC)
- **External SCLC evidence.** The pooled smoking/COPD analysis and the published BMI analysis provide the closest comparisons for the corresponding traits. Check outcome-sample reuse before interpreting agreement as independent replication. [ILCCO pooled analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC4740296/), [Zhou et al., PMID 32914876](https://pubmed.ncbi.nlm.nih.gov/32914876/)
- **NENIA verification.** Use the platform for the remaining nominal records and for features that met neither threshold. Obtain the source GWAS metadata and harmonized SNP-level results to verify exposure scales, diagnose instrument overlap, and evaluate sensitivity analyses.