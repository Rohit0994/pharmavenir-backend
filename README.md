---
title: PharmAvenir Backend
emoji: 💊
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
---

# PharmAvenir Chatbot Backend

FastAPI + ChromaDB + Gemini RAG service powering the chatbot widget on
[PharmAvenir](https://rohit0994.github.io/pharmavenir/).

## Endpoints
- `GET /` — health check
- `POST /ask` — body `{"question": "..."}` → `{"answer": "...", "sources": [...]}`

## Local development

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Create .env with: GEMINI_API_KEY=your_key
python extract_content.py     # rebuild content/data.json from PharmAvenir HTML
python build_db.py            # rebuild chroma_db/ vector store
uvicorn main:app --reload     # http://localhost:8000
```

## Deployment

Deployed automatically to Render.com via [`render.yaml`](render.yaml).  
The `GEMINI_API_KEY` is set via Render's Environment Variables (never committed).
