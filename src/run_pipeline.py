import argparse
import logging
from datetime import date
from pathlib import Path

from src.utils.snowflake_connection import get_connection

ROOT = Path(__file__).resolve().parents[1]

SQL_FILES = [
    "sql/quality/01_quality_functions.sql",
    "sql/quality/02_member_validation.sql",
    "sql/quality/03_optional_validation.sql",
    "sql/quality/04_quality_audit.sql",
    "sql/quality/05_quarantine_members.sql",
    "sql/transformations/01_transform_members.sql",
    "sql/transformations/02_deduplicate_members.sql",
    "sql/quality/06_conflict_quarantine.sql",
    "sql/quality/07_uniqueness_audit.sql",
    "sql/transformations/03_merge_member_master.sql",
    "sql/transformations/04_route_members_by_country.sql",
    "sql/transformations/05_country_validation.sql",
    "sql/transformations/06_flatten_redemptions.sql",
    "sql/quality/08_redemption_validation.sql",
    "sql/quality/09_redemption_quarantine.sql",
    "sql/transformations/07_stage_redemptions.sql",
    "sql/transformations/08_deduplicate_redemptions.sql",
    "sql/transformations/09_merge_redemptions.sql",
    "sql/quality/10_redemption_audit.sql",
    "sql/transformations/10_resolve_member_identity.sql",
    "sql/transformations/11_member_redemption_view.sql",
    "sql/monitoring/01_pipeline_monitoring.sql",
]

logger = logging.getLogger(__name__)


def validate_files():
    invalid = [
        name for name in SQL_FILES
        if not (ROOT / name).is_file()
        or not (ROOT / name).read_text(
            encoding="utf-8-sig"
        ).strip()
    ]

    if invalid:
        raise FileNotFoundError(
            "Missing or empty SQL files:\n"
            + "\n".join(invalid)
        )


def run_transformations(as_of_date):
    validate_files()

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SET AS_OF_DATE = %s",
                (as_of_date.isoformat(),),
            )

        for name in SQL_FILES:
            logger.info("Executing: %s", name)
            sql = (ROOT / name).read_text(
                encoding="utf-8-sig"
            )

            try:
                for cursor in connection.execute_string(sql):
                    cursor.close()

                connection.commit()
                logger.info("SUCCESS: %s", name)

            except Exception:
                connection.rollback()
                logger.exception("FAILED: %s", name)
                raise

    logger.info("Transformation pipeline completed")


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--as-of-date",
        type=date.fromisoformat,
        default=date.today(),
    )
    args = parser.parse_args()
    run_transformations(args.as_of_date)


if __name__ == "__main__":
    main()
