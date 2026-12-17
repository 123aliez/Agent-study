"""
第 1 课：手写最小 agent（Python + OpenAI Chat Completions API，不用任何框架）

运行前：
    pip install openai
    export OPENAI_API_KEY=你的key
    python lesson1_agent.py

试试这几句，对比"纯聊天"和"调用工具"：
    你好，讲个笑话          -> 不调用工具，一轮就结束
    现在几点？              -> 调用 get_current_time
    (123+456)*789 等于多少  -> 调用 calculate
    /history               -> 打印完整 messages，看看模型每次到底收到了什么
"""

import datetime
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # 从项目根目录的 .env 读取配置，放进环境变量（已 export 的同名变量优先）
client = OpenAI()  # 自动读取环境变量 OPENAI_API_KEY 和 OPENAI_BASE_URL
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")  # 在 .env 里改 OPENAI_MODEL；没设置时默认 gpt-4o-mini
# 思考深度：只有推理模型（gpt-5 系列、o 系列）支持；普通模型（gpt-4o / gpt-4.1）传了会报错，所以留空就不传
REASONING_EFFORT = os.getenv("OPENAI_REASONING_EFFORT", "").strip()


# ---------- 1. 工具：就是普通的 Python 函数 ----------

def get_current_time() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def calculate(expression: str) -> str:
    # 教学用：只放行数字和运算符，防止 eval 执行任意代码
    if not set(expression) <= set("0123456789+-*/(). "):
        return "错误：表达式包含不允许的字符"
    return str(eval(expression))


TOOL_FUNCS = {"get_current_time": get_current_time, "calculate": calculate}


# ---------- 2. 工具说明书：告诉模型"有哪些工具、参数长什么样" ----------
# 模型看不到你的 Python 代码，只能看到这里的 name / description / parameters。
# description 写得好不好，直接决定模型会不会在正确的时机调用它。

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "获取当前的本地日期和时间。用户问现在几点、今天几号时使用。",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "计算一个数学表达式，只支持 + - * / 和括号。需要精确计算时使用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string", "description": "例如 (1+2)*3"}
                },
                "required": ["expression"],
            },
        },
    },
]


# ---------- 3. 内层循环：一次用户提问 -> 可能多轮"模型 <-> 工具" ----------

def run_agent_turn(messages: list, max_steps: int = 10) -> str:
    for step in range(max_steps):
        # 每次都把【完整的】messages 发过去——模型本身不记得任何东西
        params = {"model": MODEL, "messages": messages, "tools": TOOLS}  # tool_choice 默认 "auto"：模型自己决定用不用
        if REASONING_EFFORT:
            params["reasoning_effort"] = REASONING_EFFORT
        resp = client.chat.completions.create(**params)
        msg = resp.choices[0].message

        # 把模型这次的回复记进历史（包括它"想调用哪些工具"）
        assistant_msg = {"role": "assistant", "content": msg.content}
        if msg.tool_calls:
            assistant_msg["tool_calls"] = [
                {
                    "id": c.id,
                    "type": "function",
                    "function": {"name": c.function.name, "arguments": c.function.arguments},
                }
                for c in msg.tool_calls
            ]
        messages.append(assistant_msg)

        # 没有工具调用 = 模型认为可以直接回答了 -> 本轮结束（纯聊天就是走这里）
        if not msg.tool_calls:
            return msg.content

        # 有工具调用：由【我们的程序】执行，再把结果交回模型
        for call in msg.tool_calls:
            name = call.function.name
            try:
                args = json.loads(call.function.arguments or "{}")
                result = TOOL_FUNCS[name](**args)
            except Exception as e:  # 出错也要回报给模型，让它自己决定怎么补救
                result = f"错误：{type(e).__name__}: {e}"
            print(f"  [第{step + 1}步 工具调用] {name}({call.function.arguments}) -> {result}")
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": str(result)}
            )
        # 回到 for 循环顶部，带着工具结果再问一次模型

    return "（达到最大步数，强制停止）"


# ---------- 4. 外层循环：多轮对话，messages 一直累积 ----------

def main():
    messages = [
        {
            "role": "system",
            "content": "你是一个友好的助手。需要知道时间或做精确计算时使用工具；闲聊直接回答。",
        }
    ]
    while True:
        user = input("\n你：").strip()
        if user in ("exit", "quit"):
            break
        if user == "/history":
            print(json.dumps(messages, ensure_ascii=False, indent=2))
            continue
        messages.append({"role": "user", "content": user})
        print("助手：" + run_agent_turn(messages))


if __name__ == "__main__":
    main()
