import os

from datetime import datetime, timedelta, timezone

import jwt

from dotenv import load_dotenv
from pwdlib import PasswordHash
from jwt.exceptions import InvalidTokenError


load_dotenv()

secret_key_env = os.getenv("SECRET_KEY")

if not secret_key_env or len(secret_key_env) < 32:
    raise RuntimeError(
        "SECRET_KEY no configurada o demasiado corta"
    )

SECRET_KEY: str = secret_key_env

ALGORITHM = os.getenv("ALGORITHM", "HS256")

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:

    return password_hash.hash(password)


def verify_password(
    password: str,
    hashed_password: str
) -> bool:

    return password_hash.verify(
        password,
        hashed_password
    )


def create_access_token(user_id: int) -> str:

    ahora = datetime.now(timezone.utc)

    expiracion = ahora + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "iat": ahora,
        "exp": expiracion
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def decode_access_token(token: str) -> int | None:

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={
                "require": ["sub", "iat", "exp"]
            }
        )

        user_id = int(payload["sub"])

        if user_id <= 0:
            return None

        return user_id

    except (
        InvalidTokenError,
        ValueError,
        TypeError,
        KeyError
    ):
        return None