# Benchmark scripts

These public reproductions document the workload used for the December 16, 2026 Société case study. They do not contain the application source, credentials or private repository history. Historical measurements are in the [benchmark report](../README.md) and [original evidence](../../evidence/README.md).

## Requirements

Python 3.12 recommended. Install the two dependencies in an isolated environment:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r benchmarks/scripts/requirements.txt
```

## Standalone SQL experiment

Requires a running PostgreSQL server with PostGIS available and permission to create a database and enable the extension. The following assumes local PostgreSQL command-line access. Use a fresh database, not an existing development or production database.

```sh
createdb societe_sql_demo
psql -X -v ON_ERROR_STOP=1 -d societe_sql_demo -f benchmarks/scripts/setup_demo.sql
export BENCHMARK_DSN='postgresql:///societe_sql_demo'
python benchmarks/scripts/sql_compare.py
```

For TCP connections or password authentication, supply your own connection string through `BENCHMARK_DSN`; do not commit it. The setup creates only the `showcase` schema in the dedicated demo database and intentionally fails if it already exists. It does not drop data. The deterministic 200 × 125 coordinate grid contains 25,000 points and should return 4,898 matches within the original 8 km radius. The minimal schema includes the fields needed for the measured query, not the original relational schema or all its indexes. IDs, physical layout, data distribution outside the measured grid and server configuration can differ from the original benchmark, so timings and query plans may differ.

The SQL comparison also supports the original isolated `societe_benchmark` database if you have private application access and the original 25,000-row fixture. It refuses other database names, checks the row count, and executes comparison queries in read-only transactions.

The script compares baseline, radius-prefilter and KNN-first queries under automatic, forced-custom and forced-generic plan selection. Each mode checks result equality at four locations, runs five warmup iterations per query, then 30 measured iterations per query (rotating execution order). It reports client-observed query p95 and actual PostgreSQL execution plans separately. KNN sphere ordering is used to obtain a candidate bound; exact spheroidal distance filters and sorting determine the final page. The tested optimization covers unfiltered first-page queries; these checks are not a substitute for the application regression suite.

## HTTP benchmark (requires a running private API)

The HTTP client can be inspected publicly, but a fully runnable Société API is not shipped in this repository. The standalone SQL fixture above does not implement the HTTP API. To reproduce HTTP results, use the isolated original 25,000-venue benchmark API at localhost port 8001 with one Uvicorn worker, no auto-reload, the benchmark database and a separate cache. Do not point it at a shared or production API.

```sh
python benchmarks/scripts/http_load_test.py --output baseline-local.csv
# Switch the isolated API to the optimized implementation and restart it.
python benchmarks/scripts/http_load_test.py --output optimized-local.csv
```

The client uses the local authentication endpoint if needed; alternatively set `BENCHMARK_API_TOKEN` to a valid local token in the environment. Tokens are not printed or written to CSV. Confirm the API is using the correct dataset before running. The client preflight checks for 50 items and a next cursor but cannot independently count the database records.

Default workload: fixed coordinates (-118.344, 34.0955), radius 8 km, limit 50, unfiltered first page, 20 warmup requests, 1/10/25/50 concurrent closed-loop clients, two 15-second runs each, three-second cooldowns, 50 HTTP connections and a 15-second timeout. Success means HTTP 200; the timed requests do not independently verify every response body. Each run records success throughput and client-observed mean/p50/p95/p99/max latency; further load stops on an observed error. The optional CSV is created without overwriting an existing file.

The scripts are reconstructed from the original terminal experiments, with reusable CLI arguments, connection isolation guards and optional CSV export. They have not been rerun against the private application as packaged. The dependency ranges are compatibility guidance, not the original dependency lockfile. Results are local synthetic measurements, not production SLAs. See the benchmark report for all concurrency levels and observed tail-latency regressions.
