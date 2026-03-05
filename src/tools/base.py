from abc import ABC, abstractmethod
from typing import Any


class BaseTool(ABC):
    """Moi tool phai ke thua class nay."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Ten tool (dung trong OpenAI function calling)."""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """Mo ta cho LLM biet khi nao nen dung tool nay."""
        ...

    @property
    @abstractmethod
    def parameters_schema(self) -> dict:
        """JSON schema cua cac tham so."""
        ...

    @abstractmethod
    async def execute(self, **kwargs: Any) -> dict:
        """Thuc thi tool, tra ve dict ket qua."""
        ...

    def to_openai_schema(self) -> dict:
        """Chuyen thanh format OpenAI tool definition."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters_schema,
            },
        }
