# App UI 自动化预留目录

当前项目只执行 Web UI 自动化，App UI 等 Web 端稳定后再接入。

后续接 Appium 时建议按以下结构扩展：

```text
mobile/
  drivers/       # Appium driver 生命周期和 capabilities
  locators/      # App 元素定位器
  screens/       # App ScreenObject，等价于 Web 的 PageObject
```

约束：

- 不在 `pages/` 中混入 Appium driver 逻辑。
- App 用例统一使用 `@pytest.mark.mobile`。
- Web 用例统一使用 `@pytest.mark.web`。
- `apis/`、`data/`、`flows/`、`utils/`、`config/` 可以被 Web 和 App 共同复用。
