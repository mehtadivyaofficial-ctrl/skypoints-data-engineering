EXECUTE IMMEDIATE $$
DECLARE
    country_tables CURSOR FOR
        SELECT COLUMN1 AS COUNTRY_CODE,
               COLUMN2 AS TABLE_NAME
        FROM VALUES
            ('IND', 'TABLE_INDIA'),
            ('USA', 'TABLE_USA'),
            ('AUS', 'TABLE_AUSTRALIA'),
            ('CAN', 'TABLE_CANADA'),
            ('PHL', 'TABLE_PHILIPPINES');

    target_table VARCHAR;
    country_code VARCHAR;

BEGIN
    BEGIN TRANSACTION;

    FOR rec IN country_tables DO

        target_table :=
            'SKYPOINTS_DB.TARGET.' || rec.TABLE_NAME;

        country_code := rec.COUNTRY_CODE;

        DELETE FROM IDENTIFIER(:target_table) T
        WHERE EXISTS (
            SELECT 1
            FROM SKYPOINTS_DB.TARGET.MEMBER_MASTER M
            WHERE M.MEMBER_KEY = T.MEMBER_KEY
              AND M.COUNTRY <> :country_code
        );

        MERGE INTO IDENTIFIER(:target_table) T

        USING (
            SELECT *
            FROM SKYPOINTS_DB.TARGET.MEMBER_MASTER
            WHERE COUNTRY = :country_code
        ) S

        ON T.MEMBER_KEY = S.MEMBER_KEY

        WHEN MATCHED THEN UPDATE ALL BY NAME

        WHEN NOT MATCHED THEN INSERT ALL BY NAME;

    END FOR;

    COMMIT;

    RETURN 'Country routing completed successfully';

EXCEPTION
    WHEN OTHER THEN
        ROLLBACK;
        RAISE;
END;
$$;
