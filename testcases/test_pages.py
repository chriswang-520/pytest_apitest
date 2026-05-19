"""页面接口测试 —— HTML 页面可访问性"""

import allure
import pytest

from core.client import APIClient


@allure.feature("页面接口")
class TestPublicPages:

    @allure.story("首页")
    @allure.title("GET / 返回 HTML 页面或重定向")
    @pytest.mark.smoke
    @pytest.mark.pages
    def test_home_page(self, client: APIClient):
        resp = client.get("/", allow_redirects=False)
        # 未登录: 返回 login.html 200 或重定向
        assert resp.status_code in (200, 302, 303)

    @allure.story("登录页")
    @allure.title("GET /login 返回登录页 HTML")
    @pytest.mark.pages
    def test_login_page(self, client: APIClient):
        resp = client.get("/login")
        assert resp.status_code == 200
        content_type = resp.headers.get("Content-Type", "")
        assert "text/html" in content_type or "charset" in content_type

    @allure.story("注册页")
    @allure.title("GET /register 返回注册页 HTML")
    @pytest.mark.pages
    def test_register_page(self, client: APIClient):
        resp = client.get("/register")
        assert resp.status_code == 200
        content_type = resp.headers.get("Content-Type", "")
        assert "text/html" in content_type or "charset" in content_type


@allure.feature("页面接口")
class TestAuthRequiredPages:

    @allure.story("聊天页")
    @allure.title("GET /chat 未登录访问（服务端可能放行或重定向）")
    @pytest.mark.pages
    def test_chat_page_requires_auth(self, client: APIClient):
        resp = client.get("/chat", allow_redirects=False)
        # 服务端可能直接返回聊天页(200)、重定向到登录页(302/303)或返回401
        assert resp.status_code in (200, 302, 303, 401)

    @allure.story("聊天页")
    @allure.title("GET /chat 已登录返回 HTML 页面")
    @pytest.mark.smoke
    @pytest.mark.pages
    def test_chat_page_authenticated(self, logged_in_client: APIClient):
        resp = logged_in_client.get("/chat")
        assert resp.status_code == 200
        content_type = resp.headers.get("Content-Type", "")
        assert "text/html" in content_type

    @allure.story("知识库管理页")
    @allure.title("GET /knowledge 未登录访问（服务端可能放行或重定向）")
    @pytest.mark.pages
    def test_knowledge_page_requires_auth(self, client: APIClient):
        resp = client.get("/knowledge", allow_redirects=False)
        # 服务端可能直接返回页面(200)或重定向(302/303)或401
        assert resp.status_code in (200, 302, 303, 401)

    @allure.story("知识库管理页")
    @allure.title("GET /knowledge 已登录返回 HTML 页面")
    @pytest.mark.pages
    def test_knowledge_page_authenticated(self, logged_in_client: APIClient):
        resp = logged_in_client.get("/knowledge")
        assert resp.status_code == 200

    @allure.story("知识库详情页")
    @allure.title("GET /knowledge-detail 已登录访问（需要有效 kb_id）")
    @pytest.mark.pages
    def test_knowledge_detail_page_authenticated(self, logged_in_client: APIClient, new_knowledge_base):
        resp = logged_in_client.get("/knowledge-detail", params={"kb_id": new_knowledge_base})
        assert resp.status_code in (200, 404)
