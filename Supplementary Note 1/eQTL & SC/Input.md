# NENIA eQTL & Single-Cell results: ORAI2

## 1. Dataset information

| Field | Value |
|---|---|
| Database | NENIA |
| Data release | NENIA v1.0 |
| Module | eQTL & Single-Cell |
| Gene | ORAI2 |
| NEN endpoint | Pancreatic NENs |
| Outcome | C3_PANCREAS_NEUROENDOCRINE_EXALLC |

## 2. Query conditions

| Query condition | Current value |
|---|---|
| Gene | `ORAI2` |
| NEN endpoint / outcome | `Pancreatic NENs` |
| eQTL exposure / molecular trait | `ORAI2` |
| Dataset | `eQTL_C3_PANCREAS_NEUROENDOCRINE_EXALLC.csv` |
| MR method filter | `ALL` |
| P-value threshold | `Not applied` |
| FDR threshold | `Not applied` |
| SNP / instrument threshold | `Dataset-defined instruments` |
| Organ filter | `Any` |
| Cell-type filter | `Any` |
| Result sorting rule | `fdr and pval ascending within the current filter` |

## 3. eQTL-MR results

```tsv
gene	exposure	outcome	sample_exposure	sample_outcome	method	nsnp	beta	se	pval	fdr	or	or_lci95	or_uci95	heterogeneity_pval	pleiotropy_pval	mrpresso_pval	nen_cancer_type
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	Inverse variance weighted	29	0.641344795225934	0.132578578870719	1.31502737365975e-06	0.0090561551799368	1.89903297337486	1.46446616070741	2.46255347561115	0.974806074515802	0.578585188180272	0.982	Pancreatic NENs
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	Weighted mode	29	0.632795179153395	0.172646966512046	0.0010230374369221	0.242941993641503	1.88286617896321	1.34233028837252	2.64106761099893	0.974806074515802	0.578585188180272	0.982	Pancreatic NENs
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	Weighted median	29	0.572048457397776	0.176642715648504	0.0012018143053396	0.26226484040297	1.77189298367243	1.25336098968304	2.50494851158686	0.974806074515802	0.578585188180272	0.982	Pancreatic NENs
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	MR Egger	29	0.544632972770706	0.21717316523368	0.0184615774850122	0.684309106757951	1.72397552028615	1.12634014750014	2.63871584542406	0.974806074515802	0.578585188180272	0.982	Pancreatic NENs
ORAI2	ORAI2	C3_PANCREAS_NEUROENDOCRINE_EXALLC	27855.0	378940	Simple mode	29	0.703811056089618	0.297345004501517	0.0250822733014103	0.745135543013709	2.02144187460634	1.12864166948676	3.62048235758491	0.974806074515802	0.578585188180272	0.982	Pancreatic NENs
```

## 4. Standardized expression by organ

```tsv
organ	avg_expr	pct_expr	n_cells	n_samples	scaled_avg_expr
stomach	0.2839	17.8942	24304	7	1.5594
lung	0.2199	22.3544	37335	15	0.117
pancreas	0.1897	15.7203	78650	24	-0.5651
small_intestine	0.1655	10.5994	66145	30	-1.1113
```

## 5. Standardized expression by cell type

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

## 6. Expression by organ and cell type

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
