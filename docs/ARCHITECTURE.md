# Architecture

Graph Orion Suites is built and hosted entirely on the **Base44** platform —
there's no separate frontend/backend repo to run locally; this document
explains how the pieces fit together so the data in this repo makes sense.

## Layers

```
┌─────────────────────────────────────────────┐
│  Base44-managed frontend (React, generated)  │  <- not mirrored in this repo
│  renders a dashboard over the entities below  │
└───────────────────┬───────────────────────────┘
                     │  Base44 SDK (EntityName.list/.filter)
┌───────────────────▼───────────────────────────┐
│  Entities (Base44-managed database)            │
│    ScienceFeed  — see docs/ENTITY_SCHEMA.md     │
└───────────────────┬───────────────────────────┘
                     │  writes tagged with feed_batch
┌───────────────────▼───────────────────────────┐
│  Ingestion (scheduled, service-account writes)  │
│    pulls from external science feeds:           │
│      · Europe PMC  (biomedical literature)       │
│      · USGS         (real-time seismic events)   │
└─────────────────────────────────────────────────┘
```

## What we know for certain

- **Entities**: one entity, `ScienceFeed` (see `docs/ENTITY_SCHEMA.md`), with
  standard Base44 system fields (`id`, `created_date`, `updated_date`,
  `created_by`) plus the domain fields.
- **Ingestion**: every record in the current snapshot was written by a
  Base44 **service account** (`created_by` = `service+<uuid>@no-reply.base44.com`),
  not a human user — meaning records are populated by an automated job
  (a scheduled workflow or backend function), not manual entry through the UI.
  All 20 records share `feed_batch = "public_science"`, consistent with a
  single batch ingestion run rather than continuous per-item inserts.
- **Sources feeding the app**: Europe PMC (biomedical/genomics papers) and
  USGS (earthquake events), based on the `source` field and matching URLs.

## What we can't verify from here

- The exact ingestion mechanism (Base44 workflow vs. custom backend function)
  isn't introspectable through the tools available to this documentation
  effort — only the resulting entity data is readable.
- The generated React frontend (pages, components, layout) is not exposed
  as source files through the Base44 app API; it lives entirely inside the
  Base44 editor/hosting environment. Use Base44's **GitHub 2-way sync**
  (per-app dashboard setting) if you want that frontend source mirrored to
  a git repo automatically.

## Suggested next steps if extending the app

1. If continuous ingestion is desired, wrap the pull step in a **workflow**
   with a CRON trigger (e.g. hourly) rather than a one-off batch, and tag
   each run with a timestamped `feed_batch` for traceability.
2. Add more domains beyond `medical` / `geology` if the "multi-disciplinary
   scientific simulation" vision in the app description is meant to be
   literal — e.g. an astronomy feed (NASA/arXiv) or climate feed (NOAA).
3. Consider a `severity`/`priority` field for geology events (magnitude
   already implies it, but a normalized numeric field would make sorting/
   filtering in the UI easier than parsing it out of `summary`).
