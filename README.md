# SynapseAI

SynapseAI is an AI-powered service platform built with FastAPI.

## Features

- FastAPI-based REST API
- SQLAlchemy with async support for MySQL
- Pydantic data validation
- JWT authentication
- Automated testing
- Async database operations
- Modular project structure

## Project Structure
```
SynapseAI/
├── src/
│   └── synapse_ai/
│       ├── main.py           # Application entry point
│       ├── api/              # API routes and schemas
│       ├── core/             # Business logic and AI models
│       ├── config/           # Configuration management
│       ├── database/         # Database models and connections
│       ├── scheduler/        # Background tasks
│       └── messaging/        # Message queue handlers
├── tests/                    # Test suite
├── scripts/                  # Utility scripts
└── docs/                     # Documentation
```

## Setup

### 1. 创建环境 (使用 Conda)

```bash
conda create --name synapseai python=3.11
conda activate synapseai
```

### 2. 安装依赖

首先，安装 `pip-tools` 用于管理依赖。
```bash
pip install pip-tools
```

然后，运行脚本来生成 `requirements.txt` 文件，并安装所有依赖。
```bash
# 这会根据 .in 文件重新生成 .txt 依赖文件
bash scripts/update_deps.sh
```

### 3. 创建 `.env` 文件

在项目根目录创建一个 `.env` 文件，并填入你的数据库连接信息和密钥。

```
# Application Settings
APP_NAME=SynapseAI
DEBUG=True
API_V1_PREFIX=/api/v1

# MySQL Database Connection
DB_HOST=10.230.146.110
DB_PORT=3306
DB_USER=root
DB_PASSWORD=101-FvlOP.pAjiWr6jFTdHt_698bdUgBAli_
DB_NAME=data_core

# Security Configuration
SECRET_KEY=your-super-secret-key-that-is-long-and-random
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS Settings (JSON array format)
ALLOWED_ORIGINS='["http://localhost:3000", "http://127.0.0.1:3000"]'
```

### 4. 运行应用

```bash
uvicorn src.synapse_ai.main:app --reload
```

## Development

- **更新依赖**: `bash scripts/update_deps.sh`
- **运行测试**: `pytest`
- **格式化代码**: `black .`
- **排序导入**: `isort .`
- **类型检查**: `mypy .`
- **代码规范**: `flake8`

## API Documentation

应用运行后，你可以访问自动生成的 API 文档：
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## License

This project is licensed under the MIT License.