from datetime import datetime
from queries import get_report_data
from render import render_pdf
import sqlite3
from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
import os
from pydantic import BaseModel

app = FastAPI()

def init_db():
    con = sqlite3.connect("report.db")
    cur = con.cursor()
    
    cur.execute(
        """CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    
    con.commit()
    con.close()
    
# Calling it so it runs automatically when uvicorn loads main.py
init_db()

# The pydantic basemodel to parse and automatically validate JSON bodies
class ReportRequest(BaseModel):
    force: bool = False

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/reports", status_code=201)
def create_report(response: Response, body: ReportRequest | None = None):
    force = body.force if body else False
    
    today = datetime.now().strftime("%Y-%m-%d")
    con = sqlite3.connect("report.db")
    cur = con.cursor()
    
    if not force:
        cur.execute(
            "SELECT id, path FROM reports WHERE created_at = ? ORDER BY id DESC LIMIT 1", (today,)
        )
        existing= cur.fetchone()
        
        if existing is not None and os.path.exists(existing[1]):
            con.close()
            response.status_code = 200
            return {
                "id": existing[0],
                "file": f"/reports/{existing[0]}/file"
            }
    
    data = get_report_data()
    
    cur.execute(
    " INSERT INTO reports (path, created_at) VALUES (?, ?)", ("", today)
    )
    
    report_id = cur.lastrowid
    
    file_path = f"reports/{report_id}.pdf"
    
    render_pdf(data, file_path)
    
    cur.execute(
        "UPDATE reports SET path = ? WHERE id = ?", (file_path, report_id)
    )
    
    con.commit()
    con.close()
    return {
        "id": report_id,
        "file": f"/reports/{report_id}/file"
    }
    
@app.get("/reports/{report_id}")
def get_report(report_id: int):
    con = sqlite3.connect("report.db")
    cur = con.cursor()
    
    cur.execute(
        "SELECT id, path, created_at FROM reports WHERE id = ?", (report_id,)
    )
    row = cur.fetchone()
    con.close()
    
    if row is None:
        raise HTTPException(status_code=404, detail="Report not found")
    else:
        return {
            "id": row[0],
            "path": row[1],
            "created_at": row[2],
            "file": f"/reports/{row[0]}/file"
        }
        
@app.get("/reports/{report_id}/file")
def get_report_file(report_id: int):
    con = sqlite3.connect("report.db")
    cur = con.cursor()
    
    cur.execute(
            "SELECT path FROM reports WHERE id = ?", (report_id,)
        )
    
    row = cur.fetchone()
    con.close()
    
    if row is None or not os.path.exists(row[0]):
        raise HTTPException(status_code=404, detail="Report file not found")
    else:
        return FileResponse(row[0], media_type="application/pdf", filename=f"report-{report_id}.pdf")