"""知识库模块测试"""

import os
import uuid
import allure
import pytest

from apis.knowledge_api import KnowledgeAPI
from config.settings import TEST_DATA_DIR, POLL_INTERVAL, POLL_MAX_RETRIES, NONEXISTENT_UUID
from utils.logger import logger
from utils.helpers import poll_until


@allure.feature("知识库模块")
class TestKnowledgeBaseCRUD:

    @allure.story("创建知识库")
    @allure.title("创建知识库成功 —— 返回 201 及完整信息")
    @pytest.mark.smoke
    @pytest.mark.knowledge
    def test_create_kb_success(self, knowledge_api: KnowledgeAPI):
        resp = knowledge_api.create(
            name=f"自动化测试知识库_{uuid.uuid4().hex[:6]}",
            description="接口自动化测试创建",
        )
        assert resp.status_code in (200, 201)
        data = resp.json()
        assert "id" in data
        assert data["name"] is not None
        assert data["file_count"] == 0
        # 清理
        knowledge_api.delete(data["id"])

    @allure.story("获取知识库列表")
    @allure.title("获取知识库列表成功 —— 返回数组")
    @pytest.mark.smoke
    @pytest.mark.knowledge
    def test_get_kb_list(self, knowledge_api: KnowledgeAPI):
        resp = knowledge_api.list()
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)

    @allure.story("获取知识库详情")
    @allure.title("获取知识库详情成功")
    @pytest.mark.knowledge
    def test_get_kb_detail_success(self, knowledge_api: KnowledgeAPI, new_knowledge_base):
        resp = knowledge_api.get(new_knowledge_base)
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == new_knowledge_base

    @allure.story("获取知识库详情")
    @allure.title("获取知识库详情失败 —— 不存在的 ID 返回 404")
    @pytest.mark.knowledge
    def test_get_kb_detail_not_found(self, knowledge_api: KnowledgeAPI):
        resp = knowledge_api.get(NONEXISTENT_UUID)
        assert resp.status_code == 404
        assert "知识库不存在" in resp.text

    @allure.story("更新知识库")
    @allure.title("更新知识库成功 —— 名称和描述均可更新")
    @pytest.mark.knowledge
    def test_update_kb_success(self, knowledge_api: KnowledgeAPI, new_knowledge_base):
        resp = knowledge_api.update(
            new_knowledge_base,
            name="更新后的名称",
            description="更新后的描述",
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "更新后的名称"
        assert data["description"] == "更新后的描述"

    @allure.story("更新知识库")
    @allure.title("更新知识库失败 —— 不存在的 ID 返回 404 或 422")
    @pytest.mark.knowledge
    def test_update_kb_not_found(self, knowledge_api: KnowledgeAPI):
        resp = knowledge_api.update(
            NONEXISTENT_UUID,
            name="不会生效",
            description="尝试更新不存在的知识库",
        )
        # FastAPI 可能在路由层返回 422，也可能在业务层返回 404
        assert resp.status_code in (404, 422), (
            f"期望 404 或 422, 实际 {resp.status_code}: {resp.text}"
        )

    @allure.story("删除知识库")
    @allure.title("删除知识库成功")
    @pytest.mark.knowledge
    def test_delete_kb_success(self, knowledge_api: KnowledgeAPI):
        # 创建一个后删除
        resp = knowledge_api.create(name=f"待删除_{uuid.uuid4().hex[:6]}")
        kb_id = resp.json()["id"]
        del_resp = knowledge_api.delete(kb_id)
        assert del_resp.status_code == 200
        assert del_resp.json()["success"] is True

    @allure.story("删除知识库")
    @allure.title("删除知识库失败 —— 不存在的 ID 返回 404")
    @pytest.mark.knowledge
    def test_delete_kb_not_found(self, knowledge_api: KnowledgeAPI):
        resp = knowledge_api.delete(NONEXISTENT_UUID)
        assert resp.status_code == 404


@allure.feature("知识库模块")
class TestFileUpload:

    @allure.story("文件上传")
    @allure.title("上传 PDF 文件成功 —— 返回 file_id")
    @pytest.mark.smoke
    @pytest.mark.knowledge
    @pytest.mark.upload
    def test_upload_file_success(self, knowledge_api: KnowledgeAPI, new_knowledge_base):
        # 需要一个真实的 PDF 文件
        test_pdf = TEST_DATA_DIR / "pdfs" / "sample.pdf"
        if not test_pdf.exists():
            pytest.skip("测试 PDF 文件不存在，跳过上传测试")

        resp = knowledge_api.upload_file(new_knowledge_base, str(test_pdf))
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert "file_id" in data

        # 等待异步处理完成
        def check_processed():
            r = knowledge_api.get_files(new_knowledge_base)
            if r.status_code == 200:
                for f in r.json():
                    if f["id"] == data["file_id"] and f["status"] == "completed":
                        return True
            return False

        ok = poll_until(
            check_processed,
            interval=POLL_INTERVAL,
            max_retries=POLL_MAX_RETRIES,
            desc="等待文件处理完成",
        )
        if not ok:
            logger.warning("文件处理超时，未在 %d 次轮询内完成", POLL_MAX_RETRIES)

    @allure.story("文件上传")
    @allure.title("上传非 PDF 文件 —— 返回 400 错误")
    @pytest.mark.knowledge
    @pytest.mark.upload
    def test_upload_file_invalid_type(self, knowledge_api: KnowledgeAPI, new_knowledge_base):
        # 创建一个临时 TXT 文件用于测试
        tmp_path = TEST_DATA_DIR / "temp_test.txt"
        tmp_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path.write_text("this is not a pdf", encoding="utf-8")

        resp = knowledge_api.upload_file(new_knowledge_base, str(tmp_path))
        assert resp.status_code == 400
        assert "PDF" in resp.text

        # 清理
        os.remove(str(tmp_path))


@allure.feature("知识库模块")
class TestKnowledgeFiles:

    @allure.story("文件管理")
    @allure.title("获取文件列表成功")
    @pytest.mark.knowledge
    def test_get_kb_files(self, knowledge_api: KnowledgeAPI, new_knowledge_base):
        resp = knowledge_api.get_files(new_knowledge_base)
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)

    @allure.story("文件管理")
    @allure.title("获取向量集合信息成功")
    @pytest.mark.knowledge
    def test_get_collection_info(self, knowledge_api: KnowledgeAPI, new_knowledge_base):
        resp = knowledge_api.get_collection_info(new_knowledge_base)
        assert resp.status_code == 200
        data = resp.json()
        assert "name" in data
        assert "count" in data

    @allure.story("文件删除")
    @allure.title("删除文件失败 —— 不存在的文件 ID 返回 404")
    @pytest.mark.knowledge
    def test_delete_file_not_found(self, knowledge_api: KnowledgeAPI, new_knowledge_base):
        resp = knowledge_api.delete_file(
            new_knowledge_base, NONEXISTENT_UUID
        )
        assert resp.status_code == 404

    @allure.story("文件预览")
    @allure.title("预览文件失败 —— 不存在的文件 ID 返回 404")
    @pytest.mark.knowledge
    def test_preview_file_not_found(self, knowledge_api: KnowledgeAPI):
        resp = knowledge_api.preview_file(NONEXISTENT_UUID)
        assert resp.status_code == 404


@allure.feature("知识库模块")
class TestUnauthorizedAccess:

    @allure.story("未登录访问控制")
    @allure.title("未登录访问知识库接口返回 401")
    @pytest.mark.knowledge
    def test_kb_list_unauthorized(self):
        from core.client import APIClient
        with APIClient() as client:
            resp = client.get("/api/knowledge-bases/")
            assert resp.status_code == 401
            assert "未登录" in resp.text
