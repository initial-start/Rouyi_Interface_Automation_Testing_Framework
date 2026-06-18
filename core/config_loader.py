"""
配置加载模块 - 单例模式读取 YAML 配置
"""
import os
import yaml
from pathlib import Path


class Config:
    """全局配置单例，通过 Config.xxx 直接访问配置项"""
    _instance = None
    _config = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load()
        return cls._instance

    def _load(self):
        config_path = Path(__file__).parent.parent / "config" / "settings.yaml"
        with open(config_path, "r", encoding="utf-8") as f:
            self.__class__._config = yaml.safe_load(f)

    # --- 便捷属性 ---
    @property
    def base_url(self):
        return self._config["env"]["base_url"]

    @property
    def username(self):
        return self._config["env"]["username"]

    @property
    def password(self):
        return self._config["env"]["password"]

    @property
    def low_privilege_username(self):
        return self._config["env"].get("low_privilege_username", "ry")

    @property
    def low_privilege_password(self):
        return self._config["env"].get("low_privilege_password", "admin123")

    @property
    def timeout(self):
        return self._config["api"]["timeout"]

    @property
    def verify_ssl(self):
        return self._config["api"]["verify_ssl"]

    @property
    def log_level(self):
        return self._config["log"]["level"]

    @property
    def log_file(self):
        return self._config["log"]["file"]

    def get(self, *keys):
        """通用取值: Config().get('env', 'base_url')"""
        value = self._config
        for k in keys:
            value = value[k]
        return value


# 模块级单例，直接 import 使用
config = Config()

if __name__ == '__main__':
    print(config.get("env", "base_url"))