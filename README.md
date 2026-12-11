
# SkyPoints — Global Loyalty Data Engineering Pipeline

## Project Overview

SkyPoints is a data engineering assessment project designed to build a reliable, scalable, and maintainable data pipeline for global airline loyalty member profiles and redemption transactions.

The proposed solution integrates heterogeneous source data, standardizes member profiles, enforces data quality rules, manages country-level member migration, and processes nested JSON redemption data using Python and Snowflake.

## Project Objectives

- Ingest Excel, pipe-delimited flat files, and JSON data.
- Standardize heterogeneous source schemas.
- Validate mandatory fields and business rules.
- Calculate member age and stale membership indicators.
- Implement incremental processing and deduplication.
- Maintain country-specific member tables.
- Handle member migration using latest-record-wins logic.
- Flatten nested JSON redemption transactions.
- Integrate member profiles with redemption data.
- Support auditability, idempotency, and failure recovery.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Ingestion and pipeline orchestration |
| Snowflake | Cloud data warehouse |
| SQL | Data transformations and validation |
| OpenPyXL | Excel file processing |
| Pytest | Automated testing |
| Ruff | Code quality and formatting |
| Git and GitHub | Version control |
| GitHub Actions | Continuous integration |

## Proposed Architecture

Source Systems
    -> Python Ingestion
    -> Snowflake Internal Stage
    -> Raw Layer
    -> Staging and Data Quality
    -> Member Master
    -> Country-Specific Tables
    -> Member and Redemption Integration

## Repository Structure

```text
skypoints-data-engineering/
├── .github/workflows/
├── config/
├── data/
│   ├── raw/
│   └── fixtures/
├── docs/
├── logs/
├── sql/
│   ├── ddl/
│   ├── transformations/
│   └── quality/
├── src/
│   ├── ingestion/
│   ├── validation/
│   └── utils/
├── tests/
│   ├── unit/
│   └── integration/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Engineering Principles

- Modular and maintainable code
- Separation of concerns
- Configuration-driven processing
- Incremental and idempotent data loads
- Transactional data consistency
- Automated testing
- Secure credential management
- Data quality and operational observability

## Data Privacy

Original assessment files and Snowflake credentials are excluded from version control. Synthetic fixtures will be used for publicly available tests and demonstrations.

## Known Source Limitations

The supplied datasets do not provide an authoritative global member identifier or a reliable source update timestamp. Identity resolution and record ordering assumptions will be documented explicitly.

## Development Status

Work in progress.

The project is being developed incrementally. Implementation details, setup instructions, test results, architecture decisions, and execution evidence will be added as development progresses.

## Author

Divya Mehta — Data Engineer
