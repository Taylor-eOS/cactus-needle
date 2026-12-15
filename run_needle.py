import cactus
import json
import urllib.parse
import urllib.request

REGION = input("Region: ")
QUERY = f"What's the weather in {REGION}?"

def fetch(url):
    with urllib.request.urlopen(url, timeout=10) as response:
        return json.load(response)

@cactus.tool
def get_weather(location: str):
    "Get the current weather for a location."
    geo = fetch("https://geocoding-api.open-meteo.com/v1/search?" + urllib.parse.urlencode({"name": location, "count": 1}))
    if not geo.get("results"):
        return {"location": location, "error": "location not found"}
    place = geo["results"][0]
    forecast = fetch("https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode({"latitude": place["latitude"], "longitude": place["longitude"], "current_weather": "true"}))
    current = forecast["current_weather"]
    return {"location": place["name"], "temperature_c": current["temperature"], "windspeed_kmh": current["windspeed"]}

def main():
    with cactus.Cactus(tools=[get_weather]) as agent:
        print(agent.run(QUERY)["results"])

main()
