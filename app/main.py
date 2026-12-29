from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.extractor import LocalReportExtractor
from app.schemas import DrillingReportExtraction

app = FastAPI(title="Subsurface LLM Extractor", version="0.1.0")
extractor = LocalReportExtractor(model="llama3.2:3b")


class ExtractRequest(BaseModel):
    report_text: str
    model: str | None = None


class ExtractResponse(BaseModel):
    model: str
    latency_s: float
    attempts: int
    extraction: DrillingReportExtraction


@app.get("/health")
def health():
    return {"status": "ok", "default_model": extractor.model}


@app.post("/extract", response_model=ExtractResponse)
def extract_report(req: ExtractRequest):
    if not req.report_text.strip():
        raise HTTPException(status_code=400, detail="report_text cannot be empty")

    target = extractor if not req.model else LocalReportExtractor(model=req.model)
    try:
        result = target.extract(req.report_text)
    except RuntimeError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return ExtractResponse(
        model=result.model,
        latency_s=result.latency_s,
        attempts=result.attempts,
        extraction=result.data,
    )