"""Check the Git index before committing or pushing: python3 scripts/check_publication.py."""

import re
import subprocess
from pathlib import PurePosixPath

RULES = {
    "excluded name": rb"\b(?:Katie\s+(?:[M]iller|[Z]acharia)|Nader\s+[K]halil)\b",
    "email address": rb"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}\b",
    "private ID": rb"\bpriv[-][a-z0-9_-]+",
    "millisecond timestamp": rb"(?<![\d.])\d{13}(?![\d.])|(?<!\d)\d\d:\d\d:\d\d\.\d{3,}(?!\d)",
    "raw collection path": rb"(?<![a-z0-9_-])raw[/](?=[a-z0-9_.-])",
}

# These baseline scripts reference local collection paths, not published data.
LOCAL_REFS = {
    "scripts/clean.py": {b"signatures_raw.json.gz", b"scrape_meta.json"},
    "scripts/employers.py": {b"signatures_raw.json.gz", b"pages/"},
    "scripts/scrape.py": {b"pages/"},
}


def problems(path, content):
    parts = PurePosixPath(path.lower()).parts
    if ({"raw", "restricted", "node_modules", "screenshots", "__pycache__"}.intersection(parts)
            or parts[-1] in {"social_posts.csv", "signer_social_links.csv", "signees.csv"}
            or parts[-1].endswith((".gz", ".zip", ".db-wal", ".db-shm"))):
        yield "excluded file path"
    for label, pattern in RULES.items():
        scanned = content
        if label == "raw collection path":
            for reference in LOCAL_REFS.get(path, ()):
                scanned = scanned.replace(b"raw/" + reference, b"")
        elif label == "email address" and path == "site/data/next-deadlines.ics":
            # RFC 5545 UIDs use the site domain; they are not contact addresses.
            scanned = re.sub(rb"^UID:\d{8}-\d+@jensen-data\.fly\.dev\r?$", b"", scanned, flags=re.M)
        if re.search(pattern, scanned, re.I):
            yield label


def main():
    index = subprocess.check_output(["git", "ls-files", "--stage", "-z"])
    failures = 0
    files = 0
    for entry in index.split(b"\0"):
        if not entry:
            continue
        metadata, path_bytes = entry.split(b"\t", 1)
        mode, oid, stage = metadata.split()
        path = path_bytes.decode("utf-8", errors="surrogateescape")
        files += 1
        if stage != b"0" or mode not in (b"100644", b"100755"):
            print(f"{path}: unresolved index entry or unsupported file mode")
            failures += 1
            continue
        blob = subprocess.check_output(["git", "cat-file", "blob", oid])
        for problem in problems(path, blob):
            print(f"{path}: {problem}")
            failures += 1
    print(f"Publication scan: {files} indexed files, {failures} findings")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
