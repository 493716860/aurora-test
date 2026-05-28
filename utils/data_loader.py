"""测试数据加载工具：统一 YAML DDT 读取、过滤和参数化对象生成。"""

import os
from typing import Any, Dict, List, Optional

import pytest
import yaml


PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))


def load_yaml_cases(relative_path: str, root_key: str) -> List[Dict[str, Any]]:
    """Load DDT cases from a YAML file under the project root."""
    data_path = os.path.join(PROJECT_ROOT, relative_path)
    with open(data_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data.get(root_key, [])


def filter_cases(cases: List[Dict[str, Any]], **conditions: Any) -> List[Dict[str, Any]]:
    """按字段条件过滤 case，例如 `expect_type='success'`。"""
    return [
        case for case in cases
        if all(case.get(key) == value for key, value in conditions.items())
    ]


def case_ids(cases: List[Dict[str, Any]]) -> List[str]:
    """提取 YAML case 的中文 id，作为 pytest 参数化标题。"""
    return [case["id"] for case in cases]


def pytest_params(cases: List[Dict[str, Any]], skip_reason: Optional[str] = None):
    """生成 pytest.param 列表，可选地给整组 demo case 加 skip 标记。"""
    marks = pytest.mark.skip(reason=skip_reason) if skip_reason else ()
    return [pytest.param(case, id=case["id"], marks=marks) for case in cases]


def first_case(cases: List[Dict[str, Any]], **conditions: Any) -> Dict[str, Any]:
    """返回第一个匹配条件的 case，常用于模块前置账号或默认数据选择。"""
    matched_cases = filter_cases(cases, **conditions)
    if not matched_cases:
        raise ValueError(f"No case matched conditions: {conditions}")
    return matched_cases[0]
