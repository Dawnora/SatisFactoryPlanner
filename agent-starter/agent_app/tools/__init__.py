"""把所有自定义工具集中导出。

以后新增工具：
1. 在这个目录新建一个 Python 文件，用 @tool 写好函数。
2. 在下面的 TOOLS 列表里加上它。
agent.py 只从这里取工具，不用改 agent 的组装逻辑。
"""

from agent_app.tools.calculator import calculate
from agent_app.tools.weather import get_weather

TOOLS = [
    calculate,
    get_weather,
]
