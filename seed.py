import sqlite3
import random
from datetime import datetime, timedelta

con = sqlite3.connect("report.db")
cur = con.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT NOT NULL,
        product TEXT NOT NULL,
        amount REAL NOT NULL,
        created_at TEXT NOT NULL
    )
""")

cur.execute("DELETE FROM orders")

# Pre defined customers
customers = ["Sean", "Iyesha", "Jorel", "Mclaren", "Bernard"]
products = ["Iphone 18 Pro", "Iphone 17 Pro", "Iphone 16", "Iphone Air", "Iphone 18 Pro Max"]

for _ in range(200):
    customer = random.choice(customers)
    product = random.choice(products)
    amount = round(random.uniform(5, 200), 2)
    created_at = (datetime.now() - timedelta(days=random.randint(0, 30))).strftime("%Y-%m-%d")

    cur.execute(
        "INSERT INTO orders (customer, product, amount, created_at) VALUES (?, ?, ?, ?)", (customer, product, amount, created_at)
    )

cur.execute("SELECT COUNT(*) FROM orders")
count = cur.fetchone()[0]
print(count)

con.commit()
con.close()