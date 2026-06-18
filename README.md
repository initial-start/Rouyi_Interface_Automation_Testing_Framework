# RouyiInterface_Automation_Testing_Framework
## 项目介绍
本项目是基于 Python 自研轻量化接口自动化测试框架，对接 **RuoYi-Vue 若依后台管理系统**，完成**登录模块、用户管理模块**全套接口自动化回归测试，覆盖接口正向、反向、边界、权限、异常请求 95% 以上测试场景；
实现用例数据与代码分离、测试数据自动前置造数+后置清理、接口响应校验+数据库落库双重断言、完整日志记录、可视化测试报告生成，可本地一键执行，适配 Jenkins 持续集成定时回归。

## 技术栈
- 运行引擎：Pytest（用例管理、参数化、Fixture 前置后置、用例筛选执行）
- HTTP 请求：Requests.Session 二次封装 ApiClient，适配若依 Session-Cookie 会话鉴权
- 用例管理：YAML 存储接口路径、请求方式、入参、前置SQL、清理SQL、预期结果
- 数据库操作：PyMySQL 封装工具类，实现测试数据初始化、脏数据清理、数据库结果断言
- 测试报告：Allure 生成可视化详细测试报告
- 日志处理：自定义日志类，记录完整请求/响应报文，方便问题排查
- 配置管理：统一配置文件管理环境域名、数据库连接、超时、账号等全局变量

## 项目目录说明
Rouyi_Management_System/
├─ conftest.py、pytest.ini、run.py、requirements.txt # 全局夹具、pytest 配置、运行入口、依赖清单
├─ config/ # 全局配置文件 settings.yaml
├─ core/ # 核心封装：请求客户端、配置加载、日志封装
├─ utils/ # 工具类：请求分发、认证处理、数据库、yaml 读取、断言工具
├─ data/ # YAML 测试用例：登录、用户增删改查、预置数据
├─ testcases/ # 业务测试脚本 + 用例级前后置夹具
├─ reports/ # Allure 测试报告原始数据
└─ logs/ # 运行日志文件
### 接口执行调用链
test_xxx.py → request_helper.send_request() → auth_helper.setup_auth() → api_client.ApiClient → requests.Session
### 数据驱动执行数据流
data/*.yaml → data_reader.load_yaml() → pytest参数化分发场景 → clean_data夹具前置造数 → 执行接口测试 → clean_data后置清理脏数据

## 框架核心亮点
1. **数据环境自闭环**：通过Fixture自动执行前置造测试数据、用例执行完成自动清理脏数据，避免主键/唯一索引冲突，用例可重复稳定执行
2. **双重断言机制**：不仅校验接口返回状态码与业务码，额外查询MySQL校验数据真实新增/修改/删除，规避接口假成功问题
3. **鉴权适配**：原生适配若依Cookie会话模式，全局一次登录，全部用例共享会话，无需重复登录
4. **用例低维护**：接口参数、预期结果、前后置SQL全部配置在YAML，修改用例无需改动Python代码
5. **问题可追溯**：完整请求响应日志留存，Allure报告展示步骤、失败原因、详细报文
6. **工程化可落地**：支持本地一键运行，可接入Jenkins实现定时自动回归、报告邮件推送
7. **用例分类标签管理**
在YAML用例内配置 `auth` 标记（`login` / `user` / `smoke`），结合 pytest.ini 自定义用例分组，支持按需筛选执行：
- 只跑登录模块：`pytest -m login`
- 只跑用户管理模块：`pytest -m user`
- 只执行核心冒烟用例：`pytest -m smoke`
- 全量回归所有用例：直接运行 `run.py`
极大提升迭代效率，满足版本冒烟、模块单独调试、全量回归三种运行场景。
