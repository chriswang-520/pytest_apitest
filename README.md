# RAG TestCases Generator — 接口自动化测试方案

## 一、方案概述

基于 FastAPI 后端服务的 **HTTP API 全量接口自动化测试框架**，覆盖认证、对话/聊天、知识库、页面 4 大模块共 26 个接口。

### 技术栈

| 层级 | 技术 | 版本 | 用途 |
|------|------|------|------|
| 语言 | Python | 3.10+ | 测试脚本开发 |
| 测试框架 | pytest | 8.0+ | 用例执行、断言、参数化 |
| HTTP 客户端 | requests | 2.31+ | HTTP 请求（Session 管理、Cookie 持久化） |
| 报告 | Allure | 2.13+ | 可视化测试报告 |
| 并行 | pytest-xdist | 3.5+ | 多进程并行执行 |
| 重试 | pytest-rerunfailures | 13+ | 失败用例自动重试 |
| 超时 | pytest-timeout | 2.2+ | 单用例超时控制 |

### 核心设计决策

| 决策点 | 选择 | 原因 |
|--------|------|------|
| 认证方式 | requests.Session 自动管理 Cookie | 后端使用 Session-based 认证，Session 实例自动保存和发送 Cookie |
| 请求封装 | 自建 APIClient 包装 requests.Session | 统一超时、日志、错误处理，减少样板代码 |
| API 分层 | API Wrapper 层 (apis/) | 每个 API 的请求细节封装成方法，用例层只关心业务逻辑 |
| Fixture 作用域 | Session 级别 | 登录一次全局复用，减少不必要的登录请求 |
| SSE 处理 | 手动解析 iter_lines | `text/event-stream` 需要流式读取，requests 原生支持 stream=True |
| 异步文件处理 | 轮询 + 超时 | 文件上传后异步处理，状态从 pending→processing→completed |

---

## 二、项目结构

```
e:\api_test\
├── API_DOCUMENTATION.md          # 原始接口文档
├── README.md                     # 本方案文档
├── requirements.txt              # Python 依赖
├── pytest.ini                    # pytest 配置（Allure、标记、重试）
├── conftest.py                   # 全局 fixtures（client、auth、API 实例）
│
├── config/
│   ├── __init__.py
│   └── settings.py               # 全局配置（BASE_URL、超时、测试账号、场景枚举）
│
├── core/
│   ├── __init__.py
│   ├── client.py                 # HTTP 客户端（Session 管理、SSE、文件下载）
│   └── auth.py                   # 认证辅助（登录/登出/注册一行调用）
│
├── apis/
│   ├── __init__.py
│   ├── auth_api.py               # 认证接口封装（register/login/logout）
│   ├── chat_api.py               # 对话接口封装（CRUD、SSE、导出）
│   └── knowledge_api.py          # 知识库接口封装（CRUD、文件上传、预览）
│
├── testcases/
│   ├── __init__.py
│   ├── conftest.py               # 测试层 fixtures（唯一用户名、新建对话/知识库）
│   ├── test_auth.py              # 认证模块：注册/登录/登出 8 条用例
│   ├── test_chat.py              # 对话模块：CRUD/SSE/导出 14 条用例
│   ├── test_knowledge.py         # 知识库模块：CRUD/文件/未登录 13 条用例
│   └── test_pages.py             # 页面模块：HTML 页面可访问性 8 条用例
│
├── test_data/
│   ├── __init__.py
│   └── pdfs/                     # 测试用 PDF 文件（sample.pdf）
│
├── utils/
│   ├── __init__.py
│   ├── logger.py                 # 统一日志（控制台彩色 + 文件）
│   └── helpers.py                # 工具函数（断言、轮询、唯一名称生成）
│
└── reports/
    ├── allure-results/           # Allure 原始结果
    ├── allure-report/            # Allure HTML 报告（生成后）
    └── logs/                     # 测试日志文件
```

---

## 三、架构分层

```
┌────────────────────────────────────────────────┐
│  testcases/        测试用例层                   │
│  (pytest + allure.story/title + markers)       │
├────────────────────────────────────────────────┤
│  apis/             API 封装层                  │
│  (每个接口的语义化方法，返回 requests.Response) │
├────────────────────────────────────────────────┤
│  core/             核心能力层                  │
│  (APIClient 统一请求、AuthHelper 认证流程)     │
├────────────────────────────────────────────────┤
│  config/           配置层                      │
│  (BASE_URL、超时、账号、环境变量覆盖)           │
├────────────────────────────────────────────────┤
│  utils/            工具层                      │
│  (日志、断言、轮询、测试数据生成)               │
└────────────────────────────────────────────────┘
```

### 分层职责

**config/** — 所有可变配置入口，支持环境变量覆盖（`os.getenv`），便于 CI/CD 切换环境。

**core/client.py** — 封装 `requests.Session`，统一处理 Base URL 拼接、超时、调试日志。Session 实例自动维护 Cookie，解决 Session-based 认证的连续请求问题。

**core/auth.py** — `AuthHelper` 封装注册→登录流程，提供 `login_with_default()` 一行完成认证。

**apis/** — 每个模块一个类，每个 API 一个方法，返回原生 `requests.Response`。用例层无需关心 URL 拼接、参数格式、Content-Type 等细节。

**testcases/** — 纯业务断言，借助 `allure` 装饰器生成分层报告。每个测试文件对应一个 API 模块，每个类对应一个功能点。

---

## 四、测试覆盖矩阵

### 4.1 认证模块 (test_auth.py)

| # | 用例 | 方法 | 预期 | 标记 |
|---|------|------|------|------|
| 1 | 注册成功 | POST /register | 303 | smoke, auth |
| 2 | 用户名已存在 | POST /register | 400 | auth |
| 3 | 密码少于6字符 | POST /register | 422 | auth |
| 4 | 登录成功 | POST /login | 303 + Set-Cookie | smoke, auth |
| 5 | 密码错误 | POST /login | 401 | auth |
| 6 | 用户不存在 | POST /login | 401 | auth |
| 7 | 登出成功 | POST /logout | 302/303 | smoke, auth |
| 8 | 未登录登出 | POST /logout | 401 | auth |

### 4.2 对话模块 (test_chat.py)

| # | 用例 | 方法 | 预期 | 标记 |
|---|------|------|------|------|
| 1 | 创建新对话 | POST /api/conversation/new | 200 + conversation_id | smoke, chat |
| 2 | 获取历史列表 | GET /api/history | 200 + groups(4组) | smoke, chat |
| 3 | 缺少 scenario | GET /api/history | 422 | chat |
| 4 | 获取对话消息 | GET /api/conversation/{id} | 200 + messages | chat |
| 5 | 对话不存在 | GET /api/conversation/{id} | 404 | chat |
| 6 | 重命名成功 | POST /api/conversation/{id}/rename | 200 + title | chat |
| 7 | 重命名不存在 | POST /api/conversation/{id}/rename | 404 | chat |
| 8 | 删除成功 | DELETE /api/conversation/{id} | 200 | chat |
| 9 | 删除不存在 | DELETE /api/conversation/{id} | 404 | chat |
| 10 | SSE 流式消息 | POST /api/chat | SSE events > 0 | smoke, chat, sse, slow |
| 11 | 所有场景参数化 | POST /api/chat | 4种scenario均正常 | chat, sse |
| 12 | 空消息 | POST /api/chat | 被拦截 | chat, sse |
| 13 | 导出 CSV | GET /api/export/testcases | 200 text/csv | chat |
| 14 | 导出不存在 | GET /api/export/testcases | 404 | chat |

### 4.3 知识库模块 (test_knowledge.py)

| # | 用例 | 方法 | 预期 | 标记 |
|---|------|------|------|------|
| 1 | 创建知识库 | POST /api/knowledge-bases/ | 201 | smoke, knowledge |
| 2 | 获取列表 | GET /api/knowledge-bases/ | 200 [] | smoke, knowledge |
| 3 | 获取详情 | GET /api/knowledge-bases/{id} | 200 | knowledge |
| 4 | 详情不存在 | GET /api/knowledge-bases/{id} | 404 | knowledge |
| 5 | 更新成功 | PUT /api/knowledge-bases/{id} | 200 | knowledge |
| 6 | 更新不存在 | PUT /api/knowledge-bases/{id} | 404 | knowledge |
| 7 | 删除成功 | DELETE /api/knowledge-bases/{id} | 200 | knowledge |
| 8 | 删除不存在 | DELETE /api/knowledge-bases/{id} | 404 | knowledge |
| 9 | 上传 PDF | POST /api/knowledge-bases/{id}/upload | 200 + file_id | smoke, knowledge, upload |
| 10 | 上传非 PDF | POST /api/knowledge-bases/{id}/upload | 400 | knowledge, upload |
| 11 | 文件列表 | GET /api/knowledge-bases/{id}/files | 200 [] | knowledge |
| 12 | 向量集合信息 | GET /api/knowledge-bases/{id}/collection-info | 200 | knowledge |
| 13 | 未登录访问 | GET /api/knowledge-bases/ | 401 | knowledge |

### 4.4 页面模块 (test_pages.py)

| # | 用例 | 方法 | 预期 | 标记 |
|---|------|------|------|------|
| 1 | 首页 | GET / | 200/302 | smoke, pages |
| 2 | 登录页 | GET /login | 200 text/html | pages |
| 3 | 注册页 | GET /register | 200 text/html | pages |
| 4 | 聊天页(未登录) | GET /chat | 302/401 | pages |
| 5 | 聊天页(已登录) | GET /chat | 200 text/html | smoke, pages |
| 6 | 知识库页(未登录) | GET /knowledge | 302/401 | pages |
| 7 | 知识库页(已登录) | GET /knowledge | 200 | pages |
| 8 | 知识库详情页 | GET /knowledge-detail | 200 | pages |

---

## 五、运行指南

### 5.1 环境准备

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 安装 Allure 命令行工具（用于生成 HTML 报告）
# Windows (scoop):
scoop install allure

# macOS:
brew install allure

# Linux:
sudo apt install allure
```

### 5.2 配置环境变量（可选）

```bash
# 服务端地址（默认 http://127.0.0.1:8000）
export API_BASE_URL=http://192.168.1.100:8000

# 测试账号（默认 autotest_user / Autotest@123）
export TEST_USERNAME=mytest
export TEST_PASSWORD=Mytest@456
```

### 5.3 执行测试

```bash
# 运行全部用例
pytest

# 冒烟测试（关键链路）
pytest -m smoke

# 按模块运行
pytest -m auth          # 认证模块
pytest -m chat          # 对话模块
pytest -m knowledge     # 知识库模块
pytest -m pages         # 页面模块

# 跳过慢速测试（SSE）
pytest -m "not slow"

# 并行执行（4 workers）
pytest -n 4

# 失败重跑
pytest --reruns 2 --reruns-delay 3

# 组合示例：冒烟测试 + 并行 + 失败重跑
pytest -m smoke -n 4 --reruns 2
```

### 5.4 生成 Allure 报告

```bash
# 执行测试并产出 allure 结果
pytest --alluredir=reports/allure-results

# 生成 HTML 报告
allure generate reports/allure-results -o reports/allure-report --clean

# 启动本地报告服务
allure open reports/allure-report
```

---

## 六、CI/CD 集成

### GitHub Actions 示例

```yaml
name: API Tests

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  api-test:
    runs-on: ubuntu-latest
    services:
      app:
        image: your-app:latest
        ports:
          - 8000:8000

    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Run tests
        run: pytest -m smoke --alluredir=reports/allure-results

      - name: Generate Allure report
        if: always()
        run: |
          sudo apt install -y allure
          allure generate reports/allure-results -o reports/allure-report --clean

      - name: Upload report
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: allure-report
          path: reports/allure-report
```

### Jenkins Pipeline 示例

```groovy
stage('API Test') {
    steps {
        sh '''
            pip install -r requirements.txt
            pytest -m smoke --alluredir=reports/allure-results || true
            allure generate reports/allure-results -o reports/allure-report --clean
        '''
    }
    post {
        always {
            allure includeProperties: false,
                   results: [[path: 'reports/allure-results']]
        }
    }
}
```

---

## 七、测试数据与前置条件

### 认证防护

所有自动化测试共享一个 Session 级 `logged_in_client` fixture，在 `conftest.py` 中定义：

```python
@pytest.fixture(scope="session")
def logged_in_client(client):
    auth = AuthHelper(client)
    auth.register(TEST_USERNAME, TEST_PASSWORD)   # 幂等注册
    auth.login(TEST_USERNAME, TEST_PASSWORD)       # 登录获取 Session
    return client
```

- Session 作用域：整个测试运行只登录一次，后续用例复用 Cookie
- 注册操作幂等：即使账号已存在也不影响后续流程

### 测试数据生命周期

| 数据 | 创建方式 | 清理方式 |
|------|----------|----------|
| 对话 (conversation) | fixture `new_conversation` | 无需清理（无业务影响） |
| 知识库 (knowledge_base) | fixture `new_knowledge_base` | yield 后自动 DELETE |
| 上传文件 | 需要 `test_data/pdfs/sample.pdf` | 通过删除知识库级联清理 |
| 注册用户 | `autotest_user`（固定账号） | 持久保留 |

---

## 八、扩展指南

### 8.1 新增接口封装

1. 在 `apis/` 下新增模块文件，继承已有的 APIClient 实例
2. 参考现有方法风格：方法名 = 语义化动作，返回 `requests.Response`

### 8.2 新增测试用例

1. 在 `testcases/` 下新增或追加
2. 使用 `@allure.feature` / `@allure.story` / `@allure.title` 装饰
3. 添加对应 `@pytest.mark.xxx` 标记
4. 需要认证的用例直接使用 `logged_in_client` fixture

### 8.3 多环境切换

通过环境变量注入实现：

```bash
# 开发环境
export API_BASE_URL=http://dev.example.com:8000

# 测试环境
export API_BASE_URL=http://test.example.com:8000

# 预发环境
export API_BASE_URL=http://staging.example.com:8000
```

### 8.4 测试报告指标

Allure 报告自动汇总以下指标：

- **用例通过率**: 按模块/标记/严重级别统计
- **执行耗时**: 每个用例及整体耗时分布
- **失败详情**: 请求/响应快照、异常堆栈
- **重试记录**: rerun 次数和原因
- **趋势对比**: 历史执行趋势（需 Allure TestOps 或 Jenkins 插件）

---

## 九、接口自动化建议（来自原始文档）

> 1. **认证前置**: 所有 API 接口需要先调用 `POST /login` 获取 Session Cookie，后续请求携带 Cookie → 通过 `logged_in_client` Session 级 fixture 实现
> 2. **SSE 流式接口**: `/api/chat` 返回 `text/event-stream`，需要使用支持 SSE 的 HTTP 客户端进行测试 → 通过 `client.post_sse()` 流式解析实现
> 3. **文件上传**: `/api/knowledge-bases/{kb_id}/upload` 使用 `multipart/form-data`，仅允许 PDF 文件 → 已覆盖正常上传 + 非法文件类型校验
> 4. **CSV 导出**: `/api/export/testcases` 直接返回文件流 → 已覆盖正常导出 + 404 场景
> 5. **异步处理**: 文件上传后状态从 `pending` → `processing` → `completed`/`failed`，需要轮询检查状态 → 通过 `poll_until()` 轮询工具函数实现
