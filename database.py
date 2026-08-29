
import sqlite3


DATABASE = "company.db"


def create_database():
    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    # Customers table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            country TEXT NOT NULL
        )
        """
    )

    # Orders table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            product TEXT NOT NULL,
            amount REAL NOT NULL,
            status TEXT NOT NULL,
            order_date TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
        """
    )

    # Check whether order_date already exists.
    cursor.execute("PRAGMA table_info(orders)")
    columns = [row[1] for row in cursor.fetchall()]

    if "order_date" not in columns:
        cursor.execute(
            """
            ALTER TABLE orders
            ADD COLUMN order_date TEXT
            """
        )

        # Add dates to existing orders.
        order_dates = {
            1: "2026-08-20",
            2: "2026-08-15",
            3: "2026-08-10",
            4: "2026-08-05",
            5: "2026-07-25",
            6: "2026-07-20",
            7: "2026-07-15",
        }

        for order_id, order_date in order_dates.items():
            cursor.execute(
                """
                UPDATE orders
                SET order_date = ?
                WHERE id = ?
                """,
                (order_date, order_id),
            )

    # Insert customers only if the table is empty.
    cursor.execute("SELECT COUNT(*) FROM customers")
    customer_count = cursor.fetchone()[0]

    if customer_count == 0:
        customers = [
            (1, "Alice", "alice@example.com", "Belgium"),
            (2, "Bob", "bob@example.com", "France"),
            (3, "Charlie", "charlie@example.com", "Germany"),
            (4, "Diana", "diana@example.com", "Belgium"),
        ]

        cursor.executemany(
            """
            INSERT INTO customers (id, name, email, country)
            VALUES (?, ?, ?, ?)
            """,
            customers,
        )

    # Insert orders only if the table is empty.
    cursor.execute("SELECT COUNT(*) FROM orders")
    order_count = cursor.fetchone()[0]

    if order_count == 0:
        orders = [
            (1, 1, "Laptop", 1200.0, "completed", "2026-08-20"),
            (2, 1, "Mouse", 50.0, "completed", "2026-08-15"),
            (3, 2, "Keyboard", 100.0, "completed", "2026-08-10"),
            (4, 2, "Monitor", 300.0, "pending", "2026-08-05"),
            (5, 3, "Laptop", 1200.0, "completed", "2026-07-25"),
            (6, 4, "Headphones", 150.0, "completed", "2026-07-20"),
            (7, 4, "Webcam", 80.0, "completed", "2026-07-15"),
        ]

        cursor.executemany(
            """
            INSERT INTO orders (
                id,
                customer_id,
                product,
                amount,
                status,
                order_date
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            orders,
        )

    conn.commit()
    conn.close()

    print("Database created successfully.")


if __name__ == "__main__":
    create_database()
