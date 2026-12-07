# 05 inferCNV
library(Matrix)
library(data.table)
library(infercnv)
library(SeuratObject)
library(qs)

options(scipen = 100)
out <- "work/cnv"
dir.create(out, recursive = TRUE, showWarnings = FALSE)

# 01  ----
atlas <- qread("data/final.qs")
counts <- LayerData(atlas, assay = "RNA", layer = "counts")
cohort <- fread("01_data_inclusion_and_preparation/cohort.tsv", colClasses = "character")

cells <- as.data.table(atlas[[]])
cells[, cell_id := colnames(atlas)]
cells[, batch := paste(dataset, sample_id, sep = "__")]
ne <- cells[celltype == "Neuroendocrine cell"]
ne[, group := cohort$type[match(batch, cohort$sample.ID)]]
stopifnot(setequal(ne$group, c("Normal", "NEN")))

# 02 downsample across samples ----
set.seed(325)
ref <- cells[celltype %in% c("B cell", "Mast cell"), .(cell_id, batch, celltype)]
ref[, role := ifelse(celltype == "B cell", "ref_B", "ref_Mast")]

ref[, round_id := sample.int(.N), by = .(role, batch)]
ref[, tie_break := runif(.N)]
setorder(ref, role, round_id, tie_break)
refs <- ref[, .(cell_id = head(cell_id, 400L)), by = role]
setcolorder(refs, c("cell_id", "role"))
stopifnot(nrow(refs) == 800L)

# 03  ----
genes <- fread(
  cmd = "gzip -dc data/gencode.v38.annotation.gtf.gz | awk -F'\t' '$3==\"gene\"'",
  header = FALSE, sep = "\t", quote = "",
  select = c(1, 4, 5, 9), col.names = c("chr", "start", "end", "attr")
)
genes <- genes[grepl("^chr([1-9]|1[0-9]|2[0-2])$", chr)]
genes[, id := sub('[.].*$', '', sub('.*gene_id "([^"]+)".*', '\\1', attr))]
genes <- genes[id %in% rownames(counts)]
genes <- genes[!duplicated(id) & !duplicated(id, fromLast = TRUE)]
genes <- genes[order(as.integer(sub("chr", "", chr)), start, end, id), .(id, chr, start, end)]
gene_file <- file.path(out, "genes.tsv")
fwrite(genes, gene_file, sep = "\t", col.names = FALSE)

# 04 Run inferCNV ----
for (group_name in c("Normal", "NEN")) {
  set.seed(20261119)
  group_dir <- file.path(out, group_name)
  checkpoints <- file.path(group_dir, "checkpoints")
  dir.create(checkpoints, recursive = TRUE, showWarnings = FALSE)

  targets <- ne[group == group_name, .(cell_id, role = "NE")]
  labels <- rbind(refs, targets)
  annotation_file <- file.path(group_dir, "annotations.tsv")
  fwrite(labels, annotation_file, sep = "\t", col.names = FALSE)

  obj <- infercnv::CreateInfercnvObject(
    raw_counts_matrix = counts[genes$id, labels$cell_id, drop = FALSE],
    annotations_file = annotation_file,
    gene_order_file = gene_file,
    ref_group_names = c("ref_B", "ref_Mast"),
    min_max_counts_per_cell = c(1, Inf),
    chr_exclude = c("chrX", "chrY", "chrM")
  )

  fit <- infercnv::run(
    obj,
    out_dir = checkpoints,
    cutoff = 0.1,
    min_cells_per_gene = 3L,
    window_length = 101L,
    smooth_method = "pyramidinal",
    ref_subtract_use_mean_bounds = TRUE,
    cluster_by_groups = TRUE,
    cluster_references = TRUE,
    hclust_method = "ward.D2",
    analysis_mode = "samples",
    denoise = TRUE,
    sd_amplifier = 1.5,
    noise_filter = NA,
    HMM = TRUE,
    HMM_type = "i6",
    num_threads = 2L,
    plot_steps = FALSE,
    no_prelim_plot = TRUE,
    output_format = "png",
    useRaster = TRUE,
    save_rds = TRUE,
    save_final_rds = TRUE,
    resume_mode = FALSE,
    up_to_step = 16L
  )

  # 05 heatmap ----
  infercnv::plot_cnv(
    fit,
    out_dir = group_dir,
    title = group_name,
    obs_title = "NE",
    ref_title = "References",
    output_filename = paste0("all_", group_name),
    output_format = "pdf",
    png_res = 300,
    useRaster = TRUE,
    x.center = 1,
    x.range = c(.8, 1.2),
    cluster_by_groups = TRUE
  )
  rm(obj, fit)
  invisible(gc())
}
