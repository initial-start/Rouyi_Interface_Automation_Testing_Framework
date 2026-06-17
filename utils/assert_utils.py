"""
断言工具 - 封装常用断言，失败时附加详情
"""
import json
from typing import Union
import allure


class AssertUtils:
    @staticmethod
    def status_code(response, expected: int):
        """断言 HTTP 状态码"""
        actual = response.status_code
        with allure.step(f"断言状态码: 期望={expected}, 实际={actual}"):
            assert actual == expected, f"状态码不匹配: 期望 {expected}, 实际 {actual}"

    @staticmethod
    def json_contains(response, field: str, expected_value=None):
        """断言响应 JSON 中包含某字段，可选断言值"""
        try:
            data = response.json()
        except Exception:
            raise AssertionError(f"响应不是合法 JSON: {response.text[:200]}")

        actual = data.get(field)
        with allure.step(f"断言字段 [{field}]: 期望={expected_value}, 实际={actual}"):
            assert field in data, f"响应中缺少字段 [{field}]"
            if expected_value is not None:
                assert actual == expected_value, f"字段 [{field}] 值不匹配: 期望 {expected_value}, 实际 {actual}"

    @staticmethod
    def json_equals(response, field: str, expected_value):
        """断言 JSON 字段等于某值（别名）"""
        AssertUtils.json_contains(response, field, expected_value)

    @staticmethod
    def success(response, msg_field: str = "msg"):
        """断言响应码为 200 且 code == 200（若依通用成功判断）"""
        AssertUtils.status_code(response, 200)
        try:
            data = response.json()
            with allure.step(f"断言业务状态码: code={data.get('code')}"):
                assert data.get("code") == 0, f"业务状态码非 0: {data}"
        except json.JSONDecodeError:
            raise AssertionError("响应不是 JSON")

    @staticmethod
    def fail(response, msg_field: str = "msg"):
        """断言业务失败（code != 200）"""
        AssertUtils.status_code(response, 200)
        data = response.json()
        with allure.step(f"断言业务失败: code={data.get('code')}"):
            assert data.get("code") != 0, f"预期成功但业务码居然为 0: {data}"


# 便捷模块级实例
assert_that = AssertUtils()
