#!/usr/bin/env Rscript
# R sandbox runner using Plumber

library(plumber)

TIMEOUT_SECONDS <- 30L
MAX_OUTPUT_CHARS <- 65536L

#* @post /run
#* @param code:str R code to execute
#* @param stdin:str Input to supply via textConnection
function(code = "", stdin = "") {
  tmp <- tempfile(fileext = ".R")

  # If stdin is provided, prepend a textConnection assignment so the R code can
  # call readLines(con) or scan(con, ...) to read input.
  if (nchar(stdin) > 0) {
    stdin_lines <- strsplit(stdin, "\n", fixed = TRUE)[[1]]
    con_setup <- paste0(
      'con <- textConnection(', deparse(stdin_lines), ')\n',
      'on.exit(close(con), add = TRUE)\n'
    )
    writeLines(c(con_setup, code), tmp)
  } else {
    writeLines(code, tmp)
  }

  start_time <- proc.time()[["elapsed"]]

  tryCatch({
    # Capture output
    output <- character(0)
    msgs <- character(0)

    withCallingHandlers(
      {
        output <- capture.output(
          source(tmp, local = TRUE, echo = FALSE),
          type = "output"
        )
      },
      message = function(m) {
        msgs <<- c(msgs, conditionMessage(m))
        invokeRestart("muffleMessage")
      }
    )

    elapsed_ms <- as.integer((proc.time()[["elapsed"]] - start_time) * 1000)
    stdout_text <- paste(output, collapse = "\n")
    stderr_text <- paste(msgs, collapse = "")

    list(
      stdout = substr(stdout_text, 1, MAX_OUTPUT_CHARS),
      stderr = substr(stderr_text, 1, MAX_OUTPUT_CHARS),
      exit_code = 0L,
      duration_ms = elapsed_ms,
      timed_out = FALSE
    )
  },
  error = function(e) {
    elapsed_ms <- as.integer((proc.time()[["elapsed"]] - start_time) * 1000)
    list(
      stdout = "",
      stderr = conditionMessage(e),
      exit_code = 1L,
      duration_ms = elapsed_ms,
      timed_out = FALSE
    )
  },
  finally = {
    if (file.exists(tmp)) file.remove(tmp)
  })
}

#* @get /health
function() {
  list(status = "ok")
}

