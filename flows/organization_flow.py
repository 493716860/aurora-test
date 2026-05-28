"""组织架构业务流：编排从控制台入口到部门管理的跨页面操作。"""

from datetime import datetime

from pages.dashboard_page import DashboardPage
from utils.logger import logger


class OrganizationFlow:
    """组织架构模块业务流程封装。"""

    def __init__(self, dashboard_page: DashboardPage):
        """保存控制台 PageObject，作为所有组织架构流程的入口。"""
        self.dashboard_page = dashboard_page

    def add_department(self, case: dict):
        """按 YAML case 新增部门，并返回部门页对象和本次运行生成的部门名称。"""
        department_name = self._build_unique_department_name(case["department_name_prefix"])
        logger.info(f"[OrganizationFlow] 本次将新增部门: {department_name}")

        department_page = (
            self.dashboard_page
            .load_home()
            .go_to_department_management()
            .add_department(department_name)
        )
        return department_page, department_name

    @staticmethod
    def _build_unique_department_name(prefix: str) -> str:
        """生成唯一部门名，避免重复执行时撞上系统里的历史测试数据。"""
        timestamp = datetime.now().strftime("%m%d%H%M%S")
        return f"{prefix}{timestamp}"
