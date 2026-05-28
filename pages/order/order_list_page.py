"""订单列表页 Page Object：封装订单列表入口动作。"""

from pages.base_page import BasePage
from locators.order_locators import OrderLocators


class OrderListPage(BasePage):
    """订单列表页对象，负责从列表进入创建/详情等订单页面。"""

    def __init__(self, page):
        """初始化订单列表页定位器。"""
        super().__init__(page)
        self.locators = OrderLocators

    def click_create_order(self):
        """点击新建订单按钮，并交棒给订单详情页。"""
        self.click(self.locators.CREATE_BTN)

        # 🎯 局部动态导入：在方法内部导入已经充实好的详情页
        from pages.order.order_detail_page import OrderDetailPage

        # 完美交棒
        return OrderDetailPage(self.page)
