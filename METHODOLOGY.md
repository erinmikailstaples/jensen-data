# Methodology

Version: December 4, 2026. This is the collection and publication protocol, not a
report of completed analysis. Actual departures must be recorded with each
snapshot; do not silently describe a planned procedure as performed.

## Evidence standard

Every published factual claim must have a stable claim ID, a public source URL,
the relevant quotation/page/record locator, a retrieval timestamp, and one status:

- **confirmed**: the cited evidence directly supports this narrowly stated claim;
- **hypothesis**: plausible or reported, but not adequately established;
- **refuted**: evidence contradicts the hypothesis as originally stated.

Publish refuted hypotheses alongside confirmed claims, including the original
wording, the contradicting source, and the reason for the status change. Missing
evidence alone does not establish refutation. Preserve an append-only claim
history. Distinguish source assertions from independently corroborated facts:
a signature can confirm what a displayed record said, not the signer's identity.

An association, overlapping chronology, shared employer, contribution, investment,
or lobbying record does not establish coordination, motive, influence, or
causation. In particular, **the petition has not been shown to have caused a
reinstatement**. The project brief says the board cited US-government input;
verify the exact board wording in the linked statement before publishing that as
a confirmed fact. Do not treat either account as proof of the other's cause.

Use `data/processed/claims.csv` for the claim ledger and `findings.md` /
`social_findings.md` for readable results. Each chart caption must cite the
supporting claim IDs and snapshot.

## Proposed event timeline: verification pending

| Research input from the project brief | Public source to verify |
| --- | --- |
| November 12, 2026 CEO resignation/transition | [NVIDIA transition announcement](https://nvidianews.nvidia.com/news/nvidia-announces-ceo-transition) |
| November 23, 2026 reinstatement | [NVIDIA board announcement](https://nvidianews.nvidia.com/news/nvidia-board-reinstates-jensen-huang-as-president-ceo-and-board-director) |
| December 3, 2026 Senate Banking testimony | [Committee testimony PDF](https://www.banking.senate.gov/download/huang-testimony-12-3-26) |

These are not a verified chronology. Verify content, dates, authorship, and
document identity before promoting rows in `events.csv` to `confirmed`.

## Petition collection

The supplied collection plan identifies these public endpoints:

| Endpoint | Intended use |
| --- | --- |
| `https://standwithjensen.com/robots.txt` | Archive the access policy at collection time |
| `https://standwithjensen.com/api/signatures?page=N` | Paginated displayed signature records; reported page size 100 |
| `https://standwithjensen.com/api/campaign` | Campaign totals and available affiliation buckets |

The brief reports robots.txt allows all; this has not been independently checked
for this repository. Check robots.txt, site terms, endpoint behavior, and relevant
platform policies before collection. Public access is not permission to evade
technical restrictions or republish personal data.

1. Assign a unique snapshot ID, for example `petition-20261204T210000Z`.
   Record the collector version/full Git SHA and actual User-Agent. Use an honest,
   descriptive header such as
   `SayItWithYourChestResearch/0.1 (+https://github.com/erinmikailstaples/jensen-data)`;
   do not impersonate a browser to evade access controls.
2. Save robots.txt and campaign totals at the start and end. Fetch signature
   pages sequentially at **no more than about one request per second across the
   collector**, including retries. Establish the first valid page number from
   observed behavior; do not assume zero- or one-based indexing.
3. Preserve exact response-body bytes locally before parsing, plus request URL,
   page number, UTC request/retrieval times, HTTP status, response content type,
   and SHA-256. Never put tokens, cookies, or authorization headers in the archive.
4. Honor `Retry-After`, back off on 429/5xx/network errors with a finite retry
   budget, and log retries. Stop on access denial. Mark exhausted retries or
   invalid schemas as incomplete, rather than silently skipping pages.
5. Establish the terminal condition from the API's observed pagination metadata
   or a documented empty terminal page. Do not stop because an adjacent page
   looks similar or a campaign total has been reached. Preserve page order and
   original IDs. Use a stable source ID for deduplication when available; names
   alone are never a deduplication key. If no stable ID exists, document the
   limitation and fingerprint method, retaining separate ambiguous records.
6. Report requested/successful/failed pages, raw and unique rows, duplicates,
   missing IDs, the terminal condition, and start/end totals. Changing totals or
   unstable pagination may produce omissions or duplicates even in a successful
   crawl. A partial crawl remains explicitly partial.

A crawl is a **point-in-time acquisition interval**, not a frozen registry.
Signers can withdraw or change details, and campaign ordering can change while
pages are being fetched. Never interpret page position as signing time. Only use
a source-provided signing timestamp when its meaning and timezone are verified.

Keep raw responses and identifiable working tables outside public Git history.
They are ignored by default, not made secure by `.gitignore`; use access controls,
an approved restricted storage location, and the retention policy in [ETHICS.md](ETHICS.md).
Publish raw material only after a separate privacy/rights review. Do not use
`git add -f` to bypass the boundary.

## Reported counts and caveats to verify

The project brief supplies **206,610 total signatures** and **132,780 public
signers**, says four campaign affiliation buckets sum exactly to 206,610, and
notes a `partner` affiliation on signature records without a corresponding
campaign bucket. These observations are **hypotheses pending archived API
responses**, not verified counts in this repository.

For each snapshot, preserve the actual campaign fields and displayed labels.
Recalculate the bucket sum and document its denominator, time, and source. Do
not allocate `partner` to another bucket, infer the API exposes all public
signers, or treat a numerical difference as a count of a specific hidden group.
The relationship between total, public, withdrawn, and accessible API records
must be established from evidence. Display campaign-reported and crawl-observed
counts separately, with their acquisition times.

Affiliations, names, organizations, titles, and testimonials are self-reported
and unverified unless independently sourced. The brief says the list is
"prioritized by campaign organizers"; archive that disclosure before treating it
as confirmed. Rank is not evidence of chronology, influence, or representativeness.
An entry named "Elon Musk", for example, is not proof that the public figure
signed. Flag possible impersonation and leave identity unresolved.

Both a petition and any counter-survey are **self-selected samples**. They cannot
estimate population opinion, industry consensus, or a counterfactual. Report
missingness and nonresponse; avoid population margins of error or population
weights without an appropriate sampling design.

## Normalization and identity

Retain source values unchanged in restricted staging. Derived fields must have a
versioned rule set, source locators, and an uncertainty/quality flag where needed.
Normalize whitespace and case only in comparison fields. Do not overwrite
original spelling or silently merge people.

`org_extracted` describes an explicitly stated organization, not a verified
employment relationship. Extract only from an explicit organization field or
unambiguous title/affiliation text; otherwise leave null and flag ambiguity.
`role_level` describes the stated title: use the dictionary's controlled values,
prefer explicit titles, and leave unknown when conflicting. A public title
alone does not verify identity.

`entity_type` is `person_public`, `person_private`, or `organization`. Default
unresolved people to `person_private`. A public-person classification requires
documented evidence of an independently public role **and** evidence linking
the record to that person. A recognizable name alone is insufficient. Verify
organization authenticity too. Private people are used only in sufficiently
large aggregates, never cross-referenced, and never included in public row-level
signer or social tables.

## Testimonial frames: proposed rule set v0.1

This transparent starting codebook is not a validated classifier or a claim that
any frame occurs. Before release, implement it in a versioned script, record the
version, and publish manual audit results. Match case-insensitively after Unicode
normalization and whitespace collapse, using whole words for single words and
word-bounded literal phrases for phrases. No stemming or fuzzy matching.

| Frame | Initial literal keywords/phrases |
| --- | --- |
| `leadership` | `leader`, `leadership`, `visionary`, `vision`, `founder` |
| `innovation` | `innovation`, `innovative`, `research`, `technology`, `engineering` |
| `economic` | `jobs`, `economy`, `economic`, `shareholder`, `investment`, `growth` |
| `loyalty` | `loyalty`, `loyal`, `trust`, `gratitude`, `thank you` |
| `governance` | `board`, `governance`, `accountability`, `transparency`, `oversight` |
| `policy` | `congress`, `senate`, `regulation`, `export controls`, `national security`, `government` |

Assign all matching frames in sorted order, separated by `|`; a nonempty
testimonial with no matches is `other`, and missing/blank text is `missing`.
Do not equate keywords with sentiment, endorsement, or intent: negation,
sarcasm, quotations, multilingual content, and overlapping meanings can mislead.
Flag these cases for review rather than silently overriding a result. Human
overrides require the original rule output, reviewer rationale, and version.
Audit a documented sample spanning each frame, no matches, and multiple matches;
report sample selection, size, disagreements, and known errors.

`has_policy_tie` is separate from the `policy` frame. It is true only when an
eligible entity has a confirmed, defined institutional policy relationship in
the cross-reference evidence. An absent keyword, an unmatched name, or a failed
search does not establish false. Use null for unknown; use false only for an
explicitly scoped, completed check described in the cross-reference register.

## Institutional cross-references

Cross-reference only verified public people and organizations. Use dates relevant
to the snapshot; separate historical from current relationships. Record every
search's scope, query, coverage period, access time, result, and limitations.
Name similarity is a candidate, not confirmation. Require disambiguating
organization, role, geography, official ID, or a direct public identity link.

| Source | Method and interpretation limit |
| --- | --- |
| [Senate LDA](https://lda.senate.gov/system/public/) | Resolve client, registrant, lobbyist, filing ID, issues, period, and amendments. Lobbying a topic does not prove lobbying this event or person. |
| [FEC](https://www.fec.gov/data/) | Retain transaction/committee IDs, dates, employer/occupation, amendments, and refunds. Employer text is self-reported; an employee's donation is not an employer donation. Do not use contribution data to solicit or target individuals; observe FEC use restrictions. |
| [SEC EDGAR 13F](https://www.sec.gov/edgar/search/) | Use reporting manager CIK, accession, quarter-end, security identifiers, and amendments. Disclose filing lag and reporting limitations; holdings are not support for a petition, personal ownership, or proof of influence. |
| [NVIDIA SEC filings](https://investor.nvidia.com/financial-info/sec-filings-and-reports/default.aspx) and [IR](https://investor.nvidia.com/) | Cite exact 10-K/other filing page or official relationship disclosure and effective dates. Do not infer customer, vendor, investment, or employment ties from a name alone. |
| [Congress.gov](https://www.congress.gov/) | Cite bill/action/member IDs, Congress number, dates, and actual text; distinguish sponsorship, votes, proposals, and enacted law. |
| [Banking Committee](https://www.banking.senate.gov/about/membership) | Archive the roster effective for the hearing date, roles, and source. Present-day membership does not establish past membership or participation. |

For automated SEC or FEC access, obey each service's current identification,
rate-limit, and acceptable-use requirements; the petition's one-request-per-second
protocol does not replace source-specific rules.

Store relationship evidence in `xref_lda.csv`, `xref_fec.csv`, `xref_13f.csv`,
`xref_nvidia.csv`, and, when needed, `xref_congress.csv` and
`xref_banking_committee.csv`. Every relationship needs its own status and source;
do not collapse an ambiguous edge into a confirmed network.

## Social collection and signer matching

Planned platforms: Bluesky, Mastodon, X, LinkedIn, Reddit, and Hacker News.
For each platform document the actual permitted API/manual method, instance
(for Mastodon), query strings, language/date filters, pagination, sorting,
collection time, access restrictions, failures, and deletions. Observe robots,
terms, API limits, and instance-specific rules. No bypassing authentication,
private groups, paywalls, or access controls.

Record canonical post URLs/IDs and post timestamps separately from collection
timestamps. Prefer links and minimal necessary excerpts over wholesale text or
media replication. Preserve edit/deletion observations with timestamps and
re-review them before release. Missing search results do not prove absence.
Search/index/ranking limitations, inaccessible posts, bot uncertainty, and
platform populations prevent representative cross-platform comparisons.

Signer-to-social links require public identity evidence, such as an official
profile's direct link or corroborating public institutional biography.
An organization/title/name match alone stays `candidate`; record a precise
reason and evidence URL. Only confirmed matches may enter matched analysis.
Candidate links, if retained for review, remain restricted until safe to publish.
Never search for, cross-reference, or publish private signers' handles or links.
Public posts by otherwise private individuals are included only in aggregate.

## Reproducibility and release gate

Each release requires a privacy-reviewed manifest as specified in
[DATA_DICTIONARY.md](DATA_DICTIONARY.md), the actual collector/rule versions,
coverage and failure logs, source URLs, UTC acquisition interval, SHA-256 hashes
of released files, and the status of each expected output. Hash archived inputs
locally too; input hashes do not justify publishing identifiable inputs.
For example, `shasum -a 256 sources/<document>.pdf` hashes an existing artifact.
Hash the bytes actually archived, not a reserialized copy.

Before publication, validate unique keys, CSV parsing/UTF-8, enum values, UTC
timestamps, source links, relationship foreign keys, row counts, null rates,
the documented stopping condition, and private-person exclusion. Review
suppression, quotations, small groups, chart denominators, and candidate matches.
Record passed and failed checks, not just the intended checklist.

Use cells beginning with `=`, `+`, `-`, or `@` as a spreadsheet-injection review
trigger for source text. Preserve original bytes in restricted input, document
any export escaping, and never silently alter evidentiary text.

No producer scripts or datasets are present yet, so this repository currently
cannot reproduce a collection. Missing output is missing, never a zero-row finding.
