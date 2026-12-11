# Business Rules

## Member Rules

- Member name, member ID and enrollment date are mandatory.
- Member name is the assessment-defined business key.
- Normalize country aliases AU and PHIL to AUS and PHL.
- Calculate age in completed years.
- Mark members stale after more than 90 days without a flight.
- Preserve NULL for missing optional attributes.
- Quarantine invalid mandatory records.
- Select the latest available member version.

## Redemption Rules

- Flatten nested JSON redemption arrays.
- Validate transaction identifiers, dates, miles and status.
- Use partner and transaction ID as the transaction key.
- Prefer newer feed dates.
- Preserve unmatched and ambiguous transactions.

## Source Assumptions

- Workbook country is derived from source configuration.
- Last flight date is used as a recency proxy.
- USA numeric dates follow MMDDYYYY.
- Flat-file DOB follows DDMMYYYY.
- Identical normalized names are treated as the same
  member for assessment purposes, not verified identity.
