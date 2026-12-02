"""Start server.py over stdio, list its tools and call each one."""
import sys

import anyio
from mcp import Client, StdioServerParameters


async def main() -> None:
    server = StdioServerParameters(command=sys.executable, args=["server.py"])
    async with Client(server) as client:
        tools = await client.list_tools()
        print("TOOLS:", [t.name for t in tools.tools])
        for name, args in [("search_customers", {"name": "coastal"}), ("get_order", {"order_id": "SO0001"}),
                           ("low_stock_items", {}), ("sales_summary", {"start_date": "2026-10-01", "end_date": "2026-10-31"}),
                           ("get_order", {"order_id": "SO9999"})]:
            result = await client.call_tool(name, args)
            text = result.content[0].text if result.content else result
            print(f"\n{name}({args}) error={result.is_error}\n{text[:400]}")


if __name__ == "__main__":
    anyio.run(main)
