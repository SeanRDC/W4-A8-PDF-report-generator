import sqlite3
import json

def get_report_data():
    '''
    A Function that returns a Python Dictionary that opens report.db and runs 4 working queries (total orders, total revenue, top 5 products by revenue, and orders per day for the last 7 days)
    
    '''
    
    con = sqlite3.connect("report.db")
    cur = con.cursor()
    
    # Total number of orders
    cur.execute(
        "SELECT COUNT(*) FROM orders"
    )
    total_orders = cur.fetchone()[0]
    
    # Total Revenue
    cur.execute(
        "SELECT ROUND(SUM(amount), 2) FROM orders"
    )
    total_revenue = cur.fetchone()[0] or 0
    
    # Top 5 products by revenue
    cur.execute(
        "SELECT product, ROUND(SUM(amount), 2) AS total FROM orders GROUP BY product ORDER BY total DESC LIMIT 5"
    )
    top_5 = cur.fetchall()
    
    # Orders for the last 7 days
    cur.execute(
        "SELECT created_at, COUNT(*) AS order_count FROM orders WHERE created_at >= date('now', '-7 days') GROUP BY created_at ORDER BY created_at ASC"
    )
    top_7 = cur.fetchall()
    
    cur.execute(
        "SELECT * FROM orders ORDER BY created_at DESC"
    )
    all_orders = cur.fetchall()
    
    # Connection close only since we have not did any chnages to the database so there is no need to commit
    con.close()
    
    return {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "top_products": [
            {
            "product": product, 
            "revenue": revenue
                }
            # to unpack the product and revenue
            for product, revenue in top_5
        ],
        "orders_last_7_days": [
            {
                "date": date,
                "orders": orders
            }
            # to unpack date and orders
            for date, orders in top_7
        ],
        "all_orders": [
            {
                "id": order_id,
                "customer": customer,
                "product": product,
                "amount": amount,
                "created_at": created_at
            }
            # Unpacking loop fo rthe 5 values
            for order_id, customer, product, amount, created_at in all_orders
        ]
    }
    
if __name__ == "__main__":
    report = get_report_data()
    print(json.dumps(report, indent=2))