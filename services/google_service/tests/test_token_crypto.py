"""Tests for credential encryption helpers."""

import pytest
from cryptography.fernet import Fernet

from app.config import Settings
from app.services.token_crypto import TokenCryptoError, decrypt_token, encrypt_token


def test_encrypt_decrypt_roundtrip():
    settings = Settings(credentials_encryption_key=Fernet.generate_key().decode())
    ciphertext = encrypt_token("secret-token", settings)
    assert ciphertext != "secret-token"
    assert decrypt_token(ciphertext, settings) == "secret-token"


def test_missing_key_raises():
    settings = Settings(credentials_encryption_key="")
    with pytest.raises(TokenCryptoError):
        encrypt_token("secret-token", settings)
