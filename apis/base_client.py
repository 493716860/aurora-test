"""API 客户端底座：统一请求会话、URL 拼接、超时和错误处理。"""

from urllib.parse import urljoin

import httpx

from config.config import EnvironmentConfig
from utils.logger import logger


class BaseApiClient:
    """所有业务 API helper 的父类，后续真实接口统一继承这里。"""

    def __init__(self, base_url: str, token: str = "", timeout: int = 10):
        """初始化 httpx 同步客户端；token 为空时也能作为 demo client 使用。"""
        self.base_url = base_url.rstrip("/") + "/"
        self.timeout = timeout

        headers = {"Content-Type": "application/json"}
        # 真实项目里建议把 token 从环境变量或密钥服务注入，不要写入仓库。
        if token:
            headers["Authorization"] = f"Bearer {token}"

        # httpx.Client 自带连接池；后续如果需要并发造数，可平滑扩展 AsyncClient。
        self.client = httpx.Client(base_url=self.base_url, headers=headers, timeout=self.timeout)

    @classmethod
    def from_env(cls):
        """从环境配置创建 API client；未配置 API_BASE_URL 时使用控制台域名兜底。"""
        base_url = EnvironmentConfig.get(
            "API_BASE_URL",
            EnvironmentConfig.get("DASHBOARD_BASE_URL", EnvironmentConfig.get("BASE_URL")),
        )
        token = EnvironmentConfig.get("API_TOKEN", "")
        timeout = int(EnvironmentConfig.get("API_TIMEOUT", 10))
        return cls(base_url=base_url, token=token, timeout=timeout)

    def request(self, method: str, path: str, **kwargs):
        """发送 HTTP 请求，并将非 2xx 响应直接抛为清晰异常。"""
        url = self._url(path)
        logger.info(f"[API] {method.upper()} {url}")
        response = self.client.request(method, path.lstrip("/"), **kwargs)
        response.raise_for_status()
        return self._parse_response(response)

    def get(self, path: str, **kwargs):
        """发送 GET 请求。"""
        return self.request("GET", path, **kwargs)

    def post(self, path: str, json: dict = None, **kwargs):
        """发送 POST 请求。"""
        return self.request("POST", path, json=json or {}, **kwargs)

    def delete(self, path: str, **kwargs):
        """发送 DELETE 请求。"""
        return self.request("DELETE", path, **kwargs)

    def _url(self, path: str) -> str:
        """拼接接口地址，调用方只需要传相对路径。"""
        return urljoin(self.base_url, path.lstrip("/"))

    @staticmethod
    def _parse_response(response: httpx.Response):
        """优先解析 JSON；无响应体时返回空字典，方便清理接口复用。"""
        if not response.content:
            return {}
        try:
            return response.json()
        except ValueError:
            return {"text": response.text}

    def close(self):
        """关闭底层连接池；长生命周期 fixture 结束时可以显式调用。"""
        self.client.close()

    def __enter__(self):
        """支持 `with BaseApiClient.from_env() as client` 的上下文用法。"""
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        """退出上下文时自动关闭 httpx.Client。"""
        self.close()
