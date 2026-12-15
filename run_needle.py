import cactus
import json
import urllib.parse
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

DEFAULT = "Copenhagen"
REGION = input(f"Region ({DEFAULT}): ") or DEFAULT
QUERY_WEATHER = f"What's the weather in {REGION}?"
QUERY_TIME = f"What time is it in {REGION}?"
SHOW_RAW = False

def fetch(url):
    with urllib.request.urlopen(url, timeout=10) as response:
        return json.load(response)

def geocode(name):
    geo = fetch("https://geocoding-api.open-meteo.com/v1/search?" + urllib.parse.urlencode({"name": name, "count": 1}))
    results = geo.get("results")
    return results[0] if results else None

@cactus.tool
def get_weather(location: str):
    "Get the current weather for a location."
    place = geocode(location)
    if not place:
        return {"location": location, "error": "location not found"}
    forecast = fetch("https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode({"latitude": place["latitude"], "longitude": place["longitude"], "current_weather": "true"}))
    current = forecast["current_weather"]
    return {"location": place["name"], "temperature_c": current["temperature"], "windspeed_kmh": current["windspeed"]}

@cactus.tool
def get_time(timezone: str):
    "Get the current local time for a city name or an IANA timezone name."
    try:
        zone = ZoneInfo(timezone)
    except (ZoneInfoNotFoundError, ValueError):
        place = geocode(timezone)
        if not place or not place.get("timezone"):
            return {"timezone": timezone, "error": "timezone not found"}
        zone = ZoneInfo(place["timezone"])
    now = datetime.now(zone)
    return {"timezone": zone.key, "time": now.strftime("%Y-%m-%d %H:%M:%S")}

def show(result):
    if SHOW_RAW:
        print(json.dumps(result, indent=2, default=str))
        return
    if not result["success"]:
        print(result["error_code"], result["error"])
        return
    print(result["results"], f"confidence={result['confidence']:.2f}")

def main():
    with cactus.Cactus(tools=[get_weather, get_time]) as agent:
        show(agent.run(QUERY_WEATHER))
    with cactus.Cactus(tools=[get_weather, get_time]) as agent:
        show(agent.run(QUERY_TIME))

main()
