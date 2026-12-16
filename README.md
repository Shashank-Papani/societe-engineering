# Société — Engineering Showcase

Société is an independently developed startup project focused on real-time social discovery, combining venue exploration, live messaging, and location-verified social interactions.

This repository documents the application's engineering architecture, technical decisions, performance optimizations, and testing methodology. The complete application source code remains private to protect proprietary technology and intellectual property.

## Engineering Highlights

| Metric | Result |
|---|---:|
| REST API operations | 106 |
| WebSocket routes | 2 |
| Relational database tables | 41 |
| Automated test cases | 883 |
| Backend statement coverage | 75% |
| Database migration revisions | 12 |
| SQL query latency reduction | 94.35% |
| API throughput improvement | 116.69% |

## Technology Stack

| Layer | Technologies |
|---|---|
| Mobile | React Native, TypeScript, Expo |
| Backend | Python, FastAPI, SQLAlchemy |
| Database | PostgreSQL, PostGIS |
| Caching and distributed state | Valkey |
| Real-time communication | WebSockets |
| Media processing | FFmpeg, S3-compatible object storage |
| Infrastructure | Docker, Docker Compose |
| Testing | Pytest, automated mobile tests |
| Database migrations | Alembic |

## System Architecture

Société uses a modular backend architecture designed around separation of responsibilities, asynchronous processing, data integrity, and server-authoritative state management.

Key engineering components include:

- Geospatial discovery using spatial indexing and nearest-neighbor searches.
- Server-authoritative location verification and atomic distributed leases.
- Real-time messaging and notification delivery.
- Asynchronous media processing.
- Signed pagination cursors and authenticated WebSocket connections.
- Partitioned location storage and relational integrity constraints.

## Performance Engineering

An initial performance investigation identified expensive geographic distance calculations as a bottleneck in venue discovery.

The query was optimized using GiST-indexed K-nearest-neighbor candidate selection, dynamic search-radius bounding, and exact-distance ranking.

### Benchmark Results

Benchmarked against 25,000 synthetic venues using an isolated PostgreSQL database and a single Uvicorn worker.

| Metric | Before | After | Improvement |
|---|---:|---:|---:|
| SQL query p95 | 14.647 ms | 0.827 ms | 94.35% |
| API throughput | 236.44 RPS | 512.35 RPS | 116.69% |
| API p95 latency | 160.47 ms | 77.68 ms | 51.59% |

The optimized API successfully completed 44,005 measured requests with zero observed request failures across the tested concurrency levels.

HTTP comparisons above represent two-run averages at 25 concurrent requests. SQL latency was measured separately.

## Software Quality

The project incorporates automated verification across backend and mobile components, including:

- Integration and regression testing
- Database migration validation
- Isolated testing environments
- Static type checking and linting
- API contract validation
- Geospatial query correctness and pagination testing

## Benchmark Limitations

Performance results represent controlled local benchmarks using synthetic data, repeated first-page queries, and warmed caches. They do not represent production traffic or production service-level guarantees.

Throughput improved at every tested concurrency level, although p95 latency regressed at concurrency levels 10 and 50.

## Project Status

Under active development since February 2026.

## Author

Shashank Papani

Software Engineer | Michigan State University — Computer Science

## Intellectual Property

This repository is intended for technical demonstration and professional portfolio purposes. Société's proprietary application source code is not publicly distributed.
## Detailed Engineering Documentation

- [Geospatial Performance Case Study](benchmarks/README.md)
- [HTTP Benchmark Results](benchmarks/http-runs.csv)
- [SQL Benchmark Results](benchmarks/sql-p95.csv)

### Performance Comparison

![API Throughput](benchmarks/charts/http-throughput.svg)

![SQL Query Latency](benchmarks/charts/sql-p95.svg)

## Original Engineering Evidence

Unedited terminal screenshots captured during development,
database analysis, and performance benchmarking on December 16, 2026.

[View original engineering evidence](evidence/README.md)

## Architecture Documentation

- [System Architecture and Design Decisions](architecture/README.md)
- [Database Architecture](architecture/database-design.md)

## Testing and Software Quality

- [Testing strategy and verification results](testing/README.md)
- 883 distinct automated test cases passed.
- 74.64% backend statement coverage.
- Zero observed test failures.

## Benchmark Reproducibility

The benchmark scripts document the methodology behind the
reported performance improvements.

- [Benchmark scripts and execution instructions](benchmarks/scripts/README.md)
- [Asynchronous HTTP load testing](benchmarks/scripts/http_load_test.py)
- [SQL query comparison](benchmarks/scripts/sql_compare.py)
- [Synthetic dataset generation](benchmarks/scripts/setup_demo.sql)

The standalone SQL experiment can be reproduced without
access to the proprietary application source code.
