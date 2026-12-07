# 01 prepare ----
library(data.table)
samples <- fread("01_data_inclusion_and_preparation/cohort.tsv", colClasses = "character")
samples[, key := paste(dataset, sample_id, sep = "__")]
samples[, path := file.path("data/objects", paste0(key, ".qs"))]
stopifnot(!anyDuplicated(samples$key), all(samples$key == samples$sample.ID))

# Check input paths and save the sample list ----
missing <- samples[!file.exists(path), key]
if (length(missing)) stop("Missing prepared objects: ", paste(missing, collapse = ", "))
dir.create("work", showWarnings = FALSE)
fwrite(samples, "work/samples.tsv", sep = "\t")
