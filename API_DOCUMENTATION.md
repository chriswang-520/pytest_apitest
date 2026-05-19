# RAG TestCases Generator - 接口文档

## 项目概述

- **框架**: FastAPI 0.136.1
- **服务器**: Uvicorn 0.46.0（生产环境 4 workers，端口 8000）
- **数据库**: SQLAlchemy 2.0 ORM（开发环境 SQLite，生产环境 MySQL/pymysql）
- **向量数据库**: ChromaDB 1.5.9
- **LLM**: DeepSeek（聊天），阿里云 DashScope `text-embedding-v4`（嵌入）
- **认证方式**: Session-based（Starlette SessionMiddleware + bcrypt 密码哈希）
- **Base URL**: `http://host:8000`（无前缀）

---

## 认证说明

所有 API 接口（除登录/注册页面外）都需要 Session 认证。认证流程：

1. `POST /login` 成功后，Session 存储 `user_id`、`username`、`login_time`
2. 后续请求自动携带 Cookie，服务端从 Session 中提取用户信息
3. 未登录访问受保护接口返回 `401 {"error": "未登录"}`

---

## 一、页面接口

### 1. 首页

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/` |
| **认证** | 可选（已登录跳转到 `/chat`，未登录显示登录页） |

**响应**: HTML 页面（`login.html` 或重定向到 `/chat`）

---

### 2. 登录页

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/login` |
| **认证** | 无 |

**响应**: HTML 页面（`login.html`）

---

### 3. 注册页

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/register` |
| **认证** | 无 |

**响应**: HTML 页面（`register.html`）

---

### 4. 聊天主页面

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/chat` |
| **认证** | 需要登录 |

**响应**: HTML 页面（`index.html`），携带 `{"username": username}` 上下文

---

### 5. 知识库管理页

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/knowledge` |
| **认证** | 需要登录 |

**响应**: HTML 页面（`func_main.html`），携带 `{"username": username}` 上下文

---

### 6. 知识库详情页

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/knowledge-detail` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `kb_id` | string | 否 | Query | 知识库 ID |

**响应**: HTML 页面（`knowledge_detail.html`），携带 `{"kb_id": kb_id}` 上下文

---

## 二、认证接口

### 7. 用户注册

| 属性 | 值 |
|------|-----|
| **方法** | `POST` |
| **路径** | `/register` |
| **Content-Type** | `application/x-www-form-urlencoded` |
| **认证** | 无 |

**请求参数**（表单）:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `username` | string | 是 | 用户名，3-50 字符 |
| `password` | string | 是 | 密码，最少 6 字符 |

**成功响应**: `303 See Other` 重定向到 `/login`

**错误响应**:

```json
// 400 Bad Request
{"detail": "用户名已存在"}
```

---

### 8. 用户登录

| 属性 | 值 |
|------|-----|
| **方法** | `POST` |
| **路径** | `/login` |
| **Content-Type** | `application/x-www-form-urlencoded` |
| **认证** | 无 |

**请求参数**（表单）:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `username` | string | 是 | 用户名 |
| `password` | string | 是 | 密码 |

**成功响应**: `303 See Other` 重定向到 `/chat`，Session 写入 `user_id`、`username`、`login_time`

**错误响应**:

```json
// 401 Unauthorized
{"detail": "用户名或密码错误"}
```

---

### 9. 退出登录

| 属性 | 值 |
|------|-----|
| **方法** | `POST` |
| **路径** | `/logout` |
| **认证** | 需要登录 |

**成功响应**: 清除 Session，重定向到 `/login?logout=true`

---

## 三、对话/聊天接口

### 10. 获取对话历史列表

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/api/history` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `scenario` | string | 是 | Query | 场景类型 |
| `knowledge_base_id` | string | 否 | Query | 知识库 ID（筛选条件） |

**成功响应** (200):

```json
{
  "groups": [
    {
      "time_group": "今日",
      "conversations": [
        {
          "id": "uuid-string",
          "title": "对话标题",
          "updated_at": "2026-05-09T10:30:00"
        }
      ]
    },
    {
      "time_group": "3日内",
      "conversations": []
    },
    {
      "time_group": "最近7天",
      "conversations": []
    },
    {
      "time_group": "更早",
      "conversations": []
    }
  ]
}
```

---

### 11. 获取对话消息

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/api/conversation/{conversation_id}` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `conversation_id` | string | 是 | Path | 对话 ID（UUID） |

**成功响应** (200):

```json
{
  "messages": [
    {
      "id": 1,
      "conversation_id": "uuid-string",
      "role": "user",
      "content": "消息内容",
      "timestamp": "2026-05-09T10:30:00",
      "knowledge_base_id": null
    },
    {
      "id": 2,
      "conversation_id": "uuid-string",
      "role": "assistant",
      "content": "回复内容",
      "timestamp": "2026-05-09T10:30:05",
      "knowledge_base_id": null
    }
  ]
}
```

**错误响应**:

```json
// 404 Not Found
{"error": "对话不存在"}
```

---

### 12. 创建新对话

| 属性 | 值 |
|------|-----|
| **方法** | `POST` |
| **路径** | `/api/conversation/new` |
| **Content-Type** | `application/x-www-form-urlencoded` |
| **认证** | 需要登录 |

**请求参数**（表单）:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `scenario` | string | 是 | 场景类型 |
| `knowledge_base_id` | string | 否 | 关联知识库 ID |

**成功响应** (200):

```json
{
  "conversation_id": "generated-uuid",
  "title": "新对话"
}
```

---

### 13. 发送聊天消息（SSE 流式）

| 属性 | 值 |
|------|-----|
| **方法** | `POST` |
| **路径** | `/api/chat` |
| **Content-Type** | `application/json` |
| **响应类型** | `text/event-stream` (SSE) |
| **认证** | 需要登录 |

**请求体** (JSON):

```json
{
  "message": "用户消息内容",
  "scenario": "requeirement_analysis",
  "conversation_id": "existing-or-new-uuid",
  "knowledge_base_id": null
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `message` | string | 是 | 用户消息 |
| `scenario` | string | 是 | 场景类型 |
| `conversation_id` | string | 是 | 对话 ID（UUID） |
| `knowledge_base_id` | string \| null | 否 | 关联知识库 ID |

**SSE 事件流格式**:

```
data: {"token": "生"}

data: {"token": "成"}

data: {"token": "的"}

data: {"token": "文"}

data: {"token": "本"}

data: {"conversation_title": "自动生成的标题"}

data: [DONE]

```

事件类型说明：

| 事件 | 说明 |
|------|------|
| `{"token": "<text>"}` | LLM 流式输出的单个 token |
| `{"conversation_title": "<title>"}` | 新对话时自动生成的标题，仅发送一次 |
| `[DONE]` | 流结束标记 |

**错误响应**:

```json
// 400 Bad Request
{"error": "消息不能为空"}
{"error": "缺少场景"}
{"error": "缺少会话ID"}

// 401 Unauthorized
{"error": "未登录"}
```

---

### 14. 重命名对话

| 属性 | 值 |
|------|-----|
| **方法** | `POST` |
| **路径** | `/api/conversation/{conversation_id}/rename` |
| **Content-Type** | `application/json` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `conversation_id` | string | 是 | Path | 对话 ID |

**请求体** (JSON):

```json
{
  "title": "新的对话标题"
}
```

**成功响应** (200):

```json
{
  "success": true,
  "message": "对话重命名成功",
  "conversation": {
    "id": "uuid",
    "title": "新的对话标题",
    "updated_at": "2026-05-09T10:30:00"
  }
}
```

**错误响应**:

```json
// 404 Not Found
{"error": "对话不存在"}
```

---

### 15. 删除对话

| 属性 | 值 |
|------|-----|
| **方法** | `DELETE` |
| **路径** | `/api/conversation/{conversation_id}` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `conversation_id` | string | 是 | Path | 对话 ID |

**成功响应** (200):

```json
{
  "success": true,
  "message": "对话删除成功"
}
```

**错误响应**:

```json
// 404 Not Found
{"error": "对话不存在"}
```

---

### 16. 导出测试用例为 CSV

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/api/export/testcases` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `conversation_id` | string | 是 | Query | 对话 ID |

**成功响应**: CSV 文件下载

- Content-Type: `text/csv`
- 文件名: `testcases_{conversation_id}.csv`

**错误响应**:

```json
// 404 Not Found
{"error": "未找到测试用例"}
{"error": "未找到表格数据"}
```

---

## 四、知识库接口

### 17. 创建知识库

| 属性 | 值 |
|------|-----|
| **方法** | `POST` |
| **路径** | `/api/knowledge-bases/` |
| **Content-Type** | `application/json` |
| **认证** | 需要登录 |

**请求体** (JSON):

```json
{
  "name": "我的知识库",
  "description": "知识库描述信息"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `name` | string | 是 | 知识库名称 |
| `description` | string | 否 | 知识库描述，默认为空字符串 |

**成功响应** (201):

```json
{
  "id": "generated-uuid",
  "name": "我的知识库",
  "description": "知识库描述信息",
  "collection_name": "auto-generated-collection-name",
  "file_count": 0,
  "created_at": "2026-05-09T10:30:00",
  "updated_at": "2026-05-09T10:30:00",
  "files": []
}
```

---

### 18. 获取知识库列表

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/api/knowledge-bases/` |
| **认证** | 需要登录 |

**成功响应** (200):

```json
[
  {
    "id": "uuid-1",
    "name": "知识库1",
    "description": "描述",
    "collection_name": "col-1",
    "file_count": 3,
    "created_at": "2026-05-09T10:30:00",
    "updated_at": "2026-05-09T10:30:00",
    "files": [
      {
        "id": "file-uuid",
        "filename": "document.pdf",
        "file_size": 102400,
        "file_type": "pdf",
        "status": "completed",
        "chunk_count": 15,
        "uploaded_at": "2026-05-09T10:30:00"
      }
    ]
  }
]
```

---

### 19. 获取知识库详情

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/api/knowledge-bases/{kb_id}` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `kb_id` | string | 是 | Path | 知识库 ID |

**成功响应** (200):

```json
{
  "id": "uuid",
  "name": "知识库名称",
  "description": "描述",
  "collection_name": "collection-name",
  "file_count": 3,
  "created_at": "2026-05-09T10:30:00",
  "updated_at": "2026-05-09T10:30:00",
  "files": []
}
```

**错误响应**:

```json
// 404 Not Found
{"detail": "知识库不存在"}
```

---

### 20. 更新知识库

| 属性 | 值 |
|------|-----|
| **方法** | `PUT` |
| **路径** | `/api/knowledge-bases/{kb_id}` |
| **Content-Type** | `application/json` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `kb_id` | string | 是 | Path | 知识库 ID |

**请求体** (JSON):

```json
{
  "name": "更新后的名称",
  "description": "更新后的描述"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `name` | string | 否 | 新的知识库名称 |
| `description` | string | 否 | 新的知识库描述 |

**成功响应** (200): 同 `KnowledgeBaseResponse` 结构

**错误响应**:

```json
// 404 Not Found
{"detail": "知识库不存在"}
```

---

### 21. 上传文件到知识库

| 属性 | 值 |
|------|-----|
| **方法** | `POST` |
| **路径** | `/api/knowledge-bases/{kb_id}/upload` |
| **Content-Type** | `multipart/form-data` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `kb_id` | string | 是 | Path | 知识库 ID |
| `file` | file | 是 | Form | 上传的文件 |

**上传限制**:

- 最大文件大小: **50 MB**
- 允许的文件类型: **仅 PDF** (`.pdf`)
- 文件处理方式: 异步后台处理（状态: `pending` -> `processing` -> `completed`/`failed`）

**成功响应** (200):

```json
{
  "success": true,
  "message": "文件上传成功，正在后台处理",
  "file_id": "generated-file-uuid",
  "filename": "uploaded.pdf"
}
```

**错误响应**:

```json
// 400 Bad Request
{"detail": "文件名不能为空"}
{"detail": "仅支持上传 PDF 文件"}
{"detail": "文件大小不能超过 50MB"}

// 500 Internal Server Error
{"detail": "文件上传失败"}
```

---

### 22. 删除知识库

| 属性 | 值 |
|------|-----|
| **方法** | `DELETE` |
| **路径** | `/api/knowledge-bases/{kb_id}` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `kb_id` | string | 是 | Path | 知识库 ID |

**成功响应** (200):

```json
{
  "success": true,
  "message": "知识库删除成功"
}
```

**错误响应**:

```json
// 404 Not Found
{"detail": "知识库不存在"}

// 500 Internal Server Error
{"detail": "删除知识库失败"}
```

---

### 23. 删除知识库中的文件

| 属性 | 值 |
|------|-----|
| **方法** | `DELETE` |
| **路径** | `/api/knowledge-bases/{kb_id}/files/{file_id}` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `kb_id` | string | 是 | Path | 知识库 ID |
| `file_id` | string | 是 | Path | 文件 ID |

**成功响应** (200):

```json
{
  "message": "文件删除成功"
}
```

**错误响应**:

```json
// 404 Not Found
{"detail": "文件不存在"}
```

---

### 24. 获取向量集合信息

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/api/knowledge-bases/{kb_id}/collection-info` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `kb_id` | string | 是 | Path | 知识库 ID |

**成功响应** (200):

```json
{
  "name": "collection-name",
  "count": 150,
  "metadata": {}
}
```

**错误响应**:

```json
// 404 Not Found
{"detail": "向量集合不存在"}
```

---

### 25. 获取知识库文件列表

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/api/knowledge-bases/{kb_id}/files` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `kb_id` | string | 是 | Path | 知识库 ID |

**成功响应** (200):

```json
[
  {
    "id": "file-uuid",
    "filename": "document.pdf",
    "file_path": "/uploads/kb-id/doc.pdf",
    "file_size": 102400,
    "file_type": "pdf",
    "status": "completed",
    "chunk_count": 15,
    "uploaded_at": "2026-05-09T10:30:00",
    "processed_at": "2026-05-09T10:31:00"
  }
]
```

文件状态说明:

| 状态 | 说明 |
|------|------|
| `pending` | 等待处理 |
| `processing` | 正在处理中 |
| `completed` | 处理完成 |
| `failed` | 处理失败 |

---

### 26. 预览/下载文件

| 属性 | 值 |
|------|-----|
| **方法** | `GET` |
| **路径** | `/api/files/{file_id}/preview` |
| **认证** | 需要登录 |

**请求参数**:

| 参数名 | 类型 | 必填 | 位置 | 说明 |
|--------|------|------|------|------|
| `file_id` | string | 是 | Path | 文件 ID |

**成功响应**: 文件二进制流（`FileResponse`，自动检测安全的 MIME 类型）

**错误响应**:

```json
// 404 Not Found
{"detail": "文件不存在"}

// 500 Internal Server Error
{"detail": "文件预览失败"}
```

---

## 五、数据模型参考

### Pydantic 请求模型

```python
# 聊天请求
class ChatRequest(BaseModel):
    message: str                              # 必填，用户消息
    scenario: str                             # 必填，场景类型
    conversation_id: str                      # 必填，对话ID (UUID)
    knowledge_base_id: str | None = None      # 可选，关联知识库ID

# 知识库创建
class KnowledgeBaseCreate(BaseModel):
    name: str                                 # 必填，知识库名称
    description: str = ""                     # 可选，描述

# 知识库更新
class KnowledgeBaseUpdate(BaseModel):
    name: str | None = None                   # 可选，名称
    description: str | None = None            # 可选，描述
```

### Pydantic 响应模型

```python
class KnowledgeFileResponse(BaseModel):
    id: str
    filename: str
    file_size: int
    file_type: str
    status: str                # pending | processing | completed | failed
    chunk_count: int
    uploaded_at: datetime

class KnowledgeBaseResponse(BaseModel):
    id: str
    name: str
    description: str
    collection_name: str
    file_count: int
    created_at: datetime
    updated_at: datetime
    files: list[KnowledgeFileResponse]
```

---

## 六、通用错误响应

### 认证错误

```json
// 401 Unauthorized - 未登录或登录过期
{"error": "未登录"}
```

### 业务错误

```json
// 400 Bad Request - 参数校验失败
{"error": "消息不能为空"}
{"error": "缺少场景"}
{"error": "缺少会话ID"}
{"detail": "文件名不能为空"}
{"detail": "仅支持上传 PDF 文件"}
{"detail": "文件大小不能超过 50MB"}
{"detail": "用户名已存在"}

// 401 Unauthorized - 凭证错误
{"detail": "用户名或密码错误"}

// 404 Not Found - 资源不存在
{"error": "对话不存在"}
{"error": "未找到测试用例"}
{"error": "未找到表格数据"}
{"detail": "知识库不存在"}
{"detail": "文件不存在"}
{"detail": "向量集合不存在"}

// 500 Internal Server Error - 服务端异常
{"detail": "文件预览失败"}
{"detail": "删除知识库失败"}
{"detail": "文件上传失败"}
```

---

## 七、场景类型 (Scenario) 枚举

| 场景值 | 说明 |
|--------|------|
| `requeirement_analysis` | 需求分析 |
| `testcase_generation` | 测试用例生成 |
| `devops_tool` | DevOps 工具 |
| `product_manual` | 产品手册 |

---

## 八、接口汇总表

| # | 方法 | 路径 | 认证 | 类型 | 说明 |
|---|------|------|------|------|------|
| 1 | GET | `/` | 可选 | 页面 | 首页（重定向） |
| 2 | GET | `/login` | 无 | 页面 | 登录页 |
| 3 | GET | `/register` | 无 | 页面 | 注册页 |
| 4 | GET | `/chat` | 需要 | 页面 | 聊天主页面 |
| 5 | GET | `/knowledge` | 需要 | 页面 | 知识库管理页 |
| 6 | GET | `/knowledge-detail` | 需要 | 页面 | 知识库详情页 |
| 7 | POST | `/register` | 无 | 认证 | 用户注册 |
| 8 | POST | `/login` | 无 | 认证 | 用户登录 |
| 9 | POST | `/logout` | 需要 | 认证 | 退出登录 |
| 10 | GET | `/api/history` | 需要 | 对话 | 获取对话历史列表 |
| 11 | GET | `/api/conversation/{id}` | 需要 | 对话 | 获取对话消息 |
| 12 | POST | `/api/conversation/new` | 需要 | 对话 | 创建新对话 |
| 13 | POST | `/api/chat` | 需要 | 对话 | 发送消息（SSE 流式） |
| 14 | POST | `/api/conversation/{id}/rename` | 需要 | 对话 | 重命名对话 |
| 15 | DELETE | `/api/conversation/{id}` | 需要 | 对话 | 删除对话 |
| 16 | GET | `/api/export/testcases` | 需要 | 对话 | 导出测试用例 CSV |
| 17 | POST | `/api/knowledge-bases/` | 需要 | 知识库 | 创建知识库 |
| 18 | GET | `/api/knowledge-bases/` | 需要 | 知识库 | 获取知识库列表 |
| 19 | GET | `/api/knowledge-bases/{id}` | 需要 | 知识库 | 获取知识库详情 |
| 20 | PUT | `/api/knowledge-bases/{id}` | 需要 | 知识库 | 更新知识库 |
| 21 | POST | `/api/knowledge-bases/{id}/upload` | 需要 | 知识库 | 上传文件到知识库 |
| 22 | DELETE | `/api/knowledge-bases/{id}` | 需要 | 知识库 | 删除知识库 |
| 23 | DELETE | `/api/knowledge-bases/{id}/files/{fid}` | 需要 | 知识库 | 删除知识库中的文件 |
| 24 | GET | `/api/knowledge-bases/{id}/collection-info` | 需要 | 知识库 | 获取向量集合信息 |
| 25 | GET | `/api/knowledge-bases/{id}/files` | 需要 | 知识库 | 获取知识库文件列表 |
| 26 | GET | `/api/files/{id}/preview` | 需要 | 知识库 | 预览/下载文件 |

---

## 九、补充说明

### Swagger 文档

项目未自定义 OpenAPI 配置，使用 FastAPI 默认自动生成的文档：

- Swagger UI: `http://host:8000/docs`
- ReDoc: `http://host:8000/redoc`
- OpenAPI JSON: `http://host:8000/openapi.json`

### 接口自动化建议

1. **认证前置**: 所有 API 接口需要先调用 `POST /login` 获取 Session Cookie，后续请求携带 Cookie
2. **SSE 流式接口**: `/api/chat` 返回 `text/event-stream`，需要使用支持 SSE 的 HTTP 客户端进行测试
3. **文件上传**: `/api/knowledge-bases/{kb_id}/upload` 使用 `multipart/form-data`，仅允许 PDF 文件
4. **CSV 导出**: `/api/export/testcases` 直接返回文件流
5. **异步处理**: 文件上传后状态从 `pending` → `processing` → `completed`/`failed`，需要轮询 `/api/knowledge-bases/{kb_id}/files` 检查状态
