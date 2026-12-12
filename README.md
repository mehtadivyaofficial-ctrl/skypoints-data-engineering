# SkyPoints | Global Airline Loyalty Data Platform

A data engineering solution for global airline loyalty
members and partner mileage redemption transactions.

## Business Objective

Consolidate heterogeneous member data, enforce data quality,
derive customer attributes, route members by country,
and integrate mileage redemption transactions.

## Architecture

```mermaid
flowchart TD
    A[Excel / Flat Files / JSON] --> B[Python Ingestion]
    B --> C[Snowflake Internal Stage]
    C --> D[Raw Layer]
    D --> E[Validation and Standardization]
    E --> F[Staging Layer]
    E --> Q[Quarantine]
    F --> G[Member Master]
    G --> H[Country Tables]
    F --> I[Redemption Transactions]
    G --> J[Member Redemption View]
    I --> J
    B --> K[Audit and Monitoring]
    E --> K
```

## Technology Stack

| Component | Technology |
|---|---|
| Programming | Python 3.12 |
| Data Warehouse | Snowflake |
| Transformation | SQL |
| Authentication | RSA Key Pair |
| Testing | Pytest |
| Code Quality | Ruff |
| CI | GitHub Actions |
| Version Control | Git |

## Core Capabilities

- Multi-format data ingestion
- Bulk loading using COPY INTO
- File-level idempotency using SHA256
- Data validation and quarantine
- Age and stale-member calculation
- Latest-record-wins deduplication
- Country-specific member routing
- Nested JSON redemption processing
- Member-redemption integration
- Batch monitoring and auditing
- Automated transformation execution

## Getting Started

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies from requirements.txt.
4. Configure .env using .env.example.
5. Configure Snowflake RSA authentication.
6. Execute sql/ddl scripts in numeric order.
7. Place authorized source files in data/raw.

## Pipeline Execution

    python -m src.ingestion.run_ingestion

    python -m src.run_pipeline --as-of-date 2026-12-11

## Testing

    python -m pytest tests/unit -v

    python -m pytest tests/integration -v -s

    python -m ruff check src config tests

## Expected Results

| Metric | Expected Count |
|---|---:|
| Raw members | 14 |
| Rejected members | 1 |
| Valid staging members | 13 |
| Unique members | 12 |
| Country-routed members | 12 |
| Redemption transactions | 2 |
| Total redemption miles | 17000 |

## Engineering Decisions and Limitations

- Member name is the assessment-defined business key.
- Last flight date is used as a recency proxy.
- Missing optional attributes remain NULL.
- Original assessment data and credentials are excluded
  from the public repository.
- Synthetic fixtures represent flat-file and JSON feeds.
- Production-scale benchmarking remains outstanding.
- Full pipeline atomicity and final automated verification
  are pending.

The expected results above are reconciliation targets,
not confirmed automated test results.

## Documentation

- [Architecture](docs/architecture.md)
- [Source Mapping](docs/source_to_target_mapping.md)
- [Business Rules](docs/business_rules.md)
- [Engineering Decisions](docs/engineering_decisions.md)
- [Scalability and Security](docs/scalability_and_security.md)
- [AI Usage](docs/ai_usage.md)
- [Operational Runbook](docs/runbook.md)

## Author

Divya Mehta

## Verified Business Reconciliation

The assessment dataset was processed in Snowflake,
and the following reconciliation results were observed.

| Metric | Expected | Actual | Status |
|---|---:|---:|---|
| Raw member records | 14 | 14 | PASS |
| Valid staging records | 13 | 13 | PASS |
| Rejected member records | 1 | 1 | PASS |
| Unique member profiles | 12 | 12 | PASS |
| Country-routed members | 12 | 12 | PASS |
| Redemption transactions | 2 | 2 | PASS |
| Total redeemed miles | 17000 | 17000 | PASS |
| Matched redemptions | 2 | 2 | PASS |

### Idempotency Verification

- Total observed ingestion runs: 5
- Successful ingestion runs: 5
- Initial files processed: 5
- Subsequent replay runs: 4
- Files skipped per replay: 5
- Failed files: 0

All eight business reconciliation metrics matched
the expected results.

These results demonstrate functional correctness
for the observed assessment dataset. Production-scale
performance and additional edge-case testing remain
separate validation activities.

## Final Automated Verification

| Validation | Result |
|---|---|
| SQL transformation scripts | 22/22 Passed |
| Snowflake integration tests | 12/12 Passed |
| GitHub CI workflows | 5/5 Successful |
| Business reconciliation | 8/8 Passed |
| Ingestion runs | 5/5 Successful |
| Git history sensitive filename check | Passed |

Integration test execution time: 13.36 seconds.

The automated transformation pipeline completed
successfully against Snowflake.

Production-scale benchmarking, full pipeline
atomicity, comprehensive secret scanning and
additional migration regression coverage remain
documented limitations.



