# Employer rankings: methodology and limitations

Script: `scripts/employers.py`. Alias map: `reference/employer_aliases.csv`. Denominators: `reference/headcounts.csv`.
Outputs: `analysis/employer_rankings.csv`, `analysis/employer_status_summary.csv` (every record's bucket, incl. unassigned), `analysis/employer_coverage.json`, `charts/employers_count.*`, `charts/employers_share.*`.

## Three measures (separate denominators)

| Measure | Definition | Denominator |
|---|---|---|
| **M1 count** | Public signer records classified as `current_employment` at employer X | none |
| **M2 share** | M1 ÷ all public signer records classified as `current_employment` with a parsed employer | `m2_denominator_current_employment_with_employer` in `employer_coverage.json` |
| **M2b share of all public records** | M1 ÷ all 132,780 public signer records (every affiliation, incl. blank/unassigned) | `total_public_records` |
| **M3 per headcount** | M1 ÷ X's publicly reported workforce headcount | `m3_denominator_headcount`, with its as-of date, scope and source in the same row; `unavailable` when no comparable reliable figure exists |

## What these numbers are, and aren't
- **These are records, not people.** Every title is self-reported on standwithjensen.com and none is verified. We can't show that each record is a unique person, so we never report "unique employees".
- **M3 is not a participation rate.** Signers are self-selected and the public list is curated by the organizers, a subset of all signatures. A ratio like "x per 1,000 employees" describes the public list. It doesn't estimate how much of a workforce supports the letter.
- **A missing employer isn't zero support.** Many signers name no employer, and some employers are written in ways our alias map doesn't recognize. If an employer is missing from the ranking, that doesn't mean none of its staff signed.

## How each record is classified (`employment_status`)
The rules are applied in order and are fully rule-based, so you can audit them.

1. **Employer match.** We search the title for entries in the alias map. Matching is case-insensitive and respects word boundaries, and it includes Chinese names for Taiwanese firms. **Only alias-mapped employers are ranked.**
   - If nothing matches, a fallback takes the last segment after a separator (`at`, `@`, `,`, `/`, `|`, ` - `, `of`, `for`). It skips role words, place names and generic words. That text is **not ranked**: it goes to the unassigned bucket `unmapped_employer_text` (or `former_unmapped_employer_text`). On the full data, this fallback produced names like "gmail.com", "Earth", "share holder" and city names, so treating it as an employer would mislead. Clear employers seen 5 or more times in the fallback were reviewed by hand and added to the alias map.
1b. **Student wording** (student, PhD candidate, 學生) → `student`, even if a university is named. These records are not counted as employment.
2. **Two or more different mapped employers** → `ambiguous_multiple_employers`. These records are excluded from M1 and M2.
3. **Title names NVIDIA with investor or shareholder wording** (for example "NVDA shareholder"), and the record isn't labeled current employee → `investor_or_shareholder_role`. These are excluded.
4. **Title has former, retired, ex- or previously** → `former_employment`. These are counted separately (`former_employment_records`), never in M1.
5. **Campaign label says `current_employee` but the title names another employer** → `ambiguous_label_conflict`. These are excluded. The campaign's label means NVIDIA employee, so the title and label contradict each other.
6. **Title names an employer** → `current_employment` at that employer.
7. **No employer in the title:**
   - Campaign label `current_employee` → `current_employment` at NVIDIA, marked `campaign_label_current_employee`. These records are shown separately in `m1_via_campaign_label_only`.
   - Campaign label `former_employee` → `former_employment` at NVIDIA.
   - Investor wording in the title → `investor_or_shareholder_role`.
   - Self-employed, stealth, retired, or none → `self_employed_student_retired_or_none`.
   - Empty title → `blank_title`.
   - Anything else → `unknown_employer`.

**We never infer employment from the campaign's `shareholder`, `supporter` or `partner` labels.** Those records count toward M1 only if their title names an employer.

## Coverage and exclusions
`employer_coverage.json` reports how many records ended up in each `employment_status`. Every category except `current_employment` is left out of M1 and M2. Unassigned buckets (`blank_title`, `unknown_employer`, `unmapped_employer_text`, `former_unmapped_employer_text`) are kept as separate rows in `employer_status_summary.csv` and and not allocated to any employer.

## Privacy
- **Minimum group size of 5.** Employers with fewer than 5 records are merged into one row, "Other employers (N employers with <5 records each)". Very small employers could otherwise identify the private individuals behind them.
- **Employer-level totals only.** Private individuals appear only inside employer totals; we never publish a list of names per employer.
- **Contact details are redacted.** Titles that look like they contain an email address, domain or phone number are counted (`titles_with_contact_like_text`) and redacted from any record-level output.

## Headcount denominators (M3)
`reference/headcounts.csv` records each employer's figure along with:
- the date it applies to and the source document
- its geographic scope (global or a single country)
- its entity scope (consolidated parent, subsidiary or segment)
- its basis (for example full-time staff)
- how reliable it is
- a `mismatch_flag`

Flagged mismatches include:
- **Scope:** for example, Alphabet's headcount used for "Google", or Amazon's headcount including warehouse staff.
- **Time:** the headcount comes from fiscal-year filings while the signatures were collected Nov–Dec 2026.

Private companies without a reliable figure are left `unavailable`.

## Known limitations
- The alias map is hand-built and biased toward large tech and semiconductor companies, so smaller employers mostly come through the fallback parser.
- About 14.5k records name org-like text that isn't in the alias map. They are unassigned, not ranked, so smaller real employers are under-counted.
- Abbreviations like "NV", "MS", "GM" (usually "general manager", not General Motors) and "ARM" are ambiguous, so we don't map them or map them only in context. Some true matches are missed as a result.
- Joke entries (for example "Dunder Mifflin") end up in the "Other" bucket.
- The public list's order and contents are controlled by the campaign, so this is a snapshot.

## Results (full public list, scraped 2026-12-04, 132,780 records)
Source file: coordinator scrape `signers-public-2026-12-04.json`, pages 1–1329, no missing pages, sha256 `79d914a7…d7d9c0`.

| Bucket | Records | Share of all public |
|---|---|---|
| `unknown_employer` | 79,870 | 60.2% |
| `investor_or_shareholder_role` | 14,823 | 11.2% |
| `unmapped_employer_text` | 14,499 | 10.9% |
| `current_employment` | 10,226 | 7.7% |
| `self_employed_student_retired_or_none` | 4,978 | 3.7% |
| `student` | 3,958 | 3.0% |
| `blank_title` | 3,171 | 2.4% |
| `former_employment` | 1,001 | 0.8% |
| `former_unmapped_employer_text` | 203 | 0.2% |
| `ambiguous_label_conflict` | 35 | 0.0% |
| `ambiguous_multiple_employers` | 16 | 0.0% |

Top 10 by M1 (M2 = share of the ranked current-employment records; M2b = share of all public records):

| Rank | Employer | M1 | via campaign label only | M2 | M2b | Former records |
|---|---|---|---|---|---|---|
| 1 | NVIDIA | 6,175 | 3920 | 60.4% | 4.65% | 907 |
| 2 | TSMC | 480 | 0 | 4.7% | 0.36% | 8 |
| 3 | Amazon | 254 | 0 | 2.5% | 0.19% | 4 |
| 4 | Google (Alphabet) | 251 | 0 | 2.5% | 0.19% | 6 |
| 5 | Meta | 194 | 0 | 1.9% | 0.15% | 2 |
| 6 | Microsoft | 190 | 0 | 1.9% | 0.14% | 12 |
| 7 | MediaTek | 138 | 0 | 1.4% | 0.10% | 0 |
| 8 | Apple | 133 | 0 | 1.3% | 0.10% | 0 |
| 9 | ByteDance | 87 | 0 | 0.9% | 0.07% | 1 |
| 10 | Micron | 84 | 0 | 0.8% | 0.06% | 0 |

**How to read NVIDIA's number.** Of NVIDIA's 6,175 records, 3,920 are counted only because the campaign labeled them `current_employee` and the title names no employer. The rest name NVIDIA in the title. The public list has 5,343 records labeled `current_employee`, against the campaign's own claim of 10,346 current employees across all 206,610 signatures, public and non-public. These are not verified employees.

**Non-NVIDIA employers.** The rest of the ranking is mostly NVIDIA's supply chain and customers: TSMC, MediaTek, Micron, Wistron, Foxconn and Quanta, plus the hyperscalers Amazon, Google, Meta and Microsoft. That reflects who chose to name an employer. It is not evidence that those companies endorse the letter.
