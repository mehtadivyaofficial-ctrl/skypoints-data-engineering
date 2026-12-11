CREATE OR REPLACE VIEW
SKYPOINTS_DB.STAGING.VW_MEMBER_OPTIONAL_VALIDATION AS

WITH extracted AS (
    SELECT
        V.*,

        SKYPOINTS_DB.STAGING.CLEAN_TEXT(
            CASE SOURCE_SYSTEM
                WHEN 'AUS_EXCEL'
                    THEN RAW_PAYLOAD:"Date of Birth"::VARCHAR
                ELSE RAW_PAYLOAD:DOB::VARCHAR
            END
        ) AS DOB_RAW,

        SKYPOINTS_DB.STAGING.CLEAN_TEXT(
            CASE SOURCE_SYSTEM
                WHEN 'AUS_EXCEL'
                    THEN RAW_PAYLOAD:"Date of Flight"::VARCHAR
                WHEN 'IND_EXCEL'
                    THEN RAW_PAYLOAD:"Flight Date"::VARCHAR
                WHEN 'USA_EXCEL'
                    THEN RAW_PAYLOAD:FlightDate::VARCHAR
                WHEN 'MEMBER_FLAT_FILE'
                    THEN RAW_PAYLOAD:Last_Flight_Date::VARCHAR
            END
        ) AS FLIGHT_RAW

    FROM SKYPOINTS_DB.STAGING.VW_MEMBER_VALIDATION V
    WHERE RULE_ID IS NULL
),

parsed AS (
    SELECT
        *,

        SKYPOINTS_DB.STAGING.PARSE_SOURCE_DATE(
            DOB_RAW,
            CASE SOURCE_SYSTEM
                WHEN 'MEMBER_FLAT_FILE' THEN 'DDMMYYYY'
                ELSE 'ISO'
            END
        ) AS PARSED_DOB,

        SKYPOINTS_DB.STAGING.PARSE_SOURCE_DATE(
            FLIGHT_RAW,
            CASE SOURCE_SYSTEM
                WHEN 'USA_EXCEL' THEN 'MMDDYYYY'
                WHEN 'MEMBER_FLAT_FILE' THEN 'YYYYMMDD'
                ELSE 'ISO'
            END
        ) AS PARSED_FLIGHT

    FROM extracted
)

SELECT
    *,

    CASE
        WHEN DOB_RAW IS NULL THEN 'DQ011'
        WHEN PARSED_DOB IS NULL THEN 'DQ005'
        ELSE NULL
    END AS DOB_WARNING,

    CASE
        WHEN FLIGHT_RAW IS NULL THEN 'DQ011'
        WHEN PARSED_FLIGHT IS NULL THEN 'DQ005'
        ELSE NULL
    END AS FLIGHT_WARNING

FROM parsed;
