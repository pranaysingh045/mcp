from sqlalchemy import create_engine, text

from mcp.server import MCPServer

mcp = MCPServer("PostgreSQL MCP")


DATABASE_URL = (
    "postgresql+psycopg://postgres:pranay@localhost:5432/mcp-demo"
)

engine = create_engine(DATABASE_URL)


@mcp.tool()
def get_user(user_id: int) -> dict | None:
    """Get a user by ID."""

    query = text("""
        SELECT id, name, email
        FROM users
        WHERE id = :user_id
    """)

    with engine.connect() as connection:

        result = connection.execute(
            query,
            {"user_id": user_id}
        )

        row = result.mappings().first()

        if row is None:
            return None

        return dict(row)


@mcp.tool()
def list_users() -> list[dict]:
    """Get all users."""

    query = text("""
        SELECT id, name, email
        FROM users
        ORDER BY id
    """)

    with engine.connect() as connection:

        result = connection.execute(query)

        return [
            dict(row)
            for row in result.mappings()
        ]


@mcp.tool()
def search_users(name: str) -> list[dict]:
    """Search users by name."""

    query = text("""
        SELECT id, name, email
        FROM users
        WHERE name ILIKE :name
    """)

    with engine.connect() as connection:

        result = connection.execute(
            query,
            {"name": f"%{name}%"}
        )

        return [
            dict(row)
            for row in result.mappings()
        ]