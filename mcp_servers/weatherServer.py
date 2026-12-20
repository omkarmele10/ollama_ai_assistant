import requests
from fastmcp import FastMCP

mcp = FastMCP("Weather Server")

@mcp.tool
def get_city_weather(city):
    """Returns the current weather of a given city."""
    url = f"https://wttr.in/{city}?format=3"
    res = requests.get(url,timeout = 10)
    res.raise_for_status()# if something goes wrong, raise an exception

    return res.text

mcp.run(show_banner=False)
