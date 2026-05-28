"""Page Object 底座：封装 Playwright 原生动作，统一日志和异常处理。"""

from playwright.sync_api import Locator, Page, expect
from utils.logger import logger


class BasePage:
    """所有页面对象的父类，业务 Page 必须通过这里执行底层 UI 操作。"""

    def __init__(self, page: Page):
        """保存 Playwright Page 实例，供子类复用。"""
        self.page = page

    def navigate(self, url: str):
        """导航到指定 URL，并采用 domcontentloaded 提升国内站点加载稳定性。"""
        logger.info(f"🌐 正在导航至 URL: {url}")
        try:
            # self.page.goto(url)
            # 增加 domcontentloaded 加载策略，大幅提升国内网站的打开速度和稳定性
            self.page.goto(url, wait_until="domcontentloaded")
        except Exception as e:
            logger.error(f"❌ 页面导航失败: {e}")
            raise

    def locator(self, selector: str) -> Locator:
        """返回元素定位器，便于子类在复杂场景下继续使用 Playwright 原生能力。"""
        return self.page.locator(selector)

    def click(self, selector: str):
        """点击指定元素，并在失败时输出定位器和异常信息。"""
        logger.info(f"🖱️ 正在点击元素: {selector}")
        try:
            self.page.click(selector)
        except Exception as e:
            logger.error(f"❌ 点击元素失败: {selector}, 错误: {e}")
            raise

    def click_first(self, selector: str):
        """点击匹配到的第一个元素，适合页面存在重复文案但业务只需要第一个入口的场景。"""
        logger.info(f"🖱️ 正在点击首个匹配元素: {selector}")
        try:
            self.page.locator(selector).first.click()
        except Exception as e:
            logger.error(f"❌ 点击首个匹配元素失败: {selector}, 错误: {e}")
            raise

    def wait_visible(self, selector: str, timeout: int = 8000):
        """等待元素可见；页面对象统一通过这里处理异步渲染和弹窗出现。"""
        logger.info(f"⏳ 正在等待元素可见: {selector}")
        try:
            self.page.locator(selector).first.wait_for(state="visible", timeout=timeout)
        except Exception as e:
            logger.error(f"❌ 等待元素可见失败: {selector}, 错误: {e}")
            raise

    def wait_hidden(self, selector: str, timeout: int = 8000):
        """等待元素隐藏；常用于提交成功后确认弹窗已经关闭。"""
        logger.info(f"⏳ 正在等待元素隐藏: {selector}")
        try:
            self.page.locator(selector).first.wait_for(state="hidden", timeout=timeout)
        except Exception as e:
            logger.error(f"❌ 等待元素隐藏失败: {selector}, 错误: {e}")
            raise

    def wait_url_contains(self, expected_path: str, timeout: int = 8000):
        """等待当前 URL 包含指定路径，适合登录、菜单跳转等路由异步变化。"""
        logger.info(f"⏳ 正在等待 URL 包含: {expected_path}")
        try:
            self.page.wait_for_function(
                f"() => window.location.href.includes('{expected_path}')",
                timeout=timeout,
            )
        except Exception as e:
            logger.error(f"❌ 等待 URL 包含失败: {expected_path}, 当前 URL: {self.page.url}, 错误: {e}")
            raise

    def wait_network_idle(self, timeout: int = 3000):
        """等待页面网络短暂空闲；失败时只记录日志，不阻塞后续业务断言。"""
        try:
            self.page.wait_for_load_state("networkidle", timeout=timeout)
        except Exception as e:
            logger.info(f"ℹ️ 页面未在 {timeout}ms 内进入 networkidle，继续执行: {e}")
        return self

    def fill(self, selector: str, text: str):
        """向指定元素输入文本；当前保留明文日志，便于本地调试观察。"""
        # # 保护隐私日志，如果是密码字段就不打印明文
        # log_text = "******" if "password" in selector else text
        logger.info(f"⌨️ 正在元素 {selector} 中输入: {text}")
        try:
            self.page.fill(selector, text)
        except Exception as e:
            logger.error(f"❌ 输入元素失败: {selector}, 错误: {e}")
            raise

    def clear_and_fill(self, selector: str, text: str):
        """先清空再输入文本，避免搜索框或表单输入框残留历史内容。"""
        logger.info(f"⌨️ 正在清空并输入元素 {selector}: {text}")
        try:
            target = self.page.locator(selector).first
            target.clear()
            target.fill(text)
        except Exception as e:
            logger.error(f"❌ 清空并输入元素失败: {selector}, 错误: {e}")
            raise
        return self

    def press(self, selector: str, key: str):
        """对指定元素发送键盘按键，常用于搜索框回车查询。"""
        logger.info(f"⌨️ 正在对元素 {selector} 按键: {key}")
        try:
            self.page.locator(selector).first.press(key)
        except Exception as e:
            logger.error(f"❌ 元素按键失败: {selector}, key={key}, 错误: {e}")
            raise
        return self

    def should_be_visible(self, selector: str, timeout: int = 8000):
        """断言元素可见，并返回 self 方便 PageObject 链式调用。"""
        logger.info(f"🔎 正在断言元素可见: {selector}")
        expect(self.page.locator(selector).first).to_be_visible(timeout=timeout)
        return self

    def should_be_hidden(self, selector: str, timeout: int = 8000):
        """断言元素不可见，适合校验弹窗关闭、加载遮罩消失等场景。"""
        logger.info(f"🔎 正在断言元素隐藏: {selector}")
        expect(self.page.locator(selector).first).to_be_hidden(timeout=timeout)
        return self

    def should_have_text(self, selector: str, expected_text: str, timeout: int = 8000):
        """断言元素完整文本等于期望值，用于稳定标题、状态字段校验。"""
        logger.info(f"🔎 正在断言元素文本: {selector} == {expected_text}")
        expect(self.page.locator(selector).first).to_have_text(expected_text, timeout=timeout)
        return self

    def should_contain_text(self, selector: str, expected_text: str, timeout: int = 8000):
        """断言元素包含指定文本，用于长文案或动态拼接文案校验。"""
        logger.info(f"🔎 正在断言元素包含文本: {selector} 包含 {expected_text}")
        expect(self.page.locator(selector).first).to_contain_text(expected_text, timeout=timeout)
        return self

    def should_have_count(self, selector: str, expected_count: int, timeout: int = 8000):
        """断言元素数量，适合列表、表格、搜索结果的结构性校验。"""
        logger.info(f"🔎 正在断言元素数量: {selector} == {expected_count}")
        expect(self.page.locator(selector)).to_have_count(expected_count, timeout=timeout)
        return self

    def should_url_contain(self, expected_path: str, timeout: int = 8000):
        """断言当前 URL 包含指定路径，并返回 self 支持链式调用。"""
        self.wait_url_contains(expected_path, timeout=timeout)
        return self

    def get_text(self, selector: str) -> str:
        """读取指定元素文本，并将结果写入日志辅助断言排查。"""
        try:
            text = self.page.locator(selector).inner_text()
            logger.info(f"📖 获取元素文本成功 [{selector}]: {text}")
            return text
        except Exception as e:
            logger.error(f"❌ 获取元素文本失败: {selector}, 错误: {e}")
            raise
