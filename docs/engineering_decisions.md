# Engineering Decisions

| Decision | Rationale |
|---|---|
| Snowflake ELT | Set-based warehouse processing |
| Python adapters | Isolate source-specific logic |
| VARIANT payload | Preserve original source representation |
| Member master | Centralized current member state |
| Physical country tables | Meet assessment requirements |
| SHA256 checksum | Detect previously loaded files |
| Quarantine | Preserve rejected records |
| Configurable processing date | Reproducible transformations |
| Lightweight orchestration | Reduce infrastructure complexity |
| Synthetic fixtures | Protect original assessment data |

## Trade-offs

The Python runner avoids unnecessary orchestration
infrastructure for the assessment.

Member name is not a reliable production identity key.

The member master merge and country routing are not
yet implemented as one atomic transaction.

Production deployment requires stronger concurrency
control, retry policies and operational alerting.
