"""全局配置管理，支持环境变量覆盖"""

import os
from pathlib import Path

# ---- 项目路径 ----
BASE_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = BASE_DIR / "reports"
TEST_DATA_DIR = BASE_DIR / "test_data"

# ---- 服务端配置 ----
BASE_URL = os.getenv("API_BASE_URL", "http://101.37.215.97:8000/")

# ---- 请求超时 (秒) ----
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))
SSE_TIMEOUT = int(os.getenv("SSE_TIMEOUT", "60"))
UPLOAD_TIMEOUT = int(os.getenv("UPLOAD_TIMEOUT", "120"))

# ---- 轮询配置 (异步文件处理状态检查) ----
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", "2"))       # 轮询间隔(秒)
POLL_MAX_RETRIES = int(os.getenv("POLL_MAX_RETRIES", "30"))  # 最大轮询次数

# ---- 测试账号 ----
TEST_USERNAME = os.getenv("TEST_USERNAME", "autotest_user")
TEST_PASSWORD = os.getenv("TEST_PASSWORD", "Autotest@123")

# ---- 场景类型 ----
SCENARIO_TYPES = [
    "requeirement_analysis",
    "testcase_generation",
    "devops_tool",
    "product_manual",
]

# ---- 测试常量 ----
NONEXISTENT_UUID = "00000000-0000-0000-0000-000000000000"

# ---- 文件上传 ----
UPLOAD_FILE_MAX_SIZE = 50 * 1024 * 1024  # 50MB
ALLOWED_FILE_TYPES = [".pdf"]
TEST_PDF_DIR = TEST_DATA_DIR / "pdfs"
