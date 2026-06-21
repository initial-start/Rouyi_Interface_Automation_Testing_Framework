"""
登录模块测试用例 — 数据驱动版 (parametrize)

与 test_login.py 的区别：
    - 原版：4 个方法，各取一个 YAML key
    - 本版：1 个方法 + parametrize 自动展开成 4 条用例
    - 加新场景：只需在 login_data.yaml 加一个节点，不改代码
"""
import allure
import pytest
from utils.data_reader import load_yaml
from utils.assert_utils import assert_that
from api.login_api import LoginApi
from core.api_client import ApiClient


# ===== 1. 读取 YAML，包装成 parametrize 格式 =====
login_data = load_yaml("login_data.yaml")

data_list = [
    pytest.param(
        case_id,
        case,
        # 标记跟着数据走：smoke / login
        marks=getattr(pytest.mark, case.get("marker", "login")),
    )
    for case_id, case in login_data.items()
]
# data_list 内部结构：
# [
#     pytest.param("login_success",        {...}, marks=pytest.mark.smoke),
#     pytest.param("login_wrong_password", {...}, marks=pytest.mark.login),
#     pytest.param("login_empty_username", {...}, marks=pytest.mark.login),
#     pytest.param("login_empty_password", {...}, marks=pytest.mark.login),
# ]


@allure.feature("登录模块")
class TestLoginParametrize:

    # ===== 2. 一条方法，跑完所有场景 =====
    @allure.story("登录接口")
    @pytest.mark.parametrize("case_id, case", data_list)
    def test_login(self, case_id, case):
        """
        数据驱动：根据 YAML 数据自动展开为多条用例
        - case_id: 场景标识，如 "login_success"
        - case:    场景数据，如 {"description":..., "data":{...}, "expected":{...}}
        """
        allure.dynamic.title(case["description"])

        # ---- 发请求 ----
        auth = case.get("auth", "normal")

        with allure.step("发送登录请求"):
            client = ApiClient()

            if auth == "double_login":
                # 前置条件 maxSession=1：先登录成功，再用同一账号登录应被拒绝
                with allure.step("第一次登录（成功）"):
                    resp1 = LoginApi.login(client,case["data"])
                    data1 = resp1.json()
                    assert data1.get("code") == 0, f"第一次登录应成功: {data1}"
                with allure.step("第二次登录（应被拒绝）"):
                    client2 = ApiClient()
                    resp = LoginApi.login(client2, case["data"])

            elif auth == "multi_retry":
                # 前置条件 maxRetryCount=5：连续输错5次后，第6次+应返回锁定
                wrong_data = dict(case["data"])
                with allure.step("连续输错密码超过限制次数"):
                    for i in range(6):
                        client_i = ApiClient()
                        resp = LoginApi.login(client_i, wrong_data)
                        if i < 5:
                            allure.attach(f"第{i+1}次错误: {resp.json().get('msg','')}",
                                          f"retry_{i+1}", allure.attachment_type.TEXT)
                    # 第6次（循环结束后 resp 是最后一次的响应）

            else:
                resp = LoginApi.login(client,case["data"])

        # ---- 断言：根据 expected.code 走不同逻辑 ----
        expected_code = case.get("expected", {}).get("code", 0)

        if expected_code == 0:
            # 成功场景
            assert_that.status_code(resp, 200)
            data = resp.json()
            with allure.step("验证登录成功"):
                assert data.get("code") == 0, f"登录失败: {data}"
                assert data.get("msg") in ("操作成功", "登录成功")
        else:
            # 失败场景
            with allure.step("验证登录失败"):
                assert resp.status_code in (200, 400, 500)
                if resp.status_code == 200:
                    data = resp.json()
                    assert data.get("code") != 0, f"预期失败但返回成功: {data}"
