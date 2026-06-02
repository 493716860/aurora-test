# AuroraTest

AuroraTest 是一个面向长期维护的 Pytest 自动化测试框架。框架按 Web/API/App 双端扩展方向预留能力，但当前只执行 Web UI 自动化。当前登录模块和组织架构部门管理模块是真实 UI 闭环用例，订单模块仍是 demo；框架已经具备用例级隔离、登录态复用、Flow 层编排、YAML 数据驱动、Allure 诊断和 marker 分组执行能力。

## 目录分层

- `locators/`：元素定位器，只放选择器。
- `pages/`：Web 页面行为和页面断言，Playwright 专用。
- `mobile/`：App UI 自动化预留目录，当前不执行。
- `flows/`：跨页面业务流程编排。
- `apis/`：接口数据准备、接口清理和 API 辅助断言。
- `data/`：YAML 场景数据。
- `tests/`：最薄用例层，只描述场景和断言入口。
- `utils/`：数据加载、日志等公共能力。
- `config/env/`：不同环境的运行配置。

## 运行命令

推荐使用 Python 3.11：

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m playwright install chromium
```

全量执行当前仓库内所有可收集用例：

```bash
.venv/bin/python -m pytest -q
```

全量执行当前 Web 用例，排除未来预留的 App 用例：

```bash
.venv/bin/python -m pytest -q -m "web and not mobile"
```

CI 推荐使用无头模式执行 Web 全量：

```bash
.venv/bin/python -m pytest -q -m "web and not mobile" --headless
```

指定环境执行：

```bash
.venv/bin/python -m pytest --env qa
```

无头模式：

```bash
.venv/bin/python -m pytest --headless
```

刷新业务用例登录态：

```bash
.venv/bin/python -m pytest --refresh-auth
```

按 marker 执行指定模块或分组：

```bash
.venv/bin/python -m pytest -m login
.venv/bin/python -m pytest -m organization
.venv/bin/python -m pytest -m web
.venv/bin/python -m pytest -m "order and smoke"
```

按文件、类、方法执行指定用例：

```bash
.venv/bin/python -m pytest tests/test_login.py
.venv/bin/python -m pytest tests/test_login.py::TestLogin
.venv/bin/python -m pytest tests/test_login.py::TestLogin::test_login_success
```

按参数化中文标题执行某条 YAML case：

```bash
.venv/bin/python -m pytest "tests/test_login.py::TestLogin::test_login_failed[手机号未注册测试]"
.venv/bin/python -m pytest "tests/test_login.py::TestLogin::test_login_success[账号正确，登录成功]"
```

按关键字模糊匹配执行：

```bash
.venv/bin/python -m pytest -k "login_success"
.venv/bin/python -m pytest -k "部门管理"
```

只收集不执行，用于确认 nodeid 和参数化标题：

```bash
.venv/bin/python -m pytest --collect-only -q
```

## 双端扩展策略

当前执行范围只包含 Web UI：

- Web 用例统一使用 `@pytest.mark.web`。
- App 用例预留 `@pytest.mark.mobile`，目前不接入依赖、不创建 driver、不参与 CI 执行。
- Web PageObject 继续放在 `pages/`，未来 App ScreenObject 放在 `mobile/screens/`。
- `apis/`、`data/`、`flows/`、`utils/`、`config/` 可以被 Web 和 App 共同复用。

## 新增用例流程

1. 在 `data/<module>/` 新增 YAML case。
2. 在 `locators/<module>_locators.py` 增加定位器。
3. 在 `pages/<module>/` 增加单页行为。
4. 如果需要前置或清理测试数据，在 `apis/<module>_api.py` 增加 API helper。
5. 如果流程跨页面，在 `flows/<module>_flow.py` 增加编排。
6. 在 `tests/<module>/` 编写场景入口。

完整教程见：[新增 Web 业务模块教程](docs/add_web_module_guide.md)。

## YAML Case 示例

```yaml
create_order_cases:
  - id: "正向场景-购买普通商品下单成功"
    goods_id: "1001"
    expect_type: "success"
    expected_status: "待付款"
```

## 数据加载示例

```python
from utils.data_loader import case_ids, load_yaml_cases

cases = load_yaml_cases("data/order/create_order.yaml", "create_order_cases")
ids = case_ids(cases)
```

## Flow 层示例

```python
with allure.step("打开组织架构 > 部门管理，并通过添加部门弹窗提交新部门"):
    department_page, department_name = organization_flow.add_department(case)

with allure.step("校验部门管理页面展示刚刚新增的部门"):
    department_page.should_show_department(department_name)
```

## 登录态策略

- 登录模块用例使用真实 UI 登录，用于验证登录页自身质量。
- 非登录业务模块建议使用 `authenticated_page_context` 复用 storage state。
- storage state 默认写入 `.auth/<env>_state.json`，该目录不纳入版本管理。
- `BASE_URL` 用于登录域名，`DASHBOARD_BASE_URL` 用于登录后的控制台域名。
- `API_BASE_URL` 用于接口数据准备和清理，真实接口接入后只需要替换配置和 `apis/` 路径。

## API 层示例

`apis/org_api.py` 是组织架构 API demo，底层使用 `httpx.Client`，提供 `create_department`、`delete_department`、`cleanup_department` 的封装形态。当前没有接入真实用例执行，避免 demo endpoint 干扰 UI 闭环；后续替换接口路径后，可以在 fixture 中做前置数据准备和 teardown 清理。

## 失败诊断

框架默认在失败时收集：

- 失败截图
- teardown 最终状态截图
- Playwright trace

trace 文件默认输出到 `report/traces`，并附加到 Allure 报告。

## 查看测试报告

pytest 执行后会生成 Allure 原始结果：

```bash
report/results
```

Allure 用例详情中优先查看 `stderr` 附件。项目 logger 会把带时间戳的运行日志输出到 `stderr`，pytest 的 logging 捕获已关闭，避免报告里同时出现内容重复的 `log` 和 `stderr`。

本地查看 Allure HTML 报告需要先安装 Allure CLI。macOS 可使用 Homebrew：

```bash
brew install allure
```

临时启动报告服务：

```bash
allure serve report/results
```

生成静态 HTML 报告：

```bash
allure generate report/results -o allure-report --clean
allure open allure-report
```

Playwright trace 默认输出到：

```bash
report/traces
```

查看 trace：

```bash
.venv/bin/python -m playwright show-trace report/traces/<trace-file>.zip
```

CI 中会上传 3 类产物：

- `allure-results`：对应 `report/results`
- `playwright-traces`：对应 `report/traces`
- `test-logs`：对应 `logs`

## CI 与报告

GitHub Actions 配置在 `.github/workflows/ui-tests.yml`，会执行：

- 安装 Python 3.11 依赖和 Chromium。
- 运行 `python -m pytest -q -m "web and not mobile" --headless`。
- 上传 `report/results`、`report/traces`、`logs` 作为产物。
