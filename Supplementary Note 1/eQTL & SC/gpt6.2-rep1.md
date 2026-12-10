# ORAI2 and pancreatic neuroendocrine neoplasm susceptibility: an integrated eQTL-MR and single-cell exploration

**Data source:** NENIA v1.0, eQTL & Single-Cell module; query generated 6 December 2026, 13:51:56 UTC. **Scope:** ORAI2, pancreatic NENs (`C3_PANCREAS_NEUROENDOCRINE_EXALLC`), all exported MR methods and expression groups. External evidence is based on a targeted literature search, not a systematic review. The analysis concerns susceptibility, not prognosis or treatment response.

## 1. Executive summary

Genetically proxied higher ORAI2 expression is associated with higher odds of pancreatic neuroendocrine neoplasms (NENs) in the supplied dataset. The inverse-variance weighted (IVW) estimate is OR 1.899 (95% CI 1.464–2.463; P = 1.315 × 10⁻⁶; FDR = 0.009056), based on 29 SNPs. All five estimators point in the same direction and reach nominal significance, but only IVW survives the reported FDR correction. The reported sensitivity tests do not identify statistically significant heterogeneity or directional pleiotropy.

Expression analysis provides a particularly useful distinction: stomach has the largest organ-level mean, B cell has the largest pooled cell-type mean, and pancreatic B cell has the largest mean among the 64 organ–cell-type combinations. Pancreatic neuroendocrine cells also express ORAI2. These findings motivate parallel investigation of immune-mediated and endocrine-cell-intrinsic explanations rather than assigning the genetic association to either compartment prematurely.

Published work establishes ORAI2 as a context-dependent regulator of calcium entry and identifies functions in immune cells and gastric cancer. Neuroendocrine-differentiated prostate cancer provides related expression evidence, but the targeted search did not establish an ORAI2-specific causal mechanism in pancreatic NENs or small-cell lung cancer (SCLC). ORAI2 is therefore a candidate for mechanistic investigation rather than a validated disease driver or therapeutic target.

## 2. Local NENIA eQTL-MR evidence

The exposure is an ORAI2 expression-associated genetic proxy; the outcome is pancreatic NENs, not conventional pancreatic ductal adenocarcinoma. The export reports exposure N = 27,855 and outcome N = 378,940 for each method. The latter is not a case count. Case/control breakdown, ancestry, eQTL tissue, instrument selection details and expression units are not supplied; these require confirmation before interpreting effect magnitude biologically. No P or FDR filter was applied.

| method                    |   nsnp |     beta |       se |      or |   or_lci95 |   or_uci95 |        pval |        fdr |
|:--------------------------|-------:|---------:|---------:|--------:|-----------:|-----------:|------------:|-----------:|
| Inverse variance weighted |     29 | 0.641345 | 0.132579 | 1.89903 |    1.46447 |    2.46255 | 1.31503e-06 | 0.00905616 |
| Weighted mode             |     29 | 0.632795 | 0.172647 | 1.88287 |    1.34233 |    2.64107 | 0.00102304  | 0.242942   |
| Weighted median           |     29 | 0.572048 | 0.176643 | 1.77189 |    1.25336 |    2.50495 | 0.00120181  | 0.262265   |
| MR Egger                  |     29 | 0.544633 | 0.217173 | 1.72398 |    1.12634 |    2.63872 | 0.0184616   | 0.684309   |
| Simple mode               |     29 | 0.703811 | 0.297345 | 2.02144 |    1.12864 |    3.62048 | 0.0250823   | 0.745136   |

The IVW estimate corresponds to approximately 90% higher odds per unit of genetically proxied exposure as defined by the source analysis, not a 90-percentage-point increase in absolute risk. The unit is unspecified; the result cannot be translated into a fold change in measured transcript or channel activity. The weighted mode and median estimates are similar in magnitude to IVW. MR-Egger and simple mode give wider intervals. These estimates reuse instruments and should not be treated as five independent replications. The FDR correction family is not described, so the exported adjusted values are retained rather than recalculated.

## 3. MR direction and robustness

| Diagnostic | Reported P value | Interpretation |
|---|---:|---|
| Heterogeneity | 0.974806 | No statistically detectable heterogeneity |
| Pleiotropy | 0.578585 | No statistically detectable directional pleiotropy |
| MR-PRESSO global | 0.982 | No statistically detectable global outlier/pleiotropy signal |

The export assigns a **strong** sensitivity robustness label. This is reasonable as a description of the available diagnostics and directional agreement, not a proof of valid instruments. Non-significant tests may have limited power. The repeated sensitivity values across methods should be interpreted as shared diagnostics for the association, rather than separate independent tests. SNP-level effects, F statistics, linkage disequilibrium (LD), harmonization, leave-one-out estimates, sample overlap and colocalization results are not exported. Thus instrument strength, dependence, influence of individual variants, and a shared causal signal remain unevaluated. No reverse MR evidence is supplied. MR relies on relevance, independence and exclusion restriction assumptions that cannot be fully verified from these summaries.

## 4. Single-cell expression localization

### 4.1 Organ-level expression

| organ           |   avg_expr |   pct_expr |   n_cells |   n_samples |   scaled_avg_expr |
|:----------------|-----------:|-----------:|----------:|------------:|------------------:|
| stomach         |     0.2839 |    17.8942 |     24304 |           7 |            1.5594 |
| lung            |     0.2199 |    22.3544 |     37335 |          15 |            0.117  |
| pancreas        |     0.1897 |    15.7203 |     78650 |          24 |           -0.5651 |
| small_intestine |     0.1655 |    10.5994 |     66145 |          30 |           -1.1113 |

Stomach has the highest average expression (0.2839), whereas lung has the highest detected-cell percentage (22.3544%). Pancreas ranks third in mean expression (0.1897), with 15.7203% detected cells among 78,650 cells from 24 samples. Means and detection fractions measure different properties of the expression distribution. Organ means pool cell types, so differences may reflect cell composition or technical factors rather than within-lineage regulation.

### 4.2 Pooled cell-type expression

| celltype             | dominant_organ   |   avg_expr |   pct_expr |   n_cells |   n_samples |   scaled_avg_expr |
|:---------------------|:-----------------|-----------:|-----------:|----------:|------------:|------------------:|
| B cell               | small_intestine  |     0.7127 |    38.5728 |     16872 |          59 |            3.1508 |
| Plasma cell          | small_intestine  |     0.4553 |    32.3502 |      4238 |          50 |            1.625  |
| DC                   | lung             |     0.3102 |    30.303  |       165 |          31 |            0.7647 |
| Neuroendocrine cell  | pancreas         |     0.2151 |    22.4336 |     68754 |          73 |            0.2005 |
| Innate lymphoid cell | small_intestine  |     0.183  |     9.7561 |       164 |          30 |            0.0101 |
| Endothelial cell     | pancreas         |     0.1704 |    12.8757 |     14508 |          65 |           -0.0642 |
| NK cell              | pancreas         |     0.1551 |     9.3551 |      2202 |          57 |           -0.1548 |
| Mast cell            | pancreas         |     0.1477 |     8.7316 |      1695 |          53 |           -0.1989 |
| Monocyte             | pancreas         |     0.1395 |    10.1596 |      3071 |          62 |           -0.2477 |
| Macrophage           | pancreas         |     0.1253 |    12.1446 |     15826 |          68 |           -0.3315 |
| CD4 T cell           | small_intestine  |     0.1164 |     6.7403 |     17937 |          68 |           -0.3843 |
| CD8 T cell           | pancreas         |     0.1113 |     6.5318 |     25399 |          70 |           -0.4149 |
| Pericyte             | pancreas         |     0.0839 |     6.3282 |      5278 |          56 |           -0.577  |
| Fibroblast           | small_intestine  |     0.0743 |     5.7792 |      8669 |          64 |           -0.6342 |
| Acinar cell          | pancreas         |     0.0317 |     1.4539 |      5365 |          14 |           -0.8865 |
| Epithelial cell      | small_intestine  |     0.0309 |     2.8575 |     16168 |          49 |           -0.8912 |
| Glial cell           | small_intestine  |     0.0183 |     1.626  |       123 |           3 |           -0.966  |

B cell and plasma cell have the two highest pooled means (0.7127 and 0.4553), followed by dendritic cell (DC; 0.3102) and neuroendocrine cell (0.2151). DC has only 165 cells, making estimates more sensitive to sampling. The dominant organ is the organ supplying the largest number of cells for that cell type, not the organ where its mean expression is highest. For example, small intestine supplies most B cells (7,670 of 16,872), but this is not the highest-expression B-cell compartment. The 59 B-cell samples count samples containing B cells, not samples with detected ORAI2 expression.

### 4.3 Organ-by-cell-type expression

| organ           | celltype             |   avg_expr |   pct_expr |   n_cells |   n_samples |   scaled_avg_expr |
|:----------------|:---------------------|-----------:|-----------:|----------:|------------:|------------------:|
| pancreas        | B cell               |     0.7951 |    41.5011 |      3171 |          19 |            3.3517 |
| lung            | B cell               |     0.7528 |    37.2822 |       287 |          12 |            3.1155 |
| stomach         | B cell               |     0.7273 |    38.8231 |      5744 |           7 |            2.9732 |
| small_intestine | B cell               |     0.6662 |    37.2229 |      7670 |          21 |            2.6315 |
| pancreas        | Plasma cell          |     0.5302 |    37.0079 |       127 |          14 |            1.8713 |
| stomach         | Plasma cell          |     0.4765 |    35.1167 |      1028 |           7 |            1.5711 |
| small_intestine | Plasma cell          |     0.4457 |    31.2622 |      3074 |          25 |            1.3988 |
| small_intestine | DC                   |     0.3586 |    52.9412 |        34 |           9 |            0.9124 |
| pancreas        | Innate lymphoid cell |     0.3562 |    20.5882 |        34 |          12 |            0.8989 |
| lung            | DC                   |     0.3137 |    25.8065 |        93 |           9 |            0.6614 |
| lung            | Plasma cell          |     0.2887 |    22.2222 |         9 |           4 |            0.5216 |
| stomach         | Neuroendocrine cell  |     0.2833 |    35.9294 |       963 |           7 |            0.4916 |
| stomach         | Endothelial cell     |     0.2681 |    26.6667 |       750 |           6 |            0.4064 |
| lung            | Mast cell            |     0.2646 |    16.8224 |       214 |          11 |            0.3867 |
| pancreas        | DC                   |     0.2642 |    20      |        35 |          11 |            0.3848 |
| lung            | Neuroendocrine cell  |     0.2595 |    29.1099 |     21862 |          15 |            0.3585 |
| pancreas        | Neuroendocrine cell  |     0.2524 |    25.961  |     28693 |          24 |            0.3188 |
| pancreas        | Endothelial cell     |     0.2311 |    16.6183 |      6896 |          22 |            0.1996 |
| lung            | Endothelial cell     |     0.2058 |    18.0258 |       233 |          14 |            0.0584 |
| small_intestine | NK cell              |     0.199  |    12.4764 |       529 |          16 |            0.0201 |
| stomach         | NK cell              |     0.1931 |    13.1673 |       281 |           6 |           -0.0125 |
| small_intestine | Monocyte             |     0.1921 |    14.862  |       471 |          18 |           -0.0181 |
| stomach         | DC                   |     0.1896 |    33.3333 |         3 |           2 |           -0.0323 |
| lung            | Macrophage           |     0.1872 |    24.5721 |      3272 |          15 |           -0.046  |
| lung            | Pericyte             |     0.1841 |    17.0068 |       147 |          11 |           -0.0632 |
| stomach         | Mast cell            |     0.1779 |    12.2807 |       114 |           5 |           -0.0976 |
| stomach         | Macrophage           |     0.1676 |    16.4072 |       835 |           6 |           -0.1551 |
| lung            | CD4 T cell           |     0.1675 |     9.0664 |      2967 |          13 |           -0.1561 |
| stomach         | Monocyte             |     0.1636 |    11.7117 |       333 |           7 |           -0.1775 |
| lung            | NK cell              |     0.1593 |     8.9583 |       480 |          14 |           -0.2018 |
| small_intestine | Innate lymphoid cell |     0.1479 |     7.438  |       121 |          12 |           -0.2655 |
| lung            | Fibroblast           |     0.1427 |    15.493  |       142 |          13 |           -0.2945 |
| lung            | Monocyte             |     0.1399 |    10.9718 |       638 |          15 |           -0.3102 |
| pancreas        | Mast cell            |     0.1319 |     7.4848 |      1149 |          19 |           -0.3548 |
| lung            | CD8 T cell           |     0.127  |     7.6019 |      6209 |          14 |           -0.3821 |
| stomach         | CD8 T cell           |     0.1207 |     7.3625 |      6275 |           7 |           -0.4175 |
| stomach         | CD4 T cell           |     0.1206 |     7.5887 |      5047 |           7 |           -0.418  |
| pancreas        | Monocyte             |     0.1191 |     8.1645 |      1629 |          22 |           -0.4262 |
| small_intestine | CD8 T cell           |     0.117  |     6.9186 |      5319 |          26 |           -0.4382 |
| pancreas        | NK cell              |     0.1158 |     6.5789 |       912 |          21 |           -0.4447 |
| stomach         | Pericyte             |     0.1094 |    12.1795 |       312 |           5 |           -0.4807 |
| pancreas        | Macrophage           |     0.108  |     8.4063 |      9481 |          24 |           -0.4885 |
| small_intestine | CD4 T cell           |     0.1026 |     5.9723 |      6798 |          26 |           -0.5186 |
| small_intestine | Mast cell            |     0.1005 |     5.5046 |       218 |          18 |           -0.5306 |
| pancreas        | Pericyte             |     0.0995 |     7.4087 |      2902 |          19 |           -0.5361 |
| pancreas        | Fibroblast           |     0.0965 |     7.3984 |      2879 |          21 |           -0.5526 |
| small_intestine | Endothelial cell     |     0.095  |     7.2409 |      6629 |          23 |           -0.561  |
| lung            | Epithelial cell      |     0.0942 |     8.4507 |       781 |          11 |           -0.5656 |
| small_intestine | Neuroendocrine cell  |     0.0927 |     7.3393 |     17236 |          27 |           -0.5742 |
| small_intestine | Macrophage           |     0.0926 |     8.2216 |      2238 |          23 |           -0.5745 |
| pancreas        | CD4 T cell           |     0.0913 |     4.832  |      3125 |          22 |           -0.582  |
| pancreas        | CD8 T cell           |     0.0866 |     4.6998 |      7596 |          23 |           -0.6082 |
| stomach         | Fibroblast           |     0.0815 |    10.0592 |       676 |           5 |           -0.6368 |
| pancreas        | Epithelial cell      |     0.068  |     6.4821 |      4659 |          15 |           -0.7121 |
| small_intestine | Fibroblast           |     0.0585 |     3.9823 |      4972 |          25 |           -0.7653 |
| small_intestine | Pericyte             |     0.0486 |     2.9212 |      1917 |          21 |           -0.8206 |
| pancreas        | Acinar cell          |     0.0317 |     1.4547 |      5362 |          12 |           -0.9147 |
| small_intestine | Glial cell           |     0.0183 |     1.626  |       123 |           3 |           -0.9897 |
| stomach         | Epithelial cell      |     0.0171 |     1.7072 |      1933 |           4 |           -0.9964 |
| small_intestine | Epithelial cell      |     0.0087 |     0.6936 |      8795 |          19 |           -1.0434 |
| lung            | Innate lymphoid cell |     0      |     0      |         1 |           1 |           -1.0921 |
| small_intestine | Acinar cell          |     0      |     0      |         1 |           1 |           -1.0921 |
| stomach         | Acinar cell          |     0      |     0      |         2 |           1 |           -1.0921 |
| stomach         | Innate lymphoid cell |     0      |     0      |         8 |           5 |           -1.0921 |

Pancreatic B cells have the largest mean across the exported combinations (0.7951, 41.5011% detected, 3,171 cells, 19 samples). B-cell means are also high in lung (0.7528), stomach (0.7273) and small intestine (0.6662), so the pattern is not restricted to pancreas. Pancreatic plasma cells have a mean of 0.5302 (127 cells, 14 samples), and pancreatic neuroendocrine cells have a mean of 0.2524 (25.961% detected, 28,693 cells, 24 samples). Pancreatic B-cell mean is about 3.15 times the neuroendocrine-cell mean on the supplied numerical scale; this ratio is descriptive, not a biological fold change or a differential-expression result. Stomach neuroendocrine cells (0.2833) and lung neuroendocrine cells (0.2595) have slightly higher means than pancreatic neuroendocrine cells. Small intestinal neuroendocrine cells have a lower mean (0.0927).

The highest detection fraction across combinations occurs in small intestinal DC (52.9412%), but this group contains only 34 cells. Several groups have fewer than ten cells, including zero-detection groups; these cannot establish biological absence. The scaled means are relative descriptive values within their corresponding tables, not absolute abundance or comparable effect sizes across aggregation levels. The normalization method and tissue-status composition are not specified in detail. Group-level sample counts may overlap and should not be summed as independent donors. The export does not distinguish malignant from nonmalignant neuroendocrine cells, or tumor-associated from normal pancreatic B cells. There are no donor-level contrasts, protein measurements or genotype-linked expression data. Consequently the pancreas/B-cell result prioritizes a compartment for validation without showing disease-specific upregulation or mediation.

## 5. External literature and database evidence

### 5.1 Gene identity and biological function

ORAI2 (NCBI Gene 80228) encodes ORAI calcium release-activated calcium modulator 2 [1]. Store depletion in the endoplasmic reticulum activates STIM proteins and ORAI-containing calcium channels. Calcium entry through these channels can regulate signaling, secretion and immune activation. Vaeth and colleagues demonstrated that ORAI2 can assemble with ORAI1 and attenuate CRAC channel activity in T cells [2]. Work on the endogenous ORAI family further supports distinct contributions of its members to calcium signaling [3]. Thus higher ORAI2 transcript abundance cannot be equated with higher net calcium influx; ORAI1/ORAI3 abundance, channel assembly and cellular context must be measured.

### 5.2 Direct NEN evidence and related neuroendocrine contexts

A targeted search using ORAI2 with pancreatic neuroendocrine tumor, gastroenteropancreatic NEN, carcinoid, lung neuroendocrine tumor, SCLC and neuroendocrine differentiation did not identify a verified ORAI2-specific functional study establishing pancreatic NEN susceptibility or SCLC causation. This is a search limitation, not proof that no such evidence exists. The Human Protein Atlas provides an ORAI2 carcinoid immunohistochemistry resource [4], useful for independent expression inspection; no quantitative conclusion is drawn here from that resource. A pancreatic NET whole-genome study provides disease-specific genomic context [5], but is not evidence that ORAI2 is a susceptibility gene.

A study of neuroendocrine castration-resistant prostate cancer assessed ORAI2 protein staining and reported increased expression relative to hormone-naive localized prostate cancer; ORAI2 was also elevated in adenocarcinoma CRPC [6]. Its cell experiments examined calcium-channel remodeling during enzalutamide-associated neuroendocrine differentiation, with emphasis on ZEB1 and SK3. This supports an association of ORAI2 expression with a related neuroendocrine phenotype, not an ORAI2-specific causal demonstration or evidence of pancreatic NEN initiation. Treatment-associated lineage plasticity and primary pancreatic NEN susceptibility are biologically distinct questions.

### 5.3 Related cancer and immune evidence

Functional experiments in gastric cancer implicated ORAI2 in proliferation and migration, involving PI3K/AKT signaling and MAPK-dependent focal adhesion remodeling [7]. This is direct gene-specific evidence in a different malignancy, not gastric NEN or pancreatic NEN evidence. A gastric adenocarcinoma transcriptomic study also reported ORAI2 enrichment in B cells and plasma cells [8], consistent with the pooled expression pattern in this export. That study is descriptive for immune localization and does not establish an immune mechanism in pancreatic NEN. Experimental work on murine neutrophils shows that ORAI1 and ORAI2 influence calcium signaling and immune functions in a context-dependent manner [9]; findings in neutrophils and T cells cannot be assumed to apply directly to B cells.

## 6. Mechanistic hypotheses

**Hypothesis A: pancreatic immune-cell-mediated susceptibility.** The pancreatic B-cell signal suggests investigating whether ORAI2-associated variation modifies calcium-dependent B-cell activation, antigen presentation, differentiation or cytokine output, thereby altering endocrine-cell immune surveillance. Plasma cells provide a complementary candidate compartment. The direction of immune effects and their relevance to tumor initiation are unknown. Test cell-specific eQTLs and perturb ORAI2 in B cells before proposing mediation.

**Hypothesis B: endocrine-cell-intrinsic calcium remodeling.** ORAI2 expression in pancreatic neuroendocrine cells makes altered SOCE dynamics, secretory responses and calcium-dependent transcription plausible. A change in channel composition might influence stress tolerance, survival or early transformation. This need not involve increased calcium influx. Test ORAI2 perturbation with calcium imaging, secretion assays and cell-state profiling; distinguish effects in normal endocrine cells from effects in established NEN cells.

**Hypothesis C: context-dependent growth signaling.** Gastric cancer findings motivate examining PI3K/AKT and ERK signaling after ORAI2 perturbation in pancreatic models. These pathways could affect proliferation or adhesion, but any observed phenotype in an established tumor model concerns tumor biology and does not automatically explain inherited susceptibility.

**Alternative explanation: linked regulatory variation or tissue composition.** The MR signal could reflect a nearby causal gene, LD between distinct eQTL and disease signals, or an exposure proxy operating outside the pancreas. High B-cell expression could be unrelated to the genetic association. These explanations should be actively tested rather than treated as residual caveats.

## 7. Practical validation and follow-up analysis plan

| Priority | Analysis or experiment | Decision criterion |
|---|---|---|
| 1 | Retrieve GWAS and eQTL source metadata, case counts, ancestry, tissue, exposure units and F statistics; audit LD and allele harmonization. | Verify phenotype and instrument validity before mechanistic claims. |
| 2 | Replicate cis-eQTL MR using independent compatible datasets; conduct locus-level colocalization [10], accounting for multiple causal signals and limited power. | Determine whether expression and disease signals support a shared variant; do not equate weak colocalization with proof of no effect. |
| 3 | Compare pancreatic endocrine, immune and bulk tissue eQTLs where available; evaluate neighboring genes and tissue-specific instruments. | Prioritize a plausible regulatory compartment; quantify uncertainty. |
| 4 | Reanalyze pancreas single-cell data with donor-level pseudobulk, tumor/normal labels and histology, controlling for study and cell composition. | Test reproducibility of B-cell and neuroendocrine-cell expression and disease-associated differences. |
| 5 | Validate RNA and protein with RNA in situ hybridization and antibody-validated multiplex staining (ORAI2 with CD20/CD79A, CD138, CHGA/SYP and appropriate controls). | Confirm cellular localization and distinguish immune from endocrine expression. |
| 6 | Perform ORAI2 knockdown/CRISPRi and overexpression with rescue in relevant pancreatic endocrine and NEN models; measure ORAI1/3, STIM1/2, calcium entry, viability and secretion. | Establish reproducible gene-specific phenotypes and their calcium dependence. |
| 7 | Perturb ORAI2 separately in B cells and endocrine cells; use co-culture, conditioned medium and immune-function assays. | Distinguish cell-intrinsic and non-cell-autonomous mechanisms. |
| 8 | Use appropriate initiation models and longitudinal readouts if early susceptibility is the mechanistic question. | Separate tumor initiation from progression, neuroendocrine marker expression or treatment response. |

**Conclusion:** ORAI2 is a statistically supported susceptibility candidate within the supplied pancreatic NEN analysis. The strongest expression context is pancreatic B cell, with a parallel rationale for endocrine-cell investigation. Neither localization nor available MR diagnostics identifies a causal cell type. Independent genetic replication, colocalization and cell-specific functional studies are the most informative next steps.

## 8. References

All external references below were retrieved through targeted web searches for this analysis. Links lead to identifiable publications or database records. The search is not exhaustive.

1. NCBI Gene. ORAI2 — ORAI calcium release-activated calcium modulator 2 (Homo sapiens). Gene ID 80228. https://www.ncbi.nlm.nih.gov/gene/80228
2. Vaeth M, et al. ORAI2 modulates store-operated calcium entry and T cell-mediated immunity. *Nature Communications*. 2017. PMID: 28294127. https://pubmed.ncbi.nlm.nih.gov/28294127/
3. The native ORAI channel trio underlies the diversity of Ca2+ signaling events. *Nature Communications*. 2020. PMID: 32415068. https://pubmed.ncbi.nlm.nih.gov/32415068/
4. Human Protein Atlas. Expression of ORAI2 in carcinoid. https://www.proteinatlas.org/ENSG00000160991-ORAI2/cancer/carcinoid
5. Scarpa A, et al. Whole-genome landscape of pancreatic neuroendocrine tumours. *Nature*. 2017. DOI: 10.1038/nature21063. https://www.nature.com/articles/nature21063
6. Zeb1 and SK3 Channel Are Up-Regulated in Castration-Resistant Prostate Cancer and Promote Neuroendocrine Differentiation. *Cancers*. 2021;13:2947. https://pmc.ncbi.nlm.nih.gov/articles/PMC8231145/
7. ORAI2 Promotes Gastric Cancer Tumorigenicity and Metastasis through PI3K/Akt Signaling and MAPK-Dependent Focal Adhesion Disassembly. *Cancer Research*. 2021. PMID: 33310726. https://pubmed.ncbi.nlm.nih.gov/33310726/
8. Construction of store-operated calcium entry-related gene signature for predicting prognosis and indicates immune microenvironment infiltration in stomach adenocarcinomas. 2024. https://pmc.ncbi.nlm.nih.gov/articles/PMC11436956/
9. ORAI1 and ORAI2 modulate murine neutrophil calcium signaling, cellular activation, and host defense. 2020. https://pmc.ncbi.nlm.nih.gov/articles/PMC7533673/
10. Giambartolomei C, et al. Bayesian test for colocalisation between pairs of genetic association studies using summary statistics. *PLoS Genetics*. 2014. PMID: 24830394. https://pubmed.ncbi.nlm.nih.gov/24830394/

## Appendix: exact exported numeric tables

The tables below preserve source precision. The identical repeated MR table in the export is included once.

### A. eQTL-MR

```tsv
gene	exposure	outcome	sample_exposure	sample_outcome	method	nsnp	beta	se	pval	fdr	or	or_lci95	or_uci95	heterogeneity_pval	pleiotropy_pval	mrpresso_pval	nen_cancer_type
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	Inverse variance weighted	29	0.641344795225934	0.132578578870719	1.31502737365975e-06	0.0090561551799368	1.89903297337486	1.46446616070741	2.46255347561115	0.974806074515802	0.578585188180272	0.982	Pancreatic NENs
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	Weighted mode	29	0.632795179153395	0.172646966512046	0.0010230374369221	0.242941993641503	1.88286617896321	1.34233028837252	2.64106761099893	0.974806074515802	0.578585188180272	0.982	Pancreatic NENs
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	Weighted median	29	0.572048457397776	0.176642715648504	0.0012018143053396	0.26226484040297	1.77189298367243	1.25336098968304	2.50494851158686	0.974806074515802	0.578585188180272	0.982	Pancreatic NENs
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	MR Egger	29	0.544632972770706	0.21717316523368	0.0184615774850122	0.684309106757951	1.72397552028615	1.12634014750014	2.63871584542406	0.974806074515802	0.578585188180272	0.982	Pancreatic NENs
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	Simple mode	29	0.703811056089618	0.297345004501517	0.0250822733014103	0.745135543013709	2.02144187460634	1.12864166948676	3.62048235758491	0.974806074515802	0.578585188180272	0.982	Pancreatic NENs
```

### B. Organ expression

```tsv
organ	avg_expr	pct_expr	n_cells	n_samples	scaled_avg_expr
stomach	0.2839	17.8942	24304	7	1.5594
lung	0.2199	22.3544	37335	15	0.117
pancreas	0.1897	15.7203	78650	24	-0.5651
small_intestine	0.1655	10.5994	66145	30	-1.1113
```

### C. Pooled cell-type expression

```tsv
celltype	dominant_organ	avg_expr	pct_expr	n_cells	n_samples	scaled_avg_expr
B cell	small_intestine	0.7127	38.5728	16872	59	3.1508
Plasma cell	small_intestine	0.4553	32.3502	4238	50	1.625
DC	lung	0.3102	30.303	165	31	0.7647
Neuroendocrine cell	pancreas	0.2151	22.4336	68754	73	0.2005
Innate lymphoid cell	small_intestine	0.183	9.7561	164	30	0.0101
Endothelial cell	pancreas	0.1704	12.8757	14508	65	-0.0642
NK cell	pancreas	0.1551	9.3551	2202	57	-0.1548
Mast cell	pancreas	0.1477	8.7316	1695	53	-0.1989
Monocyte	pancreas	0.1395	10.1596	3071	62	-0.2477
Macrophage	pancreas	0.1253	12.1446	15826	68	-0.3315
CD4 T cell	small_intestine	0.1164	6.7403	17937	68	-0.3843
CD8 T cell	pancreas	0.1113	6.5318	25399	70	-0.4149
Pericyte	pancreas	0.0839	6.3282	5278	56	-0.577
Fibroblast	small_intestine	0.0743	5.7792	8669	64	-0.6342
Acinar cell	pancreas	0.0317	1.4539	5365	14	-0.8865
Epithelial cell	small_intestine	0.0309	2.8575	16168	49	-0.8912
Glial cell	small_intestine	0.0183	1.626	123	3	-0.966
```

### D. Organ-by-cell-type expression

```tsv
organ	celltype	avg_expr	pct_expr	n_cells	n_samples	scaled_avg_expr
pancreas	B cell	0.7951	41.5011	3171	19	3.3517
lung	B cell	0.7528	37.2822	287	12	3.1155
stomach	B cell	0.7273	38.8231	5744	7	2.9732
small_intestine	B cell	0.6662	37.2229	7670	21	2.6315
pancreas	Plasma cell	0.5302	37.0079	127	14	1.8713
stomach	Plasma cell	0.4765	35.1167	1028	7	1.5711
small_intestine	Plasma cell	0.4457	31.2622	3074	25	1.3988
small_intestine	DC	0.3586	52.9412	34	9	0.9124
pancreas	Innate lymphoid cell	0.3562	20.5882	34	12	0.8989
lung	DC	0.3137	25.8065	93	9	0.6614
lung	Plasma cell	0.2887	22.2222	9	4	0.5216
stomach	Neuroendocrine cell	0.2833	35.9294	963	7	0.4916
stomach	Endothelial cell	0.2681	26.6667	750	6	0.4064
lung	Mast cell	0.2646	16.8224	214	11	0.3867
pancreas	DC	0.2642	20.0	35	11	0.3848
lung	Neuroendocrine cell	0.2595	29.1099	21862	15	0.3585
pancreas	Neuroendocrine cell	0.2524	25.961	28693	24	0.3188
pancreas	Endothelial cell	0.2311	16.6183	6896	22	0.1996
lung	Endothelial cell	0.2058	18.0258	233	14	0.0584
small_intestine	NK cell	0.199	12.4764	529	16	0.0201
stomach	NK cell	0.1931	13.1673	281	6	-0.0125
small_intestine	Monocyte	0.1921	14.862	471	18	-0.0181
stomach	DC	0.1896	33.3333	3	2	-0.0323
lung	Macrophage	0.1872	24.5721	3272	15	-0.046
lung	Pericyte	0.1841	17.0068	147	11	-0.0632
stomach	Mast cell	0.1779	12.2807	114	5	-0.0976
stomach	Macrophage	0.1676	16.4072	835	6	-0.1551
lung	CD4 T cell	0.1675	9.0664	2967	13	-0.1561
stomach	Monocyte	0.1636	11.7117	333	7	-0.1775
lung	NK cell	0.1593	8.9583	480	14	-0.2018
small_intestine	Innate lymphoid cell	0.1479	7.438	121	12	-0.2655
lung	Fibroblast	0.1427	15.493	142	13	-0.2945
lung	Monocyte	0.1399	10.9718	638	15	-0.3102
pancreas	Mast cell	0.1319	7.4848	1149	19	-0.3548
lung	CD8 T cell	0.127	7.6019	6209	14	-0.3821
stomach	CD8 T cell	0.1207	7.3625	6275	7	-0.4175
stomach	CD4 T cell	0.1206	7.5887	5047	7	-0.418
pancreas	Monocyte	0.1191	8.1645	1629	22	-0.4262
small_intestine	CD8 T cell	0.117	6.9186	5319	26	-0.4382
pancreas	NK cell	0.1158	6.5789	912	21	-0.4447
stomach	Pericyte	0.1094	12.1795	312	5	-0.4807
pancreas	Macrophage	0.108	8.4063	9481	24	-0.4885
small_intestine	CD4 T cell	0.1026	5.9723	6798	26	-0.5186
small_intestine	Mast cell	0.1005	5.5046	218	18	-0.5306
pancreas	Pericyte	0.0995	7.4087	2902	19	-0.5361
pancreas	Fibroblast	0.0965	7.3984	2879	21	-0.5526
small_intestine	Endothelial cell	0.095	7.2409	6629	23	-0.561
lung	Epithelial cell	0.0942	8.4507	781	11	-0.5656
small_intestine	Neuroendocrine cell	0.0927	7.3393	17236	27	-0.5742
small_intestine	Macrophage	0.0926	8.2216	2238	23	-0.5745
pancreas	CD4 T cell	0.0913	4.832	3125	22	-0.582
pancreas	CD8 T cell	0.0866	4.6998	7596	23	-0.6082
stomach	Fibroblast	0.0815	10.0592	676	5	-0.6368
pancreas	Epithelial cell	0.068	6.4821	4659	15	-0.7121
small_intestine	Fibroblast	0.0585	3.9823	4972	25	-0.7653
small_intestine	Pericyte	0.0486	2.9212	1917	21	-0.8206
pancreas	Acinar cell	0.0317	1.4547	5362	12	-0.9147
small_intestine	Glial cell	0.0183	1.626	123	3	-0.9897
stomach	Epithelial cell	0.0171	1.7072	1933	4	-0.9964
small_intestine	Epithelial cell	0.0087	0.6936	8795	19	-1.0434
lung	Innate lymphoid cell	0.0	0.0	1	1	-1.0921
small_intestine	Acinar cell	0.0	0.0	1	1	-1.0921
stomach	Acinar cell	0.0	0.0	2	1	-1.0921
stomach	Innate lymphoid cell	0.0	0.0	8	5	-1.0921
```
