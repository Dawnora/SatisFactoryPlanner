"""计算器工具。

核心概念：工具 = 一个普通 Python 函数 + 给模型看的说明。
模型不会自己执行这段代码。它只决定“要不要调用、传什么参数”，真正计算发生在这里。
"""

from __future__ import annotations

import ast
import operator

from langchain.tools import tool

# 只允许这些运算，避免执行任意 Python 代码。
_BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("指数的绝对值不能超过 10")
        return _BINARY_OPS[type(node.op)](left, right)
    raise ValueError("只支持数字和 + - * / // % ** 以及括号")


def calculate_expression(expression: str) -> str:
    """计算一个算术表达式，返回可读的结果字符串。"""
    text = expression.strip()
    if not text:
        return "计算失败：表达式是空的。"
    if len(text) > 100:
        return "计算失败：表达式太长。"

    try:
        tree = ast.parse(text, mode="eval")
        result = _eval_node(tree)
    except ZeroDivisionError:
        return "计算失败：不能除以 0。"
    except (SyntaxError, ValueError, TypeError, OverflowError) as exc:
        return f"计算失败：{exc}"

    if isinstance(result, float) and result.is_integer():
        result = int(result)
    return f"{text} = {result}"


@tool
def calculate(expression: str) -> str:
    """计算一个算术表达式。

    参数 expression 只能包含数字、小数点、括号，以及 + - * / // % **。
    例如：(3 + 5) * 2、2 ** 8、17 % 5。
    用户问加减乘除、括号运算或乘方时，使用这个工具。
    """
    return calculate_expression(expression)
