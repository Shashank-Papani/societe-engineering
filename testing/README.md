# Testing and software quality

Verification snapshot: December 16, 2026. These results were collected locally after the geospatial query optimization.

## Results

| Check | Result | Original terminal screenshot |
|---|---|---|
| Backend tests | 489 passed, 3 intentionally skipped, 0 failed | [Backend coverage](../evidence/originals/testing/backend-coverage.webp) |
| Dedicated migration suite | 9 passed, 0 failed | [Database migrations](../evidence/originals/testing/database-migrations.webp) |
| Mobile tests | 391 passed, 0 failed, 122 suites | [Mobile tests](../evidence/originals/testing/mobile-tests.webp) |
| Distinct test cases passed across suites | 883 | See counting note below |
| Backend statement coverage | 74.64% (75% rounded) | [Coverage report](../evidence/originals/testing/backend-coverage.webp) |

**Counting note:** Six of the nine migration tests already run in the regular backend suite. The remaining three round-trip tests are intentionally skipped during the regular run and exercised in the dedicated migration environment. The distinct count is therefore 489 + 3 + 391 = 883, not 889. These are separate runs, not a single test invocation.

## Backend coverage

| Metric | Value |
|---|---:|
| Executable Python statements | 11,118 |
| Executed statements | 8,298 |
| Uncovered statements | 2,820 |
| Statement coverage | 74.64% |

Coverage includes backend application and worker source. It does not measure mobile or branch coverage, and the separately executed migration suite is not included in this coverage run. Some worker entry points and worker modules remain unexercised by the measured suite.

## Verification workflow

The private application repository provides these commands:

```bash
make coverage
make test-migrations
make test-mobile
make verify
```

The full verification workflow combines backend and mobile tests, migration validation, linting, static type checking, and OpenAPI contract checks. Test execution uses dedicated PostgreSQL databases, separate Valkey logical databases, and separate object storage buckets. These environments share local infrastructure; they are not independent production deployments.

## Testing strategy

- Backend integration and regression testing using Pytest.
- Geospatial search correctness, distance ordering, radius boundaries, and cursor pagination.
- Authentication, authorization, and distributed state verification.
- Media processing and moderation checks.
- Database migration chain and round-trip validation for selected revisions.
- Automated mobile testing using the Node.js test runner.

## Limitations

The screenshots record local test runs, not production reliability or complete behavioral correctness. Warnings remain in the backend and migration runs (including a dependency deprecation warning) and the mobile run (Node.js module-type warnings). The screenshots are preserved exactly as uploaded, with no cropping or redaction. The complete application source and test suite remain private, so the commands above document the workflow rather than a runnable test suite in this public repository.
