# Original engineering evidence

Captured December 16, 2026, during local development and benchmarking. These are the uploaded terminal screenshots, preserved byte-for-byte; only filenames and directory organization have changed. The images retain terminal prompts, original visible commands and outputs. The repository is an engineering showcase, not a release of the proprietary application.

See the [performance case study](../benchmarks/README.md) for the complete tabulated runs and methodology.

## Screenshot index

| Capture time (PM) | Screenshot | What it shows |
|---|---|---|
| 2:15:05 | [api operation summary](originals/architecture/api-operation-summary.webp) | OpenAPI inventory: 94 URL paths and 106 documented HTTP operations. |
| 2:15:31 | [websocket routes](originals/architecture/websocket-routes.webp) | Two WebSocket route declarations in the source tree. |
| 2:24:30 | [index counts](originals/database/index-counts.webp) | 129 indexes in app and five in ephemeral; excludes extension schemas from the application total. |
| 2:25:10 | [constraint counts](originals/database/constraint-counts.webp) | 222 catalog constraint entries in the application-owned schemas, including partition entries. |
| 2:29:08 | [index types and partition](originals/database/index-types-and-partition.webp) | B-tree, GIN and GiST index counts, default partition and migration revision. |
| 2:38:50 | [preliminary 15 venue run](originals/performance/preliminary-15-venue-run.webp) | Earlier 15-venue development benchmark; not comparable to the 25,000-venue optimization runs. |
| 2:46:10 | [baseline explain plan](originals/performance/baseline-explain-plan.webp) | Initial instrumented EXPLAIN ANALYZE of the original spatial query; 87.124 ms for this single execution, not a p95. |
| 2:46:46 | [synthetic dataset](originals/performance/synthetic-dataset.webp) | 25,000 synthetic active venues; 4,898 within the tested 8 km radius. |
| 2:54:18 | [http baseline c1 c10](originals/performance/http-baseline-c1-c10.webp) | Baseline at concurrency 1 and 10; the end of the second C10 run is outside the screenshot. |
| 2:54:36 | [http baseline c25 c50](originals/performance/http-baseline-c25-c50.webp) | Baseline runs at concurrency 25 and 50. |
| 3:16:02 | [sql comparison auto](originals/performance/sql-comparison-auto.webp) | Automatic plan comparison, including 14.647 ms versus 0.827 ms p95, and beginning of custom-plan comparison. |
| 3:16:36 | [sql comparison custom generic](originals/performance/sql-comparison-custom-generic.webp) | Remaining custom and generic execution-plan results. |
| 3:32:56 | [http optimized c1 c10](originals/performance/http-optimized-c1-c10.webp) | Optimized runs at concurrency 1 and 10; the end of the second C10 run is outside the screenshot. |
| 3:33:20 | [http optimized c25 c50](originals/performance/http-optimized-c25-c50.webp) | Optimized runs at concurrency 25 and 50, including tail-latency regressions. |

## Scope and limitations

- The 25,000-venue workload is synthetic, repeated, unfiltered first-page search with warmed caches. It is not production traffic.
- The preliminary 15-venue run is a different workload and must not be used for the before/after comparison.
- The HTTP comparison uses two runs at each concurrency; reported p95 summaries are averages of per-run percentiles, not pooled percentiles. The complete terminal text supplied separately includes the portions of the C10 runs not visible in the screenshots.
- The optimized runs completed 44,005 measured requests with no observed HTTP or transport failures; p95 regressed at concurrency 10 and 50.
- These screenshots do not establish automated test counts or statement coverage. Those metrics require separate test-run evidence.
- Detailed database table listings, module-directory inventory and the source-line count screenshot are not included in this curated public set.
