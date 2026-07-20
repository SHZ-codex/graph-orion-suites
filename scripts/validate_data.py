#!/usr/bin/env python3
"""
Validates data/science_feed_export.json against the documented ScienceFeed
schema (docs/ENTITY_SCHEMA.md). Run locally with:

    python3 scripts/validate_data.py

Exits non-zero (and prints every problem found) if validation fails, so it
can be wired into CI.
"""
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

REQUIRED_FIELDS = ["domain", "source", "title", "summary", "url", "published_at", "feed_batch"]
KNOWN_DOMAINS = {"medical", "geology"}
KNOWN_SOURCES = {"Europe PMC", "USGS"}

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "science_feed_export.json"


def validate() -> list[str]:
    errors = []

    if not DATA_PATH.exists():
        return [f"data file not found at {DATA_PATH}"]

    try:
        records = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return [f"invalid JSON: {e}"]

    if not isinstance(records, list):
        return ["top-level JSON must be a list of records"]

    if len(records) == 0:
        errors.append("data file has zero records")

    seen_urls = set()

    for i, rec in enumerate(records):
        loc = f"record[{i}]"

        if not isinstance(rec, dict):
            errors.append(f"{loc}: not an object")
            continue

        for field in REQUIRED_FIELDS:
            if field not in rec:
                errors.append(f"{loc}: missing required field '{field}'")
            elif not isinstance(rec[field], str) or not rec[field].strip():
                errors.append(f"{loc}.{field}: must be a non-empty string")

        domain = rec.get("domain")
        if domain and domain not in KNOWN_DOMAINS:
            errors.append(
                f"{loc}.domain: '{domain}' not in known domains {sorted(KNOWN_DOMAINS)} "
                f"(if this is a new domain, add it to KNOWN_DOMAINS and docs/ENTITY_SCHEMA.md)"
            )

        source = rec.get("source")
        if source and source not in KNOWN_SOURCES:
            errors.append(
                f"{loc}.source: '{source}' not in known sources {sorted(KNOWN_SOURCES)} "
                f"(if this is a new source, add it to KNOWN_SOURCES and docs/ENTITY_SCHEMA.md)"
            )

        url = rec.get("url")
        if url:
            parsed = urlparse(url)
            if not (parsed.scheme in ("http", "https") and parsed.netloc):
                errors.append(f"{loc}.url: '{url}' is not a valid absolute http(s) URL")
            if url in seen_urls:
                errors.append(f"{loc}.url: duplicate URL '{url}'")
            seen_urls.add(url)

        published_at = rec.get("published_at")
        if published_at and "T" not in published_at:
            errors.append(f"{loc}.published_at: '{published_at}' doesn't look like ISO 8601 (missing 'T')")

    return errors


def main() -> int:
    errors = validate()
    if errors:
        print(f"❌ {len(errors)} problem(s) found in {DATA_PATH.name}:\n")
        for e in errors:
            print(f"  - {e}")
        return 1

    try:
        n = len(json.loads(DATA_PATH.read_text(encoding="utf-8")))
    except Exception:
        n = "?"
    print(f"✅ {DATA_PATH.name} is valid ({n} records, all required fields present, no duplicate URLs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
