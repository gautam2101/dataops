from pathlib import Path
from getpass import getpass

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa


# 1. Define secure directory
secrets_dir = Path.home() / ".dataops" / "secrets"
secrets_dir.mkdir(parents=True, exist_ok=True)

private_key_path = secrets_dir / "dbt_rsa_key.p8"
public_key_path = secrets_dir / "dbt_rsa_key.pub"


# 2. Prevent accidental key overwrite
if private_key_path.exists() or public_key_path.exists():
    raise FileExistsError(
        "dbt RSA keys already exist. "
        "Aborting to prevent accidental overwrite."
    )


# 3. Collect private key passphrase
passphrase = getpass("Enter dbt RSA key passphrase: ")
confirm_passphrase = getpass("Confirm passphrase: ")

if not passphrase:
    raise ValueError("Passphrase cannot be empty.")

if passphrase != confirm_passphrase:
    raise ValueError("Passphrases do not match.")


# 4. Generate RSA private key
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)


# 5. Serialize encrypted private key
private_key_bytes = private_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.BestAvailableEncryption(
        passphrase.encode("utf-8")
    )
)


# 6. Generate public key
public_key_bytes = private_key.public_key().public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)


# 7. Save keys without overwriting existing files
with private_key_path.open("xb") as file:
    file.write(private_key_bytes)

with public_key_path.open("xb") as file:
    file.write(public_key_bytes)


# 8. Display confirmation
print("\nDBT RSA keys generated successfully.")
print(f"Private key: {private_key_path}")
print(f"Public key: {public_key_path}")