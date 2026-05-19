"""对话/聊天相关 API 封装"""

from typing import Optional

from core.client import APIClient


class ChatAPI:
    def __init__(self, client: APIClient):
        self.client = client

    def get_history(self, scenario: str, knowledge_base_id: Optional[str] = None):
        params = {"scenario": scenario}
        if knowledge_base_id:
            params["knowledge_base_id"] = knowledge_base_id
        return self.client.get("/api/history", params=params)

    def get_conversation(self, conversation_id: str):
        return self.client.get(f"/api/conversation/{conversation_id}")

    def create_conversation(
        self, scenario: str, knowledge_base_id: Optional[str] = None
    ):
        data = {"scenario": scenario}
        if knowledge_base_id:
            data["knowledge_base_id"] = knowledge_base_id
        return self.client.post("/api/conversation/new", data=data)

    def send_message(
        self,
        message: str,
        scenario: str,
        conversation_id: str,
        knowledge_base_id: Optional[str] = None,
    ):
        return self.client.post_sse(
            "/api/chat",
            json_data={
                "message": message,
                "scenario": scenario,
                "conversation_id": conversation_id,
                "knowledge_base_id": knowledge_base_id,
            },
        )

    def rename_conversation(self, conversation_id: str, title: str):
        return self.client.post(
            f"/api/conversation/{conversation_id}/rename",
            json={"title": title},
        )

    def delete_conversation(self, conversation_id: str):
        return self.client.delete(f"/api/conversation/{conversation_id}")

    def export_testcases_csv(self, conversation_id: str):
        return self.client.download(
            "/api/export/testcases",
            params={"conversation_id": conversation_id},
        )
