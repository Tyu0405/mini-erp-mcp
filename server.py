"""Mini ERP MCP server: read-only tools over erp.db."""
import sqlite3
import sys
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

DB = Path(__file__).with_name("erp.db")
mcp = MCPServer("Mini ERP")


def query(sql: str, params: tuple = ()) -> list[dict]:
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(sql, params)]
    finally:
        con.close()


@mcp.tool()
def search_customers(name: str = "") -> list[dict]:
    """Find customers whose name contains the given text (case-insensitive). Empty text lists all."""
    return query("SELECT id, name, country FROM customers WHERE name LIKE ? ORDER BY name", (f"%{name}%",))


@mcp.tool()
def get_order(order_id: str) -> dict:
    """Get one sales order with its customer, status, lines and total, e.g. order_id='SO0001'."""
    head = query("""SELECT o.id, o.order_date, o.status, c.name AS customer
                    FROM orders o JOIN customers c ON c.id = o.customer_id WHERE o.id = ?""", (order_id,))
    if not head:
        raise ToolError(f"Order {order_id!r} not found.")
    lines = query("""SELECT l.item_id, i.description, l.qty, l.unit_price, l.qty * l.unit_price AS amount
                     FROM order_lines l JOIN items i ON i.id = l.item_id WHERE l.order_id = ?""", (order_id,))
    return {**head[0], "lines": lines, "total": round(sum(l["amount"] for l in lines), 2)}


@mcp.tool()
def low_stock_items() -> list[dict]:
    """List items whose quantity on hand is at or below their reorder point."""
    return query("""SELECT id, description, on_hand, reorder_point FROM items
                    WHERE on_hand <= reorder_point ORDER BY on_hand - reorder_point""")


@mcp.tool()
def sales_summary(start_date: str, end_date: str) -> list[dict]:
    """Revenue and order count per customer between two dates (inclusive, format YYYY-MM-DD)."""
    return query("""SELECT c.name AS customer, COUNT(DISTINCT o.id) AS orders,
                           ROUND(SUM(l.qty * l.unit_price), 2) AS revenue
                    FROM orders o JOIN customers c ON c.id = o.customer_id
                    JOIN order_lines l ON l.order_id = o.id
                    WHERE o.order_date BETWEEN ? AND ?
                    GROUP BY c.name ORDER BY revenue DESC""", (start_date, end_date))


@mcp.resource("erp://schema")
def schema() -> str:
    """The database tables and columns, so the AI understands the data model."""
    rows = query("SELECT sql FROM sqlite_master WHERE type = 'table'")
    return "\n\n".join(r["sql"] for r in rows)


if __name__ == "__main__":
    if "--http" in sys.argv:
        mcp.run(transport="streamable-http", port=3001)
    else:
        mcp.run()
