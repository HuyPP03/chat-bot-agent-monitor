class AppError(Exception):
    """Base exception."""
    def __init__(self, message: str, code: str = "APP_ERROR"):
        self.message = message
        self.code = code
        super().__init__(message)


class AgentError(AppError):
    """Loi trong qua trinh agent chay."""
    def __init__(self, message: str):
        super().__init__(message, code="AGENT_ERROR")


class LLMError(AppError):
    """Loi khi goi OpenAI API."""
    def __init__(self, message: str):
        super().__init__(message, code="LLM_ERROR")


class ToolError(AppError):
    """Loi khi thuc thi tool."""
    def __init__(self, tool_name: str, message: str):
        self.tool_name = tool_name
        super().__init__(f"Tool '{tool_name}' loi: {message}", code="TOOL_ERROR")


class SessionNotFoundError(AppError):
    """Session khong ton tai."""
    def __init__(self, session_id: str):
        super().__init__(f"Session '{session_id}' khong tim thay", code="SESSION_NOT_FOUND")


class RateLimitError(AppError):
    """Vuot qua gioi han request."""
    def __init__(self):
        super().__init__("Qua nhieu request, thu lai sau.", code="RATE_LIMIT")