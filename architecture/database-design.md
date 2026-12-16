# Database Architecture

Société uses PostgreSQL with PostGIS for durable relational data and geographic operations. Valkey complements PostgreSQL with short-lived state and static metadata caching. The figures below describe the local database inventory recorded on December 16, 2026, rather than production data volume.

## Schema inventory

| Metric | Count |
|---|---:|
| Logical application tables | 41 |
| Application-owned table entries, including one child partition | 42 |
| Index entries in application-owned schemas | 134 |
| Integrity constraint entries in application-owned schemas | 222 |
| Applied Alembic migration revisions | 12 |

The 41 logical tables consist of 40 application tables plus one partitioned location-evidence parent. The default child partition is counted separately in the physical catalog inventory. PostGIS extension-managed tables and the migration bookkeeping table are excluded from these counts.

## Index inventory

| Index type | Count | General purpose |
|---|---:|---|
| B-tree | 129 | Relational lookups, ordering and uniqueness |
| GiST | 3 | Spatial filtering and nearest-neighbor searches |
| GIN | 2 | Array attribute filtering |
| **Total** | **134** | |

The total includes 42 primary-key indexes, 32 other unique indexes and 60 non-unique indexes. These are catalog counts, including automatically generated and partition-related entries, not a claim that 134 individual performance indexes were hand-tuned.

## Integrity constraints

| Constraint type | Count |
|---|---:|
| Foreign key | 95 |
| Check | 65 |
| Primary key | 42 |
| Unique | 20 |
| **Total** | **222** |

Partition-related constraint entries are included in the totals.

## Data design

- **Relational integrity:** primary keys, foreign keys, uniqueness and check constraints enforce data relationships and valid values at the database layer.
- **Spatial access:** geographic centroids and venue boundaries support indexed proximity queries and location verification.
- **Partitioned storage:** location evidence is held in a partitioned relation, separate from core durable records. The inspected local database contains a default child partition.
- **Versioned migrations:** Alembic tracks schema changes through 12 migration revisions at the time of measurement.
- **Short-lived state:** Valkey supports atomic lease operations and batched retrieval of static venue metadata; it does not replace the authoritative spatial query.

## Engineering evidence

- [Index counts](../evidence/originals/database/index-counts.webp)
- [Constraint counts](../evidence/originals/database/constraint-counts.webp)
- [Index types, partition and migration revision](../evidence/originals/database/index-types-and-partition.webp)
- [Spatial execution plans and benchmarks](../benchmarks/README.md)

The complete entity-relationship diagram, exact table definitions, private user records and product-specific relationships are intentionally omitted. This overview describes the engineering approach and verified inventory without disclosing the proprietary schema.
