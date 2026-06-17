"""
根级 conftest - 定义全局 fixtures（session 级别）
"""
import sys
from pathlib import Path

import allure
import pytest

# 将项目根目录加入 Python 路径
sys.path.insert(0, str(Path(__file__).parent))

from core.api_client import ApiClient
from core.logger import log


# @pytest.fixture(scope="session")
# def api_client():
#     """
#     Session 级别的 API 客户端 fixture
#     - 整个测试会话共用同一个 Session
#     - 自动执行登录并注入 token
#     """
#     client = ApiClient()
#     log.info("===== 初始化测试会话 =====")
#
#     with allure.step("登录获取 Token"):
#         login_result = client.login()
#         token = client.token
#         assert token is not None, "登录失败：未获取到 token"
#         allure.attach(str(token), "Token", allure.attachment_type.TEXT)
#
#     yield client
#
#     log.info("===== 测试会话结束 =====")
#     client.session.close()
# 改成Cookie加session认证后
@pytest.fixture(scope="session")
def api_client():
    """
    Session 级别的 API 客户端
    - Session + Cookie 认证，登录后 Cookie 自动携带
    - 整个测试会话共用同一个 Session
    """
    client = ApiClient()
    log.info("===== 初始化测试会话 =====")

    with allure.step("登录建立会话"):
        login_result = client.login()
        # Cookie 认证：检查业务码确认登录成功
        assert login_result.get("code") == 0, f"登录失败: {login_result}"
        log.info(f"登录成功，Cookie 已自动保存")

    yield client

    log.info("===== 测试会话结束 =====")
    client.session.close()


@pytest.fixture(scope="function")
def api(api_client):
    """
    Function 级别的 API fixture，每个用例独立引用
    基于 session 级 client，无需重复登录
    """
    return api_client


@pytest.fixture(scope="function")
def raw_api():
    """纯净未登录客户端，专门测试登录接口本身"""
    return ApiClient()
