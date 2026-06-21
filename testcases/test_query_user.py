"""
用户管理 - 查询用户详细信息
"""
import allure, pytest
from utils.data_reader import load_yaml
from utils.auth_utils import setup_auth
from utils.assert_utils import assert_that
from api.user_api import UserApi
from core.api_client import ApiClient

_data = load_yaml("test_query_user.yaml")
_data_list = [
    pytest.param(k, v, marks=getattr(pytest.mark, v.get("marker", "user")))
    for k, v in _data.items()
]

@allure.feature("用户管理")
class TestQueryUser:
    @allure.story("获取用户详细信息")
    @pytest.mark.parametrize("case_id, case", _data_list)
    def test_query_user(self, case_id, case, clean_data):
        allure.dynamic.title(case["description"])
        expected = case.get("expected", {})
        method = case.get("method", "GET")
        uid = case.get("userId", "")
        req = case.get("data", {})

        client = ApiClient()
        setup_auth(client, case.get("auth", "login"))

        if expected.get("status_code") == 302:
            resp = client.get(f"/test/user/{uid}", params=req, allow_redirects=False)
        elif method != "GET":
            resp = getattr(client, method.lower())(f"/test/user/{uid}", data=req)
        elif uid and uid not in ("user",):
            resp = UserApi.detail(client, uid)
        else:
            resp = client.get("/test/user", params=req)

        if "status_code" in expected:
            assert_that.status_code(resp, expected["status_code"]); return
        if expected.get("code") == 0:
            assert_that.success(resp, expected.get('msg'))
        else:
            assert_that.fail(resp)

        if "data_fields" in expected:
            assert_that.data_fields(resp, expected["data_fields"])

        if "required_fields" in expected:
            user = resp.json().get("data", {})
            for f in expected["required_fields"]:
                assert f in user, f"缺失: {f}"
        if "field_types" in expected:
            user = resp.json().get("data", {})
            pt = {"int": int, "str": str}
            for f, t in expected["field_types"].items():
                if f in user: assert isinstance(user[f], pt.get(t, str))
