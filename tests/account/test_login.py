"""登录模块用例：验证登录入口自身能力，业务模块不再依赖重复 UI 登录。"""

import pytest
import allure
from utils.data_loader import case_ids, filter_cases, load_yaml_cases


yaml_cases = load_yaml_cases("data/account/login_data.yaml", "login_failures")
login_fail_cases = filter_cases(yaml_cases, expect_type="fail")
login_success_cases = filter_cases(yaml_cases, expect_type="success")


@allure.feature("用户认证模块")
@allure.story("数据驱动-混合登录场景")
@pytest.mark.web
@pytest.mark.login
class TestLogin:
    @pytest.mark.parametrize("case", login_fail_cases, ids=case_ids(login_fail_cases))
    def test_login_failed(self, login_page, case):
        """异常登录：执行失败登录链路，并校验页面错误提示。"""
        with allure.step(f"执行异常登录场景：{case['id']}"):
            login_page.login_expect_fail(case["username"], case["password"])

        with allure.step("校验登录失败提示"):
            login_page.should_show_error(case["expected_error"])

    @pytest.mark.parametrize("case", login_success_cases, ids=case_ids(login_success_cases))
    def test_login_success(self, login_page, case):
        """正向登录：执行成功登录链路，并校验登录后的目标页面路径。"""
        with allure.step(f"执行正向登录场景：{case['id']}"):
            dashboard = login_page.login_expect_success(case["username"], case["password"])

        with allure.step("校验登录成功后的首页路径"):
            dashboard.should_url_contain(case["expected_url"])
