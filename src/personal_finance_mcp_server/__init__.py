"""Personal Finance MCP server package."""


def main() -> None:
    """Run the async server through its synchronous console entry point."""
    from .main import main as run_server

    run_server()
