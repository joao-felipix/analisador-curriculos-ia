"""Analisador de currículos com IA — back-end FastAPI."""
import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .ai_client import analyze_with_ai
from .analyzer import analyze_locally
from .pdf_utils import extract_text_from_pdf

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "analyses"
DATA_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Analisador de Currículos com IA", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "analisador-curriculos-ia"}


@app.post("/api/analyze")
async def analyze(
    file: UploadFile = File(...),
    job_description: str = Form(""),
    provider: str = Form("auto"),
    api_key: str = Form(""),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Envie um arquivo PDF.")
    raw = await file.read()
    if len(raw) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="O PDF deve ter no máximo 5 MB.")
    text = extract_text_from_pdf(raw)
    if len(text.strip()) < 50:
        raise HTTPException(
            status_code=400,
            detail="Não consegui ler o texto desse PDF. Envie um PDF com texto selecionável, não só imagem.",
        )

    local = analyze_locally(text, job_description)
    ai = await analyze_with_ai(text, job_description, provider=provider, api_key=api_key or None)

    # A IA manda quando funciona; o local sempre garante um resultado.
    result = ai if ai else local
    if ai:
        # Completa campos que a IA possa ter deixado vazios com a análise local.
        for key, value in local.items():
            if not result.get(key):
                result[key] = value
        result["fonte"] = ai.get("fonte", "ia")
    else:
        result["fonte"] = "local"

    result["id"] = uuid.uuid4().hex[:12]
    result["arquivo"] = file.filename
    result["criado_em"] = datetime.now(timezone.utc).isoformat()
    result["texto_extraido_chars"] = len(text)

    out = DATA_DIR / f"{result['id']}.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


@app.get("/api/analyses")
def list_analyses():
    items = []
    for path in sorted(DATA_DIR.glob("*.json"), reverse=True):
        try:
            items.append(json.loads(path.read_text(encoding="utf-8")))
        except Exception:
            continue
    return {"analyses": items}


@app.get("/api/analyses/{analysis_id}")
def get_analysis(analysis_id: str):
    path = DATA_DIR / f"{analysis_id}.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Análise não encontrada.")
    return json.loads(path.read_text(encoding="utf-8"))


# Front-end React (build de produção, quando existir)
frontend_dist = BASE_DIR / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")


@app.get("/")
def root():
    index = frontend_dist / "index.html"
    if index.exists():
        return FileResponse(index)
    return {
        "servico": "Analisador de Currículos com IA",
        "docs": "/docs",
        "health": "/api/health",
        "como_usar": "POST /api/analyze com um PDF (campo 'file') e, opcional, 'job_description'.",
    }
