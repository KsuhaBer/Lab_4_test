import pytest
from api import RestAPIClient

# ВНИМАНИЕ: Замени BASE_URL на адрес из твоей документации
BASE_URL = "https://jsonplaceholder.typicode.com" # Пример URL
VALID_TOKEN = "your_valid_secret_token"
INVALID_TOKEN = "wrong_token_123"

@pytest.fixture
def auth_client():
    """Клиент с правильной авторизацией"""
    return RestAPIClient(BASE_URL, VALID_TOKEN)

@pytest.fixture
def unauth_client():
    """Клиент без авторизации"""
    return RestAPIClient(BASE_URL)

@pytest.fixture
def bad_auth_client():
    """Клиент с неверным токеном"""
    return RestAPIClient(BASE_URL, INVALID_TOKEN)

# ==========================================
# 1. Базовые (успешные) сценарии (5 тестов)
# ==========================================
def test_get_all_items_success(auth_client):
    response = auth_client.get_items()
    assert response.status_code == 200

def test_get_single_item_success(auth_client):
    response = auth_client.get_item(1) # Предполагаем, что элемент с ID 1 существует
    assert response.status_code == 200

def test_create_item_success(auth_client):
    payload = {"name": "Test Item", "value": 100}
    response = auth_client.create_item(payload)
    assert response.status_code in [200, 201]

def test_update_item_success(auth_client):
    payload = {"name": "Updated Item", "value": 150}
    response = auth_client.update_item(1, payload)
    assert response.status_code == 200

def test_delete_item_success(auth_client):
    response = auth_client.delete_item(1)
    assert response.status_code in [200, 204]

# ==========================================
# 2. Обработка авторизации (4 теста)
# ==========================================
def test_create_item_unauthorized(unauth_client):
    payload = {"name": "Test Item"}
    response = unauth_client.create_item(payload)
    assert response.status_code == 401 # Unauthorized

def test_delete_item_unauthorized(unauth_client):
    response = unauth_client.delete_item(1)
    assert response.status_code == 401

def test_get_items_invalid_token(bad_auth_client):
    response = bad_auth_client.get_items()
    assert response.status_code in [401, 403] # Unauthorized или Forbidden

def test_create_item_invalid_token(bad_auth_client):
    payload = {"name": "Test"}
    response = bad_auth_client.create_item(payload)
    assert response.status_code in [401, 403]

# ==========================================
# 3. Некорректные данные (4 теста)
# ==========================================
def test_create_item_missing_required_field(auth_client):
    payload = {"value": 100} # Пропущено обязательное поле "name"
    response = auth_client.create_item(payload)
    assert response.status_code in [400, 422] # Bad Request или Unprocessable Entity

def test_create_item_invalid_data_type(auth_client):
    payload = {"name": 12345, "value": "one hundred"} # Ожидалась строка и число
    response = auth_client.create_item(payload)
    assert response.status_code in [400, 422]

def test_create_item_empty_payload(auth_client):
    response = auth_client.create_item({})
    assert response.status_code in [400, 422]

def test_update_item_invalid_id_format(auth_client):
    payload = {"name": "Test"}
    response = auth_client.update_item("invalid_string_id", payload)
    assert response.status_code in [400, 404]

# ==========================================
# 4. Граничные значения параметров (4 теста)
# ==========================================
def test_create_item_boundary_empty_string(auth_client):
    payload = {"name": "", "value": 10} # Пустая строка
    response = auth_client.create_item(payload)
    assert response.status_code in [400, 422]

def test_create_item_boundary_max_length(auth_client):
    payload = {"name": "A" * 10000, "value": 10} # Огромная строка
    response = auth_client.create_item(payload)
    assert response.status_code in [400, 413, 422] # Payload Too Large или Validation error

def test_create_item_boundary_zero_value(auth_client):
    payload = {"name": "Zero Item", "value": 0} 
    response = auth_client.create_item(payload)
    assert response.status_code in [200, 201] # Обычно 0 - допустимо, проверяем что проходит

def test_create_item_boundary_negative_value(auth_client):
    payload = {"name": "Negative Item", "value": -1}
    response = auth_client.create_item(payload)
    assert response.status_code in [400, 422] # Зависит от бизнес-логики, обычно ошибка

# ==========================================
# 5. Ошибки со стороны сервера и маршрутизации (3 теста)
# ==========================================
def test_get_nonexistent_item_404(auth_client):
    response = auth_client.get_item(99999999) # Несуществующий ID
    assert response.status_code == 404

def test_method_not_allowed_405(auth_client):
    # Пытаемся отправить POST запрос на эндпоинт, который принимает только GET по ID
    response = auth_client.custom_request("POST", "/items/1", json={"name": "test"})
    assert response.status_code == 405 # Method Not Allowed

def test_server_error_500_simulation(auth_client):
    # Передаем специально сломанные параметры, чтобы спровоцировать 500 ошибку (если API уязвимо)
    # Если API стабильное, оно вернет 400. Этот тест проверяет надежность.
    payload = {"name": "Test", "value": 10**1000} # Попытка вызвать переполнение
    response = auth_client.create_item(payload)
    # В идеале API не должно падать с 500 ошибкой, а должно корректно обрабатывать (400)
    assert response.status_code != 500, "Сервер упал с ошибкой 500!"