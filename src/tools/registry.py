from typing import Any
from src.tools.base import BaseTool
from src.tools.implementations import WeatherTool, CalculatorTool, CurrentTimeTool


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, BaseTool] = {}
        # Dang ky tools mac dinh
        self._register_defaults()

    def _register_defaults(self) -> None:
        for tool in [WeatherTool(), CalculatorTool(), CurrentTimeTool()]:
            self.register(tool)

    def register(self, tool: BaseTool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> BaseTool | None:
        return self._tools.get(name)

    def get_openai_schemas(self) -> list[dict]:
        """Tra ve danh sach schema cho OpenAI tools param."""
        return [t.to_openai_schema() for t in self._tools.values()]

    async def execute(self, name: str, args: dict[str, Any]) -> dict:
        tool = self.get(name)
        if not tool:
            return {"error": f"Tool '{name}' khong ton tai"}
        return await tool.execute(**args)


# Singleton
tool_registry = ToolRegistry()