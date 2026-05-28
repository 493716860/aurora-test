"""订单模块定位器：集中维护订单列表和订单详情页选择器。"""


class OrderLocators:
    """订单模块元素定位器集合。"""
    # 订单列表页元素
    CREATE_BTN = "button:has-text('新建订单')"

    # 订单详情页元素（请根据你们系统的真实真实 HTML 属性修改选择器）
    GOODS_SELECT = "input[name='goods_id'], select[name='goods_id']"
    SUBMIT_BTN = "button:has-text('提交订单'), div._submit_btn"
    ORDER_STATUS = ".order-status-text, span[class*='status']"
