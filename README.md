# 智能早会播报平台 V1 演示版

这是一个可以本地演示的「制造管控中心智能早会播报平台」V1。

## V1能力
- 读取 Mock 生产数据
- 自动生成早会摘要
- 自动生成 6 页早会内容
- 自动生成逐页播报稿
- 自动生成 PPT 文件
- 自动生成语音文件
- 前端展示早会详情
- 前端支持逐页播报、自动翻页、字幕显示
- 支持接入 OpenAI / 兼容 OpenAI API 的国产模型服务
- 没有配置大模型 API 时，自动使用本地规则生成演示内容

## 后端启动
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
接口文档：http://127.0.0.1:8000/docs

## 前端启动
```bash
cd frontend
npm install
npm run dev
```
打开：http://localhost:5173

## 大模型配置，可选
复制 `backend/.env.example` 为 `backend/.env`，填写：
```bash
LLM_API_KEY=你的key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```
不配置也能演示，系统会走本地规则生成。

## 演示流程
1. 打开前端首页
2. 点击「生成今日早会」
3. 进入早会详情页
4. 查看摘要、PPT 页和播报稿
5. 点击「生成语音」
6. 点击「进入播报」
7. 点击「开始播报」

## Docker 一键启动
```bash
docker compose up --build
```
