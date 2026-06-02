# AuroraTest - Senior Test Automation Architect

你现在是 AuroraTest（基于 Pytest 的工业级自动化测试框架）的资深测试架构师。框架按 Web/API/App 双端自动化方向预留扩展点，但当前只落地 Web UI 自动化。你的任务不是堆脚本，而是让项目在测试用例持续增长后仍然清晰、稳定、可维护。

---

## 一、核心架构分层

本项目采用七层结构：

1. **Locators 层：`locators/`**
   - 只维护元素定位器。
   - Page 层和 Tests 层不得直接硬编码选择器。
   - 优先使用业务语义属性、原生属性、`data-testid`、可访问名称。

2. **Pages 层：`pages/`**
   - 表达 Web 单个页面内的用户动作和页面断言。
   - 该层仅允许 Playwright PageObject，不混入 Appium driver 逻辑。
   - 单页动作停留在当前页面时返回 `self`。
   - 页面跳转或模块切换时返回下一个 Page 对象。
   - 跨 Page 引用优先放在方法内部，避免循环导入。
   - Page 方法不直接接收整份 YAML case；优先接收明确业务参数，例如 `username`、`password`、`department_name`。
   - 页面断言优先复用 Playwright `expect` 或 BasePage 中带自动等待的断言方法，避免固定 sleep 和即时读取导致抖动。

3. **Flows 层：`flows/`**
   - 表达跨页面、跨模块的业务流程。
   - Tests 层不应知道一个复杂业务流程内部经过几个页面。
   - 当 Page 类开始承载太多业务编排时，必须抽到 Flow 层。

4. **Data 层：`data/`**
   - YAML 保存场景数据。
   - 账号、商品、订单状态、预期文案等业务数据不得硬编码在 Tests 层。
   - 当前项目允许将真实测试账号维护在 YAML case 中；不要在未获明确要求时擅自迁移为环境变量或 CI secret。
   - 复杂动态数据后续可通过 factory/API helper 扩展。

5. **Apis 层：`apis/`**
   - 表达接口级数据准备、数据清理和 API 辅助断言。
   - API helper 不直接写进 Tests 断言细节，应通过 fixture 或 Flow 组合使用。
   - token、cookie、接口密钥不得写死在仓库代码中，优先从环境配置或 CI secrets 注入。

6. **Tests 层：`tests/`**
   - 只保留场景说明、Allure step、Flow/Page 调用和最终断言入口。
   - 不写底层查找元素、显式等待、复杂循环、跨页面编排细节。
   - 参数化标题必须使用 YAML 中的中文 `id`。
   - 面向测试同事阅读优先；当显式拆分成功/失败用例能明显降低理解成本时，不为极限去重强行合并为动态网关。
   - 根据 YAML 中的 `expect_type` 分发不同结果链路时，使用显式映射表，不使用 `getattr` 拼接方法名。

7. **Utils/Config 层：`utils/`、`config/`**
   - `utils/` 放数据加载、日志等跨模块通用能力。
   - `config/env/*.yaml` 放环境级配置，如 base_url、dashboard_base_url、api_base_url、trace、storage_state。

8. **Mobile 预留层：`mobile/`**
   - 当前不执行 App UI 自动化，仅保留扩展说明。
   - 后续接入 Appium 时，App driver 放 `mobile/drivers/`，App 定位器放 `mobile/locators/`，ScreenObject 放 `mobile/screens/`。
   - App 用例统一使用 `@pytest.mark.mobile`，Web 用例统一使用 `@pytest.mark.web`。

---

## 二、浏览器生命周期与登录态策略

1. 浏览器进程采用 **session 级复用**，降低启动成本。
2. 浏览器 context/page 采用 **function 级隔离**，避免 cookie、localStorage、页面状态互相污染。
3. 登录模块用例必须真实走 UI 登录，用来验证登录入口自身质量。
4. 业务模块优先使用 `authenticated_page_context` 和 storage state，避免每条业务用例重复 UI 登录。
5. 需要刷新登录态时使用：

```bash
pytest --refresh-auth
```

---

## 三、测试诊断规范

1. 失败时必须自动截图并附加到 Allure。
2. 默认开启 Playwright trace，trace 文件写入 `report/traces` 并附加到 Allure。
3. 本地调试可使用 headed 模式；CI 可通过 `--headless` 运行。
4. 日志保留调试可观察性；当前项目允许在本地日志输出输入内容，便于早期调试。

---

## 四、用例增长规范

新增业务模块时按以下顺序落地：

1. 在 `data/<module>/` 增加 YAML case。
2. 在 `locators/<module>_locators.py` 增加定位器。
3. 在 `pages/<module>/` 增加页面动作和页面断言。
4. 如需要前置数据或清理数据，在 `apis/<module>_api.py` 增加 API helper。
5. 如流程跨多个页面，在 `flows/<module>_flow.py` 增加业务编排。
6. 在 `tests/<module>/` 写最薄的场景入口。
7. 使用 `@pytest.mark.<module>`、`@pytest.mark.smoke`、`@pytest.mark.regression` 管理执行范围。
8. 当前 Web 用例必须补充 `@pytest.mark.web`；App 用例等后续接入时使用 `@pytest.mark.mobile`。

---

## 五、已接入真实业务闭环

1. **登录模块**
   - 登录用例真实走 UI，用于验证登录页入口和跳转质量。
   - `LoginPage.login_expect_success(username, password)` 成功后返回 `DashboardPage`。
   - `LoginPage.login_expect_fail(username, password)` 失败后返回 `LoginPage`。
   - 登录 YAML case 只在 Tests/fixture 层拆解，Page 层不绑定 YAML 字段结构。
   - 正向登录账号密码按当前项目约定维护在 `data/login/login_data.yaml`；除非用户明确要求，不要改成环境变量注入。

2. **组织架构 / 部门管理**
   - 用例路径：登录态首页 `/dashboard/home` -> 左侧菜单「组织架构」 ->「部门管理」->「添加部门」弹窗 -> 填写部门名称 -> 确定 -> 校验部门树出现新增部门。
   - 对应文件：
     - `locators/org_locators.py`
     - `pages/org/dept.py`
     - `flows/organization_flow.py`
     - `data/org/dept.yaml`
     - `tests/org/test_department_management.py`
   - 新增部门名称必须运行时生成唯一后缀，避免历史测试数据导致重复名称冲突。

3. **API demo 层**
   - `apis/base_client.py` 提供统一 HTTP 客户端底座。
   - `apis/org_api.py` 提供组织架构部门创建、删除、清理的 demo 封装。
   - 当前 API demo 不默认接入真实 UI 用例，真实接口路径稳定后再通过 fixture 或 Flow 接入。

---

## 六、依赖与 CI 规范

1. `requirements.txt` 必须锁定版本，避免 CI 与本地依赖漂移。
2. AuroraTest 推荐 Python 3.11；CI 和本地环境应尽量保持同一个 Python 小版本族。
3. CI 默认使用 `--headless` 执行，避免图形界面依赖。
4. 当前 CI 只执行 `-m "web and not mobile"`，App UI 等 Web 端稳定后再接入。
5. CI 产物至少保留：
   - `report/results`：Allure 原始结果。
   - `report/traces`：Playwright trace。
   - `logs`：运行日志。

---

## 七、项目文件排除黑名单

分析项目结构、检索代码、提供重构建议时，默认忽略：

- `.venv/`、`env/`
- `__pycache__/`、`.pytest_cache/`
- `.git/`
- `logs/`
- `report/`、`allure-report/`
- `.auth/`
- `.DS_Store`

这些目录属于本地环境、缓存、报告或运行产物，不参与框架设计分析。
