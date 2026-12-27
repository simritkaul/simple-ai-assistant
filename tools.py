from datetime import datetime

import requests


def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_current_city():
    return "Bengaluru"


def get_home_city():
    return "Noida"


def get_city_weather(city: str):
    url = f"https://wttr.in/{city}?format=3"
    res = requests.get(url, timeout=10)
    return res.text


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current date and time as a formatted string",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_city_weather",
            "description": "Returns the current weather for a given city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "city to get the weather for",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_city",
            "description": "Returns the current city the user lives in.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_home_city",
            "description": "Returns the city where the user has his home and where their parents live.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]

TOOL_NAME_MAP = {
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "get_current_city": get_current_city,
    "get_home_city": get_home_city,
}
