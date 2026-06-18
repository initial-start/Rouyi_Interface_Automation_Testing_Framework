"""
数据库工具 - 测试数据造数 / 清理
用法:
    from utils.db_helper import DBHelper
    db = DBHelper()
    db.execute("INSERT INTO sys_user VALUES (...)")
    db.execute("DELETE FROM sys_user WHERE username='test_xxx'")
"""
import pymysql
from core.config_loader import config


class DBHelper:
    """MySQL 数据库操作助手"""

    def __init__(self):
        db_cfg = config.get("database")
        self.conn = pymysql.connect(
            host=db_cfg["host"],
            port=db_cfg["port"],
            user=db_cfg["user"],
            password=db_cfg["password"],
            database=db_cfg["database"],
            charset=db_cfg.get("charset", "utf8mb4"),
            autocommit=True,
        )

    def execute(self, sql: str):
        """执行单条 INSERT/UPDATE/DELETE"""
        with self.conn.cursor() as cursor:
            cursor.execute(sql)

    def query(self, sql: str) -> list:
        """执行查询，返回字典列表"""
        with self.conn.cursor(pymysql.cursors.DictCursor) as cursor:
            cursor.execute(sql)
            return cursor.fetchall()

    def query_one(self, sql: str) -> dict:
        """执行查询，返回单条记录"""
        rows = self.query(sql)
        return rows[0] if rows else {}

    def insert_user(self, username: str, password: str, mobile: str, user_id: int = None):
        """插入测试用户"""
        if user_id:
            sql = (
                f"INSERT INTO sys_user (user_id, user_name, login_name, password, phonenumber, status, del_flag) "
                f"VALUES ({user_id}, '{username}', '{username}', '{password}', '{mobile}', '0', '0')"
            )
        else:
            sql = (
                f"INSERT INTO sys_user (user_name, login_name, password, phonenumber, status, del_flag) "
                f"VALUES ('{username}', '{username}', '{password}', '{mobile}', '0', '0')"
            )
        self.execute(sql)

    def delete_user(self, username: str = None, user_id: int = None, mobile: str = None):
        """根据条件删除测试用户"""
        conditions = []
        if username:
            conditions.append(f"user_name = '{username}'")
        if user_id:
            conditions.append(f"user_id = {user_id}")
        if mobile:
            conditions.append(f"phonenumber = '{mobile}'")
        if conditions:
            sql = f"DELETE FROM sys_user WHERE {' AND '.join(conditions)}"
            self.execute(sql)

    def delete_users_by_prefix(self, prefix: str):
        """批量删除指定前缀的测试用户"""
        sql = f"DELETE FROM sys_user WHERE user_name LIKE '{prefix}%'"
        self.execute(sql)

    def user_exists(self, username: str) -> bool:
        """检查用户是否存在"""
        row = self.query_one(
            f"SELECT user_id FROM sys_user WHERE user_name = '{username}' AND del_flag = '0'"
        )
        return bool(row)

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
