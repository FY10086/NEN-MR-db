#!/usr/bin/env Rscript
# ============================================================
# FinnGen R12 vs UKB Neale R2 批量两样本孟德尔随机化分析
#
# 功能: 以FinnGen R12 GWAS文件为暴露，遍历所有UKB Neale R2数据
#       执行双向MR分析（本地LD clumping，EUR参考面板）
#       对每个FinnGen表型×p值阈值输出独立CSV
#
# 用法:
#   nohup Rscript finngen_vs_ukb_mr_batch.R \
#     --finngen_dir /path/to/Finngen \
#     --ukb_dir     /path/to/ukb_neale \
#     --manifest    /path/to/neale_ukb_manifest.jsonl \
#     --pval        "1e-6,1e-8" \
#     --output_dir  results/finngen_ukb \
#     --workers     4 \
#     > logs/finngen_vs_ukb_$(date +%Y%m%d_%H%M%S).log 2>&1 &
#
# 默认跳过已存在的 {表型}{_1e-06,_1e-08}.csv，仅补缺；加 --no_skip_existing 全流程重跑该表型下各阈值。
# 可选: --qc_report 指定ukb_qc_report.csv，只处理pass的文件
#
# 输出: {output_dir}/{FinnGen表型}_1e-06.csv 等形式 (共 N_finngen × N_pval 个)
# ============================================================

.libPaths("/usr/local/lib/R/site-library")
suppressPackageStartupMessages({ library(optparse) })

option_list <- list(
    make_option(c("-f", "--finngen_dir"), type = "character",
                default = "/home/data/tanglei01/project/NEN-MR/MR-raw/data/raw/Finngen",
                help = "FinnGen文件目录(.gz) [默认: %default]", metavar = "DIR"),
    make_option(c("-u", "--ukb_dir"), type = "character",
                default = "/home/data/tanglei01/project/NEN-MR/MR-raw/UKB/data/raw/ukb_neale",
                help = "UKB文件目录(.tsv.bgz) [默认: %default]", metavar = "DIR"),
    make_option(c("-m", "--manifest"), type = "character",
                default = "/home/data/tanglei01/project/NEN-MR/MR-raw/UKB/data/raw/sources_manifests/neale_ukb_manifest.jsonl",
                help = "UKB manifest.jsonl路径 [默认: %default]", metavar = "FILE"),
    make_option(c("-q", "--qc_report"), type = "character", default = NULL,
                help = "ukb_qc_report.csv路径(可选,提供后只处理pass文件)", metavar = "FILE"),
    make_option(c("-p", "--pval"), type = "character", default = "1e-6,1e-8",
                help = "工具变量p阈值,逗号分隔 [默认: %default]", metavar = "STR"),
    make_option(c("-o", "--output_dir"), type = "character",
                default = "/home/data/tanglei01/project/NEN-MR/MR_analysis/results/finngen_ukb",
                help = "输出目录 [默认: %default]", metavar = "DIR"),
    make_option(c("-w", "--workers"), type = "integer", default = 4L,
                help = "UKB文件并行核数 [默认: %default]", metavar = "INT"),
    make_option(c("--clump_r2"), type = "double", default = 0.001,
                help = "LD clumping r2阈值 [默认: %default]", metavar = "NUM"),
    make_option(c("--clump_kb"), type = "integer", default = 10000L,
                help = "LD clumping窗口kb [默认: %default]", metavar = "NUM"),
    make_option(c("-d", "--direction"), type = "character", default = "both",
                help = "分析方向: both/forward/reverse [默认: %default]"),
    make_option("--no_skip_existing", action = "store_true", default = FALSE,
                help = "默认跳过已存在的输出CSV；指定此项则对该表型重算所有p阈值")
)

opt_parser <- OptionParser(
    option_list = option_list,
    usage = "用法: %prog [options]",
    description = "FinnGen R12 vs UKB Neale R2 批量双向MR分析"
)
opt <- parse_args(opt_parser)
skip_existing <- !isTRUE(opt$no_skip_existing)

for (d in c(opt$finngen_dir, opt$ukb_dir)) {
    if (!dir.exists(d)) stop("错误: 目录不存在: ", d, call. = FALSE)
}
if (!file.exists(opt$manifest)) {
    stop("错误: manifest不存在: ", opt$manifest, call. = FALSE)
}

# ============================================================
# 1. 加载包
# ============================================================
cat("============================================================\n")
cat("FinnGen R12 vs UKB Neale R2 批量双向MR分析\n")
cat("============================================================\n")
cat("开始时间:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n\n")

cat("[1/6] 加载R包...\n")
suppressPackageStartupMessages({
    library(TwoSampleMR)
    library(ieugwasr)
    library(vroom)
    library(dplyr)
    library(data.table)
    library(tidyr)
    library(MRPRESSO)
    library(parallel)
    library(jsonlite)
})
cat("  TwoSampleMR:", as.character(packageVersion("TwoSampleMR")), "\n")
cat("  R:", R.version.string, "\n")

# ============================================================
# 2. 配置路径
# ============================================================
cat("\n[2/6] 配置环境...\n")

project_dir   <- "/home/data/tanglei01/project/NEN-MR/MR_analysis"
plink_path    <- file.path(project_dir, "tools", "plink", "plink")
ref_data_dir  <- file.path(project_dir, "ref_data")
eur_bfile     <- file.path(ref_data_dir, "EUR")   # FinnGen + UKB 均为 EUR

for (f in c(plink_path, paste0(eur_bfile, ".bed"))) {
    if (!file.exists(f)) stop("错误: 文件不存在: ", f, call. = FALSE)
}

dir.create(opt$output_dir, recursive = TRUE, showWarnings = FALSE)

pval_thresholds <- as.numeric(strsplit(opt$pval, ",")[[1]])
cat("  p值阈值:", paste(pval_thresholds, collapse = ", "), "\n")
cat("  分析方向:", opt$direction, "\n")
cat("  并行核数:", opt$workers, "\n")
cat("  输出目录:", opt$output_dir, "\n")
cat("  跳过已存在结果:", skip_existing, "\n")

# ============================================================
# 3. 加载manifest + EUR.bim rsID查找表
# ============================================================
cat("\n[3/6] 加载manifest与rsID查找表...\n")

# UKB manifest: source_trait_id -> label, sample_size
cat("  加载UKB manifest...\n")
manifest_df <- jsonlite::stream_in(file(opt$manifest), verbose = FALSE)
ukb_manifest <- manifest_df %>%
    dplyr::select(source_trait_id, label, sample_size) %>%
    dplyr::distinct(source_trait_id, .keep_all = TRUE)
cat("  manifest条目:", nrow(ukb_manifest), "\n")

# FinnGen manifest: phenocode -> num_cases + num_controls
finngen_manifest_path <- file.path(project_dir, "data", "finngen_R12_manifest.csv")
fg_sample_lut <- NULL
if (file.exists(finngen_manifest_path)) {
    fg_manifest <- read.csv(finngen_manifest_path, stringsAsFactors = FALSE)
    fg_sample_lut <- setNames(fg_manifest$num_cases + fg_manifest$num_controls,
                              fg_manifest$phenocode)
    cat("  FinnGen manifest已加载,", length(fg_sample_lut), "个表型\n")
} else {
    cat("  警告: FinnGen manifest不存在 (", finngen_manifest_path, ")，FinnGen样本量将为NA\n")
}

# variants.tsv.bgz: UKB官方SNP注释，构建 "chr:pos:ref:alt" -> rsID 查找表
# 来源: ukb_neale/_annotations/variants.tsv.bgz
# 比EUR.bim覆盖率更高(~1000万 vs ~850万)，且与GWAS文件完全对应
variants_annot <- file.path(opt$ukb_dir, "_annotations", "variants.tsv.bgz")
if (!file.exists(variants_annot)) {
    cat("  警告: variants.tsv.bgz不存在，回退到EUR.bim\n")
    bim <- data.table::fread(paste0(eur_bfile, ".bim"),
                              header = FALSE, showProgress = FALSE,
                              col.names = c("CHR","rsID","cM","BP","A1","A2"))
    bim[, key1 := paste(CHR, BP, A1, A2, sep = ":")]
    bim[, key2 := paste(CHR, BP, A2, A1, sep = ":")]
    rsid_lut <- rbind(bim[, .(key = key1, rsID)], bim[, .(key = key2, rsID)])
    rm(bim)
} else {
    cat("  加载variants.tsv.bgz构建rsID查找表 (约需60秒)...\n")
    vars <- vroom::vroom(variants_annot, show_col_types = FALSE, progress = FALSE,
                         col_select = c("variant", "rsid"))
    vars_dt <- data.table::as.data.table(vars)
    # variant列格式已是 "chr:pos:ref:alt"，直接作为key
    rsid_lut <- vars_dt[!is.na(rsid) & rsid != "" & rsid != ".",
                        .(key = variant, rsID = rsid)]
    rm(vars, vars_dt)
}
data.table::setkey(rsid_lut, key)
gc(verbose = FALSE)
cat("  rsID查找表就绪 (", nrow(rsid_lut), "条目)\n")

# UKB文件列表（可选按QC报告过滤）
if (!is.null(opt$qc_report) && file.exists(opt$qc_report)) {
    qc_rep <- read.csv(opt$qc_report, stringsAsFactors = FALSE)
    pass_ids <- qc_rep$file[qc_rep$pass == TRUE]
    ukb_files <- file.path(opt$ukb_dir, pass_ids)
    ukb_files <- ukb_files[file.exists(ukb_files)]
    cat("  从QC报告加载pass文件:", length(ukb_files), "个\n")
} else {
    ukb_files <- list.files(opt$ukb_dir, pattern = "\\.tsv\\.bgz$", full.names = TRUE)
    cat("  扫描UKB目录，文件数:", length(ukb_files), "\n")
}

if (length(ukb_files) == 0) stop("错误: 无可用UKB文件", call. = FALSE)

# ============================================================
# 4. 核心函数定义
# ============================================================
cat("\n[4/6] 定义核心函数...\n")

#' 从FinnGen文件名提取表型名称
extract_finngen_phenotype <- function(filepath) {
    fn <- basename(filepath)
    fn <- sub("\\.gz$", "", fn)
    fn <- sub("^finngen_R[0-9]+_", "", fn)
    fn
}

#' 读取FinnGen GWAS数据并标准化列名
read_finngen_gwas <- function(filepath) {
    phenotype <- extract_finngen_phenotype(filepath)
    cat("  读取FinnGen:", basename(filepath), "\n")
    df <- vroom::vroom(filepath, show_col_types = FALSE, progress = FALSE)

    std <- df %>%
        dplyr::rename(
            SNP = rsids, CHR = `#chrom`, BP = pos,
            effect_allele = alt, other_allele = ref,
            P = pval, EAF = af_alt, BETA = beta, SE = sebeta
        ) %>%
        dplyr::select(SNP, CHR, BP, effect_allele, other_allele, P, EAF, BETA, SE) %>%
        dplyr::mutate(
            P    = as.numeric(P),
            BETA = as.numeric(BETA),
            SE   = as.numeric(SE),
            EAF  = as.numeric(EAF),
            phenotype = phenotype
        ) %>%
        dplyr::filter(!is.na(SNP) & SNP != "" & SNP != "." & !is.na(P) & !is.na(BETA) & !is.na(SE))

    cat("    有效SNP:", nrow(std), "\n")
    std
}

#' 读取UKB GWAS数据，解析variant并用EUR.bim注释rsID
#' @param filepath  .tsv.bgz文件路径
#' @param snp_list  若提供，则只读取匹配的SNP（按chr:BP子集）
read_ukb_gwas <- function(filepath, snp_set_key = NULL) {
    fname <- basename(filepath)
    source_trait_id <- sub("\\.gwas\\.imputed_v3\\.both_sexes\\.tsv\\.bgz$", "", fname)

    # 从manifest获取label和sample_size
    mrow <- ukb_manifest[ukb_manifest$source_trait_id == source_trait_id, ]
    label       <- if (nrow(mrow) > 0) mrow$label[1] else source_trait_id
    sample_size <- if (nrow(mrow) > 0 && !is.na(mrow$sample_size[1])) mrow$sample_size[1] else NA_integer_

    df <- tryCatch(
        vroom::vroom(filepath, show_col_types = FALSE, progress = FALSE,
                     col_select = c("variant", "minor_allele", "minor_AF",
                                    "low_confidence_variant", "n_complete_samples",
                                    "beta", "se", "pval")),
        error = function(e) { cat("    读取失败:", e$message, "\n"); NULL }
    )
    if (is.null(df) || nrow(df) == 0) return(NULL)

    # 过滤低置信度和NaN
    df <- df %>%
        dplyr::filter(
            low_confidence_variant == FALSE | low_confidence_variant == "false",
            !is.na(beta), !is.na(se), !is.na(pval), !is.na(minor_AF)
        )
    if (nrow(df) == 0) return(NULL)

    # 解析variant: "CHR:BP:REF:ALT"
    parts <- data.table::tstrsplit(df$variant, ":", fixed = TRUE)
    df$CHR <- as.integer(parts[[1]])
    df$BP  <- as.integer(parts[[2]])
    df$ref <- parts[[3]]
    df$alt <- parts[[4]]

    # 构建查找key并join rsID
    df_dt <- data.table::as.data.table(df)
    df_dt[, lookup_key := paste(CHR, BP, ref, alt, sep = ":")]

    # 用rsid_lut做join（rsid_lut已在父环境中）
    df_dt <- rsid_lut[df_dt, on = .(key = lookup_key)]
    df_dt <- df_dt[!is.na(rsID)]
    if (nrow(df_dt) == 0) return(NULL)

    # 如果提供snp_set_key（rsID集合），仅保留匹配行
    if (!is.null(snp_set_key)) {
        df_dt <- df_dt[rsID %in% snp_set_key]
        if (nrow(df_dt) == 0) return(NULL)
    }

    # 样本量：取文件内中位数（若manifest无值）
    if (is.na(sample_size)) {
        sample_size <- as.integer(median(as.numeric(df_dt$n_complete_samples), na.rm = TRUE))
    }

    # minor_allele 是 effect allele（UKB Neale R2 约定）
    # ref/alt方向中，minor_allele 对应 alt (effect_allele)，ref 为 other_allele
    std <- data.frame(
        SNP           = df_dt$rsID,
        CHR           = df_dt$CHR,
        BP            = df_dt$BP,
        effect_allele = df_dt$alt,
        other_allele  = df_dt$ref,
        P             = as.numeric(df_dt$pval),
        EAF           = as.numeric(df_dt$minor_AF),
        BETA          = as.numeric(df_dt$beta),
        SE            = as.numeric(df_dt$se),
        phenotype     = label,
        stringsAsFactors = FALSE
    )
    attr(std, "sample_size") <- sample_size
    std
}

#' 本地LD clumping（与 gwascatalog_vs_finngen_mr_analysis_local_ld.ipynb 的 clump_data_local 一致；固定 EUR）
clump_data_local <- function(dat, clump_r2, clump_kb, bfile = eur_bfile) {
    clump_input <- data.frame(
        rsid = dat$SNP,
        pval = dat$pval.exposure,
        stringsAsFactors = FALSE
    )
    clumped <- tryCatch({
        ieugwasr::ld_clump_local(
            dat = clump_input, clump_kb = clump_kb, clump_r2 = clump_r2,
            clump_p = 1, bfile = bfile, plink_bin = plink_path
        )
    }, error = function(e) {
        cat("    本地LD clumping失败:", e$message, "\n")
        NULL
    })
    if (!is.null(clumped) && nrow(clumped) > 0) {
        cat("    - ld_clump_local返回", nrow(clumped), "个SNP\n")
        dat[dat$SNP %in% clumped$rsid, ]
    } else {
        cat("    - ld_clump_local未返回有效SNP\n")
        NULL
    }
}

#' 格式化暴露数据 + LD clumping
format_exposure_finngen <- function(gwas_std, pval_threshold, clump_r2, clump_kb) {
    phenotype <- unique(gwas_std$phenotype)[1]
    sig <- gwas_std %>% dplyr::filter(P < pval_threshold)
    cat("    - P <", pval_threshold, "的SNP数量:", nrow(sig), "\n")
    if (nrow(sig) == 0) return(NULL)

    sig$Phenotype <- phenotype
    exp_dat <- suppressMessages(format_data(
        as.data.frame(sig), type = "exposure", phenotype_col = "Phenotype",
        snp_col = "SNP", beta_col = "BETA", se_col = "SE", eaf_col = "EAF",
        effect_allele_col = "effect_allele", other_allele_col = "other_allele",
        pval_col = "P", chr_col = "CHR", pos_col = "BP"
    ))
    exp_dat$exposure    <- phenotype
    exp_dat$id.exposure <- phenotype

    if (nrow(exp_dat) > 1) {
        cat("    - 进行LD clumping (本地PLINK, EUR)...\n")
        clumped <- clump_data_local(exp_dat, clump_r2, clump_kb)
        if (is.null(clumped) || nrow(clumped) == 0) return(NULL)
        exp_dat <- clumped
    }
    exp_dat
}

#' 格式化结局数据
format_outcome_from_std <- function(gwas_std, snp_list = NULL) {
    phenotype <- unique(gwas_std$phenotype)[1]
    if (!is.null(snp_list)) {
        gwas_std <- gwas_std %>% dplyr::filter(SNP %in% snp_list)
    }
    if (nrow(gwas_std) == 0) return(NULL)
    gwas_std$Phenotype <- phenotype
    out_dat <- suppressMessages(format_data(
        as.data.frame(gwas_std), type = "outcome", phenotype_col = "Phenotype",
        snp_col = "SNP", beta_col = "BETA", se_col = "SE", eaf_col = "EAF",
        effect_allele_col = "effect_allele", other_allele_col = "other_allele",
        pval_col = "P", chr_col = "CHR", pos_col = "BP"
    ))
    out_dat$outcome    <- phenotype
    out_dat$id.outcome <- phenotype
    out_dat
}

#' 敏感性分析（与 gwascatalog notebook 的 run_sensitivity_analysis 一致）
run_sensitivity_analysis <- function(harmonised_dat) {
    n_snps <- nrow(harmonised_dat)
    results <- list(
        heterogeneity_pval = NA,
        pleiotropy_pval = NA,
        mrpresso_pval = NA
    )
    if (n_snps >= 2) {
        tryCatch({
            het_results <- mr_heterogeneity(harmonised_dat)
            if (!is.null(het_results) && nrow(het_results) > 0) {
                ivw_het <- het_results[het_results$method == "Inverse variance weighted", ]
                if (nrow(ivw_het) > 0) results$heterogeneity_pval <- ivw_het$Q_pval[1]
            }
        }, error = function(e) {})
    }
    if (n_snps >= 3) {
        tryCatch({
            pleio_results <- mr_pleiotropy_test(harmonised_dat)
            if (!is.null(pleio_results) && nrow(pleio_results) > 0) {
                results$pleiotropy_pval <- pleio_results$pval[1]
            }
        }, error = function(e) {})
    }
    if (n_snps >= 4) {
        tryCatch({
            presso_dat <- data.frame(
                beta.exposure = harmonised_dat$beta.exposure,
                beta.outcome = harmonised_dat$beta.outcome,
                se.exposure = harmonised_dat$se.exposure,
                se.outcome = harmonised_dat$se.outcome
            )
            presso_results <- mr_presso(
                BetaOutcome = "beta.outcome", BetaExposure = "beta.exposure",
                SdOutcome = "se.outcome", SdExposure = "se.exposure",
                OUTLIERtest = TRUE, DISTORTIONtest = TRUE,
                data = presso_dat,
                NbDistribution = 1000, SignifThreshold = 0.05
            )
            if (!is.null(presso_results) && !is.null(presso_results$`MR-PRESSO results`)) {
                global_test <- presso_results$`MR-PRESSO results`$`Global Test`
                if (!is.null(global_test) && !is.null(global_test$Pvalue)) {
                    results$mrpresso_pval <- global_test$Pvalue
                }
            }
        }, error = function(e) {})
    }
    results
}

#' MR 多块纵向合并（与 gwascatalog 批量 do.call(rbind, ...) 一致，避免 dplyr::bind_rows 与 MR-PRESSO 字符串 p 冲突）
rbind_mr_blocks <- function(...) {
    lst <- list(...)
    lst <- lst[!vapply(lst, is.null, logical(1))]
    lst <- lst[vapply(lst, function(x) is.data.frame(x) && nrow(x) > 0, logical(1))]
    if (!length(lst)) return(NULL)
    do.call(rbind, lst)
}

#' 单对 MR 分析（与 gwascatalog 的 run_mr_analysis 一致）
run_mr_analysis <- function(exp_dat, out_dat, sample_exp, sample_out) {
    if (is.null(exp_dat) || is.null(out_dat)) return(NULL)
    if (nrow(exp_dat) == 0 || nrow(out_dat) == 0) return(NULL)

    harmonised_dat <- tryCatch({
        suppressMessages(harmonise_data(exp_dat, out_dat, action = 2))
    }, error = function(e) NULL)
    if (is.null(harmonised_dat) || nrow(harmonised_dat) == 0) return(NULL)
    harmonised_dat <- harmonised_dat[harmonised_dat$mr_keep == TRUE, ]
    if (nrow(harmonised_dat) == 0) return(NULL)

    n_snps <- nrow(harmonised_dat)

    if (n_snps == 1L) {
        mr_res <- tryCatch(
            suppressMessages(mr(harmonised_dat, method_list = c("mr_wald_ratio"))),
            error = function(e) NULL
        )
    } else if (n_snps == 2L) {
        mr_res <- tryCatch(
            suppressMessages(mr(harmonised_dat, method_list = c("mr_ivw"))),
            error = function(e) NULL
        )
    } else {
        mr_res <- tryCatch(
            suppressMessages(mr(harmonised_dat, method_list = c(
                "mr_ivw", "mr_egger_regression", "mr_weighted_median",
                "mr_simple_mode", "mr_weighted_mode"
            ))),
            error = function(e) NULL
        )
    }
    if (is.null(mr_res) || nrow(mr_res) == 0) return(NULL)

    sens <- run_sensitivity_analysis(harmonised_dat)
    mr_res$or       <- exp(mr_res$b)
    mr_res$or_lci95 <- exp(mr_res$b - 1.96 * mr_res$se)
    mr_res$or_uci95 <- exp(mr_res$b + 1.96 * mr_res$se)
    mr_res %>%
        dplyr::mutate(
            sample_exposure = sample_exp, sample_outcome = sample_out,
            heterogeneity_pval = sens$heterogeneity_pval,
            pleiotropy_pval    = sens$pleiotropy_pval,
            mrpresso_pval      = sens$mrpresso_pval
        ) %>%
        dplyr::select(exposure, outcome, sample_exposure, sample_outcome,
                      method, nsnp, beta = b, se, pval,
                      or, or_lci95, or_uci95,
                      heterogeneity_pval, pleiotropy_pval, mrpresso_pval)
}

#' 处理单个UKB文件（一次读取，同时处理所有p阈值的forward+reverse）
#'
#' @param ukb_file        UKB文件路径
#' @param fg_exp_list     list，每个元素为 list(exp_cached, exp_snp_rsids, pval_thr, pval_suffix)
#' @param fg_std_full     FinnGen全量标准化数据（用于reverse方向的outcome）
#' @param sample_fg       FinnGen样本量
#' @param fg_phenotype    FinnGen表型名
#' @param clump_r2/clump_kb  LD clumping参数
#'
#' @return named list，key为pval_suffix，value为该阈值下的结果data.frame
process_ukb_file_multi <- function(ukb_file, fg_exp_list,
                                    fg_std_full, sample_fg, fg_phenotype,
                                    clump_r2, clump_kb) {
    tryCatch({
        # ── 读一次UKB全量 ─────────────────────────────────────────
        ukb_full <- read_ukb_gwas(ukb_file, snp_set_key = NULL)
        if (is.null(ukb_full) || nrow(ukb_full) == 0) return(NULL)

        ukb_label  <- unique(ukb_full$phenotype)[1]
        sample_ukb <- attr(ukb_full, "sample_size")

        # ── 预格式化UKB暴露（全量format_data，只做一次）────────────
        ukb_full$Phenotype <- ukb_label
        exp_ukb_full <- suppressMessages(format_data(
            as.data.frame(ukb_full), type = "exposure", phenotype_col = "Phenotype",
            snp_col = "SNP", beta_col = "BETA", se_col = "SE", eaf_col = "EAF",
            effect_allele_col = "effect_allele", other_allele_col = "other_allele",
            pval_col = "P", chr_col = "CHR", pos_col = "BP"
        ))
        exp_ukb_full$exposure    <- ukb_label
        exp_ukb_full$id.exposure <- ukb_label

        output_by_pval <- list()

        for (fg_exp in fg_exp_list) {
            exp_cached     <- fg_exp$exp_cached
            exp_snp_rsids  <- fg_exp$exp_snp_rsids
            pval_thr       <- fg_exp$pval_thr
            pval_suffix    <- fg_exp$pval_suffix

            fwd_result <- NULL
            rev_result <- NULL

            # --- 方向1 (forward): FinnGen -> UKB ---
            # 直接从内存中按rsID筛选，不再读文件
            if (!is.null(exp_cached) && length(exp_snp_rsids) > 0) {
                ukb_outcome_rows <- ukb_full[ukb_full$SNP %in% exp_snp_rsids, ]
                if (nrow(ukb_outcome_rows) > 0) {
                    out_ukb <- format_outcome_from_std(ukb_outcome_rows)
                    if (!is.null(out_ukb) && nrow(out_ukb) > 0) {
                        fwd_result <- run_mr_analysis(exp_cached, out_ukb, sample_fg, sample_ukb)
                        if (!is.null(fwd_result))
                            fwd_result$direction <- paste0(fg_phenotype, " -> ", ukb_label)
                    }
                }
            }

            # --- 方向2 (reverse): UKB -> FinnGen ---
            # 从预格式化的exp_ukb_full按p阈值筛选，不再重新format_data
            sig_ukb <- exp_ukb_full[exp_ukb_full$pval.exposure < pval_thr, ]
            if (nrow(sig_ukb) > 0) {
                clumped_ukb <- clump_data_local(sig_ukb, clump_r2, clump_kb)
                if (!is.null(clumped_ukb) && nrow(clumped_ukb) > 0) {
                    out_fg <- format_outcome_from_std(fg_std_full, snp_list = clumped_ukb$SNP)
                    if (!is.null(out_fg) && nrow(out_fg) > 0) {
                        rev_result <- run_mr_analysis(clumped_ukb, out_fg, sample_ukb, sample_fg)
                        if (!is.null(rev_result))
                            rev_result$direction <- paste0(ukb_label, " -> ", fg_phenotype)
                    }
                }
            }

            combined <- rbind_mr_blocks(fwd_result, rev_result)
            if (!is.null(combined) && nrow(combined) > 0) output_by_pval[[pval_suffix]] <- combined
        }

        if (length(output_by_pval) == 0) NULL else output_by_pval
    }, error = function(e) {
        cat("    ERROR:", basename(ukb_file), "-", e$message, "\n")
        NULL
    })
}

cat("  核心函数定义完成\n")

# 列输出顺序（统一）
COL_ORDER <- c("exposure","outcome","sample_exposure","sample_outcome",
               "direction","method","nsnp","beta","se","pval","fdr",
               "or","or_lci95","or_uci95",
               "heterogeneity_pval","pleiotropy_pval","mrpresso_pval")

save_results <- function(results_list, fg_phenotype) {
    for (pval_suffix in names(results_list)) {
        out_csv <- file.path(opt$output_dir, paste0(fg_phenotype, pval_suffix, ".csv"))
        lst <- results_list[[pval_suffix]]
        lst <- lst[!vapply(lst, is.null, logical(1))]
        lst <- lst[vapply(lst, function(x) is.data.frame(x) && nrow(x) > 0, logical(1))]
        if (!length(lst)) next
        combined <- do.call(rbind, lst)
        if (is.null(combined) || nrow(combined) == 0) next
        rownames(combined) <- NULL
        combined$fdr <- p.adjust(combined$pval, method = "BH")
        cols <- COL_ORDER[COL_ORDER %in% names(combined)]
        write.csv(combined[, cols], out_csv, row.names = FALSE)
        ivw_sig <- sum(combined$method %in% c("Inverse variance weighted","Wald ratio") &
                       !is.na(combined$pval) & combined$pval < 0.05)
        cat("  写出:", basename(out_csv), "|", nrow(combined), "行 | IVW p<0.05:", ivw_sig, "\n")
    }
}

# ============================================================
# 5. 主循环: 每个FinnGen表型，一次性遍历所有UKB文件处理全部p阈值
# ============================================================
cat("\n[5/6] 开始主循环...\n")
cat("  优化: 每个UKB文件只读一次，同时处理所有p阈值\n\n")

finngen_files <- list.files(opt$finngen_dir, pattern = "\\.gz$", full.names = TRUE)
cat("  FinnGen文件数:", length(finngen_files), "\n")
cat("  UKB文件数:", length(ukb_files), "\n")
cat("  p阈值:", paste(pval_thresholds, collapse=", "), "\n\n")
if (length(finngen_files) == 0) stop("错误: FinnGen目录无.gz文件", call. = FALSE)

total_start <- Sys.time()

pval_suffixes <- sapply(pval_thresholds, function(p) {
    if (abs(log10(p) - 6) < 0.1) "_1e-06" else
    if (abs(log10(p) - 8) < 0.1) "_1e-08" else
    paste0("_", gsub(" ", "", format(p, scientific = TRUE)))
})

for (fg_file in finngen_files) {
    fg_phenotype <- extract_finngen_phenotype(fg_file)
    cat(paste(rep("=", 60), collapse = ""), "\n")
    cat("FinnGen表型:", fg_phenotype, "\n")
    cat(paste(rep("=", 60), collapse = ""), "\n")

    expected_csvs <- file.path(opt$output_dir, paste0(fg_phenotype, pval_suffixes, ".csv"))
    if (skip_existing) {
        todo_idx <- !file.exists(expected_csvs)
        if (!any(todo_idx)) {
            cat("  跳过（当前 p 阈值对应的输出 CSV 均已存在）\n")
            next
        }
        n_done <- sum(!todo_idx)
        if (n_done > 0L) {
            cat("  续跑: ", n_done, "/", length(expected_csvs), " 个 CSV 已存在，仅计算缺失阈值\n", sep = "")
        }
        thresholds_run <- pval_thresholds[todo_idx]
        suffix_run     <- pval_suffixes[todo_idx]
    } else {
        thresholds_run <- pval_thresholds
        suffix_run     <- pval_suffixes
    }

    fg_std <- tryCatch(read_finngen_gwas(fg_file), error = function(e) {
        cat("读取失败:", e$message, "\n"); NULL
    })
    if (is.null(fg_std)) next

    sample_fg <- if (!is.null(fg_sample_lut) && fg_phenotype %in% names(fg_sample_lut))
                     as.integer(fg_sample_lut[[fg_phenotype]]) else NA_integer_
    cat("  FinnGen样本量:", ifelse(is.na(sample_fg), "NA (manifest未找到)", sample_fg), "\n")

    # 为待计算的 p 阈值预计算 FinnGen 暴露（各 clump 一次）
    fg_exp_list <- list()
    for (ti in seq_along(thresholds_run)) {
        pval_thr    <- thresholds_run[ti]
        pval_suffix <- suffix_run[ti]
        cat("\n  预计算FinnGen exposure (p <", pval_thr, ")...\n")
        exp_cached <- tryCatch(
            format_exposure_finngen(fg_std, pval_thr, opt$clump_r2, opt$clump_kb),
            error = function(e) { cat("  clumping失败:", e$message, "\n"); NULL }
        )
        exp_snp_rsids <- if (!is.null(exp_cached)) exp_cached$SNP else character(0)
        cat("  工具变量:", length(exp_snp_rsids), "个\n")
        fg_exp_list[[pval_suffix]] <- list(
            exp_cached    = exp_cached,
            exp_snp_rsids = exp_snp_rsids,
            pval_thr      = pval_thr,
            pval_suffix   = pval_suffix
        )
    }

    # 预格式化FinnGen outcome（reverse方向用，只做一次）
    fg_std_as_outcome <- if (opt$direction %in% c("both","reverse")) {
        format_outcome_from_std(fg_std)
    } else NULL

    # 检查是否有任何有效的exposure（在待跑阈值内）
    has_any_iv <- any(vapply(fg_exp_list, function(x) length(x$exp_snp_rsids) > 0L, logical(1)))
    if (!has_any_iv && opt$direction == "forward") {
        cat("  跳过: 待跑阈值下均无工具变量\n"); rm(fg_std); gc(verbose=FALSE); next
    }

    # ── 并行遍历UKB文件（一次读取处理本表型本轮的全部待跑 p 阈值）──────────────────
    cat("\n  并行处理", length(ukb_files), "个UKB文件 (", opt$workers, "核)...\n")
    loop_start  <- Sys.time()
    chunk_size  <- 200L
    n_chunks    <- ceiling(length(ukb_files) / chunk_size)

    # 按 pval_suffix 分桶收集结果（仅本轮待写出的阈值）
    bucket <- setNames(vector("list", length(suffix_run)), suffix_run)

    total_success <- 0L; total_skip <- 0L

    for (ci in seq_len(n_chunks)) {
        idx_s <- (ci - 1L) * chunk_size + 1L
        idx_e <- min(ci * chunk_size, length(ukb_files))
        chunk <- ukb_files[idx_s:idx_e]

        chunk_res <- parallel::mclapply(
            chunk,
            FUN = function(uf) {
                process_ukb_file_multi(
                    ukb_file     = uf,
                    fg_exp_list  = fg_exp_list,
                    fg_std_full  = fg_std,
                    sample_fg    = sample_fg,
                    fg_phenotype = fg_phenotype,
                    clump_r2     = opt$clump_r2,
                    clump_kb     = opt$clump_kb
                )
            },
            mc.cores = opt$workers,
            mc.preschedule = FALSE
        )

        # 分拣到对应bucket
        for (res_by_pval in chunk_res) {
            if (is.null(res_by_pval)) { total_skip <- total_skip + 1L; next }
            total_success <- total_success + 1L
            for (ps in names(res_by_pval)) {
                if (!is.null(res_by_pval[[ps]])) {
                    bucket[[ps]] <- c(bucket[[ps]], list(res_by_pval[[ps]]))
                }
            }
        }

        elapsed_m <- round(as.numeric(difftime(Sys.time(), loop_start, units="mins")), 1)
        rate      <- idx_e / max(elapsed_m, 0.01)
        remain_m  <- round((length(ukb_files) - idx_e) / max(rate, 0.01), 1)
        cat(sprintf("  [chunk %d/%d] %d/%d UKB | 有结果:%d 跳过:%d | 用时:%.1fmin 预计剩余:%.1fmin\n",
                    ci, n_chunks, idx_e, length(ukb_files),
                    total_success, total_skip, elapsed_m, remain_m))
    }

    # 写出所有pval阈值的结果
    cat("\n  写出结果...\n")
    save_results(bucket, fg_phenotype)

    rm(fg_std, fg_std_as_outcome, bucket); gc(verbose = FALSE)
}  # end finngen loop

# ============================================================
# 6. 汇总
# ============================================================
cat("\n[6/6] 分析完成\n")
cat(paste(rep("=", 60), collapse = ""), "\n")
total_elapsed <- round(as.numeric(difftime(Sys.time(), total_start, units = "mins")), 1)
cat("总用时:", total_elapsed, "分钟\n")
cat("结束时间:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")

# 列出生成的CSV文件
csvs <- list.files(opt$output_dir, pattern = "\\.csv$", full.names = FALSE)
cat("生成的结果文件(", length(csvs), "个):\n")
for (f in csvs) cat("  -", f, "\n")
cat(paste(rep("=", 60), collapse = ""), "\n")
