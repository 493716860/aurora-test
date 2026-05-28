"""订单详情页 Page Object：封装下单表单填写、提交和订单结果断言。"""

from pages.base_page import BasePage
from locators.order_locators import OrderLocators
from utils.logger import logger

class OrderDetailPage(BasePage):
    """订单详情页对象，负责承接订单列表页的新建订单流程。"""

    def __init__(self, page):
        """初始化订单详情页定位器。"""
        # 🎯 承接从列表页传过来的同一个浏览器 page 对象
        super().__init__(page)
        self.locators = OrderLocators

    def fill_order_info(self, goods_id: str):
        """场景动作：在订单详情页选择/输入商品ID"""
        logger.info(f"📦 [订单详情页] 正在填入商品ID: {goods_id}")
        # 这里可以使用我们在 locators 里定义的下拉框或输入框
        self.fill(self.locators.GOODS_SELECT, goods_id)
        return self # 🎯 返回自己，允许继续链式调用

    def submit_order(self):
        """场景动作：点击提交订单按钮"""
        logger.info("🖱️ [订单详情页] 正在点击提交订单按钮...")
        self.click(self.locators.SUBMIT_BTN)
        # 提交后依然停留在当前详情页查看结果，继续返回自己
        return self

    def get_order_status(self) -> str:
        """断言动作：获取当前订单的真实状态文本"""
        status_text = self.get_text(self.locators.ORDER_STATUS)
        logger.info(f"✨ [订单详情页] 抓取到当前订单状态为: {status_text}")
        return status_text

    def should_match_order_result(self, case):
        """根据 YAML case 的期望类型校验订单状态或错误提示。"""
        status_text = self.get_order_status()
        if case["expect_type"] == "success":
            assert status_text == case["expected_status"]
        else:
            assert case["expected_error"] in status_text
        return self
