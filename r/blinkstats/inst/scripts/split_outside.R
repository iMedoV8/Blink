# Run from the project folder only if DMD access is refused.
args <- commandArgs(trailingOnly = TRUE)
input <- if (length(args)) args[1] else "~/blink-outside/uta_people.csv"
output <- "models/outside_split.csv"
if (file.exists(output)) stop("refusing to overwrite ", output, call. = FALSE)

people <- unique(utils::read.csv(input, colClasses = "character")$participant_code)
if (length(people) != 60L || anyNA(people) || any(!nzchar(people))) {
  stop("expected 60 distinct UTA-RLDD participant codes", call. = FALSE)
}
set.seed(2027)
split <- data.frame(participant_code = sample(people), role = rep(c("train", "test"), c(40, 20)))

# Publish the completed CSV without overwriting a split made by another invocation.
temp <- tempfile(tmpdir = dirname(output))
tryCatch({
  utils::write.csv(split, temp, row.names = FALSE)
  if (!file.link(temp, output)) stop("could not create ", output, call. = FALSE)
}, finally = unlink(temp))
