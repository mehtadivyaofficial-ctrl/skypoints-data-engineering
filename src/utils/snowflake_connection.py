"""Reusable Snowflake connection using RSA key-pair authentication."""

import os
from getpass import getpass
from pathlib import Path

import snowflake.connector
from cryptography.hazmat.primitives import serialization
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Create a secure Snowflake connection."""

    required_variables = [
        "SNOWFLAKE_ACCOUNT",
        "SNOWFLAKE_USER",
        "SNOWFLAKE_ROLE",
        "SNOWFLAKE_WAREHOUSE",
        "SNOWFLAKE_DATABASE",
        "SNOWFLAKE_PRIVATE_KEY_PATH",
    ]

    missing = [key for key in required_variables if not os.getenv(key)]

    if missing:
        raise ValueError(f"Missing environment variables: {', '.join(missing)}")

    key_path = Path(os.environ["SNOWFLAKE_PRIVATE_KEY_PATH"]).expanduser()

    if not key_path.is_file():
        raise FileNotFoundError(f"Private key not found: {key_path}")

    passphrase = getpass("Enter private key passphrase: ").encode()

    private_key = serialization.load_pem_private_key(
        key_path.read_bytes(),
        password=passphrase,
    )

    private_key_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )

    return snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        role=os.environ["SNOWFLAKE_ROLE"],
        warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
        database=os.environ["SNOWFLAKE_DATABASE"],
        authenticator="SNOWFLAKE_JWT",
        private_key=private_key_bytes,
        login_timeout=60,
    )


if __name__ == "__main__":
    with get_connection() as conn, conn.cursor() as cursor:
        cursor.execute("SELECT CURRENT_DATABASE(), CURRENT_WAREHOUSE()")

        print("Snowflake connection successful!")
        print(cursor.fetchone())
