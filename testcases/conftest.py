"""测试层 conftest —— 测试数据 fixtures"""

import uuid
import pytest


@pytest.fixture
def unique_username():
    return f"test_{uuid.uuid4().hex[:8]}"


@pytest.fixture
def new_conversation(chat_api):
    """创建一个新对话，返回 conversation_id"""
    resp = chat_api.create_conversation("requeirement_analysis")
    assert resp.status_code == 200
    return resp.json()["conversation_id"]


@pytest.fixture
def new_knowledge_base(knowledge_api):
    """创建一个新知识库，返回 kb_id，测试后清理"""
    resp = knowledge_api.create(name=f"autotest_kb_{uuid.uuid4().hex[:8]}")
    assert resp.status_code in (200, 201)
    kb_id = resp.json()["id"]
    yield kb_id
    knowledge_api.delete(kb_id)
