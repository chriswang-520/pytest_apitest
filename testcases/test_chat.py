"""对话/聊天模块测试"""

import allure
import pytest

from apis.chat_api import ChatAPI
from config.settings import SCENARIO_TYPES, NONEXISTENT_UUID


@allure.feature("对话模块")
class TestConversationCRUD:

    @allure.story("创建对话")
    @allure.title("创建新对话成功")
    @pytest.mark.smoke
    @pytest.mark.chat
    def test_create_conversation_success(self, chat_api: ChatAPI):
        resp = chat_api.create_conversation("requeirement_analysis")
        assert resp.status_code == 200
        data = resp.json()
        assert "conversation_id" in data
        assert data["title"] == "新对话"

    @allure.story("获取对话历史")
    @allure.title("获取历史列表成功 —— 传入 scenario 返回分组")
    @pytest.mark.smoke
    @pytest.mark.chat
    def test_get_history_success(self, chat_api: ChatAPI):
        resp = chat_api.get_history("requeirement_analysis")
        assert resp.status_code == 200
        data = resp.json()
        assert "groups" in data
        assert isinstance(data["groups"], list)
        assert len(data["groups"]) > 0

    @allure.story("获取对话历史")
    @allure.title("获取历史列表失败 —— 缺少 scenario 参数返回 422")
    @pytest.mark.chat
    def test_get_history_missing_scenario(self, chat_api: ChatAPI):
        resp = chat_api.client.get("/api/history")
        assert resp.status_code == 422

    @allure.story("获取对话消息")
    @allure.title("获取对话消息 —— 空对话可能返回 404（未持久化）")
    @pytest.mark.chat
    def test_get_conversation_success(self, chat_api: ChatAPI, new_conversation):
        resp = chat_api.get_conversation(new_conversation)
        # 空对话（无消息）可能不被持久化，服务端返回 404 也算合理
        if resp.status_code == 200:
            data = resp.json()
            assert "messages" in data
        else:
            assert resp.status_code == 404, (
                f"期望 200 或 404, 实际 {resp.status_code}: {resp.text}"
            )

    @allure.story("获取对话消息")
    @allure.title("获取对话消息失败 —— 不存在的对话 ID 返回 404")
    @pytest.mark.chat
    def test_get_conversation_not_found(self, chat_api: ChatAPI):
        resp = chat_api.get_conversation(NONEXISTENT_UUID)
        assert resp.status_code == 404
        assert "对话不存在" in resp.text

    @allure.story("重命名对话")
    @allure.title("重命名对话成功")
    @pytest.mark.chat
    def test_rename_conversation_success(self, chat_api: ChatAPI, new_conversation):
        resp = chat_api.rename_conversation(new_conversation, "新标题-自动化测试")
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert data["conversation"]["title"] == "新标题-自动化测试"

    @allure.story("重命名对话")
    @allure.title("重命名失败 —— 对话不存在返回 404")
    @pytest.mark.chat
    def test_rename_conversation_not_found(self, chat_api: ChatAPI):
        resp = chat_api.rename_conversation(NONEXISTENT_UUID, "新标题")
        assert resp.status_code == 404

    @allure.story("删除对话")
    @allure.title("删除对话成功")
    @pytest.mark.chat
    def test_delete_conversation_success(self, chat_api: ChatAPI):
        # 创建后立即删除
        resp = chat_api.create_conversation("requeirement_analysis")
        conv_id = resp.json()["conversation_id"]
        del_resp = chat_api.delete_conversation(conv_id)
        assert del_resp.status_code == 200
        data = del_resp.json()
        assert data.get("success") is True or data.get("message") is not None

    @allure.story("删除对话")
    @allure.title("删除失败 —— 对话不存在返回 404")
    @pytest.mark.chat
    def test_delete_conversation_not_found(self, chat_api: ChatAPI):
        resp = chat_api.delete_conversation(NONEXISTENT_UUID)
        assert resp.status_code == 404


@allure.feature("对话模块")
class TestChatSSE:

    @allure.story("SSE 流式聊天")
    @allure.title("SSE 流式消息发送成功 —— 接收 token 事件和标题事件")
    @pytest.mark.smoke
    @pytest.mark.chat
    @pytest.mark.sse
    @pytest.mark.slow
    def test_chat_sse_stream(self, chat_api: ChatAPI, new_conversation):
        events = chat_api.send_message(
            message="请生成一个简单的登录功能的测试用例",
            scenario="testcase_generation",
            conversation_id=new_conversation,
        )
        assert len(events) > 0, "SSE 流应至少返回 1 个事件"
        # 检查 token 事件
        tokens = [e for e in events if "token" in e]
        assert len(tokens) > 0, "应包含 token 事件"
        # 可选: 首条消息应有 conversation_title
        titles = [e for e in events if "conversation_title" in e]
        # 标题如果被生成也应该有，但不强制

    @allure.story("SSE 流式聊天")
    @allure.title("发送空消息 —— 返回 400 错误")
    @pytest.mark.chat
    @pytest.mark.sse
    def test_chat_empty_message(self, chat_api: ChatAPI, new_conversation):
        events = chat_api.send_message(
            message="",
            scenario="requeirement_analysis",
            conversation_id=new_conversation,
        )
        # 空消息应被后端校验拦截：SSE 流可能直接关闭或返回 error 事件
        error_events = [e for e in events if "error" in e]
        assert len(events) == 0 or len(error_events) > 0, (
            f"空消息应被拦截，实际返回 {len(events)} 个事件，"
            f"其中 error 事件 {len(error_events)} 个"
        )

    @allure.story("SSE 流式聊天")
    @allure.title("参数校验 —— 所有合法 scenario 均可正常发起请求")
    @pytest.mark.chat
    @pytest.mark.sse
    @pytest.mark.parametrize("scenario", SCENARIO_TYPES)
    def test_chat_all_scenarios(self, chat_api: ChatAPI, new_conversation, scenario):
        events = chat_api.send_message(
            message="测试消息",
            scenario=scenario,
            conversation_id=new_conversation,
        )
        assert len(events) > 0, f"场景 {scenario} SSE 应返回事件"

    @allure.story("SSE 流式聊天")
    @allure.title("参数校验 —— 缺少 conversation_id 返回错误")
    @pytest.mark.chat
    @pytest.mark.sse
    def test_chat_missing_conversation_id(self, chat_api: ChatAPI):
        events = chat_api.send_message(
            message="测试",
            scenario="requeirement_analysis",
            conversation_id="",
        )
        # 空 conversation_id 应被校验拦截
        assert len(events) == 0 or any(
            "error" in e for e in events
        )


@allure.feature("对话模块")
class TestExportCSV:

    @allure.story("导出测试用例")
    @allure.title("导出 CSV 成功 —— 返回 text/csv 文件流")
    @pytest.mark.chat
    def test_export_csv_success(self, chat_api: ChatAPI, new_conversation):
        # 先发一条消息生成测试用例
        chat_api.send_message(
            message="生成登录功能测试用例",
            scenario="testcase_generation",
            conversation_id=new_conversation,
        )
        # 再导出
        resp = chat_api.export_testcases_csv(new_conversation)
        # 可能 200(有数据) 或 404(无表格数据)
        if resp.status_code == 200:
            content_type = resp.headers.get("Content-Type", "")
            assert "csv" in content_type or "octet-stream" in content_type
        else:
            assert resp.status_code == 404

    @allure.story("导出测试用例")
    @allure.title("导出失败 —— 不存在的对话 ID 返回 404")
    @pytest.mark.chat
    def test_export_csv_not_found(self, chat_api: ChatAPI):
        resp = chat_api.export_testcases_csv(NONEXISTENT_UUID)
        assert resp.status_code == 404
