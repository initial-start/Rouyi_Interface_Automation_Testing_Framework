"""
登录模块 API
"""
from core.api_client import ApiClient


class LoginApi:

    @staticmethod
    def login(client: ApiClient, data: dict = None):
        """POST /login (表单格式)"""
        return client.post("/login", data=data or {})

    @staticmethod
    def captcha(client: ApiClient):
        """GET /captcha/captchaImage"""
        return client.get("/captcha/captchaImage")
