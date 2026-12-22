# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=2,<3"]
# ///

from datetime import datetime, timezone
from typing import Literal

from mcp.server import MCPServer

mcp = MCPServer("basic-tools")


@mcp.tool()
def echo(message: str) -> str:
    """Return the input message unchanged."""
    return message


@mcp.tool()
def get_time() -> str:
    """Return the current UTC timestamp in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


@mcp.tool()
def calculate(
    a: float,
    b: float,
    operation: Literal["add", "subtract", "multiply", "divide"],
) -> float:
    """Perform addition, subtraction, multiplication, or division on two numbers."""
    if operation == "add":
        return a + b
    if operation == "subtract":
        return a - b
    if operation == "multiply":
        return a * b
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a / b


if __name__ == "__main__":
    mcp.run()
