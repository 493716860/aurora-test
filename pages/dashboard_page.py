"""首页/控制台 Page Object：封装登录后首页校验和模块入口跳转。"""

from playwright.sync_api import Page
from pages.base_page import BasePage
from locators.dashboard_locators import DashboardLocators
from locators.org_locators import OrgLocators
from config.config import EnvironmentConfig
from utils.logger import logger


class DashboardPage(BasePage):
    """登录成功后的控制台页面对象，负责承接登录后的业务入口。"""

    def __init__(self, page: Page):
        """初始化控制台页定位器。"""
        # 承接从 LoginPage 传过来的同一个浏览器 page 对象
        super().__init__(page)
        self.locators = DashboardLocators

    def is_url_correct(self, expected_path: str) -> bool:
        """验证登录成功后，URL 是否跳转到了期望的控制台路径"""
        try:
            logger.info(f"[Dashboard] 正在验证当前页面是否包含路径: {expected_path}")
            self.wait_url_contains(expected_path)
            logger.info(f"✨ [Dashboard] 路径验证通过！当前真实 URL 为: {self.page.url}")
            return True
        except Exception:
            logger.error(f"❌ [Dashboard] 页面未成功跳转至预期路径: {expected_path}, 当前 URL: {self.page.url}")
            return False

    def should_url_contain(self, expected_path: str):
        assert self.is_url_correct(expected_path)
        return self

    def load_home(self):
        """主动进入登录后的控制台首页，保证业务用例从稳定入口开始。"""
        base_url = EnvironmentConfig.get("DASHBOARD_BASE_URL", EnvironmentConfig.get("BASE_URL"))
        logger.info(f"[Dashboard] 正在打开控制台首页: {base_url}/dashboard/home")
        self.navigate(f"{base_url}/dashboard/home")
        return self.should_url_contain("/dashboard/home")

    def go_to_order_center(self):
        """从首页进入订单中心，交棒给订单列表页。"""
        logger.info("[Dashboard] 正在进入订单中心...")
        self.click(self.locators.ORDER_CENTER_ENTRY)
        from pages.order.order_list_page import OrderListPage
        return OrderListPage(self.page)

    def go_to_department_management(self):
        """从控制台左侧菜单进入组织架构下的部门管理页。"""
        logger.info("[Dashboard] 正在进入组织架构 > 部门管理...")
        self.click(OrgLocators.ORGANIZATION_MENU)

        # 如果当前菜单原本已经展开，点击一级菜单可能触发收起；这里做一次轻量兜底展开。
        try:
            self.wait_visible(OrgLocators.DEPARTMENT_MANAGEMENT_MENU, timeout=1000)
        except Exception:
            self.click(OrgLocators.ORGANIZATION_MENU)
            self.wait_visible(OrgLocators.DEPARTMENT_MANAGEMENT_MENU)

        self.click(OrgLocators.DEPARTMENT_MANAGEMENT_MENU)

        from pages.org.dept import DepartmentPage
        return DepartmentPage(self.page).should_loaded()
