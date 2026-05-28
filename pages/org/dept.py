"""部门管理 Page Object：封装部门列表页和部门添加弹窗的用户行为。"""

from playwright.sync_api import Page

from locators.org_locators import OrgLocators
from pages.base_page import BasePage
from utils.logger import logger


class DepartmentPage(BasePage):
    """组织架构下的部门管理页面对象。"""

    def __init__(self, page: Page):
        """初始化部门管理页定位器。"""
        super().__init__(page)
        self.locators = OrgLocators

    def should_loaded(self):
        """确认已经进入部门管理页，避免后续动作跑在旧页面或空白页上。"""
        logger.info("[Department] 正在校验部门管理页面已加载...")
        self.should_be_visible(self.locators.DEPARTMENT_PAGE_TITLE)
        self.should_be_visible(self.locators.ADD_DEPARTMENT_BUTTON)
        return self

    def open_add_department_modal(self):
        """点击添加部门并等待弹窗出现。"""
        logger.info("[Department] 正在打开部门添加弹窗...")
        self.click(self.locators.ADD_DEPARTMENT_BUTTON)
        self.should_be_visible(self.locators.ADD_DEPARTMENT_MODAL_TITLE)
        return self

    def fill_department_name(self, department_name: str):
        """在部门添加弹窗中填写部门名称。"""
        logger.info(f"[Department] 正在填写部门名称: {department_name}")
        self.fill(self.locators.DEPARTMENT_NAME_INPUT, department_name)
        return self

    def confirm_add_department(self):
        """提交部门添加表单，并等待弹窗关闭。"""
        logger.info("[Department] 正在提交部门添加表单...")
        self.click(self.locators.CONFIRM_ADD_DEPARTMENT_BUTTON)
        self.wait_hidden(self.locators.ADD_DEPARTMENT_MODAL)
        return self

    def add_department(self, department_name: str):
        """完成添加部门的单页操作链。"""
        return (
            self.open_add_department_modal()
            .fill_department_name(department_name)
            .confirm_add_department()
        )

    def should_show_department(self, department_name: str):
        """断言部门树中展示刚刚新增的部门名称。"""
        logger.info(f"[Department] 正在校验部门已展示: {department_name}")
        self.should_be_visible(self.locators.department_name(department_name), timeout=10000)
        return self
