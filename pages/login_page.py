"""登录页 Page Object：封装登录页内的业务动作和登录结果交棒。"""

from playwright.sync_api import Page
from pages.base_page import BasePage
from locators.login_locators import LoginLocators
from config.config import EnvironmentConfig


class LoginPage(BasePage):
    """登录页对象，负责打开登录页、切换登录方式、填写凭据并提交。"""

    def __init__(self, page: Page):
        """初始化登录页定位器。"""
        super().__init__(page)
        self.locators = LoginLocators

    def load(self):
        """打开当前环境的登录页，停留在 LoginPage 并返回自己。"""
        base_url = EnvironmentConfig.get("BASE_URL")
        self.navigate(f"{base_url}/biz/signin")
        return self

    def switch_to_phone_tab(self):
        """切换到手机号密码登录 tab，继续返回 LoginPage。"""
        self.click(self.locators.PHONE_TAB_BUTTON)
        self.page.wait_for_timeout(300)
        return self

    def fill_credentials(self, username, password):
        """填写用户名和密码，数据由 YAML case 或 fixture 注入。"""
        self.fill(self.locators.USERNAME_INPUT, username)
        self.fill(self.locators.PASSWORD_INPUT, password)
        return self

    def login_expect_fail(self, case):
        """执行预期失败的登录流程，最终仍停留在 LoginPage。"""
        return (self.load()
                .switch_to_phone_tab()
                .fill_credentials(case["username"], case["password"])
                .click_submit_expect_fail())

    def login_expect_success(self, case):
        """执行预期成功的登录流程，并交棒给 DashboardPage。"""
        return (self.load()
                .switch_to_phone_tab()
                .fill_credentials(case["username"], case["password"])
                .click_submit_expect_success())

    def click_submit_expect_fail(self):
        """点击登录按钮；失败登录不会跳转，因此返回 LoginPage。"""
        self.click(self.locators.LOGIN_BUTTON)
        return self

    def click_submit_expect_success(self):
        """点击登录按钮；成功登录后返回 DashboardPage。"""
        self.click(self.locators.LOGIN_BUTTON)
        # 登录成功，交棒给主页对象
        from pages.dashboard_page import DashboardPage
        return DashboardPage(self.page)

    def should_show_error(self, expected_error):
        """断言登录页展示指定错误文案，断言后仍返回 LoginPage。"""
        actual_error = self.get_text(self.locators.ERROR_MESSAGE)
        assert expected_error in actual_error
        return self
