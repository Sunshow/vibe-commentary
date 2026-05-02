# AGENTS.md — Vibe Commentary

> AI agent 操作指引：本项目的作用、结构、运行方式和开发约定。

## 项目概述

一个 TTS 语音解说服务，让 AI agent 在工作时通过语音播报当前正在做什么。
类比足球比赛解说——你不用盯着屏幕看，听声音就知道 agent 在干嘛。

## 架构

```
Droid (PostToolUse Hook)
  │  stdin JSON {tool_name, tool_input}
  ▼
.factory/hooks/send_event.py  ← 脚本，转成中文描述
  │  POST /events
  ▼
vibe_commentary (FastAPI)
  │  event_to_commentary()
  ▼
edge-tts (TTS 合成) → 系统播放器 (afplay/ffplay)
```

## 项目结构

```
vibe-commentary/
├── pyproject.toml              # 项目配置与依赖
├── .env.example                # 环境变量模板
├── .factory/
│   ├── settings.json           # Droid hooks 配置 (PostToolUse → send_event.py)
│   └── hooks/
│       └── send_event.py       # Hook 脚本，将 tool call 转为事件 POST
└── src/vibe_commentary/
    ├── server.py               # FastAPI 主入口，/events 端点
    ├── models.py               # Event Pydantic 模型
    ├── config.py               # 环境变量读取
    └── tts.py                  # edge-tts 合成 + 跨平台音频播放
```

## 运行方式

```bash
# 1. 安装依赖
pip install fastapi uvicorn edge-tts pydantic python-dotenv

# 2. 启动服务
PYTHONPATH=src python3 -m vibe_commentary.server
# 服务运行在 http://127.0.0.1:8765

# 3. Droid 重启会话后，hooks 自动生效
# 每次工具调用后自动 POST 到 /events，触发 TTS 播报
```

## API

| 端点 | 方法 | 说明 |
|------|------|------|
| `/events` | POST | 接收事件，触发 TTS 播报 |
| `/health` | GET | 健康检查 |

### Event Schema

```json
{
  "type": "tool_call | thinking | output | error | system",
  "content": "读取了 src/main.py"
}
```

## Hooks 机制

`.factory/settings.json` 注册了 `PostToolUse` hook，matcher 为 `*` 匹配所有工具。
Droid 每次工具调用完成后，通过 stdin 传入 JSON 给 `send_event.py`。
脚本提取 tool_name 和关键参数，转成中文描述，POST 到本地 commentary 服务。

- 超时 1 秒，失败不阻塞 Droid
- 服务未启动时静默跳过
- 脚本用纯标准库（无需安装依赖），保证 hook 环境兼容

## 事件类型映射

| Droid Tool | 中文描述示例 |
|-----------|------------|
| Read | "读取了 src/main.py" |
| Create | "创建了新文件 config.py" |
| Edit | "编辑了 server.py" |
| Execute | "执行命令：pytest tests/ -v" |
| Grep | "搜索代码：def main" |
| Glob | "寻找文件：*.py" |
| LS | "列出目录：src/" |
| WebSearch | "上网搜索：python asyncio" |
| FetchUrl | "抓取网页：https://..." |
| Task | "启动子任务：code review" |
| TodoWrite | "更新了任务清单" |

## 开发约定

- Python >= 3.9，不使用 3.10+ 语法（`str | None` → `Optional[str]`）
- hook 脚本只用标准库，不引入额外依赖
- TTS 默认用 edge-tts（免费，中文效果好）
- 音频播放 macOS 用 afplay，Linux 优先 ffplay 后 aplay
- 服务端 port 默认 8765，可通过 VIBE_PORT 环境变量配置
