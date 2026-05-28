"""组织架构模块 fixture：组装业务用例需要的 Flow 对象。"""

import pytest

from apis.org_api import OrganizationApi
from flows.organization_flow import OrganizationFlow
from pages.dashboard_page import DashboardPage


@pytest.fixture(scope="function")
def organization_flow(authenticated_page_context):
    """注入组织架构业务流，复用已登录 page 并保持每条用例 context 隔离。"""
    dashboard_page = DashboardPage(authenticated_page_context)
    return OrganizationFlow(dashboard_page)


@pytest.fixture(scope="function")
def organization_api():
    """组织架构 API demo fixture；真实接口接入后可用于准备和清理部门测试数据。"""
    return OrganizationApi.from_env()
