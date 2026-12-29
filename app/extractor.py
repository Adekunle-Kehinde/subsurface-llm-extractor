import time
from dataclasses import dataclass
from ollama import Client
from pydantic import ValidationError
from app.schemas import DrillingReportExtraction


@dataclass
class ExtractionResult:
    data: DrillingReportExtraction
    model: str
    latency_s: float
    attempts: int


class LocalReportExtractor:
    def __init__(self, model: str = "llama3.2:3b", host: str = "http://localhost:11434"):
        self.model = model
        self.client = Client(host=host)

    def extract(self, report_text: str, max_retries: int = 2) -> ExtractionResult:
        start = time.perf_counter()
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a data extraction engine. Extract structured drilling/log "
                    "fields strictly from the provided text. Do not invent measurements; "
                    "use null if missing."
                ),
            },
            {"role": "user", "content": report_text},
        ]

        last_error: Exception | None = None
        schema = DrillingReportExtraction.model_json_schema()

        for attempt in range(1, max_retries + 2):
            response = self.client.chat(
                model=self.model,
                messages=messages,
                format=schema,
                options={"temperature": 0},
            )
            raw_content = response.message.content or ""
            try:
                parsed = DrillingReportExtraction.model_validate_json(raw_content)
                return ExtractionResult(
                    data=parsed,
                    model=self.model,
                    latency_s=round(time.perf_counter() - start, 3),
                    attempts=attempt,
                )
            except ValidationError as exc:
                last_error = exc
                messages.append({"role": "assistant", "content": raw_content})
                messages.append(
                    {
                        "role": "user",
                        "content": f"Your JSON failed validation: {exc}. Return valid JSON matching the schema.",
                    }
                )

        raise RuntimeError(f"Extraction failed after {max_retries + 1} attempts: {last_error}")