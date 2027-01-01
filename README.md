# Say it with your chest: data and methods

A data repository for an independent open-data and protest-art journalism project
about the [Stand with Jensen petition](https://standwithjensen.com/), public
institutional relationships, and public discussion around it.

**This project is independent and is not affiliated with NVIDIA, the petition,
its organizers, or any counter-survey.** Inclusion in a dataset is not an
endorsement, proof of identity, or evidence of wrongdoing.

## Status

This snapshot includes the static data story, a reproducible SQLite research
database, and supporting research. Private social records and signer match
tables are not part of the release. S.6088 remains **REPORTED / unresolved**
pending the January 2 update.
Source documents are listed in [the source register](sources/README.md); an entry
does not mean its contents have been independently verified.

The project's proposed timeline and numerical observations are research inputs,
not established findings. Read the [methodology](METHODOLOGY.md),
[ethics and corrections policy](ETHICS.md), and
[data dictionary](DATA_DICTIONARY.md) before interpreting or contributing data.

## Layout

| Location | Purpose |
| --- | --- |
| [Raw collection guide](data/RAW_COLLECTION.md) | Local, unmodified response archives; ignored by Git |
| `data/restricted/` | Ignored local working tables; never a public release location |
| [data/processed/](data/processed/README.md) | Privacy-reviewed datasets and evidence tables |
| [sources/](sources/README.md) | Public primary documents and source register |
| [scripts/](scripts/README.md) | Collection and transformation code as it becomes available |
| [charts/](charts/README.md) | Reviewed visualizations with reproducible inputs |
| [CHANGELOG.md](CHANGELOG.md) | Dated collection and publication history |
| [site/](site/README.md) | Static story, methodology, data downloads, and verification |
| [db/](#database) | SQLite and checksum-pinned research inputs |
| [Social findings](docs/research/social_findings.md) | Narrative, coverage limits, and aggregate charts |

## Database

`db/jensen.db` contains the regulation gap scorecard, watch calendar, public
senator statements and Congressional Record speeches, institutional aggregates,
and private social engagement aggregates. Rebuild and validate locally:

```sh
(cd db/source && shasum -a 256 -c SHA256SUMS)
python3 scripts/build_db.py
python3 scripts/check_publication.py  # scans only the Git index, not local caches
```

See [the publication data dictionary](DATA_DICTIONARY.md#publication-database)
for the SQLite tables and suppression rules. In particular, aggregate campaign
money is contextual and is not evidence of influence or motive.

## Source endpoints

- `GET https://standwithjensen.com/api/signatures?page=N`: public, unauthenticated
  JSON, 100 records per page; robots.txt says `Allow: /`. Fields: `id, name, title,
  affiliation, testimonial, photoUrl, createdAt`. **Titles and affiliations are
  self-reported and unverified.** List order is set by the organizers, not by time.
- `GET https://standwithjensen.com/api/campaign`: campaign totals (on 2026-12-04:
  206,610 total and 132,780 public, as reported by the endpoint).

## Current pipeline

| Script | What it does | Current output |
| --- | --- | --- |
| `scripts/scrape.py` | Sequential, resumable pagination at about 1 req/s; one JSON file per page plus scrape metadata | `raw/` (ignored) |
| `scripts/clean.py` | Builds signer table with rule-based derived columns | `signees.csv` (ignored pending publication decision) |
| `scripts/crossref_lda.py` | Senate LDA filings for signer-linked organizations | `lda_filings.csv` |
| `scripts/employers.py`, `scripts/chart_employers.py` | Employer rankings and chart ([method](docs/employer-rankings.md)) | `analysis/` |

Run in order: `python3 scripts/scrape.py && python3 scripts/clean.py`.

These scripts currently write to the repository root rather than the
`data/raw/`, `data/restricted/`, and `data/processed/` layout above; output paths
should be reconciled before a release. Other material already in the repository:
[events timeline](data/events.csv), [NVIDIA ties for signer-led organizations](data/crossref/nvidia_ties.csv),
[employer aliases](reference/employer_aliases.csv), and notes on
[ownership](docs/ownership.md), [Megaspeed](docs/megaspeed.md),
[solutions research](docs/solutions-research.md), and the
[counter-survey](docs/counter-survey.md).

## Cite and reuse

Until releases exist, cite the repository by its full commit hash:

> Say it with your chest contributors. *Say it with your chest: data and methods*.
> erinmikailstaples/jensen-data. Commit `<full SHA>`. Accessed `<YYYY-MM-DD>`.
> https://github.com/erinmikailstaples/jensen-data

For data, also cite the snapshot ID, acquisition interval, dataset filename,
upstream source, and SHA-256 from the release manifest. Cite upstream primary
documents directly when supporting a claim. A repository update date is not a
collection date.

**License recommendation, not a license grant:** use CC BY 4.0 for original data
compilations and documentation, and MIT for original code, subject to the owner's
decision. No project license has been selected. Upstream documents, quoted posts,
and third-party content retain their respective rights; public availability does
not make them public domain or authorize blanket relicensing.

Report a factual error through a
[GitHub issue](https://github.com/erinmikailstaples/jensen-data/issues/new).
For removal or sensitive information, follow the private route in [ETHICS.md](ETHICS.md)
instead of publishing personal details in an issue.
