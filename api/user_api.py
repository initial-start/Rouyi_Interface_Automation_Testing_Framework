"""
用户管理 API

接口:
    list()          GET    /test/user/list
    save(data)      POST   /test/user/save     (JSON body)
    update(data)    PUT    /test/user/update    (JSON body)
    detail(userId)  GET    /test/user/{userId}
    delete(userId)  DELETE /test/user/{userId}
"""
from core.api_client import ApiClient

BASE = "/test/user"


class UserApi:

    @staticmethod
    def list(client: ApiClient, params: dict = None):
        """获取用户列表"""
        return client.get(f"{BASE}/list", params=params or {})

    @staticmethod
    def save(client: ApiClient, data: dict):
        """新增用户 (JSON body)"""
        return client.post(f"{BASE}/save", json=data)

    @staticmethod
    def save_raw(client: ApiClient, raw_text: str):
        """新增用户 (非法JSON测试)"""
        return client.post(f"{BASE}/save", data=raw_text,
                           headers={"Content-Type": "application/json"})

    @staticmethod
    def update(client: ApiClient, data: dict):
        """修改用户 (JSON body)"""
        return client.put(f"{BASE}/update", json=data)

    @staticmethod
    def update_raw(client: ApiClient, raw_text: str):
        """修改用户 (非法JSON测试)"""
        return client.put(f"{BASE}/update", data=raw_text,
                          headers={"Content-Type": "application/json"})

    @staticmethod
    def update_form(client: ApiClient, data: dict):
        """修改用户 (form方式)"""
        return client.put(f"{BASE}/update", data=data)

    @staticmethod
    def detail(client: ApiClient, userId):
        """获取用户详情"""
        return client.get(f"{BASE}/{userId}")

    @staticmethod
    def delete(client: ApiClient, userId):
        """删除用户"""
        return client.delete(f"{BASE}/{userId}")
