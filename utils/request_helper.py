"""
统一请求分发 - 所有测试文件共用
解决 5 个测试文件各写一套 do_request 的问题
"""
from core.api_client import ApiClient


def send_request(client: ApiClient, method: str, path: str,
                 req_data: dict = None, use_json: bool = False,
                 raw_body: bool = False, allow_redirects: bool = True):
    """
    根据 method、content_type 发请求，所有测试用例统一入口

    参数:
        client:           ApiClient 实例
        method:           GET / POST / PUT / DELETE
        path:             请求路径
        req_data:         请求数据
        use_json:         True → json= 提交 (Content-Type: application/json)
        raw_body:         True → data= 原始字符串 + 手动设 Content-Type
        allow_redirects:  False → 禁止跟随 302 重定向
    """
    if req_data is None:
        req_data = {}

    kwargs = {"allow_redirects": allow_redirects}

    # 原始 JSON 字符串（测试非法 JSON）
    if raw_body:
        kwargs["data"] = req_data
        kwargs["headers"] = {"Content-Type": "application/json"}
        return client.post(path, **kwargs)

    # GET
    if method == "GET":
        kwargs["params"] = req_data
        return client.get(path, **kwargs)

    # POST / PUT / DELETE
    if use_json:
        kwargs["json"] = req_data
    else:
        kwargs["data"] = req_data

    if method == "PUT":
        return client.put(path, **kwargs)
    elif method == "DELETE":
        return client.delete(path, **kwargs)
    else:
        return client.post(path, **kwargs)
