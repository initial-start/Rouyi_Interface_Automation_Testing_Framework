"""
用户管理 - 获取用户详细信息 (GET /test/user/{userId})
"""
import allure
import pytest
from utils.data_reader import load_yaml
from utils.request_helper import send_request
from utils.auth_helper import setup_auth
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

        # 列表/详情对象额外校验
        if "required_fields" in expected:
            user = data.get("data", {})
            for f in expected["required_fields"]:
                assert f in user, f"缺失字段: {f}"

        if "field_types" in expected:
            user = data.get("data", {})
            pt = {"int": int, "str": str, "float": float, "bool": bool}
            for f, t in expected["field_types"].items():
                if f in user:
                    assert isinstance(user[f], pt.get(t, str)), \
                        f"{f} 类型错误: 期望{t}"
