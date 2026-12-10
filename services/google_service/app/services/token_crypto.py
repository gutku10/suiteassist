"""Encrypt and decrypt Google OAuth tokens at rest."""

from cryptography.fernet import Fernet, InvalidToken

from app.config import Settings


class TokenCryptoError(RuntimeError):
    """Raised when encryption configuration or ciphertext is invalid."""


def _fernet(settings: Settings) -> Fernet:
    key = settings.credentials_encryption_key.strip()
    if not key:
        raise TokenCryptoError(
            "CREDENTIALS_ENCRYPTION_KEY is not configured. "
            "Generate one with: python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\""
        )
    try:
        return Fernet(key.encode("utf-8"))
    except Exception as exc:  # noqa: BLE001 - surface config problems clearly
        raise TokenCryptoError("CREDENTIALS_ENCRYPTION_KEY is invalid") from exc


def encrypt_token(plaintext: str, settings: Settings) -> str:
    """Encrypt a token string for database storage."""
    return _fernet(settings).encrypt(plaintext.encode("utf-8")).decode("utf-8")


def decrypt_token(ciphertext: str, settings: Settings) -> str:
    """Decrypt a token previously stored by encrypt_token."""
    try:
        return _fernet(settings).decrypt(ciphertext.encode("utf-8")).decode("utf-8")
    except InvalidToken as exc:
        raise TokenCryptoError("Stored credential could not be decrypted") from exc
