"""
统一认证处理 - 所有测试文件共用
"""
from core.config_loader import config


def setup_auth(client, auth_type: str = "login"):
    """
    根据 auth_type 设置认证状态
    login         → 正常登录
    none          → 不登录
    fake_cookie   → 设置伪造 JSESSIONID
    expired_cookie → 设置过期 JSESSIONID
    low_privilege → 用低权限账号登录
    """
    if auth_type == "none":
        pass
    elif auth_type == "fake_cookie":
        client.session.cookies.set("JSESSIONID", "fake_invalid_session_12345")
    elif auth_type == "expired_cookie":
        client.session.cookies.set("JSESSIONID", "expired_session_00000")
    elif auth_type == "low_privilege":
        client.login(
            username=config.low_privilege_username,
            password=config.low_privilege_password,
        )
    else:
        client.login()
