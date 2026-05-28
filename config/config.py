"""环境配置中心：按 `--env` 动态加载 YAML 配置。

这个模块只负责读取环境级配置，例如站点地址、浏览器模式、登录态文件路径、
trace 输出目录等。业务测试数据仍然放在 `data/` 目录，避免配置和用例数据混杂。
"""

import os
from typing import Any, Dict, Union

import yaml


class EnvironmentConfig:
    """统一环境配置读取器，为 Page、fixture、Flow 提供稳定配置入口。"""

    PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
    CONFIG_DIR = os.path.join(PROJECT_ROOT, "config", "env")

    @classmethod
    def current_env(cls) -> str:
        """返回当前运行环境名称，默认使用 qa。"""
        return os.getenv("TEST_ENV", "qa").lower()

    @classmethod
    def load(cls) -> Dict[str, Any]:
        """加载当前环境 YAML；如果环境文件不存在，直接抛出清晰错误。"""
        config_path = os.path.join(cls.CONFIG_DIR, f"{cls.current_env()}.yaml")
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"环境配置文件不存在: {config_path}")

        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}

    @classmethod
    def get(cls, key: str, default: Any = None) -> Any:
        """按 key 读取当前环境配置，支持调用方传入默认值。"""
        return cls.load().get(key, default)

    @classmethod
    def storage_state_path(cls) -> Union[str, bytes]:
        """返回当前环境的登录态文件绝对路径。"""
        relative_path = cls.get("STORAGE_STATE", f".auth/{cls.current_env()}_state.json")
        return os.path.join(cls.PROJECT_ROOT, relative_path)

    @classmethod
    def trace_dir(cls) -> Union[str, bytes]:
        """返回当前环境的 trace 输出目录绝对路径。"""
        relative_path = cls.get("TRACE_DIR", "report/traces")
        return os.path.join(cls.PROJECT_ROOT, relative_path)
