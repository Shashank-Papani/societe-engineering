-- Run with psql -X -v ON_ERROR_STOP=1 -d societe_sql_demo -f setup_demo.sql
-- Only a fresh dedicated demo database; no private application schema required.
BEGIN;
DO $$
BEGIN
    IF current_database() <> 'societe_sql_demo' THEN
        RAISE EXCEPTION 'Use only the dedicated societe_sql_demo database';
    END IF;
END $$;
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE SCHEMA showcase;
CREATE TABLE showcase.venues (
    id uuid PRIMARY KEY,
    slug text NOT NULL UNIQUE,
    name text NOT NULL,
    category text NOT NULL,
    status text NOT NULL,
    price_band smallint,
    music_tags text[],
    experience_tags text[],
    minimum_age smallint,
    city text NOT NULL,
    region text,
    centroid geography(Point, 4326) NOT NULL
);
CREATE INDEX ix_venues_centroid_gist ON showcase.venues USING gist (centroid);
CREATE INDEX ix_venues_status_category ON showcase.venues (status, category);
WITH coordinates AS (
    SELECT x * 125 + y + 1 AS n,
           -118.344 + (x - 99.5) * 0.002 AS lng,
           34.0955 + (y - 62) * 0.002 AS lat
    FROM generate_series(0, 199) AS gx(x)
    CROSS JOIN generate_series(0, 124) AS gy(y)
)
INSERT INTO showcase.venues
    (id, slug, name, category, status, price_band, music_tags,
     experience_tags, minimum_age, city, region, centroid)
SELECT md5(n::text)::uuid, 'benchmark-venue-' || n, 'Benchmark Venue ' || n,
       'bar', 'active', (1 + n % 4)::smallint, ARRAY['house'],
       ARRAY['live_music'], 21, 'Los Angeles', 'CA',
       ST_SetSRID(ST_MakePoint(lng, lat), 4326)::geography
FROM coordinates;
ANALYZE showcase.venues;
SELECT count(*) AS total_venues,
       count(*) FILTER (WHERE ST_DWithin(centroid,
           ST_SetSRID(ST_MakePoint(-118.344, 34.0955), 4326)::geography,
           8000)) AS venues_within_8km
FROM showcase.venues;
COMMIT;
