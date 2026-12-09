# 🧭 AI 智行 · 多智能体智能旅行规划师（加强版）

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![Vue 3](https://img.shields.io/badge/Vue-3.5-4FC08D?logo=vuedotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5.x-3178C6?logo=typescript&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Local%20Storage-003B57?logo=sqlite&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-Amap%20Server-blueviolet)

基于 **HelloAgents 多智能体框架 + MCP（Model Context Protocol）+ FastAPI + Vue 3** 构建的全栈 AI 旅行规划系统。  
系统通过 **5 位专业 Agent 分工协作**，并发检索真实景点、实时天气与酒店数据，自动规划不走回头路的每日路线与预算，并支持**流式进度推送、自然语言对话微调、高德实景图直连、分天彩色地图可视化、SQLite 历史档案管理与一键导出 Markdown 路书**。

---

## ✨ 核心创新与升级亮点

相比传统的单轮串行 Demo 版本，本项目在**性能、交互体验、工程架构与视觉设计**上进行了 5 大核心升级：

### 1. ⚡ 异步并发采集 + SSE 实时流式进度推送
- **痛点解决**：传统多智能体串行调用景点、天气、酒店工具耗时较长，前端只能干等转圈。
- **技术实现**：后端基于 `asyncio.to_thread` 与 `asyncio.as_completed` 将景点、天气、酒店 3 个采集 Agent **并发执行**，整体耗时降低 2~3 倍；同时通过 **SSE（Server-Sent Events）** 实时向前端推送每个 Agent 的完成进度与动态日志。

### 2. 💬 对话式行程微调（Refiner Agent）
- **痛点解决**：生成行程后若不满意，传统方案只能全部重新生成或手动逐条删改。
- **技术实现**：引入第 5 位专家 **Refiner Agent（行程微调专家）**，在结果页集成右侧 AI 对话面板。用户输入自然语言指令（如“第 2 天太赶了，改轻松一点”“总预算压到 2000 以内”“晚餐换成地道本地菜”），系统即可**局部更新行程 JSON、自动重算各项预算，并实时刷新高德地图与 SQLite 档案**。

### 3. 🖼️ 国内直连秒开的高德 POI 实景图
- **痛点解决**：使用国外图库（如 Unsplash）存在国内访问超时、免费配额限流（50次/小时）以及中文景点匹配度低的问题。
- **技术实现**：后端直接接入高德 Web 服务 POI 详情检索接口（`extensions="all"`），毫秒级获取国内景点真实实景图；前端采用**非阻塞并行加载**，彻底避免图片请求阻塞地图初始化。

### 4. 💾 SQLite 历史行程持久化 + 一键导出 Markdown 路书
- **痛点解决**：仅依赖浏览器 `sessionStorage` 存储，关闭或刷新页面后行程即丢失。
- **技术实现**：采用 **Repository 模式** 封装轻量级 SQLite 持久化层，生成的行程自动入库、微调后自动更新，支持首页历史档案回看、按 ID 路由直达（`/result/:id`）、防误删确认，并支持一键导出离线 Markdown 路书。

### 5. 🎨 现代化组件化前端与工程健壮性优化
- **高颜值 UI**：毛玻璃导航栏、渐变卡片、预算统计看板、横向天气胶囊、快捷微调指令芯片。
- **分天彩色路线地图**：将高德地图抽离为独立组件 `MapPanel.vue`，原生支持高德 JS API 2.0 **安全密钥（`securityJsCode`）**、按天筛选高亮、不同天多色路线折线与景点详情弹窗。
- **无状态 Agent 隔离**：底层复用单例 `LLM` 与 `MCPTool`，但每次请求动态创建轻量 `SimpleAgent` 实例，彻底杜绝多用户/多轮请求之间的历史上下文污染；同时在 `uvx` 启动参数中锁定 `pydantic<2.11`，解决 `amap-mcp-server` 依赖兼容问题。

---

## 🏗️ 系统架构与数据流

```mermaid
flowchart LR
    subgraph Frontend["前端 Vue 3 + TypeScript"]
        Home["Home.vue\n表单 / SSE进度 / 历史档案"]
        Result["Result.vue\n行程卡片 / 预算 / 实景图"]
        Map["MapPanel.vue\n高德地图2.0分天路线"]
        Chat["ChatRefiner.vue\nAI对话式微调面板"]
    end

    subgraph API["后端 FastAPI 路由层"]
        TripAPI["routes/trip.py\nSSE规划 / 微调 / 历史CRUD"]
        PoiAPI["routes/poi.py\n高德实景图接口"]
    end

    subgraph Agents["多智能体编排引擎 planner.py"]
        direction TB
        A1["景点搜索专家"]
        A2["天气查询专家"]
        A3["酒店推荐专家"]
        A4["行程规划专家"]
        A5["行程微调专家"]
        A1 & A2 & A3 -->|asyncio并发汇总| A4
    end

    subgraph Services["底层服务与持久化"]
        LLM["llm_service.py\nLLM客户端单例"]
        AMAP["amap_service.py\n高德MCP + POI实景图"]
        DB["trip_repo.py + SQLite\ndata/trips.db"]
    end

    Home -->|POST SSE流| TripAPI
    Chat -->|POST 微调| TripAPI
    Result -->|GET 实景图| PoiAPI
    TripAPI --> Agents
    TripAPI --> DB
    PoiAPI --> AMAP
    Agents --> LLM
    Agents --> AMAP
    Agents -->|自动入库/更新| DB
```

---

## 📁 项目目录结构

```text
智能旅行助手加强版本/
├── backend/                          # Python FastAPI 后端
│   ├── app/
│   │   ├── config.py                 # Pydantic Settings 配置管理
│   │   ├── database.py               # SQLite 连接与自动建表
│   │   ├── models/
│   │   │   └── schemas.py            # 前后端统一数据契约（规划/微调/历史摘要）
│   │   ├── services/
│   │   │   ├── llm_service.py        # 大模型客户端单例封装
│   │   │   ├── amap_service.py       # 高德 MCP 工具单例 + 高德 POI 实景图
│   │   │   └── trip_repo.py          # SQLite 历史行程 Repository（CRUD）
│   │   ├── agents/
│   │   │   ├── prompts.py            # 5 位专业 Agent 的 System Prompts
│   │   │   └── planner.py            # 并发采集 + SSE 进度生成器 + 对话微调引擎
│   │   └── api/
│   │       ├── main.py               # FastAPI 入口、lifespan 建表、CORS、路由挂载
│   │       └── routes/
│   │           ├── trip.py           # 行程规划(SSE)、微调、历史记录接口
│   │           └── poi.py            # 景点实景图查询接口
│   ├── data/                         # 运行后自动生成 trips.db（已忽略不提交）
│   ├── .env                          # 后端环境变量（切勿上传至 GitHub）
│   ├── requirements.txt              # Python 依赖清单
│   └── run.py                        # 后端启动脚本
├── frontend/                         # Vue 3 + TypeScript + Vite 前端
│   ├── src/
│   │   ├── types/index.ts            # TypeScript 数据类型定义
│   │   ├── services/api.ts           # Fetch SSE 流式读取 + Axios 请求封装
│   │   ├── router/index.ts           # 路由配置（/ 与 /result/:id）
│   │   ├── components/
│   │   │   ├── MapPanel.vue          # 高德地图组件（分天配色路线 + 安全密钥）
│   │   │   └── ChatRefiner.vue       # AI 对话式行程微调组件
│   │   ├── views/
│   │   │   ├── Home.vue              # 首页（表单 + 实时进度条 + 历史行程栏）
│   │   │   └── Result.vue            # 结果页（行程卡片 + 预算天气 + 路书导出）
│   │   ├── App.vue                   # 全局导航栏与页面框架
│   │   ├── main.ts                   # Vue 应用挂载入口
│   │   └── env.d.ts                  # Vite 环境变量类型声明
│   ├── .env                          # 前端环境变量（切勿上传至 GitHub）
│   ├── vite.config.ts                # Vite 路径别名与端口配置
│   └── package.json                  # 前端依赖与脚本
└── README.md                         # 项目说明文档
```

---

## 🛠️ 技术栈

| 层级 | 技术选型 | 说明 |
| :--- | :--- | :--- |
| **前端框架** | Vue 3 + TypeScript + Vite | 组合式 API、强类型约束、极速热更新 |
| **UI 与地图** | Ant Design Vue 4 + 高德地图 JS API 2.0 | 现代组件库 + 分天路线可视化 |
| **后端框架** | FastAPI + Uvicorn + `sse-starlette` | 高性能异步接口与 SSE 实时推送 |
| **智能体引擎** | HelloAgents (`SimpleAgent`) + MCP (`amap-mcp-server`) | 多智能体分工协作与高德工具调用 |
| **大语言模型** | 兼容 OpenAI 协议（DeepSeek / OpenAI / 通义千问等） | 通过环境变量灵活切换 |
| **数据存储** | SQLite (`sqlite3`) | 零外部数据库依赖，开箱即用 |

---

## 🚀 快速开始

### 1. 环境准备
- **Python 3.10+**
- **Node.js 18+**
- **uv**（用于运行 `uvx amap-mcp-server`，安装方式：`pip install uv`）
- **API 密钥**：
  - 大模型 API Key（如 DeepSeek / OpenAI）
  - 高德开放平台申请两个 Key：
    - **Web 服务 Key**（用于后端 MCP 工具与 POI 实景图查询）
    - **Web 端（JS API）Key + 安全密钥**（用于前端地图渲染）

### 2. 启动后端

```bash
cd backend

# 1. 安装依赖（建议使用虚拟环境或 conda 环境）
pip install -r requirements.txt
pip install sse-starlette

# 2. 创建并配置 backend/.env（参考下方模板）

# 3. 启动后端服务
python run.py
```

`backend/.env` 配置示例：
```env
# LLM 配置
LLM_MODEL_ID=deepseek-chat
LLM_API_KEY=your_llm_api_key
LLM_BASE_URL=https://api.deepseek.com
LLM_TIMEOUT=60

# 高德地图 Web 服务 Key
AMAP_API_KEY=your_amap_web_service_key

# 服务器与数据库配置
HOST=0.0.0.0
PORT=8000
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
DB_PATH=data/trips.db
```

启动成功后可访问 Swagger 接口文档：`http://localhost:8000/docs`

### 3. 启动前端

新开一个终端窗口：
```bash
cd frontend

# 1. 安装依赖
npm install

# 2. 创建并配置 frontend/.env（参考下方模板）

# 3. 启动前端开发服务器
npm run dev
```

`frontend/.env` 配置示例：
```env
# 后端 API 地址
VITE_API_BASE_URL=http://localhost:8000

# 高德地图 Web 端 (JS API) Key 与安全密钥
VITE_AMAP_WEB_JS_KEY=your_amap_web_js_key
VITE_AMAP_SECURITY_CODE=your_amap_security_code
```

打开浏览器访问：`http://localhost:5173`

---

## 📡 核心 API 接口一览

| 方法 | 路径 | 功能说明 |
| :--- | :--- | :--- |
| `POST` | `/api/trip/plan/stream` | 多智能体并发规划旅行（SSE 流式推送进度与最终行程，自动存入 SQLite） |
| `POST` | `/api/trip/refine` | 对话式微调已有行程（自动重算预算并同步更新 SQLite） |
| `GET` | `/api/trip/history` | 获取所有历史行程摘要列表（按创建时间倒序） |
| `GET` | `/api/trip/{trip_id}` | 按 ID 获取完整历史行程详情 |
| `DELETE` | `/api/trip/{trip_id}` | 删除指定历史行程记录 |
| `GET` | `/api/poi/photo` | 通过高德 Web 服务获取景点实景图 URL |
| `GET` | `/health` | 后端健康检查 |

---

## 🔧 常见问题排查（FAQ）

1. **Windows 浏览器无法访问 `http://0.0.0.0:8000`？**  
   Windows 浏览器不支持直接访问 `0.0.0.0`，请改用 `http://localhost:8000/docs` 或 `http://127.0.0.1:8000/docs`。
2. **`amap-mcp-server` 报错 `cannot import name 'eval_type_backport'`？**  
   本项目已在 `backend/app/services/amap_service.py` 中内置了 `["uvx", "--with", "pydantic<2.11", "amap-mcp-server"]`，自动规避该依赖冲突。
3. **前端地图显示空白或提示 Key 错误？**  
   请确认 `frontend/.env` 填写的是高德 **「Web端(JS API)」** Key 及对应的安全密钥（不要与后端的「Web服务」Key 混用），修改 `.env` 后需重启 `npm run dev`。

---

## 🙏 致谢

- [Hello-Agents](https://github.com/datawhalechina/Hello-Agents) — 多智能体实战教程与基础框架灵感
- [高德开放平台](https://lbs.amap.com/) — 地图渲染、POI 搜索与天气服务支持
- [amap-mcp-server](https://github.com/sugarforever/amap-mcp-server) — 高德地图 MCP Server 实现

## 📜 License

本项目仅供学习与交流使用，遵循 [MIT License](https://opensource.org/licenses/MIT)。
