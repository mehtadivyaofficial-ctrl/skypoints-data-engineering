MERGE INTO SKYPOINTS_DB.AUDIT.DATA_QUALITY_RESULTS T

USING (
    WITH rules AS (
        SELECT COLUMN1 AS RULE_ID,
               COLUMN2 AS RULE_NAME
        FROM VALUES
            ('DQ001', 'Missing member name'),
            ('DQ002', 'Missing member ID'),
            ('DQ003', 'Missing enrollment date'),
            ('DQ004', 'Invalid enrollment date'),
            ('DQ008', 'Unsupported country'),
            ('DQ009', 'Mandatory field length violation')
    ),

    metrics AS (
        SELECT
            V.BATCH_ID,
            R.RULE_ID,
            R.RULE_NAME,
            COUNT(*) AS TOTAL_RECORDS,
            SUM(
                IFF(V.RULE_ID = R.RULE_ID, 1, 0)
            ) AS FAILED_RECORDS

        FROM SKYPOINTS_DB.STAGING.VW_MEMBER_VALIDATION V
        CROSS JOIN rules R
        GROUP BY 1, 2, 3
    )

    SELECT
        *,
        'ERROR' AS SEVERITY,
        IFF(FAILED_RECORDS = 0, 'PASS', 'FAIL') AS STATUS
    FROM metrics
) S

ON T.BATCH_ID = S.BATCH_ID
AND T.RULE_ID = S.RULE_ID
AND T.TARGET_OBJECT = 'RAW_MEMBERS'

WHEN MATCHED THEN UPDATE SET
    T.TOTAL_RECORDS = S.TOTAL_RECORDS,
    T.FAILED_RECORDS = S.FAILED_RECORDS,
    T.STATUS = S.STATUS,
    T.CHECKED_AT = CURRENT_TIMESTAMP()

WHEN NOT MATCHED THEN INSERT (
    BATCH_ID,
    RULE_ID,
    RULE_NAME,
    TARGET_OBJECT,
    TOTAL_RECORDS,
    FAILED_RECORDS,
    SEVERITY,
    STATUS
)
VALUES (
    S.BATCH_ID,
    S.RULE_ID,
    S.RULE_NAME,
    'RAW_MEMBERS',
    S.TOTAL_RECORDS,
    S.FAILED_RECORDS,
    S.SEVERITY,
    S.STATUS
);
