# 05  inferCNV
suppressPackageStartupMessages({
  library(Matrix)
  library(data.table)
  library(infercnv)
  library(SeuratObject)
  library(qs)
})
options(scipen=100)
root <- normalizePath(".")
dir.create("work/cnv_pooled",recursive=TRUE,showWarnings=FALSE)
setwd("work/cnv_pooled")
refs <- fread(file.path(root,"05_cnv/reference_cells.tsv"))
stopifnot(nrow(refs)==800L,!anyDuplicated(refs$cell_id),nrow(unique(refs[,.(organ,role)]))==8L,
          all(table(refs$organ,refs$role)==100L),setequal(refs$role,c("ref_B","ref_Mast")))

# 01 Prepare reference and target matrices ----
atlas <- qread(file.path(root,"data/final.qs"))
x <- LayerData(atlas,assay="RNA",layer="counts")
md <- as.data.table(atlas[[]])
md[,cell_id:=colnames(atlas)]
cohort <- fread(file.path(root,"01_data_inclusion_and_preparation/cohort.tsv"),colClasses="character")
md[, batch := paste(dataset,sample_id,sep="__")]
md[, group := cohort$type[match(batch,cohort$sample.ID)]]
stopifnot(identical(md$cell_id,colnames(x)), !anyDuplicated(md$cell_id),
          !anyDuplicated(cohort$sample.ID), all(md$group %in% c("NEN","Normal")))
ref <- md[match(refs$cell_id,cell_id)]
stopifnot(identical(ref$cell_id,refs$cell_id),all(ref$organ==refs$organ),
          all(ref$celltype==ifelse(refs$role=="ref_B","B cell","Mast cell")))
ref[,role:=refs$role]
ne <- md[celltype=="Neuroendocrine cell"]
stopifnot(setequal(ne$group,c("NEN","Normal")),!any(ne$cell_id %in% ref$cell_id))
fwrite(ne[,.(cells=.N),by=group],"group_counts.tsv",sep="\t")

# GRCh38 autosomal gene order from GENCODE v38.
gtf <- normalizePath(file.path(root,"data/gencode.v38.annotation.gtf.gz"),mustWork=TRUE)
cmd <- paste("gzip -dc",shQuote(gtf),"| awk -F'\t' '$3==\"gene\"'")
g <- fread(cmd=cmd,header=FALSE,sep="\t",quote="",select=c(1,4,5,9),
           col.names=c("chr","start","end","attr"))
g <- g[grepl("^chr([1-9]|1[0-9]|2[0-2])$",chr)]
g[,id:=sub('[.].*$','',sub('.*gene_id "([^"]+)".*','\\1',attr))]
g <- g[id %in% rownames(x)]
g <- g[!duplicated(id) & !duplicated(id,fromLast=TRUE)]
g <- g[order(as.integer(sub("chr","",chr)),start,end,id),.(id,chr,start,end)]
stopifnot(uniqueN(g$chr)==22L)
fwrite(g,"genes.tsv",sep="\t",col.names=FALSE)
# 02 Fit all NE cells in each group against the same 800 reference cells ----
stopifnot(as.character(packageVersion("infercnv"))=="1.23.0")
for (group_name in c("Normal","NEN")) {
  set.seed(20261119)
  targets <- ne[group==group_name,cell_id]
  ids <- c(ref$cell_id,targets)
  labels <- data.table(cell_id=ids,role=c(ref$role,rep("NE",length(targets))))
  out <- file.path(group_name,"checkpoints")
  dir.create(out,recursive=TRUE,showWarnings=FALSE)
  a <- file.path(group_name,"annotations.tsv")
  fwrite(labels,a,sep="\t",col.names=FALSE)
  obj <- infercnv::CreateInfercnvObject(
    raw_counts_matrix=x[g$id,ids,drop=FALSE], annotations_file=a, gene_order_file="genes.tsv",
    ref_group_names=c("ref_B","ref_Mast"), min_max_counts_per_cell=c(1,Inf),
    chr_exclude=c("chrX","chrY","chrM"))
  stopifnot(setequal(colnames(obj@expr.data),ids))
  fit=infercnv::run(obj,out_dir=out,cutoff=0.1,min_cells_per_gene=3L,window_length=101L,smooth_method="pyramidinal",
   ref_subtract_use_mean_bounds=TRUE,cluster_by_groups=TRUE,cluster_references=TRUE,hclust_method="ward.D2",analysis_mode="samples",
   denoise=TRUE,sd_amplifier=1.5,noise_filter=NA,HMM=TRUE,HMM_type="i6",num_threads=2L,plot_steps=FALSE,no_prelim_plot=TRUE,
   output_format="png",useRaster=TRUE,save_rds=TRUE,save_final_rds=TRUE,resume_mode=FALSE,up_to_step=16L)

  # 03 Export one pooled profile per group ----
  observed <- colnames(fit@expr.data)[fit@observation_grouped_cell_indices$NE]
  stopifnot(setequal(observed,targets))
  infercnv::plot_cnv(fit,out_dir=group_name,title=group_name,obs_title="NE",
                     ref_title="References",output_filename=paste0("all_",group_name),
                     output_format="pdf",png_res=300,useRaster=TRUE,x.center=1,
                     x.range=c(.8,1.2),cluster_by_groups=TRUE)
  rm(obj,fit)
  invisible(gc())
}
setwd(root)
