import sqlite3

import pytest


def test_create_session(signed_in):
    response = signed_in.post("/chat/session")
    assert response.status_code == 201
    number = response.json()["session_id"]
    assert number > 0
    assert signed_in.get("/auth/me").json()["session_id"] == number
    assert signed_in.get(f"/chat/history/{number}").json() == []


def test_save_and_restore_messages(signed_in, credentials):
    client = signed_in
    number = client.post("/chat/session").json()["session_id"]
    url = f"/chat/history/{number}"
    for text, expected in [("Где мой заказ?", "статус заказа"), ("Космос", "пока не знаю")]:
        result = client.post("/chat/message", json={"session_id": number, "message": text})
        assert result.status_code == 200
        assert expected in result.json()["reply"]
    assert client.post("/auth/logout").status_code == 204
    assert client.get(url).status_code == 401
    assert client.post("/auth/login", json=credentials).json()["session_id"] == number
    messages = client.get(url).json()
    assert [m["sender"] for m in messages] == ["user", "bot", "user", "bot"]
    assert [m["text"] for m in messages[::2]] == ["Где мой заказ?", "Космос"]
    assert "статус заказа" in messages[1]["text"]
    assert messages[-1]["text"] == result.json()["reply"]
    assert all(m["sent_at"].endswith("Z") for m in messages)
    assert client.delete(url).status_code == 204
    assert client.get(url).json() == []


def test_private_history(signed_in, credentials):
    client = signed_in
    number = client.post("/chat/session").json()["session_id"]
    data = {"message": "Привет!", "session_id": number}
    assert client.post("/chat/message", json=data).status_code == 200
    other = {**credentials, "username": "second"}
    client.post("/auth/register", json=other)
    assert client.post("/auth/login", json=other).json()["session_id"] is None
    url = f"/chat/history/{number}"
    assert client.get(url).status_code == 404
    assert client.delete(url).status_code == 404
    assert client.post("/chat/message", json=data).status_code == 404
    client.post("/auth/login", json=credentials)
    assert len(client.get(url).json()) == 2


def test_invalid_input(signed_in):
    number = signed_in.post("/chat/session").json()["session_id"]
    for text in ["", "    ", "x" * 1001, None]:
        data = {"session_id": number, "message": text}
        assert signed_in.post("/chat/message", json=data).status_code == 422
    assert signed_in.get(f"/chat/history/{number}").json() == []
    for value in ["abc", "-1", "0", "999999999999999999999999"]:
        assert signed_in.get(f"/chat/history/{value}").status_code == 422
    assert signed_in.get("/chat/history/123").status_code == 404


def test_authentication(signed_in, credentials, tmp_path):
    with sqlite3.connect(tmp_path / "test.db") as db:
        saved = db.execute("SELECT password_hash FROM users").fetchone()[0]
        assert saved.startswith("$argon2id$") and credentials["password"] not in saved
    assert signed_in.post("/auth/register", json=credentials).status_code == 409
    wrong = {**credentials, "password": "wrong-pass"}
    assert signed_in.post("/auth/login", json=wrong).status_code == 401
    signed_in.cookies.clear()
    signed_in.cookies.set("botty_token", "invalid")
    assert signed_in.post("/chat/session").status_code == 401


@pytest.mark.parametrize("path", ["/", "/style.css", "/script.js", "/api.js", "/docs"])
def test_frontend(client, path):
    assert client.get(path).status_code == 200


def test_expired_token(signed_in):
    import jwt
    from app.auth import SECRET

    token = jwt.encode({"sub": "1", "exp": 1}, SECRET, algorithm="HS256")
    signed_in.cookies.clear()
    signed_in.cookies.set("botty_token", token)
    assert signed_in.get("/auth/me").status_code == 401


def test_bad_credentials(client):
    for username, password in [("  ", "user-pass"), ("student", "        "), ("student", "short")]:
        result = client.post("/auth/register", json={"username": username, "password": password})
        assert result.status_code == 422
        assert password not in result.text


def test_independent_sessions(signed_in):
    first = signed_in.post("/chat/session").json()["session_id"]
    second = signed_in.post("/chat/session").json()["session_id"]
    for number, question in [(first, "Как вернуть заказ?"), (second, "Оплата")]:
        result = signed_in.post("/chat/message", json={"message": question, "session_id": number})
        assert result.status_code == 200
    assert "возврата" in signed_in.get(f"/chat/history/{first}").json()[1]["text"]
    assert signed_in.delete(f"/chat/history/{first}").status_code == 204
    assert signed_in.get(f"/chat/history/{second}").json()[0]["text"] == "Оплата"
