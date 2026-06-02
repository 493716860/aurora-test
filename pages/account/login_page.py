"""登录页 Page Object：封装登录页内的业务动作和登录结果交棒。"""

from playwright.sync_api import Page
from pages.base_page import BasePage
from locators.account_locators import LoginLocators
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
        self.wait_visible(self.locators.USERNAME_INPUT)
        return self

    def fill_credentials(self, username, password):
        """填写用户名和密码，数据由 YAML case 或 fixture 注入。"""
        self.fill(self.locators.USERNAME_INPUT, username)
        self.fill(self.locators.PASSWORD_INPUT, password)
        return self

    def should_show_error(self, expected_error):
        """断言登录页展示指定错误文案，断言后仍返回 LoginPage。"""
        return self.should_contain_text(self.locators.ERROR_MESSAGE, expected_error)

    def _execute_login_action(self, username: str, password: str):
        """内部私有核心动作：不区分成功失败，只负责填值和点击。"""
        self.load()
        self.switch_to_phone_tab()
        self.fill_credentials(username, password)
        self.click(self.locators.LOGIN_BUTTON)  # 统一的点击入口
        return self

    def login_expect_fail(self, username: str, password: str):
        """对外提供：预期失败的登录链。"""
        self._execute_login_action(username, password)
        # 失败了，依然留在登录页，返回自己
        return self

    def login_expect_success(self, username: str, password: str):
        """对外提供：预期成功的登录链。"""
        self._execute_login_action(username, password)
        # 成功了，发生状态跳变，局部动态导入并交棒
        from pages.dashboard_page import DashboardPage
        return DashboardPage(self.page)

    def go_to_register(self):
        """从登录页点击去注册，跳转到企业注册页。"""
        self.click(self.locators.REGISTER_LINK)

        from pages.account.register_page import RegisterPage
        return RegisterPage(self.page).should_loaded()
