from queries import get_report_data
from datetime import datetime
import os
from playwright.sync_api import sync_playwright

def build_html(report):
    # Grab today's date
    today = datetime.now().strftime("%Y-%m-%d")
    
    top_products_rows = "".join(
        f"""
        <tr>
            <td>
                {data["product"]}
            </td>
            <td>
                ${data["revenue"]:,.2f}
            </td>
        </tr>
        """
        for data in report["top_products"]
    )
    
    orders_last_7_days_row = "".join(
        f"""
        <tr>
            <td>
                {data["date"]}
            </td>
            <td>
                {data["orders"]}
            </td>
        </tr>
        """
        for data in report["orders_last_7_days"]
    )
    
    all_orders_rows = "".join(
        f"""
        <tr>
            <td>
                {data["id"]}
            </td>
            <td>
                {data["customer"]}
            </td>
            <td>
                {data["product"]}
            </td>
            <td>
                ${data["amount"]:,.2f}
            </td>
            <td>
                {data["created_at"]}
            </td>
        </tr>
        """
        for data in report["all_orders"]
    )
    
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8" />
    <title>Little Shop Sales Report</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 24px;
            color: #222;
        }}
        h1 {{
            margin-bottom: 4px;
        }}
        .summary {{
            margin: 16px 0 24px;
            padding: 12px 16px;
            background-color: #f8f9fa;
            border: 1px solid #ddd;
            border-radius: 6px;
        }}
        .summary p {{
            margin: 6px 0;
        }}
        h2 {{
            margin-top: 24px;
            margin-bottom: 8px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 24px;
        }}
        th, td {{
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }}
        th {{
            background-color: #f4f4f4;
        }}
        
        @page {{
            margin: 16mm;
        }}
        tr {{
            break-inside: avoid;
        }}
        
    </style>
</head>
<body>
    <h1>Little Shop Sales Report — {today}</h1>

    <div class="summary">
        <p><strong>Total Orders:</strong> {report["total_orders"]}</p>
        <p><strong>Total Revenue:</strong> ${report["total_revenue"]:,.2f}</p>
    </div>

    <h2>Top 5 Products by Revenue</h2>
    <table>
        <thead>
            <tr>
                <th>Product</th>
                <th>Revenue</th>
            </tr>
        </thead>
        <tbody>
            {top_products_rows}
        </tbody>
    </table>

    <h2>Orders per Day (Last 7 Days)</h2>
    <table>
        <thead>
            <tr>
                <th>Date</th>
                <th>Orders</th>
            </tr>
        </thead>
        <tbody>
            {orders_last_7_days_row}
        </tbody>
    </table>

    <h2>All Orders</h2>
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Customer</th>
                <th>Product</th>
                <th>Amount</th>
                <th>Date</th>
            </tr>
        </thead>
        <tbody>
            {all_orders_rows}
        </tbody>
    </table>
</body>
</html>"""

def render_pdf(report, output_path):
    html = build_html(report)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html)
        page.pdf(path=output_path, format="A4", print_background=True)
        browser.close()
        print("PDF successfully generated.")

if __name__ == "__main__":
    report = get_report_data()
    render_pdf(report, "reports/test.pdf")