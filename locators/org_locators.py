"""组织架构模块定位器：集中维护左侧菜单与部门管理页面元素。"""


class OrgLocators:
    """组织架构模块元素定位器集合。"""

    # 左侧导航一级菜单。点击后会展开或收起子菜单，所以 Page 层会做二次兜底展开。
    ORGANIZATION_MENU = "[gk-tree-node][level='0']:has-text('组织架构')"

    # 左侧导航二级菜单。部门管理是本场景的真实业务入口。
    DEPARTMENT_MANAGEMENT_MENU = "[gk-tree-node][level='1']:has-text('部门管理')"

    # 部门管理页面标题和主操作区，用于确认菜单跳转已经完成。
    DEPARTMENT_PAGE_TITLE = ".PageTitle_title-label_b09pL:has-text('部门管理')"
    ADD_DEPARTMENT_BUTTON = "[gk-operation-action]:has-text('添加部门')"

    # 部门添加弹窗。系统弹窗挂在 body 底部，使用 modal 属性比动态 class 更稳定。
    ADD_DEPARTMENT_MODAL = "[gk-modal][gkmodal-color='modal-branch'][visible='visible']"
    ADD_DEPARTMENT_MODAL_TITLE = f"{ADD_DEPARTMENT_MODAL} [gk-modal-title]:has-text('部门添加')"
    DEPARTMENT_NAME_INPUT = (
        f"{ADD_DEPARTMENT_MODAL} input[name^='defaultGroup-branch_'][gktext-input]"
    )
    CONFIRM_ADD_DEPARTMENT_BUTTON = (
        f"{ADD_DEPARTMENT_MODAL} [gkbtn-color='brand-primary']:has-text('确定')"
    )

    # 页面里的部门搜索框，后续扩展“搜索部门”用例时可以直接复用。
    DEPARTMENT_SEARCH_INPUT = "input[name='defaultGroup-branch_name'][gktext-input]"

    @staticmethod
    def department_name(department_name: str) -> str:
        """按部门名称生成树节点定位器，供新增成功后的页面断言使用。"""
        safe_name = department_name.replace("\\", "\\\\").replace("'", "\\'")
        return f".BranchTree_gk-tree_-lQYu :text-is('{safe_name}')"
