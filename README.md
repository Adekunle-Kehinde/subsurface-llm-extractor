# Subsurface LLM Extractor

Local FastAPI service that turns unstructured drilling and well reports into Pydantic-validated JSON and CSV tables using **Ollama** (e.g., `llama3.2:3b`).

## Quickstart

```bash
ollama pull llama3.2:3b
ollama serve
pip install -r requirements.txt
uvicorn app.main:app --reload