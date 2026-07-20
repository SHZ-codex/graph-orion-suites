# Entity Schema — Graph Orion Suites

The app currently has one entity, `ScienceFeed`, which stores aggregated items
pulled in from public scientific data feeds.

## `ScienceFeed`

| Field          | Type   | Description                                                        |
|----------------|--------|----------------------------------------------------------------------|
| `feed_batch`   | string | Batch/import tag grouping items pulled in the same ingestion run (`public_science`) |
| `source`       | string | Origin feed, e.g. `Europe PMC`, `USGS`                              |
| `domain`       | string | Subject-matter domain, e.g. `medical`, `geology`                    |
| `title`        | string | Item headline (paper title / event title)                          |
| `summary`      | string | Short summary (authors for papers, magnitude for seismic events)    |
| `url`          | string | Canonical source URL                                                |
| `published_at` | date   | Original publication / event timestamp                             |

Plus the standard Base44 system fields: `id`, `created_date`, `updated_date`,
`created_by`.

## Observed data (snapshot, 2026-07-20)

20 records total, split across two domains:

- **medical** (10) — via Europe PMC. Mostly foundational bioinformatics/genomics
  methods papers (DESeq2, samtools, BWA, edgeR, limma, MAFFT, Trimmomatic,
  AlphaFold) plus the PRISMA systematic-review reporting guidelines.
- **geology** (10) — via USGS. Real-time earthquake events worldwide, magnitude
  3.8–7.3, spanning Peru, Mexico, the Philippines, California, the Loyalty
  Islands, Papua New Guinea, the South Sandwich Islands, and Washington State.

Full snapshot: [`data/science_feed_export.json`](../data/science_feed_export.json).

## Note on scope

The app's own description markets it as covering "quantum research... predictive
bio-modeling... global ecosystem analysis," but the actual live data model is a
straightforward two-domain science news aggregator (bio/medical literature +
seismic events). This README documents what's actually there today rather than
the aspirational description — worth keeping in mind if extending the app
towards the broader vision.
