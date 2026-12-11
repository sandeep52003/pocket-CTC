from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from .calculator import calculate
from .models import SalaryInput
from .rules import load_rules

app = FastAPI(title="Pocket CTC 2.0", version="2.0.0", description="Pan-India CTC to in-hand salary estimator")
ROOT = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

@app.get("/", response_class=HTMLResponse)
def home():
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/api/metadata")
def metadata():
    rules = load_rules()
    return {"financial_year": rules["tax"]["financial_year"], "states": list(rules["states"].keys()), "cities": rules["cities"]}

@app.post("/api/calculate")
def calculate_salary(data: SalaryInput):
    try:
        return calculate(data)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@app.get("/health")
def health():
    return {"status": "ok", "version": "2.0.0"}
