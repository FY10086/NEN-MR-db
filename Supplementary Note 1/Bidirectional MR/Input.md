# NENIA Bidirectional MR results: Small-cell lung cancer

## 1. Dataset information

| Field | Value |
|---|---|
| Database | NENIA |
| Data release | NENIA v1.0 |
| Module | Bidirectional MR |
| Clinical feature scope | GCST004746_Lung_cancer |
| NEN endpoint | Small-cell lung cancer |
| Current strongest feature | Smoking dependency |

## 2. Query conditions

| Query condition | Current value |
|---|---|
| Clinical feature scope | `GCST004746_Lung_cancer` |
| NEN endpoint | `Small-cell lung cancer` |
| Direction filter | `Both available directions in the current result set` |
| Dataset | `GCST004746_Lung_cancer_-8.csv` |
| MR method filter | `ALL` |
| P-value threshold | `Not applied` |
| FDR threshold | `Not applied` |
| Instrument threshold | `-8` |
| Minimum nsnp | `No additional minimum beyond source result files` |
| Result sorting rule | `fdr and pval ascending within the current filter` |
| Current full-query record count | `5523` |
| Exported FDR < 0.05 count | `27` |
| Nominally significant records in source summary (P < 0.05, FDR ≥ 0.05) | `231` |

## 3. MR results with FDR < 0.05

```tsv
exposure	outcome	sample_exposure	sample_outcome	direction	method	nsnp	beta	se	pval	fdr	or	or_lci95	or_uci95	heterogeneity_pval	pleiotropy_pval	mrpresso_pval	nen_cancer_type	feature	nen_role	discussion_focus_group	discussion_focus_rank	direction_call	clinical_feature_readable_label	clinical_feature_raw_label	clinical_feature_source	clinical_feature_finngen_category
SMOKING_DEPEND	Lung_cancer	498623	24108	SMOKING_DEPEND -> Small-cell lung cancer	Wald ratio	1	1.68923775297901	0.180749952714205	9.126969306630161e-21	5.0408251480518403e-17	5.41535129612318	3.79987376201882	7.71763261020609				Small-cell lung cancer	SMOKING_DEPEND	outcome	fdr_lt_0_05	1	risk_direction	Smoking dependency	SMOKING_DEPEND	GWAS Catalog or source GWAS trait label	
Lung_cancer	C3_NSCLC_SQUAM_EXALLC	24108	380647	Small-cell lung cancer -> NSCLC_SQUAM_EXALLC	Inverse variance weighted	2	0.907703081805429	0.0992826394849861	6.09593386133907e-20	1.68339213580878e-16	2.47862279617765	2.04032499902539	3.01107469087825	0.374687672053137			Small-cell lung cancer	NSCLC_SQUAM_EXALLC	exposure	fdr_lt_0_05	2	risk_direction	Non-small cell lung cancer, squamous, excluding all cancers (controls excluding all cancers)	C3_NSCLC_SQUAM_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
C3_NSCLC_SQUAM_EXALLC	Lung_cancer	380647	24108	NSCLC_SQUAM_EXALLC -> Small-cell lung cancer	Wald ratio	1	0.929234763275818	0.102909598083283	1.7226592054648702e-19	2.37856169794562e-16	2.53257042001623	2.06996552186062	3.09856027291505				Small-cell lung cancer	NSCLC_SQUAM_EXALLC	outcome	fdr_lt_0_05	3	risk_direction	Non-small cell lung cancer, squamous, excluding all cancers (controls excluding all cancers)	C3_NSCLC_SQUAM_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
J10_RESPOTHER	Lung_cancer	500348	24108	RESPOTHER -> Small-cell lung cancer	Wald ratio	1	2.89382271137569	0.320481049484321	1.7226592054648702e-19	2.37856169794562e-16	18.0622244677501	9.63767458968341	33.8508993728235				Small-cell lung cancer	RESPOTHER	outcome	fdr_lt_0_05	4	risk_direction	Other diseases of the respiratory system	J10_RESPOTHER	FinnGen phenotype label	X Diseases of the respiratory system (J10_)
C3_NSCLC_ADENO_EXALLC	Lung_cancer	380968	24108	NSCLC_ADENO_EXALLC -> Small-cell lung cancer	Wald ratio	1	1.04520703969002	0.11734834810972	5.24913000625337e-19	5.798189004907469e-16	2.84398728094666	2.25963721801089	3.57945230752852				Small-cell lung cancer	NSCLC_ADENO_EXALLC	outcome	fdr_lt_0_05	5	risk_direction	Non-small cell lung cancer, adenocarcinoma, excluding all cancers (controls excluding all cancers)	C3_NSCLC_ADENO_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
J10_PLEURA	Lung_cancer	500348	24108	PLEURA -> Small-cell lung cancer	Wald ratio	1	3.42658683594443	0.437170512240774	4.57409323772313e-15	3.7051968928144895e-12	30.7714353496813	13.062331523933	72.4894504281053				Small-cell lung cancer	PLEURA	outcome	fdr_lt_0_05	6	risk_direction	Other diseases of pleura	J10_PLEURA	FinnGen phenotype label	X Diseases of the respiratory system (J10_)
J10_PNEUMOTHORAX	Lung_cancer	482368	24108	PNEUMOTHORAX -> Small-cell lung cancer	Wald ratio	1	1.38237672253474	0.176440691670613	4.6960670377877e-15	3.7051968928144895e-12	3.9843601013978	2.81948139867863	5.63051255633416				Small-cell lung cancer	PNEUMOTHORAX	outcome	fdr_lt_0_05	7	risk_direction	Pneumothorax	J10_PNEUMOTHORAX	FinnGen phenotype label	X Diseases of the respiratory system (J10_)
Lung_cancer	C3_BRONCHUS_LUNG_EXALLC	24108	388388	Small-cell lung cancer -> BRONCHUS_LUNG_EXALLC	Inverse variance weighted	2	0.701249691508616	0.107209316966961	6.11334256291911e-11	4.22049887187528e-08	2.01627085025256	1.6341445072442	2.48775314762948	0.0209299112627298			Small-cell lung cancer	BRONCHUS_LUNG_EXALLC	exposure	fdr_lt_0_05	8	risk_direction	Malignant neoplasm of bronchus and lung, excluding all cancers (controls excluding all cancers)	C3_BRONCHUS_LUNG_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
C3_BRONCHUS_LUNG_EXALLC	Lung_cancer	388388	24108	BRONCHUS_LUNG_EXALLC -> Small-cell lung cancer	Weighted median	5	0.986921246201386	0.15270514842874	1.0270120259081501e-10	6.30243046565632e-08	2.68296156565073	1.98897445227302	3.61909262058785	0.0106251890173988	0.958893909310367	0.187	Small-cell lung cancer	BRONCHUS_LUNG_EXALLC	outcome	fdr_lt_0_05	9	risk_direction	Malignant neoplasm of bronchus and lung, excluding all cancers (controls excluding all cancers)	C3_BRONCHUS_LUNG_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
Lung_cancer	C3_SCLC_EXALLC	24108	379658	Small-cell lung cancer -> SCLC_EXALLC	Inverse variance weighted	2	0.855626389354535	0.138503987571701	6.50709887567178e-10	3.59387070903353e-07	2.35284771784864	1.79348126828846	3.0866742135916	0.459410118670484			Small-cell lung cancer	SCLC_EXALLC	exposure	fdr_lt_0_05	10	risk_direction	Small cell lung cancer, excluding all cancers (controls excluding all cancers)	C3_SCLC_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
Lung_cancer	C3_LUNG_NONSMALL_EXALLC	24108	385195	Small-cell lung cancer -> LUNG_NONSMALL_EXALLC	Inverse variance weighted	2	0.746317767845784	0.126155634260807	3.3016666104848704e-09	1.65773678997345e-06	2.10921906550692	1.64716021724534	2.70089395052167	0.0234812898650625			Small-cell lung cancer	LUNG_NONSMALL_EXALLC	exposure	fdr_lt_0_05	11	risk_direction	Non-small cell lung cancer, excluding all cancers (controls excluding all cancers)	C3_LUNG_NONSMALL_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
C3_LUNG_NONSMALL_EXALLC	Lung_cancer	385195	24108	LUNG_NONSMALL_EXALLC -> Small-cell lung cancer	Weighted median	6	0.887224420365529	0.16348668170626	5.73440861821054e-08	2.6392615665314e-05	2.42838012627765	1.76260093865144	3.34564104011657	0.0006040109528335	0.736856482322558	0.06	Small-cell lung cancer	LUNG_NONSMALL_EXALLC	outcome	fdr_lt_0_05	12	risk_direction	Non-small cell lung cancer, excluding all cancers (controls excluding all cancers)	C3_LUNG_NONSMALL_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
EVER_SMOKER	Lung_cancer	295764	24108	EVER_SMOKER -> Small-cell lung cancer	Inverse variance weighted	63	0.657384456809087	0.12255428814746	8.13869281066839e-08	3.45769233794781e-05	1.92973841374102	1.51767271360229	2.453684718775	0.185274679482726	0.25161635699231	0.206	Small-cell lung cancer	EVER_SMOKER	outcome	fdr_lt_0_05	13	risk_direction	EVER_SMOKER	EVER_SMOKER	GWAS Catalog or source GWAS trait label	
C3_BRONCHUS_LUNG_EXALLC	Lung_cancer	388388	24108	BRONCHUS_LUNG_EXALLC -> Small-cell lung cancer	Inverse variance weighted	5	0.954772190373818	0.189624886982857	4.77705667778148e-07	0.0001884548859384	2.59807864817223	1.79159701974111	3.7675953842923	0.0106251890173988	0.958893909310367	0.187	Small-cell lung cancer	BRONCHUS_LUNG_EXALLC	outcome	fdr_lt_0_05	14	risk_direction	Malignant neoplasm of bronchus and lung, excluding all cancers (controls excluding all cancers)	C3_BRONCHUS_LUNG_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
L12_BULLOUS	Lung_cancer	500348	24108	BULLOUS -> Small-cell lung cancer	Inverse variance weighted	4	0.200803093253604	0.0420587240873542	1.80288091160482e-06	0.0006541341130534	1.22238405245786	1.12565827069597	1.3274213059168	0.537340266412349	0.364363115659024	0.517	Small-cell lung cancer	BULLOUS	outcome	fdr_lt_0_05	15	risk_direction	Bullous disorders	L12_BULLOUS	FinnGen phenotype label	XII Diseases of the skin and subcutaneous tissue (L12_)
J10_COPD	Lung_cancer	433208	24108	COPD -> Small-cell lung cancer	Weighted mode	21	1.25042816727492	0.188829494748162	1.89501101011308e-06	0.0006541341130534	3.49183772807756	2.41167700346158	5.05578927100307	4.39069639174676e-10	0.0001862713827597	<0.001	Small-cell lung cancer	COPD	outcome	fdr_lt_0_05	16	risk_direction	COPD	J10_COPD	FinnGen phenotype label	X Diseases of the respiratory system (J10_)
COPD_EARLY	Lung_cancer	486813	24108	COPD_EARLY -> Small-cell lung cancer	Weighted median	6	1.10514765269944	0.241534646500114	4.75028743850933e-06	0.0015432845601698	3.01967029836278	1.8808799870758	4.84794818035718	1.00609649992724e-10	0.153445243041199	0.002	Small-cell lung cancer	COPD_EARLY	outcome	fdr_lt_0_05	17	risk_direction	Early onset COPD	COPD_EARLY	GWAS Catalog or source GWAS trait label	
J10_COPD	Lung_cancer	433208	24108	COPD -> Small-cell lung cancer	MR Egger	21	1.74557155719507	0.290995567702112	9.00559686694995e-06	0.0027632173053424	5.72917509104799	3.23885620555119	10.1342712182244	4.39069639174676e-10	0.0001862713827597	<0.001	Small-cell lung cancer	COPD	outcome	fdr_lt_0_05	18	risk_direction	COPD	J10_COPD	FinnGen phenotype label	X Diseases of the respiratory system (J10_)
Lung_cancer	C3_BLADDER_EXALLC	24108	383601	Small-cell lung cancer -> BLADDER_EXALLC	Inverse variance weighted	2	0.295755017579779	0.0669666006486662	1.00332504053654e-05	0.0027768961552482	1.34414082562094	1.17880413574099	1.53266730606205	0.354285798139564			Small-cell lung cancer	BLADDER_EXALLC	exposure	fdr_lt_0_05	19	risk_direction	Malignant neoplasm of bladder, excluding all cancers (controls excluding all cancers)	C3_BLADDER_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
COPD_LATER	Lung_cancer	229120	24108	COPD_LATER -> Small-cell lung cancer	Weighted median	6	1.14885894516756	0.260159979360772	1.00557528707161e-05	0.0027768961552482	3.15459129361987	1.89448187757235	5.25285902577987	1.45676714346823e-07	0.0826835155844693	0.013	Small-cell lung cancer	COPD_LATER	outcome	fdr_lt_0_05	20	risk_direction	Later onset COPD	COPD_LATER	GWAS Catalog or source GWAS trait label	
L12_BULLOUS	Lung_cancer	500348	24108	BULLOUS -> Small-cell lung cancer	Weighted median	4	0.202141565688267	0.0475878818446986	2.15925305646503e-05	0.005678835538503	1.22402127526101	1.11501662740602	1.34368227833255	0.537340266412349	0.364363115659024	0.517	Small-cell lung cancer	BULLOUS	outcome	fdr_lt_0_05	21	risk_direction	Bullous disorders	L12_BULLOUS	FinnGen phenotype label	XII Diseases of the skin and subcutaneous tissue (L12_)
C3_LUNG_NONSMALL_EXALLC	Lung_cancer	385195	24108	LUNG_NONSMALL_EXALLC -> Small-cell lung cancer	Inverse variance weighted	6	0.760027755036944	0.185498725160312	4.1815443449311e-05	0.0100876187500919	2.13833556925592	1.48653848637968	3.07592373062663	0.0006040109528335	0.736856482322558	0.06	Small-cell lung cancer	LUNG_NONSMALL_EXALLC	outcome	fdr_lt_0_05	22	risk_direction	Non-small cell lung cancer, excluding all cancers (controls excluding all cancers)	C3_LUNG_NONSMALL_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
NECROVASC_FG	Lung_cancer	376567	24108	NECROVASC_FG -> Small-cell lung cancer	Wald ratio	1	0.703581674098901	0.172181668418212	4.3835388376282e-05	0.0100876187500919	2.02097824542115	1.44210752693559	2.83221118548947				Small-cell lung cancer	NECROVASC_FG	outcome	fdr_lt_0_05	23	risk_direction	Other necrotizing vasculopathies (FG)	NECROVASC_FG	GWAS Catalog or source GWAS trait label	
M13_TEMPARTERIT	Lung_cancer	485485	24108	TEMPARTERIT -> Small-cell lung cancer	Wald ratio	1	0.52868936431779	0.129381733740844	4.38353883762821e-05	0.0100876187500919	1.69670708585992	1.31666386999171	2.18644636707879				Small-cell lung cancer	TEMPARTERIT	outcome	fdr_lt_0_05	24	risk_direction	Temporal arteritis	M13_TEMPARTERIT	FinnGen phenotype label	XIII Diseases of the musculoskeletal system and connective tissue (M13_)
BMI_IRN	Lung_cancer	500348	24108	BMI_IRN -> Small-cell lung cancer	Inverse variance weighted	325	0.444210364679	0.110561591637021	5.87530357645508e-05	0.0129797206611046	1.55925846402943	1.25546954878796	1.93655589655249	0.131962175075794	0.780491155254572	0.11	Small-cell lung cancer	BMI_IRN	outcome	fdr_lt_0_05	25	risk_direction	Body-mass index, inverse-rank normalized	BMI_IRN	GWAS Catalog or source GWAS trait label	
Lung_cancer	C3_NSCLC_ADENO_EXALLC	24108	380968	Small-cell lung cancer -> NSCLC_ADENO_EXALLC	Inverse variance weighted	2	0.776550518702886	0.202236272957819	0.0001231254596917	0.0261546889952987	2.17396028139124	1.46252943103434	3.23145859822065	0.0356066227699951			Small-cell lung cancer	NSCLC_ADENO_EXALLC	exposure	fdr_lt_0_05	26	risk_direction	Non-small cell lung cancer, adenocarcinoma, excluding all cancers (controls excluding all cancers)	C3_NSCLC_ADENO_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
Lung_cancer	H7_IRIDOACUTE	24108	481429	Small-cell lung cancer -> IRIDOACUTE	Inverse variance weighted	2	-0.186873202313138	0.0507103308330098	0.0002286029121414	0.0467619956947115	0.829548914600596	0.751063219191343	0.916236322231234	0.534669191280927			Small-cell lung cancer	IRIDOACUTE	exposure	fdr_lt_0_05	27	protective_direction	Acute and subacute iridocyclitis	H7_IRIDOACUTE	FinnGen phenotype label	VII Diseases of the eye and adnexa (H7_)
```

## 4. Nominally significant MR records (P < 0.05 and FDR ≥ 0.05)

| Effect direction | Records in source summary | Records listed in this export |
|---|---:|---:|
| OR > 1 | 123 | 20 |
| OR < 1 | 108 | 20 |

```tsv
nominal_group	clinical_feature_readable_label	method	direction_call
NEN -> Trait (OR > 1)	Cluster headache, wide	Inverse variance weighted	risk_direction
Trait -> NEN (OR > 1)	EVER_SMOKER	Weighted median	risk_direction
NEN -> Trait (OR > 1)	Other diseases of blood and blood-forming organs, wide	Inverse variance weighted	risk_direction
NEN -> Trait (OR > 1)	Benign neoplasm: Bronchus and lung	Inverse variance weighted	risk_direction
Trait -> NEN (OR > 1)	Non-small cell lung cancer, excluding all cancers (controls excluding all cancers)	Weighted mode	risk_direction
Trait -> NEN (OR > 1)	Early onset COPD	Weighted mode	risk_direction
NEN -> Trait (OR > 1)	Noninfective disorders of pinna	Inverse variance weighted	risk_direction
Trait -> NEN (OR > 1)	Weight, inverse-rank normalized	Inverse variance weighted	risk_direction
Trait -> NEN (OR > 1)	Later onset COPD	Weighted mode	risk_direction
NEN -> Trait (OR > 1)	Unspecified chronic bronchitis	Inverse variance weighted	risk_direction
Trait -> NEN (OR > 1)	COPD	Weighted median	risk_direction
Trait -> NEN (OR > 1)	CURRENT_SMOKER	Weighted median	risk_direction
Trait -> NEN (OR > 1)	Pain (limb, back, neck, head abdominally)	Inverse variance weighted	risk_direction
Trait -> NEN (OR > 1)	Malignant neoplasm of bronchus and lung, excluding all cancers (controls excluding all cancers)	Weighted mode	risk_direction
NEN -> Trait (OR > 1)	Carcinoma in situ of skin (controls excluding all cancers)	Inverse variance weighted	risk_direction
Trait -> NEN (OR > 1)	Tobacco use	Wald ratio	risk_direction
NEN -> Trait (OR > 1)	Cluster headache, strict, including avohilmo	Inverse variance weighted	risk_direction
NEN -> Trait (OR > 1)	Adrenogenital disorders	Inverse variance weighted	risk_direction
Trait -> NEN (OR > 1)	Glaucoma, exfoliation	Weighted median	risk_direction
NEN -> Trait (OR > 1)	Respiratory tuberculosis	Inverse variance weighted	risk_direction
NEN -> Trait (OR < 1)	Iridocyclitis	Inverse variance weighted	protective_direction
NEN -> Trait (OR < 1)	Anterior Iridocyclitis	Inverse variance weighted	protective_direction
NEN -> Trait (OR < 1)	Hypertrophy of breast in women and men	Inverse variance weighted	protective_direction
NEN -> Trait (OR < 1)	Motor neuron disease	Inverse variance weighted	protective_direction
NEN -> Trait (OR < 1)	Hypertrophy of breast	Inverse variance weighted	protective_direction
NEN -> Trait (OR < 1)	Polyarthropathies	Inverse variance weighted	protective_direction
Trait -> NEN (OR < 1)	Vascular dementia (undefined)	Inverse variance weighted	protective_direction
Trait -> NEN (OR < 1)	Alzheimer’s disease (Atypical or mixed) (more control exclusions)	Inverse variance weighted	protective_direction
NEN -> Trait (OR < 1)	Codeine or tramadol medication	Inverse variance weighted	protective_direction
NEN -> Trait (OR < 1)	Gonarthrosis, primary, with knee surgery	Inverse variance weighted	protective_direction
Trait -> NEN (OR < 1)	Dementia due to Parkinson's disease (more control exclusions)	Inverse variance weighted	protective_direction
NEN -> Trait (OR < 1)	Other specified and unspecified disorders of iris and ciliary body	Inverse variance weighted	protective_direction
Trait -> NEN (OR < 1)	Any dementia (more control exclusions)	Weighted median	protective_direction
Trait -> NEN (OR < 1)	Alzheimer disease	Weighted median	protective_direction
NEN -> Trait (OR < 1)	Gout	Inverse variance weighted	protective_direction
NEN -> Trait (OR < 1)	Seronegative rheumatoid arthritis	Inverse variance weighted	protective_direction
Trait -> NEN (OR < 1)	Alzheimer’s disease, wide definition	Weighted median	protective_direction
NEN -> Trait (OR < 1)	Vascular dementia (undefined)	Inverse variance weighted	protective_direction
NEN -> Trait (OR < 1)	Benign neoplasm: Other and unspecified parts of mouth	Inverse variance weighted	protective_direction
NEN -> Trait (OR < 1)	Other (seronegative) rheumatoid arthritis, wide	Inverse variance weighted	protective_direction
```

## 5. Trait-to-NEN records with FDR < 0.05

```tsv
exposure	outcome	sample_exposure	sample_outcome	direction	method	nsnp	beta	se	pval	fdr	or	or_lci95	or_uci95	heterogeneity_pval	pleiotropy_pval	mrpresso_pval	nen_cancer_type	feature	nen_role	discussion_focus_group	discussion_focus_rank	direction_call	clinical_feature_readable_label	clinical_feature_raw_label	clinical_feature_source	clinical_feature_finngen_category
SMOKING_DEPEND	Lung_cancer	498623	24108	SMOKING_DEPEND -> Small-cell lung cancer	Wald ratio	1	1.68923775297901	0.180749952714205	9.126969306630161e-21	5.0408251480518403e-17	5.41535129612318	3.79987376201882	7.71763261020609				Small-cell lung cancer	SMOKING_DEPEND	outcome	fdr_lt_0_05	1	risk_direction	Smoking dependency	SMOKING_DEPEND	GWAS Catalog or source GWAS trait label	
C3_NSCLC_SQUAM_EXALLC	Lung_cancer	380647	24108	NSCLC_SQUAM_EXALLC -> Small-cell lung cancer	Wald ratio	1	0.929234763275818	0.102909598083283	1.7226592054648702e-19	2.37856169794562e-16	2.53257042001623	2.06996552186062	3.09856027291505				Small-cell lung cancer	NSCLC_SQUAM_EXALLC	outcome	fdr_lt_0_05	3	risk_direction	Non-small cell lung cancer, squamous, excluding all cancers (controls excluding all cancers)	C3_NSCLC_SQUAM_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
J10_RESPOTHER	Lung_cancer	500348	24108	RESPOTHER -> Small-cell lung cancer	Wald ratio	1	2.89382271137569	0.320481049484321	1.7226592054648702e-19	2.37856169794562e-16	18.0622244677501	9.63767458968341	33.8508993728235				Small-cell lung cancer	RESPOTHER	outcome	fdr_lt_0_05	4	risk_direction	Other diseases of the respiratory system	J10_RESPOTHER	FinnGen phenotype label	X Diseases of the respiratory system (J10_)
C3_NSCLC_ADENO_EXALLC	Lung_cancer	380968	24108	NSCLC_ADENO_EXALLC -> Small-cell lung cancer	Wald ratio	1	1.04520703969002	0.11734834810972	5.24913000625337e-19	5.798189004907469e-16	2.84398728094666	2.25963721801089	3.57945230752852				Small-cell lung cancer	NSCLC_ADENO_EXALLC	outcome	fdr_lt_0_05	5	risk_direction	Non-small cell lung cancer, adenocarcinoma, excluding all cancers (controls excluding all cancers)	C3_NSCLC_ADENO_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
J10_PLEURA	Lung_cancer	500348	24108	PLEURA -> Small-cell lung cancer	Wald ratio	1	3.42658683594443	0.437170512240774	4.57409323772313e-15	3.7051968928144895e-12	30.7714353496813	13.062331523933	72.4894504281053				Small-cell lung cancer	PLEURA	outcome	fdr_lt_0_05	6	risk_direction	Other diseases of pleura	J10_PLEURA	FinnGen phenotype label	X Diseases of the respiratory system (J10_)
J10_PNEUMOTHORAX	Lung_cancer	482368	24108	PNEUMOTHORAX -> Small-cell lung cancer	Wald ratio	1	1.38237672253474	0.176440691670613	4.6960670377877e-15	3.7051968928144895e-12	3.9843601013978	2.81948139867863	5.63051255633416				Small-cell lung cancer	PNEUMOTHORAX	outcome	fdr_lt_0_05	7	risk_direction	Pneumothorax	J10_PNEUMOTHORAX	FinnGen phenotype label	X Diseases of the respiratory system (J10_)
C3_BRONCHUS_LUNG_EXALLC	Lung_cancer	388388	24108	BRONCHUS_LUNG_EXALLC -> Small-cell lung cancer	Weighted median	5	0.986921246201386	0.15270514842874	1.0270120259081501e-10	6.30243046565632e-08	2.68296156565073	1.98897445227302	3.61909262058785	0.0106251890173988	0.958893909310367	0.187	Small-cell lung cancer	BRONCHUS_LUNG_EXALLC	outcome	fdr_lt_0_05	9	risk_direction	Malignant neoplasm of bronchus and lung, excluding all cancers (controls excluding all cancers)	C3_BRONCHUS_LUNG_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
C3_LUNG_NONSMALL_EXALLC	Lung_cancer	385195	24108	LUNG_NONSMALL_EXALLC -> Small-cell lung cancer	Weighted median	6	0.887224420365529	0.16348668170626	5.73440861821054e-08	2.6392615665314e-05	2.42838012627765	1.76260093865144	3.34564104011657	0.0006040109528335	0.736856482322558	0.06	Small-cell lung cancer	LUNG_NONSMALL_EXALLC	outcome	fdr_lt_0_05	12	risk_direction	Non-small cell lung cancer, excluding all cancers (controls excluding all cancers)	C3_LUNG_NONSMALL_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
EVER_SMOKER	Lung_cancer	295764	24108	EVER_SMOKER -> Small-cell lung cancer	Inverse variance weighted	63	0.657384456809087	0.12255428814746	8.13869281066839e-08	3.45769233794781e-05	1.92973841374102	1.51767271360229	2.453684718775	0.185274679482726	0.25161635699231	0.206	Small-cell lung cancer	EVER_SMOKER	outcome	fdr_lt_0_05	13	risk_direction	EVER_SMOKER	EVER_SMOKER	GWAS Catalog or source GWAS trait label	
C3_BRONCHUS_LUNG_EXALLC	Lung_cancer	388388	24108	BRONCHUS_LUNG_EXALLC -> Small-cell lung cancer	Inverse variance weighted	5	0.954772190373818	0.189624886982857	4.77705667778148e-07	0.0001884548859384	2.59807864817223	1.79159701974111	3.7675953842923	0.0106251890173988	0.958893909310367	0.187	Small-cell lung cancer	BRONCHUS_LUNG_EXALLC	outcome	fdr_lt_0_05	14	risk_direction	Malignant neoplasm of bronchus and lung, excluding all cancers (controls excluding all cancers)	C3_BRONCHUS_LUNG_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
L12_BULLOUS	Lung_cancer	500348	24108	BULLOUS -> Small-cell lung cancer	Inverse variance weighted	4	0.200803093253604	0.0420587240873542	1.80288091160482e-06	0.0006541341130534	1.22238405245786	1.12565827069597	1.3274213059168	0.537340266412349	0.364363115659024	0.517	Small-cell lung cancer	BULLOUS	outcome	fdr_lt_0_05	15	risk_direction	Bullous disorders	L12_BULLOUS	FinnGen phenotype label	XII Diseases of the skin and subcutaneous tissue (L12_)
J10_COPD	Lung_cancer	433208	24108	COPD -> Small-cell lung cancer	Weighted mode	21	1.25042816727492	0.188829494748162	1.89501101011308e-06	0.0006541341130534	3.49183772807756	2.41167700346158	5.05578927100307	4.39069639174676e-10	0.0001862713827597	<0.001	Small-cell lung cancer	COPD	outcome	fdr_lt_0_05	16	risk_direction	COPD	J10_COPD	FinnGen phenotype label	X Diseases of the respiratory system (J10_)
COPD_EARLY	Lung_cancer	486813	24108	COPD_EARLY -> Small-cell lung cancer	Weighted median	6	1.10514765269944	0.241534646500114	4.75028743850933e-06	0.0015432845601698	3.01967029836278	1.8808799870758	4.84794818035718	1.00609649992724e-10	0.153445243041199	0.002	Small-cell lung cancer	COPD_EARLY	outcome	fdr_lt_0_05	17	risk_direction	Early onset COPD	COPD_EARLY	GWAS Catalog or source GWAS trait label	
J10_COPD	Lung_cancer	433208	24108	COPD -> Small-cell lung cancer	MR Egger	21	1.74557155719507	0.290995567702112	9.00559686694995e-06	0.0027632173053424	5.72917509104799	3.23885620555119	10.1342712182244	4.39069639174676e-10	0.0001862713827597	<0.001	Small-cell lung cancer	COPD	outcome	fdr_lt_0_05	18	risk_direction	COPD	J10_COPD	FinnGen phenotype label	X Diseases of the respiratory system (J10_)
COPD_LATER	Lung_cancer	229120	24108	COPD_LATER -> Small-cell lung cancer	Weighted median	6	1.14885894516756	0.260159979360772	1.00557528707161e-05	0.0027768961552482	3.15459129361987	1.89448187757235	5.25285902577987	1.45676714346823e-07	0.0826835155844693	0.013	Small-cell lung cancer	COPD_LATER	outcome	fdr_lt_0_05	20	risk_direction	Later onset COPD	COPD_LATER	GWAS Catalog or source GWAS trait label	
L12_BULLOUS	Lung_cancer	500348	24108	BULLOUS -> Small-cell lung cancer	Weighted median	4	0.202141565688267	0.0475878818446986	2.15925305646503e-05	0.005678835538503	1.22402127526101	1.11501662740602	1.34368227833255	0.537340266412349	0.364363115659024	0.517	Small-cell lung cancer	BULLOUS	outcome	fdr_lt_0_05	21	risk_direction	Bullous disorders	L12_BULLOUS	FinnGen phenotype label	XII Diseases of the skin and subcutaneous tissue (L12_)
C3_LUNG_NONSMALL_EXALLC	Lung_cancer	385195	24108	LUNG_NONSMALL_EXALLC -> Small-cell lung cancer	Inverse variance weighted	6	0.760027755036944	0.185498725160312	4.1815443449311e-05	0.0100876187500919	2.13833556925592	1.48653848637968	3.07592373062663	0.0006040109528335	0.736856482322558	0.06	Small-cell lung cancer	LUNG_NONSMALL_EXALLC	outcome	fdr_lt_0_05	22	risk_direction	Non-small cell lung cancer, excluding all cancers (controls excluding all cancers)	C3_LUNG_NONSMALL_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
NECROVASC_FG	Lung_cancer	376567	24108	NECROVASC_FG -> Small-cell lung cancer	Wald ratio	1	0.703581674098901	0.172181668418212	4.3835388376282e-05	0.0100876187500919	2.02097824542115	1.44210752693559	2.83221118548947				Small-cell lung cancer	NECROVASC_FG	outcome	fdr_lt_0_05	23	risk_direction	Other necrotizing vasculopathies (FG)	NECROVASC_FG	GWAS Catalog or source GWAS trait label	
M13_TEMPARTERIT	Lung_cancer	485485	24108	TEMPARTERIT -> Small-cell lung cancer	Wald ratio	1	0.52868936431779	0.129381733740844	4.38353883762821e-05	0.0100876187500919	1.69670708585992	1.31666386999171	2.18644636707879				Small-cell lung cancer	TEMPARTERIT	outcome	fdr_lt_0_05	24	risk_direction	Temporal arteritis	M13_TEMPARTERIT	FinnGen phenotype label	XIII Diseases of the musculoskeletal system and connective tissue (M13_)
BMI_IRN	Lung_cancer	500348	24108	BMI_IRN -> Small-cell lung cancer	Inverse variance weighted	325	0.444210364679	0.110561591637021	5.87530357645508e-05	0.0129797206611046	1.55925846402943	1.25546954878796	1.93655589655249	0.131962175075794	0.780491155254572	0.11	Small-cell lung cancer	BMI_IRN	outcome	fdr_lt_0_05	25	risk_direction	Body-mass index, inverse-rank normalized	BMI_IRN	GWAS Catalog or source GWAS trait label	
```

## 6. NEN-to-trait records with FDR < 0.05

```tsv
exposure	outcome	sample_exposure	sample_outcome	direction	method	nsnp	beta	se	pval	fdr	or	or_lci95	or_uci95	heterogeneity_pval	pleiotropy_pval	mrpresso_pval	nen_cancer_type	feature	nen_role	discussion_focus_group	discussion_focus_rank	direction_call	clinical_feature_readable_label	clinical_feature_raw_label	clinical_feature_source	clinical_feature_finngen_category
Lung_cancer	C3_NSCLC_SQUAM_EXALLC	24108	380647	Small-cell lung cancer -> NSCLC_SQUAM_EXALLC	Inverse variance weighted	2	0.907703081805429	0.0992826394849861	6.09593386133907e-20	1.68339213580878e-16	2.47862279617765	2.04032499902539	3.01107469087825	0.374687672053137			Small-cell lung cancer	NSCLC_SQUAM_EXALLC	exposure	fdr_lt_0_05	2	risk_direction	Non-small cell lung cancer, squamous, excluding all cancers (controls excluding all cancers)	C3_NSCLC_SQUAM_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
Lung_cancer	C3_BRONCHUS_LUNG_EXALLC	24108	388388	Small-cell lung cancer -> BRONCHUS_LUNG_EXALLC	Inverse variance weighted	2	0.701249691508616	0.107209316966961	6.11334256291911e-11	4.22049887187528e-08	2.01627085025256	1.6341445072442	2.48775314762948	0.0209299112627298			Small-cell lung cancer	BRONCHUS_LUNG_EXALLC	exposure	fdr_lt_0_05	8	risk_direction	Malignant neoplasm of bronchus and lung, excluding all cancers (controls excluding all cancers)	C3_BRONCHUS_LUNG_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
Lung_cancer	C3_SCLC_EXALLC	24108	379658	Small-cell lung cancer -> SCLC_EXALLC	Inverse variance weighted	2	0.855626389354535	0.138503987571701	6.50709887567178e-10	3.59387070903353e-07	2.35284771784864	1.79348126828846	3.0866742135916	0.459410118670484			Small-cell lung cancer	SCLC_EXALLC	exposure	fdr_lt_0_05	10	risk_direction	Small cell lung cancer, excluding all cancers (controls excluding all cancers)	C3_SCLC_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
Lung_cancer	C3_LUNG_NONSMALL_EXALLC	24108	385195	Small-cell lung cancer -> LUNG_NONSMALL_EXALLC	Inverse variance weighted	2	0.746317767845784	0.126155634260807	3.3016666104848704e-09	1.65773678997345e-06	2.10921906550692	1.64716021724534	2.70089395052167	0.0234812898650625			Small-cell lung cancer	LUNG_NONSMALL_EXALLC	exposure	fdr_lt_0_05	11	risk_direction	Non-small cell lung cancer, excluding all cancers (controls excluding all cancers)	C3_LUNG_NONSMALL_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
Lung_cancer	C3_BLADDER_EXALLC	24108	383601	Small-cell lung cancer -> BLADDER_EXALLC	Inverse variance weighted	2	0.295755017579779	0.0669666006486662	1.00332504053654e-05	0.0027768961552482	1.34414082562094	1.17880413574099	1.53266730606205	0.354285798139564			Small-cell lung cancer	BLADDER_EXALLC	exposure	fdr_lt_0_05	19	risk_direction	Malignant neoplasm of bladder, excluding all cancers (controls excluding all cancers)	C3_BLADDER_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
Lung_cancer	C3_NSCLC_ADENO_EXALLC	24108	380968	Small-cell lung cancer -> NSCLC_ADENO_EXALLC	Inverse variance weighted	2	0.776550518702886	0.202236272957819	0.0001231254596917	0.0261546889952987	2.17396028139124	1.46252943103434	3.23145859822065	0.0356066227699951			Small-cell lung cancer	NSCLC_ADENO_EXALLC	exposure	fdr_lt_0_05	26	risk_direction	Non-small cell lung cancer, adenocarcinoma, excluding all cancers (controls excluding all cancers)	C3_NSCLC_ADENO_EXALLC	FinnGen phenotype label	II Neoplasms, from cancer register (ICD-O-3)
Lung_cancer	H7_IRIDOACUTE	24108	481429	Small-cell lung cancer -> IRIDOACUTE	Inverse variance weighted	2	-0.186873202313138	0.0507103308330098	0.0002286029121414	0.0467619956947115	0.829548914600596	0.751063219191343	0.916236322231234	0.534669191280927			Small-cell lung cancer	IRIDOACUTE	exposure	fdr_lt_0_05	27	protective_direction	Acute and subacute iridocyclitis	H7_IRIDOACUTE	FinnGen phenotype label	VII Diseases of the eye and adnexa (H7_)
```

## 7. MR sensitivity results

```tsv
feature	direction	method	nsnp	beta	or	pval	fdr	heterogeneity_pval	pleiotropy_pval	mrpresso_pval
SMOKING_DEPEND	SMOKING_DEPEND -> Small-cell lung cancer	Wald ratio	1	1.68923775297901	5.41535129612318	9.126969306630161e-21	5.0408251480518403e-17			
NSCLC_SQUAM_EXALLC	Small-cell lung cancer -> NSCLC_SQUAM_EXALLC	Inverse variance weighted	2	0.907703081805429	2.47862279617765	6.09593386133907e-20	1.68339213580878e-16	0.374687672053137		
NSCLC_SQUAM_EXALLC	NSCLC_SQUAM_EXALLC -> Small-cell lung cancer	Wald ratio	1	0.929234763275818	2.53257042001623	1.7226592054648702e-19	2.37856169794562e-16			
RESPOTHER	RESPOTHER -> Small-cell lung cancer	Wald ratio	1	2.89382271137569	18.0622244677501	1.7226592054648702e-19	2.37856169794562e-16			
NSCLC_ADENO_EXALLC	NSCLC_ADENO_EXALLC -> Small-cell lung cancer	Wald ratio	1	1.04520703969002	2.84398728094666	5.24913000625337e-19	5.798189004907469e-16			
PLEURA	PLEURA -> Small-cell lung cancer	Wald ratio	1	3.42658683594443	30.7714353496813	4.57409323772313e-15	3.7051968928144895e-12			
PNEUMOTHORAX	PNEUMOTHORAX -> Small-cell lung cancer	Wald ratio	1	1.38237672253474	3.9843601013978	4.6960670377877e-15	3.7051968928144895e-12			
BRONCHUS_LUNG_EXALLC	Small-cell lung cancer -> BRONCHUS_LUNG_EXALLC	Inverse variance weighted	2	0.701249691508616	2.01627085025256	6.11334256291911e-11	4.22049887187528e-08	0.0209299112627298		
BRONCHUS_LUNG_EXALLC	BRONCHUS_LUNG_EXALLC -> Small-cell lung cancer	Weighted median	5	0.986921246201386	2.68296156565073	1.0270120259081501e-10	6.30243046565632e-08	0.0106251890173988	0.958893909310367	0.187
SCLC_EXALLC	Small-cell lung cancer -> SCLC_EXALLC	Inverse variance weighted	2	0.855626389354535	2.35284771784864	6.50709887567178e-10	3.59387070903353e-07	0.459410118670484		
LUNG_NONSMALL_EXALLC	Small-cell lung cancer -> LUNG_NONSMALL_EXALLC	Inverse variance weighted	2	0.746317767845784	2.10921906550692	3.3016666104848704e-09	1.65773678997345e-06	0.0234812898650625		
LUNG_NONSMALL_EXALLC	LUNG_NONSMALL_EXALLC -> Small-cell lung cancer	Weighted median	6	0.887224420365529	2.42838012627765	5.73440861821054e-08	2.6392615665314e-05	0.0006040109528335	0.736856482322558	0.06
EVER_SMOKER	EVER_SMOKER -> Small-cell lung cancer	Inverse variance weighted	63	0.657384456809087	1.92973841374102	8.13869281066839e-08	3.45769233794781e-05	0.185274679482726	0.25161635699231	0.206
BRONCHUS_LUNG_EXALLC	BRONCHUS_LUNG_EXALLC -> Small-cell lung cancer	Inverse variance weighted	5	0.954772190373818	2.59807864817223	4.77705667778148e-07	0.0001884548859384	0.0106251890173988	0.958893909310367	0.187
BULLOUS	BULLOUS -> Small-cell lung cancer	Inverse variance weighted	4	0.200803093253604	1.22238405245786	1.80288091160482e-06	0.0006541341130534	0.537340266412349	0.364363115659024	0.517
COPD	COPD -> Small-cell lung cancer	Weighted mode	21	1.25042816727492	3.49183772807756	1.89501101011308e-06	0.0006541341130534	4.39069639174676e-10	0.0001862713827597	<0.001
COPD_EARLY	COPD_EARLY -> Small-cell lung cancer	Weighted median	6	1.10514765269944	3.01967029836278	4.75028743850933e-06	0.0015432845601698	1.00609649992724e-10	0.153445243041199	0.002
COPD	COPD -> Small-cell lung cancer	MR Egger	21	1.74557155719507	5.72917509104799	9.00559686694995e-06	0.0027632173053424	4.39069639174676e-10	0.0001862713827597	<0.001
BLADDER_EXALLC	Small-cell lung cancer -> BLADDER_EXALLC	Inverse variance weighted	2	0.295755017579779	1.34414082562094	1.00332504053654e-05	0.0027768961552482	0.354285798139564		
COPD_LATER	COPD_LATER -> Small-cell lung cancer	Weighted median	6	1.14885894516756	3.15459129361987	1.00557528707161e-05	0.0027768961552482	1.45676714346823e-07	0.0826835155844693	0.013
BULLOUS	BULLOUS -> Small-cell lung cancer	Weighted median	4	0.202141565688267	1.22402127526101	2.15925305646503e-05	0.005678835538503	0.537340266412349	0.364363115659024	0.517
LUNG_NONSMALL_EXALLC	LUNG_NONSMALL_EXALLC -> Small-cell lung cancer	Inverse variance weighted	6	0.760027755036944	2.13833556925592	4.1815443449311e-05	0.0100876187500919	0.0006040109528335	0.736856482322558	0.06
NECROVASC_FG	NECROVASC_FG -> Small-cell lung cancer	Wald ratio	1	0.703581674098901	2.02097824542115	4.3835388376282e-05	0.0100876187500919			
TEMPARTERIT	TEMPARTERIT -> Small-cell lung cancer	Wald ratio	1	0.52868936431779	1.69670708585992	4.38353883762821e-05	0.0100876187500919			
BMI_IRN	BMI_IRN -> Small-cell lung cancer	Inverse variance weighted	325	0.444210364679	1.55925846402943	5.87530357645508e-05	0.0129797206611046	0.131962175075794	0.780491155254572	0.11
NSCLC_ADENO_EXALLC	Small-cell lung cancer -> NSCLC_ADENO_EXALLC	Inverse variance weighted	2	0.776550518702886	2.17396028139124	0.0001231254596917	0.0261546889952987	0.0356066227699951		
IRIDOACUTE	Small-cell lung cancer -> IRIDOACUTE	Inverse variance weighted	2	-0.186873202313138	0.829548914600596	0.0002286029121414	0.0467619956947115	0.534669191280927		
```
