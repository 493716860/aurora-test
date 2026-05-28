"""控制台首页定位器：集中维护登录后页面的模块入口。"""


class DashboardLocators:
    """控制台页元素定位器集合。"""
    # 订单中心入口：优先使用业务语义 href，真实系统接入后可替换为 data-testid。
    ORDER_CENTER_ENTRY = "a[href*='order']"
