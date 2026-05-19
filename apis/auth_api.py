"""认证相关 API 封装"""

from core.client import APIClient


class AuthAPI:
    def __init__(self, client: APIClient):
        self.client = client

    def register(self, username: str, password: str):
        return self.client.post(
            "/register",
            data={"username": username, "password": password},
            allow_redirects=False,
        )

    def login(self, username: str, password: str):
        return self.client.post(
            "/login",
            data={"username": username, "password": password},
            allow_redirects=False,
        )

    def logout(self):
        return self.client.post("/logout", allow_redirects=False)
