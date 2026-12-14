from mcp.server import MCPServer

mcp=MCPServer('My Mcp client and Mcp server call')

@mcp.tool()
def add(a:int,b:int)->float:
    return a+b

@mcp.tool()
def multiple(a:int,b:int)->float:
    return a*b

@mcp.tool()
def greet(name:str)->str:
    return f"Hello {name}"


if __name__ == "__main__":
    mcp.run()
