"""
用户管理 - 修改用户
"""
import allure, pytest
from utils.data_reader import load_yaml
from utils.auth_utils import setup_auth
from utils.assert_utils import assert_that
from api.user_api import UserApi
from core.api_client import ApiClient

_data = load_yaml("test_update_user.yaml")
_data_list = [
    pytest.param(k, v, marks=getattr(pytest.mark, v.get("marker", "user")))
    for k, v in _data.items()
]

@allure.feature("用户管理")
class TestUpdateUser:
    @allure.story("修改用户")
    @pytest.mark.parametrize("case_id, case", _data_list)
    def test_update_user(self, case_id, case, clean_data):
        allure.dynamic.title(case["description"])
        expected = case.get("expected", {})
        ct = case.get("content_type", "")
        method = case.get("method", "PUT")
        req = case.get("data", {})

        client = ApiClient()
        setup_auth(client, case.get("auth", "login"))

        if expected.get("status_code") == 302:
            resp = getattr(client, method.lower())("/test/user/update", json=req, allow_redirects=False)
        elif ct == "raw_json":
            resp = UserApi.update_raw(client, req)
        elif method != "PUT":
            resp = getattr(client, method.lower())("/test/user/update", data=req)
        elif ct != "json":
            resp = UserApi.update_form(client, req)
        else:
            resp = UserApi.update(client, req)

        if "status_code" in expected:
            assert_that.status_code(resp, expected["status_code"]); return
        if expected.get("code") == 0:
            assert_that.success(resp, expected.get('msg'))
        else:
            assert_that.fail(resp)

        if "data_fields" in expected:
            assert_that.data_fields(resp, expected["data_fields"])
