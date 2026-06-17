#!/usr/bin/env python3
"""
若依管理系统 - 接口自动化测试运行入口
用法:
    python run.py                    # 执行全部用例
    python run.py --smoke            # 仅冒烟测试
    python run.py --module login     # 执行登录模块
    python run.py --html             # 额外生成 HTML 报告
    allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report  -------Allure生成测试报告并自动打开    ctrl+c终止

"""
import sys
import os
import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent


def run_tests(args):
    """执行 pytest"""
    cmd = ["pytest"]

    # 测试范围
    if args.module:
        cmd.append(f"testcases/test_{args.module}.py")
    if args.smoke:
        cmd.extend(["-m", "smoke"])

    # 报告参数
    cmd.extend(["--alluredir", str(ROOT / "reports" / "allure-results")])
    cmd.append("--clean-alluredir")

    if args.html:
        cmd.extend(["--html", str(ROOT / "reports" / "report.html"), "--self-contained-html"])

    # 其他 pytest 参数透传
    if args.pytest_args:
        cmd.extend(args.pytest_args)

    print(f"\n{'=' * 60}")
    print(f"[RUN] {' '.join(cmd)}")
    print(f"{'=' * 60}\n")

    exit_code = subprocess.run(cmd, cwd=str(ROOT)).returncode

    # 生成 Allure 报告提示
    allure_dir = ROOT / "reports" / "allure-results"
    if allure_dir.exists() and any(allure_dir.iterdir()):
        print(f"\n{'=' * 60}")
        print(f"[Allure] report data: {allure_dir}")
        print(f"   view: allure serve {allure_dir}")
        print(f"   html: allure generate {allure_dir} -o reports/allure-report --clean")
        print(f"{'=' * 60}\n")

    return exit_code


def main():
    parser = argparse.ArgumentParser(description="若依管理系统 - 接口自动化测试")
    parser.add_argument("--smoke", action="store_true", help="仅执行冒烟测试")
    parser.add_argument("--module", type=str, default=None, help="指定模块名，如 login")
    parser.add_argument("--html", action="store_true", help="额外生成 pytest-html 报告")
    parser.add_argument("pytest_args", nargs="*", help="透传给 pytest 的参数")

    args = parser.parse_args()
    sys.exit(run_tests(args))


if __name__ == "__main__":
    main()
