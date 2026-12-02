"""Create erp.db with fake demo data (customers, items, sales orders)."""
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB = Path(__file__).with_name("erp.db")


def main() -> None:
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    con.executescript("""
        CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT, country TEXT);
        CREATE TABLE items (id TEXT PRIMARY KEY, description TEXT, unit_price REAL, on_hand INTEGER, reorder_point INTEGER);
        CREATE TABLE orders (id TEXT PRIMARY KEY, customer_id TEXT, order_date TEXT, status TEXT);
        CREATE TABLE order_lines (order_id TEXT, item_id TEXT, qty INTEGER, unit_price REAL);
    """)
    customers = [("C001", "Coastal Supply Co.", "AU"), ("C002", "Hanoi Water Works", "VN"),
                 ("C003", "Pacific Mining", "AU"), ("C004", "Delta Agro", "VN")]
    items = [("PMP-100", "Submersible pump 1HP", 420.0, 12, 10), ("FSW-20", "Float switch 20m", 35.0, 4, 25),
             ("PSW-5", "Pressure switch 5 bar", 58.0, 60, 20), ("CAP-40", "Capacitor 40uF", 9.5, 8, 50),
             ("VLV-2", "Check valve 2 inch", 74.0, 30, 15)]
    con.executemany("INSERT INTO customers VALUES (?,?,?)", customers)
    con.executemany("INSERT INTO items VALUES (?,?,?,?,?)", items)
    random.seed(7)
    start = date(2026, 9, 1)
    for n in range(1, 41):
        oid = f"SO{n:04d}"
        d = start + timedelta(days=random.randint(0, 90))
        con.execute("INSERT INTO orders VALUES (?,?,?,?)",
                    (oid, random.choice(customers)[0], d.isoformat(), random.choice(["Open", "Shipped", "Completed"])))
        for item in random.sample(items, random.randint(1, 3)):
            con.execute("INSERT INTO order_lines VALUES (?,?,?,?)", (oid, item[0], random.randint(1, 20), item[2]))
    con.commit()
    con.close()
    print(f"Created {DB}")


if __name__ == "__main__":
    main()
