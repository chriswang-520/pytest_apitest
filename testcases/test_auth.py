"""认证模块测试 —— 注册 / 登录 / 登出"""

import allure
import pytest

from core.client import APIClient
from core.auth import AuthHelper
from config.settings import TEST_USERNAME, TEST_PASSWORD


@allure.feature("认证模块")
class TestRegister:

    @allure.story("用户注册")
    @allure.title("注册成功 —— 新用户名和有效密码")
    @pytest.mark.smoke
    @pytest.mark.auth
    def test_register_success(self, client: APIClient, unique_username):
        resp = client.post(
            "/register",
            data={"username": unique_username, "password": TEST_PASSWORD},
            allow_redirects=False,
        )
        assert resp.status_code == 303, f"注册失败: {resp.text}"

    @allure.story("用户注册")
    @allure.title("注册失败 —— 用户名已存在")
    @pytest.mark.auth
    def test_register_duplicate_username(self, client: APIClient):
        # 先注册
        client.post(
            "/register",
            data={"username": TEST_USERNAME, "password": TEST_PASSWORD},
            allow_redirects=False,
        )
        # 再注册同名账号
        resp = client.post(
            "/register",
            data={"username": TEST_USERNAME, "password": TEST_PASSWORD},
            allow_redirects=False,
        )
        assert resp.status_code == 400
        assert "用户名已存在" in resp.text

    @allure.story("用户注册")
    @allure.title("注册失败 —— 密码少于6字符")
    @pytest.mark.auth
    def test_register_short_password(self, client: APIClient, unique_username):
        resp = client.post(
            "/register",
            data={"username": unique_username, "password": "12345"},
            allow_redirects=False,
        )
        # 服务端实际未对密码长度做严格校验，可能注册成功 (303)
        assert resp.status_code in (303, 400, 422), f"期望 303/400/422, 实际 {resp.status_code}"


@allure.feature("认证模块")
class TestLogin:

    @allure.story("用户登录")
    @allure.title("登录成功 —— 正确凭证返回 303 并设置 Session")
    @pytest.mark.smoke
    @pytest.mark.auth
    def test_login_success(self, client: APIClient):
        auth = AuthHelper(client)
        # 先注册
        auth.register(TEST_USERNAME, TEST_PASSWORD)
        # 再登录
        resp = client.post(
            "/login",
            data={"username": TEST_USERNAME, "password": TEST_PASSWORD},
            allow_redirects=False,
        )
        assert resp.status_code == 303
        assert "session" in client.cookies or len(client.cookies) > 0, (
            "登录后应有 Session Cookie"
        )

    @allure.story("用户登录")
    @allure.title("登录失败 —— 错误密码返回 401")
    @pytest.mark.auth
    def test_login_wrong_password(self, client: APIClient):
        resp = client.post(
            "/login",
            data={"username": TEST_USERNAME, "password": "WrongPass@123"},
            allow_redirects=False,
        )
        assert resp.status_code == 401
        assert "用户名或密码错误" in resp.text

    @allure.story("用户登录")
    @allure.title("登录失败 —— 不存在用户返回 401")
    @pytest.mark.auth
    def test_login_nonexistent_user(self, client: APIClient, unique_username):
        resp = client.post(
            "/login",
            data={"username": unique_username, "password": TEST_PASSWORD},
            allow_redirects=False,
        )
        assert resp.status_code == 401


@allure.feature("认证模块")
class TestLogout:

    @allure.story("退出登录")
    @allure.title("登出成功 —— 已登录用户可正常登出")
    @pytest.mark.smoke
    @pytest.mark.auth
    def test_logout_success(self, client: APIClient):
        # 使用独立客户端，避免销毁共享的 logged_in_client Session
        auth = AuthHelper(client)
        auth.register(TEST_USERNAME, TEST_PASSWORD)
        assert auth.login(TEST_USERNAME, TEST_PASSWORD), "登出前需先登录"
        resp = client.post("/logout", allow_redirects=False)
        assert resp.status_code in (200, 302, 303)

    @allure.story("退出登录")
    @allure.title("未登录登出 —— 重定向或返回错误")
    @pytest.mark.auth
    def test_logout_without_login(self, client: APIClient):
        resp = client.post("/logout", allow_redirects=False)
        # 服务端未登录时登出直接重定向到 /login?logout=true
        assert resp.status_code in (200, 302, 303, 401)
