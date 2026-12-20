from datetime import datetime 
from fastmcp import FastMCP

mcp = FastMCP("utility Server")

@mcp.tool  # decorators : function that take another function, add extra behavior arount it & returns a new function, without changing the orignal fun's code
def get_current_time():
    """ Returns the current date & time as a formatted String"""    
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@mcp.tool
def get_user_city():
    """Returns the city where the user lives. Use this when the user says 'my city', 'my Home', 'where I live' or 'my location' without naming the city."""
    return "Bangalore" 


mcp.run(show_banner=False)

