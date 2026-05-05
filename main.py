"""
main.py — FastAPI server.

Exposes:
  GET  /          health check
  POST /ask       body: {"question": "..."}  ->  {"answer": "...", "sources": [...]}

Run locally:
  uvicorn main:app --reload

Then open http://localhost:8000  or  http://localhost:8000/docs (Swagger UI).
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from rag_engine import ask

app = FastAPI(title="PharmAvenir Chatbot API", version="1.0.0")

# CORS — allow the GitHub Pages site (and localhost for testing) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://rohit0994.github.io",
        "http://localhost",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


class Question(BaseModel):
    question: str


@app.get("/")
def root() -> dict:
    return {"status": "ok", "message": "PharmAvenir Chatbot API is running"}


@app.post("/ask")
def ask_endpoint(payload: Question) -> dict:
    return ask(payload.question)
