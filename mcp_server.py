from mcp.server import MCPServer
from qlik_bridge import QlikBridge
import json
import sys
import traceback

with open("app_catalog.json", "r") as f:
    APP_CATALOG = json.load(f)

mcp = MCPServer("Qlik MCP Server")

qlik = QlikBridge()
qlik.connect()

# print("Qlik connection established", file=sys.stderr)



@mcp.tool()
def get_apps() -> list:
    """Get available Qlik Sense applications with AI-relevant descriptions."""

    apps = qlik.get_apps()

    return [
        {
            "app_name": app.get("qDocName"),
            "title": app.get("qTitle"),
            "description": APP_CATALOG.get(
                app.get("qDocName"), {}
            ).get("description")
        }
        for app in apps
    ]

# @mcp.tool()
# def get_apps() -> list:
#     """Get available Qlik Sense applications."""
#     return [
#         {
#             "app_name": "BankingCopilot.qvf",
#             "title": "BankingCopilot",
#             "description": "Banking analytics application."
#         }
#     ]


@mcp.tool()
def open_app(app_name: str) -> str:
    """Open a Qlik Sense application."""
    return str(qlik.open_app(app_name))

@mcp.tool()
def get_app_fields() -> list:
    """Get available fields in the currently opened Qlik app."""

    fields = qlik.get_app_fields()

    return [
        {
            "field": field.get("qName"),
            "tags": field.get("qTags", []),
            "source_tables": field.get("qSrcTables", []),
            "cardinality": field.get("qCardinal")
        }
        for field in fields
    ]

@mcp.tool()

def query_data(
    dimensions: list[str],
    measures: list[str] | None = None
) -> list:
    """Query dimensions and measures from the current Qlik app."""
    
    qlik.create_query(dimensions, measures)

    return qlik.get_data()

@mcp.tool()
def select(field_name: str, value: str) -> bool:
    """Apply a selection to a Qlik field."""
    return qlik.select(field_name, value)

@mcp.tool()
def clear_selections() -> bool:
    """Clear all current Qlik selections."""
    return qlik.clear_selections()


if __name__ == "__main__":
    mcp.run()