# Scalability and Security

## Current Approach

- Snowflake bulk COPY INTO ingestion.
- Set-based SQL transformations.
- SHA256 file-level replay protection.
- Warehouse auto-suspend and auto-resume.
- RSA key-pair authentication.
- Environment-based configuration.
- Audit and quarantine tables.

## Production Scaling Strategy

For billions of daily records:

- Use cloud object storage for landing.
- Partition incoming files by source and ingestion date.
- Parallelize ingestion using compressed files.
- Process only affected member keys incrementally.
- Evaluate Snowpipe or scheduled bulk COPY operations.
- Optimize warehouse sizing using query profiles.
- Introduce controlled concurrency and retry policies.
- Benchmark throughput, latency and compute consumption.

## Security Strategy

- Dedicated least-privilege service roles.
- Managed secret storage and key rotation.
- Column masking and access policies.
- Restricted access to raw and quarantine records.
- Data retention and deletion policies.

The assessment uses an administrative role.
Production security controls remain recommendations.

Billion-record throughput has not been benchmarked.
