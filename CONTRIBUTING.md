# Contributing

This repo documents the data model and a point-in-time snapshot of the
**Graph Orion Suites** Base44 app. It is not a runnable codebase — there's no
build step, no dependencies to install, and no tests to run, since the app
itself is built and hosted on Base44.

## What contributions look like here

- **Schema changes**: if the app's `ScienceFeed` entity gains new fields or a
  new entity is added, update `docs/ENTITY_SCHEMA.md` to match.
- **Fresh snapshots**: `data/science_feed_export.json` is a point-in-time
  export. If you're refreshing it, note the export date in the commit message
  and update the record count / domain breakdown in `docs/ENTITY_SCHEMA.md`.
- **Architecture notes**: if you learn more about the ingestion mechanism
  (e.g. confirm it's a Base44 workflow vs. a backend function, or find its
  schedule), add it to `docs/ARCHITECTURE.md` under "What we know for certain"
  and remove it from "What we can't verify."

## Validating the data snapshot

Before opening a PR that touches `data/science_feed_export.json`, run:

```
python3 scripts/validate_data.py
```

It checks every record has the required fields, a valid absolute URL, no
duplicate URLs, and a recognized `domain`/`source`. CI runs this automatically
on every push and PR (see the badge in the README).

## Reporting issues

Use GitHub Issues on this repo for anything data-quality related (e.g. a
`summary` field that doesn't parse cleanly, a broken source URL, a
domain/source mismatch).

## License

MIT — see `LICENSE`.
