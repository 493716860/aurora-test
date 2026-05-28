"""组织架构 API demo：示例化数据准备和清理接口的封装方式。"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from apis.base_client import BaseApiClient
from utils.logger import logger


@dataclass
class DepartmentResource:
    """API 准备出来的部门资源，清理阶段只依赖这里的 id 和 name。"""

    department_id: str
    name: str


class OrganizationApi(BaseApiClient):
    """组织架构 API helper 示例，真实接口路径后续在这里替换。"""

    def create_department(self, name: str, parent_id: Optional[str] = None) -> DepartmentResource:
        """创建部门 demo；把接口路径替换为真实路径后即可用于 UI 前置数据准备。"""
        payload = {
            "name": name,
            "parentId": parent_id,
        }
        logger.info(f"[OrgAPI] 准备通过 API 创建部门: {payload}")

        # Demo 路径仅表达封装方式，后续维护真实数据时替换为你们系统的接口地址。
        result = self.post("/api/demo/organization/departments", json=payload)
        department_id = str(result.get("id") or result.get("departmentId") or "")
        return DepartmentResource(department_id=department_id, name=name)

    def delete_department(self, department_id: str):
        """删除部门 demo；用于 UI 用例 teardown 或 fixture 清理测试数据。"""
        if not department_id:
            logger.info("[OrgAPI] department_id 为空，跳过部门清理。")
            return {}

        logger.info(f"[OrgAPI] 准备通过 API 删除部门: {department_id}")
        return self.delete(f"/api/demo/organization/departments/{department_id}")

    def prepare_department_name(self, prefix: str = "API准备部门") -> str:
        """生成 API 准备数据使用的唯一部门名，避免重复执行时产生名称冲突。"""
        timestamp = datetime.now().strftime("%m%d%H%M%S")
        return f"{prefix}{timestamp}"

    def cleanup_department(self, resource: DepartmentResource):
        """按资源对象清理部门，fixture teardown 中调用更直观。"""
        logger.info(f"[OrgAPI] 准备清理部门资源: {resource}")
        return self.delete_department(resource.department_id)
