SET AS_OF_DATE = '2026-12-11';

MERGE INTO SKYPOINTS_DB.STAGING.STG_MEMBERS T
USING (
    WITH standardized AS (
        SELECT
            RAW_RECORD_ID,
            UPPER(TRIM(MEMBER_NAME)) AS MEMBER_KEY,
            MEMBER_NAME,
            MEMBER_ID,
            ENROLLMENT_DATE,

            CASE
                WHEN PARSED_FLIGHT <= TO_DATE($AS_OF_DATE)
                THEN PARSED_FLIGHT
                ELSE NULL
            END AS LAST_FLIGHT_DATE,

            UPPER(SKYPOINTS_DB.STAGING.CLEAN_TEXT(
                CASE SOURCE_SYSTEM
                    WHEN 'AUS_EXCEL'
                        THEN RAW_PAYLOAD:"Tier Type"::VARCHAR
                    WHEN 'MEMBER_FLAT_FILE'
                        THEN RAW_PAYLOAD:Tier_Code::VARCHAR
                    ELSE RAW_PAYLOAD:TierCode::VARCHAR
                END
            )) AS TIER_CODE,

            SKYPOINTS_DB.STAGING.CLEAN_TEXT(
                RAW_PAYLOAD:Agent_Name::VARCHAR
            ) AS AGENT_NAME,

            SKYPOINTS_DB.STAGING.CLEAN_TEXT(
                RAW_PAYLOAD:State::VARCHAR
            ) AS STATE,

            COUNTRY,

            SKYPOINTS_DB.STAGING.CLEAN_TEXT(
                RAW_PAYLOAD:Post_Code::VARCHAR
            ) AS POST_CODE,

            CASE
                WHEN PARSED_DOB <= TO_DATE($AS_OF_DATE)
                THEN PARSED_DOB
                ELSE NULL
            END AS DOB,

            UPPER(SKYPOINTS_DB.STAGING.CLEAN_TEXT(
                RAW_PAYLOAD:Is_Active::VARCHAR
            )) AS IS_ACTIVE,

            UPPER(SKYPOINTS_DB.STAGING.CLEAN_TEXT(
                RAW_PAYLOAD:"Individual or Corporate"::VARCHAR
            )) AS MEMBER_TYPE,

            SOURCE_SYSTEM,
            SOURCE_FILE,
            SOURCE_ROW_NUMBER,
            SOURCE_FEED_DATE,
            SOURCE_UPDATED_AT,
            BATCH_ID,
            RECORD_HASH,
            TO_DATE($AS_OF_DATE) AS AS_OF_DATE,
            INGESTED_AT

        FROM SKYPOINTS_DB.STAGING.VW_MEMBER_OPTIONAL_VALIDATION
    )

    SELECT
        *,

        CASE
            WHEN DOB IS NULL THEN NULL
            ELSE DATEDIFF('year', DOB, AS_OF_DATE)
                - IFF(
                    DATEADD(
                        'year',
                        DATEDIFF('year', DOB, AS_OF_DATE),
                        DOB
                    ) > AS_OF_DATE,
                    1,
                    0
                )
        END AS AGE,

        CASE
            WHEN LAST_FLIGHT_DATE IS NULL THEN NULL
            ELSE DATEDIFF(
                'day',
                LAST_FLIGHT_DATE,
                AS_OF_DATE
            ) > 90
        END AS STALE_MEMBER

    FROM standardized

    WHERE COALESCE(LENGTH(TIER_CODE), 0) <= 5
      AND COALESCE(LENGTH(AGENT_NAME), 0) <= 255
      AND COALESCE(LENGTH(STATE), 0) <= 5
      AND COALESCE(LENGTH(POST_CODE), 0) <= 5
      AND COALESCE(LENGTH(IS_ACTIVE), 0) <= 1
      AND COALESCE(LENGTH(MEMBER_TYPE), 0) <= 1

) S

ON T.RAW_RECORD_ID = S.RAW_RECORD_ID

WHEN MATCHED THEN UPDATE SET
    T.AGE = S.AGE,
    T.STALE_MEMBER = S.STALE_MEMBER,
    T.DOB = S.DOB,
    T.LAST_FLIGHT_DATE = S.LAST_FLIGHT_DATE,
    T.AS_OF_DATE = S.AS_OF_DATE,
    T.PROCESSED_AT = CURRENT_TIMESTAMP()

WHEN NOT MATCHED THEN INSERT (
    RAW_RECORD_ID,
    MEMBER_KEY,
    MEMBER_NAME,
    MEMBER_ID,
    ENROLLMENT_DATE,
    LAST_FLIGHT_DATE,
    TIER_CODE,
    AGENT_NAME,
    STATE,
    COUNTRY,
    POST_CODE,
    DOB,
    IS_ACTIVE,
    MEMBER_TYPE,
    AGE,
    STALE_MEMBER,
    SOURCE_SYSTEM,
    SOURCE_FILE,
    SOURCE_ROW_NUMBER,
    SOURCE_FEED_DATE,
    SOURCE_UPDATED_AT,
    BATCH_ID,
    RECORD_HASH,
    AS_OF_DATE,
    INGESTED_AT
)
VALUES (
    S.RAW_RECORD_ID,
    S.MEMBER_KEY,
    S.MEMBER_NAME,
    S.MEMBER_ID,
    S.ENROLLMENT_DATE,
    S.LAST_FLIGHT_DATE,
    S.TIER_CODE,
    S.AGENT_NAME,
    S.STATE,
    S.COUNTRY,
    S.POST_CODE,
    S.DOB,
    S.IS_ACTIVE,
    S.MEMBER_TYPE,
    S.AGE,
    S.STALE_MEMBER,
    S.SOURCE_SYSTEM,
    S.SOURCE_FILE,
    S.SOURCE_ROW_NUMBER,
    S.SOURCE_FEED_DATE,
    S.SOURCE_UPDATED_AT,
    S.BATCH_ID,
    S.RECORD_HASH,
    S.AS_OF_DATE,
    S.INGESTED_AT
);
