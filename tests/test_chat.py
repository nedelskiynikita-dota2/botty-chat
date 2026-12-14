import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

@pytest.mark.parametrize('message, expected', [
    ('Привет!', 'Привет!'),
    ('  ПОМОЩЬ  ', 'Я могу рассказать'),
    ('Оплата', 'Проверьте'),
    ('неизвестная команда', 'Я пока не знаю'),
])
def test_chat(message, expected):
    response = client.post('/api/chat', json={'message': message})
    assert response.status_code == 200
    assert expected in response.json()['reply']

@pytest.mark.parametrize('payload', [{'message': ''}, {'message': '   '}, {'message': 'a' * 1001}, {}])
def test_invalid_message(payload):
    assert client.post('/api/chat', json=payload).status_code == 422

@pytest.mark.parametrize('path', ['/', '/style.css', '/script.js', '/api.js', '/storage.js'])
def test_frontend(path):
    assert client.get(path).status_code == 200
