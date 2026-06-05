# 🏆 研发效能统计系统

大厂内部研发团队效能统计全栈系统，实时统计代码贡献、Bug率、任务完成情况，支持自定义绩效权重。

## 技术栈

- **前端**: React 18 + Vite + Ant Design 5 + React Router
- **后端**: Python FastAPI + SQLAlchemy 2.0
- **数据库**: PostgreSQL
- **数据集成**: GitLab Webhook + Jira Webhook + SonarQube Webhook

## 功能特性

### 核心功能
- 📊 **团队卷王看板** (`/dashboard/efficiency`)
  - 展示每位成员的代码贡献行数、提交次数
  - 统计 Bug 率、解决 Bug 数、完成故事点
  - 综合得分排名，支持按时间范围筛选
  - 前三名金银铜牌奖励展示

- ⚙️ **权重配置** (`/settings/weights`)
  - 可调整各项指标的权重（如：改完一个 Bug 积 5 分）
  - 支持批量更新权重
  - 保存后实时重新计算全员排名
  - 可一键重置为默认权重

### Webhook 集成
- **GitLab Webhook**: 实时接收代码提交记录
- **Jira Webhook**: 同步任务卡片状态变更
- **SonarQube Webhook**: 接收代码扫描 Bug 信息

## 项目结构

```
cb3/
├── backend/                 # 后端 FastAPI 服务
│   ├── app/
│   │   ├── api/             # API 路由
│   │   │   ├── efficiency.py   # 效能计算接口
│   │   │   ├── weights.py      # 权重配置接口
│   │   │   └── webhooks.py     # Webhook 接收接口
│   │   ├── models/          # SQLAlchemy 数据模型
│   │   ├── schemas/         # Pydantic 数据结构
│   │   ├── core/            # 核心配置（数据库、设置）
│   │   └── services/        # 业务服务
│   ├── main.py              # FastAPI 入口
│   ├── init_data.py         # 模拟数据初始化脚本
│   ├── requirements.txt     # Python 依赖
│   └── .env.example         # 环境变量示例
│
├── frontend/                # 前端 React 应用
│   ├── src/
│   │   ├── pages/           # 页面组件
│   │   │   ├── EfficiencyDashboard.jsx  # 效能看板
│   │   │   └── WeightConfig.jsx         # 权重配置
│   │   ├── api/             # API 调用封装
│   │   ├── App.jsx          # 主应用组件
│   │   └── main.jsx         # 入口文件
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

## 快速开始

### 前置要求

- Python 3.10+
- Node.js 18+
- PostgreSQL 13+

### 1. 数据库准备

创建 PostgreSQL 数据库：

```sql
CREATE DATABASE efficiency_db;
CREATE USER postgres WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE efficiency_db TO postgres;
```

### 2. 后端启动

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 复制环境变量配置
cp .env.example .env
# 编辑 .env 文件配置数据库连接

# 初始化模拟数据（可选，用于演示）
python init_data.py

# 启动服务
python main.py
```

后端服务将在 `http://localhost:8000` 启动

API 文档: `http://localhost:8000/docs`

### 3. 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将在 `http://localhost:3000` 启动

### 4. 访问系统

打开浏览器访问: `http://localhost:3000`

- 效能看板: `http://localhost:3000/dashboard/efficiency`
- 权重配置: `http://localhost:3000/settings/weights`

## Webhook 配置

### GitLab Webhook

URL: `POST http://your-domain/api/webhooks/gitlab`

- 触发事件: Push events
- Secret Token: 与 `.env` 中 `GITLAB_WEBHOOK_TOKEN` 一致

### Jira Webhook

URL: `POST http://your-domain/api/webhooks/jira`

- 触发事件: Issue created, Issue updated

### SonarQube Webhook

URL: `POST http://your-domain/api/webhooks/sonarqube`

- 触发事件: Project Analysis

## 默认权重配置

| 指标 | 默认权重 | 说明 |
|------|----------|------|
| 新增代码行数 | 0.1 分/行 | 每新增一行代码得分 |
| 删除代码行数 | 0.05 分/行 | 每删除一行代码得分 |
| 提交次数 | 2.0 分/次 | 每次提交得分 |
| 解决 Bug 数 | 5.0 分/个 | 每解决一个 Bug 得分 |
| 引入 Bug 惩罚 | -3.0 分/个 | 每引入一个 Bug 扣分 |
| 完成故事点 | 3.0 分/点 | 每完成一个故事点得分 |

## 计算公式

```
综合得分 = 
  新增代码行数 × 新增行数权重
  + 删除代码行数 × 删除行数权重  
  + 提交次数 × 提交权重
  + 解决 Bug 数 × Bug 解决权重
  + 引入 Bug 数 × Bug 引入惩罚权重
  + 完成故事点 × 故事点权重
```

## API 接口列表

### 效能相关
- `GET /api/efficiency?days=30` - 获取团队效能排名
- `GET /api/efficiency/recalculate` - 重新计算排名

### 权重配置
- `GET /api/weights` - 获取所有权重配置
- `POST /api/weights/batch` - 批量更新权重
- `POST /api/weights/reset` - 重置为默认权重

### Webhook
- `POST /api/webhooks/gitlab` - GitLab 推送 Webhook
- `POST /api/webhooks/jira` - Jira 变更 Webhook
- `POST /api/webhooks/sonarqube` - SonarQube 扫描 Webhook

## 开发说明

### 数据库表结构

- `members` - 团队成员表
- `commits` - 代码提交记录表
- `jira_issues` - Jira 任务表
- `sonar_bugs` - SonarQube Bug 表
- `weight_configs` - 权重配置表

### 扩展开发

1. **添加新指标**: 
   - 在 `app/models/` 添加数据模型
   - 在 `app/api/efficiency.py` 添加计算逻辑
   - 在 `app/api/weights.py` 添加默认权重配置

2. **添加新 Webhook**:
   - 在 `app/api/webhooks.py` 添加新的端点
   - 在 `app/schemas/webhook.py` 定义数据结构

## License

MIT
