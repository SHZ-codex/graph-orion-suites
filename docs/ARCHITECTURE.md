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

## Data flow

### Current state: single entity, no cross-entity relations

As of this snapshot, the app defines **exactly one entity** (`ScienceFeed`) —
there is no second entity for it to exchange data with yet. So the honest
answer to "how does data flow between entities" today is: it doesn't, because
there's only one. What follows is the full end-to-end flow *through* that one
entity, plus a forward-looking design for what cross-entity flow would look
like if the app grows a second entity (both marked clearly as not-yet-built).

### End-to-end flow (as it exists today)

```
 External APIs                Ingestion                 ScienceFeed entity            Frontend
 ─────────────                ─────────                 ───────────────────           ────────
 Europe PMC REST API   ──┐                          ┌─▶ domain="medical"    ──┐
                          │   service-account          │  source="Europe PMC"  │
                          ├─▶ batch write, tagged  ────┤                       ├─▶ list/.filter by
 USGS earthquake feed  ──┘   feed_batch=              └─▶ domain="geology"    ─┘   domain, sort by
                             "public_science"             source="USGS"            published_at desc
```

1. **Pull** — an automated job (see "What we can't verify" below for why we
   can't confirm whether it's a Base44 workflow or a custom backend function)
   calls out to Europe PMC and USGS.
2. **Normalize** — both sources get mapped into the same shape regardless of
   how different their native formats are: a PMC paper's author list becomes
   `summary`, a USGS event's magnitude string becomes `summary`; the paper's
   DOI-resolving PMC URL and the event's USGS event-page URL both become
   `url`. This is what lets the frontend render one unified list instead of
   two domain-specific views.
3. **Write** — records are inserted via a Base44 **service account**
   (`created_by = service+<uuid>@no-reply.base44.com`), not a logged-in human
   user, and all tagged with the same `feed_batch` value for that run.
4. **Read** — the frontend queries `ScienceFeed` through the Base44 SDK
   (`ScienceFeed.list()` / `.filter({domain: ...})`), most likely grouping or
   filtering by `domain` for the dashboard's per-topic sections, and sorting
   by `published_at` to surface the newest items first.

There is no write-back path — nothing in the frontend appears to create,
edit, or delete `ScienceFeed` records; it's read-only relative to the entity,
consistent with a feed-display use case rather than a CRUD app.

### If a second entity is added later

The natural next entity, based on the "Suggested next steps" below, would be
something like a `Bookmark` (user saves an item) or `FeedSource` (config
table for which external feeds to pull, replacing today's implicit hardcoded
list). Either would introduce the app's *first* real cross-entity flow:

```
User (built-in Base44 entity)
        │  created_by
        ▼
   Bookmark  ── science_feed_id (foreign-key-style string field) ──▶  ScienceFeed
```

That's a one-way reference (`Bookmark.science_feed_id → ScienceFeed.id`) —
Base44 entities don't enforce relational foreign keys, so this would be an
app-level convention (store the referenced `id` as a plain string field and
resolve it with a second `.get()` call), not a database-level join. Document
it here once/if it's actually implemented.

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
- Whether the frontend groups by `domain`, filters by `source`, or just lists
  everything sorted by `published_at` is inferred from the data shape, not
  observed directly — update this doc if you check the live app and confirm.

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
4. If user-specific interaction (bookmarks, read/unread state) is wanted,
   that's the point where a second entity becomes justified — see "If a
   second entity is added later" above for the shape it'd likely take.
