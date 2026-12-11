
# Source-to-Target Mapping

## 1. Purpose

This document defines the mapping and transformation rules for standardizing heterogeneous SkyPoints member profile feeds into a common Snowflake schema.

## 2. Source Inventory

| Source File | Format | Records | Country |
|---|---|---:|---|
| IND.xlsx | Excel | 3 | IND |
| USA.xlsx | Excel | 3 | USA |
| AUS.xlsx | Excel | 3 | AUS |
| Member profile feed | Pipe-delimited | PDF sample | Multiple |
| Redemption feed | Nested JSON | PDF sample | Multiple |

The flat-file and JSON examples are provided in the assessment document rather than as separate source files.

## 3. Member Profile Mapping

| Target Column | IND Source | USA Source | AUS Source | Flat File Source |
|---|---|---|---|---|
| MEMBER_NAME | Name | Name | Member Name | Member_Name |
| MEMBER_ID | ID | ID | Unique ID | Member_Id |
| ENROLLMENT_DATE | EnrollmentDate | EnrollmentDate | Date of Enrollment | Enrollment_Date |
| LAST_FLIGHT_DATE | Flight Date | FlightDate | Date of Flight | Last_Flight_Date |
| TIER_CODE | TierCode | TierCode | Tier Type | Tier_Code |
| AGENT_NAME | NULL | NULL | NULL | Agent_Name |
| STATE | NULL | NULL | NULL | State |
| COUNTRY | IND | USA | AUS | Country |
| POST_CODE | NULL | NULL | NULL | Not in sample header |
| DOB | DOB | NULL | Date of Birth | DOB |
| IS_ACTIVE | NULL | NULL | NULL | Is_Active |
| MEMBER_TYPE | Individual or Corporate | NULL | NULL | NULL |
| AGE | Derived | NULL | Derived | Derived |
| STALE_MEMBER | Derived | Derived | Derived | Derived |

## 4. Date Standardization

All valid dates are converted into Snowflake DATE values.

| Source | Input Format | Transformation |
|---|---|---|
| IND | Native Excel date | Convert to DATE |
| USA | Numeric MMDDYYYY | Left-pad to eight digits and parse |
| AUS | Native Excel date or text | Validate and convert to DATE |
| Flat File Enrollment | YYYYMMDD | Parse using explicit format |
| Flat File Last Flight | YYYYMMDD | Parse using explicit format |
| Flat File DOB | DDMMYYYY | Parse using documented assumption |

The flat-file DOB format is ambiguous and DDMMYYYY is an assessment-specific assumption.

Invalid mandatory dates are quarantined. Missing optional dates remain NULL.

## 5. Country Standardization

Country values are derived from the configured source file mapping for Excel feeds and the country field for flat-file feeds.

| Source Country | Standard Country | Target Table |
|---|---|---|
| IND | IND | TABLE_INDIA |
| USA | USA | TABLE_USA |
| AUS / AU | AUS | TABLE_AUSTRALIA |
| CAN | CAN | TABLE_CANADA |
| PHIL / PHL | PHL | TABLE_PHILIPPINES |

Missing or unsupported country codes are quarantined before country routing.

## 6. Derived Columns

### AGE

Calculate completed years between DOB and the configurable processing reference date.

- Missing DOB: NULL.
- Future DOB: invalid.
- Age must account for whether the birthday has occurred.

### STALE_MEMBER

TRUE when the number of days between LAST_FLIGHT_DATE and the processing reference date exceeds 90.

- More than 90 days: TRUE.
- Exactly 90 days or fewer: FALSE.
- Missing flight date: NULL.
- Future flight date: invalid.

## 7. Data Quality Rules

| Rule ID | Validation | Action |
|---|---|---|
| DQ001 | Missing member name | Quarantine |
| DQ002 | Missing member ID | Quarantine |
| DQ003 | Missing enrollment date | Quarantine |
| DQ004 | Invalid enrollment date | Quarantine |
| DQ005 | Invalid optional date | Set NULL and log warning |
| DQ006 | Future date of birth | Set NULL and log warning |
| DQ007 | Future flight date | Set NULL and log warning |
| DQ008 | Unsupported country | Quarantine |
| DQ009 | Field length violation | Quarantine |
| DQ010 | Duplicate current member key | Resolve or quarantine conflict |
| DQ011 | Missing optional attribute | Preserve NULL |
| DQ012 | Conflicting latest records | Quarantine conflict |

## 8. Observed Source Data Issues

- Member IDs are repeated across country files.
- Member names are not guaranteed to be globally unique.
- USA source does not provide DOB.
- AUS source contains a literal NULL value for DOB.
- AUS source contains an invalid enrollment date: 2021-13-13.
- USA source contains numeric dates with missing leading zeros.
- Source schemas and column names differ.
- Excel sources do not contain a country column.
- Source update timestamps are unavailable.
- The flat-file sample header omits Post Code.

## 9. Identity and Record Ordering

The assessment identifies Member Name as the key column.

For this demonstration, normalized member name is used as the assessment identity key.

Member ID is preserved as a source attribute rather than assumed to be globally unique.

Since source update timestamps are unavailable, Last Flight Date is used as a documented ordering proxy for the supplied Excel data.

Conflicting records with indistinguishable ordering are quarantined rather than arbitrarily selected.

Production implementation requires an authoritative global member identifier and reliable source change timestamps.

## 10. Redemption JSON Mapping

| JSON Path | Target Column | Data Type |
|---|---|---|
| member_id | MEMBER_ID | VARCHAR(18) |
| feed_date | FEED_DATE | DATE |
| redemptions[].txn_id | TXN_ID | VARCHAR |
| redemptions[].txn_date | TXN_DATE | DATE |
| redemptions[].partner | PARTNER | VARCHAR |
| redemptions[].miles_redeemed | MILES_REDEEMED | NUMBER |
| redemptions[].status | STATUS | VARCHAR |

Use Snowflake VARIANT and LATERAL FLATTEN to convert each redemption array element into a separate transaction row.

Partner and transaction ID form the proposed transaction key.

Member integration requires an unambiguous member ID mapping. Unmatched or ambiguous transactions are retained and flagged.

## 11. Audit Metadata

| Column | Purpose |
|---|---|
| SOURCE_SYSTEM | Source identification |
| SOURCE_FILE | File lineage |
| SOURCE_ROW_NUMBER | Record traceability |
| BATCH_ID | Batch identification |
| INGESTED_AT | Ingestion timestamp |
| SOURCE_FEED_DATE | Source feed date when available |
| SOURCE_UPDATED_AT | Source update time when available |
| RECORD_HASH | Change detection |
| AS_OF_DATE | Derived attribute reference date |

## 12. Engineering Decisions

- Preserve original source values in the raw layer.
- Standardize dates using explicit source-specific formats.
- Store member IDs as VARCHAR.
- Store postal codes as VARCHAR(5) to preserve leading zeros, deviating from the assessment INT specification.
- Preserve optional attributes as NULL instead of inventing values.
- Retain the additional member type attribute from the India source.
- Maintain a central current-state member master.
- Apply transactional country migration.
- Keep original assessment data outside public version control.
- Use synthetic fixtures for public automated tests.

## 13. Implementation Status

Mapping and transformation rules are defined.

Implementation, automated validation, and end-to-end execution are pending.
