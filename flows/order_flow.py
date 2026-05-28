"""订单业务流程：将跨页面动作从 Tests 层下沉，降低用例维护成本。"""

from pages.order.order_list_page import OrderListPage


class OrderFlow:
    """订单模块 Flow，负责把多个 Page 行为编排成完整业务链路。"""

    def __init__(self, order_list_page: OrderListPage):
        """接收订单列表页对象，作为订单业务流的起点。"""
        self.order_list_page = order_list_page

    def create_order(self, case):
        """按照 YAML case 执行下单流程，并返回订单详情页对象。"""
        return (self.order_list_page
                .click_create_order()
                .fill_order_info(goods_id=case["goods_id"])
                .submit_order())
