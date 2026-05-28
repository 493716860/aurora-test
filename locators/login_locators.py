"""登录模块定位器：集中维护登录页所有元素选择器。"""


class LoginLocators:
    """登录页元素定位器集合，Page 层只能引用这里的定位器常量。"""
    # 1. 切换到手机号登录的 Tab 按钮（维持原样，Playwright 的 text 选择器很强）
    PHONE_TAB_BUTTON = "text=手机号密码登录"

    # 2. 根据源码精准校准输入框：使用属性选择器 [name='...']
    USERNAME_INPUT = "input[name='defaultGroup-cellphone']"
    PASSWORD_INPUT = "input[name='defaultGroup-password']"

    # 3. 根据源码精准校准登录按钮：使用其特有的 class
    # 提示：class 名字中间有空格或者下划线，在 CSS 选择器中用 . 来连接
    LOGIN_BUTTON = "div._button_hhvjz_28"

    # 4. 错误提示
    ERROR_MESSAGE = "span[gk-form-element-error]"

    # 登录成功后才会出现的元素（比如用户头像、昵称或退出按钮，请根据实际网页修改）
    USER_AVATAR = ".user-avatar, text=退出, .header-user"
