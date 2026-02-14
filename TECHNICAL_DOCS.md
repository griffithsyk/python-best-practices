# Python 最佳实践项目技术文档

## 1. 项目概述
本项目旨在展示现代 Python 工程的最佳实践，整合了 FastAPI、SQLAlchemy (Async)、Pydantic 和 Alembic 等前沿技术栈。项目设计注重模块化、可扩展性以及代码质量，适用于构建高性能的 Web API 服务。

## 2. 技术栈

### 2.1 核心框架
- **Web 框架**: [FastAPI](https://fastapi.tiangolo.com/) (>=0.100.0) - 基于标准 Python 类型提示的现代、快速（高性能）Web 框架。
- **ASGI 服务器**: [Uvicorn](https://www.uvicorn.org/) - 用于生产环境的闪电般快速的 ASGI 服务器。

### 2.2 数据持久层
- **ORM**: [SQLAlchemy 2.0](https://www.sqlalchemy.org/) - 支持 AsyncIO，提供强大的数据库抽象和操作能力。
- **数据迁移**: [Alembic](https://alembic.sqlalchemy.org/) - 数据库版本控制工具，用于管理数据库模式变更。
- **数据库驱动**: [asyncpg](https://magicstack.github.io/asyncpg/) - 高性能的 PostgreSQL 异步驱动。

### 2.3 数据验证与配置
- **数据验证**: [Pydantic 2.0](https://docs.pydantic.dev/) - 使用 Python 类型注解进行数据验证和设置管理。
- **配置管理**: `pydantic-settings` - 基于 Pydantic 的环境配置管理。

### 2.4 安全与认证
- **JWT**: `python-jose` - 用于生成和验证 JSON Web Tokens。
- **密码哈希**: `passlib[bcrypt]` - 安全的密码哈希库。

### 2.5 AI 与大模型集成
- **LangChain**: 用于构建 LLM 应用的框架。
- **Google GenAI**: 集成 Google Gemini 模型。

### 2.6 开发与测试工具
- **测试框架**: `pytest`, `pytest-asyncio`
- **代码质量**: `ruff` (Linting), `mypy` (静态类型检查), `black` (格式化), `isort` (导入排序)
- **依赖管理**: `pyproject.toml` (遵循 PEP 621 标准)

## 3. 项目架构

项目采用分层架构设计，确保关注点分离：

```text
src/
├── api/                # 接口层：定义路由 endpoints 和依赖注入
├── core/               # 核心层：全局配置、安全工具、日志记录
├── crud/               # 数据访问层：封装数据库 CRUD 操作
├── db/                 # 基础设施层：数据库连接会话、Base Model
├── models/             # 领域模型层：SQLAlchemy ORM 模型定义
├── schemas/            # 数据传输层：Pydantic Schema (DTOs)
├── tests/              # 测试层：单元测试和集成测试
└── agent/              # 业务逻辑层：AI Agent 相关逻辑
```

## 4. 核心模块说明

### 4.1 异步数据库操作
利用 SQLAlchemy 的 AsyncSession 实现全异步数据库交互，提高高并发场景下的性能。

### 4.2 依赖注入
充分利用 FastAPI 的依赖注入系统（Dependency Injection），用于数据库会话管理、当前用户验证等，降低代码耦合度。

### 4.3 统一配置管理
使用 `pydantic-settings` 从环境变量（`.env`）加载配置，支持类型检查和默认值，确保配置的安全性与规范性。

### 4.4 AI Agent 集成
集成了 LangChain 和 Google Gemini，提供：
- **Chat Agent**: 具备工具调用能力的对话代理。
- **Multimodal**: 支持图像处理的多模态交互能力。

## 5. 环境搭建与运行

### 5.1 前置要求
- Python >= 3.10
- PostgreSQL (推荐) 或其他支持的数据库

### 5.2 安装依赖
```bash
pip install -e .
# 或者安装开发依赖
pip install -e .[dev]
```

### 5.3 数据库迁移
```bash
# 应用迁移
alembic upgrade head
```

### 5.4 启动服务
```bash
uvicorn src.main:app --reload
```

## 6. API 文档
服务启动后，可访问自动生成的交互式文档：
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
