"""账号域业务流：编排登录、注册等跨页面账号流程。"""


class AccountFlow:
    """账号域 Flow，负责账号相关跨页面流程编排。"""

    def __init__(self, login_page):
        self.login_page = login_page

    def open_register_page(self):
        """从登录页进入企业注册页。"""
        return self.login_page.load().go_to_register()

    def submit_company_register(self, case: dict):
        """从登录页进入注册页，填写企业注册表单并提交。"""
        register_page = self.open_register_page()
        register_page.should_have_title(case["expected_title"])
        register_page.fill_register_form(case).submit_register()
        return register_page