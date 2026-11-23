#!/usr/bin/env Rscript
# ============================================================
# Batch two-sample MR: FinnGen R12 versus UKB Neale R2
#
# Use each FinnGen R12 GWAS file as the exposure and test it against UKB Neale R2.
#       Bidirectional MR uses local LD clumping and the EUR reference panel.
#       Each FinnGen phenotype and P threshold is written to its own CSV.
#
# Usage:
#   nohup Rscript finngen_vs_ukb_mr_batch.R \
#     --finngen_dir /path/to/Finngen \
#     --ukb_dir     /path/to/ukb_neale \
#     --manifest    /path/to/neale_ukb_manifest.jsonl \
#     --pval        "1e-6,1e-8" \
#     --output_dir  results/finngen_ukb \
#     --workers     4 \
#     > logs/finngen_vs_ukb_$(date +%Y%m%d_%H%M%S).log 2>&1 &
#
# Existing {phenotype}_1e-06.csv and _1e-08.csv files are skipped unless --no_skip_existing is set.
# Optional --qc_report points to ukb_qc_report.csv and keeps only files that passed QC.
#
# Output: {output_dir}/{FinnGen phenotype}_1e-06.csv and one file per phenotype and threshold.
# ============================================================

.libPaths("/usr/local/lib/R/site-library")
suppressPackageStartupMessages({ library(optparse) })

option_list <- list(
    make_option(c("-f", "--finngen_dir"), type = "character",
                default = Sys.getenv("NENIA_FINNGEN_DIR", unset = ""),
                help = "FinnGen directory of .gz files [default: NENIA_FINNGEN_DIR]", metavar = "DIR"),
    make_option(c("-u", "--ukb_dir"), type = "character",
                default = Sys.getenv("NENIA_UKB_DIR", unset = ""),
                help = "UKB directory of .tsv.bgz files [default: NENIA_UKB_DIR]", metavar = "DIR"),
    make_option(c("-m", "--manifest"), type = "character",
                default = Sys.getenv("NENIA_UKB_MANIFEST", unset = ""),
                help = "UKB manifest.jsonl path [default: NENIA_UKB_MANIFEST]", metavar = "FILE"),
    make_option(c("-q", "--qc_report"), type = "character", default = NULL,
                help = "Optional ukb_qc_report.csv; only rows that passed QC are used", metavar = "FILE"),
    make_option(c("-p", "--pval"), type = "character", default = "1e-6,1e-8",
                help = "Comma-separated instrument P thresholds [default: %default]", metavar = "STR"),
    make_option(c("-o", "--output_dir"), type = "character",
                default = Sys.getenv("NENIA_OUTPUT_DIR", unset = ""),
                help = "Output directory [default: NENIA_OUTPUT_DIR]", metavar = "DIR"),
    make_option(c("-w", "--workers"), type = "integer", default = 4L,
                help = "Cores used for UKB files [default: %default]", metavar = "INT"),
    make_option(c("--clump_r2"), type = "double", default = 0.001,
                help = "LD clumping r2 [default: %default]", metavar = "NUM"),
    make_option(c("--clump_kb"), type = "integer", default = 10000L,
                help = "LD clumping window in kb [default: %default]", metavar = "NUM"),
    make_option(c("-d", "--direction"), type = "character", default = "both",
                help = "Direction: both, forward, or reverse [default: %default]"),
    make_option("--no_skip_existing", action = "store_true", default = FALSE,
                help = "Recompute every P threshold even when the output CSV already exists")
)

opt_parser <- OptionParser(
    option_list = option_list,
    usage = "usage: %prog [options]",
    description = "Batch bidirectional MR for FinnGen R12 versus UKB Neale R2"
)
opt <- parse_args(opt_parser)
skip_existing <- !isTRUE(opt$no_skip_existing)

for (d in c(opt$finngen_dir, opt$ukb_dir)) {
    if (!nzchar(d) || !dir.exists(d)) stop("Directory is missing. Set NENIA_FINNGEN_DIR and NENIA_UKB_DIR, or pass --finngen_dir and --ukb_dir.", call. = FALSE)
}
if (!nzchar(opt$manifest) || !file.exists(opt$manifest)) {
    stop("UKB manifest not found. Set NENIA_UKB_MANIFEST or pass --manifest.", call. = FALSE)
}

# ============================================================
# 1. Load packages
# ============================================================
cat("============================================================\n")
cat("FinnGen R12 versus UKB Neale R2 batch MR\n")
cat("============================================================\n")
cat("Started:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n\n")

cat("[1/6] Loading R packages...\n")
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
# 2. Configure paths
# ============================================================
cat("\n[2/6] Configuring the environment...\n")

project_dir   <- Sys.getenv("NENIA_PROJECT_DIR", unset = "")
if (!nzchar(project_dir)) stop("Set NENIA_PROJECT_DIR to the MR analysis directory.", call. = FALSE)
plink_path    <- file.path(project_dir, "tools", "plink", "plink")
ref_data_dir  <- file.path(project_dir, "ref_data")
eur_bfile     <- file.path(ref_data_dir, "EUR")   # FinnGen and UKB both use EUR

for (f in c(plink_path, paste0(eur_bfile, ".bed"))) {
    if (!file.exists(f)) stop("Required file not found: ", f, call. = FALSE)
}

if (!nzchar(opt$output_dir)) stop("Set NENIA_OUTPUT_DIR or pass --output_dir.", call. = FALSE)
dir.create(opt$output_dir, recursive = TRUE, showWarnings = FALSE)

pval_thresholds <- as.numeric(strsplit(opt$pval, ",")[[1]])
cat("  P thresholds:", paste(pval_thresholds, collapse = ", "), "\n")
cat("  Direction:", opt$direction, "\n")
cat("  Workers:", opt$workers, "\n")
cat("  Output directory:", opt$output_dir, "\n")
cat("  Skip existing results:", skip_existing, "\n")

# ============================================================
# 3. Load the manifest and the rsID lookup
# ============================================================
cat("\n[3/6] Loading the manifest and the rsID lookup...\n")

# UKB manifest: source_trait_id -> label, sample_size
cat("  Loading the UKB manifest...\n")
manifest_df <- jsonlite::stream_in(file(opt$manifest), verbose = FALSE)
ukb_manifest <- manifest_df %>%
    dplyr::select(source_trait_id, label, sample_size) %>%
    dplyr::distinct(source_trait_id, .keep_all = TRUE)
cat("  Manifest rows:", nrow(ukb_manifest), "\n")

# FinnGen manifest: phenocode -> num_cases + num_controls
finngen_manifest_path <- file.path(project_dir, "data", "finngen_R12_manifest.csv")
fg_sample_lut <- NULL
if (file.exists(finngen_manifest_path)) {
    fg_manifest <- read.csv(finngen_manifest_path, stringsAsFactors = FALSE)
    fg_sample_lut <- setNames(fg_manifest$num_cases + fg_manifest$num_controls,
                              fg_manifest$phenocode)
    cat("  FinnGen manifest loaded,", length(fg_sample_lut), "phenotypes\n")
} else {
    cat("  Warning: FinnGen manifest not found (", finngen_manifest_path, "); FinnGen sample size will be NA\n")
}

# variants.tsv.bgz is the UKB SNP annotation. It builds a chr:pos:ref:alt to rsID lookup.
# Source: ukb_neale/_annotations/variants.tsv.bgz
# It covers more variants than EUR.bim and matches the GWAS files.
variants_annot <- file.path(opt$ukb_dir, "_annotations", "variants.tsv.bgz")
if (!file.exists(variants_annot)) {
    cat("  Warning: variants.tsv.bgz is missing; falling back to EUR.bim\n")
    bim <- data.table::fread(paste0(eur_bfile, ".bim"),
                              header = FALSE, showProgress = FALSE,
                              col.names = c("CHR","rsID","cM","BP","A1","A2"))
    bim[, key1 := paste(CHR, BP, A1, A2, sep = ":")]
    bim[, key2 := paste(CHR, BP, A2, A1, sep = ":")]
    rsid_lut <- rbind(bim[, .(key = key1, rsID)], bim[, .(key = key2, rsID)])
    rm(bim)
} else {
    cat("  Building the rsID lookup from variants.tsv.bgz; this can take about a minute...\n")
    vars <- vroom::vroom(variants_annot, show_col_types = FALSE, progress = FALSE,
                         col_select = c("variant", "rsid"))
    vars_dt <- data.table::as.data.table(vars)
    # The variant column is already chr:pos:ref:alt and is used as the key
    rsid_lut <- vars_dt[!is.na(rsid) & rsid != "" & rsid != ".",
                        .(key = variant, rsID = rsid)]
    rm(vars, vars_dt)
}
data.table::setkey(rsid_lut, key)
gc(verbose = FALSE)
cat("  rsID lookup ready (", nrow(rsid_lut), "rows)\n")

# UKB file list, optionally filtered by the QC report
if (!is.null(opt$qc_report) && file.exists(opt$qc_report)) {
    qc_rep <- read.csv(opt$qc_report, stringsAsFactors = FALSE)
    pass_ids <- qc_rep$file[qc_rep$pass == TRUE]
    ukb_files <- file.path(opt$ukb_dir, pass_ids)
    ukb_files <- ukb_files[file.exists(ukb_files)]
    cat("  Files that passed QC:", length(ukb_files), "\n")
} else {
    ukb_files <- list.files(opt$ukb_dir, pattern = "\\.tsv\\.bgz$", full.names = TRUE)
    cat("  UKB files found:", length(ukb_files), "\n")
}

if (length(ukb_files) == 0) stop("No UKB files are available", call. = FALSE)

# ============================================================
# 4. Define core functions
# ============================================================
cat("\n[4/6] Defining core functions...\n")

#' Phenotype name from a FinnGen file name
extract_finngen_phenotype <- function(filepath) {
    fn <- basename(filepath)
    fn <- sub("\\.gz$", "", fn)
    fn <- sub("^finngen_R[0-9]+_", "", fn)
    fn
}

#' Read a FinnGen GWAS file and standardize column names
read_finngen_gwas <- function(filepath) {
    phenotype <- extract_finngen_phenotype(filepath)
    cat("  Reading FinnGen:", basename(filepath), "\n")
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

    cat("    SNPs kept:", nrow(std), "\n")
    std
}

#' Read a UKB GWAS file, parse variant, and attach rsIDs
#' @param filepath  path to a .tsv.bgz file
#' @param snp_list  optional SNPs to keep, matched by chromosome and position
read_ukb_gwas <- function(filepath, snp_set_key = NULL) {
    fname <- basename(filepath)
    source_trait_id <- sub("\\.gwas\\.imputed_v3\\.both_sexes\\.tsv\\.bgz$", "", fname)

    # Label and sample size from the manifest
    mrow <- ukb_manifest[ukb_manifest$source_trait_id == source_trait_id, ]
    label       <- if (nrow(mrow) > 0) mrow$label[1] else source_trait_id
    sample_size <- if (nrow(mrow) > 0 && !is.na(mrow$sample_size[1])) mrow$sample_size[1] else NA_integer_

    df <- tryCatch(
        vroom::vroom(filepath, show_col_types = FALSE, progress = FALSE,
                     col_select = c("variant", "minor_allele", "minor_AF",
                                    "low_confidence_variant", "n_complete_samples",
                                    "beta", "se", "pval")),
        error = function(e) { cat("    Read failed:", e$message, "\n"); NULL }
    )
    if (is.null(df) || nrow(df) == 0) return(NULL)

    # Drop low-confidence and NaN rows
    df <- df %>%
        dplyr::filter(
            low_confidence_variant == FALSE | low_confidence_variant == "false",
            !is.na(beta), !is.na(se), !is.na(pval), !is.na(minor_AF)
        )
    if (nrow(df) == 0) return(NULL)

    # Parse variant as CHR:BP:REF:ALT
    parts <- data.table::tstrsplit(df$variant, ":", fixed = TRUE)
    df$CHR <- as.integer(parts[[1]])
    df$BP  <- as.integer(parts[[2]])
    df$ref <- parts[[3]]
    df$alt <- parts[[4]]

    # Build the lookup key and join rsIDs
    df_dt <- data.table::as.data.table(df)
    df_dt[, lookup_key := paste(CHR, BP, ref, alt, sep = ":")]

    # Join rsid_lut from the parent environment
    df_dt <- rsid_lut[df_dt, on = .(key = lookup_key)]
    df_dt <- df_dt[!is.na(rsID)]
    if (nrow(df_dt) == 0) return(NULL)

    # If snp_set_key is supplied, keep only those rsIDs
    if (!is.null(snp_set_key)) {
        df_dt <- df_dt[rsID %in% snp_set_key]
        if (nrow(df_dt) == 0) return(NULL)
    }

    # Sample size: median in the file when the manifest has no value
    if (is.na(sample_size)) {
        sample_size <- as.integer(median(as.numeric(df_dt$n_complete_samples), na.rm = TRUE))
    }

    # minor_allele is the effect allele in UKB Neale R2.
    # It corresponds to alt, and ref is the other allele.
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

#' Local LD clumping on the EUR panel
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
        cat("    Local LD clumping failed:", e$message, "\n")
        NULL
    })
    if (!is.null(clumped) && nrow(clumped) > 0) {
        cat("    - ld_clump_local returned", nrow(clumped), "SNPs\n")
        dat[dat$SNP %in% clumped$rsid, ]
    } else {
        cat("    - ld_clump_local returned no SNPs\n")
        NULL
    }
}

#' Format exposure data and run LD clumping
format_exposure_finngen <- function(gwas_std, pval_threshold, clump_r2, clump_kb) {
    phenotype <- unique(gwas_std$phenotype)[1]
    sig <- gwas_std %>% dplyr::filter(P < pval_threshold)
    cat("    - SNPs with P <", pval_threshold, ":", nrow(sig), "\n")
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
        cat("    - Running local PLINK LD clumping on EUR...\n")
        clumped <- clump_data_local(exp_dat, clump_r2, clump_kb)
        if (is.null(clumped) || nrow(clumped) == 0) return(NULL)
        exp_dat <- clumped
    }
    exp_dat
}

#' Format outcome data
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

#' Sensitivity analysis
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

#' Row-bind MR blocks with do.call(rbind, ...) so MR-PRESSO character p-values do not conflict with bind_rows
rbind_mr_blocks <- function(...) {
    lst <- list(...)
    lst <- lst[!vapply(lst, is.null, logical(1))]
    lst <- lst[vapply(lst, function(x) is.data.frame(x) && nrow(x) > 0, logical(1))]
    if (!length(lst)) return(NULL)
    do.call(rbind, lst)
}

#' MR for one exposure-outcome pair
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

#' Process one UKB file once for every P threshold and both directions
#'
#' @param ukb_file        UKB file path
#' @param fg_exp_list     list of exp_cached, exp_snp_rsids, pval_thr, and pval_suffix
#' @param fg_std_full     full standardized FinnGen table, used as the reverse outcome
#' @param sample_fg       FinnGen sample size
#' @param fg_phenotype    FinnGen phenotype name
#' @param clump_r2, clump_kb  LD clumping parameters
#'
#' @return named list keyed by pval_suffix, each value a result data.frame
process_ukb_file_multi <- function(ukb_file, fg_exp_list,
                                    fg_std_full, sample_fg, fg_phenotype,
                                    clump_r2, clump_kb) {
    tryCatch({
        # Read the UKB file once
        ukb_full <- read_ukb_gwas(ukb_file, snp_set_key = NULL)
        if (is.null(ukb_full) || nrow(ukb_full) == 0) return(NULL)

        ukb_label  <- unique(ukb_full$phenotype)[1]
        sample_ukb <- attr(ukb_full, "sample_size")

        # Preformat the UKB exposure once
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

            # Direction 1, forward: FinnGen -> UKB
            # Filter the in-memory table by rsID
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

            # Direction 2, reverse: UKB -> FinnGen
            # Filter the preformatted UKB exposure by P threshold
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

cat("  Core functions defined\n")

# Shared output column order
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
        cat("  Wrote:", basename(out_csv), "|", nrow(combined), "rows | IVW p<0.05:", ivw_sig, "\n")
    }
}

# ============================================================
# 5. Main loop: each FinnGen phenotype against every UKB file and P threshold
# ============================================================
cat("\n[5/6] Starting the main loop...\n")
cat("  Each UKB file is read once and used for every P threshold\n\n")

finngen_files <- list.files(opt$finngen_dir, pattern = "\\.gz$", full.names = TRUE)
cat("  FinnGen files:", length(finngen_files), "\n")
cat("  UKB files:", length(ukb_files), "\n")
cat("  P thresholds:", paste(pval_thresholds, collapse=", "), "\n\n")
if (length(finngen_files) == 0) stop("No .gz files in the FinnGen directory", call. = FALSE)

total_start <- Sys.time()

pval_suffixes <- sapply(pval_thresholds, function(p) {
    if (abs(log10(p) - 6) < 0.1) "_1e-06" else
    if (abs(log10(p) - 8) < 0.1) "_1e-08" else
    paste0("_", gsub(" ", "", format(p, scientific = TRUE)))
})

for (fg_file in finngen_files) {
    fg_phenotype <- extract_finngen_phenotype(fg_file)
    cat(paste(rep("=", 60), collapse = ""), "\n")
    cat("FinnGen phenotype:", fg_phenotype, "\n")
    cat(paste(rep("=", 60), collapse = ""), "\n")

    expected_csvs <- file.path(opt$output_dir, paste0(fg_phenotype, pval_suffixes, ".csv"))
    if (skip_existing) {
        todo_idx <- !file.exists(expected_csvs)
        if (!any(todo_idx)) {
            cat("  Skipped: output CSVs already exist for the requested P thresholds\n")
            next
        }
        n_done <- sum(!todo_idx)
        if (n_done > 0L) {
            cat("  Resume: ", n_done, "/", length(expected_csvs), " CSVs exist; only missing thresholds will be computed\n", sep = "")
        }
        thresholds_run <- pval_thresholds[todo_idx]
        suffix_run     <- pval_suffixes[todo_idx]
    } else {
        thresholds_run <- pval_thresholds
        suffix_run     <- pval_suffixes
    }

    fg_std <- tryCatch(read_finngen_gwas(fg_file), error = function(e) {
        cat("Read failed:", e$message, "\n"); NULL
    })
    if (is.null(fg_std)) next

    sample_fg <- if (!is.null(fg_sample_lut) && fg_phenotype %in% names(fg_sample_lut))
                     as.integer(fg_sample_lut[[fg_phenotype]]) else NA_integer_
    cat("  FinnGen sample size:", ifelse(is.na(sample_fg), "NA (not in the manifest)", sample_fg), "\n")

    # Precompute the FinnGen exposure once per P threshold
    fg_exp_list <- list()
    for (ti in seq_along(thresholds_run)) {
        pval_thr    <- thresholds_run[ti]
        pval_suffix <- suffix_run[ti]
        cat("\n  Precomputing the FinnGen exposure (p <", pval_thr, ")...\n")
        exp_cached <- tryCatch(
            format_exposure_finngen(fg_std, pval_thr, opt$clump_r2, opt$clump_kb),
            error = function(e) { cat("  Clumping failed:", e$message, "\n"); NULL }
        )
        exp_snp_rsids <- if (!is.null(exp_cached)) exp_cached$SNP else character(0)
        cat("  Instruments:", length(exp_snp_rsids), "\n")
        fg_exp_list[[pval_suffix]] <- list(
            exp_cached    = exp_cached,
            exp_snp_rsids = exp_snp_rsids,
            pval_thr      = pval_thr,
            pval_suffix   = pval_suffix
        )
    }

    # Preformat the FinnGen outcome once for the reverse direction
    fg_std_as_outcome <- if (opt$direction %in% c("both","reverse")) {
        format_outcome_from_std(fg_std)
    } else NULL

    # Skip when none of the requested thresholds has instruments
    has_any_iv <- any(vapply(fg_exp_list, function(x) length(x$exp_snp_rsids) > 0L, logical(1)))
    if (!has_any_iv && opt$direction == "forward") {
        cat("  Skipped: no instruments at the requested thresholds\n"); rm(fg_std); gc(verbose=FALSE); next
    }

    # Process UKB files in parallel for the thresholds still needed
    cat("\n  Processing", length(ukb_files), "UKB files on", opt$workers, "cores...\n")
    loop_start  <- Sys.time()
    chunk_size  <- 200L
    n_chunks    <- ceiling(length(ukb_files) / chunk_size)

    # Collect results by P-threshold suffix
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

        # Assign rows to the matching bucket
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
        cat(sprintf("  [chunk %d/%d] %d/%d UKB | with results:%d skipped:%d | elapsed:%.1fmin remaining:%.1fmin\n",
                    ci, n_chunks, idx_e, length(ukb_files),
                    total_success, total_skip, elapsed_m, remain_m))
    }

    # Write one CSV per P threshold
    cat("\n  Writing results...\n")
    save_results(bucket, fg_phenotype)

    rm(fg_std, fg_std_as_outcome, bucket); gc(verbose = FALSE)
}  # end finngen loop

# ============================================================
# 6. Summary
# ============================================================
cat("\n[6/6] Analysis finished\n")
cat(paste(rep("=", 60), collapse = ""), "\n")
total_elapsed <- round(as.numeric(difftime(Sys.time(), total_start, units = "mins")), 1)
cat("Elapsed:", total_elapsed, "minutes\n")
cat("Finished:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")

# List the CSV files written
csvs <- list.files(opt$output_dir, pattern = "\\.csv$", full.names = FALSE)
cat("Result files (", length(csvs), "):\n")
for (f in csvs) cat("  -", f, "\n")
cat(paste(rep("=", 60), collapse = ""), "\n")
