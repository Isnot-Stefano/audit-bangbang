古早vibe coding实验品，留做一个记录
# 审计小梆梆 (Audit BangBang)

> 审计师的"贾维斯" - 试试看【梆梆不梆梆】

## 项目简介

审计小梆梆是一款专为追求极致效率的四大（Big 4）及大型内资所审计师打造的智能审计工具。

## 核心功能

- **极速净水机 (Smart ETL)** - 智能数据清洗与标准化
- **自动生产线 (Auto-Workpaper)** - 底稿自动生成
- **AI 复核官 (Reviewer)** - 智能底稿复核
- **审计百宝箱 (Consultant)** - 准则问答与文案生成

## 技术栈

### 前端
- Next.js 14 (App Router)
- Tailwind CSS
- Shadcn UI
- Lucide Icons

### 后端
- FastAPI (Python)
- Pandas / Openpyxl
- LangChain

### AI
- 支持 OpenAI / DeepSeek / 私有化模型
- 可配置 API Base

### 数据库
- SQLite (Local-first)
- ChromaDB (Vector DB for RAG)

## 快速开始

### 后端启动
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 前端启动
```bash
cd frontend
npm install
npm run dev
```

## 项目结构

```
audit-bangbang/
├── frontend/          # Next.js 前端
│   ├── app/           # App Router 页面
│   ├── components/    # UI 组件
│   └── lib/           # 工具函数
├── backend/           # FastAPI 后端
│   ├── api/           # API 路由
│   ├── services/      # 业务逻辑
│   ├── models/        # 数据模型
│   └── core/          # 核心配置
└── templates/         # 底稿模板存储
```

## 设计规范

- **Primary**: #0F172A (Slate 900)
- **Accent**: #2563EB (Blue 600)
- **Success**: #059669 (Emerald 600)

---

Made with Professional Minimalism
