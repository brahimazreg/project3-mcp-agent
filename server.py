
import asyncio
import sqlite3

from mcp.server.mcpserver import MCPServer

from rag import search_documents


server = MCPServer("Company MCP Server")

DATABASE = "company.db"


@server.tool()
def get_customers_by_country(country: str):
    """
    Get all customers from a specific country.
    """

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.execute(
        """
        SELECT id, name, email, country
        FROM customers
        WHERE country = ?
        """,
        (country,),
    )

    rows = cursor.fetchall()

    conn.close()

    return [dict(row) for row in rows]


@server.tool()
def get_customer_orders(customer_name: str):
    """
    Get all orders placed by a specific customer.
    """

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.execute(
        """
        SELECT
            orders.id,
            customers.name AS customer,
            orders.product,
            orders.amount,
            orders.status
        FROM orders
        JOIN customers
            ON orders.customer_id = customers.id
        WHERE customers.name = ?
        """,
        (customer_name,),
    )

    rows = cursor.fetchall()

    conn.close()

    return [dict(row) for row in rows]


@server.tool()
def get_total_sales():
    """
    Get the total value of all completed orders.
    """

    conn = sqlite3.connect(DATABASE)

    cursor = conn.execute(
        """
        SELECT COALESCE(SUM(amount), 0)
        FROM orders
        WHERE status = 'completed'
        """
    )

    total = cursor.fetchone()[0]

    conn.close()

    return {"total_sales": total}


@server.tool()
def search_company_documents(query: str):
    """
    Search company documents using semantic similarity.

    Use this tool for company policies, procedures,
    shipping information, refund information, and other
    information contained in company documents.
    """

    results = search_documents(query, k=3)

    return [
        {
            "content": result.page_content,
            "source": result.metadata.get("source", ""),
        }
        for result in results
    ]


@server.tool()
def get_order_by_id(order_id: int):
    """
    Get an order by its ID, including customer,
    product, amount, status, and order date.
    """

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.execute(
        """
        SELECT
            orders.id,
            customers.name AS customer,
            orders.product,
            orders.amount,
            orders.status,
            orders.order_date
        FROM orders
        JOIN customers
            ON orders.customer_id = customers.id
        WHERE orders.id = ?
        """,
        (order_id,),
    )

    row = cursor.fetchone()

    conn.close()

    if row is None:
        return {
            "error": f"Order {order_id} was not found."
        }

    return dict(row)



async def main():
    await server.run_stdio_async()


if __name__ == "__main__":
    asyncio.run(main())



