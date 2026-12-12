---
title: DocuMind AI
emoji: 📄
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# DocuMind AI (FastAPI + Vanilla Frontend)

## Setup (important)

- Create a `.env` file in the repo root (do not commit it).
- Set `GOOGLE_API_KEY` in it.

## Backend

### Install

Use Python 3.11 or 3.12 (`faiss-cpu` may not have wheels for newer versions).
From the repo root:

```bash
pip install -r backend/requirements.txt
```

### OCR for scanned PDFs (optional)

If your PDFs are scanned/image-only, enable OCR:

```bash
pip install pytesseract pillow pymupdf
```

Install:
- Tesseract OCR
- Poppler (only required if you use `pdf2image`; with `pymupdf` installed it is usually not needed)

Environment variables (Windows examples):
- `TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe`
- `POPPLER_PATH=C:\poppler\Library\bin`

### Run

From the `backend/` folder:

```bash
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

The backend imports `app.*`, so it must run from inside `backend/`. Open
`http://127.0.0.1:8000` for the UI and `http://127.0.0.1:8000/health` for the health check.

Backend endpoints:
- `GET /health` health check
- `POST /upload-pdf` (multipart form field: `file`)
- `POST /rebuild-knowledge-base`
- `POST /ask` JSON: `{ "question": "..." }`
- `GET /history`
- `DELETE /history`

## Frontend

Serve the frontend with any static server (recommended):

```bash
cd frontend
python -m http.server 5173
```

Then open:
- `http://127.0.0.1:5173/`

The frontend expects the backend at:
- `http://127.0.0.1:8000`

## Hosting (free options)

One service hosts both the UI and the API: `backend/main.py` serves `frontend/` at `/`
and the API on the same origin, so there is no CORS setup and no second deployment.

### Render (free)

`render.yaml` deploys the backend from the repo root with the start command
`cd backend && uvicorn main:app`. Use **New → Blueprint** and pick this repo,
then enter `GOOGLE_API_KEY` when prompted. Render free needs no card.

The free instance has 512 MB RAM and 0.1 CPU, so the embedding model runs through
ONNX (`fastembed`) instead of PyTorch, and `render.yaml` sets
`EMBED_BATCH_SIZE=8`, `OCR_MODE=off` and `OMP_NUM_THREADS=1`. Keep uploaded PDFs
small (under ~20 pages) on the free instance.

### Docker Space on Hugging Face (needs PRO)

Since 2026, Docker and Gradio Spaces on CPU require a paid Hugging Face plan;
free accounts can only create Static Spaces or 2 ZeroGPU Gradio Spaces. If you
have PRO, `Dockerfile` in this repo builds a Space that bakes in
`all-MiniLM-L6-v2`, so uploads never wait for a model download.

1. Create a Space: **New Space → Docker → Blank**, name it `documind-ai`.
2. Push this repo to the Space:
	```bash
	git remote add hf https://huggingface.co/spaces/YOUR_USER/documind-ai
	git push hf main
	```
3. In **Settings → Variables and secrets**, add a secret `GOOGLE_API_KEY`.
4. Wait for the build, then open `https://YOUR_USER-documind-ai.hf.space`.

Notes about free hosting:
- Free instances have **ephemeral disk**. Uploads and rebuilt indexes reset when the service restarts.
- With Supabase Storage configured, uploaded PDFs and rebuilt artifacts are persisted automatically (see below).

## Persistent storage (recommended for hosted deployments)

### Supabase Storage (free)

1. Create a Supabase project.
2. Create a Storage bucket (example name: `rag-chatbot`).
3. Add the environment variables listed in the Render section.

What gets persisted when enabled:
- Uploaded PDFs are stored under `pdfs/` in the bucket.
- Knowledge-base artifacts are stored under `kb/` (chunks, metadata, vectors, FAISS index, manifest).
- Chat history is stored as a JSON blob at `history/chat_history.json`.

Security note:
- This backend uses the **service role key** to access Storage server-side. Do not expose it in the frontend.

## Data folders

- `data/raw_data/` uploaded PDFs
- `data/processed_data/` chunks + embeddings metadata
- `data/faiss_index/` FAISS index
