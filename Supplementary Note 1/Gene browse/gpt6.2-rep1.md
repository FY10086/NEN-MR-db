# ORAI2 and neuroendocrine neoplasm susceptibility: NENIA Gene browse exploration

**Data source:** NENIA v1.0, Gene browse query exported on 6 December 2026 at 13:53:25 UTC. All datasets and MR methods were selected; no P-value or FDR filter was applied. This report interprets the supplied aggregate results and independently retrieved literature, not patient-level data.

## 1. Executive summary

The strongest genetic association links higher genetically proxied ORAI2 expression to higher odds of pancreatic neuroendocrine neoplasms (NENs): inverse variance weighted (IVW) OR 1.899 (95% CI 1.464–2.463), P = 1.315 × 10⁻⁶, FDR = 0.009056. Of 50 records across ten datasets, nine meet nominal P < 0.05 and only one meets the supplied FDR < 0.05 criterion. All five pancreatic estimates are positive. Small-cell lung cancer (SCLC; GCST004746) shows a directionally consistent but FDR-nonsignificant inverse association; rectal NENs show a nominal positive IVW association. Neither pan-NEN dataset supports a statistically significant association. These patterns motivate investigation of subtype-dependent associations rather than a universal NEN effect.

The highest organ-level average expression is in stomach (0.2839), the highest pooled cell-type average is in B cell (0.7127), and the highest organ–cell-type average is in pancreatic B cell (0.7951). Pancreatic neuroendocrine cell also expresses ORAI2 (0.2524; 25.961% expressing). These observations nominate immune and neuroendocrine compartments for follow-up, without identifying the cellular mediator of the genetic signal.

Published work supports ORAI2 involvement in calcium entry, immune physiology and gastric cancer biology. A focused search also identifies neuroendocrine differentiation-related prostate cancer evidence, but does not establish an ORAI2-specific mechanism of pancreatic NEN initiation. Genetic replication, colocalization and compartment-resolved functional experiments remain priorities.

## 2. Full local NENIA Gene browse evidence

### 2.1 Dataset-level IVW results

The source labels denote NEN endpoints, not conventional organ-wide malignancies. Two pan-NEN datasets are distinguished by accession. Reported outcome sample sizes are not case counts; the export does not supply case-control breakdowns, expression units or the multiple-testing family underlying FDR. The FDR values below are taken as supplied, not recalculated across these 50 records.

| Dataset | Exposure N | Outcome N | SNPs | Beta | OR (95% CI) | P | FDR | Positive estimates | Nominal hits | FDR hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FinnGen Pancreatic NENs | 27855 | 378940 | 29 | 0.64134 | 1.899 (1.4645–2.4626) | 1.315e-06 | 0.0090562 | 5/5 | 5/5 | 1/5 |
| GWAS Small-cell lung cancer | 28269 | 24108 | 23 | -0.16709 | 0.84613 (0.76548–0.93527) | 0.0010773 | 0.15566 | 0/5 | 2/5 | 0/5 |
| FinnGen Rectal NENs | 27855 | 378870 | 29 | 0.41401 | 1.5129 (1.0906–2.0985) | 0.013149 | 0.64624 | 5/5 | 1/5 | 0/5 |
| FinnGen Small intestinal NENs | 27855 | 379191 | 29 | 0.080873 | 1.0842 (0.90484–1.2992) | 0.38083 | 0.98086 | 4/5 | 1/5 | 0/5 |
| FinnGen Lung NENs | 27855 | 379003 | 29 | -0.11622 | 0.89028 (0.70987–1.1165) | 0.31444 | 0.98478 | 2/5 | 0/5 | 0/5 |
| FinnGen Gastric NENs | 27855 | 378905 | 29 | -0.059934 | 0.94183 (0.69052–1.2846) | 0.70508 | 0.99768 | 1/5 | 0/5 | 0/5 |
| GWAS Pan-NENs (GCST90477252) | 28269 | 451030 | 29 | 0.0098202 | 1.0099 (0.84344–1.2091) | 0.91488 | 0.99831 | 5/5 | 0/5 | 0/5 |
| FinnGen Colorectal NENs | 27855 | 379222 | 29 | 0.10479 | 1.1105 (0.94106–1.3104) | 0.2147 | 0.99838 | 4/5 | 0/5 | 0/5 |
| GWAS Pan-NENs (GCST90479836) | 28269 | 572842 | 29 | -0.017362 | 0.98279 (0.83612–1.1552) | 0.83324 | 0.99974 | 4/5 | 0/5 | 0/5 |
| GWAS Small-cell lung cancer (African American) | 28877 | 3747 | 23 | 0.10047 | 1.1057 (0.72795–1.6794) | 0.63756 | 0.99991 | 1/5 | 0/5 | 0/5 |

### 2.2 All 50 MR estimates

All methods are retained, including nonsignificant results. Beta is on the log-odds scale; OR is exp(beta). The estimates refer to the source-defined expression exposure unit, not a specified percentage increase in transcription or protein activity. The five methods share genetic data and are not independent replications. Exact exported precision and metadata are retained in Appendix A.

#### FinnGen Pancreatic NENs

| Method | SNPs | Beta | SE | OR (95% CI) | P | FDR |
| --- | --- | --- | --- | --- | --- | --- |
| Inverse variance weighted | 29 | 0.64134 | 0.13258 | 1.899 (1.4645–2.4626) | 1.315e-06 | 0.0090562 |
| Weighted mode | 29 | 0.6328 | 0.17265 | 1.8829 (1.3423–2.6411) | 0.001023 | 0.24294 |
| Weighted median | 29 | 0.57205 | 0.17664 | 1.7719 (1.2534–2.5049) | 0.0012018 | 0.26226 |
| MR Egger | 29 | 0.54463 | 0.21717 | 1.724 (1.1263–2.6387) | 0.018462 | 0.68431 |
| Simple mode | 29 | 0.70381 | 0.29735 | 2.0214 (1.1286–3.6205) | 0.025082 | 0.74514 |

#### GWAS Small-cell lung cancer

| Method | SNPs | Beta | SE | OR (95% CI) | P | FDR |
| --- | --- | --- | --- | --- | --- | --- |
| Inverse variance weighted | 23 | -0.16709 | 0.051104 | 0.84613 (0.76548–0.93527) | 0.0010773 | 0.15566 |
| Weighted mode | 23 | -0.13969 | 0.065268 | 0.86963 (0.7652–0.98831) | 0.043675 | 0.72616 |
| Weighted median | 23 | -0.13594 | 0.07032 | 0.8729 (0.76051–1.0019) | 0.053219 | 0.76442 |
| Simple mode | 23 | -0.20875 | 0.11648 | 0.8116 (0.64594–1.0197) | 0.08687 | 0.82908 |
| MR Egger | 23 | -0.14348 | 0.086856 | 0.86634 (0.73073–1.0271) | 0.11343 | 0.85949 |

#### FinnGen Rectal NENs

| Method | SNPs | Beta | SE | OR (95% CI) | P | FDR |
| --- | --- | --- | --- | --- | --- | --- |
| Inverse variance weighted | 29 | 0.41401 | 0.16696 | 1.5129 (1.0906–2.0985) | 0.013149 | 0.64624 |
| Weighted median | 29 | 0.35116 | 0.22697 | 1.4207 (0.91055–2.2167) | 0.12183 | 0.98037 |
| Weighted mode | 29 | 0.33405 | 0.23257 | 1.3966 (0.88534–2.2032) | 0.16199 | 0.99041 |
| Simple mode | 29 | 0.48822 | 0.4161 | 1.6294 (0.72084–3.6832) | 0.25055 | 0.99805 |
| MR Egger | 29 | 0.16526 | 0.27369 | 1.1797 (0.68993–2.0171) | 0.551 | 0.99805 |

#### FinnGen Small intestinal NENs

| Method | SNPs | Beta | SE | OR (95% CI) | P | FDR |
| --- | --- | --- | --- | --- | --- | --- |
| MR Egger | 29 | 0.32909 | 0.14376 | 1.3897 (1.0485–1.842) | 0.030113 | 0.71207 |
| Weighted median | 29 | 0.21042 | 0.12276 | 1.2342 (0.97026–1.5699) | 0.086516 | 0.88461 |
| Weighted mode | 29 | 0.15617 | 0.11216 | 1.169 (0.93832–1.4565) | 0.17477 | 0.96152 |
| Inverse variance weighted | 29 | 0.080873 | 0.092282 | 1.0842 (0.90484–1.2992) | 0.38083 | 0.98086 |
| Simple mode | 29 | -0.082267 | 0.21492 | 0.92103 (0.60441–1.4035) | 0.70477 | 0.99206 |

#### FinnGen Lung NENs

| Method | SNPs | Beta | SE | OR (95% CI) | P | FDR |
| --- | --- | --- | --- | --- | --- | --- |
| Inverse variance weighted | 29 | -0.11622 | 0.11553 | 0.89028 (0.70987–1.1165) | 0.31444 | 0.98478 |
| MR Egger | 29 | 0.13703 | 0.18938 | 1.1469 (0.79123–1.6623) | 0.47557 | 0.98546 |
| Weighted median | 29 | -0.10611 | 0.15423 | 0.89933 (0.66471–1.2168) | 0.49147 | 0.98621 |
| Weighted mode | 29 | -0.057322 | 0.14403 | 0.94429 (0.71204–1.2523) | 0.69366 | 0.99081 |
| Simple mode | 29 | 0.0072246 | 0.23675 | 1.0073 (0.6333–1.602) | 0.97587 | 0.999 |

#### GWAS Pan-NENs (GCST90477252)

| Method | SNPs | Beta | SE | OR (95% CI) | P | FDR |
| --- | --- | --- | --- | --- | --- | --- |
| Weighted median | 29 | 0.12853 | 0.14181 | 1.1372 (0.8612–1.5015) | 0.36477 | 0.98979 |
| Simple mode | 29 | 0.13922 | 0.24654 | 1.1494 (0.70893–1.8635) | 0.57677 | 0.99 |
| MR Egger | 29 | 0.064817 | 0.15045 | 1.067 (0.79448–1.4329) | 0.67002 | 0.99029 |
| Weighted mode | 29 | 0.05112 | 0.12266 | 1.0524 (0.82754–1.3385) | 0.68003 | 0.99051 |
| Inverse variance weighted | 29 | 0.0098202 | 0.09188 | 1.0099 (0.84344–1.2091) | 0.91488 | 0.99831 |

#### FinnGen Gastric NENs

| Method | SNPs | Beta | SE | OR (95% CI) | P | FDR |
| --- | --- | --- | --- | --- | --- | --- |
| Weighted median | 29 | -0.19376 | 0.21374 | 0.82385 (0.54189–1.2525) | 0.36466 | 0.99497 |
| Weighted mode | 29 | -0.19417 | 0.2155 | 0.82352 (0.5398–1.2564) | 0.37526 | 0.99497 |
| Simple mode | 29 | -0.31757 | 0.37193 | 0.72792 (0.35115–1.509) | 0.40044 | 0.99571 |
| Inverse variance weighted | 29 | -0.059934 | 0.15836 | 0.94183 (0.69052–1.2846) | 0.70508 | 0.99768 |
| MR Egger | 29 | 0.012169 | 0.26391 | 1.0122 (0.60345–1.698) | 0.96356 | 0.99901 |

#### FinnGen Colorectal NENs

| Method | SNPs | Beta | SE | OR (95% CI) | P | FDR |
| --- | --- | --- | --- | --- | --- | --- |
| Inverse variance weighted | 29 | 0.10479 | 0.084456 | 1.1105 (0.94106–1.3104) | 0.2147 | 0.99838 |
| Weighted median | 29 | 0.088892 | 0.12147 | 1.093 (0.86141–1.3868) | 0.46429 | 0.99838 |
| Weighted mode | 29 | 0.060612 | 0.1087 | 1.0625 (0.85861–1.3148) | 0.58155 | 0.99838 |
| Simple mode | 29 | -0.082366 | 0.19111 | 0.92093 (0.63322–1.3394) | 0.66977 | 0.99838 |
| MR Egger | 29 | 0.019881 | 0.13847 | 1.0201 (0.77762–1.3381) | 0.8869 | 0.99838 |

#### GWAS Pan-NENs (GCST90479836)

| Method | SNPs | Beta | SE | OR (95% CI) | P | FDR |
| --- | --- | --- | --- | --- | --- | --- |
| Weighted mode | 29 | 0.13919 | 0.11411 | 1.1493 (0.919–1.4374) | 0.23272 | 0.99974 |
| Weighted median | 29 | 0.14843 | 0.12785 | 1.16 (0.90288–1.4904) | 0.24567 | 0.99974 |
| MR Egger | 29 | 0.13643 | 0.13603 | 1.1462 (0.87793–1.4964) | 0.3248 | 0.99974 |
| Simple mode | 29 | 0.12379 | 0.20062 | 1.1318 (0.76382–1.677) | 0.54219 | 0.99974 |
| Inverse variance weighted | 29 | -0.017362 | 0.082462 | 0.98279 (0.83612–1.1552) | 0.83324 | 0.99974 |

#### GWAS Small-cell lung cancer (African American)

| Method | SNPs | Beta | SE | OR (95% CI) | P | FDR |
| --- | --- | --- | --- | --- | --- | --- |
| Simple mode | 23 | -0.24901 | 0.43686 | 0.77957 (0.33113–1.8354) | 0.57446 | 0.99991 |
| Inverse variance weighted | 23 | 0.10047 | 0.21326 | 1.1057 (0.72795–1.6794) | 0.63756 | 0.99991 |
| Weighted mode | 23 | -0.085719 | 0.2917 | 0.91785 (0.51817–1.6258) | 0.77162 | 0.99991 |
| MR Egger | 23 | -0.10397 | 0.36861 | 0.90125 (0.4376–1.8562) | 0.78066 | 0.99991 |
| Weighted median | 23 | -0.06347 | 0.29037 | 0.9385 (0.53121–1.6581) | 0.82697 | 0.99991 |

## 3. MR direction and robustness across endpoints

| Dataset | Heterogeneity P | Pleiotropy P | MR-PRESSO global P |
| --- | --- | --- | --- |
| FinnGen Pancreatic NENs | 0.97481 | 0.57859 | 0.982 |
| GWAS Small-cell lung cancer | 0.95094 | 0.74009 | 0.96 |
| FinnGen Rectal NENs | 0.97408 | 0.26143 | 0.976 |
| FinnGen Small intestinal NENs | 0.31553 | 0.038278 | 0.314 |
| FinnGen Lung NENs | 0.56435 | 0.103 | 0.609 |
| FinnGen Gastric NENs | 0.25681 | 0.73299 | 0.22 |
| GWAS Pan-NENs (GCST90477252) | 0.52612 | 0.64805 | 0.508 |
| FinnGen Colorectal NENs | 0.96297 | 0.44578 | 0.958 |
| GWAS Pan-NENs (GCST90479836) | 0.648 | 0.16662 | 0.623 |
| GWAS Small-cell lung cancer (African American) | 0.78733 | 0.50395 | 0.815 |

**Pancreatic NENs:** Strong within the reported sensitivity framework: all five methods have OR > 1 (1.724–2.021) and nominal P < 0.05, although only IVW survives FDR correction. The heterogeneity, pleiotropy and MR-PRESSO tests do not flag a problem. This does not demonstrate that all instruments are valid or that the association is mediated by ORAI2 itself. No SNP-level leave-one-out estimates are supplied.

**SCLC (GCST004746):** All five estimates are inverse (OR 0.812–0.873); IVW and weighted mode are nominally significant but neither passes FDR. The sensitivity statistics are reassuring within the available tests, but association evidence remains exploratory. The African American SCLC dataset has mixed directions (one positive, four negative), wide intervals and no nominal signal. Differences in ancestry, LD, instrument performance and effective sample size require assessment before interpreting this as ancestry-specific biology.

**Rectal NENs:** All five estimates are positive; only IVW is nominally significant. The colorectal endpoint shows four positive estimates and one negative, none significant. These potentially overlapping outcomes cannot be treated as independent replication.

**Small intestinal NENs:** Four positive estimates and one negative; only MR-Egger is nominally significant. Pleiotropy P = 0.03828 raises a sensitivity concern; robustness is limited. The IVW association is nonsignificant.

**Lung NENs:** Three inverse and two positive estimates, with no nominal significance. This broader phenotype is not interchangeable with SCLC. **Gastric NENs:** Four inverse estimates and one positive estimate, none significant. **Pan-NENs:** GCST90477252 has five positive estimates; GCST90479836 has a negative IVW estimate and four positive alternative estimates. Neither has a nominally significant record. Sensitivity tests without warnings in these datasets are not evidence of a true association.

The pancreatic result is the leading candidate, not proof of a statistically different effect across organs. Comparing significance thresholds is not a test of between-endpoint heterogeneity; formal contrasts require comparable exposure units, instrument definitions and covariance due to shared samples. The current dataset does not establish progression, prognosis, therapeutic benefit or a protective intervention for any subtype.

## 4. Single-cell expression localization

### 4.1 Organ and pooled cell-type summaries

Organ rows pool cell types. Cell-type rows pool all selected organs; dominant_organ denotes the largest cell contribution, not the location of highest expression or an organ-specific estimate. n_samples counts samples containing the group, not samples with detected ORAI2. Scaled expression is a relative summary, not a fold change or significance statistic. The tissue-status composition and normalization details are not fully provided.

| organ           |   avg_expr |   pct_expr |   n_cells |   n_samples |   scaled_avg_expr |
|:----------------|-----------:|-----------:|----------:|------------:|------------------:|
| stomach         |     0.2839 |    17.8942 |     24304 |           7 |            1.5594 |
| lung            |     0.2199 |    22.3544 |     37335 |          15 |            0.117  |
| pancreas        |     0.1897 |    15.7203 |     78650 |          24 |           -0.5651 |
| small_intestine |     0.1655 |    10.5994 |     66145 |          30 |           -1.1113 |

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

Stomach has the highest average, whereas lung has the highest detected-cell fraction (22.3544%). Pancreas has the largest organ-level cell count (78,650). Gastric NEN MR is nonsignificant despite the highest stomach average, illustrating that expression abundance and genetic susceptibility are different evidence types. B cell, plasma cell and DC rank first through third in pooled average expression; neuroendocrine cell ranks fourth. DC has only 165 cells, limiting precision despite its high rank.

### 4.2 Organ-resolved expression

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

The four highest organ–cell-type means all correspond to B cell. Pancreatic B cell ranks first (0.7951, 41.5011% expressing, 3,171 cells, 19 samples), followed by lung, stomach and small intestine B cell. Thus B-cell localization is not exclusive to pancreas. The small intestine contributes the largest number of pooled B cells (7,670), explaining the dominant-organ label despite the higher mean in pancreas.

Within pancreas, plasma cell ranks second (0.5302; 127 cells, 14 samples), followed by innate lymphoid cell (0.3562; 34 cells) and DC (0.2642; 35 cells). Neuroendocrine cell (0.2524; 28,693 cells, 24 samples) has substantially greater sampling coverage than these rare immune subsets. Pancreatic endothelial cell also expresses ORAI2 (0.2311). The pancreatic B-cell average is approximately 3.15 times the pancreatic neuroendocrine-cell average on the reported scale; this descriptive ratio is not a biological fold change or a statistical comparison. Neuroendocrine-cell expression is highest in stomach (0.2833), followed by lung (0.2595), pancreas (0.2524) and small intestine (0.0927). Zero means in groups of one or two cells cannot establish biological absence.

The expression tables support testing both immune-mediated and cell-intrinsic mechanisms. They do not identify malignant cells, distinguish normal from tumor-associated expression, or establish that the eQTL operates in any displayed compartment. Unequal sample representation, cell composition, dropout and batch effects may influence ranking. Donor-level analyses are needed rather than treating individual cells as independent biological replicates.

## 5. External literature and database evidence

A targeted search used ORAI2 with pancreatic neuroendocrine tumor, neuroendocrine neoplasm, gastrointestinal and pulmonary neuroendocrine tumor, small-cell lung cancer, neuroendocrine differentiation, calcium entry and immune signaling. It was not a systematic review. References below have explicit source links; absence of a retrieved direct study is not evidence that none exists.

### 5.1 Gene identity and established physiology

ORAI2 encodes a calcium release-activated calcium modulator (NCBI Gene 80228) [1]. In store-operated calcium entry (SOCE), depletion of endoplasmic-reticulum calcium activates STIM proteins, which couple to ORAI channels at the plasma membrane. ORAI2 contributes to channel composition and regulation. Vaeth and colleagues demonstrated that ORAI2 modulates SOCE and T-cell-mediated immunity, including attenuation of ORAI1-mediated calcium entry in the studied context [2]. Therefore, greater ORAI2 transcript abundance does not necessarily mean stronger calcium influx; ORAI stoichiometry, cell state and compensatory mechanisms matter.

### 5.2 Direct NEN and related neuroendocrine evidence

No retrieved study directly demonstrated that ORAI2 perturbation initiates pancreatic NEN, gastrointestinal NEN or SCLC. A study of castration-resistant prostate cancer and neuroendocrine differentiation reported altered Orai channel expression in a neuroendocrine phenotype and evaluated Orai2 in prostate tissue [3]. Its main experimentally implicated differentiation regulators were Zeb1 and SK3, not ORAI2. This is relevant lineage-plasticity context, not replication of the pancreatic susceptibility association or proof that ORAI2 drives differentiation.

A gastroenteropancreatic NET study found epigenetic repression of the calcium-sensing receptor (CASR), including evidence in QGP-1 pancreatic NET cells [4]. This provides disease-relevant precedent for altered calcium-related signaling but concerns a different gene and mechanism. It cannot validate the ORAI2 MR signal. A study of pulmonary neuroendocrine cells and SCLC documented repression of cell-autonomous immune gene expression [5]; it supports the importance of cellular context, not a specific role for ORAI2.

### 5.3 Related cancer and immune evidence

Experimental work in gastric cancer implicated ORAI2 in proliferation and migration, with PI3K/Akt and MAPK-associated adhesion changes [6]. This is evidence from a different malignancy and largely concerns established tumor behavior, not NEN incidence. A stomach adenocarcinoma transcriptomic study reported ORAI2 enrichment in B-cell and plasma-cell populations [7]. This offers convergent descriptive localization, but neither establishes pancreatic immune-cell function nor verifies the NENIA eQTL. The Human Protein Atlas provides a separate single-cell expression resource for checking gene localization [8]; its tissue and histology definitions must be checked before comparison.

## 6. Mechanistic hypotheses (not established mechanisms)

**Hypothesis 1 — Immune-mediated susceptibility.** Pancreatic B-cell expression motivates testing whether genetically altered ORAI2 regulates B-cell receptor-associated calcium responses, activation or differentiation, with downstream effects on tumor immune surveillance. Plasma-cell expression motivates a related secretion/differentiation hypothesis. Direction of immune effect cannot be inferred from transcript levels. A prediction is that ORAI2 perturbation alters calcium kinetics or immune phenotypes in purified B cells; a negative result under relevant conditions would weaken this model.

**Hypothesis 2 — Neuroendocrine-cell intrinsic regulation.** Detectable expression in pancreatic neuroendocrine cells supports testing ORAI2 effects on calcium handling, secretion, transcription and proliferation. Distinguish normal endocrine cells, well-differentiated NET and poorly differentiated NEC. A prediction is that perturbation changes calcium-dependent phenotypes in the appropriate model and that rescue restores the phenotype. Marker changes alone would not demonstrate neoplastic transformation.

**Hypothesis 3 — Context-dependent signaling.** PI3K/Akt, MAPK and adhesion responses observed in gastric cancer suggest candidate readouts, not an established NEN pathway. Test whether ORAI2 alters these signals in pancreatic neuroendocrine models under defined stimulation. The different MR directions in pancreas and SCLC justify comparative experiments but could also reflect sampling and genetic architecture rather than opposing mechanisms.

**Alternative explanation — Linked genetic signal.** The association could reflect LD with another functional gene, pleiotropy, tissue mismatch or instrument-selection bias rather than ORAI2-mediated disease biology. The high B-cell expression across organs and lack of a gastric MR signal underscore the need to distinguish shared expression from subtype-specific genetic regulation.

## 7. Practical validation and follow-up plan

1. **Audit the genetic inputs.** Retrieve exposure eQTL tissue, ancestry, cis/trans status, effect units, SNP identities, harmonization, LD clumping, F statistics, case counts, phenotype definitions, sample overlap and multiple-testing procedure. Confirm the histology and ancestry of each GWAS accession. Recompute IVW and sensitivity estimates, including leave-one-out and alternative instrument thresholds. MR guidance emphasizes instrument validity and complementary sensitivity analyses [9].
2. **Replicate and fine-map.** Test an independent pancreatic NEN GWAS using compatible expression instruments. Apply regional colocalization with full summary statistics, appropriate LD and allowance for multiple signals where justified. MR and colocalization answer different questions and should be interpreted jointly [10]. Investigate pancreas and immune-cell eQTLs if available. A weak colocalization result may reflect low power and does not by itself disprove MR; strong colocalization alone does not prove mediation.
3. **Resolve cellular context.** Stratify organ-resolved scRNA-seq by donor, tissue status, histology and cell subtype. Compare pancreatic B cell, plasma cell and neuroendocrine cell using donor-level pseudobulk, expression prevalence and appropriate covariates. Validate ORAI2 transcript and protein localization with RNAscope or validated IHC/IF alongside CD19/CD20 and neuroendocrine markers such as CHGA and SYP. Confirm malignant status independently.
4. **Test functional pathways.** Use genetic knockdown/CRISPRi and complementary overexpression with rescue in validated pancreatic neuroendocrine models and primary B cells. Measure SOCE after store depletion and calcium re-addition, ORAI1/ORAI3/STIM levels, viability, proliferation, secretion and relevant signaling. Compare monoculture and immune co-culture to separate cell-intrinsic and immune effects. Use multiple donors/models and prespecified readouts.
5. **Assess disease specificity.** Compare pancreatic and pulmonary NEN models, including verified SCLC, and formally assess cross-endpoint effect differences while accounting for shared samples. Distinguish initiation-related readouts from growth of established tumors. Clinical translation should await replication, mechanistic confirmation and safety evaluation.

**Overall conclusion:** ORAI2 is a genetically prioritized candidate for pancreatic NEN susceptibility in this query. The organ-resolved expression data support parallel immune and neuroendocrine investigations, not a demonstrated cellular mechanism or therapeutic target.

## 8. References

1. NCBI Gene. ORAI2, human (Gene ID 80228). https://www.ncbi.nlm.nih.gov/gene/80228
2. Vaeth M et al. ORAI2 modulates store-operated calcium entry and T cell-mediated immunity. *Nature Communications* (2017). PMID: 28294127. https://pubmed.ncbi.nlm.nih.gov/28294127/
3. Zeb1 and SK3 Channel Are Up-Regulated in Castration-Resistant Prostate Cancer and Promote Neuroendocrine Differentiation. *Cancers* (2021). PMID: 34204608. https://pubmed.ncbi.nlm.nih.gov/34204608/
4. Calcium sensing receptor expression is downregulated in gastroenteropancreatic neuroendocrine tumours via epigenetic mechanisms. *International Journal of Cancer*. PMID: 39579056. https://pubmed.ncbi.nlm.nih.gov/39579056/
5. Cell-autonomous immune gene expression is repressed in pulmonary neuroendocrine cells and small cell lung cancer. PMID: 33750914. https://pubmed.ncbi.nlm.nih.gov/33750914/
6. ORAI2 Promotes Gastric Cancer Tumorigenicity and Metastasis through PI3K/Akt Signaling and MAPK-Dependent Focal Adhesion Disassembly. *Cancer Research* (2021). PMID: 33310726. https://pubmed.ncbi.nlm.nih.gov/33310726/
7. Construction of store-operated calcium entry-related gene signature for predicting prognosis and indicates immune microenvironment infiltration in stomach adenocarcinomas. https://pmc.ncbi.nlm.nih.gov/articles/PMC11436956/
8. Human Protein Atlas. ORAI2 single-cell type expression. https://www.proteinatlas.org/ENSG00000160991-ORAI2/single+cell
9. Guidelines for performing Mendelian randomization investigations. https://pmc.ncbi.nlm.nih.gov/articles/PMC7384151/
10. Combining evidence from Mendelian randomization and colocalization: Review and comparison of approaches. PMID: 35452592. https://pubmed.ncbi.nlm.nih.gov/35452592/

## Appendix A. Exact exported numerical records

The following TSV tables preserve the source values, including all digits. Dataset identifiers are retained for scientific traceability.

### MR results (50 records)

```tsv
gene	exposure	outcome	sample_exposure	sample_outcome	method	nsnp	beta	se	pval	fdr	or	or_lci95	or_uci95	heterogeneity_pval	pleiotropy_pval	mrpresso_pval	dataset_id	dataset_display_name	dataset_source	dataset_project_tag	project	default_organ	nen_cancer_type
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	Inverse variance weighted	29	0.641344795225934	0.132578578870719	1.31502737365975e-06	0.0090561551799368	1.89903297337486	1.46446616070741	2.46255347561115	0.974806074515802	0.578585188180272	0.982	eQTL_C3_PANCREAS_NEUROENDOCRINE_EXALLC.csv	FinnGen Pancreatic NENs	FinnGen	FinnGen C3	FinnGen Pancreatic NENs	pancreas	Pancreatic NENs
ORAI2	ORAI2	Lung_cancer	28269.0	24108	Inverse variance weighted	23	-0.167086813031717	0.0511043542963659	0.0010772934202834	0.155663506189265	0.846126153372091	0.765480645673221	0.93526788883161	0.950944368559786	0.740087215047591	0.96	eQTL_GCST004746_Lung_cancer.csv	GWAS Small-cell lung cancer	GWAS Catalog	GWAS Catalog	GWAS Small-cell lung cancer	lung	Small-cell lung cancer
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	Weighted mode	29	0.632795179153395	0.172646966512046	0.0010230374369221	0.242941993641503	1.88286617896321	1.34233028837252	2.64106761099893	0.974806074515802	0.578585188180272	0.982	eQTL_C3_PANCREAS_NEUROENDOCRINE_EXALLC.csv	FinnGen Pancreatic NENs	FinnGen	FinnGen C3	FinnGen Pancreatic NENs	pancreas	Pancreatic NENs
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	Weighted median	29	0.572048457397776	0.176642715648504	0.0012018143053396	0.26226484040297	1.77189298367243	1.25336098968304	2.50494851158686	0.974806074515802	0.578585188180272	0.982	eQTL_C3_PANCREAS_NEUROENDOCRINE_EXALLC.csv	FinnGen Pancreatic NENs	FinnGen	FinnGen C3	FinnGen Pancreatic NENs	pancreas	Pancreatic NENs
ORAI2	ORAI2	C3_RECTUM_NEUROENDOCRINE_EXALLC	27855.0	378870	Inverse variance weighted	29	0.414006067509916	0.166958295185731	0.0131493884821359	0.646244108349713	1.51286630618786	1.09064341267259	2.09854516499573	0.974080447663854	0.261432248135732	0.976	eQTL_C3_RECTUM_NEUROENDOCRINE_EXALLC.csv	FinnGen Rectal NENs	FinnGen	FinnGen C3	FinnGen Rectal NENs		Rectal NENs
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	MR Egger	29	0.544632972770706	0.21717316523368	0.0184615774850122	0.684309106757951	1.72397552028615	1.12634014750014	2.63871584542406	0.974806074515802	0.578585188180272	0.982	eQTL_C3_PANCREAS_NEUROENDOCRINE_EXALLC.csv	FinnGen Pancreatic NENs	FinnGen	FinnGen C3	FinnGen Pancreatic NENs	pancreas	Pancreatic NENs
ORAI2	ORAI2	C3_SMALL_INTESTINE_NEUROENDOCRINE_EXALLC	27855.0	379191	MR Egger	29	0.329085725151371	0.143755687441218	0.0301127738563951	0.712066665167515	1.38969698246563	1.04846226139665	1.84199066974664	0.315532507544528	0.0382782326537795	0.314	eQTL_C3_SMALL_INTESTINE_NEUROENDOCRINE_EXALLC.csv	FinnGen Small intestinal NENs	FinnGen	FinnGen C3	FinnGen Small intestinal NENs	small_intestine	Small intestinal NENs
ORAI2	ORAI2	Lung_cancer	28269.0	24108	Weighted mode	23	-0.139688003907299	0.0652675679711796	0.0436748750314397	0.726162470191587	0.869629514088153	0.765204288411073	0.988305349599571	0.950944368559786	0.740087215047591	0.96	eQTL_GCST004746_Lung_cancer.csv	GWAS Small-cell lung cancer	GWAS Catalog	GWAS Catalog	GWAS Small-cell lung cancer	lung	Small-cell lung cancer
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	Simple mode	29	0.703811056089618	0.297345004501517	0.0250822733014103	0.745135543013709	2.02144187460634	1.12864166948676	3.62048235758491	0.974806074515802	0.578585188180272	0.982	eQTL_C3_PANCREAS_NEUROENDOCRINE_EXALLC.csv	FinnGen Pancreatic NENs	FinnGen	FinnGen C3	FinnGen Pancreatic NENs	pancreas	Pancreatic NENs
ORAI2	ORAI2	Lung_cancer	28269.0	24108	Weighted median	23	-0.135938569776328	0.0703202378164466	0.0532194699049045	0.764424217117434	0.872896253053809	0.760509834382811	1.00189088181054	0.950944368559786	0.740087215047591	0.96	eQTL_GCST004746_Lung_cancer.csv	GWAS Small-cell lung cancer	GWAS Catalog	GWAS Catalog	GWAS Small-cell lung cancer	lung	Small-cell lung cancer
ORAI2	ORAI2	Lung_cancer	28269.0	24108	Simple mode	23	-0.208749604782986	0.116478354452278	0.0868699631897192	0.829081588718533	0.811598430567981	0.645940955514296	1.01974028257112	0.950944368559786	0.740087215047591	0.96	eQTL_GCST004746_Lung_cancer.csv	GWAS Small-cell lung cancer	GWAS Catalog	GWAS Catalog	GWAS Small-cell lung cancer	lung	Small-cell lung cancer
ORAI2	ORAI2	Lung_cancer	28269.0	24108	MR Egger	23	-0.143478101891993	0.0868564295122492	0.113430340894591	0.859489046040455	0.86633977118141	0.730726010788201	1.02712177758813	0.950944368559786	0.740087215047591	0.96	eQTL_GCST004746_Lung_cancer.csv	GWAS Small-cell lung cancer	GWAS Catalog	GWAS Catalog	GWAS Small-cell lung cancer	lung	Small-cell lung cancer
ORAI2	ORAI2	C3_SMALL_INTESTINE_NEUROENDOCRINE_EXALLC	27855.0	379191	Weighted median	29	0.210415490344501	0.12275779501362	0.0865158158812014	0.88460685936167	1.23419074777992	0.970261372222258	1.56991388662295	0.315532507544528	0.0382782326537795	0.314	eQTL_C3_SMALL_INTESTINE_NEUROENDOCRINE_EXALLC.csv	FinnGen Small intestinal NENs	FinnGen	FinnGen C3	FinnGen Small intestinal NENs	small_intestine	Small intestinal NENs
ORAI2	ORAI2	C3_SMALL_INTESTINE_NEUROENDOCRINE_EXALLC	27855.0	379191	Weighted mode	29	0.156169459430491	0.112160924701827	0.174770661604858	0.961520947061528	1.16902428849583	0.938318389641395	1.45645422937462	0.315532507544528	0.0382782326537795	0.314	eQTL_C3_SMALL_INTESTINE_NEUROENDOCRINE_EXALLC.csv	FinnGen Small intestinal NENs	FinnGen	FinnGen C3	FinnGen Small intestinal NENs	small_intestine	Small intestinal NENs
ORAI2	ORAI2	C3_RECTUM_NEUROENDOCRINE_EXALLC	27855.0	378870	Weighted median	29	0.351160042344219	0.226974942305008	0.121831582673017	0.980374218041763	1.4207146822266	0.910546013499462	2.21672510600193	0.974080447663854	0.261432248135732	0.976	eQTL_C3_RECTUM_NEUROENDOCRINE_EXALLC.csv	FinnGen Rectal NENs	FinnGen	FinnGen C3	FinnGen Rectal NENs		Rectal NENs
ORAI2	ORAI2	C3_SMALL_INTESTINE_NEUROENDOCRINE_EXALLC	27855.0	379191	Inverse variance weighted	29	0.0808734480350304	0.0922816715182698	0.380825626511878	0.980858988039471	1.08423367598199	0.904838659346367	1.29919588646072	0.315532507544528	0.0382782326537795	0.314	eQTL_C3_SMALL_INTESTINE_NEUROENDOCRINE_EXALLC.csv	FinnGen Small intestinal NENs	FinnGen	FinnGen C3	FinnGen Small intestinal NENs	small_intestine	Small intestinal NENs
ORAI2	ORAI2	C3_LUNG_NEUROENDO_EXALLC	27855.0	379003	Inverse variance weighted	29	-0.116221964571978	0.115534295909801	0.3144386249068	0.984775428476808	0.890277591280141	0.709873009676102	1.11652954645678	0.564346106170197	0.10299888293603	0.609	eQTL_C3_LUNG_NEUROENDO_EXALLC.csv	FinnGen Lung NENs	FinnGen	FinnGen C3	FinnGen Lung NENs	lung	Lung NENs
ORAI2	ORAI2	C3_LUNG_NEUROENDO_EXALLC	27855.0	379003	MR Egger	29	0.137026552207771	0.189383508920532	0.47557049078962	0.985458968156322	1.14685859974395	0.791231152845128	1.6623266703758	0.564346106170197	0.10299888293603	0.609	eQTL_C3_LUNG_NEUROENDO_EXALLC.csv	FinnGen Lung NENs	FinnGen	FinnGen C3	FinnGen Lung NENs	lung	Lung NENs
ORAI2	ORAI2	C3_LUNG_NEUROENDO_EXALLC	27855.0	379003	Weighted median	29	-0.106108742595961	0.154232545105244	0.49146604480921	0.986214268617583	0.899326847622455	0.664709928653092	1.21675447287721	0.564346106170197	0.10299888293603	0.609	eQTL_C3_LUNG_NEUROENDO_EXALLC.csv	FinnGen Lung NENs	FinnGen	FinnGen C3	FinnGen Lung NENs	lung	Lung NENs
ORAI2	ORAI2	Mix_cancer	28269.0	451030	Weighted median	29	0.128528546253375	0.14181332765991	0.364765416320433	0.989786963721797	1.13715388231074	0.861202529806172	1.50152711737323	0.526117814912423	0.648048722178321	0.508	eQTL_GCST90477252_Mix_cancer.csv	GWAS Pan-NENs	GWAS Catalog	GWAS Catalog	GWAS Pan-NENs	ALL	Pan-NENs
ORAI2	ORAI2	Mix_cancer	28269.0	451030	Simple mode	29	0.13922190950002	0.246541627355644	0.576774757732574	0.990002618201972	1.14937912985382	0.70892915482383	1.86347588493779	0.526117814912423	0.648048722178321	0.508	eQTL_GCST90477252_Mix_cancer.csv	GWAS Pan-NENs	GWAS Catalog	GWAS Catalog	GWAS Pan-NENs	ALL	Pan-NENs
ORAI2	ORAI2	Mix_cancer	28269.0	451030	MR Egger	29	0.064816954102561	0.150451474330737	0.670021810765753	0.990292108635404	1.06696370317978	0.794479627231144	1.43290212219867	0.526117814912423	0.648048722178321	0.508	eQTL_GCST90477252_Mix_cancer.csv	GWAS Pan-NENs	GWAS Catalog	GWAS Catalog	GWAS Pan-NENs	ALL	Pan-NENs
ORAI2	ORAI2	C3_RECTUM_NEUROENDOCRINE_EXALLC	27855.0	378870	Weighted mode	29	0.334051159489449	0.232571540409332	0.161986191695455	0.990406600083368	1.39661459183634	0.885335101647737	2.20315710345151	0.974080447663854	0.261432248135732	0.976	eQTL_C3_RECTUM_NEUROENDOCRINE_EXALLC.csv	FinnGen Rectal NENs	FinnGen	FinnGen C3	FinnGen Rectal NENs		Rectal NENs
ORAI2	ORAI2	Mix_cancer	28269.0	451030	Weighted mode	29	0.0511198524287151	0.122659257284158	0.680029523577126	0.990514345331815	1.05244902429616	0.827544586804076	1.33847645964262	0.526117814912423	0.648048722178321	0.508	eQTL_GCST90477252_Mix_cancer.csv	GWAS Pan-NENs	GWAS Catalog	GWAS Catalog	GWAS Pan-NENs	ALL	Pan-NENs
ORAI2	ORAI2	C3_LUNG_NEUROENDO_EXALLC	27855.0	379003	Weighted mode	29	-0.057322054432329	0.144033241355647	0.693664674579799	0.990805610075173	0.944289907640677	0.712035714873226	1.25230155039456	0.564346106170197	0.10299888293603	0.609	eQTL_C3_LUNG_NEUROENDO_EXALLC.csv	FinnGen Lung NENs	FinnGen	FinnGen C3	FinnGen Lung NENs	lung	Lung NENs
ORAI2	ORAI2	C3_SMALL_INTESTINE_NEUROENDOCRINE_EXALLC	27855.0	379191	Simple mode	29	-0.0822673938296203	0.214917104364066	0.704768521288424	0.992061946233042	0.921025649191479	0.604408540353438	1.40350142301519	0.315532507544528	0.0382782326537795	0.314	eQTL_C3_SMALL_INTESTINE_NEUROENDOCRINE_EXALLC.csv	FinnGen Small intestinal NENs	FinnGen	FinnGen C3	FinnGen Small intestinal NENs	small_intestine	Small intestinal NENs
ORAI2	ORAI2	C3_STOMACH_NEUROENDOCRINE_EXALLC	27855.0	378905	Weighted median	29	-0.193763156915031	0.213741607791488	0.364655449869694	0.994972167874433	0.823853005050806	0.541887584250668	1.2525361230961	0.256809189789272	0.732991016955916	0.22	eQTL_C3_STOMACH_NEUROENDOCRINE_EXALLC.csv	FinnGen Gastric NENs	FinnGen	FinnGen C3	FinnGen Gastric NENs	stomach	Gastric NENs
ORAI2	ORAI2	C3_STOMACH_NEUROENDOCRINE_EXALLC	27855.0	378905	Weighted mode	29	-0.194173311546129	0.215504760329951	0.375264677409698	0.994972167874433	0.823515167213054	0.539796726989518	1.2563566926613	0.256809189789272	0.732991016955916	0.22	eQTL_C3_STOMACH_NEUROENDOCRINE_EXALLC.csv	FinnGen Gastric NENs	FinnGen	FinnGen C3	FinnGen Gastric NENs	stomach	Gastric NENs
ORAI2	ORAI2	C3_STOMACH_NEUROENDOCRINE_EXALLC	27855.0	378905	Simple mode	29	-0.317569143441877	0.371930435567568	0.400439637042753	0.995707359688999	0.727916348392528	0.351146137098333	1.5089507025069	0.256809189789272	0.732991016955916	0.22	eQTL_C3_STOMACH_NEUROENDOCRINE_EXALLC.csv	FinnGen Gastric NENs	FinnGen	FinnGen C3	FinnGen Gastric NENs	stomach	Gastric NENs
ORAI2	ORAI2	C3_STOMACH_NEUROENDOCRINE_EXALLC	27855.0	378905	Inverse variance weighted	29	-0.0599341546716124	0.158357547222684	0.705078784649742	0.99767567962873	0.941826546420832	0.690516820028565	1.28459903917517	0.256809189789272	0.732991016955916	0.22	eQTL_C3_STOMACH_NEUROENDOCRINE_EXALLC.csv	FinnGen Gastric NENs	FinnGen	FinnGen C3	FinnGen Gastric NENs	stomach	Gastric NENs
ORAI2	ORAI2	C3_RECTUM_NEUROENDOCRINE_EXALLC	27855.0	378870	Simple mode	29	0.488221040604676	0.416102621699133	0.250552729699215	0.998047776571717	1.62941497704155	0.720838545639327	3.68320088245634	0.974080447663854	0.261432248135732	0.976	eQTL_C3_RECTUM_NEUROENDOCRINE_EXALLC.csv	FinnGen Rectal NENs	FinnGen	FinnGen C3	FinnGen Rectal NENs		Rectal NENs
ORAI2	ORAI2	C3_RECTUM_NEUROENDOCRINE_EXALLC	27855.0	378870	MR Egger	29	0.165260020419933	0.27368545044068	0.550995450007623	0.998047776571717	1.17969982487859	0.689931154508246	2.01714572204021	0.974080447663854	0.261432248135732	0.976	eQTL_C3_RECTUM_NEUROENDOCRINE_EXALLC.csv	FinnGen Rectal NENs	FinnGen	FinnGen C3	FinnGen Rectal NENs		Rectal NENs
ORAI2	ORAI2	Mix_cancer	28269.0	451030	Inverse variance weighted	29	0.0098202311104125	0.0918798442251323	0.914883201172635	0.998314827069545	1.00986860780705	0.843441896175523	1.20913439284727	0.526117814912423	0.648048722178321	0.508	eQTL_GCST90477252_Mix_cancer.csv	GWAS Pan-NENs	GWAS Catalog	GWAS Catalog	GWAS Pan-NENs	ALL	Pan-NENs
ORAI2	ORAI2	C3_COLORECTAL_NEUROENDO_EXALLC	27855.0	379222	Inverse variance weighted	29	0.104789354524665	0.0844564254452119	0.214697921830558	0.998381004047466	1.11047666883145	0.941062955051752	1.31038888036049	0.962969109606225	0.445775982299712	0.958	eQTL_C3_COLORECTAL_NEUROENDO_EXALLC.csv	FinnGen Colorectal NENs	FinnGen	FinnGen C3	FinnGen Colorectal NENs		Colorectal NENs
ORAI2	ORAI2	C3_COLORECTAL_NEUROENDO_EXALLC	27855.0	379222	Weighted median	29	0.0888915323240263	0.121470295934956	0.464292811260286	0.998381004047466	1.09296209883783	0.861405218940055	1.38676446721079	0.962969109606225	0.445775982299712	0.958	eQTL_C3_COLORECTAL_NEUROENDO_EXALLC.csv	FinnGen Colorectal NENs	FinnGen	FinnGen C3	FinnGen Colorectal NENs		Colorectal NENs
ORAI2	ORAI2	C3_COLORECTAL_NEUROENDO_EXALLC	27855.0	379222	Weighted mode	29	0.0606119411085457	0.1087009066816	0.581546559182154	0.998381004047466	1.06248652683329	0.858608832639033	1.31477522334884	0.962969109606225	0.445775982299712	0.958	eQTL_C3_COLORECTAL_NEUROENDO_EXALLC.csv	FinnGen Colorectal NENs	FinnGen	FinnGen C3	FinnGen Colorectal NENs		Colorectal NENs
ORAI2	ORAI2	C3_COLORECTAL_NEUROENDO_EXALLC	27855.0	379222	Simple mode	29	-0.0823660246046962	0.191105085626496	0.669769397150445	0.998381004047466	0.92093481219757	0.633223402581667	1.33937078898153	0.962969109606225	0.445775982299712	0.958	eQTL_C3_COLORECTAL_NEUROENDO_EXALLC.csv	FinnGen Colorectal NENs	FinnGen	FinnGen C3	FinnGen Colorectal NENs		Colorectal NENs
ORAI2	ORAI2	C3_COLORECTAL_NEUROENDO_EXALLC	27855.0	379222	MR Egger	29	0.0198813517332767	0.138468317914129	0.886897988910251	0.998381004047466	1.02008030208667	0.777620586810656	1.33813821335802	0.962969109606225	0.445775982299712	0.958	eQTL_C3_COLORECTAL_NEUROENDO_EXALLC.csv	FinnGen Colorectal NENs	FinnGen	FinnGen C3	FinnGen Colorectal NENs		Colorectal NENs
ORAI2	ORAI2	C3_LUNG_NEUROENDO_EXALLC	27855.0	379003	Simple mode	29	0.0072245989755037	0.236749453032917	0.975872172984726	0.998996101432575	1.00725075935215	0.633304247234826	1.60200108659508	0.564346106170197	0.10299888293603	0.609	eQTL_C3_LUNG_NEUROENDO_EXALLC.csv	FinnGen Lung NENs	FinnGen	FinnGen C3	FinnGen Lung NENs	lung	Lung NENs
ORAI2	ORAI2	C3_STOMACH_NEUROENDOCRINE_EXALLC	27855.0	378905	MR Egger	29	0.0121687272461449	0.263906425259564	0.963561930511357	0.999010004456556	1.01224306744337	0.603452549977278	1.6979562479697	0.256809189789272	0.732991016955916	0.22	eQTL_C3_STOMACH_NEUROENDOCRINE_EXALLC.csv	FinnGen Gastric NENs	FinnGen	FinnGen C3	FinnGen Gastric NENs	stomach	Gastric NENs
ORAI2	ORAI2	Mix_cancer	28269.0	572842	Weighted mode	29	0.139193339291877	0.114112421261737	0.232719166637322	0.999741294952756	1.14934629232194	0.919001976077576	1.43742552688775	0.647998458510966	0.166615594187338	0.623	eQTL_GCST90479836_Mix_cancer.csv	GWAS Pan-NENs	GWAS Catalog	GWAS Catalog	GWAS Pan-NENs	ALL	Pan-NENs
ORAI2	ORAI2	Mix_cancer	28269.0	572842	Weighted median	29	0.148430444296942	0.127854689641998	0.245670051190139	0.999741294952756	1.16001210951046	0.902880792151083	1.49037182528271	0.647998458510966	0.166615594187338	0.623	eQTL_GCST90479836_Mix_cancer.csv	GWAS Pan-NENs	GWAS Catalog	GWAS Catalog	GWAS Pan-NENs	ALL	Pan-NENs
ORAI2	ORAI2	Mix_cancer	28269.0	572842	MR Egger	29	0.136434544394025	0.136034902501916	0.32479515897969	0.999741294952756	1.14617985142361	0.87792521588021	1.49640109208199	0.647998458510966	0.166615594187338	0.623	eQTL_GCST90479836_Mix_cancer.csv	GWAS Pan-NENs	GWAS Catalog	GWAS Catalog	GWAS Pan-NENs	ALL	Pan-NENs
ORAI2	ORAI2	Mix_cancer	28269.0	572842	Simple mode	29	0.12379031821801	0.200619815254356	0.542194267549165	0.999741294952756	1.13177853277772	0.763818930643478	1.67699777508445	0.647998458510966	0.166615594187338	0.623	eQTL_GCST90479836_Mix_cancer.csv	GWAS Pan-NENs	GWAS Catalog	GWAS Catalog	GWAS Pan-NENs	ALL	Pan-NENs
ORAI2	ORAI2	Mix_cancer	28269.0	572842	Inverse variance weighted	29	-0.0173617805408574	0.0824622635583246	0.8332445741765	0.999741294952756	0.982788066712643	0.836116085640959	1.15518933394559	0.647998458510966	0.166615594187338	0.623	eQTL_GCST90479836_Mix_cancer.csv	GWAS Pan-NENs	GWAS Catalog	GWAS Catalog	GWAS Pan-NENs	ALL	Pan-NENs
ORAI2	ORAI2	Lung_cancer_African_American	28877.0	3747	Simple mode	23	-0.24900650949006	0.436860859752805	0.574459467006938	0.999912710047834	0.779574898733129	0.331126833372792	1.83536023506304	0.78732875210169	0.50395140947017	0.815	eQTL_GCST90624810_Lung_cancer_African_American.csv	GWAS Small-cell lung cancer (African American)	GWAS Catalog	GWAS Catalog	GWAS Small-cell lung cancer (African American)	lung	Small-cell lung cancer (African American)
ORAI2	ORAI2	Lung_cancer_African_American	28877.0	3747	Inverse variance weighted	23	0.100468139899119	0.213259254705047	0.637563616061262	0.999912710047834	1.10568841379849	0.727952122079277	1.67943307166441	0.78732875210169	0.50395140947017	0.815	eQTL_GCST90624810_Lung_cancer_African_American.csv	GWAS Small-cell lung cancer (African American)	GWAS Catalog	GWAS Catalog	GWAS Small-cell lung cancer (African American)	lung	Small-cell lung cancer (African American)
ORAI2	ORAI2	Lung_cancer_African_American	28877.0	3747	Weighted mode	23	-0.0857185547265011	0.291696187306843	0.771617545993116	0.999912710047834	0.917852520124908	0.518174572034913	1.62580970615996	0.78732875210169	0.50395140947017	0.815	eQTL_GCST90624810_Lung_cancer_African_American.csv	GWAS Small-cell lung cancer (African American)	GWAS Catalog	GWAS Catalog	GWAS Small-cell lung cancer (African American)	lung	Small-cell lung cancer (African American)
ORAI2	ORAI2	Lung_cancer_African_American	28877.0	3747	MR Egger	23	-0.103968913942677	0.368610445096583	0.780661321341379	0.999912710047834	0.901253313397912	0.437602031143662	1.85615576963366	0.78732875210169	0.50395140947017	0.815	eQTL_GCST90624810_Lung_cancer_African_American.csv	GWAS Small-cell lung cancer (African American)	GWAS Catalog	GWAS Catalog	GWAS Small-cell lung cancer (African American)	lung	Small-cell lung cancer (African American)
ORAI2	ORAI2	Lung_cancer_African_American	28877.0	3747	Weighted median	23	-0.0634696876856915	0.290366888523579	0.826973764153637	0.999912710047834	0.938502567054295	0.531214816239421	1.65806193924103	0.78732875210169	0.50395140947017	0.815	eQTL_GCST90624810_Lung_cancer_African_American.csv	GWAS Small-cell lung cancer (African American)	GWAS Catalog	GWAS Catalog	GWAS Small-cell lung cancer (African American)	lung	Small-cell lung cancer (African American)
```

### Organ expression (4 rows)

```tsv
organ	avg_expr	pct_expr	n_cells	n_samples	scaled_avg_expr
stomach	0.2839	17.8942	24304	7	1.5594
lung	0.2199	22.3544	37335	15	0.117
pancreas	0.1897	15.7203	78650	24	-0.5651
small_intestine	0.1655	10.5994	66145	30	-1.1113
```

### Pooled cell-type expression (17 rows)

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

### Organ–cell-type expression (64 rows)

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

