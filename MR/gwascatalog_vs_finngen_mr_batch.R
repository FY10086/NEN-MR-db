#!/usr/bin/env Rscript
# ============================================================
# GWAScatalog目标GWAS vs FinnGen全量遍历 - 两样本孟德尔随机化分析
# 
# 功能: 以一个GWAScatalog CSV作为目标GWAS，遍历所有FinnGen R12 GWAS数据
#       执行双向MR分析（本地LD clumping，人种自适应）
#
# 用法:
#   Rscript gwascatalog_vs_finngen_mr_batch.R \
#     --target /path/to/GCST004746_Lung_cancer.csv \
#     --pval 5e-8 \
#     --output results/lung_cancer_vs_finngen.csv
#
# 必需参数:
#   --target     目标GWAS CSV文件路径 (GWAScatalog标准格式)
#
# 可选参数:
#   --finngen_dir  FinnGen数据目录 (默认: /home/data/tanglei01/project/NEN-MRproject/data/raw/finngen)
#   --pval         P值阈值 (默认: 5e-8)
#   --clump_r2     LD clumping r2阈值 (默认: 0.001)
#   --clump_kb     LD clumping窗口大小kb (默认: 10000)
#   --output       输出结果文件路径 (默认: 自动生成)
#   --direction    分析方向: both/forward/reverse (默认: both)
# ============================================================

# ============================================================
# 0. 解析命令行参数
# ============================================================
.libPaths("/usr/local/lib/R/site-library")

suppressPackageStartupMessages({
    library(optparse)
})

option_list <- list(
    make_option(c("-t", "--target"), type = "character", default = NULL,
                help = "目标GWAS CSV文件路径 [必需]", metavar = "FILE"),
    make_option(c("-f", "--finngen_dir"), type = "character",
                default = "/home/data/tanglei01/project/NEN-MRproject/data/raw/finngen",
                help = "FinnGen数据目录 [默认: %default]", metavar = "DIR"),
    make_option(c("-p", "--pval"), type = "double", default = 5e-8,
                help = "工具变量筛选P值阈值 [默认: %default]", metavar = "NUM"),
    make_option(c("--clump_r2"), type = "double", default = 0.001,
                help = "LD clumping r2阈值 [默认: %default]", metavar = "NUM"),
    make_option(c("--clump_kb"), type = "integer", default = 10000,
                help = "LD clumping窗口大小(kb) [默认: %default]", metavar = "NUM"),
    make_option(c("-o", "--output"), type = "character", default = NULL,
                help = "输出结果文件路径 [默认: 自动生成]", metavar = "FILE"),
    make_option(c("-d", "--direction"), type = "character", default = "both",
                help = "分析方向: both/forward/reverse [默认: %default]")
)

opt_parser <- OptionParser(
    option_list = option_list,
    usage = "用法: %prog --target <GWAS_CSV> [options]",
    description = paste(
        "GWAScatalog目标GWAS vs FinnGen全量遍历MR分析",
        "以一个GWAScatalog CSV为目标，遍历所有FinnGen R12 GWAS数据进行双向MR",
        sep = "\n"
    )
)

opt <- parse_args(opt_parser)

# 验证必需参数
if (is.null(opt$target)) {
    print_help(opt_parser)
    stop("错误: 必须指定 --target 参数", call. = FALSE)
}

if (!file.exists(opt$target)) {
    stop("错误: 目标文件不存在: ", opt$target, call. = FALSE)
}

if (!dir.exists(opt$finngen_dir)) {
    stop("错误: FinnGen数据目录不存在: ", opt$finngen_dir, call. = FALSE)
}

# ============================================================
# 1. 加载R包
# ============================================================
cat("============================================================\n")
cat("GWAScatalog vs FinnGen 批量MR分析\n")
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
})

cat("  TwoSampleMR version:", as.character(packageVersion("TwoSampleMR")), "\n")
cat("  R version:", R.version.string, "\n")

# ============================================================
# 2. 配置路径
# ============================================================
cat("\n[2/6] 配置环境...\n")

project_dir <- "/home/data/tanglei01/project/NEN-MR_analysis"
plink_path <- file.path(project_dir, "tools", "plink", "plink")
ref_data_dir <- file.path(project_dir, "ref_data")
ref_data_prefix_default <- file.path(ref_data_dir, "EUR")

# 确保结果目录存在
dir.create(file.path(project_dir, "results"), recursive = TRUE, showWarnings = FALSE)

# 验证PLINK和参考数据
if (!file.exists(plink_path)) {
    stop("错误: PLINK不存在: ", plink_path, call. = FALSE)
}
if (!file.exists(paste0(ref_data_prefix_default, ".bed"))) {
    stop("错误: EUR参考面板不存在: ", ref_data_prefix_default, call. = FALSE)
}

# 加载FinnGen manifest用于获取样本量
manifest_file <- file.path(project_dir, "data", "finngen_R12_manifest.csv")
manifest_data <- NULL
if (file.exists(manifest_file)) {
    manifest_data <- read.csv(manifest_file, stringsAsFactors = FALSE)
    cat("  FinnGen manifest已加载,", nrow(manifest_data), "个表型\n")
}

cat("  目标文件:", opt$target, "\n")
cat("  FinnGen数据目录:", opt$finngen_dir, "\n")
cat("  P值阈值:", opt$pval, "\n")
cat("  LD clumping r2:", opt$clump_r2, "\n")
cat("  LD clumping kb:", opt$clump_kb, "\n")
cat("  分析方向:", opt$direction, "\n")

# ============================================================
# 3. 定义核心函数
# ============================================================
cat("\n[3/6] 定义核心函数...\n")

#' 从文件名检测人种，返回LD参考面板路径前缀
detect_population <- function(filepath) {
    filename <- toupper(basename(filepath))
    
    if (grepl("AFRICAN_AMERICAN|AFRICAN.AMERICAN", filename)) {
        pop <- "AFR"
    } else if (grepl("AFRICAN", filename)) {
        pop <- "AFR"
    } else if (grepl("SOUTH_ASIAN|SOUTH.ASIAN", filename)) {
        pop <- "SAS"
    } else if (grepl("EAST_ASIAN|EAST.ASIAN", filename)) {
        pop <- "EAS"
    } else if (grepl("ASIAN", filename)) {
        pop <- "EAS"
    } else if (grepl("AMERICAN", filename)) {
        pop <- "AMR"
    } else if (grepl("EUROPEAN", filename)) {
        pop <- "EUR"
    } else {
        pop <- "EUR"
    }
    
    bfile <- file.path(ref_data_dir, pop)
    
    if (!file.exists(paste0(bfile, ".bed"))) {
        cat("  警告:", pop, "参考面板不存在，回退到EUR\n")
        bfile <- file.path(ref_data_dir, "EUR")
        pop <- "EUR"
    }
    
    return(bfile)
}

#' 从文件名提取表型名称
extract_phenotype_name <- function(filepath) {
    filename <- basename(filepath)
    phenotype <- gsub("\\.csv$|\\.gz$", "", filename)
    phenotype <- gsub("^GCST[0-9]+_", "", phenotype)
    phenotype <- gsub("^finngen_R[0-9]+_", "", phenotype)
    return(phenotype)
}

#' 读取GWAScatalog CSV格式
read_gwascatalog_csv <- function(filepath, phenotype_name = NULL) {
    if (is.null(phenotype_name)) {
        phenotype_name <- extract_phenotype_name(filepath)
    }
    
    cat("  读取GWAScatalog:", basename(filepath), "\n")
    gwas_data <- as.data.frame(data.table::fread(filepath, showProgress = FALSE))
    
    required_cols <- c("SNP", "CHR", "BP", "effect_allele", "other_allele", "P", "EAF", "BETA", "SE")
    missing_cols <- setdiff(required_cols, names(gwas_data))
    if (length(missing_cols) > 0) {
        stop("缺少必要列: ", paste(missing_cols, collapse = ", "))
    }
    
    gwas_std <- gwas_data %>%
        dplyr::select(any_of(c("SNP", "CHR", "BP", "effect_allele", "other_allele",
                               "P", "EAF", "BETA", "SE", "N"))) %>%
        dplyr::mutate(P = as.numeric(P), phenotype = phenotype_name) %>%
        dplyr::filter(!is.na(SNP) & SNP != "" & !is.na(P))
    
    cat("    读取到", nrow(gwas_std), "个SNP\n")
    return(gwas_std)
}

#' 读取FinnGen GWAS数据
read_finngen_gwas <- function(filepath, phenotype_name = NULL) {
    if (is.null(phenotype_name)) {
        phenotype_name <- extract_phenotype_name(filepath)
    }
    
    cat("  读取FinnGen:", basename(filepath), "\n")
    gwas_data <- vroom::vroom(filepath, show_col_types = FALSE)
    
    gwas_std <- gwas_data %>%
        dplyr::rename(
            SNP = rsids, CHR = `#chrom`, BP = pos,
            effect_allele = alt, other_allele = ref,
            P = pval, EAF = af_alt, BETA = beta, SE = sebeta
        ) %>%
        dplyr::select(SNP, CHR, BP, effect_allele, other_allele, P, EAF, BETA, SE) %>%
        dplyr::mutate(P = as.numeric(P), phenotype = phenotype_name) %>%
        dplyr::filter(!is.na(SNP) & SNP != "" & !is.na(P))
    
    cat("    读取到", nrow(gwas_std), "个SNP\n")
    return(gwas_std)
}

#' 获取样本量
get_sample_size_from_data <- function(gwas_data) {
    if ("N" %in% names(gwas_data)) {
        return(as.integer(median(gwas_data$N, na.rm = TRUE)))
    }
    return(NA)
}

#' 从FinnGen manifest获取样本量
get_finngen_sample_size <- function(phenotype_name) {
    if (is.null(manifest_data)) return(NA)
    match_row <- manifest_data[manifest_data$phenocode == phenotype_name, ]
    if (nrow(match_row) == 0) return(NA)
    return(match_row$num_cases[1] + match_row$num_controls[1])
}

#' 本地LD clumping
clump_data_local <- function(dat, bfile = ref_data_prefix_default,
                              clump_r2 = 0.001, clump_kb = 10000) {
    clump_input <- data.frame(
        rsid = dat$SNP, pval = dat$pval.exposure,
        stringsAsFactors = FALSE
    )
    
    clumped <- tryCatch({
        ieugwasr::ld_clump_local(
            dat = clump_input, clump_kb = clump_kb, clump_r2 = clump_r2,
            clump_p = 1, bfile = bfile, plink_bin = plink_path
        )
    }, error = function(e) {
        cat("    LD clumping失败:", e$message, "\n")
        return(NULL)
    })
    
    if (!is.null(clumped) && nrow(clumped) > 0) {
        cat("    LD clumping后:", nrow(clumped), "个SNP\n")
        return(dat[dat$SNP %in% clumped$rsid, ])
    } else {
        cat("    LD clumping无有效SNP\n")
        return(NULL)
    }
}

#' 格式化暴露数据
format_exposure <- function(gwas_data, pval_threshold = 5e-8, clump = TRUE,
                             bfile = ref_data_prefix_default,
                             clump_r2 = 0.001, clump_kb = 10000) {
    phenotype_name <- unique(gwas_data$phenotype)[1]
    
    sig_snps <- gwas_data %>% dplyr::filter(P < pval_threshold)
    cat("    P <", pval_threshold, "的SNP:", nrow(sig_snps), "\n")
    
    if (nrow(sig_snps) == 0) {
        cat("    无显著工具变量\n")
        return(NULL)
    }
    
    sig_snps$Phenotype <- phenotype_name
    sig_snps <- as.data.frame(sig_snps)
    
    exposure_dat <- suppressMessages(format_data(
        sig_snps, type = "exposure", phenotype_col = "Phenotype",
        snp_col = "SNP", beta_col = "BETA", se_col = "SE", eaf_col = "EAF",
        effect_allele_col = "effect_allele", other_allele_col = "other_allele",
        pval_col = "P", chr_col = "CHR", pos_col = "BP"
    ))
    
    exposure_dat$exposure <- phenotype_name
    exposure_dat$id.exposure <- phenotype_name
    
    if (clump && nrow(exposure_dat) > 1) {
        cat("    LD clumping (参考面板:", basename(bfile), ")...\n")
        clumped_dat <- clump_data_local(exposure_dat, bfile = bfile,
                                         clump_r2 = clump_r2, clump_kb = clump_kb)
        if (!is.null(clumped_dat) && nrow(clumped_dat) > 0) {
            exposure_dat <- clumped_dat
        } else {
            return(NULL)
        }
    }
    
    return(exposure_dat)
}

#' 格式化结局数据
format_outcome <- function(gwas_data, snp_list = NULL) {
    phenotype_name <- unique(gwas_data$phenotype)[1]
    
    if (!is.null(snp_list)) {
        gwas_data <- gwas_data %>% dplyr::filter(SNP %in% snp_list)
        cat("    匹配SNP:", nrow(gwas_data), "\n")
    }
    if (nrow(gwas_data) == 0) return(NULL)
    
    gwas_data$Phenotype <- phenotype_name
    gwas_data <- as.data.frame(gwas_data)
    
    outcome_dat <- suppressMessages(format_data(
        gwas_data, type = "outcome", phenotype_col = "Phenotype",
        snp_col = "SNP", beta_col = "BETA", se_col = "SE", eaf_col = "EAF",
        effect_allele_col = "effect_allele", other_allele_col = "other_allele",
        pval_col = "P", chr_col = "CHR", pos_col = "BP"
    ))
    
    outcome_dat$outcome <- phenotype_name
    outcome_dat$id.outcome <- phenotype_name
    return(outcome_dat)
}

#' 预格式化全量outcome
preformat_outcome_full <- function(gwas_data) {
    phenotype_name <- unique(gwas_data$phenotype)[1]
    cat("  预格式化全量outcome:", phenotype_name, "\n")
    
    gwas_data$Phenotype <- phenotype_name
    gwas_data <- as.data.frame(gwas_data)
    
    outcome_full <- suppressMessages(format_data(
        gwas_data, type = "outcome", phenotype_col = "Phenotype",
        snp_col = "SNP", beta_col = "BETA", se_col = "SE", eaf_col = "EAF",
        effect_allele_col = "effect_allele", other_allele_col = "other_allele",
        pval_col = "P", chr_col = "CHR", pos_col = "BP"
    ))
    
    outcome_full$outcome <- phenotype_name
    outcome_full$id.outcome <- phenotype_name
    cat("    预格式化完成:", nrow(outcome_full), "个SNP\n")
    return(outcome_full)
}

#' 敏感性分析
run_sensitivity_analysis <- function(harmonised_dat) {
    n_snps <- nrow(harmonised_dat)
    results <- list(heterogeneity_pval = NA, pleiotropy_pval = NA, mrpresso_pval = NA)
    # 异质性检验 (Cochran's Q): 至少2个SNP
    if (n_snps >= 2) {
        tryCatch({
            het <- mr_heterogeneity(harmonised_dat)
            if (!is.null(het) && nrow(het) > 0) {
                ivw_het <- het[het$method == "Inverse variance weighted", ]
                if (nrow(ivw_het) > 0) results$heterogeneity_pval <- ivw_het$Q_pval[1]
            }
        }, error = function(e) {})
    }
    
    # 多效性检验 (MR-Egger intercept): 至少3个SNP
    if (n_snps >= 3) {
        tryCatch({
            pleio <- mr_pleiotropy_test(harmonised_dat)
            if (!is.null(pleio) && nrow(pleio) > 0) results$pleiotropy_pval <- pleio$pval[1]
        }, error = function(e) {})
    }
    
    # MR-PRESSO全局检验: 通常至少4个SNP
    if (n_snps >= 4) {
        tryCatch({
            presso_dat <- data.frame(
                beta.exposure = harmonised_dat$beta.exposure,
                beta.outcome = harmonised_dat$beta.outcome,
                se.exposure = harmonised_dat$se.exposure,
                se.outcome = harmonised_dat$se.outcome
            )
            presso <- mr_presso(
                BetaOutcome = "beta.outcome", BetaExposure = "beta.exposure",
                SdOutcome = "se.outcome", SdExposure = "se.exposure",
                OUTLIERtest = TRUE, DISTORTIONtest = TRUE,
                data = presso_dat, NbDistribution = 1000, SignifThreshold = 0.05
            )
            if (!is.null(presso) && !is.null(presso$`MR-PRESSO results`)) {
                global_test <- presso$`MR-PRESSO results`$`Global Test`
                if (!is.null(global_test) && !is.null(global_test$Pvalue)) {
                    results$mrpresso_pval <- global_test$Pvalue
                }
            }
        }, error = function(e) {})
    }
    
    return(results)
}

#' MR分析（根据SNP数量自动选择方法）
run_mr_analysis <- function(exposure_dat, outcome_dat,
                             sample_exposure = NA, sample_outcome = NA) {
    if (is.null(exposure_dat) || is.null(outcome_dat)) return(NULL)
    if (nrow(exposure_dat) == 0 || nrow(outcome_dat) == 0) return(NULL)
    
    harmonised_dat <- tryCatch({
        suppressMessages(harmonise_data(exposure_dat, outcome_dat, action = 2))
    }, error = function(e) { return(NULL) })
    
    if (is.null(harmonised_dat) || nrow(harmonised_dat) == 0) return(NULL)
    harmonised_dat <- harmonised_dat[harmonised_dat$mr_keep == TRUE, ]
    if (nrow(harmonised_dat) == 0) return(NULL)
    
    n_snps <- nrow(harmonised_dat)
    cat("    协调后SNP:", n_snps, "\n")
    
    if (n_snps == 1) {
        mr_results <- tryCatch({
            suppressMessages(mr(harmonised_dat, method_list = c("mr_wald_ratio")))
        }, error = function(e) { return(NULL) })
    } else if (n_snps == 2) {
        mr_results <- tryCatch({
            suppressMessages(mr(harmonised_dat, method_list = c("mr_ivw")))
        }, error = function(e) { return(NULL) })
    } else {
        mr_results <- tryCatch({
            suppressMessages(mr(harmonised_dat, method_list = c(
                "mr_ivw", "mr_egger_regression", "mr_weighted_median",
                "mr_simple_mode", "mr_weighted_mode"
            )))
        }, error = function(e) { return(NULL) })
    }
    
    if (is.null(mr_results) || nrow(mr_results) == 0) return(NULL)
    
    sensitivity <- run_sensitivity_analysis(harmonised_dat)
    
    mr_results$or <- exp(mr_results$b)
    mr_results$or_lci95 <- exp(mr_results$b - 1.96 * mr_results$se)
    mr_results$or_uci95 <- exp(mr_results$b + 1.96 * mr_results$se)
    
    results <- mr_results %>%
        dplyr::mutate(
            sample_exposure = sample_exposure,
            sample_outcome = sample_outcome,
            heterogeneity_pval = sensitivity$heterogeneity_pval,
            pleiotropy_pval = sensitivity$pleiotropy_pval,
            mrpresso_pval = sensitivity$mrpresso_pval
        ) %>%
        dplyr::select(
            exposure, outcome, sample_exposure, sample_outcome,
            method, nsnp, beta = b, se, pval,
            or, or_lci95, or_uci95,
            heterogeneity_pval, pleiotropy_pval, mrpresso_pval
        )
    
    return(results)
}

#' FDR校正
add_fdr_correction <- function(results) {
    if (is.null(results) || nrow(results) == 0) return(results)
    results$fdr <- p.adjust(results$pval, method = "BH")
    return(results)
}

cat("  核心函数定义完成\n")

# ============================================================
# 4. 预计算目标GWAS数据
# ============================================================
cat("\n[4/6] 预计算目标GWAS数据...\n")

target_phenotype <- extract_phenotype_name(opt$target)
cat("  目标表型:", target_phenotype, "\n")

# 读取目标GWAS
gwas_target <- read_gwascatalog_csv(opt$target)
sample_target <- get_sample_size_from_data(gwas_target)
cat("  目标样本量:", sample_target, "\n")

# 检测人种
bfile_target <- detect_population(opt$target)
cat("  目标LD参考面板:", basename(bfile_target), "\n")

# 预计算exposure
cat("\n  预计算目标exposure (含LD clumping)...\n")
exposure_target_cached <- format_exposure(
    gwas_target,
    pval_threshold = opt$pval,
    bfile = bfile_target,
    clump_r2 = opt$clump_r2,
    clump_kb = opt$clump_kb
)

if (!is.null(exposure_target_cached)) {
    cat("  目标exposure:", nrow(exposure_target_cached), "个工具变量\n")
} else {
    cat("  目标exposure: 无有效工具变量 (forward方向将跳过)\n")
}

# 预计算outcome（仅在需要reverse方向时）
outcome_target_full <- NULL
if (opt$direction %in% c("both", "reverse")) {
    cat("\n  预格式化目标outcome (全量)...\n")
    outcome_target_full <- preformat_outcome_full(gwas_target)
}

cat("\n  预计算完成!\n")

# ============================================================
# 5. 遍历FinnGen数据
# ============================================================
cat("\n[5/6] 开始遍历FinnGen数据...\n")

finngen_files <- list.files(opt$finngen_dir, pattern = "\\.gz$", full.names = TRUE)
cat("  FinnGen文件总数:", length(finngen_files), "\n\n")

if (length(finngen_files) == 0) {
    stop("错误: FinnGen数据目录中没有.gz文件", call. = FALSE)
}

all_results <- list()
success_count <- 0
fail_count <- 0
skip_count <- 0

start_time <- Sys.time()

for (i in seq_along(finngen_files)) {
    finngen_file <- finngen_files[i]
    finngen_phenotype <- extract_phenotype_name(finngen_file)
    
    cat(paste(rep("-", 60), collapse = ""), "\n")
    cat("[", i, "/", length(finngen_files), "]", target_phenotype, "<->", finngen_phenotype, "\n")
    
    # 读取FinnGen数据
    gwas_finngen <- tryCatch({
        read_finngen_gwas(finngen_file)
    }, error = function(e) {
        cat("  读取失败:", e$message, "\n")
        return(NULL)
    })
    
    if (is.null(gwas_finngen)) {
        fail_count <- fail_count + 1
        next
    }
    
    # FinnGen样本量 (从manifest或NA)
    sample_finngen <- get_finngen_sample_size(finngen_phenotype)
    
    # === 方向1 (forward): Target -> FinnGen ===
    if (opt$direction %in% c("both", "forward")) {
        cat("\n  方向1:", target_phenotype, "->", finngen_phenotype, "\n")
        if (!is.null(exposure_target_cached) && nrow(exposure_target_cached) > 0) {
            outcome_finngen <- format_outcome(gwas_finngen, snp_list = exposure_target_cached$SNP)
            results_fwd <- run_mr_analysis(
                exposure_target_cached, outcome_finngen,
                sample_exposure = sample_target,
                sample_outcome = sample_finngen
            )
            if (!is.null(results_fwd)) {
                results_fwd$direction <- paste0(target_phenotype, " -> ", finngen_phenotype)
                all_results[[paste0("fwd_", i)]] <- results_fwd
                success_count <- success_count + 1
                cat("    [OK]\n")
            }
        } else {
            cat("    跳过 (目标无工具变量)\n")
            skip_count <- skip_count + 1
        }
    }
    
    # === 方向2 (reverse): FinnGen -> Target ===
    if (opt$direction %in% c("both", "reverse")) {
        cat("\n  方向2:", finngen_phenotype, "->", target_phenotype, "\n")
        
        # FinnGen是芬兰人（欧洲），固定用EUR参考面板
        exposure_finngen <- format_exposure(
            gwas_finngen,
            pval_threshold = opt$pval,
            bfile = ref_data_prefix_default,  # EUR
            clump_r2 = opt$clump_r2,
            clump_kb = opt$clump_kb
        )
        
        if (!is.null(exposure_finngen) && nrow(exposure_finngen) > 0) {
            # 从预格式化的outcome中按SNP过滤
            outcome_target_filtered <- outcome_target_full[
                outcome_target_full$SNP %in% exposure_finngen$SNP, ]
            cat("    从预格式化outcome匹配:", nrow(outcome_target_filtered), "个SNP\n")
            
            if (nrow(outcome_target_filtered) > 0) {
                results_rev <- run_mr_analysis(
                    exposure_finngen, outcome_target_filtered,
                    sample_exposure = sample_finngen,
                    sample_outcome = sample_target
                )
                if (!is.null(results_rev)) {
                    results_rev$direction <- paste0(finngen_phenotype, " -> ", target_phenotype)
                    all_results[[paste0("rev_", i)]] <- results_rev
                    success_count <- success_count + 1
                    cat("    [OK]\n")
                }
            }
        } else {
            cat("    跳过 (", finngen_phenotype, "无工具变量)\n")
            skip_count <- skip_count + 1
        }
    }
    
    # 清理内存
    rm(gwas_finngen)
    gc(verbose = FALSE)
    
    # 每100个文件打印进度
    if (i %% 100 == 0) {
        elapsed <- difftime(Sys.time(), start_time, units = "mins")
        rate <- i / as.numeric(elapsed)
        remaining <- (length(finngen_files) - i) / rate
        cat("\n=== 进度:", i, "/", length(finngen_files),
            "| 成功:", success_count,
            "| 失败:", fail_count,
            "| 已用时:", round(elapsed, 1), "min",
            "| 预计剩余:", round(remaining, 1), "min ===\n\n")
    }
}

# ============================================================
# 6. 合并结果并保存
# ============================================================
cat("\n[6/6] 合并结果...\n")

end_time <- Sys.time()
total_time <- difftime(end_time, start_time, units = "mins")

if (length(all_results) > 0) {
    combined_results <- do.call(rbind, all_results)
    rownames(combined_results) <- NULL
    combined_results <- add_fdr_correction(combined_results)
    
    # 排列列顺序
    col_order <- c("exposure", "outcome", "sample_exposure", "sample_outcome",
                   "direction", "method", "nsnp", "beta", "se", "pval", "fdr",
                   "or", "or_lci95", "or_uci95",
                   "heterogeneity_pval", "pleiotropy_pval", "mrpresso_pval")
    col_order <- col_order[col_order %in% names(combined_results)]
    combined_results <- combined_results[, col_order]
    
    # 确定输出文件路径
    if (is.null(opt$output)) {
        output_file <- file.path(project_dir, "results",
                                 paste0("mr_", target_phenotype, "_vs_finngen.csv"))
    } else {
        output_file <- opt$output
        dir.create(dirname(output_file), recursive = TRUE, showWarnings = FALSE)
    }
    
    write.csv(combined_results, output_file, row.names = FALSE)
    
    cat("\n============================================================\n")
    cat("分析完成!\n")
    cat("============================================================\n")
    cat("目标表型:", target_phenotype, "\n")
    cat("FinnGen文件数:", length(finngen_files), "\n")
    cat("成功分析:", success_count, "\n")
    cat("失败:", fail_count, "\n")
    cat("跳过:", skip_count, "\n")
    cat("总结果行数:", nrow(combined_results), "\n")
    cat("总用时:", round(as.numeric(total_time), 1), "分钟\n")
    cat("结果已保存到:", output_file, "\n")
    
    # 显示显著结果摘要
    main_results <- combined_results[
        combined_results$method %in% c("Inverse variance weighted", "Wald ratio"), ]
    sig_results <- main_results[main_results$pval < 0.05, ]
    
    cat("\nIVW/Wald ratio显著结果 (p < 0.05):", nrow(sig_results), "个\n")
    if (nrow(sig_results) > 0 && nrow(sig_results) <= 50) {
        print(sig_results[, c("exposure", "outcome", "direction", "nsnp",
                              "beta", "pval", "fdr", "or")])
    } else if (nrow(sig_results) > 50) {
        cat("(结果过多，仅显示前20个)\n")
        print(head(sig_results[order(sig_results$pval), 
                               c("exposure", "outcome", "direction", "nsnp",
                                 "beta", "pval", "fdr", "or")], 20))
    }
    
} else {
    cat("\n警告: 没有成功的MR分析结果!\n")
    cat("可能原因:\n")
    cat("  1. 目标GWAS无足够显著的工具变量\n")
    cat("  2. FinnGen数据中缺少匹配的SNP\n")
    cat("  3. 数据协调后无有效SNP\n")
}

cat("\n结束时间:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")
