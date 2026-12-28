"""组装 agent。

核心概念对应关系：
- 模型（model）：负责理解问题和决定下一步。见 build_model()。
- 工具（tools）：模型可以调用的外部能力。见 agent_app/tools/。
- 提示词（prompt）：规定角色和工具使用规则。见 agent_app/prompt.py。
- Agent 循环：模型思考 -> 调用工具 -> 看到工具结果 -> 再思考，直到给出最终回答。
  LangChain 的 create_agent() 负责这个循环。
"""

from __future__ import annotations

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from agent_app.config import Settings
from agent_app.prompt import SYSTEM_PROMPT
from agent_app.tools import TOOLS


def build_model(settings: Settings) -> ChatOpenAI:
    """创建 OpenAI 兼容的聊天模型。

    base_url 为空时走官方 OpenAI；填了就可以接到其他兼容服务。
    """
    kwargs = {
        "model": settings.model,
        "api_key": settings.api_key,
        "temperature": 0,
    }
    if settings.base_url:
        kwargs["base_url"] = settings.base_url
    return ChatOpenAI(**kwargs)


def build_agent(settings: Settings):
    """把模型、工具和提示词组装成一个可调用的 agent。"""
    return create_agent(
        model=build_model(settings),
        tools=TOOLS,
        system_prompt=SYSTEM_PROMPT,
    )


def ask(agent, question: str) -> dict:
    """向 agent 提一个问题，返回完整消息记录，方便打印中间的工具调用。"""
    return agent.invoke({"messages": [{"role": "user", "content": question}]})
