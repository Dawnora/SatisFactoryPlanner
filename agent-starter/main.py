"""命令行入口。

用法：
  python main.py --check-tools
  python main.py "请计算 (12 + 8) * 3"
  python main.py
"""

from __future__ import annotations

import argparse
import sys

from agent_app.agent import ask, build_agent
from agent_app.config import load_settings
from agent_app.tools.calculator import calculate_expression
from agent_app.tools.weather import fetch_weather


def print_trace(messages: list) -> None:
    """打印 agent 的中间步骤，方便对照“模型决定调用工具”这件事。"""
    print("\n--- 运行过程 ---")
    for message in messages:
        role = getattr(message, "type", message.__class__.__name__)
        tool_calls = getattr(message, "tool_calls", None) or []
        if tool_calls:
            for call in tool_calls:
                print(f"[模型决定调用工具] {call.get('name')}({call.get('args')})")
            continue
        if role == "tool":
            print(f"[工具返回] {message.content}")
            continue
        if role == "ai" and message.content:
            print(f"[最终回答] {message.content}")
        elif role == "human":
            print(f"[用户] {message.content}")
    print("--- 结束 ---\n")


def final_answer(messages: list) -> str:
    for message in reversed(messages):
        if getattr(message, "type", "") == "ai" and message.content:
            return str(message.content)
    return "没有得到最终回答。"


def run_check_tools() -> int:
    """不调用大模型，只检查两个自定义工具本身能不能工作。"""
    print("检查计算器：", calculate_expression("(12 + 8) * 3"))
    print("检查天气：", fetch_weather("北京"))
    return 0


def run_once(agent, question: str) -> None:
    result = ask(agent, question)
    messages = result["messages"]
    print_trace(messages)
    print(final_answer(messages))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="最小可运行的工具调用 agent")
    parser.add_argument("question", nargs="?", help="要问 agent 的问题。省略则进入交互模式。")
    parser.add_argument(
        "--check-tools",
        action="store_true",
        help="只测试自定义工具，不调用大模型，也不需要 API Key。",
    )
    args = parser.parse_args(argv)

    if args.check_tools:
        return run_check_tools()

    settings = load_settings()
    agent = build_agent(settings)

    if args.question:
        run_once(agent, args.question)
        return 0

    print("已启动。输入问题后回车；输入 exit 或 quit 结束。")
    while True:
        try:
            question = input("你：").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not question:
            continue
        if question.lower() in {"exit", "quit"}:
            return 0
        run_once(agent, question)


if __name__ == "__main__":
    sys.exit(main())
