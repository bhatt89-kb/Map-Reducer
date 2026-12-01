import csv
import os
import re
import shutil
import subprocess
import sys
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(title="MapReduce Duplicate Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_CSV = os.path.join(ROOT_DIR, "data", "customers_large.csv")
OUTPUT_DIR = os.path.join(ROOT_DIR, "output")


class GenerateRunRequest(BaseModel):
    rows: int = 25000


def parse_summary() -> dict:
    summary_path = os.path.join(OUTPUT_DIR, "summary_report.txt")
    if not os.path.exists(summary_path):
        return {}

    with open(summary_path, "r", encoding="utf-8") as f:
        text = f.read()

    def get_num(label: str):
        m = re.search(rf"{re.escape(label)}\s*:\s*([\d,\.]+)", text)
        if not m:
            return 0
        val = m.group(1).replace(",", "")
        return float(val) if "." in val else int(val)

    counters = {}
    for line in text.splitlines():
        if line.strip().startswith("- "):
            k, v = line.strip()[2:].split(":", 1)
            counters[k.strip()] = int(v.strip().replace(",", ""))

    return {
        "total_records": get_num("Total Input Records"),
        "blocks_created": get_num("Total Blocks Created"),
        "unique_records": get_num("Unique Clean Records"),
        "exact_duplicates": get_num("Exact Duplicates Found"),
        "fuzzy_duplicates": get_num("Fuzzy Duplicates Found"),
        "total_duplicates": get_num("Total Duplicates"),
        "execution_time": get_num("Execution Time"),
        "counters": counters,
    }


def read_csv_sample(path: str, limit: int = 100) -> list:
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i >= limit:
                break
            rows.append(row)
    return rows


def execute_pipeline() -> str:
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT_DIR, "scripts", "run_local_mapreduce.py")],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        raise HTTPException(status_code=500, detail=proc.stderr or "MapReduce execution failed")
    return proc.stdout


@app.get("/api/results")
def get_results():
    return {
        "summary": parse_summary(),
        "duplicates_sample": read_csv_sample(os.path.join(OUTPUT_DIR, "detected_duplicates.csv"), limit=150),
        "clean_sample": read_csv_sample(os.path.join(OUTPUT_DIR, "deduplicated_clean.csv"), limit=100),
        "benchmark": read_csv_sample(os.path.join(OUTPUT_DIR, "benchmark_results.csv"), limit=20),
    }


@app.post("/api/generate-and-run")
def generate_and_run(req: GenerateRunRequest):
    if req.rows < 100 or req.rows > 500000:
        raise HTTPException(status_code=400, detail="Rows must be between 100 and 500,000")

    gen_proc = subprocess.run(
        [sys.executable, os.path.join(ROOT_DIR, "data", "generate_dataset.py"), "--rows", str(req.rows)],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if gen_proc.returncode != 0:
        raise HTTPException(status_code=500, detail=gen_proc.stderr)

    logs = execute_pipeline()
    return {"logs": logs, "results": get_results()}


@app.post("/api/upload-and-run")
async def upload_and_run(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a valid .csv file")

    os.makedirs(os.path.dirname(DATA_CSV), exist_ok=True)
    with open(DATA_CSV, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    logs = execute_pipeline()
    return {"logs": logs, "results": get_results()}


@app.get("/api/download/{filename}")
def download_file(filename: str):
    allowed = {"deduplicated_clean.csv", "detected_duplicates.csv", "summary_report.txt", "benchmark_results.csv"}
    if filename not in allowed:
        raise HTTPException(status_code=404, detail="File not available")
    file_path = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not generated yet")
    return FileResponse(file_path, filename=filename)