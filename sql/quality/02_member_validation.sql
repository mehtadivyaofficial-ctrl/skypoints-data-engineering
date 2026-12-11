CREATE OR REPLACE VIEW
SKYPOINTS_DB.STAGING.VW_MEMBER_VALIDATION AS

WITH extracted AS (
    SELECT
        R.*,

        SKYPOINTS_DB.STAGING.CLEAN_TEXT(
            CASE
                WHEN SOURCE_SYSTEM = 'AUS_EXCEL'
                    THEN RAW_PAYLOAD:"Member Name"::VARCHAR
                WHEN SOURCE_SYSTEM = 'MEMBER_FLAT_FILE'
                    THEN RAW_PAYLOAD:Member_Name::VARCHAR
                ELSE RAW_PAYLOAD:Name::VARCHAR
            END
        ) AS MEMBER_NAME,

        SKYPOINTS_DB.STAGING.CLEAN_TEXT(
            CASE
                WHEN SOURCE_SYSTEM = 'AUS_EXCEL'
                    THEN RAW_PAYLOAD:"Unique ID"::VARCHAR
                WHEN SOURCE_SYSTEM = 'MEMBER_FLAT_FILE'
                    THEN RAW_PAYLOAD:Member_Id::VARCHAR
                ELSE RAW_PAYLOAD:ID::VARCHAR
            END
        ) AS MEMBER_ID,

        SKYPOINTS_DB.STAGING.CLEAN_TEXT(
            CASE
                WHEN SOURCE_SYSTEM = 'AUS_EXCEL'
                    THEN RAW_PAYLOAD:"Date of Enrollment"::VARCHAR
                WHEN SOURCE_SYSTEM = 'MEMBER_FLAT_FILE'
                    THEN RAW_PAYLOAD:Enrollment_Date::VARCHAR
                ELSE RAW_PAYLOAD:EnrollmentDate::VARCHAR
            END
        ) AS ENROLLMENT_RAW,

        CASE SOURCE_SYSTEM
            WHEN 'USA_EXCEL' THEN 'MMDDYYYY'
            WHEN 'MEMBER_FLAT_FILE' THEN 'YYYYMMDD'
            ELSE 'ISO'
        END AS ENROLLMENT_FORMAT,

        SKYPOINTS_DB.STAGING.NORMALIZE_COUNTRY(
            CASE SOURCE_SYSTEM
                WHEN 'IND_EXCEL' THEN 'IND'
                WHEN 'USA_EXCEL' THEN 'USA'
                WHEN 'AUS_EXCEL' THEN 'AUS'
                WHEN 'MEMBER_FLAT_FILE'
                    THEN RAW_PAYLOAD:Country::VARCHAR
            END
        ) AS COUNTRY

    FROM SKYPOINTS_DB.RAW.RAW_MEMBERS R
),

parsed AS (
    SELECT
        *,
        SKYPOINTS_DB.STAGING.PARSE_SOURCE_DATE(
            ENROLLMENT_RAW,
            ENROLLMENT_FORMAT
        ) AS ENROLLMENT_DATE
    FROM extracted
)

SELECT
    *,
    CASE
        WHEN MEMBER_NAME IS NULL THEN 'DQ001'
        WHEN MEMBER_ID IS NULL THEN 'DQ002'
        WHEN ENROLLMENT_RAW IS NULL THEN 'DQ003'
        WHEN ENROLLMENT_DATE IS NULL THEN 'DQ004'
        WHEN COUNTRY IS NULL THEN 'DQ008'
        WHEN LENGTH(MEMBER_NAME) > 255
          OR LENGTH(MEMBER_ID) > 18 THEN 'DQ009'
        ELSE NULL
    END AS RULE_ID
FROM parsed;
