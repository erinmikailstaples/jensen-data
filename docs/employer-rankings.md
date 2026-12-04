# Employer rankings: methodology and limitations

Script: `scripts/employers.py`. Alias map: `reference/employer_aliases.csv`. Denominators: `reference/headcounts.csv`.
Outputs: `analysis/employer_rankings.csv`, `analysis/employer_coverage.json`, `charts/employers_count.*`, `charts/employers_share.*`.

## Three measures (separate denominators)

| Measure | Definition | Denominator |
|---|---|---|
| **M1 count** | Public signer records classified as `current_employment` at employer X | none |
| **M2 share** | M1 ÷ all public signer records classified as `current_employment` with a parsed employer | `m2_denominator_current_employment_with_employer` in `employer_coverage.json` |
| **M3 per headcount** | M1 ÷ X's publicly reported workforce headcount | `m3_denominator_headcount`, with its as-of date, scope and source in the same row; `unavailable` when no comparable reliable figure exists |

## What these numbers are, and aren't
- **These are records, not people.** Every title is self-reported on standwithjensen.com and none is verified. We can't show that each record is a unique person, so we never report "unique employees".
- **M3 is not a participation rate.** Signers are self-selected and the public list is curated by the organizers, a subset of all signatures. A ratio like "x per 1,000 employees" describes the public list. It doesn't estimate how much of a workforce supports the letter.
- **A missing employer isn't zero support.** Many signers name no employer, and some employers are written in ways our alias map doesn't recognize. If an employer is missing from the ranking, that doesn't mean none of its staff signed.

## How each record is classified (`employment_status`)
The rules are applied in order and are fully rule-based, so you can audit them.

1. **Employer match.** We search the title for entries in the alias map. Matching is case-insensitive and respects word boundaries, and it includes Chinese names for Taiwanese firms.
   - If nothing matches, a fallback takes the last segment after a separator (`at`, `@`, `,`, `/`, `|`, ` - `, `of`, `for`). It skips role words, place names and generic words, and normalizes what remains. Employers found this way are marked `title_parse_unmapped`.
2. **Two or more different mapped employers** → `ambiguous_multiple_employers`. These records are excluded from M1 and M2.
3. **Title names NVIDIA with investor or shareholder wording** (for example "NVDA shareholder"), and the record isn't labeled current employee → `investor_or_shareholder_role`. These are excluded.
4. **Title has former, retired, ex- or previously** → `former_employment`. These are counted separately (`former_employment_records`), never in M1.
5. **Campaign label says `current_employee` but the title names another employer** → `ambiguous_label_conflict`. These are excluded. The campaign's label means NVIDIA employee, so the title and label contradict each other.
6. **Title names an employer** → `current_employment` at that employer.
7. **No employer in the title:**
   - Campaign label `current_employee` → `current_employment` at NVIDIA, marked `campaign_label_current_employee`. These records are shown separately in `m1_via_campaign_label_only`.
   - Campaign label `former_employee` → `former_employment` at NVIDIA.
   - Investor wording in the title → `investor_or_shareholder_role`.
   - Self-employed, stealth, student, retired, or none → `self_employed_student_retired_or_none`.
   - Empty title → `blank_title`.
   - Anything else → `unknown_employer`.

**We never infer employment from the campaign's `shareholder`, `supporter` or `partner` labels.** Those records count toward M1 only if their title names an employer.

## Coverage and exclusions
`employer_coverage.json` reports how many records ended up in each `employment_status`. Every category except `current_employment` is left out of M1 and M2. Records with no identifiable employer (`unknown_employer`, `blank_title`) are listed separately and not allocated to any employer.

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
- The fallback parser can pick up stray text. The minimum group size limits how much of that gets published.
- Abbreviations like "NV", "MS" and "ARM" are ambiguous, so we don't map them or map them only in context. Some true matches are missed as a result.
- Joke entries (for example "Dunder Mifflin") end up in the "Other" bucket.
- The public list's order and contents are controlled by the campaign, so this is a snapshot.
