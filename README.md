# Graph Orion Suites

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Validate data](https://github.com/SHZ-codex/graph-orion-suites/actions/workflows/validate-data.yml/badge.svg)](https://github.com/SHZ-codex/graph-orion-suites/actions/workflows/validate-data.yml)
![Snapshot](https://img.shields.io/badge/data%20snapshot-2026--07--20-blue)

A Base44 dashboard app aggregating live public science feeds — currently
biomedical/genomics literature (via Europe PMC) and real-time seismic events
(via USGS) — into a single browsable feed.

**Live app:** built and hosted on [Base44](https://base44.com). Editor/preview:
https://app.base44.com/apps/6a5dff7f0f39d271f9cecd11/editor/preview

## What this repo contains

This repo documents and mirrors the app's **data layer** — its entity schema,
architecture, and a snapshot of the live feed data — not the app's generated
frontend source. Base44 apps are built and hosted through the Base44 platform
(React frontend + managed entities backend); this repo is a companion
reference for the data model, useful for analysis, backup, or building
external tools against the same dataset shape.

If you want the app's actual generated source code synced to GitHub
automatically, Base44 has a native **GitHub 2-way sync** feature available
from the app's dashboard settings — that's the right tool for full source
sync, this repo is for the data model and documentation.

## Contents

```
docs/
  ENTITY_SCHEMA.md          # ScienceFeed entity field reference + data notes
  ARCHITECTURE.md           # How the pieces fit together, what's verified vs. inferred
data/
  science_feed_export.json  # Full snapshot of all 20 live ScienceFeed records
CONTRIBUTING.md             # How to keep this documentation in sync with the live app
LICENSE                     # MIT
```

## Data model at a glance

One entity, `ScienceFeed`:

- `domain` — subject area (`medical`, `geology`)
- `source` — origin feed (`Europe PMC`, `USGS`)
- `title`, `summary`, `url`, `published_at` — item content
- `feed_batch` — ingestion batch tag

See [`docs/ENTITY_SCHEMA.md`](docs/ENTITY_SCHEMA.md) for the full field
reference and a breakdown of the current snapshot (10 biomedical papers, 10
recent earthquakes worldwide), and [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
for how ingestion and the entity layer fit together.

## Author

Michał Ślusarczyk
