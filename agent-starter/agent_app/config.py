"""读取运行配置。

核心概念：配置和代码分开。
密钥、模型名、接口地址都从环境变量读取，改配置不用改业务代码。
"""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

# 从项目根目录的 .env 加载变量。已经存在的环境变量不会被覆盖。
load_dotenv()


@dataclass(frozen=True)
class Settings:
    api_key: str
    model: str
    base_url: str | None


def load_settings() -> Settings:
    """读取并检查配置。缺少 API Key 时直接报错，避免跑到一半才失败。"""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or api_key == "sk-your-key-here":
        raise SystemExit(
            "缺少 OPENAI_API_KEY。请复制 .env.example 为 .env，填入密钥后再运行。"
        )

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
    base_url = os.getenv("OPENAI_BASE_URL", "").strip() or None
    return Settings(api_key=api_key, model=model, base_url=base_url)
