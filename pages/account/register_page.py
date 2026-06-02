"""企业注册 Page Object：封装注册页内的业务动作和页面断言。"""

from playwright.sync_api import Page, expect
from locators.account_locators import RegisterLocators
from pages.base_page import BasePage


class RegisterPage(BasePage):
    """企业注册页对象，负责填写企业注册表单并提交。"""

    def __init__(self, page: Page):
        super().__init__(page)
        self.locators = RegisterLocators

    def should_have_title(self, expected_title: str):
        """断言当前页面 title 符合预期，自动等待页面跳转完成。"""
        expect(self.page).to_have_title(expected_title, timeout=8000)
        return self

    def should_loaded(self):
        """确认已经进入企业注册页。"""
        self.should_be_visible(self.locators.REGISTER_TITLE)
        self.should_be_visible(self.locators.COMPANY_NAME_INPUT)
        self.should_be_visible(self.locators.SIGNUP_SUBMIT_BTN)
        return self

    def fill_company_name(self, search_keyword: str, company_name: str):
        """输入企业关键词并从天眼查候选结果中选择正确公司。"""
        company_input = self.page.locator(self.locators.COMPANY_NAME_INPUT).first
        company_input.fill(search_keyword)

        company_option = self.page.locator(self.locators.company_option(company_name)).first
        company_option.wait_for(state="visible", timeout=8000)
        company_option.click()

        expect(company_input).not_to_have_value("", timeout=3000)
        return self

    def fill_team_short_name(self, team_short_name: str):
        """填写团队简称。"""
        self.fill(self.locators.TEAM_ALIAS_INPUT, team_short_name)
        return self

    def select_team_scale(self, team_size: str):
        """选择团队规模。"""
        self.fill(self.locators.TEAM_SIZE_INPUT, team_size)
        return self

    def fill_contact_name(self, contact_name: str):
        """填写联系人姓名。"""
        self.fill(self.locators.CONTACT_NAME_INPUT, contact_name)
        return self

    def fill_contact_position(self, contact_position: str):
        """填写联系人职位。"""
        self.fill(self.locators.CONTACT_POSITION_INPUT, contact_position)
        return self

    def fill_phone(self, phone: str):
        """填写手机号码。"""
        self.fill(self.locators.PHONE_INPUT, phone)
        return self

    def fill_verify_code(self, verify_code: str):
        """填写验证码。"""
        self.fill(self.locators.VERIFY_CODE_INPUT, verify_code)
        return self

    def agree_terms(self):
        """确保我已阅读并同意处于选中状态。"""
        checkbox = self.page.locator(self.locators.AGREE_POLICY_CHECKBOX).first
        if checkbox.get_attribute("checked") != "checked":
            checkbox.click()
        return self

    def submit_register(self):
        """点击注册企业按钮。"""
        self.should_be_visible(self.locators.SIGNUP_SUBMIT_BTN)
        self.click(self.locators.SIGNUP_SUBMIT_BTN)
        return self

    def should_keep_register_form(self, case: dict):
        """断言提交后仍停留在注册页，并保留本次填写的核心表单值。"""
        self.should_have_title(case["expected_title"])
        expect(self.page.locator(self.locators.COMPANY_NAME_INPUT).first).to_have_value(
            case["company_name"],
            timeout=3000,
        )
        expect(self.page.locator(self.locators.TEAM_ALIAS_INPUT).first).to_have_value(
            case["team_short_name"],
            timeout=3000,
        )
        expect(self.page.locator(self.locators.PHONE_INPUT).first).to_have_value(
            case["phone"],
            timeout=3000,
        )
        return self

    def fill_register_form(self, case: dict):
        """按 YAML case 填写企业注册表单。"""
        return (
            self.fill_company_name(case["company_search_keyword"], case["company_name"])
            .fill_team_short_name(case["team_short_name"])
            .select_team_scale(case["team_size"])
            .fill_contact_name(case["contact_name"])
            .fill_contact_position(case["contact_position"])
            .fill_phone(case["phone"])
            .fill_verify_code(case["verify_code"])
            .agree_terms()
        )
