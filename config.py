"""应用配置加载模块，从 .env 文件读取配置"""

import os
from pathlib import Path


class Config:
    """应用配置"""

    def __init__(self):
        self._load_env()

    def _load_env(self):
        env_path = Path(__file__).parent / ".env"
        if not env_path.exists():
            return
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                # 尝试转为 int
                try:
                    value = int(value)
                except ValueError:
                    pass
                setattr(self, key, value)

    # 带默认值的属性访问
    def get(self, key, default=None):
        return getattr(self, key, default)


# 全局配置实例
config = Config()
