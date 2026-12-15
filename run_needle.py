import cactus

QUERY = "What's the weather in San Francisco?"

@cactus.tool
def get_weather(location: str):
    "Get the current weather for a location."
    return {"location": location}

def main():
    with cactus.Cactus(tools=[get_weather]) as agent:
        print(agent.run(QUERY))

main()
