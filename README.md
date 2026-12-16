# Société — Engineering Showcase

Société is an independently developed startup project focused on real-time social discovery, combining venue exploration, live messaging, and location-verified social interactions.

This repository showcases the application's engineering architecture, technical decisions, performance optimizations, and testing methodology. The complete application source code remains private to protect proprietary technology and intellectual property.

## Engineering Highlights

| Metric | Result |
|---|---:|
| REST API operations | 106 |
| WebSocket routes | 2 |
| Relational database tables | 41 |
| Automated test cases passed | 883 |
| Backend statement coverage | 74.64% |
| Database migration revisions | 12 |
| SQL query p95 latency reduction | 94.35% |
| API throughput improvement at concurrency 25 | 116.69% |

## Performance Engineering

Optimized geospatial discovery using GiST-indexed K-nearest-neighbor searches, dynamic search-radius bounding, and exact spheroidal distance ranking.

Benchmarked against 25,000 synthetic venues using PostgreSQL/PostGIS, Valkey, and a single Uvicorn worker.

| Metric | Before | After | Improvement |
|---|---:|---:|---:|
| SQL query p95 | 14.647 ms | 0.827 ms | 94.35% reduction |
| API throughput | 236.44 RPS | 512.35 RPS | 116.69% increase |
| API p95 latency | 160.47 ms | 77.68 ms | 51.59% reduction |

![SQL Query Performance](benchmarks/charts/sql-p95.svg)

![API Throughput](benchmarks/charts/http-throughput.svg)

The optimized API completed 44,005 measured requests with zero observed request failures.

HTTP comparisons represent averages of two runs at 25 concurrent requests. SQL latency was measured separately.

[Read the complete performance case study](benchmarks/README.md)

## System Architecture

The application uses a modular backend architecture with asynchronous background workers, server-authoritative geolocation verification, distributed state management, and real-time communication.

```mermaid
flowchart TD
    Mobile["React Native / Expo"]
    API["FastAPI Backend"]
    DB[("PostgreSQL / PostGIS")]
    Cache[("Valkey")]
    Storage[("Object Storage")]
    Workers["Background Workers"]

    Mobile <-->|REST and WebSockets| API
    API <--> DB
    API <--> Cache
    API --> Storage
    Mobile <--> Storage
    Workers <--> DB
    Workers <--> Storage
```

- [System architecture and design decisions](architecture/README.md)
- [Database architecture](architecture/database-design.md)

## Technology Stack

| Layer | Technologies |
|---|---|
| Mobile | React Native, TypeScript, Expo |
| Backend | Python, FastAPI, SQLAlchemy |
| Database | PostgreSQL, PostGIS |
| Distributed state and caching | Valkey |
| Real-time communication | WebSockets |
| Media processing | FFmpeg, S3-compatible storage |
| Infrastructure | Docker, Docker Compose |
| Testing | Pytest, Node.js test runner |
| Database migrations | Alembic |
| Code quality | Ruff, mypy, ESLint |

## Testing and Reliability

| Test suite | Unique passing tests |
|---|---:|
| Regular backend suite | 489 |
| Additional migration round-trip tests | 3 |
| Mobile suite | 391 |
| Total | 883 |

Backend statement coverage: 74.64%.

The verification workflow includes isolated test databases,
migration validation, regression testing, static type checking,
linting, and OpenAPI contract validation.

[Testing methodology and original results](testing/README.md)

## Benchmark Reproducibility

- [Benchmark methodology and results](benchmarks/README.md)
- [HTTP benchmark dataset](benchmarks/http-runs.csv)
- [SQL benchmark dataset](benchmarks/sql-p95.csv)
- [Benchmark execution instructions](benchmarks/scripts/README.md)
- [Python HTTP load-testing script](benchmarks/scripts/http_load_test.py)
- [SQL comparison script](benchmarks/scripts/sql_compare.py)
- [Synthetic dataset generation](benchmarks/scripts/setup_demo.sql)

The standalone SQL experiment does not require access to the
proprietary application source code.

## Original Engineering Evidence

Unedited terminal screenshots captured during development,
database analysis, performance benchmarking, and automated testing.

- [Architecture and performance evidence](evidence/README.md)
- [Backend coverage](evidence/originals/testing/backend-coverage.webp)
- [Migration tests](evidence/originals/testing/database-migrations.webp)
- [Mobile tests](evidence/originals/testing/mobile-tests.webp)

## Benchmark Limitations

Results represent controlled local benchmarks using synthetic data,
repeated unfiltered first-page queries, and warmed caches.

Throughput improved at every tested concurrency level, although
p95 latency regressed at concurrency levels 10 and 50.

These measurements do not represent production traffic or
production service-level guarantees.

## Project Status

Under active development since February 2026.

## Author

**Shashank Papani**

Software Engineer | Michigan State University — Computer Science

## Intellectual Property

This repository is intended for technical demonstration and
professional portfolio purposes. Société's proprietary application
source code is not publicly distributed.
