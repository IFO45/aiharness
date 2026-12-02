from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from brain import process_prompt

router = APIRouter()
HTML_PATH = Path(__file__).resolve().parent.parent / "static" / "index.html"

class PromptRequest(BaseModel):
    prompt: str

@router.get("/", response_class=HTMLResponse)
def serve_ui():
    return HTML_PATH.read_text(encoding="utf-8")

@router.post("/chat")
def send_message(req: PromptRequest):
    try:
        return process_prompt(req.prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"{type(e).__name__}: {e}")