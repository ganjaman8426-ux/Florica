from app import auth


def test_password_hash_and_verify():
    h = auth.hash_password("secret123")
    assert auth.verify_password("secret123", h) is True
    assert auth.verify_password("wrong", h) is False


def test_token_roundtrip():
    token = auth.create_token("user-1", "contractor")
    payload = auth.decode_token(token)
    assert payload["sub"] == "user-1"
    assert payload["role"] == "contractor"


def test_token_tamper():
    token = auth.create_token("user-1", "contractor")
    body, sig = token.split(".")
    try:
        auth.decode_token(body + "." + "0" * 64)
    except ValueError:
        return
    raise AssertionError("tampered token should fail")
