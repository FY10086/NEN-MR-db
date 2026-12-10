# ORAI2 in neuroendocrine neoplasms

## 1. Executive summary

The strongest association in the NENIA v1.0 Gene browse export links genetically proxied higher **ORAI2** expression to higher odds of the FinnGen pancreatic neuroendocrine neoplasm (NEN) endpoint. The inverse-variance weighted (IVW) estimate was **OR 1.899** (95% CI 1.464–2.463, β = 0.6413, 29 SNPs, P = 1.315 × 10⁻⁶, FDR = 0.009056). This was the only one of 50 records with an exported FDR below 0.05. Four other estimators agreed in direction using the same 29 instruments. The exposure unit is unspecified, and the result alone cannot establish causality, a disease mechanism, or a treatment effect.

The strongest secondary finding was an inverse association in one small-cell lung cancer (SCLC) GWAS, with IVW OR 0.846 and FDR 0.156. The other SCLC dataset gave imprecise, mixed-direction estimates. The single-cell data place the highest average ORAI2 RNA expression in B cells, including pancreatic B cells. Pancreatic neuroendocrine cells also showed detectable expression. The literature search verified ORAI2’s role in store-operated calcium entry but did not identify independent ORAI2-specific validation in pancreatic NEN, gastrointestinal NEN, pulmonary NEN, or SCLC.

## 2. Full local NENIA Gene browse evidence

The export contains **10 dataset–endpoint combinations with five estimators each**. The query included all datasets and MR methods and applied no P-value or FDR filter. Endpoint names below follow NENIA’s mapping. The two Pan-NEN entries retain their distinct accessions because their source case definitions and cohort overlap could not be independently verified.

Each estimator cell reports **β / OR / P / FDR**, rounded from the export. Positive β indicates higher estimated odds with a higher ORAI2 expression proxy. WMd is weighted median, WM is weighted mode, SM is simple mode, and Egger is MR-Egger.

| NENIA dataset or endpoint | SNPs | IVW | WMd | WM | SM | Egger |
|---|---:|---|---|---|---|---|
| FinnGen pancreatic NENs | 29 | **+0.6413 / 1.899 / 1.315e−6 / 0.009056** | +0.5720 / 1.772 / 0.001202 / 0.2623 | +0.6328 / 1.883 / 0.001023 / 0.2429 | +0.7038 / 2.021 / 0.02508 / 0.7451 | +0.5446 / 1.724 / 0.01846 / 0.6843 |
| FinnGen rectal NENs | 29 | +0.4140 / 1.513 / 0.01315 / 0.6462 | +0.3512 / 1.421 / 0.1218 / 0.9804 | +0.3341 / 1.397 / 0.1620 / 0.9904 | +0.4882 / 1.629 / 0.2506 / 0.9980 | +0.1653 / 1.180 / 0.5510 / 0.9980 |
| FinnGen small intestinal NENs | 29 | +0.0809 / 1.084 / 0.3808 / 0.9809 | +0.2104 / 1.234 / 0.08652 / 0.8846 | +0.1562 / 1.169 / 0.1748 / 0.9615 | −0.0823 / 0.921 / 0.7048 / 0.9921 | +0.3291 / 1.390 / 0.03011 / 0.7121 |
| FinnGen lung NENs | 29 | −0.1162 / 0.890 / 0.3144 / 0.9848 | −0.1061 / 0.899 / 0.4915 / 0.9862 | −0.0573 / 0.944 / 0.6937 / 0.9908 | +0.0072 / 1.007 / 0.9759 / 0.9990 | +0.1370 / 1.147 / 0.4756 / 0.9855 |
| FinnGen gastric NENs | 29 | −0.0599 / 0.942 / 0.7051 / 0.9977 | −0.1938 / 0.824 / 0.3647 / 0.9950 | −0.1942 / 0.824 / 0.3753 / 0.9950 | −0.3176 / 0.728 / 0.4004 / 0.9957 | +0.0122 / 1.012 / 0.9636 / 0.9990 |
| FinnGen colorectal NENs | 29 | +0.1048 / 1.110 / 0.2147 / 0.9984 | +0.0889 / 1.093 / 0.4643 / 0.9984 | +0.0606 / 1.062 / 0.5815 / 0.9984 | −0.0824 / 0.921 / 0.6698 / 0.9984 | +0.0199 / 1.020 / 0.8869 / 0.9984 |
| SCLC, GCST004746 | 23 | −0.1671 / 0.846 / 0.001077 / 0.1557 | −0.1359 / 0.873 / 0.05322 / 0.7644 | −0.1397 / 0.870 / 0.04367 / 0.7262 | −0.2087 / 0.812 / 0.08687 / 0.8291 | −0.1435 / 0.866 / 0.1134 / 0.8595 |
| SCLC, African American dataset, GCST90624810 | 23 | +0.1005 / 1.106 / 0.6376 / 0.9999 | −0.0635 / 0.939 / 0.8270 / 0.9999 | −0.0857 / 0.918 / 0.7716 / 0.9999 | −0.2490 / 0.780 / 0.5745 / 0.9999 | −0.1040 / 0.901 / 0.7807 / 0.9999 |
| Pan-NENs, GCST90477252 | 29 | +0.0098 / 1.010 / 0.9149 / 0.9983 | +0.1285 / 1.137 / 0.3648 / 0.9898 | +0.0511 / 1.052 / 0.6800 / 0.9905 | +0.1392 / 1.149 / 0.5768 / 0.9900 | +0.0648 / 1.067 / 0.6700 / 0.9903 |
| Pan-NENs, GCST90479836 | 29 | −0.0174 / 0.983 / 0.8332 / 0.9997 | +0.1484 / 1.160 / 0.2457 / 0.9997 | +0.1392 / 1.149 / 0.2327 / 0.9997 | +0.1238 / 1.132 / 0.5422 / 0.9997 | +0.1364 / 1.146 / 0.3248 / 0.9997 |

## 3. MR direction and robustness

The pancreatic estimates were positive across all five methods, with ORs from 1.724 to 2.021 and nominal P < 0.05 throughout. NENIA labels the top pancreatic record **strong** on its sensitivity criteria. The reported diagnostics found no statistical evidence of heterogeneity, directional pleiotropy, or a global MR-PRESSO signal. These tests have limited power to detect some violations of MR assumptions, and the five estimators reuse the same instruments and outcome data.

| Dataset or endpoint | Heterogeneity P | Pleiotropy P | MR-PRESSO global P |
|---|---:|---:|---:|
| FinnGen pancreatic NENs | 0.9748 | 0.5786 | 0.982 |
| FinnGen rectal NENs | 0.9741 | 0.2614 | 0.976 |
| FinnGen small intestinal NENs | 0.3155 | **0.03828** | 0.314 |
| FinnGen lung NENs | 0.5643 | 0.1030 | 0.609 |
| FinnGen gastric NENs | 0.2568 | 0.7330 | 0.220 |
| FinnGen colorectal NENs | 0.9630 | 0.4458 | 0.958 |
| SCLC, GCST004746 | 0.9509 | 0.7401 | 0.960 |
| SCLC, GCST90624810 | 0.7873 | 0.5040 | 0.815 |
| Pan-NENs, GCST90477252 | 0.5261 | 0.6480 | 0.508 |
| Pan-NENs, GCST90479836 | 0.6480 | 0.1666 | 0.623 |

- **Rectal and small intestinal NENs.** All rectal point estimates were positive, but only IVW was nominally significant. For small intestinal NENs, only the Egger slope was nominally significant, and the reported pleiotropy P = 0.0383 warrants caution. Neither endpoint had an estimate with FDR < 0.05.
- **SCLC.** All five GCST004746 point estimates were inverse. IVW and weighted mode were nominally significant. In GCST90624810, the IVW estimate was 1.106 (95% CI 0.728–1.679), with the four other point estimates below 1. This leaves replication and any ancestry-related difference unresolved.
- **Lung, gastric, colorectal, and Pan-NEN outcomes.** All estimates in these five dataset–endpoint combinations had nominal P ≥ 0.05. The Pan-NEN IVW estimates were close to 1, and the site-specific estimates varied in direction across methods. The export provides limited evidence for a shared effect across NEN sites.

The export lacks SNP identifiers, instrument strength, cis/trans status, eQTL tissue and scaling, outcome case counts for the FinnGen analyses, harmonization details, sample overlap, and the FDR testing family. The reported sample totals therefore give little information about power for rare endpoints. These gaps also prevent assessment of whether the pancreatic association reflects ORAI2 regulation, a linked signal at the same locus, or another pathway.

## 4. Single-cell expression localization

| Group | Mean expression | Cells expressing ORAI2 | Cells | Samples containing group |
|---|---:|---:|---:|---:|
| Stomach, pooled across cell types | 0.2839 | 17.89% | 24,304 | 7 |
| Lung, pooled across cell types | 0.2199 | 22.35% | 37,335 | 15 |
| Pancreas, pooled across cell types | 0.1897 | 15.72% | 78,650 | 24 |
| Small intestine, pooled across cell types | 0.1655 | 10.60% | 66,145 | 30 |
| B cells, pooled across organs | 0.7127 | 38.57% | 16,872 | 59 |
| Plasma cells, pooled across organs | 0.4553 | 32.35% | 4,238 | 50 |
| Neuroendocrine cells, pooled across organs | 0.2151 | 22.43% | 68,754 | 73 |
| Pancreatic B cells | 0.7951 | 41.50% | 3,171 | 19 |
| Pancreatic neuroendocrine cells | 0.2524 | 25.96% | 28,693 | 24 |

Stomach had the highest pooled organ mean, while lung had the highest organ-level detection fraction. B cells had the highest pooled cell-type mean and occupied the four highest organ-by-cell-type ranks. Small intestine contributed the most B cells to the pooled row, while pancreatic B cells had the highest mean. Sample counts indicate how many samples contained each group.

Organ means depend on cell composition, and pooled cell means can give greater weight to samples contributing more cells. The displayed data lack a donor-level tumor-versus-normal comparison and a link between genotype and expression in specific compartments. They provide RNA localization context. Cell of origin, protein abundance, channel activity, and the compartment mediating the genetic association remain unresolved.

## 5. External literature and database evidence

**ORAI2 function.** ORAI2 encodes a component of calcium release-activated calcium (CRAC) channels. When endoplasmic-reticulum calcium stores are depleted, STIM proteins activate ORAI channels at the plasma membrane, enabling store-operated calcium entry (SOCE). Vaeth and colleagues showed that ORAI1 and ORAI2 form heteromeric channels and that deleting *Orai2* alone increased SOCE in naïve mouse T cells, while combined *Orai1/Orai2* deletion abolished it. Other experimental work shows that native ORAI paralogs contribute differently to calcium signal dynamics. The effect of changing ORAI2 abundance therefore depends on the channel partners and cell state. [NCBI Gene 80228](https://www.ncbi.nlm.nih.gov/gene/80228) · [Vaeth et al., DOI 10.1038/ncomms14714](https://www.nature.com/articles/ncomms14714) · [Native ORAI channel study, DOI 10.1038/s41467-020-16232-6](https://www.nature.com/articles/s41467-020-16232-6)

**Direct NEN evidence.** The targeted search did not identify a verified study demonstrating an ORAI2-specific susceptibility association, tumor-cell dependency, or functional mechanism in pancreatic, gastrointestinal, or pulmonary NENs, including SCLC. Scarpa and colleagues’ whole-genome study provides context for pancreatic neuroendocrine tumors, highlighting recurrent alterations in chromatin remodeling, DNA repair, mTOR signaling, and telomere maintenance. FinnGen’s pancreatic phenotype documentation describes a registry endpoint for neuroendocrine tumor and carcinoma of the pancreas. The linked definition is for the base phenotype, so the precise release and exclusions for the exported `EXALLC` analysis still need confirmation. [Scarpa et al., DOI 10.1038/nature21063](https://www.nature.com/articles/nature21063) · [FinnGen pancreatic phenotype](https://r8.risteys.finngen.fi/phenocode/C3_PANCREAS_NEUROENDOCRINE)

**SCLC source evidence.** The McKay study and GCST004746 provide the source SCLC outcome context. Betti and colleagues report an African ancestry SCLC subtype analysis with 157 cases and 3,590 controls, matching the export’s outcome total of 3,747 for GCST90624810. These studies establish the phenotype context for interpreting the NENIA estimates. Independent ORAI2-specific validation remains unverified. [McKay et al., PMID 28604730](https://pubmed.ncbi.nlm.nih.gov/28604730/) · [GWAS Catalog GCST004746](https://www.ebi.ac.uk/gwas/studies/GCST004746) · [Betti et al., PMID 40829600](https://pubmed.ncbi.nlm.nih.gov/40829600/) · [GWAS Catalog GCST90624810](https://www.ebi.ac.uk/gwas/studies/GCST90624810)

**Related cancer evidence.** Perturbation experiments in gastric cancer models linked ORAI2 to tumorigenicity and migration, with evidence implicating PI3K–AKT signaling and MAPK-dependent focal adhesion disassembly. A gastric adenocarcinoma transcriptomic analysis also reported ORAI2 RNA enrichment in B-cell and plasma-cell clusters. These observations provide candidate pathways and a precedent for immune-cell expression in gastric samples. Their relevance to gastric or pancreatic NEN biology remains uncertain. [Gastric cancer perturbation study](https://aacrjournals.org/cancerres/article-pdf/81/4/986/2812773/986.pdf) · [Gastric adenocarcinoma expression study, DOI 10.1038/s41598-024-73324-2](https://pmc.ncbi.nlm.nih.gov/articles/PMC11436956/)

## 6. Mechanistic hypotheses

1. **Tumor-cell calcium signaling.** In pancreatic neuroendocrine cells, altered ORAI2 abundance could change the amplitude or duration of store-operated calcium signals and affect secretion or growth. The direction of the calcium response is uncertain because it may depend on ORAI1, ORAI3, and STIM abundance.
2. **B-cell contribution.** ORAI2 regulation in pancreatic B cells could affect activation or interactions with nearby tumor cells. The same RNA pattern could arise from variation in immune-cell composition across samples. The export does not identify which explanation, if either, relates to the MR result.
3. **A different regulatory target at the locus.** The exposure instruments could tag a neighboring gene, multiple genes, or an independent disease variant in linkage disequilibrium. This could produce a consistent MR association even if ORAI2 perturbation has little effect in the relevant cells.

## 7. Practical validation plan and verification targets

1. **Verify phenotypes and reproduce the pancreatic estimate.** Obtain the exact FinnGen release, histology codes, exclusions, case and control counts, and variant-level MR inputs. Check exposure units and tissue, instrument strength, cis/trans status, allele harmonization, ancestry-matched linkage disequilibrium, and sample overlap. Recover the FDR testing family and assess whether any single variant drives the result. For the two pooled datasets, verify case composition and cohort overlap before interpreting them as Pan-NEN evidence. [NENIA source viewer](https://www.nendb.cn/eqtl) · [GWAS Catalog study documentation](https://www.ebi.ac.uk/gwas/docs/faq/)
2. **Replicate and colocalize.** Test the pancreatic association in an independent, histology-defined cohort, with separate analyses for well-differentiated pancreatic NET and poorly differentiated pancreatic neuroendocrine carcinoma where case counts permit. Fine-map and colocalize the disease association with ORAI2 and neighboring-gene eQTLs using ancestry-matched data and methods that allow multiple signals. Compare pancreas and immune-cell eQTLs where available. Replication with evidence for a shared regulatory variant would strengthen the case for prioritizing ORAI2.
3. **Verify the expressing compartment.** Use donor-level single-cell pseudobulk and spatial RNA assays in independent pancreatic NEN specimens and matched non-neoplastic tissue. Combine ORAI2 RNA in situ hybridization or validated immunohistochemistry with B-cell and neuroendocrine markers, and use pathology or genomic annotation to distinguish malignant from nonmalignant neuroendocrine cells.
4. **Test function in the compartments supported by the data.** Perturb ORAI2 with rescue in characterized pancreatic NEN models and, if supported by tissue or eQTL evidence, in B cells. Measure SOCE directly before interpreting changes in secretion, proliferation, or tumor–immune interactions. Include ORAI1 and STIM controls to determine whether the phenotype depends on CRAC-channel function.

The immediate priority is to establish whether the pancreatic association replicates and shares a regulatory variant with ORAI2 expression. The genetic and localization results together can then guide which cells and calcium-signaling readouts to test.