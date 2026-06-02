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

    REGISTER_LINK = "text=去注册"


class RegisterLocators:
    """注册页元素定位器集合。"""

    # 页面加载锚点
    REGISTER_TITLE = ".register-card-title h3:has-text('企业注册')"

    # 表单输入框
    COMPANY_NAME_INPUT = "input[name='defaultGroup-tianyancha_id'][placeholder='公司名称']"
    TEAM_ALIAS_INPUT = "input[name='defaultGroup-short_name'][placeholder='团队简称']"
    TEAM_SIZE_INPUT = "input[name='defaultGroup-new_size'][placeholder='技术团队规模（人）']"
    CONTACT_NAME_INPUT = "input[name='defaultGroup-contact'][placeholder='联系人姓名']"
    CONTACT_POSITION_INPUT = "input[name='defaultGroup-positions'][placeholder='联系人职位']"
    PHONE_INPUT = "input[name='defaultGroup-cellphone'][placeholder='请输入手机号']"
    VERIFY_CODE_INPUT = "input[name='defaultGroup-code'][placeholder='短信验证码']"

    # 协议勾选框：页面是自定义组件，不是 input[type='checkbox']
    AGREE_POLICY_CHECKBOX = "p.agree [gk-check-wrapper]"

    # 注册按钮：页面实际是 div[gk-button]，不是 button
    SIGNUP_SUBMIT_BTN = "[gk-button][gkbtn-color='blue']:has-text('注册企业')"

    GET_CODE_BTN = "[gk-button]:has-text('获取验证码')"
    GO_TO_LOGIN_LINK = "p.have a:has-text('去登录')"

    ERROR_MESSAGE = "span[gk-form-element-error], .validation-error"

    @staticmethod
    def company_option(company_name: str) -> str:
        """按企业名称生成企业检索候选项定位器。"""
        safe_name = company_name.replace("\\", "\\\\").replace("'", "\\'")
        return f":text('{safe_name}')"
