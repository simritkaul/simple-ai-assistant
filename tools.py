import json
from collections.abc import Callable
from datetime import datetime
from typing import Final
from urllib.parse import quote

import requests
from openai.types.chat import ChatCompletionToolParam

from Utilities.utilities import log

CURRENT_CITY: Final = "Bengaluru"
HOME_CITY: Final = "Noida"
TIME_FORMAT: Final = "%Y-%m-%d %H:%M:%S %z"
WEATHER_BASE_URL: Final = "https://wttr.in"
WEATHER_FORMAT: Final = "3"
WEATHER_TIMEOUT_SECONDS: Final = 10

GET_CURRENT_TIME: Final = "get_current_time"
GET_CITY_WEATHER: Final = "get_city_weather"
GET_CURRENT_CITY: Final = "get_current_city"
GET_HOME_CITY: Final = "get_home_city"
TOOL_ERROR_PREFIX: Final = "Tool error:"

ToolHandler = Callable[[dict[str, object]], str]

TOOLS: list[ChatCompletionToolParam] = [
    {
        "type": "function",
        "function": {
            "name": GET_CURRENT_TIME,
            "description": "Returns the current local date and time.",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": GET_CITY_WEATHER,
            "description": "Returns current weather for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City to get the weather for.",
                    }
                },
                "required": ["city"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": GET_CURRENT_CITY,
            "description": "Returns the user's current city.",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": GET_HOME_CITY,
            "description": "Returns the user's home city.",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
    },
]


def get_current_time() -> str:
    return datetime.now().astimezone().strftime(TIME_FORMAT)


def get_current_city() -> str:
    return CURRENT_CITY


def get_home_city() -> str:
    return HOME_CITY


def get_city_weather(city: str) -> str:
    encoded_city = quote(city.strip(), safe="")
    response = requests.get(
        f"{WEATHER_BASE_URL}/{encoded_city}",
        params={"format": WEATHER_FORMAT},
        timeout=WEATHER_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.text


def _require_no_arguments(arguments: dict[str, object]) -> None:
    if arguments:
        raise ValueError("This tool does not accept arguments.")


def _handle_current_time(arguments: dict[str, object]) -> str:
    _require_no_arguments(arguments)
    return get_current_time()


def _handle_current_city(arguments: dict[str, object]) -> str:
    _require_no_arguments(arguments)
    return get_current_city()


def _handle_home_city(arguments: dict[str, object]) -> str:
    _require_no_arguments(arguments)
    return get_home_city()


def _handle_city_weather(arguments: dict[str, object]) -> str:
    if set(arguments) != {"city"}:
        raise ValueError("Expected a single 'city' argument.")

    city = arguments["city"]
    if not isinstance(city, str) or not city.strip():
        raise ValueError("The 'city' argument must be a non-empty string.")

    return get_city_weather(city)


TOOL_HANDLERS: dict[str, ToolHandler] = {
    GET_CURRENT_TIME: _handle_current_time,
    GET_CITY_WEATHER: _handle_city_weather,
    GET_CURRENT_CITY: _handle_current_city,
    GET_HOME_CITY: _handle_home_city,
}


def _tool_error(message: str) -> str:
    return f"{TOOL_ERROR_PREFIX} {message}"


def run_tool(tool_name: str, raw_arguments: str) -> str:
    handler = TOOL_HANDLERS.get(tool_name)
    if handler is None:
        return _tool_error(f"Unknown tool '{tool_name}'.")

    try:
        parsed_arguments = json.loads(raw_arguments or "{}")
    except json.JSONDecodeError:
        return _tool_error("Arguments must be valid JSON.")

    if not isinstance(parsed_arguments, dict):
        return _tool_error("Arguments must be a JSON object.")

    arguments: dict[str, object] = {}
    for key, value in parsed_arguments.items():
        if not isinstance(key, str):
            return _tool_error("Argument names must be strings.")
        arguments[key] = value

    try:
        log(f"🔧 {tool_name}({arguments})")
        result = handler(arguments)
        log(f"  ↳ {result}")
    except ValueError as error:
        return _tool_error(str(error))
    except requests.RequestException:
        return _tool_error("The weather lookup failed.")

    return result
