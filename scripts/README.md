# Reproducible scripts

No collection or transformation scripts have been delivered yet. Add the actual
producer scripts here, with runtime/dependencies and exact invocation, before
claiming a reproducible dataset release.

Collectors must implement the [collection protocol](../METHODOLOGY.md):
honest User-Agent, source-specific rate limits, bounded retries, explicit failures,
UTC acquisition metadata, exact-byte input hashes, and coverage accounting.
Transformers must implement the versioned codebook, preserve original inputs,
and enforce the [privacy boundary](../ETHICS.md).

Keep credentials out of code, arguments recorded in logs, and committed files.
Validate output schemas, row counts, foreign keys, and privacy exclusions before
writing reviewed files to `data/processed/`. Do not add a runnable command here
until its implementation and required inputs exist.
