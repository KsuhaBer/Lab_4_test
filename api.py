import requests

class RestAPIClient:
    def __init__(self, base_url, token=None):
        self.base_url = base_url
        self.session = requests.Session()
        # Если токен передан, добавляем его в заголовки авторизации
        if token:
            self.session.headers.update({"Authorization": f"Bearer {token}"})

    def get_items(self, params=None):
        """Получить список всех записей"""
        return self.session.get(f"{self.base_url}/items", params=params)

    def get_item(self, item_id):
        """Получить конкретную запись по ID"""
        return self.session.get(f"{self.base_url}/items/{item_id}")

    def create_item(self, data):
        """Создать новую запись"""
        return self.session.post(f"{self.base_url}/items", json=data)

    def update_item(self, item_id, data):
        """Обновить существующую запись"""
        return self.session.put(f"{self.base_url}/items/{item_id}", json=data)

    def delete_item(self, item_id):
        """Удалить запись"""
        return self.session.delete(f"{self.base_url}/items/{item_id}")
        
    def custom_request(self, method, endpoint, **kwargs):
        """Вспомогательный метод для нестандартных запросов (например, для проверки 405 ошибки)"""
        return self.session.request(method, f"{self.base_url}{endpoint}", **kwargs)