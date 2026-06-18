"""
testcases 层级 conftest - 测试用例专用 fixtures
"""
import pytest
from utils.data_reader import load_yaml
from utils.db_helper import DBHelper


@pytest.fixture(scope="module")
def login_data():
    """加载登录测试数据"""
    return load_yaml("login_data.yaml")


@pytest.fixture(scope="session", autouse=True)
def pre_data():
    """
    整个测试会话开始前：自动执行 pre_data.yaml 里的所有 sql_setup
    整个测试会话结束后：自动执行所有 sql_teardown 清理
    加 autouse=True 不需要手动声明，自动生效
    """
    db = DBHelper()
    pre = load_yaml("pre_data.yaml")

    # ---- 所有测试前：批量插入 ----
    for key, case in pre.items():
        sql = case.get("sql_setup", "")
        if sql:
            try:
                db.execute(sql)
                print(f"[pre_data] setup: {key}")
            except Exception as e:
                print(f"[pre_data] skip {key}: {e}")

    yield

    # ---- 所有测试后：批量删除 ----
    for key, case in pre.items():
        sql = case.get("sql_teardown", "")
        if sql:
            try:
                db.execute(sql)
                print(f"[pre_data] teardown: {key}")
            except Exception as e:
                print(f"[pre_data] skip {key}: {e}")

    db.close()


@pytest.fixture(scope="function")
def db():
    """
    每个用例独立的数据库连接
    用法: def test_xxx(self, db):
              db.insert_user("test1", "123", "13800000001")
    """
    _db = DBHelper()
    yield _db
    _db.close()


@pytest.fixture(scope="function")
def clean_data(request, db):
    """
    用例前后自动造数/清数据
    支持 YAML 中配置:
        sql_setup: "INSERT INTO sys_user ..."
        sql_teardown: "DELETE FROM sys_user WHERE ..."
    或使用默认规则:
        setup_data: {table: sys_user, fields: {user_name: xxx, ...}}
        teardown_where: {user_name: xxx}
    """
    case = request.node.callspec.params.get("case", {})

    # ---- 1. Setup: 执行造数 ----
    sql_setup = case.get("sql_setup", "")
    setup_info = case.get("setup_data", {})

    if sql_setup:
        db.execute(sql_setup)

    if setup_info:
        table = setup_info.get("table", "sys_user")
        fields = setup_info.get("fields", {})
        if fields:
            columns = ", ".join(fields.keys())
            values = ", ".join([f"'{v}'" for v in fields.values()])
            sql = f"INSERT INTO {table} ({columns}) VALUES ({values})"
            db.execute(sql)

    # ---- 2. 执行测试 ----
    yield

    # ---- 3. Teardown: 清理数据 ----
    sql_teardown = case.get("sql_teardown", "")
    teardown_info = case.get("teardown_where", {})

    if sql_teardown:
        db.execute(sql_teardown)

    if teardown_info:
        table = teardown_info.get("table", "sys_user")
        conditions = " AND ".join([f"{k}='{v}'" for k, v in teardown_info.items() if k != "table"])
        sql = f"DELETE FROM {table} WHERE {conditions}"
        db.execute(sql)
