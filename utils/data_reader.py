"""
测试数据读取工具 - 读取 YAML 文件，支持 pytest 参数化
"""
import yaml
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


def load_yaml(filename: str) -> dict:
    """读取 data 目录下的 YAML 文件，返回字典"""
    filepath = DATA_DIR / filename
    print(filepath)
    with open(filepath, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_parametrize_data(filename: str, key: str = None) -> list:
    """
    读取 YAML 并转为 pytest parametrize 格式
    - 如果 YAML 根是列表，直接返回
    - 如果 YAML 根是字典且指定了 key，返回 key 对应的列表
    - 否则将字典转为 [(key, value), ...] 的列表

    返回格式: [(case_id, case_data), ...] 便于 parametrize
    """
    data = load_yaml(filename)
    if isinstance(data, list):
        return data
    if key and key in data:
        return data[key]
    # 字典格式: 每项作为一条用例
    return [(k, v) for k, v in data.items()]