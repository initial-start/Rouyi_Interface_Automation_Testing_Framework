"""
用户管理 - 获取用户列表 (GET /test/user/list)
"""
import allure
import pytest
from utils.data_reader import load_yaml
from utils.request_helper import send_request
from utils.auth_helper import setup_auth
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

        client = ApiClient()
        setup_auth(client, case.get("auth", "login"))

        resp = send_request(
            client, case.get("method", "GET"), case["path"],
            case.get("data", {}),
            allow_redirects=(expected.get("status_code") != 302),
        )

        if "status_code" in expected:
            assert resp.status_code == expected["status_code"]
            return
        assert resp.status_code == 200
        data = resp.json()
        assert data.get("code") == expected.get("code")

        # 列表特有校验
        user_list = data.get("data", [])

        if expected.get("data_is_list"):
            assert isinstance(user_list, list)
        if expected.get("has_data"):
            assert len(user_list) > 0, "列表为空"

        if "required_fields" in expected:
            for i, u in enumerate(user_list):
                for f in expected["required_fields"]:
                    assert f in u, f"第{i}条缺失字段: {f}"

        if "exact_fields" in expected:
            allowed = set(expected["exact_fields"])
            for i, u in enumerate(user_list):
                extra = set(u.keys()) - allowed
                assert not extra, f"第{i}条冗余: {extra}"

        if "unique_field" in expected:
            field = expected["unique_field"]
            vals = [u[field] for u in user_list if field in u]
            dups = {v for v in vals if vals.count(v) > 1}
            assert not dups, f"{field} 重复: {dups}"

        if "field_types" in expected:
            pt = {"int": int, "str": str, "float": float, "bool": bool}
            for f, t in expected["field_types"].items():
                for i, u in enumerate(user_list):
                    if f in u:
                        assert isinstance(u[f], pt.get(t, str)), \
                            f"第{i}条 {f} 类型错: 期望{t}"
