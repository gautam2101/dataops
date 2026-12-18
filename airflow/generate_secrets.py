
import secrets
from pathlib import Path

from cryptography.fernet import Fernet


env_path = Path(__file__).resolve().parent / ".env"

# Prevent accidental credential replacement
if env_path.exists():
    raise FileExistsError(
        ".env already exists. Refusing to overwrite."
    )

# Generate secure credentials
postgres_password = secrets.token_hex(24)

fernet_key = Fernet.generate_key().decode()

secret_key = secrets.token_hex(32)

# PostgreSQL connection string
db_conn = (
    f"postgresql+psycopg2://airflow:"
    f"{postgres_password}@postgres:5432/airflow"
)

# Prepare environment variables
env_content = (
    f"POSTGRES_PASSWORD={postgres_password}\n"
    f"AIRFLOW_DB_CONN={db_conn}\n"
    f"AIRFLOW_FERNET_KEY={fernet_key}\n"
    f"AIRFLOW_SECRET_KEY={secret_key}\n"
)

# Create environment file
with env_path.open("x", encoding="utf-8") as file:
    file.write(env_content)

print("Airflow environment file created successfully.")
print("Credentials and encryption keys generated.")
print("Location:", env_path)
