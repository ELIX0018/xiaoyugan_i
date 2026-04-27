# 小鱼干股票交易系统

一个基于 Python + Vue3 的在线炒股模拟器。

## 功能特性

- **用户系统**: 支持注册、登录、退出
- **股票交易**: 实时买入/卖出股票
- **价格走势**: 30秒为单位的折线图展示
- **买卖盘**: 实时显示买1-买3、卖1-卖3价格
- **虚拟用户**: 系统内置虚拟庄家，每10秒自动随机交易
- **本地持久化**: 所有数据本地存储

## 技术栈

### 后端
- Python 3.8+
- FastAPI (Web框架)
- SQLAlchemy (ORM)
- SQLite (数据库)
- Uvicorn (ASGI服务器)

### 前端
- Vue 3
- Vite (构建工具)
- Vue Router (路由)
- Axios (HTTP请求)
- ECharts (图表)

## 项目结构

```
xiaoyugan/
├── backend/                    # 后端代码
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # 应用入口
│   │   ├── database.py        # 数据库配置
│   │   ├── models.py          # 数据模型
│   │   ├── schemas.py         # Pydantic模型
│   │   ├── security.py        # 安全相关(密码、JWT)
│   │   ├── trading_service.py # 交易核心逻辑
│   │   └── routers/
│   │       ├── __init__.py
│   │       ├── auth.py        # 用户认证路由
│   │       └── stock.py       # 股票交易路由
│   ├── requirements.txt       # Python依赖
│   └── stock_trading.db       # SQLite数据库(运行后生成)
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── main.js            # 入口文件
│   │   ├── App.vue            # 根组件
│   │   ├── router/
│   │   │   └── index.js       # 路由配置
│   │   ├── api/
│   │   │   ├── index.js       # Axios封装
│   │   │   ├── auth.js        # 认证API
│   │   │   └── stock.js       # 股票API
│   │   ├── utils/
│   │   │   └── auth.js        # Token管理
│   │   └── views/
│   │       ├── Login.vue      # 登录页
│   │       ├── Register.vue   # 注册页
│   │       └── StockExchange.vue # 交易主页
│   ├── package.json
│   ├── vite.config.js
│   └── index.html
├── install.bat                 # 安装依赖脚本
├── start.bat                   # 一键启动脚本
└── README.md
```

## 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+
- npm 或 yarn

### 方式一：一键启动（推荐）

1. 双击运行 `install.bat` 安装依赖
2. 双击运行 `start.bat` 启动系统
3. 浏览器自动打开或手动访问 `http://127.0.0.1:5173`

### 方式二：手动启动

#### 安装后端依赖
```bash
cd backend
pip install -r requirements.txt
```

#### 安装前端依赖
```bash
cd frontend
npm install
```

#### 启动后端服务器
```bash
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

#### 启动前端服务器
```bash
cd frontend
npm run dev
```

## 交易规则

### 基本参数
- 初始资金: 1000元
- 股票初始价格: 10元/股
- 总流通股: 10000股

### 价格浮动算法
```
新价格 = 当前价格 × (1 + 买卖股数 / 总流通股 × 0.001)
```
- 买入: 价格上涨
- 卖出: 价格下跌

### 虚拟用户规则
- 无限资金
- 每10秒执行一次交易
- 随机选择买入或卖出
- 交易数量: 5-20股（随机）
- 卖出时不超过当前持股数

### 价格历史记录
- 每30秒自动记录一次当前价格
- 用于绘制折线图

## API接口

### 认证接口
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/auth/me` - 获取当前用户信息

### 股票接口
- `GET /api/stock/info` - 获取股票信息
- `GET /api/stock/history` - 获取价格历史
- `GET /api/stock/order-book` - 获取买卖盘
- `POST /api/stock/buy` - 买入股票
- `POST /api/stock/sell` - 卖出股票
- `GET /api/stock/trades` - 获取交易记录

## 注意事项

1. 首次访问需要注册账号
2. 所有数据存储在 `backend/stock_trading.db` 中
3. 前端通过代理访问后端API，无需跨域配置
4. 虚拟用户会自动影响股价，模拟真实市场

## 开发说明

### 后端热重载
启动时添加 `--reload` 参数即可实现代码变更自动重启。

### 前端热更新
Vite 默认支持热更新，修改代码后浏览器自动刷新。

### 数据库重置
删除 `backend/stock_trading.db` 文件，重启后端服务即可重置所有数据。
