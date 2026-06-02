"""账号域 fixture：组装账号相关 Flow 对象。"""

import pytest

from flows.account_flow import AccountFlow


@pytest.fixture(scope="function")
def account_flow(login_page):
    """注入账号域 Flow，账号模块用例继续真实走 UI 入口。"""
    return AccountFlow(login_page)