"""Compare baseline and KNN-first geospatial queries with prepared statements."""
import argparse
import asyncio
import math
import os
import time

import asyncpg

POINT = """
WITH user_point AS NOT MATERIALIZED (
    SELECT ST_SetSRID(ST_MakePoint($1::double precision,
        $2::double precision), 4326)::geography AS geog
)
"""
PROJECTION = """
    v.id, v.slug, v.name, v.category, v.price_band, v.music_tags,
    v.experience_tags, v.minimum_age, v.city, v.region,
    ST_Distance(v.centroid, p.geog) AS distance_m,
    ST_X(v.centroid::geometry) AS centroid_lng,
    ST_Y(v.centroid::geometry) AS centroid_lat
"""
LOCATIONS = [(-118.344, 34.0955), (-118.400, 34.1200),
             (-118.200, 34.1800), (-118.700, 34.0955)]


def queries(table):
    # Only fixed internal table identifiers are accepted, never arbitrary SQL.
    if table not in {"app.venues", "showcase.venues"}:
        raise ValueError("Unexpected benchmark table")
    baseline = POINT + f"""
SELECT {PROJECTION}
FROM {table} v CROSS JOIN user_point p
WHERE v.status = 'active' AND ST_DWithin(v.centroid, p.geog, 8000)
ORDER BY distance_m, v.id LIMIT 51
"""

    def optimized(radius_prefilter):
        return POINT + f"""
, candidates AS MATERIALIZED (
    SELECT ST_Distance(v.centroid, p.geog) AS distance_m
    FROM {table} v CROSS JOIN user_point p
    WHERE v.status = 'active' {radius_prefilter}
    ORDER BY v.centroid <-> p.geog LIMIT 51
), distance_bound AS (
    SELECT CASE WHEN COUNT(*) = 51
        THEN LEAST(8000.0, MAX(distance_m) + 0.001)
        ELSE 8000.0 END AS radius
    FROM candidates
)
SELECT {PROJECTION}
FROM {table} v CROSS JOIN user_point p CROSS JOIN distance_bound b
WHERE v.status = 'active' AND ST_DWithin(v.centroid, p.geog, b.radius)
ORDER BY distance_m, v.id LIMIT 51
"""
    return {"Baseline": baseline,
            "Radius-prefilter": optimized("AND ST_DWithin(v.centroid, p.geog, 8000)"),
            "KNN-first": optimized("")}


async def main(args):
    dsn = os.environ.get("BENCHMARK_DSN")
    if not dsn:
        raise SystemExit("Set BENCHMARK_DSN in your environment (never commit credentials).")
    conn = await asyncpg.connect(dsn, command_timeout=30)
    try:
        db = await conn.fetchval("SELECT current_database()")
        tables = {"societe_sql_demo": "showcase.venues", "societe_benchmark": "app.venues"}
        if db not in tables:
            raise RuntimeError("Use only societe_sql_demo or societe_benchmark")
        table = tables[db]
        async with conn.transaction(readonly=True):
            count = await conn.fetchval(f"SELECT count(*) FROM {table}")
            if count != 25000:
                raise RuntimeError(f"Expected 25,000 venues, got {count}")
        for mode in ("auto", "force_custom_plan", "force_generic_plan"):
            async with conn.transaction(readonly=True):
                await conn.execute(f"SET LOCAL plan_cache_mode = {mode}")
                print(f"\n=== PLAN MODE: {mode} ===", flush=True)
                statements = {name: await conn.prepare(sql) for name, sql in queries(table).items()}
                for location in LOCATIONS:
                    expected = await statements["Baseline"].fetch(*location)
                    for name, stmt in statements.items():
                        actual = await stmt.fetch(*location)
                        if [tuple(r) for r in expected] != [tuple(r) for r in actual]:
                            raise RuntimeError(f"Mismatch: {name}, {location}")
                print("All four location correctness checks passed.", flush=True)
                location = LOCATIONS[0]
                timings = {name: [] for name in statements}
                for _ in range(5):
                    for stmt in statements.values():
                        await stmt.fetch(*location)
                for i in range(args.iterations):
                    names = list(statements)
                    offset = i % len(names)
                    for name in names[offset:] + names[:offset]:
                        start = time.perf_counter()
                        await statements[name].fetch(*location)
                        timings[name].append((time.perf_counter() - start) * 1000)
                results = {}
                for name, values in timings.items():
                    p95 = sorted(values)[math.ceil(.95 * len(values)) - 1]
                    results[name] = p95
                    print(f"\n{name}\nMean: {sum(values)/len(values):.3f} ms\np95: {p95:.3f} ms")
                    print(f"Reduction: {(1 - p95/results['Baseline'])*100:.2f}%")
                    stmt = statements[name]
                    statement_name = stmt.get_name().replace('"', '""')
                    # Coordinates are fixed numeric constants, not user input.
                    plan = await conn.fetch(
                        f'EXPLAIN (ANALYZE, BUFFERS, TIMING OFF) EXECUTE "{statement_name}"'
                        f'({location[0]}, {location[1]})'
                    )
                    for row in plan:
                        print(row[0])
    finally:
        await conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--iterations", type=int, default=30)
    args = parser.parse_args()
    if args.iterations < 1:
        parser.error("At least one iteration required")
    asyncio.run(main(args))
