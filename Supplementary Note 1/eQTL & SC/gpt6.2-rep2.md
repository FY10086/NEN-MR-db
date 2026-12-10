# ORAI2 and pancreatic neuroendocrine neoplasms

*NENIA v1.0 · eQTL & Single-Cell · Current query result*

## 1. Executive summary

Genetically proxied higher **ORAI2 expression** was associated with higher odds of the pancreatic neuroendocrine neoplasm (NEN) endpoint in NENIA. The inverse-variance weighted (IVW) estimate was **OR 1.90** (95% CI 1.46–2.46, P = 1.32 × 10⁻⁶, FDR = 0.0091, 29 SNPs). All five estimators pointed in the same direction, and only IVW passed an FDR threshold of 0.05. The association warrants independent replication and locus-level colocalization before attributing it to ORAI2.

In the single-cell data, pancreatic B cells had the highest mean ORAI2 expression among the reported organ–cell-type combinations. Pancreatic neuroendocrine cells also showed detectable expression. These observations identify two compartments for follow-up and leave the cell type underlying the genetic association unresolved. The literature search identified descriptive carcinoid staining and experimental evidence for ORAI2 function in calcium signaling and gastric cancer models. It did not verify a peer-reviewed study establishing an ORAI2-specific contribution to pancreatic NEN susceptibility or tumor biology.

## 2. NENIA eQTL-MR result interpretation

The outcome was `C3_PANCREAS_NEUROENDOCRINE_EXALLC`. The FinnGen definition covers malignant pancreatic neuroendocrine tumors and carcinomas identified through cancer-registry morphology codes, with cancer exclusions applied to controls. The estimate applies to that composite endpoint. Subtype-specific estimates for well-differentiated pancreatic NETs and poorly differentiated pancreatic neuroendocrine carcinomas were unavailable in the export. [FinnGen endpoint definition](https://r10.risteys.finregistry.fi/endpoints/C3_PANCREAS_NEUROENDOCRINE_EXALLC)

| MR method | OR (95% CI) | P value | FDR |
|---|---:|---:|---:|
| Inverse-variance weighted | 1.90 (1.46–2.46) | 1.32 × 10⁻⁶ | 0.0091 |
| Weighted mode | 1.88 (1.34–2.64) | 0.00102 | 0.243 |
| Weighted median | 1.77 (1.25–2.50) | 0.00120 | 0.262 |
| MR-Egger | 1.72 (1.13–2.64) | 0.0185 | 0.684 |
| Simple mode | 2.02 (1.13–3.62) | 0.0251 | 0.745 |

The IVW log-odds coefficient was **β = 0.6413** (SE 0.1326). The OR is per unit of the genetically proxied exposure on the study’s scale. The export does not specify that unit, so the estimate cannot be translated into a defined change in ORAI2 RNA, protein abundance, or channel activity. The alternative estimators provide directional agreement using the same 29 SNPs. Independent replication remains pending.

**Sensitivity robustness was strong within the reported checks**, using NENIA’s classification. The heterogeneity P value was 0.9748, the reported pleiotropy P value was 0.5786, and the MR-PRESSO global P value was 0.982. These tests detected no major warning, although they cannot rule out invalid instruments, correlated pleiotropy, or distinct linked variants driving the expression and disease associations.

The reported exposure and outcome sample sizes were 27,855 and 378,940. The pancreatic NEN case count, exposure tissue and scale, SNP identities, cis/trans status, instrument strength, linkage disequilibrium handling, sample overlap, and FDR testing scope were unavailable. These gaps limit assessment of instrument validity, precision for a rare endpoint, and whether the signal can be assigned specifically to ORAI2. The MR result supports a genetic association. Causality and clinical actionability remain unestablished.

## 3. Single-cell expression and tissue/cell-type context

| Group | Mean expression | Cells expressing | Cells | Samples containing group |
|---|---:|---:|---:|---:|
| Stomach, all cell types | 0.2839 | 17.89% | 24,304 | 7 |
| Lung, all cell types | 0.2199 | 22.35% | 37,335 | 15 |
| Pancreas, all cell types | 0.1897 | 15.72% | 78,650 | 24 |
| Small intestine, all cell types | 0.1655 | 10.60% | 66,145 | 30 |
| B cells, pooled across organs | 0.7127 | 38.57% | 16,872 | 59 |
| Neuroendocrine cells, pooled across organs | 0.2151 | 22.43% | 68,754 | 73 |
| Pancreatic B cells | 0.7951 | 41.50% | 3,171 | 19 |
| Pancreatic neuroendocrine cells | 0.2524 | 25.96% | 28,693 | 24 |

Stomach ranked highest by **organ-level mean expression**, while lung had the highest **organ-level detection fraction**. B cells ranked highest by pooled cell-type mean, with small intestine contributing the most B cells to that pool. Pancreatic B cells ranked highest by mean expression among the individual organ–cell-type groups.

Sample counts indicate how many samples contained each group. Detection percentages use cells as the denominator. The pooled rankings can reflect cell composition, unequal sampling, and technical differences across tissues. The supplied tables do not resolve whether the pancreatic neuroendocrine cells were malignant or nonmalignant. They also cannot establish tumor-specific upregulation, identify a cell of origin, or localize the eQTL effect to either compartment.

## 4. Gene background and biological function

**ORAI2** encodes a plasma-membrane subunit of calcium release-activated calcium (CRAC) channels. When endoplasmic reticulum calcium stores are depleted, STIM proteins sense the depletion and activate ORAI channels, allowing extracellular calcium to enter through a process called store-operated calcium entry (SOCE). In mouse T cells, Vaeth and colleagues found that ORAI2 formed heteromeric channels with ORAI1 and attenuated SOCE. The effect of changing ORAI2 expression therefore depends on the cellular context and channel composition. The direction of the NENIA association alone does not predict the direction of calcium influx. [Vaeth et al., *Nature Communications*, 2017](https://doi.org/10.1038/ncomms14714)

## 5. Previous evidence in NENs, neuroendocrine tumors, and small-cell lung cancer

**Direct descriptive NEN evidence.** The Human Protein Atlas carcinoid panel reports medium ORAI2 immunohistochemical staining in three of four specimens and undetected staining in one, using antibody HPA065937. This small panel provides descriptive protein-level context. It cannot establish pancreatic NEN specificity, tumor-versus-normal enrichment, or functional involvement. [Human Protein Atlas ORAI2 carcinoid panel](https://v25.proteinatlas.org/ENSG00000160991-ORAI2/cancer/carcinoid)

**Disease-specific literature.** The targeted search did not verify peer-reviewed evidence independently linking ORAI2 to disease susceptibility or demonstrating an ORAI2-specific tumor phenotype in pancreatic or gastrointestinal NETs, pulmonary carcinoids, or small-cell lung cancer (SCLC). The PanNET whole-genome study by Scarpa and colleagues and the SCLC genomic study by George and colleagues provide disease-specific resources for follow-up. Somatic genomic profiling addresses a different question from germline expression-mediated susceptibility. [Scarpa et al., PMID 28199314](https://pubmed.ncbi.nlm.nih.gov/28199314/) · [George et al., PMID 26168399](https://pubmed.ncbi.nlm.nih.gov/26168399/)

**Related-cancer evidence.** Gain- and loss-of-function experiments in gastric cancer models linked ORAI2 to tumor growth and metastatic phenotypes, with PI3K–AKT and FAK–MAPK/ERK signaling implicated. In two non-small-cell lung cancer cell lines, ORAI2 silencing increased SOCE in one line and had no detectable effect in the other. These findings demonstrate context-dependent ORAI2 activity and provide candidate readouts for NEN experiments. Their relevance to NENs and SCLC remains untested. [Gastric cancer study, PMID 33310726](https://pubmed.ncbi.nlm.nih.gov/33310726/) · [Non-small-cell lung cancer study, DOI 10.1371/journal.pone.0072889](https://doi.org/10.1371/journal.pone.0072889)

## 6. Cautious mechanism hypotheses

- **Neuroendocrine-cell hypothesis.** If the disease-associated regulatory signal acts in pancreatic neuroendocrine cells, altered ORAI2 abundance could change calcium signal amplitude or duration and thereby influence secretion, proliferation, or survival. The effect on calcium entry could vary with ORAI1, ORAI3, and STIM expression. A secretion phenotype alone would leave the connection to tumor susceptibility unresolved.
- **Immune-cell hypothesis.** If the regulatory signal acts in B cells, ORAI2-dependent calcium signaling could influence B-cell activation or interactions with nearby neuroendocrine cells. The single-cell ranking motivates testing this compartment. It gives no evidence about whether an immune effect would favor or restrain tumor development.
- **Alternative genetic explanation.** The instruments could tag a distinct disease-associated variant in linkage disequilibrium or regulate another transcript that accounts for the association. Locus-level analysis should test this explanation before experimental phenotypes are used to interpret the MR result.

## 7. Research directions and validation ideas

1. **Audit and replicate the genetic result.** Recover the source GWAS release, phenotype case and control counts, eQTL tissue and units, effect alleles, instrument selection criteria, and strength metrics. Replicate the direction and magnitude in an independent pancreatic NEN cohort with comparable ascertainment. Estimate effects by histology where case counts permit.
2. **Test locus-level specificity.** Fine-map the disease and expression signals and use colocalization methods that can accommodate multiple signals. Compare ORAI2 with nearby transcripts and examine relevant pancreatic, islet, and immune-cell eQTL datasets where available. A shared signal would strengthen the gene assignment. Sparse cases or weak tissue-specific eQTL data could leave colocalization inconclusive.
3. **Resolve the expressing compartment in human tissue.** Compare tumors with nonmalignant pancreatic tissue using donor-level single-cell summaries and spatial RNA assays or validated immunohistochemistry. Co-localize ORAI2 with neuroendocrine markers such as synaptophysin or chromogranin A and B-cell markers such as CD20. Record differentiation, grade, functional status, and sampling site.
4. **Test function in the compartment supported by genetics and tissue localization.** In lineage-verified models, pair ORAI2 perturbation with rescue and measure SOCE directly alongside secretion, proliferation, and survival. Measure ORAI1, ORAI3, and STIM expression to interpret the calcium response. If the evidence favors B cells, use compartment-specific perturbation and co-culture to test whether the B-cell change alters a neuroendocrine phenotype.

## 8. References and verification targets

| Source | Evidence or verification target |
|---|---|
| NENIA v1.0 eQTL & Single-Cell export supplied for this report | MR and expression estimates. Verify exposure provenance, FDR scope, instrument details, and single-cell tissue status. |
| [FinnGen Risteys endpoint record](https://r10.risteys.finregistry.fi/endpoints/C3_PANCREAS_NEUROENDOCRINE_EXALLC) | Registry phenotype and control exclusions. Match the definition and case count to the GWAS release used in NENIA. |
| [Vaeth et al., DOI 10.1038/ncomms14714](https://doi.org/10.1038/ncomms14714) | ORAI2–ORAI1 channel function and SOCE in T cells. |
| [Human Protein Atlas ORAI2 carcinoid panel](https://v25.proteinatlas.org/ENSG00000160991-ORAI2/cancer/carcinoid) | Descriptive staining. Verify specimen site, histology, and antibody performance before inferring subtype-specific expression. |
| [Scarpa et al., PMID 28199314](https://pubmed.ncbi.nlm.nih.gov/28199314/) · [George et al., PMID 26168399](https://pubmed.ncbi.nlm.nih.gov/26168399/) | Primary PanNET and SCLC genomic resources for disease-specific follow-up. |
| [Gastric cancer study, PMID 33310726](https://pubmed.ncbi.nlm.nih.gov/33310726/) · [Non-small-cell lung cancer study, DOI 10.1371/journal.pone.0072889](https://doi.org/10.1371/journal.pone.0072889) | Experimental ORAI2 findings in other cancers that can inform assay selection. |