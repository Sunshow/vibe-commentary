# Vibe Commentary

> AI agent 实时语音解说 —— 像看球赛一样听你的 agent 写代码

一个轻量 TTS 服务，通过 Droid Hooks 捕获 agent 的工具调用，实时转成中文语音播报。
你不用盯着屏幕，听声音就知道 agent 在读取文件、编辑代码、执行命令。

## 快速开始

```bash
# 1. 安装依赖
pip install fastapi uvicorn edge-tts pydantic python-dotenv

# 2. 启动解说服务
PYTHONPATH=src python3 -m vibe_commentary.server
# 服务启动在 http://127.0.0.1:8765
```

服务启动后，Droid 的 hooks 配置（`.factory/settings.json`）会自动生效——
每次工具调用都会触发语音播报。

## 工作原理

```mermaid
sequenceDiagram
    participant Droid
    participant Hook as send_event.py
    participant Server as Commentary Server
    participant TTS as edge-tts
    participant Speaker as 扬声器

    Droid->>Hook: PostToolUse JSON via stdin
    Hook->>Server: POST /events {type, content}
    Server->>TTS: 中文描述文本
    TTS->>Speaker: 合成语音 → 播放
```

## API

### POST /events

接收 agent 事件并播报。

```bash
curl -X POST http://127.0.0.1:8765/events \
  -H "Content-Type: application/json" \
  -d '{"type":"tool_call","content":"读取了 src/main.py"}'
```

### GET /health

```bash
curl http://127.0.0.1:8765/health
# {"status":"ok"}
```

## 配置

通过环境变量配置（可选，有默认值）：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `VIBE_TTS_VOICE` | `zh-CN-YunyangNeural` | edge-tts 语音（男声新闻风格） |
| `VIBE_HOST` | `127.0.0.1` | 服务监听地址 |
| `VIBE_PORT` | `8765` | 服务端口 |

可选 edge-tts 中文语音：
- `zh-CN-YunxiNeural` — 男声，活力激昂
- `zh-CN-YunyangNeural` — 男声，新闻播报
- `zh-CN-XiaoxiaoNeural` — 女声，温柔亲切
- `zh-CN-YunjianNeural` — 男声，沉稳老练

## 项目结构

```
vibe-commentary/
├── pyproject.toml
├── .env.example
├── AGENTS.md                   # AI agent 操作指引
├── .factory/
│   ├── settings.json           # Droid hooks 配置
│   └── hooks/send_event.py     # Hook 脚本
└── src/vibe_commentary/
    ├── server.py               # FastAPI 主入口
    ├── models.py               # 数据模型
    ├── config.py               # 配置
    └── tts.py                  # TTS 引擎
```

## 许可证

MIT
