"""天气查询工具。

核心概念：工具可以访问外部世界。这里用 Open-Meteo 的公开接口，不需要额外申请天气 API Key。
模型只看到函数名、参数和文档字符串；联网请求由这个文件完成。
"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request

from langchain.tools import tool

_GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

# Open-Meteo 使用 WMO 天气代码。这里只翻译常见值，方便直接读结果。
_WEATHER_TEXT = {
    0: "晴",
    1: "大部晴朗",
    2: "局部多云",
    3: "阴",
    45: "有雾",
    48: "雾凇",
    51: "小毛毛雨",
    53: "毛毛雨",
    55: "大毛毛雨",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    71: "小雪",
    73: "中雪",
    75: "大雪",
    80: "小阵雨",
    81: "阵雨",
    82: "强阵雨",
    95: "雷阵雨",
}


def _get_json(url: str, params: dict[str, str | int | float]) -> dict:
    query = urllib.parse.urlencode(params)
    request = urllib.request.Request(
        f"{url}?{query}",
        headers={"User-Agent": "john-agent-starter/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise RuntimeError(f"天气服务请求失败：{exc}") from exc


def fetch_weather(city: str) -> str:
    """按城市名查询当前天气，返回一段中文说明。"""
    name = city.strip()
    if not name:
        return "查询失败：城市名是空的。"

    try:
        geo = _get_json(
            _GEOCODE_URL,
            {"name": name, "count": 1, "language": "zh", "format": "json"},
        )
    except RuntimeError as exc:
        return f"查询失败：{exc}"

    results = geo.get("results") or []
    if not results:
        return f"查询失败：找不到城市“{name}”。请换一个更常见的城市名，例如 北京 或 Shanghai。"

    place = results[0]
    latitude = place["latitude"]
    longitude = place["longitude"]
    label_parts = [place.get("name"), place.get("admin1"), place.get("country")]
    label = "，".join(part for part in label_parts if part)

    try:
        forecast = _get_json(
            _FORECAST_URL,
            {
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
                "timezone": "auto",
            },
        )
    except RuntimeError as exc:
        return f"查询失败：{exc}"

    current = forecast.get("current") or {}
    code = current.get("weather_code")
    weather_text = _WEATHER_TEXT.get(code, f"天气代码 {code}")
    temperature = current.get("temperature_2m")
    humidity = current.get("relative_humidity_2m")
    wind = current.get("wind_speed_10m")
    observed_at = current.get("time", "未知时间")

    return (
        f"{label} 当前天气：{weather_text}，"
        f"气温 {temperature}°C，湿度 {humidity}%，风速 {wind} km/h。"
        f"观测时间 {observed_at}（当地时间）。"
    )


@tool
def get_weather(city: str) -> str:
    """查询一个城市的当前天气。

    参数 city 是城市名，例如 北京、上海、Tokyo、San Francisco。
    用户询问气温、下雨、刮风或“今天天气怎么样”时，使用这个工具。
    """
    return fetch_weather(city)
