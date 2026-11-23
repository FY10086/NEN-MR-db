.libPaths("/usr/local/lib/R/site-library")
suppressPackageStartupMessages({
    library(TwoSampleMR)
    library(ieugwasr)
    library(vroom)
    library(dplyr)
    library(data.table)
    library(tidyr)
    library(MRPRESSO)
})

# ============================================================
# Arguments: outcome_file  outcome_type  disease_name
# ============================================================
args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 3) {
    cat("Usage: Rscript eQTL_mr.R <outcome_file> <outcome_type> <disease_name>\n")
    cat("  outcome_type: finngen or gwascatalog\n")
    quit(status = 1)
}
outcome_file <- args[1]
outcome_type <- args[2]
disease_name <- args[3]

stopifnot(file.exists(outcome_file), outcome_type %in% c("finngen", "gwascatalog"))

# ============================================================
# Configuration. Set these outside the script; do not hardcode a home path.
# ============================================================
project_dir <- Sys.getenv("NENIA_PROJECT_DIR", unset = "")
eqtl_dir <- Sys.getenv("NENIA_EQTL_DIR", unset = "")
if (!nzchar(project_dir)) stop("Set NENIA_PROJECT_DIR to the MR analysis directory.", call. = FALSE)
if (!nzchar(eqtl_dir)) stop("Set NENIA_EQTL_DIR to the directory of per-gene eQTL CSV files.", call. = FALSE)
setwd(project_dir)
dir.create("results", showWarnings = FALSE)
gene_files <- list.files(eqtl_dir, pattern = "\\.csv$", full.names = FALSE)

output_csv <- file.path(project_dir, "results", paste0("eQTL_", disease_name, ".csv"))

manifest_file <- file.path(project_dir, "data", "finngen_R12_manifest.csv")
manifest_data <- if (file.exists(manifest_file)) read.csv(manifest_file, stringsAsFactors = FALSE) else NULL

sep <- paste(rep("=", 80), collapse = " ")
cat(sep, "\n")
cat("eQTL MR analysis\n")
cat("  Outcome:", basename(outcome_file), "(", outcome_type, ")\n")
cat("  Disease:", disease_name, "\n")
cat("  Genes:", length(gene_files), "\n")
cat("  Output:", output_csv, "\n")
cat(sep, "\n\n")

# ============================================================
# Helpers
# ============================================================

extract_phenotype_name <- function(filepath) {
    filename <- basename(filepath)
    phenotype <- gsub("\\.csv$|\\.gz$", "", filename)
    phenotype <- gsub("^GCST[0-9]+_", "", phenotype)
    phenotype <- gsub("^finngen_R[0-9]+_", "", phenotype)
    return(phenotype)
}

get_finngen_sample_size <- function(phenotype_name) {
    if (is.null(manifest_data)) return(NA)
    match_row <- manifest_data[manifest_data$phenocode == phenotype_name, ]
    if (nrow(match_row) == 0) return(NA)
    return(match_row$num_cases[1] + match_row$num_controls[1])
}

# ---- Exposure: read one eQTL gene CSV ----
read_eqtl_exposure <- function(filepath) {
    gene_name <- gsub("\\.csv$", "", basename(filepath))
    IV <- tryCatch(as.data.frame(fread(filepath, showProgress = FALSE)), error = function(e) NULL)
    if (is.null(IV) || nrow(IV) == 0) return(NULL)
    IV$PHENO <- gene_name
    exp_dat <- tryCatch(suppressMessages(format_data(
        IV, type = "exposure", phenotype_col = "PHENO", id_col = "gene",
        snp_col = "SNP", beta_col = "BETA", se_col = "SE", eaf_col = "EAF",
        effect_allele_col = "effect_allele", other_allele_col = "other_allele",
        pval_col = "P", samplesize_col = "samplesize", chr_col = "CHR", pos_col = "BP"
    )), error = function(e) NULL)
    if (is.null(exp_dat) || nrow(exp_dat) == 0) return(NULL)
    exp_dat$exposure <- gene_name
    exp_dat$id.exposure <- gene_name
    return(exp_dat)
}

# ---- Outcome: read as a data.table keyed by SNP ----
read_outcome_as_dt <- function(filepath, outcome_type) {
    phenotype_name <- extract_phenotype_name(filepath)
    if (outcome_type == "finngen") {
        gwas <- vroom::vroom(filepath, show_col_types = FALSE)
        gwas <- as.data.table(gwas)
        setnames(
            gwas,
            c("rsids", "#chrom", "pos", "alt", "ref", "pval", "af_alt", "beta", "sebeta"),
            c("SNP", "CHR", "BP", "effect_allele", "other_allele", "P", "EAF", "BETA", "SE")
        )
        gwas <- gwas[, .(SNP, CHR, BP, effect_allele, other_allele, P, EAF, BETA, SE)]
    } else {
        gwas <- fread(filepath, showProgress = FALSE)
        cols_keep <- intersect(c("SNP", "CHR", "BP", "effect_allele", "other_allele", "P", "EAF", "BETA", "SE", "N"), names(gwas))
        gwas <- gwas[, ..cols_keep]
    }
    gwas[, P := as.numeric(P)]
    gwas <- gwas[!is.na(SNP) & SNP != "" & !is.na(P)]
    gwas[, phenotype := phenotype_name]
    setkey(gwas, SNP)
    cat("Outcome loaded:", nrow(gwas), "SNPs (data.table keyed on SNP)\n")
    return(gwas)
}

# ---- Subset the outcome by SNP and format it ----
get_outcome_for_snps <- function(outcome_dt, snp_list, sample_size = NA) {
    sub <- outcome_dt[J(snp_list), nomatch = NULL]
    if (nrow(sub) == 0) return(NULL)
    phenotype_name <- sub$phenotype[1]
    sub_df <- as.data.frame(sub)
    sub_df$Phenotype <- phenotype_name
    out <- tryCatch(suppressMessages(format_data(
        sub_df, type = "outcome", phenotype_col = "Phenotype", snp_col = "SNP",
        beta_col = "BETA", se_col = "SE", eaf_col = "EAF",
        effect_allele_col = "effect_allele", other_allele_col = "other_allele",
        pval_col = "P", chr_col = "CHR", pos_col = "BP"
    )), error = function(e) NULL)
    if (is.null(out) || nrow(out) == 0) return(NULL)
    out$outcome <- phenotype_name
    out$id.outcome <- phenotype_name
    if (!is.na(sample_size)) out$samplesize.outcome <- sample_size
    return(out)
}

# ---- Sensitivity analysis ----
run_sensitivity <- function(dat) {
    n <- nrow(dat)
    res <- list(heterogeneity_pval = NA, pleiotropy_pval = NA, mrpresso_pval = NA)
    if (n >= 2) tryCatch({
        het <- mr_heterogeneity(dat)
        ivw_het <- het[het$method == "Inverse variance weighted", ]
        if (nrow(ivw_het) > 0) res$heterogeneity_pval <- ivw_het$Q_pval[1]
    }, error = function(e) {})
    if (n >= 3) tryCatch({
        pleio <- mr_pleiotropy_test(dat)
        if (nrow(pleio) > 0) res$pleiotropy_pval <- pleio$pval[1]
    }, error = function(e) {})
    if (n >= 4) tryCatch({
        pd <- data.frame(
            beta.exposure = dat$beta.exposure, beta.outcome = dat$beta.outcome,
            se.exposure = dat$se.exposure, se.outcome = dat$se.outcome
        )
        pr <- mr_presso(
            BetaOutcome = "beta.outcome", BetaExposure = "beta.exposure",
            SdOutcome = "se.outcome", SdExposure = "se.exposure",
            OUTLIERtest = TRUE, DISTORTIONtest = TRUE, data = pd,
            NbDistribution = 1000, SignifThreshold = 0.05
        )
        if (!is.null(pr$`MR-PRESSO results`$`Global Test`$Pvalue))
            res$mrpresso_pval <- pr$`MR-PRESSO results`$`Global Test`$Pvalue
    }, error = function(e) {})
    return(res)
}

# ---- MR analysis; method list depends on SNP count ----
run_eqtl_mr <- function(exposure_dat, outcome_dt, sample_outcome = NA) {
    if (is.null(exposure_dat) || nrow(exposure_dat) == 0) return(NULL)
    gene_name <- unique(exposure_dat$exposure)[1]

    outcome_dat <- get_outcome_for_snps(outcome_dt, exposure_dat$SNP, sample_size = sample_outcome)
    if (is.null(outcome_dat) || nrow(outcome_dat) == 0) return(NULL)

    har <- tryCatch(suppressMessages(harmonise_data(exposure_dat, outcome_dat, action = 2)),
                    error = function(e) NULL)
    if (is.null(har) || nrow(har) == 0) return(NULL)
    har <- har[har$mr_keep == TRUE, ]
    if (nrow(har) == 0) return(NULL)
    n <- nrow(har)

    methods <- {
        if (n == 1) "mr_wald_ratio"
        else if (n == 2) "mr_ivw"
        else c("mr_ivw", "mr_egger_regression", "mr_weighted_median", "mr_simple_mode", "mr_weighted_mode")
    }

    mr_res <- tryCatch(suppressMessages(mr(har, method_list = methods)), error = function(e) NULL)
    if (is.null(mr_res) || nrow(mr_res) == 0) return(NULL)

    sens <- run_sensitivity(har)

    mr_res %>% dplyr::mutate(
        gene = gene_name,
        sample_exposure = {
            if ("samplesize.exposure" %in% names(har)) median(har$samplesize.exposure, na.rm = TRUE)
            else NA
        },
        sample_outcome = sample_outcome,
        or = exp(b), or_lci95 = exp(b - 1.96 * se), or_uci95 = exp(b + 1.96 * se),
        heterogeneity_pval = sens$heterogeneity_pval,
        pleiotropy_pval = sens$pleiotropy_pval,
        mrpresso_pval = sens$mrpresso_pval
    ) %>% dplyr::select(
        gene, exposure, outcome, sample_exposure, sample_outcome,
        method, nsnp, beta = b, se, pval,
        or, or_lci95, or_uci95,
        heterogeneity_pval, pleiotropy_pval, mrpresso_pval
    )
}

# ============================================================
# [1/3] Read the outcome
# ============================================================
cat("[1/3] Reading the outcome into a data.table...\n")
outcome_dt <- read_outcome_as_dt(outcome_file, outcome_type)

sample_outcome <- {
    if ("N" %in% names(outcome_dt)) {
        as.integer(median(outcome_dt$N, na.rm = TRUE))
    } else if (outcome_type == "finngen") {
        get_finngen_sample_size(extract_phenotype_name(outcome_file))
    } else {
        NA
    }
}
cat("  Sample size:", sample_outcome, "\n")
cat("  Memory:", round(object.size(outcome_dt) / 1024 / 1024), "MB\n\n")

# ============================================================
# [2/3] Loop over genes
# ============================================================
total <- length(gene_files)
cat(sprintf("[2/3] Processing %d genes...\n", total))

all_results <- list()
n_ok <- 0
n_fail <- 0
t0 <- Sys.time()

for (i in seq_along(gene_files)) {
    gene_name <- gsub("\\.csv$", "", gene_files[i])
    gene_path <- file.path(eqtl_dir, gene_files[i])

    if (i %% 100 == 1 || i == total) {
        elapsed <- round(as.numeric(difftime(Sys.time(), t0, units = "mins")), 1)
        cat(sprintf("  [%d/%d] %.1f min - %s\n", i, total, elapsed, gene_name))
    }

    tryCatch({
        exp_dat <- read_eqtl_exposure(gene_path)
        if (is.null(exp_dat)) {
            n_fail <- n_fail + 1
            next
        }

        res <- run_eqtl_mr(exp_dat, outcome_dt, sample_outcome = sample_outcome)
        if (is.null(res)) {
            n_fail <- n_fail + 1
            next
        }

        all_results[[gene_name]] <- res
        n_ok <- n_ok + 1
    }, error = function(e) {
        n_fail <<- n_fail + 1
    })
}

elapsed_total <- round(as.numeric(difftime(Sys.time(), t0, units = "mins")), 1)
cat(sprintf("\nFinished. Elapsed: %.1f min  OK: %d  failed or skipped: %d\n\n", elapsed_total, n_ok, n_fail))

# ============================================================
# [3/3] Combine and save
# ============================================================
cat("[3/3] Combining and saving...\n")

if (length(all_results) > 0) {
    combined <- do.call(rbind, all_results)
    rownames(combined) <- NULL
    combined$fdr <- p.adjust(combined$pval, method = "BH")

    col_order <- c(
        "gene", "exposure", "outcome", "sample_exposure", "sample_outcome",
        "method", "nsnp", "beta", "se", "pval", "fdr",
        "or", "or_lci95", "or_uci95",
        "heterogeneity_pval", "pleiotropy_pval", "mrpresso_pval"
    )
    combined <- combined[, col_order]

    write.csv(combined, output_csv, row.names = FALSE)
    cat("Saved:", output_csv, "\n")
    cat("Rows:", nrow(combined), "\n")

    main <- combined[combined$method %in% c("Inverse variance weighted", "Wald ratio"), ]
    sig <- main[!is.na(main$pval) & main$pval < 0.05, ]
    sig <- sig[order(sig$pval), ]
    cat(sprintf("\nIVW or Wald ratio with p<0.05: %d genes\n", nrow(sig)))
    if (nrow(sig) > 0) print(head(sig, 20))
} else {
    cat("No successful results.\n")
}

cat("\nFinished at:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")
rm(outcome_dt)
invisible(gc(verbose = FALSE))
