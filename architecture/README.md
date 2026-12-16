# System Architecture

Société is a mobile-first, real-time social discovery application. The backend is organized as a modular monolith with separate background worker processes. This document describes the local development architecture as of December 16, 2026, at a deliberately high level; it is not a production deployment diagram.

## Component overview

```mermaid
flowchart TD
    Mobile["Mobile client<br/>React Native · Expo · TypeScript"]
    subgraph Backend["Application layer"]
        API["FastAPI<br/>HTTP API and WebSocket routes"]
        Workers["Background workers<br/>Event delivery · Media processing · Location aggregation"]
    end
    subgraph Data["Data and storage layer"]
        DB[("PostgreSQL / PostGIS<br/>Durable records and spatial queries")]
        Cache[("Valkey<br/>Caching and short-lived state")]
        Storage[("S3-compatible object storage<br/>Media assets and derivatives")]
    end
    Mobile <-->|"REST / WebSocket"| API
    API <-->|"Queries and transactions"| DB
    API <-->|"Cache and lease operations"| Cache
    API -->|"Signed storage access"| Storage
    Mobile <-->|"Signed media transfers"| Storage
    Workers <-->|"Jobs, events and state"| DB
    Workers <-->|"Media processing"| Storage
```

The diagram shows logical responsibilities and principal data paths, not physical network topology or every internal dependency. Object storage is provided by MinIO in the local development environment.

## Responsibilities

| Component | Responsibility |
|---|---|
| React Native / Expo | Mobile interface, location-aware discovery, client state and real-time interactions |
| FastAPI / SQLAlchemy | Request validation, authentication and authorization, application services and database access |
| PostgreSQL / PostGIS | Durable application data, relational integrity, spatial filtering and distance calculations |
| Valkey | Static venue-card caching, short-lived leases and atomic state operations |
| WebSockets | Real-time application events and notification delivery |
| Background workers | Event dispatch, media processing and location aggregation outside the main request lifecycle |
| S3-compatible storage | Media uploads and processed media derivatives |
| Docker Compose | Local service orchestration and repeatable development infrastructure |

## API and service organization

The measured OpenAPI inventory contains **106 documented HTTP operations across 94 unique URL paths**. Two WebSocket route declarations were separately identified in the source code.

The backend separates request handling, service logic and data access. Core areas include identity, discovery, real-time communication, notifications and media processing. The full domain model and endpoint catalog are intentionally not published.

## Geospatial request lifecycle

```mermaid
flowchart TD
    Request["Unfiltered first-page discovery request"]
    Validate["Validate coordinates, radius and page size"]
    KNN["PostGIS GiST K-nearest-neighbor candidate search"]
    Bound["Compute exact-distance search bound"]
    Rank["Apply exact radius filtering and distance ranking"]
    Cache["Batch-read static venue cards from Valkey"]
    Assemble["Assemble results and signed next-page cursor"]
    Response["Return discovery results"]
    Request --> Validate --> KNN --> Bound --> Rank --> Cache --> Assemble --> Response
```

PostGIS remains authoritative for geographic selection and distance ordering. Valkey caches static venue attributes rather than complete location-query results. Filtered requests and subsequent cursor pages retain the original exact query path.

The candidate search is used to establish an upper bound; it does not substitute spherical nearest-neighbor order for final spheroidal distance ranking. Correctness was checked against the original query using selected geographic and pagination edge cases.

See the [performance case study](../benchmarks/README.md) for the measured before-and-after results and limitations.

## Design decisions

- **Modular monolith:** keep application domains separated in code without introducing unnecessary network boundaries between services.
- **Authoritative persistent state:** use PostgreSQL for durable records and PostGIS for spatial decisions; use Valkey for short-lived state and caching.
- **Asynchronous work:** move media processing and event dispatch into separate worker processes instead of performing all work inside HTTP requests.
- **Stable pagination:** use signed keyset cursors and deterministic distance/identifier ordering for discovery results.
- **Isolated verification:** use separate local development, test and benchmark database environments.

These are implementation-level design choices, not claims of production availability, distributed deployment scale or security certification.

## Further reading

- [Database architecture](database-design.md)
- [Geospatial performance case study](../benchmarks/README.md)
- [Original terminal evidence](../evidence/README.md)

The complete application source code, detailed domain schema, authentication internals and product-specific workflows remain private.
