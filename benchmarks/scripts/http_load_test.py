"""Reproduce the December 16, 2026 first-page HTTP benchmark against a local API."""
import argparse
import asyncio
import csv
import math
import os
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

import httpx

ENDPOINT = "/v1/map/venues"
PARAMS = {"latitude": 34.0955, "longitude": -118.344,
          "radius_m": 8000, "limit": 50}


def percentile(values, p):
    return sorted(values)[max(0, math.ceil(p * len(values)) - 1)]


async def benchmark(client, concurrency, run, duration):
    latencies = []
    statuses = Counter()
    stop = asyncio.Event()
    started = time.perf_counter()
    deadline = started + duration

    async def worker():
        while time.perf_counter() < deadline and not stop.is_set():
            before = time.perf_counter()
            try:
                response = await client.get(ENDPOINT, params=PARAMS)
                latency = (time.perf_counter() - before) * 1000
                statuses[response.status_code] += 1
                if response.status_code == 200:
                    latencies.append(latency)
                else:
                    stop.set()
            except httpx.RequestError as exc:
                statuses[type(exc).__name__] += 1
                stop.set()

    await asyncio.gather(*(worker() for _ in range(concurrency)))
    elapsed = time.perf_counter() - started
    total, successful = sum(statuses.values()), len(latencies)
    result = {"concurrency": concurrency, "run": run,
              "duration_s": elapsed, "requests": total,
              "successful": successful, "success_rps": successful / elapsed,
              "error_rate_pct": 100 * (total - successful) / total if total else None,
              "status_counts": str(dict(statuses)), "mean_ms": None,
              "p50_ms": None, "p95_ms": None, "p99_ms": None, "max_ms": None}
    if latencies:
        result.update(mean_ms=sum(latencies) / successful,
                      p50_ms=percentile(latencies, .50),
                      p95_ms=percentile(latencies, .95),
                      p99_ms=percentile(latencies, .99), max_ms=max(latencies))
    print(f"\n=== CONCURRENCY {concurrency} | RUN {run} ===", flush=True)
    for key, value in result.items():
        if key not in {"concurrency", "run"}:
            print(f"{key:16}: {value:.3f}" if isinstance(value, float)
                  else f"{key:16}: {value}", flush=True)
    return result


async def main(args):
    results = []
    headers = {}
    if token := os.environ.get("BENCHMARK_API_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    try:
        async with httpx.AsyncClient(
            base_url=args.base_url, timeout=15.0, trust_env=False,
            headers=headers, limits=httpx.Limits(max_connections=50,
                                                max_keepalive_connections=50),
        ) as client:
            response = await client.get(ENDPOINT, params=PARAMS)
            if response.status_code in (401, 403) and not headers:
                auth = await client.post("/v1/auth/local/token", json={})
                auth.raise_for_status()
                payload = auth.json()
                data = payload.get("data", payload)
                token = data.get("access_token") or data.get("token")
                if not isinstance(token, str) or not token:
                    raise RuntimeError("Local token unavailable")
                client.headers["Authorization"] = f"Bearer {token}"
                response = await client.get(ENDPOINT, params=PARAMS)
            response.raise_for_status()
            payload = response.json()
            data = payload.get("data", payload)
            if len(data["items"]) != 50 or not data.get("next_cursor"):
                raise RuntimeError("Expected 50 results and a next cursor; check dataset")
            print("Preflight passed; 50 venues returned, next cursor present.", flush=True)
            print("Confirm the server uses the 25,000-row benchmark database.", flush=True)
            for _ in range(20):
                (await client.get(ENDPOINT, params=PARAMS)).raise_for_status()
            for concurrency in (1, 10, 25, 50):
                for run in (1, 2):
                    result = await benchmark(client, concurrency, run, args.duration)
                    results.append(result)
                    if not result["requests"] or result["successful"] != result["requests"]:
                        raise RuntimeError("Stopping load increase due to request failures")
                    await asyncio.sleep(3)
    finally:
        if results and args.output:
            with args.output.open("x", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=list(results[0]))
                writer.writeheader()
                writer.writerows(results)
            print(f"Saved {len(results)} runs to {args.output}")
    print(f"Successful requests: {sum(r['successful'] for r in results):,}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8001")
    parser.add_argument("--duration", type=float, default=15)
    parser.add_argument("--output", type=Path, help="New CSV file; never overwrites")
    args = parser.parse_args()
    url = urlsplit(args.base_url)
    if (url.scheme not in {"http", "https"} or url.hostname not in {"127.0.0.1", "localhost", "::1"}
            or url.username or url.password or url.path not in {"", "/"} or url.query or url.fragment):
        parser.error("Use a loopback URL for an isolated local benchmark API.")
    if not math.isfinite(args.duration) or args.duration <= 0:
        parser.error("Duration must be positive and finite.")
    if args.output and args.output.exists():
        parser.error("Output file already exists; choose a new name.")
    asyncio.run(main(args))
