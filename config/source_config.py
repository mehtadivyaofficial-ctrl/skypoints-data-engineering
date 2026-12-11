"""Source configurations for SkyPoints member ingestion."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SourceConfig:
    """Configuration for an individual Excel source."""

    source_system: str
    country: str
    sheet_name: str
    column_mapping: dict[str, str]


EXCEL_SOURCES: dict[str, SourceConfig] = {
    "IND.xlsx": SourceConfig(
        source_system="IND_EXCEL",
        country="IND",
        sheet_name="in",
        column_mapping={
            "ID": "member_id",
            "Name": "member_name",
            "DOB": "dob",
            "TierCode": "tier_code",
            "EnrollmentDate": "enrollment_date",
            "Individual or Corporate": "member_type",
            "Flight Date": "last_flight_date",
        },
    ),
    "USA.xlsx": SourceConfig(
        source_system="USA_EXCEL",
        country="USA",
        sheet_name="in",
        column_mapping={
            "ID": "member_id",
            "Name": "member_name",
            "TierCode": "tier_code",
            "EnrollmentDate": "enrollment_date",
            "FlightDate": "last_flight_date",
        },
    ),
    "AUS.xlsx": SourceConfig(
        source_system="AUS_EXCEL",
        country="AUS",
        sheet_name="Sheet1",
        column_mapping={
            "Unique ID": "member_id",
            "Member Name": "member_name",
            "Tier Type": "tier_code",
            "Date of Birth": "dob",
            "Date of Enrollment": "enrollment_date",
            "Date of Flight": "last_flight_date",
        },
    ),
}
