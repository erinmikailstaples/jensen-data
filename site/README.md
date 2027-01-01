# Say it with your chest

An independent static data story about Stand with Jensen. Plain HTML/CSS/JavaScript, original SVG illustrations, static SVG charts, accessible tables, a no-JS-safe quiz and thirteen aggregate CSV downloads (including campaign_tally, events, late_arrivals, lobbying_by_org and lobbying_export_controls). No runtime build, framework, external fonts, analytics, backend or visitor-data collection.

## Preview locally

From this directory:

```sh
python3 -m http.server 4173 --bind 127.0.0.1
```

Open http://127.0.0.1:4173. The Python server previews content, not nginx security headers or the `/healthz` endpoint.

Charts and tables are pre-rendered. JavaScript only switches views, quiz feedback and the credit-ledger tabs, and enhances desktop scrolling. Without JavaScript, all chart datasets and ledger panels remain visible and quiz answers stay in native details elements. Manual chart selection overrides scroll selection. Reduced motion disables smooth scrolling.

## Files and refresh

`index.html`, `methods.html`, `styles.css`, `app.js`, `assets/` and `data/` are the static source of this release. There is no build step for this snapshot. Upstream editorial generators and their restricted working inputs are not included.

To verify the site with production-like headers, run `python3 serve-prod.py` from
this directory in one terminal. In another terminal, run:

```sh
npm ci
npx playwright install chromium
npm run verify
```

Verification writes a local report and screenshots; neither is shipped. When
refreshing the editorial snapshot, review the narrative against the aggregate
inputs and never copy private working data into the site.

## Fly.io — deployed

Live at https://jensen-data.fly.dev (app `jensen-data`, release v4, region `sjc`, one auto-stopping machine, shared IPv4). See `DEPLOY.md` for the runbook, smoke checks and rollback. The container is `nginxinc/nginx-unprivileged:1.30.6-alpine3.24` (non-root), using `nginx.conf` + `security-headers.conf` (CSP, gzip, cache rules, custom 404, `/healthz`). `serve-prod.py` mimics it locally.

## Domain and publication decisions

No domain has been chosen or bought. Candidates: evidenceinpublic.org, datainthestreets.org/.com, countmecurious.org. Availability, ownership and trademarks have not been checked by this site work. Keep using jensen-data.fly.dev until a choice is authorized.

When a domain is approved, update the canonical and og URLs in the site HTML, `robots.txt` and `sitemap.xml`. The social card is `assets/og.png` (1200×630).

Placeholders the owner should confirm: CC BY 4.0 for data and artwork, and GitHub issues as the corrections channel.

## Evidence and privacy

- Confirmed means a source states the claim or a calculation reproduces the supplied aggregate snapshot; it does not verify signers.
- Campaign totals and public records have separate denominators. The live endpoint changed by a read-only December 13 check; the story retains the December 4 totals.
- Employer metrics are not participation rates. Titles and checkboxes are unverified. Missing employers do not mean no support.
- Price timing is descriptive, not causal; no second-vendor check or event study.
- Testimonial frames come from a nonrandom, organizer-ordered subsample; multiple frames can overlap. No private quotes or signer rows are shipped.
- Announced governance responses are not proven outcomes. Filtering/correction effectiveness and broader response claims remain unverified and are not promoted.
- Social frame counts (#court) are aggregate coding output from a nonrandom, news-selected sample; no posts or handles are shipped.
- News claims carry confirmed/reported/unverified/refuted labels with source links. Items without a located public source are shown as unverified leads or omitted; the employee named in affair allegations is not named.
- No public-figure profiles are included in this release.

Review `methods.html` for definitions, original public source links, limitations and downloadable numerical evidence.
