# 01 QC ----
suppressPackageStartupMessages({
  library(Seurat)
  library(data.table)
  library(SingleCellExperiment)
  library(qs)
})
samples <- fread("work/samples.tsv", colClasses = "character")
out <- "work/qc"
dir.create(out, recursive = TRUE, showWarnings = FALSE)
metrics <- c("nCount_RNA","nFeature_RNA","pct_hb","pct_rbc","pct_mito","pct_ribo",
             "scDblFinder_score","decontX_contamination")

# 02 Define gene sets ----
h <- fread("data/hgnc_complete_set.txt", select = c("status","symbol","ensembl_gene_id","gene_group_id"))
h <- h[status == "Approved" & grepl("^ENSG[0-9]+$", ensembl_gene_id)]
hb <- c("HBA1","HBA2","HBB","HBD","HBE1","HBG1","HBG2","HBM","HBQ1","HBZ")
rbc <- c(hb,"AHSP","ALAS2","SLC4A1","GYPA","GYPB","GYPC","RHAG","EPB42","ANK1","SPTA1","SPTB")
sets <- list(pct_hb = h[symbol %in% hb, ensembl_gene_id],
             pct_rbc = h[symbol %in% rbc, ensembl_gene_id],
             pct_mito = h[startsWith(symbol,"MT-"), ensembl_gene_id],
             pct_ribo = h[grepl("(^|[|])(728|729)([|]|$)",gene_group_id), ensembl_gene_id])

# 03 Calculate metrics on each full sample matrix ----
audit <- vector("list", nrow(samples))
for (i in seq_len(nrow(samples))) {
  s <- samples[i]
  obj <- qread(s$path)
  stopifnot(all(obj$sample_id == s$sample_id), all(obj$dataset == s$dataset),
            !anyDuplicated(rownames(obj)), all(grepl("^ENSG[0-9]+$",rownames(obj))))
  cells <- data.table(cell_id = colnames(obj), batch = s$key, organ = s$organ,
                      nCount_RNA = obj$nCount_RNA, nFeature_RNA = obj$nFeature_RNA)
  cells[, basic_pass := nFeature_RNA >= 200]
  fwrite(cells, file.path(out,paste0(s$key,"_input.tsv.gz")), sep="\t")
  cells <- cells[basic_pass == TRUE]
  if (!nrow(cells)) {
    audit[[i]] <- data.table(batch=s$key, metric=metrics, available=0L,
                             missing=0L, reason="No cells passed the initial screen")
    next
  }
  obj <- obj[,cells$cell_id]
  for (field in names(sets)) {
    hits <- intersect(sets[[field]], rownames(obj))
    cells[, (field) := if (length(hits)) as.numeric(PercentageFeatureSet(obj,features=hits)) else NA_real_]
  }
  if (s$dataset == "GSE84133") cells[, pct_mito := NA_real_]
  frac <- obj[[]][["author_mito_frac"]]
  if (is.null(frac)) frac <- NA_real_
  if (s$dataset == "HTAN-MSK") {
    cells[, pct_ribo := NA_real_]
    cells[, pct_mito := 100 * as.numeric(frac)]
  }

  # Estimate doublets and ambient RNA independently.
  cells[, `:=`(scDblFinder_score = rep(NA_real_, .N), scDblFinder_class = rep(NA_character_, .N),
               decontX_contamination = rep(NA_real_, .N))]
  status <- c(doublet = "no_retained_cells", ambient = "no_retained_cells")

  sce <- SingleCellExperiment(list(counts = LayerData(obj, assay = "RNA", layer = "counts")))
  set.seed(1)

  dbl <- tryCatch(scDblFinder::scDblFinder(sce, verbose = FALSE,
    BPPARAM = BiocParallel::SerialParam(RNGseed = 1L, progressbar = FALSE)), error = identity)
  if (inherits(dbl, "error")) {
    status["doublet"] <- conditionMessage(dbl)
  } else {
    stopifnot(identical(colnames(dbl), cells$cell_id))
    cells[, scDblFinder_score := as.numeric(dbl$scDblFinder.score)]
    cells[, scDblFinder_class := as.character(dbl$scDblFinder.class)]
    status["doublet"] <- "ok"
  }
  rm(dbl)
  ambient <- tryCatch(celda::decontX(sce, estimateDelta = FALSE, delta = c(10, 10),
    maxIter = 100, convergence = 0.005, varGenes = 3000, verbose = FALSE), error = identity)
  if (inherits(ambient, "error")) {
    status["ambient"] <- conditionMessage(ambient)
  } else {
    stopifnot(identical(colnames(ambient), cells$cell_id))
    cells[, decontX_contamination := as.numeric(ambient$decontX_contamination)]
    status["ambient"] <- "ok"
  }
  rm(sce, ambient)
  fwrite(cells, file.path(out,paste0(s$key,"_metrics.tsv.gz")), sep="\t", na="NA")
  available <- vapply(cells[,..metrics],function(v) sum(is.finite(v)),integer(1))
  reasons <- rep("",length(metrics))
  reasons[available < nrow(cells)] <- "Missing observations"
  if (status[1] != "ok") reasons[7] <- status[1]
  if (status[2] != "ok") reasons[8] <- status[2]
  audit[[i]] <- data.table(batch=s$key,metric=metrics,available=available,missing=nrow(cells)-available,reason=reasons)
}
coverage <- rbindlist(audit)
fwrite(coverage,file.path(out,"coverage.tsv"),sep="\t")
print(coverage[reason != ""])

# 04 Build sample QC spaces using available metrics ----
coverage <- fread(file.path(out,"coverage.tsv"))
review <- vector("list", nrow(samples))
for (i in seq_len(nrow(samples))) {
  sn <- samples$key[i]
  if (!any(coverage[batch==sn,available] > 0)) next
  md <- fread(file.path(out,paste0(sn,"_metrics.tsv.gz")))
  x <- as.matrix(md[,..metrics])
  x[,1:2] <- log1p(x[,1:2,drop=FALSE])
  used <- apply(x,2,function(v) all(is.finite(v)) && diff(range(v)) > 0)
  skipped <- names(used)[!used]
  if (length(skipped)) message(sn, " skipped: ", paste(skipped,collapse=", "))
  md[, skipped_metrics := paste(skipped,collapse=",")]
  md[, `:=`(qc_cluster="manual", QC_UMAP_1=NA_real_, QC_UMAP_2=NA_real_)]
  if (sum(used)<3 || nrow(md)<=20) {
    message(sn, " requires manual review without a QC embedding")
    review[[i]] <- md
    next
  }
  x <- apply(x[,used,drop=FALSE],2,function(v) (v-min(v))/diff(range(v)))
  rownames(x) <- md$cell_id
  pcs <- prcomp(x,center=TRUE,scale.=FALSE,rank.=min(7L,ncol(x)))$x
  set.seed(42)
  um <- uwot::umap(pcs,n_neighbors=20L,n_components=2L,metric="cosine",
                   min_dist=0.3,spread=1,init="spca",n_epochs=200L,n_sgd_threads=1L)
  graph <- FindNeighbors(pcs,k.param=20,n.trees=50,prune.SNN=1/15,compute.SNN=TRUE,verbose=FALSE)$snn
  cl <- FindClusters(graph,resolution=0.6,random.seed=1,verbose=FALSE)[[1]]
  md[, `:=`(qc_cluster=as.character(cl), QC_UMAP_1=um[,1], QC_UMAP_2=um[,2])]
  review[[i]] <- md
}
cells <- rbindlist(review,fill=TRUE)
stopifnot(nrow(cells)>0,!anyDuplicated(cells$cell_id))
fwrite(cells,file.path(out,"cells.tsv.gz"),sep="\t",na="NA")

# 05 Export cluster profiles and an editable review template ----
medians <- cells[,lapply(.SD,function(v) median(v,na.rm=TRUE)),
                 by=.(batch,qc_cluster,skipped_metrics),.SDcols=metrics]
fwrite(medians,file.path(out,"cluster_medians.tsv"),sep="\t",na="NA")
template <- copy(medians)
for (m in metrics) template[, (m) := if (m %in% strsplit(skipped_metrics[1],",",fixed=TRUE)[[1]]) "skip" else "", by=batch]
fwrite(template,file.path(out,"review_template.tsv"),sep="\t")

# 06 Apply manual cluster review ----
# Complete data/qc_review.tsv before continuing from this section.
if (!file.exists("data/qc_review.tsv")) {
  stop("Complete data/qc_review.tsv from work/qc/review_template.tsv, then resume section 06.", call. = FALSE)
}
cells <- fread(file.path(out,"cells.tsv.gz"),colClasses=c(qc_cluster="character"))
calls <- fread("data/qc_review.tsv",colClasses="character",na.strings=NULL)
stopifnot(all(c("batch","qc_cluster",metrics) %in% names(calls)),
          !anyDuplicated(calls,by=c("batch","qc_cluster")))
required <- unique(cells[,.(batch,qc_cluster,skipped_metrics)])
calls <- calls[required,on=.(batch,qc_cluster)]
flags <- as.matrix(calls[,..metrics])
for (i in seq_len(nrow(flags))) {
  skipped <- strsplit(required$skipped_metrics[i],",",fixed=TRUE)[[1]]
  flags[i,metrics %in% skipped] <- "skip"
  if (!all(flags[i,!metrics %in% skipped] %in% c("normal","abnormal")))
    stop("Missing review for ",required$batch[i]," cluster ",required$qc_cluster[i])
}
good <- rowSums(flags=="normal")
bad <- rowSums(flags=="abnormal")
calls[, qc_initial := fcase(
  bad == 0L, "QC_High",
  good == 0L, "QC_Low",
  default = "QC_Doubt"
)]
cells[calls,on=.(batch,qc_cluster),qc_initial := i.qc_initial]
fwrite(cells,file.path(out,"initial.tsv.gz"),sep="\t",na="NA")
