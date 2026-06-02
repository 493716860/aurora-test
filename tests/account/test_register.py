"""注册模块用例：验证从登录页进入企业注册页并填写注册信息。"""

import allure
import pytest

from utils.data_loader import case_ids, load_yaml_cases


register_cases = load_yaml_cases("data/account/register_data.yaml", "register_success")


@allure.feature("企业注册模块")
@allure.story("企业注册表单")
@pytest.mark.web
@pytest.mark.register
class TestRegister:
    """企业注册正向场景集合。"""

    @allure.title("{case[id]}")
    @pytest.mark.parametrize("case", register_cases, ids=case_ids(register_cases))
    def test_register_company_success(self, account_flow, case):
        """验证可从登录页进入注册页，并填写完整注册信息后提交。"""
        with allure.step("从登录页进入企业注册页，填写注册信息并提交"):
            register_page = account_flow.submit_company_register(case)

        with allure.step("校验提交后仍停留在注册页且核心表单值保留"):
            register_page.should_keep_register_form(case)