from pathlib import Path
from mcp.server import MCPServer

mcp = MCPServer("File Manager MCP")

BASE_DIR = Path(__file__).parent / "data"

BASE_DIR.mkdir(exist_ok=True)


def safe_path(filename: str) -> Path:
    """
    Make sure files stay inside our data directory.
    """

    path = (BASE_DIR / filename).resolve()

    if BASE_DIR.resolve() not in path.parents:
        raise ValueError("Access outside data directory is not allowed")

    return path


@mcp.tool()
def list_files() -> list[str]:
    """List all files in the data directory."""

    return [
        file.name
        for file in BASE_DIR.iterdir()
        if file.is_file()
    ]


@mcp.tool()
def read_file(filename: str) -> str:
    """Read a text file."""

    path = safe_path(filename)

    if not path.exists():
        raise FileNotFoundError(filename)

    return path.read_text(encoding="utf-8")


@mcp.tool()
def write_file(filename: str, content: str) -> str:
    """Write content to a text file."""

    path = safe_path(filename)

    path.write_text(content, encoding="utf-8")

    return f"File '{filename}' written successfully."


@mcp.tool()
def search_file(filename: str, keyword: str) -> list[str]:
    """Find lines containing a keyword in a file."""

    path = safe_path(filename)

    if not path.exists():
        raise FileNotFoundError(filename)

    lines = path.read_text(encoding="utf-8").splitlines()

    return [
        line
        for line in lines
        if keyword.lower() in line.lower()
    ]