"""
API 客户端 - 封装 requests.Session，统一管理 token、日志、超时
"""
import requests
import json
from core.config_loader import config
from core.logger import log


class ApiClient:
    """原：HTTP 客户端封装，自动注入 token
    现在：HTTP 客户端封装，Session + Cookie 认证"""

    def __init__(self, base_url: str = None):
        self.base_url = (base_url or config.base_url).rstrip("/")
        self.session = requests.Session()
        self.session.verify = config.verify_ssl
        # self.token = None

    # ==================== 认证 ====================

    # def login(self, username: str = None, password: str = None) -> dict:
    #     """登录并自动存储 token"""
    #     resp = self.post(
    #         "/login",
    #         json={
    #             "username": username or config.username,
    #             "password": password or config.password,
    #             "rememberMe": False,
    #         },
    #     )
    #     # 若依返回的 token 在 data.token 中
    #     data = resp.json()
    #     self.token = data.get("token")
    #     if self.token:
    #         self.session.headers["Authorization"] = f"Bearer {self.token}"
    #         log.info(f"登录成功，token 已注入")
    #     return data

    # Session + Cookie 模式：登录用表单格式（若依 /login 不接受 JSON）
    def login(self, username=None, password=None) -> dict:
        resp = self.post(
            "/login",
            data={
                "username": username or config.username,
                "password": password or config.password,
                "rememberMe": False,
            },
        )
        # Session + Cookie：登录成功后 Cookie 自动被 session 保存
        # 不需要手动提取 token，不需要设 Authorization header
        log.info(f"登录完成，status={resp.status_code}，Cookie 已自动保存")
        log.debug(f"Cookies: {dict(self.session.cookies)}")
        return resp.json()

    # ==================== HTTP 方法 ====================

    def _build_url(self, path: str) -> str:
        return f"{self.base_url}{path}" if path.startswith("/") else f"{self.base_url}/{path}"

    def _log_request(self, method: str, url: str, **kwargs):
        body = kwargs.get("json") or kwargs.get("data")
        log.info(f"--> {method} {url}")
        if body:
            log.debug(f"    Body: {json.dumps(body, ensure_ascii=False)}")

    def _log_response(self, resp: requests.Response):
        log.info(f"<-- {resp.status_code} {resp.request.method} {resp.url}")
        try:
            log.debug(f"    Body: {json.dumps(resp.json(), ensure_ascii=False)[:500]}")
        except Exception:
            log.debug(f"    Body: {resp.text[:500]}")

    def get(self, path: str, **kwargs) -> requests.Response:
        url = self._build_url(path)
        kwargs.setdefault("timeout", config.timeout)
        self._log_request("GET", url, **kwargs)
        resp = self.session.get(url, **kwargs)
        self._log_response(resp)
        return resp

    def post(self, path: str, **kwargs) -> requests.Response:
        url = self._build_url(path)
        kwargs.setdefault("timeout", config.timeout)
        self._log_request("POST", url, **kwargs)
        resp = self.session.post(url, **kwargs)
        self._log_response(resp)
        return resp

    def put(self, path: str, **kwargs) -> requests.Response:
        url = self._build_url(path)
        kwargs.setdefault("timeout", config.timeout)
        self._log_request("PUT", url, **kwargs)
        resp = self.session.put(url, **kwargs)
        self._log_response(resp)
        return resp

    def delete(self, path: str, **kwargs) -> requests.Response:
        url = self._build_url(path)
        kwargs.setdefault("timeout", config.timeout)
        self._log_request("DELETE", url, **kwargs)
        resp = self.session.delete(url, **kwargs)
        self._log_response(resp)
        return resp
