"""知识库相关 API 封装"""

from typing import Optional

from core.client import APIClient


class KnowledgeAPI:
    def __init__(self, client: APIClient):
        self.client = client

    # ---- 知识库 CRUD ----

    def create(self, name: str, description: str = ""):
        return self.client.post(
            "/api/knowledge-bases/",
            json={"name": name, "description": description},
        )

    def list(self):
        return self.client.get("/api/knowledge-bases/")

    def get(self, kb_id: str):
        return self.client.get(f"/api/knowledge-bases/{kb_id}")

    def update(self, kb_id: str, name: Optional[str] = None, description: Optional[str] = None):
        body = {}
        if name is not None:
            body["name"] = name
        if description is not None:
            body["description"] = description
        return self.client.put(
            f"/api/knowledge-bases/{kb_id}", json=body
        )

    def delete(self, kb_id: str):
        return self.client.delete(f"/api/knowledge-bases/{kb_id}")

    # ---- 文件管理 ----

    def upload_file(self, kb_id: str, file_path: str):
        with open(file_path, "rb") as f:
            return self.client.post(
                f"/api/knowledge-bases/{kb_id}/upload",
                files={"file": f},
            )

    def get_files(self, kb_id: str):
        return self.client.get(f"/api/knowledge-bases/{kb_id}/files")

    def delete_file(self, kb_id: str, file_id: str):
        return self.client.delete(
            f"/api/knowledge-bases/{kb_id}/files/{file_id}"
        )

    def get_collection_info(self, kb_id: str):
        return self.client.get(
            f"/api/knowledge-bases/{kb_id}/collection-info"
        )

    # ---- 文件预览 ----

    def preview_file(self, file_id: str):
        return self.client.download(f"/api/files/{file_id}/preview")
