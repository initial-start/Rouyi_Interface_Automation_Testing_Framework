"""
用户管理 - 删除用户 (DELETE /test/user/{userId})
"""
import allure
import pytest
from utils.data_reader import load_yaml
from utils.request_helper import send_request
from utils.auth_helper import setup_auth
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

        client = ApiClient()
        setup_auth(client, case.get("auth", "login"))

        resp = send_request(
            client, case.get("method", "DELETE"), case["path"],
            case.get("data", {}),
            allow_redirects=(expected.get("status_code") != 302),
        )

        if "status_code" in expected:
            assert resp.status_code == expected["status_code"]
            return
        assert resp.status_code == 200
        assert resp.json().get("code") == expected.get("code")
