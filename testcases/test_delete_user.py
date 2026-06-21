"""
用户管理 - 删除用户
"""
import allure, pytest
from utils.data_reader import load_yaml
from utils.auth_utils import setup_auth
from utils.assert_utils import assert_that
from api.user_api import UserApi
from core.api_client import ApiClient

_data = load_yaml("test_delete_user.yaml")
_data_list = [
    pytest.param(k, v, marks=getattr(pytest.mark, v.get("marker", "user")))
    for k, v in _data.items()
]

@allure.feature("用户管理")
class TestDeleteUser:
    @allure.story("删除用户")
    @pytest.mark.parametrize("case_id, case", _data_list)
    def test_delete_user(self, case_id, case, clean_data):
        allure.dynamic.title(case["description"])
        expected = case.get("expected", {})
        method = case.get("method", "DELETE")
        uid = case.get("userId", "")
        req = case.get("data", {})

        client = ApiClient()
        setup_auth(client, case.get("auth", "login"))

        if expected.get("status_code") == 302:
            resp = client.delete(f"/test/user/{uid}", params=req, allow_redirects=False)
        elif method != "DELETE":
            resp = getattr(client, method.lower())(f"/test/user/{uid}", data=req)
        elif uid and uid not in ("user",):
            resp = UserApi.delete(client, uid)
        else:
            resp = client.delete("/test/user", data=req)

        if "status_code" in expected:
            assert_that.status_code(resp, expected["status_code"]); return
        if expected.get("code") == 0:
            assert_that.success(resp, expected.get('msg'))
        else:
            assert_that.fail(resp)

        if "data_fields" in expected:
            assert_that.data_fields(resp, expected["data_fields"])
