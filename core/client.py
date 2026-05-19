"""HTTP 客户端封装 —— Session 管理、Cookie 持久化、SSE 支持"""

import json
from typing import Optional

import requests
from requests.exceptions import RequestException

from config.settings import BASE_URL, REQUEST_TIMEOUT, SSE_TIMEOUT
from utils.logger import logger


class APIClient:
    """统一的 HTTP 客户端，自动管理 Session Cookie"""

    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        # 连接池优化
        adapter = requests.adapters.HTTPAdapter(
            pool_connections=10, pool_maxsize=20
        )
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)

    # ---- 通用请求方法 ----

    def _request(
        self,
        method: str,
        path: str,
        *,
        timeout: int = REQUEST_TIMEOUT,
        allow_redirects: bool = True,
        **kwargs,
    ) -> requests.Response:
        url = f"{self.base_url}{path}"
        logger.debug(f"{method} {url}")
        try:
            resp = self.session.request(
                method=method,
                url=url,
                timeout=timeout,
                allow_redirects=allow_redirects,
                **kwargs,
            )
            logger.debug(f"  <- {resp.status_code} {resp.text[:200] if resp.text else ''}")
            return resp
        except RequestException as e:
            logger.error(f"请求异常: {method} {url} - {e}")
            raise

    def get(self, path: str, **kwargs) -> requests.Response:
        return self._request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> requests.Response:
        return self._request("POST", path, **kwargs)

    def put(self, path: str, **kwargs) -> requests.Response:
        return self._request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs) -> requests.Response:
        return self._request("DELETE", path, **kwargs)

    # ---- SSE 流式请求 ----

    def post_sse(self, path: str, json_data: dict) -> list[dict]:
        """发送 SSE 请求，返回解析后的事件列表"""
        url = f"{self.base_url}{path}"
        logger.debug(f"SSE POST {url}")

        resp = self.session.post(
            url,
            json=json_data,
            timeout=SSE_TIMEOUT,
            stream=True,
            headers={"Accept": "text/event-stream"},
        )

        if resp.status_code != 200:
            logger.error(f"SSE 请求失败: {resp.status_code} {resp.text}")
            return []

        events = []
        for line in resp.iter_lines(decode_unicode=True):
            if not line:
                continue
            if line.startswith("data: "):
                data = line[6:]  # 去掉 "data: " 前缀
                if data == "[DONE]":
                    break
                try:
                    events.append(json.loads(data))
                except Exception:
                    events.append({"raw": data})
            elif line == "[DONE]":
                break

        resp.close()
        return events

    # ---- 文件下载 ----

    def download(self, path: str, **kwargs) -> requests.Response:
        """下载文件（CSV / 文件预览），返回原始 Response"""
        return self._request("GET", path, stream=True, **kwargs)

    # ---- Cookie / Session 管理 ----

    @property
    def cookies(self) -> dict:
        return dict(self.session.cookies)

    def is_logged_in(self) -> bool:
        """检查是否有有效的 Session Cookie"""
        return len(self.session.cookies) > 0

    def close(self):
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
