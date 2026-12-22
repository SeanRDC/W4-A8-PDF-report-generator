# PDF Report Generator (Little Shop)

A FastAPI backend that runs a complete **query → render → store → serve** reporting pipeline: it aggregates sales data from SQLite, renders a multi-page HTML template into an A4 PDF with Playwright (headless Chromium), stores the PDF on disk, and serves it by link with same-day idempotency.

## Dataset

**Option A — The Little Shop** (`report.db`)

- `orders` table (`id`, `customer`, `product`, `amount`, `created_at`) seeded with **200 randomized orders** across 5 customers, 5 iPhone products, amounts between `$5` and `$200`, and dates within the last 30 days.
- `reports` table (`id`, `path`, `created_at`) tracks generated PDF artifacts on disk so API responses only return lightweight JSON links instead of raw file bytes.
- `seed.py` is repeatable: it clears existing rows before inserting, so running it multiple times always produces exactly 200 orders.

## Project Structure

- `seed.py` — Creates `report.db` and seeds 200 randomized orders into `orders`.
- `queries.py` — Runs the SQL aggregation queries (`get_report_data()`).
- `render.py` — Builds the HTML report (`build_html()`) with print CSS (`@page`, `thead`, `tr { break-inside: avoid; }`) and renders it to A4 PDF via Playwright (`render_pdf()`).
- `main.py` — FastAPI server exposing health, report generation (with same-day idempotency + `force: true`), metadata lookup, and file download endpoints.

## How to Run

### 1. Install dependencies

```bash
pip install fastapi uvicorn playwright
playwright install chromium
```

### 2. Seed the database

```bash
python seed.py
```

Expected output:

```text
200
```

### 3. Start the API server

```bash
uvicorn main:app --reload
```

Verify the server is running:

```bash
curl -i http://localhost:8000/health
```

### API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Health check (`{"status": "ok"}`) |
| `POST` | `/reports` | Generates today's PDF report (`201 Created`) or returns today's existing report (`200 OK`). Pass `{"force": true}` to force a fresh report. |
| `GET` | `/reports/{report_id}` | Returns report metadata and download link (`404` if not found). |
| `GET` | `/reports/{report_id}/file` | Downloads the generated PDF file from disk (`404` if missing). |

## Aggregation SQL

The report is powered by four aggregation queries (plus the full orders list for the multi-page table) in `queries.py`:

```sql
-- 1. Total number of orders
SELECT COUNT(*) FROM orders;

-- 2. Total revenue
SELECT ROUND(SUM(amount), 2) FROM orders;

-- 3. Top 5 products by revenue
SELECT product, ROUND(SUM(amount), 2) AS total
FROM orders
GROUP BY product
ORDER BY total DESC
LIMIT 5;

-- 4. Orders per day for the last 7 days
SELECT created_at, COUNT(*) AS order_count
FROM orders
WHERE created_at >= date('now', '-7 days')
GROUP BY created_at
ORDER BY created_at ASC;
```

## Proof: Generate, Double-Click Idempotency, and Download

### 1. First `POST /reports` (generates a new PDF → `201 Created`)

```bash
curl -i -X POST http://localhost:8000/reports
```

```http
HTTP/1.1 201 Created
content-type: application/json

{"id":2,"file":"/reports/2/file"}
```

### 2. Second `POST /reports` on the same day (double-click → instant `200 OK`, same `id`, no duplicate file)

```bash
curl -i -X POST http://localhost:8000/reports
```

```http
HTTP/1.1 200 OK
content-type: application/json

{"id":2,"file":"/reports/2/file"}
```

### 3. Force a fresh report (`{"force": true}` → `201 Created`, new `id`)

```bash
curl -i -X POST http://localhost:8000/reports \
  -H "Content-Type: application/json" \
  -d '{"force": true}'
```

```http
HTTP/1.1 201 Created
content-type: application/json

{"id":3,"file":"/reports/3/file"}
```

### 4. Download the generated PDF by link

```bash
curl -o my-report.pdf http://localhost:8000/reports/3/file
```

Opening `my-report.pdf` displays a multi-page A4 report with repeating table headers and no rows split across page breaks.

## Design Notes

- **Stage 4 — Moving generation out of the request:** I would move PDF generation out of the HTTP request and into a background job as soon as reports grow large enough to take more than a few seconds or multiple users request reports concurrently, because keeping requests open ties up server workers, risks HTTP timeouts, and leaves users waiting.
- **Stage 5 — Idempotency:** The same-day check protects against duplicate work, duplicate database records, and duplicate PDF files caused by accidental double-clicks or automatic network retries. A real-world example where a missing idempotency check costs money is a checkout endpoint charging a customer's credit card twice (or an automated billing pipeline sending duplicate paid emails/SMS alerts to customers).

## Sample Output (Page 1)

![Little Shop Sales Report — Page 1](screenshot.png)
