suppressPackageStartupMessages({
  library(ggplot2)
  library(arrow)
  library(jsonlite)
})

.scmr_emit <- function(obj) {
  cat(sprintf("##JOB_RESULT## %s\n", toJSON(obj, auto_unbox = TRUE, null = "null")))
  flush.console()
}

.scmr_read_data <- function(path) {
  if (grepl("\\.feather$", path, ignore.case = TRUE)) {
    as.data.frame(arrow::read_feather(path))
  } else if (grepl("\\.parquet$", path, ignore.case = TRUE)) {
    as.data.frame(arrow::read_parquet(path))
  } else {
    utils::read.csv(path, stringsAsFactors = FALSE)
  }
}

.scmr_run_job <- function(job) {
  script_path <- job$script_path
  data_path <- job$data_path
  job_args <- as.character(unlist(job$args))

  preloaded <- .scmr_read_data(data_path)

  local_env <- new.env(parent = globalenv())
  local_env$commandArgs <- function(trailingOnly = TRUE) job_args
  local_env$read.csv <- function(file, ...) preloaded

  sys.source(script_path, envir = local_env)
  invisible(NULL)
}

cat("##WORKER_READY##\n")
flush.console()

con <- file("stdin", "r", blocking = TRUE)
repeat {
  line <- tryCatch(readLines(con, n = 1, warn = FALSE), error = function(e) character(0))
  if (length(line) == 0) break
  line <- trimws(line)
  if (!nchar(line)) next

  parsed <- tryCatch(fromJSON(line, simplifyVector = FALSE), error = function(e) NULL)
  if (is.null(parsed)) {
    .scmr_emit(list(job_id = NA_character_, ok = FALSE, error = "invalid_job_json"))
    next
  }

  job_id <- if (!is.null(parsed$job_id)) as.character(parsed$job_id) else NA_character_
  result <- tryCatch(
    {
      .scmr_run_job(parsed)
      list(job_id = job_id, ok = TRUE)
    },
    error = function(e) list(job_id = job_id, ok = FALSE, error = conditionMessage(e))
  )
  .scmr_emit(result)
}
