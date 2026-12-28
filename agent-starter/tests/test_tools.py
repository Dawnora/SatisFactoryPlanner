"""不依赖大模型的工具测试。运行：python -m unittest discover -s tests"""

import unittest

from agent_app.tools.calculator import calculate_expression


class CalculatorTests(unittest.TestCase):
    def test_basic_expression(self):
        self.assertEqual(calculate_expression("(12 + 8) * 3"), "(12 + 8) * 3 = 60")

    def test_rejects_python_code(self):
        result = calculate_expression("__import__('os').system('echo hi')")
        self.assertTrue(result.startswith("计算失败"))

    def test_division_by_zero(self):
        self.assertEqual(calculate_expression("1 / 0"), "计算失败：不能除以 0。")


if __name__ == "__main__":
    unittest.main()
