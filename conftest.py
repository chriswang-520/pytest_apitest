"""全局 conftest —— Session 级 fixtures"""

import pytest

from core.client import APIClient
from core.auth import AuthHelper
from apis.auth_api import AuthAPI
from apis.chat_api import ChatAPI
from apis.knowledge_api import KnowledgeAPI
from config.settings import TEST_USERNAME, TEST_PASSWORD


@pytest.fixture(scope="session")
def client():
    """会话级 HTTP 客户端"""
    with APIClient() as c:
        yield c


@pytest.fixture(scope="session")
def auth_helper(client):
    """认证辅助"""
    return AuthHelper(client)


@pytest.fixture(scope="session")
def logged_in_client(client):
    """已登录的客户端（会话级复用，减少登录次数）"""
    auth = AuthHelper(client)
    auth.register(TEST_USERNAME, TEST_PASSWORD)
    ok = auth.login(TEST_USERNAME, TEST_PASSWORD)
    if not ok:
        pytest.fail("无法登录，请确保服务端已启动且测试账号可用")
    return client


@pytest.fixture(scope="session")
def auth_api(logged_in_client):
    return AuthAPI(logged_in_client)


@pytest.fixture(scope="session")
def chat_api(logged_in_client):
    return ChatAPI(logged_in_client)


@pytest.fixture(scope="session")
def knowledge_api(logged_in_client):
    return KnowledgeAPI(logged_in_client)
