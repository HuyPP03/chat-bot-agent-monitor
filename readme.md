# Chatbot Agent - Production Grade

## Cau truc du an

```
chatbot-agent/
│
├── main.py                          # Entry point FastAPI
├── Dockerfile
├── docker-compose.yml               # App + MongoDB + Redis + Langfuse + Prometheus + Grafana
├── prometheus.yml                   # Cau hinh Prometheus scrape
├── pyproject.toml                   # Project metadata & dev tools
├── requirements.txt
├── .env.example
│
├── src/
│   ├── api/                         # Tang HTTP (chi xu ly request/response)
│   │   ├── routes/
│   │   │   ├── chat.py              # POST /api/v1/chat, GET history, DELETE session
│   │   │   └── health.py            # GET /health
│   │   └── middleware/
│   │       └── logging.py           # Log moi request co structured format
│   │
│   ├── core/                        # Cau hinh & infra chung
│   │   ├── config.py                # Pydantic Settings (doc tu .env)
│   │   ├── dependencies.py          # FastAPI DI: MongoDB, Redis clients
│   │   ├── exceptions.py            # Custom exceptions cho toan bo app
│   │   └── logger.py                # Structured logging voi structlog
│   │
│   ├── models/                      # MongoDB document schemas (luu vao DB)
│   │   ├── message.py               # MessageModel, SessionModel, Role enum
│   │   └── llm.py                   # TokenUsage, LLMCallRecord (audit log)
│   │
│   ├── schemas/                     # Pydantic schemas cho API I/O
│   │   └── chat.py                  # ChatRequest, ChatResponse, HistoryResponse
│   │
│   ├── repositories/                # Truy van DB (cach ly business logic khoi MongoDB)
│   │   └── message_repo.py          # CRUD messages, sessions, llm_calls
│   │
│   ├── services/                    # Business logic
│   │   └── chat_service.py          # Ket hop agent + repo + metrics
│   │
│   ├── agents/                      # AI agent logic
│   │   └── chat_agent.py            # Vong lap LLM + tool calling + Langfuse trace
│   │
│   ├── tools/                       # Agent tools (de dang mo rong)
│   │   ├── base.py                  # BaseTool interface (abstract class)
│   │   ├── implementations.py       # WeatherTool, CalculatorTool, CurrentTimeTool
│   │   └── registry.py              # ToolRegistry: dang ky & thuc thi tools
│   │
│   └── monitoring/
│       └── metrics.py               # Khai bao tat ca Prometheus metrics
│
├── tests/
│   ├── unit/
│   │   └── test_tools.py
│   └── integration/
│       └── (them sau)
│
├── grafana/
│   └── provisioning/
│       ├── datasources/
│       │   └── prometheus.yml       # Ket noi Grafana -> Prometheus
│       └── dashboards/
│           ├── dashboard.yml
│           └── chatbot.json         # Dashboard san co
│
└── docs/
    └── (API docs, architecture diagrams)
```

## Cac tang (Layers)

```
HTTP Request
    |
[api/routes]          <- Chi xu ly HTTP (parse request, tra response)
    |
[services]            <- Business logic (ket hop cac thanh phan)
    |
[agents]              <- AI: goi LLM, xu ly tool calling, Langfuse trace
    |
[tools]               <- Thuc thi cac tool cu the
    |
[repositories]        <- Truy van MongoDB
    |
[models]              <- Cau truc du lieu trong DB
```

## Nguyen tac thiet ke

- **Separation of Concerns**: moi tang chi biet lam 1 viec
- **Dependency Injection**: FastAPI Depends() cho DB, Redis
- **Repository Pattern**: business logic khong goi DB truc tiep
- **12-Factor App**: cau hinh qua bien moi truong
- **Structured Logging**: JSON log de phan tich sau

## Cach chay

```bash
# 1. Setup env
cp .env.example .env
# Sua OPENAI_API_KEY trong .env

# 2. Khoi dong tat ca services
docker-compose up -d

# 3. Lay Langfuse API keys
# Mo http://localhost:3000 -> Settings -> API Keys
# Dien vao .env -> docker-compose restart app

# 4. Truy cap
# Chatbot UI:  http://localhost:8000
# API Docs:    http://localhost:8000/docs
# Langfuse:    http://localhost:3000
# Grafana:     http://localhost:3001  (admin/admin)

# 5. Chay tests
pytest tests/ -v --cov=src
```