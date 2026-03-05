from prometheus_client import Counter, Histogram, Gauge

requests_total = Counter(
    "chatbot_requests_total",
    "Tong so chat requests",
    ["status"],
)

errors_total = Counter(
    "chatbot_errors_total",
    "Tong so loi",
    ["error_type"],
)

llm_duration = Histogram(
    "chatbot_llm_duration_seconds",
    "Thoi gian goi OpenAI (giay)",
    buckets=[0.5, 1.0, 2.0, 3.0, 5.0, 10.0, 20.0],
)

tokens_total = Counter(
    "chatbot_tokens_total",
    "Tong tokens da dung",
    ["type"],
)

tool_calls_counter = Counter(
    "chatbot_tool_calls_total",
    "So lan goi moi tool",
    ["tool"],
)

active_sessions = Gauge(
    "chatbot_active_sessions",
    "So session dang hoat dong",
)
