#!/usr/bin/env Rscript
# ============================================================
# Two-sample MR: one GWAS Catalog target versus every FinnGen R12 study
# 
# Run bidirectional MR for one GWAS Catalog CSV against all FinnGen R12 studies.
#       Local LD clumping, with the LD panel chosen from the target label.
#
# Usage:
#   Rscript gwascatalog_vs_finngen_mr_batch.R \
#     --target /path/to/GCST004746_Lung_cancer.csv \
#     --pval 5e-8 \
#     --output results/lung_cancer_vs_finngen.csv
#
# Required:
#   --target     GWAS Catalog CSV path
#
# Optional:
#   --finngen_dir  FinnGen directory (default: NENIA_FINNGEN_DIR)
#   --pval         P-value threshold (default: 5e-8)
#   --clump_r2     LD clumping r2 (default: 0.001)
#   --clump_kb     LD clumping window in kb (default: 10000)
#   --output       Output CSV (default: generated from the target name)
#   --direction    both, forward, or reverse (default: both)
# ============================================================

# ============================================================
# 0. Parse arguments
# ============================================================
.libPaths("/usr/local/lib/R/site-library")

suppressPackageStartupMessages({
    library(optparse)
})

option_list <- list(
    make_option(c("-t", "--target"), type = "character", default = NULL,
                help = "GWAS Catalog CSV path [required]", metavar = "FILE"),
    make_option(c("-f", "--finngen_dir"), type = "character",
                default = Sys.getenv("NENIA_FINNGEN_DIR", unset = ""),
                help = "FinnGen directory [default: NENIA_FINNGEN_DIR]", metavar = "DIR"),
    make_option(c("-p", "--pval"), type = "double", default = 5e-8,
                help = "Instrument P-value threshold [default: %default]", metavar = "NUM"),
    make_option(c("--clump_r2"), type = "double", default = 0.001,
                help = "LD clumping r2 [default: %default]", metavar = "NUM"),
    make_option(c("--clump_kb"), type = "integer", default = 10000,
                help = "LD clumping window in kb [default: %default]", metavar = "NUM"),
    make_option(c("-o", "--output"), type = "character", default = NULL,
                help = "Output CSV path [default: generated]", metavar = "FILE"),
    make_option(c("-d", "--direction"), type = "character", default = "both",
                help = "Direction: both, forward, or reverse [default: %default]")
)

opt_parser <- OptionParser(
    option_list = option_list,
    usage = "usage: %prog --target <GWAS_CSV> [options]",
    description = paste(
        "Bidirectional MR of one GWAS Catalog target against FinnGen R12",
        "One GWAS Catalog CSV is tested against every FinnGen R12 summary file",
        sep = "\n"
    )
)

opt <- parse_args(opt_parser)

# Validate required arguments
if (is.null(opt$target)) {
    print_help(opt_parser)
    stop("Missing required --target", call. = FALSE)
}

if (!file.exists(opt$target)) {
    stop("Target file not found: ", opt$target, call. = FALSE)
}

if (!nzchar(opt$finngen_dir) || !dir.exists(opt$finngen_dir)) {
    stop("Set --finngen_dir or NENIA_FINNGEN_DIR to an existing FinnGen directory.", call. = FALSE)
}

# ============================================================
# 1. Load packages
# ============================================================
cat("============================================================\n")
cat("GWAS Catalog versus FinnGen batch MR\n")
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
})

cat("  TwoSampleMR version:", as.character(packageVersion("TwoSampleMR")), "\n")
cat("  R version:", R.version.string, "\n")

# ============================================================
# 2. Configure paths
# ============================================================
cat("\n[2/6] Configuring the environment...\n")

project_dir <- Sys.getenv("NENIA_PROJECT_DIR", unset = "")
if (!nzchar(project_dir)) stop("Set NENIA_PROJECT_DIR to the MR analysis directory.", call. = FALSE)
plink_path <- file.path(project_dir, "tools", "plink", "plink")
ref_data_dir <- file.path(project_dir, "ref_data")
ref_data_prefix_default <- file.path(ref_data_dir, "EUR")

# Create the results directory
dir.create(file.path(project_dir, "results"), recursive = TRUE, showWarnings = FALSE)

# Check PLINK and the reference panel
if (!file.exists(plink_path)) {
    stop("PLINK not found: ", plink_path, call. = FALSE)
}
if (!file.exists(paste0(ref_data_prefix_default, ".bed"))) {
    stop("EUR reference panel not found: ", ref_data_prefix_default, call. = FALSE)
}

# Load the FinnGen manifest for sample sizes
manifest_file <- file.path(project_dir, "data", "finngen_R12_manifest.csv")
manifest_data <- NULL
if (file.exists(manifest_file)) {
    manifest_data <- read.csv(manifest_file, stringsAsFactors = FALSE)
    cat("  FinnGen manifest loaded,", nrow(manifest_data), "phenotypes\n")
}

cat("  Target file:", opt$target, "\n")
cat("  FinnGen directory:", opt$finngen_dir, "\n")
cat("  P threshold:", opt$pval, "\n")
cat("  LD clumping r2:", opt$clump_r2, "\n")
cat("  LD clumping kb:", opt$clump_kb, "\n")
cat("  Direction:", opt$direction, "\n")

# ============================================================
# 3. Define core functions
# ============================================================
cat("\n[3/6] Defining core functions...\n")

#' Choose an LD reference prefix from the file name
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
        cat("  Warning:", pop, "reference panel is missing; using EUR\n")
        bfile <- file.path(ref_data_dir, "EUR")
        pop <- "EUR"
    }
    
    return(bfile)
}

#' Phenotype name from a file name
extract_phenotype_name <- function(filepath) {
    filename <- basename(filepath)
    phenotype <- gsub("\\.csv$|\\.gz$", "", filename)
    phenotype <- gsub("^GCST[0-9]+_", "", phenotype)
    phenotype <- gsub("^finngen_R[0-9]+_", "", phenotype)
    return(phenotype)
}

#' Read a GWAS Catalog CSV
read_gwascatalog_csv <- function(filepath, phenotype_name = NULL) {
    if (is.null(phenotype_name)) {
        phenotype_name <- extract_phenotype_name(filepath)
    }
    
    cat("  Reading GWAS Catalog:", basename(filepath), "\n")
    gwas_data <- as.data.frame(data.table::fread(filepath, showProgress = FALSE))
    
    required_cols <- c("SNP", "CHR", "BP", "effect_allele", "other_allele", "P", "EAF", "BETA", "SE")
    missing_cols <- setdiff(required_cols, names(gwas_data))
    if (length(missing_cols) > 0) {
        stop("Missing required columns: ", paste(missing_cols, collapse = ", "))
    }
    
    gwas_std <- gwas_data %>%
        dplyr::select(any_of(c("SNP", "CHR", "BP", "effect_allele", "other_allele",
                               "P", "EAF", "BETA", "SE", "N"))) %>%
        dplyr::mutate(P = as.numeric(P), phenotype = phenotype_name) %>%
        dplyr::filter(!is.na(SNP) & SNP != "" & !is.na(P))
    
    cat("    SNPs read:", nrow(gwas_std), "\n")
    return(gwas_std)
}

#' Read a FinnGen GWAS file
read_finngen_gwas <- function(filepath, phenotype_name = NULL) {
    if (is.null(phenotype_name)) {
        phenotype_name <- extract_phenotype_name(filepath)
    }
    
    cat("  Reading FinnGen:", basename(filepath), "\n")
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
    
    cat("    SNPs read:", nrow(gwas_std), "\n")
    return(gwas_std)
}

#' Sample size
get_sample_size_from_data <- function(gwas_data) {
    if ("N" %in% names(gwas_data)) {
        return(as.integer(median(gwas_data$N, na.rm = TRUE)))
    }
    return(NA)
}

#' Sample size from the FinnGen manifest
get_finngen_sample_size <- function(phenotype_name) {
    if (is.null(manifest_data)) return(NA)
    match_row <- manifest_data[manifest_data$phenocode == phenotype_name, ]
    if (nrow(match_row) == 0) return(NA)
    return(match_row$num_cases[1] + match_row$num_controls[1])
}

#' Local LD clumping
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
        cat("    LD clumping failed:", e$message, "\n")
        return(NULL)
    })
    
    if (!is.null(clumped) && nrow(clumped) > 0) {
        cat("    After LD clumping:", nrow(clumped), "SNPs\n")
        return(dat[dat$SNP %in% clumped$rsid, ])
    } else {
        cat("    LD clumping returned no SNPs\n")
        return(NULL)
    }
}

#' Format exposure data
format_exposure <- function(gwas_data, pval_threshold = 5e-8, clump = TRUE,
                             bfile = ref_data_prefix_default,
                             clump_r2 = 0.001, clump_kb = 10000) {
    phenotype_name <- unique(gwas_data$phenotype)[1]
    
    sig_snps <- gwas_data %>% dplyr::filter(P < pval_threshold)
    cat("    SNPs with P <", pval_threshold, ":", nrow(sig_snps), "\n")
    
    if (nrow(sig_snps) == 0) {
        cat("    No instruments passed the threshold\n")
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
        cat("    LD clumping (reference panel:", basename(bfile), ")...\n")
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

#' Format outcome data
format_outcome <- function(gwas_data, snp_list = NULL) {
    phenotype_name <- unique(gwas_data$phenotype)[1]
    
    if (!is.null(snp_list)) {
        gwas_data <- gwas_data %>% dplyr::filter(SNP %in% snp_list)
        cat("    Matched SNPs:", nrow(gwas_data), "\n")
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

#' Preformat the full outcome table
preformat_outcome_full <- function(gwas_data) {
    phenotype_name <- unique(gwas_data$phenotype)[1]
    cat("  Preformatting outcome:", phenotype_name, "\n")
    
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
    cat("    Preformatted SNPs:", nrow(outcome_full), "\n")
    return(outcome_full)
}

#' Sensitivity analysis
run_sensitivity_analysis <- function(harmonised_dat) {
    n_snps <- nrow(harmonised_dat)
    results <- list(heterogeneity_pval = NA, pleiotropy_pval = NA, mrpresso_pval = NA)
    # Heterogeneity (Cochran's Q): at least 2 SNPs
    if (n_snps >= 2) {
        tryCatch({
            het <- mr_heterogeneity(harmonised_dat)
            if (!is.null(het) && nrow(het) > 0) {
                ivw_het <- het[het$method == "Inverse variance weighted", ]
                if (nrow(ivw_het) > 0) results$heterogeneity_pval <- ivw_het$Q_pval[1]
            }
        }, error = function(e) {})
    }
    
    # Pleiotropy (MR-Egger intercept): at least 3 SNPs
    if (n_snps >= 3) {
        tryCatch({
            pleio <- mr_pleiotropy_test(harmonised_dat)
            if (!is.null(pleio) && nrow(pleio) > 0) results$pleiotropy_pval <- pleio$pval[1]
        }, error = function(e) {})
    }
    
    # MR-PRESSO global test: usually at least 4 SNPs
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

#' MR analysis; methods depend on the SNP count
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
    cat("    Harmonized SNPs:", n_snps, "\n")
    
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

#' FDR correction
add_fdr_correction <- function(results) {
    if (is.null(results) || nrow(results) == 0) return(results)
    results$fdr <- p.adjust(results$pval, method = "BH")
    return(results)
}

cat("  Core functions defined\n")

# ============================================================
# 4. Precompute the target GWAS
# ============================================================
cat("\n[4/6] Precomputing the target GWAS...\n")

target_phenotype <- extract_phenotype_name(opt$target)
cat("  Target phenotype:", target_phenotype, "\n")

# Read the target GWAS
gwas_target <- read_gwascatalog_csv(opt$target)
sample_target <- get_sample_size_from_data(gwas_target)
cat("  Target sample size:", sample_target, "\n")

# Detect the LD panel
bfile_target <- detect_population(opt$target)
cat("  Target LD panel:", basename(bfile_target), "\n")

# Precompute the exposure
cat("\n  Precomputing the target exposure, including LD clumping...\n")
exposure_target_cached <- format_exposure(
    gwas_target,
    pval_threshold = opt$pval,
    bfile = bfile_target,
    clump_r2 = opt$clump_r2,
    clump_kb = opt$clump_kb
)

if (!is.null(exposure_target_cached)) {
    cat("  Target exposure instruments:", nrow(exposure_target_cached), "\n")
} else {
    cat("  Target exposure has no instruments; the forward direction will be skipped\n")
}

# Precompute the outcome when the reverse direction is requested
outcome_target_full <- NULL
if (opt$direction %in% c("both", "reverse")) {
    cat("\n  Preformatting the full target outcome...\n")
    outcome_target_full <- preformat_outcome_full(gwas_target)
}

cat("\n  Precomputation finished\n")

# ============================================================
# 5. Loop over FinnGen files
# ============================================================
cat("\n[5/6] Looping over FinnGen files...\n")

finngen_files <- list.files(opt$finngen_dir, pattern = "\\.gz$", full.names = TRUE)
cat("  FinnGen files:", length(finngen_files), "\n\n")

if (length(finngen_files) == 0) {
    stop("No .gz files in the FinnGen directory", call. = FALSE)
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
    
    # Read FinnGen data
    gwas_finngen <- tryCatch({
        read_finngen_gwas(finngen_file)
    }, error = function(e) {
        cat("  Read failed:", e$message, "\n")
        return(NULL)
    })
    
    if (is.null(gwas_finngen)) {
        fail_count <- fail_count + 1
        next
    }
    
    # FinnGen sample size from the manifest, or NA
    sample_finngen <- get_finngen_sample_size(finngen_phenotype)
    
    # Direction 1, forward: target -> FinnGen
    if (opt$direction %in% c("both", "forward")) {
        cat("\n  Direction 1:", target_phenotype, "->", finngen_phenotype, "\n")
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
            cat("    Skipped: the target has no instruments\n")
            skip_count <- skip_count + 1
        }
    }
    
    # Direction 2, reverse: FinnGen -> target
    if (opt$direction %in% c("both", "reverse")) {
        cat("\n  Direction 2:", finngen_phenotype, "->", target_phenotype, "\n")
        
        # FinnGen is European, so the EUR panel is fixed
        exposure_finngen <- format_exposure(
            gwas_finngen,
            pval_threshold = opt$pval,
            bfile = ref_data_prefix_default,  # EUR
            clump_r2 = opt$clump_r2,
            clump_kb = opt$clump_kb
        )
        
        if (!is.null(exposure_finngen) && nrow(exposure_finngen) > 0) {
            # Filter the preformatted outcome by SNP
            outcome_target_filtered <- outcome_target_full[
                outcome_target_full$SNP %in% exposure_finngen$SNP, ]
            cat("    Matched from the preformatted outcome:", nrow(outcome_target_filtered), "SNPs\n")
            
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
            cat("    Skipped (", finngen_phenotype, "has no instruments)\n")
            skip_count <- skip_count + 1
        }
    }
    
    # Free memory
    rm(gwas_finngen)
    gc(verbose = FALSE)
    
    # Progress every 100 files
    if (i %% 100 == 0) {
        elapsed <- difftime(Sys.time(), start_time, units = "mins")
        rate <- i / as.numeric(elapsed)
        remaining <- (length(finngen_files) - i) / rate
        cat("\n=== Progress:", i, "/", length(finngen_files),
            "| ok:", success_count,
            "| failed:", fail_count,
            "| elapsed:", round(elapsed, 1), "min",
            "| remaining:", round(remaining, 1), "min ===\n\n")
    }
}

# ============================================================
# 6. Combine and save
# ============================================================
cat("\n[6/6] Combining results...\n")

end_time <- Sys.time()
total_time <- difftime(end_time, start_time, units = "mins")

if (length(all_results) > 0) {
    combined_results <- do.call(rbind, all_results)
    rownames(combined_results) <- NULL
    combined_results <- add_fdr_correction(combined_results)
    
    # Column order
    col_order <- c("exposure", "outcome", "sample_exposure", "sample_outcome",
                   "direction", "method", "nsnp", "beta", "se", "pval", "fdr",
                   "or", "or_lci95", "or_uci95",
                   "heterogeneity_pval", "pleiotropy_pval", "mrpresso_pval")
    col_order <- col_order[col_order %in% names(combined_results)]
    combined_results <- combined_results[, col_order]
    
    # Output path
    if (is.null(opt$output)) {
        output_file <- file.path(project_dir, "results",
                                 paste0("mr_", target_phenotype, "_vs_finngen.csv"))
    } else {
        output_file <- opt$output
        dir.create(dirname(output_file), recursive = TRUE, showWarnings = FALSE)
    }
    
    write.csv(combined_results, output_file, row.names = FALSE)
    
    cat("\n============================================================\n")
    cat("Analysis finished\n")
    cat("============================================================\n")
    cat("Target phenotype:", target_phenotype, "\n")
    cat("FinnGen files:", length(finngen_files), "\n")
    cat("Succeeded:", success_count, "\n")
    cat("Failed:", fail_count, "\n")
    cat("Skipped:", skip_count, "\n")
    cat("Result rows:", nrow(combined_results), "\n")
    cat("Elapsed:", round(as.numeric(total_time), 1), "minutes\n")
    cat("Saved:", output_file, "\n")
    
    # Significant-result summary
    main_results <- combined_results[
        combined_results$method %in% c("Inverse variance weighted", "Wald ratio"), ]
    sig_results <- main_results[main_results$pval < 0.05, ]
    
    cat("\nIVW or Wald ratio with p < 0.05:", nrow(sig_results), "rows\n")
    if (nrow(sig_results) > 0 && nrow(sig_results) <= 50) {
        print(sig_results[, c("exposure", "outcome", "direction", "nsnp",
                              "beta", "pval", "fdr", "or")])
    } else if (nrow(sig_results) > 50) {
        cat("(Showing the first 20 rows)\n")
        print(head(sig_results[order(sig_results$pval), 
                               c("exposure", "outcome", "direction", "nsnp",
                                 "beta", "pval", "fdr", "or")], 20))
    }
    
} else {
    cat("\nWarning: no MR results were produced\n")
    cat("Possible reasons:\n")
    cat("  1. The target GWAS has too few instruments\n")
    cat("  2. The FinnGen files do not contain matching SNPs\n")
    cat("  3. Harmonization left no SNPs\n")
}

cat("\nFinished:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")
