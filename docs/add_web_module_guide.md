# 新增 Web 业务模块教程

本文面向测试同事和自动化维护同事，说明如何在 AuroraTest 中新增一个 Web 业务模块。教程使用当前已经落地的 **组织架构 / 部门管理 / 新增部门** 作为示例，因为它覆盖了真实业务模块常见的完整链路：

```text
登录态首页 -> 左侧菜单「组织架构」 ->「部门管理」->「添加部门」弹窗 -> 填写部门名称 -> 提交 -> 校验部门树
```

这个例子比登录模块更适合当模板，因为它包含跨页面入口、Flow 编排、模块 fixture 和登录态复用。

## 一、一个模块通常维护几个文件

以部门管理模块为例，一个完整 Web 业务闭环通常维护 6 个文件：

| 层级 | 部门管理示例 | 职责 |
| --- | --- | --- |
| Data | `data/org/dept.yaml` | 维护测试数据、中文 case id、预期类型 |
| Locators | `locators/org_locators.py` | 维护菜单、页面、弹窗、断言元素定位器 |
| Pages | `pages/org/dept.py` | 封装部门管理页面动作和页面断言 |
| Dashboard 入口 | `pages/dashboard_page.py` | 从控制台首页进入部门管理模块 |
| Flows | `flows/organization_flow.py` | 编排跨页面业务流程 |
| Tests | `tests/org/test_department_management.py` | 编写最薄的测试场景入口 |

如果模块需要专属前置对象，通常还会有：

| 文件 | 职责 |
| --- | --- |
| `tests/org/conftest.py` | 注入模块 Flow，复用已登录 page |
| `apis/org_api.py` | 接口准备或清理数据，当前组织架构 API 是 demo |

原则：**让测试同事能顺着业务读懂场景，不为了极限去重牺牲阅读性。**

## 二、推荐落地顺序

新增 Web 业务模块时按这个顺序写：

1. 在 `data/<module>/` 写 YAML case。
2. 在 `locators/<module>_locators.py` 写定位器。
3. 在 `pages/<module>/` 写页面动作和页面断言。
4. 如果从控制台或其他页面进入，在对应入口 Page 中增加跳转方法。
5. 如果流程跨页面，在 `flows/<module>_flow.py` 写业务编排。
6. 如果模块需要专属 fixture，在 `tests/<module>/conftest.py` 组装 Flow。
7. 在 `tests/<module>/test_xxx.py` 写测试入口。
8. 注册 marker，执行收集、单模块、全量 Web 校验。

下面按部门管理模块逐层说明。

## 三、第一步：编写 YAML case

部门管理数据文件：`data/org/dept.yaml`

```yaml
dept_success:
  - id: "部门管理-新增一级部门成功"
    department_name_prefix: "自动化部门"
    expect_type: "success"
```

维护规则：

- `id` 必须是中文，用作 pytest 参数化标题和报告标题。
- 测试数据放 YAML，不要硬编码在 Tests 层。
- 像部门名称这类容易重复的数据，YAML 只放前缀，运行时由 Flow 拼唯一后缀。
- `expect_type` 可以保留，用于后续扩展成功/失败场景过滤。
- 如果成功和失败路径断言差异明显，优先拆成两个显式测试方法。

## 四、第二步：编写定位器

部门管理定位器文件：`locators/org_locators.py`

```python
"""组织架构模块定位器：集中维护左侧菜单与部门管理页面元素。"""


class OrgLocators:
    """组织架构模块元素定位器集合。"""

    ORGANIZATION_MENU = "[gk-tree-node][level='0']:has-text('组织架构')"
    DEPARTMENT_MANAGEMENT_MENU = "[gk-tree-node][level='1']:has-text('部门管理')"

    DEPARTMENT_PAGE_TITLE = ".PageTitle_title-label_b09pL:has-text('部门管理')"
    ADD_DEPARTMENT_BUTTON = "[gk-operation-action]:has-text('添加部门')"

    ADD_DEPARTMENT_MODAL = "[gk-modal][gkmodal-color='modal-branch'][visible='visible']"
    ADD_DEPARTMENT_MODAL_TITLE = f"{ADD_DEPARTMENT_MODAL} [gk-modal-title]:has-text('部门添加')"
    DEPARTMENT_NAME_INPUT = (
        f"{ADD_DEPARTMENT_MODAL} input[name^='defaultGroup-branch_'][gktext-input]"
    )
    CONFIRM_ADD_DEPARTMENT_BUTTON = (
        f"{ADD_DEPARTMENT_MODAL} [gkbtn-color='brand-primary']:has-text('确定')"
    )

    @staticmethod
    def department_name(department_name: str) -> str:
        """按部门名称生成树节点定位器，供新增成功后的页面断言使用。"""
        safe_name = department_name.replace("\\", "\\\\").replace("'", "\\'")
        return f".BranchTree_gk-tree_-lQYu :text-is('{safe_name}')"
```

定位器规则：

- Page 层和 Tests 层不要硬编码选择器。
- 定位器文件只放选择器，不写点击、等待、断言。
- 优先使用业务语义属性、原生属性、`data-testid`、可访问名称。
- 动态文本定位器用静态方法生成，并处理引号、反斜杠等字符。

## 五、第三步：编写 Page Object

部门管理 Page 文件：`pages/org/dept.py`

```python
"""部门管理 Page Object：封装部门列表页和部门添加弹窗的用户行为。"""

from playwright.sync_api import Page

from locators.org_locators import OrgLocators
from pages.base_page import BasePage


class DepartmentPage(BasePage):
    """组织架构下的部门管理页面对象。"""

    def __init__(self, page: Page):
        super().__init__(page)
        self.locators = OrgLocators

    def should_loaded(self):
        """确认已经进入部门管理页。"""
        self.should_be_visible(self.locators.DEPARTMENT_PAGE_TITLE)
        self.should_be_visible(self.locators.ADD_DEPARTMENT_BUTTON)
        return self

    def open_add_department_modal(self):
        """点击添加部门并等待弹窗出现。"""
        self.click(self.locators.ADD_DEPARTMENT_BUTTON)
        self.should_be_visible(self.locators.ADD_DEPARTMENT_MODAL_TITLE)
        return self

    def fill_department_name(self, department_name: str):
        """在部门添加弹窗中填写部门名称。"""
        self.fill(self.locators.DEPARTMENT_NAME_INPUT, department_name)
        return self

    def confirm_add_department(self):
        """提交部门添加表单，并等待弹窗关闭。"""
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
        self.should_be_visible(self.locators.department_name(department_name), timeout=10000)
        return self
```

Page Object 规则：

- Page 方法表达页面动作和页面断言。
- Page 方法不直接接收整份 YAML case，只接收明确业务参数，例如 `department_name`。
- 单页动作停留当前页时返回 `self`。
- 页面跳转或模块切换时返回下一个 Page 对象。
- 不使用固定 sleep，优先使用 `should_be_visible`、`wait_visible`、`wait_hidden`、`should_contain_text` 等带等待能力的方法。

## 六、第四步：补充模块入口

部门管理不是登录页直达的单页场景，它需要从控制台首页进入，因此在 `pages/dashboard_page.py` 中增加入口方法。

```python
def go_to_department_management(self):
    """从控制台左侧菜单进入组织架构下的部门管理页。"""
    self.click(OrgLocators.ORGANIZATION_MENU)

    # 如果当前菜单原本已经展开，点击一级菜单可能触发收起；这里做一次轻量兜底展开。
    try:
        self.wait_visible(OrgLocators.DEPARTMENT_MANAGEMENT_MENU, timeout=1000)
    except Exception:
        self.click(OrgLocators.ORGANIZATION_MENU)
        self.wait_visible(OrgLocators.DEPARTMENT_MANAGEMENT_MENU)

    self.click(OrgLocators.DEPARTMENT_MANAGEMENT_MENU)

    from pages.org.dept import DepartmentPage
    return DepartmentPage(self.page).should_loaded()
```

入口方法规则：

- 从一个页面跳到另一个页面时，返回目标 Page 对象。
- 跨 Page 引用放在方法内部，避免循环导入。
- 菜单展开/收起这类 UI 状态差异，要在 Page 层做兜底，不要让 Tests 层关心。

## 七、第五步：编写 Flow

跨页面业务流程放 Flow 层，Tests 层不关心中间经过几个页面。

部门管理 Flow 文件：`flows/organization_flow.py`

```python
"""组织架构业务流：编排从控制台入口到部门管理的跨页面操作。"""

from datetime import datetime

from pages.dashboard_page import DashboardPage


class OrganizationFlow:
    """组织架构模块业务流程封装。"""

    def __init__(self, dashboard_page: DashboardPage):
        self.dashboard_page = dashboard_page

    def add_department(self, case: dict):
        """按 YAML case 新增部门，并返回部门页对象和本次运行生成的部门名称。"""
        department_name = self._build_unique_department_name(case["department_name_prefix"])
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
```

Flow 规则：

- Flow 表达业务编排，不写底层选择器。
- 当 Tests 层开始知道太多页面细节时，应抽到 Flow。
- 需要唯一测试数据时，可以在 Flow 中生成运行时值。
- Flow 可以读取业务 case，但不要把底层 UI 选择器或断言细节塞进 Flow。

## 八、第六步：编写模块 fixture

部门管理属于非登录业务模块，不应该每条用例重复 UI 登录。它通过 `authenticated_page_context` 复用 storage state，并在模块 fixture 中组装 Flow。

模块 fixture 文件：`tests/org/conftest.py`

```python
"""组织架构模块 fixture：组装业务用例需要的 Flow 对象。"""

import pytest

from apis.org_api import OrganizationApi
from flows.organization_flow import OrganizationFlow
from pages.dashboard_page import DashboardPage


@pytest.fixture(scope="function")
def organization_flow(authenticated_page_context):
    """注入组织架构业务流，复用已登录 page 并保持每条用例 context 隔离。"""
    dashboard_page = DashboardPage(authenticated_page_context)
    return OrganizationFlow(dashboard_page)


@pytest.fixture(scope="function")
def organization_api():
    """组织架构 API demo fixture；真实接口接入后可用于准备和清理部门测试数据。"""
    return OrganizationApi.from_env()
```

fixture 规则：

- 登录模块用例使用 `login_page`，真实走 UI 登录。
- 非登录业务模块优先使用 `authenticated_page_context` 复用 storage state。
- fixture 做入口组装，不写复杂断言。
- API helper 可以先作为 demo 存在，真实接口稳定后再接入前置或清理。

## 九、第七步：编写测试入口

部门管理测试文件：`tests/org/test_department_management.py`

```python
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
```

Tests 层规则：

- Tests 层只保留场景说明、Allure step、Flow/Page 调用和最终断言入口。
- 不写选择器、显式等待、复杂循环、跨页面编排细节。
- 参数化标题必须使用 YAML 中的中文 `id`。
- 测试方法名表达业务结果，例如 `test_add_department_success`。
- 如果成功和失败断言差异明显，优先拆成两个显式测试方法。

## 十、第八步：注册 marker

组织架构模块已经注册了 `organization` marker。新增模块时也要注册自己的 marker。

`pytest.ini`：

```ini
markers =
    organization: 组织架构模块用例
```

`tests/conftest.py` 的 `pytest_configure`：

```python
config.addinivalue_line("markers", "organization: 组织架构模块用例")
```

新增其他模块时，把 marker 名和说明替换成对应模块即可：

```ini
markers =
    <module>: <模块中文名>模块用例
```

```python
config.addinivalue_line("markers", "<module>: <模块中文名>模块用例")
```

建议两个地方保持同步，避免本地提示、报告标记和 CI 筛选不一致。

## 十一、运行和自检

只收集不执行，确认 nodeid 和中文标题：

```bash
.venv/bin/python -m pytest --collect-only -q
```

执行组织架构模块：

```bash
.venv/bin/python -m pytest -m organization
```

执行部门管理文件：

```bash
.venv/bin/python -m pytest tests/org/test_department_management.py
```

执行新增部门用例：

```bash
.venv/bin/python -m pytest tests/org/test_department_management.py::TestDepartmentManagement::test_add_department_success
```

执行某个参数化 case：

```bash
.venv/bin/python -m pytest "tests/org/test_department_management.py::TestDepartmentManagement::test_add_department_success[部门管理-新增一级部门成功]"
```

刷新登录态后执行组织架构模块：

```bash
.venv/bin/python -m pytest --refresh-auth -m organization
```

执行 Web 全量：

```bash
.venv/bin/python -m pytest -q -m "web and not mobile"
```

CI 或无头执行：

```bash
.venv/bin/python -m pytest -q -m "web and not mobile" --headless
```

## 十二、查看测试报告

执行 pytest 后，Allure 原始结果会写入：

```bash
report/results
```

Allure 用例详情中优先查看 `stderr` 附件。项目 logger 会把带时间戳的运行日志输出到 `stderr`，pytest 的 logging 捕获已关闭，避免报告里同时出现内容重复的 `log` 和 `stderr`。

本地查看 HTML 报告需要安装 Allure CLI。macOS 可使用：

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

失败截图、最终状态截图和 Playwright trace 会自动附加到 Allure 结果中。trace 文件也会单独输出到：

```bash
report/traces
```

查看某个 trace：

```bash
.venv/bin/python -m playwright show-trace report/traces/<trace-file>.zip
```

CI 执行结束后，在 GitHub Actions 的 Artifacts 中下载：

- `allure-results`：Allure 原始结果。
- `playwright-traces`：Playwright trace。
- `test-logs`：运行日志。

## 十三、代码评审自检清单

提交前按这个清单检查：

- YAML case 有中文 `id`，测试数据没有散落在 Tests 层。
- 定位器全部放在 `locators/`，Tests 和 Pages 没有硬编码选择器。
- Page 方法不接收整份 YAML case，只接收明确业务参数。
- 单页动作返回 `self`，页面跳转返回下一个 Page 对象。
- 跨页面流程放到 Flow，Tests 层只保留场景入口和最终断言。
- 非登录业务模块优先复用 `authenticated_page_context`，不要重复 UI 登录。
- 新增 Web 用例有 `@pytest.mark.web` 和模块 marker。
- 参数化标题使用 `case_ids(cases)` 或 `@allure.title("{case[id]}")`。
- 没有固定 sleep；使用 BasePage 中带等待能力的方法。
- 失败时截图和 trace 能通过全局 fixture 自动收集，并能在 Allure 或 trace viewer 中查看。
- README 或模块说明中补充必要运行方式。

## 十四、常见错误

1. **Tests 层直接写选择器**
   - 错误：`page.click("text=添加部门")`
   - 正确：选择器放 `locators/`，动作放 `pages/`。

2. **Page 层直接接收整份 YAML case**
   - 错误：`department_page.add_department(case)`
   - 正确：`department_page.add_department(department_name)`

3. **跨页面流程写在 Tests 层**
   - 错误：测试里连续写打开首页、点菜单、进页面、开弹窗、填表单。
   - 正确：跨页面编排放 `flows/organization_flow.py`。

4. **新增名称没有唯一后缀**
   - 新增部门、角色、客户等名称类数据要运行时生成唯一值，避免历史数据冲突。

5. **新增模块忘记 marker**
   - 会导致 `pytest -m <module>` 无法按预期筛选，或报告标记不完整。

6. **业务模块重复 UI 登录**
   - 登录模块必须真实走 UI 登录。
   - 其他业务模块优先复用 `authenticated_page_context` 和 storage state。
