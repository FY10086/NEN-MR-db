# MR

NENIA 的孟德尔随机化分析代码。

这三个脚本的结果是平台数据库直接读取的表：

- `eQTL_mr.R`：eQTL 对结局的单向 MR，输出 `MR_analysis/results/eQTL_*.csv`
- `gwascatalog_vs_finngen_mr_batch.R`：GWAS Catalog 对 FinnGen 的双向 MR，输出 `MR_analysis/results/双病/`
- `finngen_vs_ukb_mr_batch.R`：FinnGen 对 UK Biobank 的双向 MR，输出 `MR_analysis/results/finngen_ukb/`
