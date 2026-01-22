from fastapi import FastAPI, UploadFile, File
from app.ocr import extract_text_from_file
from app.structurer import structure_report
from app.analyzer import analyze_tests

import time

app = FastAPI(title="AI-Powered Medical Report Analyzer")

@app.post("/analyze")
async def analyze_report(file: UploadFile = File(...)):
    start = time.time()

    file_bytes = await file.read()
    raw_text = extract_text_from_file(file_bytes, file.filename)
    print(f"OCR done in {time.time() - start:.2f}s")

    

    tests = structure_report(raw_text)
    print("PARSED TESTS:\n", tests)
    print(f"Structured done in {time.time() - start:.2f}s")

    analysis = analyze_tests(tests)
    print(f"Analysis done in {time.time() - start:.2f}s")

    return {
        "results": analysis,
        "disclaimer": "Educational only. Consult a qualified doctor."
    }
