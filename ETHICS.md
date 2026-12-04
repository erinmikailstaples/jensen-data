# Ethics, corrections, and removal

## People and publication

Analyze organizations and verified public figures by name only where relevant
to a documented public-interest question. A familiar name is not verified
identity. Do not suggest that signing a petition, donating, investing, or sharing
an employer is evidence of wrongdoing.

**Private individuals appear only in aggregate.** Do not cross-reference them
against lobbying, contribution, employment, financial, or social records. Never
publish their names, handles, profile/post URLs, testimonials, exact signing
timestamps, persistent row IDs, or reversible hashes in a row-level dataset.
Public availability of a signature or post does not waive this policy.

Default uncertain identities to private. Keep working signer data in restricted
storage; the public `signees.csv` is a reviewed subset of public figures and
organizations, not a copy of the complete collected table.

Aggregate private-person results must suppress groups smaller than 10, including
complementary cells or combinations that would reveal suppressed counts. This
is a minimum screening rule, not a guarantee of anonymity. Avoid granular
employer/title/time intersections and distinctive quotations; combine categories
or withhold output if re-identification remains plausible. State suppression and
the relevant denominator in every affected table or chart.

## Social identity and quotations

Do not investigate or publish private signers' social identities. Name similarity
is not identity evidence. Candidate signer/social matches are not confirmed
links and are excluded from matched findings. Review public-person and
organization links for both identity evidence and public-interest relevance.

Minimize post text, screenshots, and searchable verbatim quotations. Prefer the
canonical link and a narrow, attributable excerpt for eligible public entities.
Do not amplify harassment, threats, sensitive personal information, or suspected
impersonation. Do not contact signers or collect new survey responses under
this protocol without a separate consent and collection plan.

## Storage, retention, and withdrawal

Ignored files are not encrypted or access-controlled. Raw API responses and
identifiable staging tables require access-limited storage, encrypted backups,
and no public Git history. Before collection, the collector must identify a
responsible maintainer and approved storage location; do not collect if neither
is available.

Review restricted data at publication and every 30 days while work is active.
Delete identifiable working copies within 90 days of the final relevant release
unless the maintainer documents a necessary, time-limited retention exception.
Retain nonidentifying provenance and aggregate evidence when possible. Apply
deletions to working copies, caches, exports, and backups according to their
documented retention schedule.

Signatures and posts can be withdrawn, edited, or deleted. Recheck named records
before publication. Suspend affected named outputs on a credible identity or
privacy concern while reviewing it; a historical snapshot is not a reason to
ignore withdrawal or an impersonation report. Record a nonidentifying correction
notice without republishing removed content.

## Report an error or request removal

For non-sensitive factual corrections, open a
[repository issue](https://github.com/erinmikailstaples/jensen-data/issues/new)
with the dataset/snapshot or claim ID, the error, and a public corrective source.
Do not include personal data or identity documents in an issue.

For removal or sensitive corrections, use a private contact method published by
the repository owner on their
[GitHub profile](https://github.com/erinmikailstaples), if one is available.
**A dedicated private project contact has not yet been established.** If the
profile offers no private route, open an issue saying only "private removal
contact requested"; do not identify the affected person or record publicly.
Named datasets must not be released until a working private contact route is
published here. Do not send sensitive material to an unverified address.

The maintainer should acknowledge requests within seven days, prioritize privacy
or impersonation concerns, verify only what is necessary without soliciting
identity documents, and document the resolution and affected versions. Remove
or correct affected current files and regenerate dependent charts. Explain that
previous Git clones or third-party archives cannot be guaranteed to disappear;
avoid committing sensitive data in the first place.
