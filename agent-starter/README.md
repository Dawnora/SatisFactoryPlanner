# John 的最小 AI Agent 入门项目

这是一个能跑起来的 Python agent。你用自然语言提问，模型会自己判断要不要调用自定义工具，再根据工具结果回答。

当前有两个工具：

- `calculate`：计算算术表达式
- `get_weather`：查询某个城市的当前天气

模型走 OpenAI 兼容接口。官方 OpenAI 可以直接用；其他兼容服务只要改 `.env` 里的地址和模型名。

这个目录是独立的入门项目，和仓库里原来的幸福工厂规划说明互不影响。

## 怎么运行

需要 Python 3.10 或更高版本。下面的命令都在 `agent-starter` 目录里执行。

```bash
cd agent-starter
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

然后编辑 `.env`，填入 `OPENAI_API_KEY`。如果用的不是官方 OpenAI，再填写 `OPENAI_BASE_URL` 和 `OPENAI_MODEL`。

先不调用大模型，确认工具本身能工作：

```bash
python main.py --check-tools
```

再让 agent 真正跑起来：

```bash
python main.py "请计算 (12 + 8) * 3，并告诉我北京现在的天气"
```

不带问题则进入交互模式：

```bash
python main.py
```

输入 `exit` 结束。

只检查计算器逻辑、不访问网络时：

```bash
python -m unittest discover -s tests
```

## 第一步看哪段代码

先看 `agent_app/agent.py` 里的 `build_agent()`。

这一处把三样东西接在一起：

1. 模型：`build_model()`
2. 工具：`TOOLS`
3. 提示词：`SYSTEM_PROMPT`

看懂这三样分别从哪个文件来，后面加工具、改 prompt 就有地方下手。

然后按这个顺序看：

1. `main.py`：程序从哪里启动，问题怎么交进去，工具调用过程怎么打印出来。
2. `agent_app/prompt.py`：模型被要求在什么情况下必须调用工具。
3. `agent_app/tools/calculator.py`：一个自定义工具具体长什么样。
4. `agent_app/tools/__init__.py`：新工具要登记到哪里。

## 每一步在做什么

一次提问的路径是：

1. `main.py` 读到你的问题。
2. `agent_app/config.py` 从 `.env` 读出 API Key、模型名和接口地址。
3. `agent_app/agent.py` 创建模型，并调用 `create_agent()` 组装 agent。
4. LangChain 把系统提示词、用户问题和工具说明一起交给模型。
5. 模型如果判断需要计算或查天气，就返回“调用某个工具，参数是什么”。它自己不算数，也不自己上网查天气。
6. LangChain 执行对应的 Python 函数，把返回值再交给模型。
7. 模型根据工具结果写出最终中文回答。`main.py` 会把第 5、6、7 步打印出来。

如果问题不需要工具，模型会直接回答，中间不会出现工具调用。

## 核心概念对应哪段代码

| 概念 | 它是什么 | 对应代码 |
| --- | --- | --- |
| 模型 Model | 理解问题、决定要不要调用工具、组织最终回答 | `agent_app/agent.py` 的 `build_model()` |
| 提示词 Prompt | 规定助手角色，以及何时必须用工具 | `agent_app/prompt.py` 的 `SYSTEM_PROMPT` |
| 工具 Tool | 模型能调用、但由你的 Python 代码真正执行的函数 | `agent_app/tools/calculator.py`、`agent_app/tools/weather.py` |
| 工具说明 | 函数名、参数和文档字符串。模型靠这些决定怎么调用 | 每个 `@tool` 函数上面的 docstring |
| Agent 循环 | 思考、调用工具、读取结果、再回答 | `agent_app/agent.py` 的 `create_agent()` |
| 配置 | 密钥和模型名，不写死在代码里 | `agent_app/config.py` 和 `.env` |
| 入口 | 接收问题并打印过程 | `main.py` |

## 以后怎么加工具

以新增一个“查询当前时间”的工具为例：

1. 新建 `agent_app/tools/clock.py`。
2. 写一个函数，加上 `@tool`，并写清楚 docstring，告诉模型什么时候该用它。
3. 打开 `agent_app/tools/__init__.py`，导入这个函数，并放进 `TOOLS`。
4. 如果希望模型在某种问题里必须用它，再改 `agent_app/prompt.py`。

`agent.py` 不用改，因为它只使用 `TOOLS` 这个列表。

## 以后怎么改 prompt

只改 `agent_app/prompt.py`。

适合放在这里的内容：回答语言、语气、必须调用工具的情况、禁止编造的内容。不要把 API Key 或具体计算逻辑写进 prompt。计算和查天气仍然由工具代码负责。

## 目录

```text
agent-starter/
  main.py                      命令行入口
  requirements.txt             依赖
  .env.example                 配置模板
  agent_app/
    config.py                  读取 .env
    prompt.py                  系统提示词，改这里
    agent.py                   组装模型、工具和提示词
    tools/
      __init__.py              工具登记表，加工具改这里
      calculator.py            计算器工具
      weather.py               天气工具
  tests/
    test_tools.py              不调用大模型的工具测试
```
