"""订单模块用例：只保留场景步骤和断言入口，具体业务编排交给 Flow 层。"""

import pytest
import allure
from utils.data_loader import load_yaml_cases, pytest_params


order_cases = load_yaml_cases("data/order/create_order.yaml", "create_order_cases")
order_params = pytest_params(order_cases, skip_reason="订单模块当前为 demo 场景，真实订单系统接入后再开启执行")


@allure.feature("订单管理模块")
@allure.story("数据驱动-订单多场景测试")
@pytest.mark.web
@pytest.mark.order
@pytest.mark.demo
class TestOrderFlows:

    # 🎯 关键点：直接传入 order_list_page 夹具，进来就是已经登录好、且在订单列表的干净状态！
    @pytest.mark.parametrize("case", order_params)
    def test_create_order_flow(self, order_flow, case):
        """订单 demo 场景：下单并验证结果"""
        with allure.step(f"执行订单 demo 场景：{case['id']}"):
            order_detail = order_flow.create_order(case)

        with allure.step("校验订单 demo 结果"):
            order_detail.should_match_order_result(case)
