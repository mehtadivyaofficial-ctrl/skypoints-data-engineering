import pytest

from src.utils.snowflake_connection import get_connection


@pytest.fixture(scope="module")
def connection():
    with get_connection() as conn:
        yield conn


def scalar(connection, query):
    with connection.cursor() as cursor:
        cursor.execute(query)
        return cursor.fetchone()[0]


def test_member_master_not_empty(connection):
    count = scalar(
        connection,
        """
        SELECT COUNT(*)
        FROM SKYPOINTS_DB.TARGET.MEMBER_MASTER
        """,
    )
    assert count > 0


def test_member_key_uniqueness(connection):
    duplicates = scalar(
        connection,
        """
        SELECT COUNT(*) - COUNT(DISTINCT MEMBER_KEY)
        FROM SKYPOINTS_DB.TARGET.MEMBER_MASTER
        """,
    )
    assert duplicates == 0


def test_mandatory_member_fields(connection):
    invalid = scalar(
        connection,
        """
        SELECT COUNT(*)
        FROM SKYPOINTS_DB.TARGET.MEMBER_MASTER
        WHERE MEMBER_NAME IS NULL
           OR MEMBER_ID IS NULL
           OR ENROLLMENT_DATE IS NULL
        """,
    )
    assert invalid == 0


def test_country_reconciliation(connection):
    mismatches = scalar(
        connection,
        """
        SELECT COUNT(*)
        FROM SKYPOINTS_DB.TARGET.MEMBER_MASTER M
        FULL OUTER JOIN
            SKYPOINTS_DB.TARGET.VW_ALL_COUNTRY_MEMBERS C
            ON M.MEMBER_KEY = C.MEMBER_KEY
        WHERE M.MEMBER_KEY IS NULL
           OR C.MEMBER_KEY IS NULL
           OR M.COUNTRY <> C.ROUTED_COUNTRY
           OR NOT EQUAL_NULL(M.RECORD_HASH, C.RECORD_HASH)
        """,
    )
    assert mismatches == 0


def test_country_member_uniqueness(connection):
    duplicates = scalar(
        connection,
        """
        SELECT COUNT(*) - COUNT(DISTINCT MEMBER_KEY)
        FROM SKYPOINTS_DB.TARGET.VW_ALL_COUNTRY_MEMBERS
        """,
    )
    assert duplicates == 0


def test_age_is_non_negative(connection):
    invalid = scalar(
        connection,
        """
        SELECT COUNT(*)
        FROM SKYPOINTS_DB.TARGET.MEMBER_MASTER
        WHERE AGE < 0
        """,
    )
    assert invalid == 0


def test_stale_member_calculation(connection):
    invalid = scalar(
        connection,
        """
        SELECT COUNT(*)
        FROM SKYPOINTS_DB.TARGET.MEMBER_MASTER
        WHERE NOT EQUAL_NULL(
            STALE_MEMBER,
            DATEDIFF(
                'day', LAST_FLIGHT_DATE, AS_OF_DATE
            ) > 90
        )
        """,
    )
    assert invalid == 0


def test_redemption_target_not_empty(connection):
    count = scalar(
        connection,
        """
        SELECT COUNT(*)
        FROM SKYPOINTS_DB.TARGET.REDEMPTIONS
        """,
    )
    assert count > 0


def test_redemption_uniqueness(connection):
    duplicates = scalar(
        connection,
        """
        SELECT COUNT(*) -
            COUNT(DISTINCT PARTNER, TXN_ID)
        FROM SKYPOINTS_DB.TARGET.REDEMPTIONS
        """,
    )
    assert duplicates == 0


def test_redemption_miles_valid(connection):
    invalid = scalar(
        connection,
        """
        SELECT COUNT(*)
        FROM SKYPOINTS_DB.TARGET.REDEMPTIONS
        WHERE MILES_REDEEMED IS NULL
           OR MILES_REDEEMED < 0
        """,
    )
    assert invalid == 0


def test_join_preserves_transaction_count(connection):
    target_count = scalar(
        connection,
        """
        SELECT COUNT(*)
        FROM SKYPOINTS_DB.TARGET.REDEMPTIONS
        """,
    )

    view_count = scalar(
        connection,
        """
        SELECT COUNT(*)
        FROM SKYPOINTS_DB.TARGET.VW_MEMBER_REDEMPTIONS
        """,
    )

    assert target_count == view_count


def test_join_preserves_total_miles(connection):
    target_miles = scalar(
        connection,
        """
        SELECT SUM(MILES_REDEEMED)
        FROM SKYPOINTS_DB.TARGET.REDEMPTIONS
        """,
    )

    view_miles = scalar(
        connection,
        """
        SELECT SUM(MILES_REDEEMED)
        FROM SKYPOINTS_DB.TARGET.VW_MEMBER_REDEMPTIONS
        """,
    )

    assert target_miles == view_miles
