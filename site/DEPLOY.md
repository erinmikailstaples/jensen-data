# Deploy runbook: jensen-data on Fly.io

**Live:** https://jensen-data.fly.dev
**App:** `jensen-data` · **Region:** `sjc` (`sea` is deprecated for new resources) · **Internal port:** 8080
**First live release:** v2 (Dec 28, 2026), image `registry.fly.io/jensen-data:deployment-01MAYV30GEWSW62701C921HE7K`. v1 failed: no machine was created because `sea` is deprecated.
**Resources:** 1 machine (`shared-cpu-1x`, 256 MB), auto-stop with `min_machines_running = 0`, shared IPv4 `66.241.125.118`, IPv6 `2a09:8280:1::252:bc7e:0` (Fly's free default). No volumes, secrets, certificates or custom domains.

## 1. One-time setup

```sh
brew install flyctl
fly auth login
fly status --app jensen-data
```

## 2. Before every deploy (run from `site/`)

Follow [the local verification steps](README.md#files-and-refresh). The checked-in
snapshot is ready to serve without editorial build tools.

Re-run the [staged privacy sweep](../README.md#database) if any data changed.
`.dockerignore` is an allowlist, so the image excludes screenshots, READMEs and verification files.

## 3. Deploy

```sh
fly config validate --app jensen-data
fly deploy --remote-only --app jensen-data --ha=false
```

`--remote-only` builds on Fly's builder, so no local Docker is needed. Without `--ha=false`, Fly creates a second machine.

## 4. Smoke checks

```sh
B=https://jensen-data.fly.dev
for p in / /methods.html /healthz /data/late_arrivals.csv /assets/og.png /robots.txt /sitemap.xml /nope /README.md; do
  curl -s -o /dev/null -w "%{http_code} %{content_type} $p\n" $B$p
done                       # expect 200s, then 404 for /nope and /README.md
curl -sI $B/ | grep -i content-security-policy
curl -s -o /dev/null -D - -H 'Accept-Encoding: gzip' $B/ | grep -i content-encoding
node verify-live.mjs       # from site/: axe, console/CSP, images, og/canonical, live screenshots
fly status --app jensen-data
fly logs --app jensen-data
```

## 5. Rollback

```sh
fly releases --app jensen-data            # find the last good version / image
fly deploy --app jensen-data --image registry.fly.io/jensen-data:<previous-tag> --ha=false
```

Get `<previous-tag>` from `fly releases --image`. v2 is the first live release, so there is nothing earlier to roll back to yet. To take the site offline without deleting it: `fly scale count 0 --app jensen-data`.

## Not done (needs the owner's decision)

- **Custom domain:** candidates are evidenceinpublic.org, datainthestreets.org/.com and countmecurious.org. Nothing has been bought or configured. After buying one: `fly certs add <domain> --app jensen-data`, set the DNS records it prints, then update the canonical/og URLs in the templates and `robots.txt`/`sitemap.xml`, rebuild and redeploy.
- **License:** CC BY 4.0 is a placeholder.
- **Corrections channel:** GitHub issues on erinmikailstaples/jensen-data. Swap it for an email address if preferred.

## Cost notes

The machine stops when idle and starts on request, so the first visit after idling takes about a second. Shared IPv4 is free; a dedicated IPv4 is billed and was not allocated.
