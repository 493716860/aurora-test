"""组织架构-部门管理测试：覆盖新增部门的真实 UI 闭环。"""

import allure
import pytest

from utils.data_loader import case_ids, load_yaml_cases


dept_cases = load_yaml_cases("data/org/dept.yaml", "dept_success")


@allure.feature("组织架构")
@allure.story("部门管理")
@pytest.mark.web
@pytest.mark.organization
@pytest.mark.smoke
class TestDepartmentManagement:
    """部门管理正向场景集合。"""

    @allure.title("{case[id]}")
    @pytest.mark.parametrize("case", dept_cases, ids=case_ids(dept_cases))
    def test_add_department_success(self, organization_flow, case):
        """验证可从首页进入部门管理并成功新增一个部门。"""
        with allure.step("打开组织架构 > 部门管理，并通过添加部门弹窗提交新部门"):
            department_page, department_name = organization_flow.add_department(case)

        with allure.step("校验部门管理页面展示刚刚新增的部门"):
            department_page.should_show_department(department_name)
