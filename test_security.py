from src.config.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


def main():

    password = "PruebaSegura123"

    hashed = hash_password(password)

    assert hashed != password

    print("Hash generado correctamente")

    assert verify_password(password, hashed)

    print("Password correcta: True")

    assert not verify_password("incorrecta", hashed)

    print("Password incorrecta: False")

    token = create_access_token(1)

    print("Token JWT generado")

    user_id = decode_access_token(token)

    assert user_id == 1

    print("ID obtenido del token:", user_id)

    assert decode_access_token("token-falso") is None

    print("Token falso rechazado")

    print("\nTodas las pruebas OK")


if __name__ == "__main__":
    main()