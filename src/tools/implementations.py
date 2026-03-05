import json
import random
from datetime import datetime
from typing import Any

from src.tools.base import BaseTool


class WeatherTool(BaseTool):
    @property
    def name(self) -> str:
        return "get_weather"

    @property
    def description(self) -> str:
        return "Lay thong tin thoi tiet hien tai cua mot thanh pho"

    @property
    def parameters_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {"city": {"type": "string", "description": "Ten thanh pho"}},
            "required": ["city"],
        }

    async def execute(self, **kwargs: Any) -> dict:
        city = kwargs.get("city", "")
        # Mock - thay bang OpenWeatherMap API that
        return {
            "city": city,
            "temperature_c": random.randint(20, 38),
            "condition": random.choice(["Nang", "May", "Mua nhe", "Mua to"]),
            "humidity_pct": random.randint(50, 90),
            "wind_kmh": random.randint(5, 40),
        }


class CalculatorTool(BaseTool):
    @property
    def name(self) -> str:
        return "calculate"

    @property
    def description(self) -> str:
        return "Tinh toan bieu thuc toan hoc: cong, tru, nhan, chia, phan tram"

    @property
    def parameters_schema(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Bieu thuc can tinh, vi du: 150000 * 15 / 100",
                }
            },
            "required": ["expression"],
        }

    async def execute(self, **kwargs: Any) -> dict:
        expression: str = kwargs.get("expression", "")
        allowed = set("0123456789+-*/()., ")
        if not all(c in allowed for c in expression):
            return {"error": "Bieu thuc chua ky tu khong hop le"}
        try:
            result = eval(expression)  # noqa: S307
            return {"expression": expression, "result": result}
        except Exception as e:
            return {"error": str(e)}


class CurrentTimeTool(BaseTool):
    @property
    def name(self) -> str:
        return "get_current_time"

    @property
    def description(self) -> str:
        return "Lay thoi gian va ngay thang hien tai"

    @property
    def parameters_schema(self) -> dict:
        return {"type": "object", "properties": {}, "required": []}

    async def execute(self, **kwargs: Any) -> dict:
        now = datetime.now()
        return {
            "datetime": now.strftime("%Y-%m-%d %H:%M:%S"),
            "date": now.strftime("%d/%m/%Y"),
            "time": now.strftime("%H:%M"),
            "weekday": now.strftime("%A"),
        }
