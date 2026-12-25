import base64, sqlite3
from contextlib import closing
from io import BytesIO
import cv2
import numpy as np
from fastapi import FastAPI, File, HTTPException, Response, UploadFile
from fpdf import FPDF
from src.inference import ROOT, predict

app = FastAPI(title="SolarSightAI")
DB = ROOT / "outputs" / "history.db"
DB.parent.mkdir(exist_ok=True)

def query(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        cur = con.execute(sql, args)
        return cur.fetchall(), cur.lastrowid

query("""CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, name TEXT,
         result TEXT, score REAL, time TEXT DEFAULT (datetime('now','localtime')),
         original BLOB, heatmap BLOB)""")

@app.post("/predict")
async def predict_cell(file: UploadFile = File(...)):
    data = await file.read()
    gray = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE) if data else None
    if gray is None:
        raise HTTPException(400, "Please upload a valid image.")
    score, overlay = predict(gray)
    result = "Potentially defective" if score > 0.5 else "Healthy"
    original = cv2.imencode(".png", gray)[1].tobytes()
    heatmap = cv2.imencode(".png", overlay)[1].tobytes()
    _, new_id = query("INSERT INTO history (name, result, score, original, heatmap) VALUES (?,?,?,?,?)",
                      (file.filename, result, score, original, heatmap))
    return {"id": new_id, "result": result, "defect_score": round(score, 3),
            "gradcam_png_base64": base64.b64encode(heatmap).decode()}

@app.get("/history")
def history():
    rows, _ = query("SELECT id, name, result, score, time FROM history ORDER BY id DESC LIMIT 10")
    return [dict(zip(["id", "name", "result", "score", "time"], r)) for r in rows]

@app.get("/report/{item_id}")
def report(item_id: int):
    rows, _ = query("SELECT name, result, score, time, original, heatmap FROM history WHERE id=?", (item_id,))
    if not rows:
        raise HTTPException(404, "Not found")
    name, result, score, time, original, heatmap = rows[0]
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, "SolarSightAI Inspection Report", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=12)
    safe_name = name.encode("latin-1", "replace").decode("latin-1")
    for line in [f"File: {safe_name}", f"Date: {time}", f"Result: {result}", f"Defect score: {score:.1%}"]:
        pdf.cell(0, 8, line, new_x="LMARGIN", new_y="NEXT")
    y = pdf.get_y() + 5
    pdf.image(BytesIO(original), x=10, y=y, w=90)
    pdf.image(BytesIO(heatmap), x=110, y=y, w=90)
    pdf.set_y(y + 95)
    pdf.multi_cell(0, 6, "Left: input image. Right: Grad-CAM. This is an AI screening aid, not a certified inspection.")
    return Response(bytes(pdf.output()), media_type="application/pdf",
                    headers={"Content-Disposition": f"attachment; filename=report_{item_id}.pdf"})
from fastapi.staticfiles import StaticFiles

if (ROOT / "frontend" / "dist").exists():
    app.mount("/", StaticFiles(directory=ROOT / "frontend" / "dist", html=True))