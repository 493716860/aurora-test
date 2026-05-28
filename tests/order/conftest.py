"""订单模块 fixture：集中管理订单用例的登录态、入口页和 Flow 对象。"""

import pytest
from flows.order_flow import OrderFlow
from utils.logger import logger
from utils.data_loader import first_case, load_yaml_cases


login_cases = load_yaml_cases("data/login/login_data.yaml", "login_failures")


@pytest.fixture(scope="function")
def order_list_page(login_page):
    """
    🎯 订单模块专属前置夹具：
    任何订单用例在跑之前，会自动调用上一层的 login_page，
    在后台顺畅完成登录，并直接把控制权交棒给 OrderListPage！
    """
    logger.info("⚙️  [订单模块前置] 正在自动执行登录流程，为订单测试准备环境...")
    login_case = first_case(login_cases, expect_type="success")

    # 1. 借用 login_page 一键登录，直接拿到主页对象
    dashboard = (login_page.load()
                 .switch_to_phone_tab()
                 .fill_credentials(login_case["username"], login_case["password"])
                 .click_submit_expect_success())

    # 2. 从主页跳转到订单中心，拿到列表页对象
    order_list = dashboard.go_to_order_center()

    logger.info("✅ [订单模块前置] 登录及模块切换成功，开始执行订单业务测试场景。")

    # 3. 将列表页对象传递给该类下的所有测试用例
    yield order_list


@pytest.fixture(scope="function")
def order_flow(order_list_page):
    """注入订单 Flow；测试用例只需要调用业务动作，不关心页面细节。"""
    return OrderFlow(order_list_page)
