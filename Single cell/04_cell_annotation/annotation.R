# 04 Annotation
suppressPackageStartupMessages({
  library(Seurat)
  library(data.table)
  library(Matrix)
  library(qs)
})

# 01 Load cluster identities and expression ----
out <- "work/evidence"
dir.create(out,recursive=TRUE,showWarnings=FALSE)
obj <- qread("work/integration/integrated.qs")
Idents(obj) <- "review_cluster"
set.seed(42)
groups <- droplevels(Idents(obj))
Idents(obj) <- groups
cohort <- fread("01_data_inclusion_and_preparation/cohort.tsv",colClasses="character")
batch <- paste(obj$dataset,obj$sample_id,sep="__")
origin <- cohort$type[match(batch,cohort$sample.ID)]
stopifnot(all(origin %in% c("NEN","Normal")))
cells <- data.table(cell_id = colnames(obj), organ = obj$organ, dataset = obj$dataset,
  sample_id = obj$sample_id, tissue_origin = origin, cluster = as.character(groups))
fwrite(cells, file.path(out, "cluster_cells.tsv.gz"), sep = "\t")
fwrite(cells[, .N, by = .(cluster, organ, tissue_origin, dataset, sample_id)],
       file.path(out, "cluster_composition.tsv"), sep = "\t")
counts <- LayerData(obj, assay = "RNA", layer = "counts")
stopifnot(identical(colnames(counts), cells$cell_id))
design <- sparseMatrix(i = seq_along(groups), j = as.integer(groups), x = 1,
                       dimnames = list(NULL, levels(groups)))
weights <- design %*% Diagonal(x = 1/as.numeric(table(groups)))
colnames(weights) <- levels(groups)
means <- as.matrix(counts %*% weights)
feature <- obj[["RNA"]][[]]
symbols <- feature$gene_symbol[match(rownames(counts), rownames(feature))]
g <- data.table(gene_id = rownames(counts), symbol = symbols, mean_count = rowMeans(means),
                gini = apply(means, 1, ineq::Gini))

# 02 Fit the Gini relationship and standardize residuals ----
mu <- g$mean_count
gini <- g$gini
x <- log10(mu + 1e-8)
use <- mu > 1e-6 & is.finite(gini) & gini > 0
stopifnot(sum(use) >= 5L)
fit_data <- data.frame(gini = gini[use], log_mean = x[use])
legacy <- tryCatch(suppressWarnings(nls(gini ~ d + a / (1 + exp(c * (log_mean - log_b))),
  data = fit_data, start = list(a = .7, log_b = median(x[use]), c = -1, d = .2),
  control = nls.control(maxiter = 500, warnOnly = TRUE))), error = function(e) NULL)
if (!is.null(legacy) && isTRUE(legacy$convInfo$isConv)) {
  predicted <- structure(as.numeric(predict(legacy, data.frame(log_mean=x))), solver="Version1 nls")
} else {
  start <- c(median(gini[use & x <= quantile(x[use], .25)]),
             median(gini[use & x >= quantile(x[use], .75)]), median(x[use]), 0)
  fit <- optim(start, function(b) {
    fitted <- b[1] + (b[2] - b[1]) * plogis((x[use] - b[3]) * exp(b[4]))
    sum((gini[use] - fitted)^2)
  },
               method = "L-BFGS-B", lower = c(0, 0, min(x[use]), -6),
               upper = c(1, 1, max(x[use]), 6), control = list(maxit = 1000))
  if (fit$convergence != 0) stop("Hill fit did not converge: ", fit$message)
  b <- fit$par
  predicted <- structure(b[1] + (b[2] - b[1]) * plogis((x - b[3]) * exp(b[4])),
                         solver="bounded Hill retry")
}
writeLines(attr(predicted, "solver"), file.path(out, "hill_solver.txt"))
g[, fitted := as.numeric(predicted)]
# Version1 implementation uses residual / SD(residual).
g[, residual := gini - fitted]
g[, z := residual/sd(residual[is.finite(residual)])]
g[, selected := is.finite(z) & z > 1.96]
fwrite(g, file.path(out, "gini_hill.tsv.gz"), sep = "\t")

# 03 Binarize cluster detection fractions with Otsu thresholds ----
genes <- g[selected==TRUE,gene_id]
stopifnot(length(genes)>0)
pct <- as.matrix((counts[genes,,drop=FALSE]>0) %*% weights)
cig <- pct[g[selected == TRUE, gene_id], , drop = FALSE]
binary <- matrix(FALSE, nrow(cig), ncol(cig), dimnames = dimnames(cig))
for (i in seq_len(nrow(cig))) {
  values <- cig[i, ]
  if (length(unique(values)) <= 1L) next
  # Match the Version1 histogram and first maximum of between-class variance.
  h <- hist(values, breaks = 256, plot = FALSE)
  n <- cumsum(h$counts)
  left <- cumsum(h$counts * h$mids)
  right_n <- sum(h$counts) - n
  valid <- n > 0 & right_n > 0
  if (any(valid)) {
    contrast <- left[valid]/n[valid] - (sum(h$counts * h$mids) - left[valid])/right_n[valid]
    threshold <- h$mids[valid][which.max(n[valid] * right_n[valid] * contrast^2)]
    binary[i, ] <- values > threshold
  }
}
fwrite(as.data.table(binary, keep.rownames = "gene_id"), file.path(out,"cig_otsu.tsv.gz"), sep = "\t")

# 04 Compare clusters by optimal transport ----
coords <- Embeddings(obj, "harmony")
stopifnot(identical(rownames(coords), cells$cell_id))
coords <- coords[,1:30,drop=FALSE]
set.seed(42)
clouds <- lapply(split(seq_len(nrow(coords)), groups), function(i) {
  if (length(i) > 300L) i <- i[sample.int(length(i), 300L)]
  transport::wpp(coordinates = coords[i, , drop = FALSE], mass = rep(1/length(i), length(i)))
})
distances <- matrix(0, length(clouds), length(clouds), dimnames = list(names(clouds),names(clouds)))
rows <- parallel::mclapply(seq_along(clouds),function(i) vapply(seq_len(i-1L),function(j) transport::wasserstein(clouds[[i]],clouds[[j]],p=1),numeric(1)),mc.cores=6L)
for(i in seq_along(rows)){j<-seq_len(i-1L);stopifnot(length(rows[[i]])==length(j));distances[i,j]<-distances[j,i]<-rows[[i]]}
ot <- list(distance = distances, tree = hclust(as.dist(distances), method = "ward.D2"))
saveRDS(ot, file.path(out, "cluster_ot_tree.rds"))

# 05 Summarize QC profiles and test markers ----
sheet <- cells[, .(cells = .N, samples = uniqueN(paste(dataset, sample_id))), by = cluster]
qc_cols <- intersect(c("pct_mito","pct_hb",
                       "pct_ribo","pct_rbc","scDblFinder_score","decontX_contamination"), names(obj[[]]))
stats <- sheet[,.(cluster)]
if (length(qc_cols)) {
  qc <- as.data.table(obj[[]])[, ..qc_cols]
  qc[, cluster := as.character(groups)]
  stats <- qc[, lapply(.SD, function(x) if (any(is.finite(x))) as.numeric(median(x[is.finite(x)])) else NA_real_),
              by = cluster, .SDcols = qc_cols]
  fwrite(stats, file.path(out, "cluster_qc_medians.tsv"), sep = "\t", na = "NA")
}

keys <- levels(groups)
dedir <- file.path(out,"DE");dir.create(dedir)
pieces <- parallel::mclapply(keys, function(k) {
  de <- as.data.table(FindMarkers(obj,ident.1=k,assay="RNA",slot="data",only.pos=TRUE,
    test.use="wilcox",logfc.threshold=.25,min.pct=.01,random.seed=42,verbose=FALSE),keep.rownames="gene")
  if (!nrow(de)) de <- data.table(gene=character(),p_val=numeric(),p_val_adj=numeric(),avg_log2FC=numeric())
  de <- de[p_val < .01]
  de[,cluster:=rep(k,.N)]; de[,symbol:=g$symbol[match(gene,g$gene_id)]]
  fwrite(de,file.path(dedir,paste0("cluster_",k,".tsv")),sep="\t")
  cat("Completed DE ",k,"\n");k
},mc.cores=7L,mc.preschedule=FALSE)
stopifnot(identical(unlist(pieces,use.names=FALSE),keys))
de <- rbindlist(lapply(keys,function(k) fread(file.path(dedir,paste0("cluster_",k,".tsv")),colClasses=c(cluster="character"))))

fwrite(de,file.path(out,"cluster_markers.tsv.gz"),sep="\t")

# 06 Compare evidence and illustrate review decisions ----
distances <- ot$distance
diag(distances) <- Inf
neighbor <- rownames(distances)[apply(distances,1,which.min)]
names(neighbor) <- rownames(distances)
sheet[, nearest_cluster := unname(neighbor[as.character(cluster)])]
cells[,initial:=obj$qc_initial]
initial <- cells[,.(initial_high=mean(initial=="QC_High")),by=cluster]
sheet <- merge(sheet,initial,by="cluster",sort=FALSE)
sheet[, cig_count := colSums(binary)[as.character(cluster)]]
sheet[, shared_cigs := vapply(seq_len(.N), function(i) {
  sum(binary[,cluster[i]] & binary[,nearest_cluster[i]])
},integer(1))]
top <- de[order(p_val_adj,-avg_log2FC),.(top_markers=paste(head(gene,10),collapse=", ")),by=cluster]
sheet <- merge(sheet,top,by="cluster",all.x=TRUE,sort=FALSE)
sheet <- merge(sheet,stats,by="cluster",all.x=TRUE,sort=FALSE)
fwrite(sheet,file.path(out,"review_evidence.tsv"),sep="\t")

# 07 Archived review of two subclusters within C36 ----
example <- data.table(
  cluster = c("36_0", "36_1"),
  cells = c(130L, 104L),
  median_doublet_score = c(0.1757183, 0.2359306),
  median_decontX = c(0.0631933, 0.0450238),
  active_cig_z = c("CD79A 3.49, MS4A1 3.26", "CLEC4C 4.12, LILRA4 4.45, IL3RA 2.92"),
  marker_evidence = c(
    "B-cell and myeloid programs differed between two regions",
    "Concordant plasmacytoid dendritic cell markers"),
  decision = c("Exclude", "Retain"),
  celltype = c(NA_character_, "DC")
)

fwrite(example,file.path(out,"C36_review_example.tsv"),sep="\t",na="NA")
