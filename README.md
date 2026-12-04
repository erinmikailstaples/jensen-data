# jensen-data

An open-data project on the **Stand with Jensen** petition ([standwithjensen.com](https://standwithjensen.com/)), an open letter asking NVIDIA's board to reinstate Jensen Huang after he resigned on Nov 12, 2026 (he was reinstated Nov 23, 2026). The style is inspired by [Data Vandals](https://datavandals.com) and [The Pudding](https://pudding.cool).

> **Status: work in progress.** The scrape is running and the dataset and findings are coming soon.

## Source
- `GET https://standwithjensen.com/api/signatures?page=N` is public, unauthenticated JSON with 100 records per page. robots.txt says `Allow: /`.
- `GET https://standwithjensen.com/api/campaign` returns the campaign totals (on 2026-12-04: 206,610 total and 132,780 public).
- Fields: `id, name, title, affiliation, testimonial, photoUrl, createdAt`. **Titles and affiliations are self-reported and unverified.** The public list is ordered by the organizers, not chronologically.

## Pipeline
| Script | What it does |
|---|---|
| `scripts/scrape.py` | Polite (one request at a time, about 1 req/s), resumable pagination. Saves one JSON file per page plus scrape metadata for provenance. |
| `scripts/clean.py` | Builds `signees.csv` from the raw pages and derives `org_extracted`, `role_level`, `entity_type`, `testimonial_frame`, `has_policy_tie`, and `quality_flags`. All rules are keyword-based and auditable. |
| `scripts/crossref_lda.py` | Pulls Senate LDA lobbying filings (lda.gov API, 2025–26) for signer-linked organizations and flags AI, chip, export-control, and China issue text. |

Run them in order: `python3 scripts/scrape.py && python3 scripts/clean.py`.

## Ethics
- Most signers are private individuals. They are analyzed **only in aggregate** and never cross-referenced against donation, lobbying, or other records.
- Cross-referencing is limited to organizations and clearly public figures (executives, officials, prominent investors), and every claim is backed by a source link.
- Famous names are flagged as *unverified* until the person has confirmed signing in public. Spam or junk entries are flagged, not deleted.
- No contact details are collected (the API doesn't expose any).
- The petition, and our [counter-survey](docs/counter-survey.md), are self-selected samples. Neither one represents "the public."

## Coming next
- The `signees.csv` dataset and data dictionary
- `findings.md`, an exploratory memo
- Charts
- `events.csv`, a timeline of the petition, the reinstatement, the Senate hearings, and export-control policy
