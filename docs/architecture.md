# System Architecture

## Overview

SkyPoints follows a layered ELT architecture using Python
for ingestion and Snowflake for data transformation.

## Data Flow

Source Files -> Python Adapters -> Snowflake Stage
-> Raw Layer -> Validation -> Staging -> Target Layer

## Layer Responsibilities

| Layer | Responsibility |
|---|---|
| RAW | Preserve original payload and metadata |
| STAGING | Standardization and transformation |
| TARGET | Business-ready member and redemption data |
| QUARANTINE | Invalid records and rejection reasons |
| AUDIT | Batch tracking and quality monitoring |

## Design Principles

- Separation of ingestion and transformation.
- Preservation of original source records.
- Deterministic member selection.
- File-level replay protection.
- Traceable data quality decisions.
- Centralized member master for country routing.
