"""
用户管理 - 获取用户列表
"""
import allure, pytest
from utils.data_reader import load_yaml
from utils.auth_utils import setup_auth
from utils.assert_utils import assert_that
from api.user_api import UserApi
from core.api_client import ApiClient

_data = load_yaml("test_get_user_list.yaml")
_data_list = [
    pytest.param(k, v, marks=getattr(pytest.mark, v.get("marker", "user")))
    for k, v in _data.items()
]

@allure.feature("用户管理")
class TestUserList:
    @allure.story("获取用户列表")
    @pytest.mark.parametrize("case_id, case", _data_list)
    def test_user_list(self, case_id, case, clean_data):
        allure.dynamic.title(case["description"])
        expected = case.get("expected", {})
        method = case.get("method", "GET")
        req = case.get("data", {})

        client = ApiClient()
        setup_auth(client, case.get("auth", "login"))

        if method != "GET":
            resp = getattr(client, method.lower())("/test/user/list", data=req)
        elif expected.get("status_code") == 302:
            resp = client.get("/test/user/list", params=req, allow_redirects=False)
        else:
            resp = UserApi.list(client, req)

        if "status_code" in expected:
            assert_that.status_code(resp, expected["status_code"]); return
        if expected.get("code") == 0:
            assert_that.success(resp, expected.get('msg'))
        else:
            assert_that.fail(resp)

        if "data_fields" in expected:
            assert_that.data_fields(resp, expected["data_fields"])

        u = resp.json().get("data", [])
        if expected.get("has_data"): assert len(u) > 0
        if "required_fields" in expected:
            for f in expected["required_fields"]:
                for i, x in enumerate(u): assert f in x, f"[{i}]缺{f}"
        if "exact_fields" in expected:
            a = set(expected["exact_fields"])
            for i, x in enumerate(u): assert not set(x.keys())-a, f"[{i}]冗余"
        if "unique_field" in expected:
            f = expected["unique_field"]; vv = [x[f] for x in u if f in x]
            assert len(vv) == len(set(vv)), f"{f}重复"
        if "field_types" in expected:
            pt = {"int": int, "str": str}
            for f, t in expected["field_types"].items():
                for i, x in enumerate(u):
                    if f in x: assert isinstance(x[f], pt.get(t, str))
