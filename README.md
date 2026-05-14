
# 智能早会播报平台 MVP

## 项目简介

这是一个制造管控中心智能早会播报平台 MVP 初始版本。

当前版本能力：

- 自动读取 Mock 数据
- AI 生成早会摘要
- AI 生成播报稿
- 自动生成 PPT
- 自动生成语音
- Web 页面播放

---

## 技术栈

### 前端

- Vue3
- Vite
- TypeScript
- ECharts
- Element Plus

### 后端

- FastAPI
- LangGraph
- PostgreSQL
- Redis

### AI

- MiMo / OpenAI / Qwen
- LangChain
- LangGraph

---

## 项目结构

```text
backend/
frontend/
docs/
```

---

## 后端启动

```bash
cd backend

pip install -r requirements.txt

uvicorn app.main:app --reload
```

---

## 前端启动

```bash
cd frontend

npm install

npm run dev
```

---

## API

### 生成早会

```http
POST /api/meeting/generate
```

### 获取早会详情

```http
GET /api/meeting/{id}
```

### 生成播报

```http
POST /api/broadcast/generate/{meeting_id}
```

---

## MVP 开发目标

第一版重点：

1. Excel / Mock 数据输入
2. AI 摘要生成
3. PPT 自动生成
4. 音频生成
5. Web 播放

不做复杂微服务和多 Agent 自治。

