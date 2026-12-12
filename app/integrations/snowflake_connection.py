
import os
from pathlib import Path

import snowflake.connector
from cryptography.hazmat.primitives import serialization


def get_snowflake_connection():

    key_path = (
        Path.home()
        / ".dataops"
        / "secrets"
        / "rsa_key.p8"
    )

    passphrase = os.environ["SNOWFLAKE_KEY_PASSPHRASE"]

    private_key = serialization.load_pem_private_key(
        key_path.read_bytes(),
        password=passphrase.encode()
    )

    private_key_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    return snowflake.connector.connect(
        account="KQRGMDV-NY67389",
        user="DATAOPS_USER",
        private_key=private_key_bytes,
        authenticator="SNOWFLAKE_JWT",
        role="DATAOPS_MONITOR_ROLE",
        warehouse="DATAOPS_WH",
        database="DATAOPS_DB",
        schema="MONITORING",
        login_timeout=30,
        network_timeout=60,
        enable_server_session_keep_alive_auto_detection=False,
        session_parameters={
            "QUERY_TAG": "DATAOPS_AI_MONITORING"
        }
    )
