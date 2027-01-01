# Data dictionary and proposed output contract

Except for the publication database section below, these are **proposed schemas**,
not collected records. Reconcile source fields
and producer outputs before release; document mappings and schema changes.
Do not create fabricated example people or empty CSVs that imply completed
collection.

## Publication database

| Table or view | Grain and interpretation |
| --- | --- |
| `regulation_gaps` | One row per oversight gap, with evidence, counter-evidence, and source URL |
| `next_watch` | One row per watch date and event; conditional dates do not imply enactment |
| `senators_statements` | One row per public statement; `nvidia_money_context` is not evidence of influence |
| `senate_floor_speeches` | One extracted public Congressional Record passage; a granule and speaker may have more than one |
| `v_senator_activity`, `v_senator_floor_join` | Statement counts and the floor-speech join by normalized senator name |
| `social_posts_private_daily` | Private post counts by platform, UTC date, stance, and primary frame; not an individual post table |
| `v_social_private_platform_totals` | Per-platform counts and engagement from publishable cells plus the suppressed remainder |
| `data_dictionary`, `build_validation`, `build_meta` | Table descriptions, pass/fail checks, and source checksums |

On aggregate social `cell` rows, `posts` is the group size and `likes`,
`reposts`, and `replies` are summed counts. Engagement is null for groups
with fewer than five posts or when the metric is unavailable. A
`suppressed_remainder` row holds combined engagement for those small groups
within a platform; its `covers_posts` is already counted in the cell rows and
must not be added to their `posts`. No post-level or signer-link table is shipped.

The remaining database tables load aggregate site, employer, and institutional
CSV data; use the `data_dictionary` table for their source paths.

## Shared conventions

CSV: UTF-8, header row, standard quoted-field escaping, one record per row.
Dates use ISO 8601; timestamps include UTC `Z`. Empty cells mean null/unknown,
not zero or false. Booleans are `true` / `false` / empty. Pipe-separated lists
are sorted, deduplicated values; document escaping if a value can contain `|`.
Source text with meaningful pipes should remain a quoted scalar, not a list.

`evidence_status` is `confirmed`, `hypothesis`, or `refuted`.
`match_status` is a distinct identity-link field: `confirmed` or `candidate`.
A confirmed match does not confirm every factual assertion in either record.
Stable project IDs are scoped to a snapshot unless a documented cross-snapshot
mapping exists. Do not publish IDs for private individuals.

All release tables carry `snapshot_id`. Source-derived rows additionally need
`source_url`, `retrieved_at`, and `provenance_id`, resolving to an archived input
or recorded manual observation in the restricted provenance log. Where URLs
could identify private people, omit the row from the public table.

## `signees.csv`

Restricted staging may contain all accessible records; **the public file contains
only reviewed public people and organizations**.

| Field | Meaning |
| --- | --- |
| `signer_id` | Project record key; not proof of distinct real-world identity |
| `source_record_id` | Original stable API ID if provided; otherwise null |
| `display_name` | Source-displayed name for an eligible public entity |
| `affiliation_raw`, `title_raw` | Self-reported text, not verified employment |
| `testimonial_raw` | Optional rights/privacy-reviewed text; never required for release |
| `org_extracted` | Explicit organization extracted from source text, otherwise null |
| `role_level` | `executive`, `founder`, `board`, `manager`, `individual_contributor`, `other`, `unknown` |
| `entity_type` | `person_public`, `person_private`, `organization`; private is staging-only |
| `identity_evidence_url` | Public evidence linking an eligible entity to this record; required for public naming |
| `quality_flags` | Such as `identity_unverified`, `possible_impersonation`, `affiliation_unverified`, `org_ambiguous`, `role_ambiguous`, `duplicate_candidate`, `frame_review_needed` |
| `testimonial_frame` | Multi-label codebook values, `other`, or `missing`; see methodology |
| `classification_version` | Version of organization, role, and frame rules actually applied |
| `has_policy_tie` | Tri-state result of a scoped institutional check, not inferred from testimonial keywords |
| `policy_check_scope` | Query/period/check reference supporting false or explaining unknown |
| `policy_evidence_ids` | IDs of confirmed relationship evidence supporting true |
| `source_position` | Optional original page/position; not signing time or importance |
| `signed_at` | Only if the API supplies a timestamp with verified meaning/timezone |

For overlapping roles use `founder`, then `executive`, then `board`, then
`manager`, then `individual_contributor`; use `other` for an explicit role outside
the codebook, `unknown` for missing/unclear text. This is a declared coding
convention, not a seniority ranking; retain original titles.

## `private_signer_aggregates.csv`

Only reviewed, coarsened groups: `snapshot_id`, `group_dimension`,
`group_value`, `count`, `denominator`, `suppressed`, `suppression_reason`,
`classification_version`. Suppressed counts are null, not zero. Do not include
names, handles, source row IDs, exact times, or fine-grained combinations.
Denominators and complementary cells must not undo suppression.

## `events.csv` and `claims.csv`

`events.csv`: `event_id`, `snapshot_id`, `event_date`, optional `event_at`,
`event_label`, `claim_id`, `evidence_status`, `source_url`, `source_locator`,
`retrieved_at`, `provenance_id`. Leave time null when only a date is known.

`claims.csv` (append-only versions): `claim_id`, `claim_version`, `snapshot_id`,
`claim_text`, `evidence_status`, `source_url`, `source_locator`,
`evidence_excerpt`, `reason`, `limitations`, `retrieved_at`, `provenance_id`,
`supersedes_version`. Keep refuted versions. Multiple evidence rows can share
a claim/version; a new version supersedes the whole prior evidence set.
Sources require distinct rows, not a single untraceable summary.

## Institutional cross-reference tables

Each `xref_*.csv` uses: `relationship_id`, `snapshot_id`, `signer_id`,
`subject_name`, `counterparty_name`, `relationship_type`, `period_start`,
`period_end`, `official_record_id`, `amount`, `currency`, `amount_basis`,
`match_status`, `evidence_status`, `identity_evidence_url`, `source_url`,
`source_locator`, `retrieved_at`, `provenance_id`, `limitations`.

Amounts are nullable, unformatted decimal numbers. Do not mix 13F filing units,
shares, contribution dollars, or lobbying expense estimates; describe units and
scope in `amount_basis`, and retain original source values in restricted staging.
`match_status` concerns entity resolution; `evidence_status` concerns the
relationship. No private subjects or private counterparties may enter public rows.

| File | Additional source-specific fields |
| --- | --- |
| `xref_lda.csv` | `filing_id`, `registrant`, `client`, `reporting_period`, `issue_code`, `amendment_status` |
| `xref_fec.csv` | `transaction_id`, `committee_id`, `contribution_date`, `employer_reported`, `occupation_reported`, `amendment_status`, `refund_status` |
| `xref_13f.csv` | `manager_cik`, `accession_number`, `report_period`, `filed_at`, `security_id`, `shares`, `value_reported`, `value_units`, `amendment_status` |
| `xref_nvidia.csv` | `filing_accession`, `document_title`, `relationship_disclosed`, `effective_date` |
| `xref_congress.csv` | `congress_number`, `bill_or_member_id`, `action_date`, `action_type` |
| `xref_banking_committee.csv` | `member_id`, `committee_role`, `roster_effective_date`, `hearing_date` |

## Social tables

`social_posts.csv`: `post_id`, `snapshot_id`, `platform`, `instance`,
`platform_post_id`, `canonical_url`, `author_public_name`, `author_entity_type`,
`author_identity_evidence_url`, `posted_at`, `retrieved_at`, `query_id`,
`excerpt`, `language`, `engagement_observed_at`, `like_count`, `repost_count`,
`reply_count`, `edit_status`, `deletion_status`, `provenance_id`, `limitations`.
Counts are nullable observed values, never estimates. Platform metrics are not
necessarily comparable. Public rows are limited to eligible public entities.

`signer_social_links.csv`: `link_id`, `snapshot_id`, `signer_id`, `post_id`,
`platform`, `profile_url`, `match_status`, `identity_evidence_url`,
`match_reason`, `reviewed_at`, `limitations`. No private identities, private
handles, or unsupported confirmed matches. Unreviewed candidates stay restricted.

`social_queries.csv`: `query_id`, `snapshot_id`, `platform`, `instance`,
`query_text`, `method`, `window_start`, `window_end`, `filters`, `sort_order`,
`retrieved_at`, `pagination_status`, `limitations`. Log unavailable platforms and
queries explicitly rather than pretending their absence is a negative result.

## Provenance and release manifest

Restricted `provenance.csv`: `provenance_id`, `snapshot_id`, `source_url`,
`request_url`, `page_number`, `request_at`, `retrieved_at`, `http_status`,
`content_type`, `local_archive_path`, `sha256`, `byte_count`, `collector_commit`,
`user_agent`, `retry_count`, `collection_status`. Preserve failed request
records; unavailable response-body hashes stay null with a failure reason in
the associated log. Never publish access tokens or private archive paths.

Public `release_manifest.csv`, one row per released file: `snapshot_id`,
`dataset_path`, `sha256`, `byte_count`, `row_count`, `acquisition_start`,
`acquisition_end`, `source_url`, `collector_commit`, `classification_version`,
`coverage_status`, `privacy_reviewed_at`, `limitations`. Use `row_count` only
where defined, such as CSV data rows excluding headers. SHA-256 is lowercase,
64 hexadecimal characters. Hashes describe the archived/released bytes.

For unreleased/missing outputs use a release inventory or changelog entry, not a
manifest row with a made-up hash or a zero row count. A source URL can identify
the collection endpoint while private per-record provenance remains restricted.
Public primary documents need their own acquisition and hash records even if
their collection is separate from a petition snapshot.

`findings.md` / `social_findings.md`: state snapshot/coverage, link every claim
to ledger rows and public sources, distinguish source assertions from verified
facts, include refuted hypotheses and limits, and disclose suppression.
