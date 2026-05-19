"""认证辅助 —— 登录 / 登出 / 注册"""

from core.client import APIClient
from utils.logger import logger


class AuthHelper:
    """封装认证流程"""

    def __init__(self, client: APIClient):
        self.client = client

    def login(self, username: str, password: str) -> bool:
        """登录，返回是否成功"""
        resp = self.client.post(
            "/login",
            data={"username": username, "password": password},
            allow_redirects=False,
        )
        # 成功: 303 重定向到 /chat 且 Set-Cookie
        if resp.status_code == 303:
            logger.info(f"用户 {username} 登录成功")
            return True
        logger.warning(f"登录失败: {resp.status_code} {resp.text}")
        return False

    def register(self, username: str, password: str) -> bool:
        """注册新用户，返回是否成功"""
        resp = self.client.post(
            "/register",
            data={"username": username, "password": password},
            allow_redirects=False,
        )
        if resp.status_code == 303:
            logger.info(f"用户 {username} 注册成功")
            return True
        return False

    def logout(self) -> bool:
        """登出"""
        resp = self.client.post("/logout", allow_redirects=False)
        return resp.status_code in (200, 303, 302)

    def login_with_default(self) -> bool:
        """使用配置中的默认账号登录"""
        from config.settings import TEST_USERNAME, TEST_PASSWORD
        # 先尝试注册（忽略已存在的情况），再登录
        self.register(TEST_USERNAME, TEST_PASSWORD)
        return self.login(TEST_USERNAME, TEST_PASSWORD)
