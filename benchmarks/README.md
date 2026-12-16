# Geospatial search performance

Measured December 16, 2026. Local synthetic benchmark; not production traffic.

## What changed

The original search computed spheroidal distance for every active venue within the requested radius before sorting and returning the first page. In the tested workload, 4,898 venues matched. The revised first-page query uses the existing GiST spatial index to select k nearest candidates by spherical distance. The maximum exact distance among those candidates gives an upper bound for the kth exact nearest distance (when k candidates exist). The query then searches within the smaller of that bound (with a small numerical margin) and the requested radius and ranks by exact spheroidal distance and ID. When fewer than k candidates exist it uses the original radius. Filtered and cursor-based queries retain the original path.

## Environment and workload

- PostgreSQL 16 / PostGIS, Valkey, FastAPI, one Uvicorn worker; Docker on a Mac (10 logical CPUs, 16 GiB RAM; Docker allocation approximately 7.75 GiB).
- Isolated database and cache logical database; infrastructure resources shared with development stack.
- 25,000 active synthetic venues on a deterministic grid around Los Angeles; 4,898 within 8 km of the benchmark point.
- GET `/v1/map/venues`, latitude 34.0955, longitude -118.344, radius 8,000 m, limit 50, no filters or cursor.
- HTTP: 20 warmup requests; 1, 10, 25 and 50 closed-loop concurrent requests; two 15-second runs per level; three-second cooldown. Keep-alive HTTP connections.
- SQL: separate asyncpg experiment; five warmup rounds and 30 measured executions per query per plan mode, rotated order, same benchmark coordinates. p95 is nearest-rank.

## SQL results

![SQL latency by plan mode](charts/sql-p95.svg)

| Plan mode | Baseline p95 (ms) | KNN-first p95 (ms) | Reduction |
|---|---:|---:|---:|
| auto | 14.647 | 0.827 | 94.35% |
| force_custom_plan | 39.306 | 1.257 | 96.80% |
| force_generic_plan | 15.804 | 1.093 | 93.08% |

The automatic prepared-plan experiment reduced p95 from 14.647 ms to 0.827 ms. EXPLAIN of that prepared statement showed index-ordered KNN selection of 51 rows, followed by exact-distance ranking of 52 rows. These SQL measurements include client/driver overhead and are distinct from server-only EXPLAIN execution time.

## HTTP results

![HTTP throughput](charts/http-throughput.svg)

![HTTP p95 latency](charts/http-p95.svg)

| Concurrency | Baseline RPS | Optimized RPS | Baseline p95 (ms) | Optimized p95 (ms) |
|---:|---:|---:|---:|---:|
| 1 | 57.84 | 273.77 | 18.93 | 4.42 |
| 10 | 175.38 | 342.19 | 96.98 | 141.83 |
| 25 | 236.44 | 512.35 | 160.47 | 77.68 |
| 50 | 217.99 | 333.68 | 396.22 | 445.25 |

The baseline completed 20,836 measured requests and the optimized version completed 44,005, with zero observed non-200 responses or transport failures in both. At concurrency 25, mean throughput increased by 116.69% and the mean of run p95 values decreased by 51.59%. Peak observed throughput was 529.87 RPS.

## Correctness and limitations

- Repository regression tests compare exact-distance ordering, distance ties, boundary fixtures, empty/small results, inactive venues, filters and full pagination. The backend run following the change reported 489 passed and 3 migration tests intentionally skipped in that run.
- Results are limited to local, warmed, repeated first-page searches at one measured location. The uniform synthetic grid does not model all real-world venue distributions.
- HTTP p95 values are averages of two per-run percentiles, not pooled percentiles. Throughput increased at all tested concurrency levels, but tail latency regressed at 10 and 50. The bottleneck has not been profiled.
- HTTP status was checked for every timed request; response shape and page length were checked in preflight, not every timed request. No production SLA or concurrent-user capacity is implied.
- Public data below are transcribed from terminal results; raw per-request samples and the private application source are not included.

## Supporting data

- [HTTP run-level measurements](http-runs.csv)
- [SQL plan-mode p95 measurements](sql-p95.csv)
