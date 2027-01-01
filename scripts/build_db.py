"""Build the publication SQLite database from checked-in public sources."""

import csv
import hashlib
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "db/source"
LABELS = {"confirmed", "reported", "hypothesis", "unverified", "refuted", "conditional"}
ENGAGEMENT = ("likes", "reposts", "replies")
RESEARCH = {
    "regulation_gaps": ("regulation-gaps.csv", 11),
    "next_watch": ("next-watch.csv", 20),
    "senators_statements": ("senators-statements.csv", 123),
}
CORE = {
    "events": "site/data/events.csv",
    "nvda_closes": "site/data/nvda_closes.csv",
    "affiliation": "site/data/affiliation.csv",
    "timeline_daily": "site/data/timeline_daily.csv",
    "employer_rankings": "analysis/employer_rankings.csv",
    "employer_status_summary": "analysis/employer_status_summary.csv",
    "nvidia_ties": "data/crossref/nvidia_ties.csv",
    "lda_summary": "site/data/lobbying_by_org.csv",
}


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def load(con, table, rows):
    columns = tuple(rows[0])
    schema = ", ".join('"' + col.replace('"', '""') + '"' for col in columns)
    con.execute(f"CREATE TABLE {table} ({schema})")
    binds = ", ".join("?" for _ in columns)
    con.executemany(f"INSERT INTO {table} VALUES ({binds})",
                    ([row[col] for col in columns] for row in rows))


def first_url(value):
    match = re.search(r"https?://[^\s;,]+", value)
    return match.group() if match else ""


def engagement(value):
    if value in ("", "suppressed (<5 posts)"):
        return None
    return int(value)


def build(con):
    validation = []

    def check(name, passed):
        validation.append(dict(check_name=name, passed=int(bool(passed))))

    manifest = (SOURCE / "SHA256SUMS").read_text()
    for entry in manifest.splitlines():
        digest, path = entry.split("  ", 1)
        if hashlib.sha256((SOURCE / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch: {path}")
    check("source_manifest", bool(manifest))

    research = {}
    for table, (filename, count) in RESEARCH.items():
        rows = read_csv(SOURCE / filename)
        for row in rows:
            row["label_base"] = row["label"].lower().split()[0]
            if table == "regulation_gaps":
                row["source_url"] = first_url(row["source_urls"]) or first_url(row["rule_url"])
        research[table] = rows
        check(f"{table}:row_count", len(rows) == count)
        load(con, table, rows)

    senators = {row["senator"].split()[-1].upper(): row["senator"]
                for row in research["senators_statements"]}
    senators.update(BARRASSO="John Barrasso", WYDEN="Ron Wyden", HUSTED="Jon Husted")
    floor = []
    for item in json.loads((SOURCE / "senators/crec_speeches.json").read_text()):
        last = re.sub(r"^(Mr|Mrs|Ms)\.\s+", "", item["speaker"]).strip().upper()
        granule = item["granule"]
        source = item.get("src") or (
            f"https://www.govinfo.gov/content/pkg/{granule.split('-pt')[0]}/html/{granule}.htm"
        )
        floor.append(dict(granule=granule, date=item["date"], speaker_record=item["speaker"],
                          senator=senators.get(last) or senators.get(last.split()[-1]),
                          keyword_hits=item.get("hits"), body=item.get("body"),
                          source_url=source, record_index_url=item.get("url"),
                          label="confirmed (Congressional Record)", label_base="confirmed"))
    load(con, "senate_floor_speeches", floor)
    check("senate_floor_speeches:row_count", len(floor) == 20)
    research["senate_floor_speeches"] = floor
    keys = {"regulation_gaps": ("gap_id",), "next_watch": ("date", "event"),
            "senators_statements": ("senator", "date", "venue", "topic", "quote_excerpt"),
            "senate_floor_speeches": ("granule", "speaker_record", "body")}
    for table, rows in research.items():
        check(f"{table}:evidence_labels", all(row["label_base"] in LABELS for row in rows))
        check(f"{table}:source_urls", all(first_url(row["source_url"]) for row in rows))
        check(f"{table}:unique_keys", len({tuple(row[k] for k in keys[table]) for row in rows}) == len(rows))

    for table, file in CORE.items():
        rows = read_csv(ROOT / file)
        load(con, table, rows)
        check(f"{table}:well_formed_csv",
              all(None not in r and all(v is not None for v in r.values()) for r in rows))

    social = read_csv(SOURCE / "social_engagement_private_agg.csv")
    group_keys = ("platform", "date", "stance", "primary_frame", "row_type")
    check("aggregate_only_schema", set(social[0]) == {*group_keys, "posts", *ENGAGEMENT})
    rows = []
    for row in social:
        remainder = row["row_type"] == "suppressed_remainder"
        rows.append({**{k: row[k] for k in group_keys},
                     "posts": None if remainder else int(row["posts"]),
                     "covers_posts": int(row["posts"]) if remainder else None,
                     **{k: engagement(row[k]) for k in ENGAGEMENT}})
    cells = [r for r in rows if r["row_type"] == "cell"]
    remainders = [r for r in rows if r["row_type"] == "suppressed_remainder"]
    load(con, "social_posts_private_daily", rows)
    con.executescript("""
        CREATE VIEW v_social_private_platform_totals AS
        SELECT platform, SUM(posts) AS private_posts,
            SUM(CASE WHEN posts >= 5 THEN posts ELSE 0 END) AS unsuppressed_posts,
            SUM(covers_posts) AS suppressed_posts,
            SUM(likes) AS likes, SUM(reposts) AS reposts, SUM(replies) AS replies
        FROM social_posts_private_daily GROUP BY platform;
        CREATE VIEW v_senator_activity AS
        SELECT senator, party, state, COUNT(*) AS statements
        FROM senators_statements GROUP BY senator, party, state;
        CREATE VIEW v_senator_floor_join AS
        SELECT f.date, f.senator, s.party, s.state, f.granule, f.keyword_hits, f.source_url, f.label
        FROM senate_floor_speeches f
        LEFT JOIN (SELECT DISTINCT senator, party, state FROM senators_statements) s USING (senator);
    """)
    check("aggregate_row_types", len(cells) + len(remainders) == len(rows))
    check("aggregate_unique_keys", len({tuple(r[k] for k in group_keys) for r in rows}) == len(rows))
    check("aggregate_cell_dates", all(re.fullmatch(r"2026-\d\d-\d\d", r["date"]) for r in cells))
    check("aggregate_cell_counts", all(r["posts"] > 0 for r in cells))
    check("aggregate_suppresses_small_cell_engagement",
          all(all(r[k] is None for k in ENGAGEMENT) for r in cells if r["posts"] < 5))
    check("aggregate_remainder_dimensions",
          all(r["date"] == r["stance"] == r["primary_frame"] == "all" for r in remainders))
    check("aggregate_remainder_minimum", all(r["covers_posts"] >= 5 for r in remainders))
    small_cells = Counter()
    for row in cells:
        if row["posts"] < 5:
            small_cells[row["platform"]] += row["posts"]
    check("aggregate_remainders_reconcile",
          small_cells == {r["platform"]: r["covers_posts"] for r in remainders})
    check("aggregate_platform_totals", set(con.execute(
        "SELECT platform, private_posts, likes, reposts, replies FROM v_social_private_platform_totals")) ==
        {("Bluesky", 8285, 19034, 3883, 2331), ("Hacker News", 1682, 18420, 0, 15535),
         ("Mastodon", 6507, 6532, 6545, 1234), ("X", 11, 0, 0, 0)})
    check("aggregate_no_negative_engagement",
          all(r[k] is None or r[k] >= 0 for r in rows for k in ENGAGEMENT))
    check("senators_distinct_45", len({r["senator"] for r in research["senators_statements"]}) == 45)
    check("floor_speeches_all_mapped", all(r["senator"] for r in floor))
    watch = [r for r in research["next_watch"] if r["date"] == "2027-01-01" and "S.6088" in r["event"]]
    check("s6088_reported_unresolved", len(watch) == 1 and watch[0]["label_base"] == "reported"
          and "unresolved" in watch[0]["label"].lower())
    check("no_row_level_social_tables", not con.execute(
        "SELECT name FROM sqlite_master WHERE name IN ('social_posts', 'signer_social_links')").fetchall())

    dictionary = {
        "regulation_gaps": "Evidence and counter-evidence by oversight gap; label_base normalizes the source label.",
        "next_watch": "Calendar and conditional dates. S.6088 remains reported and unresolved pending the Jan 2 check.",
        "senators_statements": "Sourced public statements. Campaign money is context, not evidence of influence.",
        "senate_floor_speeches": "Public Congressional Record speeches, normalized by senator.",
        "social_posts_private_daily": "Counts grouped by platform, UTC date, stance and frame. Engagement is null for "
                                      "groups under five. A remainder covers_posts count is not a new group of posts.",
        "v_social_private_platform_totals": "Add published cells and the platform remainder for engagement totals.",
        "v_senator_activity": "Statement counts by senator and party/state.",
        "v_senator_floor_join": "Floor speeches with senator party/state where available.",
        **{table: f"Aggregate or public institutional data from {path}." for table, path in CORE.items()},
    }
    load(con, "data_dictionary",
         [dict(table_name=table, description=description) for table, description in dictionary.items()])
    check("dictionary_covers_public_tables_and_views",
          set(dictionary) == {name for (name,) in con.execute(
              "SELECT name FROM sqlite_master WHERE name <> 'data_dictionary'")})
    check("sqlite_integrity", con.execute("PRAGMA integrity_check").fetchone() == ("ok",))
    load(con, "build_validation", validation)
    load(con, "build_meta", [dict(key="source_sha256", value=manifest)])
    for row in validation:
        print(f"{'PASS' if row['passed'] else 'FAIL'} {row['check_name']}")
    passed = sum(row["passed"] for row in validation)
    print(f"{passed}/{len(validation)} publication database checks passed")
    if passed != len(validation):
        raise SystemExit(1)


def main():
    target = ROOT / "db/jensen.db"
    with TemporaryDirectory(dir=target.parent) as tmp:
        output = Path(tmp) / target.name
        con = sqlite3.connect(output)
        try:
            build(con)
            con.commit()
        finally:
            con.close()
        output.replace(target)


if __name__ == "__main__":
    main()
