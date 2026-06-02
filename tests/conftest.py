"""pytest 全局基座：集中管理浏览器生命周期、环境参数、失败诊断和登录态复用。

设计目标：
1. 浏览器进程 session 级复用，减少启动成本。
2. 浏览器上下文和页面 function 级隔离，避免用例之间互相污染。
3. 登录用例继续真实走 UI；业务用例可通过 storage state 复用登录态。
4. 失败时自动收集截图和 trace，降低后期大规模用例排障成本。
"""

import os

import allure
import pytest
from playwright.sync_api import sync_playwright

from config.config import EnvironmentConfig
from pages.account.login_page import LoginPage
from utils.data_loader import first_case, load_yaml_cases
from utils.logger import logger


def pytest_addoption(parser):
    """注册命令行参数，统一控制环境、浏览器模式和登录态刷新策略。"""
    parser.addoption("--env", action="store", default="qa", help="选择运行环境: qa 或 staging")
    parser.addoption("--headless", action="store_true", help="以无头模式运行浏览器")
    parser.addoption("--refresh-auth", action="store_true", help="强制刷新已登录 storage state")


def pytest_configure(config):
    """在 pytest 启动早期写入运行环境，并注册常用 markers。"""
    os.environ["TEST_ENV"] = config.getoption("--env")
    config.addinivalue_line("markers", "web: Web UI 自动化用例")
    config.addinivalue_line("markers", "mobile: App UI 自动化用例预留标记，当前不执行")
    config.addinivalue_line("markers", "smoke: 冒烟测试")
    config.addinivalue_line("markers", "regression: 回归测试")
    config.addinivalue_line("markers", "login: 登录模块用例")
    config.addinivalue_line("markers", "register: 企业注册模块用例")
    config.addinivalue_line("markers", "order: 订单模块用例")
    config.addinivalue_line("markers", "organization: 组织架构模块用例")
    config.addinivalue_line("markers", "demo: 尚未接入真实系统的演示用例")
    logger.info(f"🚀 当前自动化测试运行环境设置为: {os.environ['TEST_ENV'].upper()}")


@pytest.fixture(scope="session")
def playwright_instance():
    """启动 Playwright 运行时，并在整个测试会话结束后统一释放。"""
    with sync_playwright() as playwright:
        yield playwright


@pytest.fixture(scope="session")
def browser(playwright_instance, request):
    """创建 session 级浏览器进程，兼顾执行效率和用例级上下文隔离。"""
    headless = request.config.getoption("--headless") or bool(EnvironmentConfig.get("HEADLESS"))
    logger.info(f"🎬 [Session 级] 启动 Chromium 浏览器，headless={headless}")
    browser_instance = playwright_instance.chromium.launch(headless=headless)
    yield browser_instance
    browser_instance.close()
    logger.info("🏁 [Session 级] Chromium 浏览器已关闭。")


@pytest.fixture(scope="function")
def page_context(browser, request):
    """为每条用例创建独立 context/page，彻底切断 cookie、localStorage 和页面状态污染。"""
    context = browser.new_context()
    page = context.new_page()
    _start_trace_if_needed(context)

    yield page

    _attach_final_screenshot(page, f"用例结束最终状态截图: {request.node.name}")
    _stop_trace_if_needed(context, request.node.name)
    context.close()


@pytest.fixture(scope="function")
def login_page(page_context):
    """注入 LoginPage；登录模块用例使用真实 UI 登录链路。"""
    return LoginPage(page_context)


@pytest.fixture(scope="function")
def authenticated_page_context(browser, request):
    """创建带登录态的 page，供非登录业务模块复用，避免每条业务用例重复 UI 登录。"""
    storage_state_path = EnvironmentConfig.storage_state_path()
    if request.config.getoption("--refresh-auth") or not os.path.exists(storage_state_path):
        _build_storage_state(browser, storage_state_path)

    context = browser.new_context(storage_state=storage_state_path)
    page = context.new_page()
    _start_trace_if_needed(context)

    yield page

    _attach_final_screenshot(page, f"业务用例结束最终状态截图: {request.node.name}")
    _stop_trace_if_needed(context, request.node.name)
    context.close()


def pytest_runtest_makereport(item, call):
    """用例失败时追加截图到 Allure，保证失败现场可追踪。"""
    if call.when != "call" or call.excinfo is None:
        return

    page = _resolve_page_from_item(item)
    if page is None:
        return

    try:
        allure.attach(
            page.screenshot(full_page=False),
            name=f"❌ 失败现场自动截图: {item.name}",
            attachment_type=allure.attachment_type.PNG,
        )
        logger.error(f"📸 检测到用例 [{item.name}] 失败，已自动捕获现场截图。")
    except Exception as error:
        logger.error(f"❌ 自动捕获失败截图时发生异常: {error}")


def pytest_collection_modifyitems(items):
    """修正部分报告工具中参数化中文展示为 unicode 转义的问题。"""
    for item in items:
        item.name = item.name.encode("utf-8").decode("unicode_escape")
        item._nodeid = item._nodeid.encode("utf-8").decode("unicode_escape")


def _build_storage_state(browser, storage_state_path):
    """通过真实 UI 登录生成 storage state，供业务模块复用。"""
    logger.info("🔐 storage state 不存在或被要求刷新，开始通过 UI 登录生成登录态...")
    os.makedirs(os.path.dirname(storage_state_path), exist_ok=True)
    login_cases = load_yaml_cases("data/login/login_data.yaml", "login_failures")
    login_case = first_case(login_cases, expect_type="success")

    context = browser.new_context()
    page = context.new_page()
    LoginPage(page).login_expect_success(
        login_case["username"],
        login_case["password"],
    ).should_url_contain(login_case["expected_url"])
    context.storage_state(path=storage_state_path)
    context.close()
    logger.info(f"✅ 登录态已写入: {storage_state_path}")


def _start_trace_if_needed(context):
    """根据环境配置开启 Playwright trace，便于回放失败前后的页面行为。"""
    if EnvironmentConfig.get("TRACE_ON"):
        context.tracing.start(screenshots=True, snapshots=True, sources=True)


def _stop_trace_if_needed(context, test_name):
    """停止 trace 并将 zip 附加到 Allure 报告。"""
    if not EnvironmentConfig.get("TRACE_ON"):
        return

    trace_dir = EnvironmentConfig.trace_dir()
    os.makedirs(trace_dir, exist_ok=True)
    safe_name = test_name.replace("/", "_").replace(":", "_").replace("[", "_").replace("]", "_")
    trace_path = os.path.join(trace_dir, f"{safe_name}.zip")
    context.tracing.stop(path=trace_path)
    allure.attach.file(trace_path, name="Playwright Trace", attachment_type=allure.attachment_type.ZIP)


def _attach_final_screenshot(page, name):
    """用例 teardown 阶段补一张最终状态截图，辅助定位异步跳转和弹窗残留。"""
    try:
        page.wait_for_load_state("networkidle", timeout=3000)
    except Exception:
        page.wait_for_timeout(500)

    allure.attach(page.screenshot(full_page=True), name=name, attachment_type=allure.attachment_type.PNG)


def _resolve_page_from_item(item):
    """从 pytest fixture 参数里解析当前用例正在使用的 Playwright Page。"""
    if "login_page" in item.funcargs:
        return item.funcargs["login_page"].page
    if "page_context" in item.funcargs:
        return item.funcargs["page_context"]
    if "authenticated_page_context" in item.funcargs:
        return item.funcargs["authenticated_page_context"]
    return None
