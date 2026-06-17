"""
testcases 层级 conftest - 测试用例专用 fixtures
"""
import pytest
from utils.data_reader import load_yaml


@pytest.fixture(scope="module")
def login_data():
    """加载登录测试数据"""
    return load_yaml("login_data.yaml")
