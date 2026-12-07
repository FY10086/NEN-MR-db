# 03 integration
suppressPackageStartupMessages({
  library(Seurat)
  library(harmony)
  library(qs)
  library(data.table)
})
out <- "work/integration"
dir.create(out,recursive=TRUE,showWarnings=FALSE)

# 01 Intersect features after sample QC ----
samples <- fread("work/samples.tsv",colClasses="character")
qc <- fread("work/qc/initial.tsv.gz")
stopifnot(!anyDuplicated(qc$cell_id),all(qc$batch %in% samples$key))
# Preserve sample-level QC before restricting the RNA count matrix.
shared <- Reduce(intersect,lapply(samples$path,function(path) rownames(qread(path)[["RNA"]])))
stopifnot(length(shared)>0)
blocks <- vector("list", nrow(samples))
for (i in seq_len(nrow(samples))) {
  key_i <- samples$key[i]
  keep <- qc[batch==key_i,cell_id]
  if (!length(keep)) next
  obj <- qread(samples$path[i])
  blocks[[i]] <- LayerData(obj,assay="RNA",layer="counts")[shared,keep,drop=FALSE]
}
counts <- do.call(cbind,Filter(Negate(is.null),blocks))
stopifnot(setequal(colnames(counts),qc$cell_id))
md <- qc[match(colnames(counts),cell_id)]
md[, c("nCount_RNA","nFeature_RNA") := NULL]
sample_order <- match(md$batch,samples$key)
for (field in c("dataset","sample_id","donor_id","type")) {
  md[, (field) := samples[[field]][sample_order]]
}
md[, tissue_origin := type]
annotation <- as.data.frame(md)
rownames(annotation) <- md$cell_id
obj <- CreateSeuratObject(counts,project="NEN",meta.data=annotation,min.cells=3L)
rm(blocks,counts)
h <- fread("data/hgnc_complete_set.txt",select=c("status","symbol","ensembl_gene_id"))
h <- h[status=="Approved"]
feature <- data.frame(gene_symbol=h$symbol[match(rownames(obj),h$ensembl_gene_id)],row.names=rownames(obj))
obj[["RNA"]] <- AddMetaData(obj[["RNA"]],feature)
batch <- paste(obj$dataset,obj$sample_id,sep="__")
ids <- colnames(obj)

# 02 Normalize expression and integrate samples with Harmony ----
seed <- 42L
dims <- 1:30
set.seed(seed)
meta <- data.table(cell_id = ids, dataset = obj$dataset, sample_id = obj$sample_id,
                   organ = obj$organ, tissue_origin = obj$tissue_origin)
obj <- NormalizeData(obj, normalization.method = "LogNormalize", scale.factor = 10000)
hvg_target <- 3000L
obj <- FindVariableFeatures(obj, selection.method = "vst", nfeatures = hvg_target)
obj <- ScaleData(obj, features = VariableFeatures(obj))
obj <- RunPCA(obj, features = VariableFeatures(obj), npcs = 50, seed.use = seed)
obj$integration_sample <- batch
obj <- RunHarmony(obj, group.by.vars = "integration_sample", reduction.use = "pca",
                  dims.use = dims, project.dim = FALSE)
obj$integration_sample <- NULL

# 03 Compute matched embeddings and cluster in Harmony space ----
for (rep in c("pca", "harmony")) {
  obj <- RunUMAP(obj, reduction = rep, dims = dims, seed.use = seed,
                 reduction.name = paste0("umap.", rep), reduction.key = paste0(toupper(rep), "UMAP_"))
}
obj <- FindNeighbors(obj, reduction = "harmony", dims = dims)
# Keep this single working partition in the Seurat identities and the review table.
obj <- FindClusters(obj, resolution = 1, random.seed = seed, cluster.name = "seurat_clusters")

# One over-clustering pass for the review example.
parent <- Idents(obj)
labels <- setNames(as.character(parent),colnames(obj))
for (k in names(which(table(parent)>50L))) {
  Idents(obj) <- parent
  obj <- FindSubCluster(obj,cluster=k,graph.name="RNA_snn",
                        subcluster.name="subcluster",resolution=0.4)
  cells <- colnames(obj)[parent==k]
  labels[cells] <- as.character(obj$subcluster[match(cells,colnames(obj))])
}
obj$review_cluster <- labels
Idents(obj) <- "review_cluster"
qsave(obj,file.path(out,"integrated.qs"))

# 04 Export paired scIB inputs from archived embeddings and final labels ----
dir.create("work/scib",recursive=TRUE,showWarnings=FALSE)
p <- paste0("pca_",1:30)
h <- paste0("harmony_",1:30)
md <- fread("data/scib/obs.tsv",
            select=c("index","dataset","sample_id","organ","lineage","celltype"))
setnames(md,"index","cell_id")
md[, batch := paste(dataset,sample_id,sep="__")]
cohort <- fread("01_data_inclusion_and_preparation/cohort.tsv",colClasses="character")
md[, tissue_origin := cohort$type[match(batch,cohort$sample.ID)]]
stopifnot(all(md$tissue_origin %in% c("NEN","Normal")))
pca <- fread("data/scib/benchmark_input.tsv.gz",select=c("cell_id","dataset","sample_id","organ",p))
bundle <- qread("data/scib/sample_harmony_umap_model.qs")
H <- Embeddings(bundle$harmony)[,1:30,drop=FALSE]
stopifnot(!anyDuplicated(md$cell_id), !anyDuplicated(pca$cell_id),
          !anyDuplicated(rownames(H)), identical(rownames(H),bundle$training_cell_ids))


md[, paired := cell_id %in% rownames(H) & cell_id %in% pca$cell_id]
fwrite(md[,.N,by=.(organ,dataset,sample_id,paired)],"work/scib/sample_coverage.tsv",sep="\t")
z <- md[paired==TRUE]
pc <- pca[match(z$cell_id,cell_id)]
for (field in c("cell_id","dataset","sample_id","organ")) {
  stopifnot(identical(z[[field]],pc[[field]]))
}
H <- H[z$cell_id,,drop=FALSE]
colnames(H) <- h
tbl <- cbind(z,pc[,..p],as.data.table(H))
fwrite(tbl,"work/scib/paired_input.tsv.gz",sep="\t")
fwrite(z[,.(cell_id,lineage)],"work/scib/labels.tsv.gz",sep="\t")
print(md[,.(cells=.N,samples=uniqueN(batch)),by=paired])
