# Agent 从零到一

用 Python + OpenAI API，不依赖框架，一步步手写单智能体（single agent）。

## 课程目录

| 课 | 主题 | 代码 |
|---|---|---|
| 1 | 最小 agent：function calling + 工具调用循环 | [lesson01_minimal_agent](lesson01_minimal_agent/) |
| 2 | 迷你编程助手：读写文件、执行命令 | 待更新 |
| 3 | 可靠性：工具设计、错误处理、停止条件、人工确认 | 待更新 |
| 4 | Plan-and-Execute：先规划再执行 | 待更新 |
| 5 | 反思循环：用测试结果做评估 | 待更新 |
| 6 | 上下文与记忆：压缩、长期记忆、RAG | 待更新 |
| 7 | 用 LangGraph 重写，对比手写版本 | 待更新 |

## 运行

```bash
pip install -r requirements.txt
export OPENAI_API_KEY=你的key      # Windows PowerShell: $env:OPENAI_API_KEY="你的key"
python lesson01_minimal_agent/agent.py
```
