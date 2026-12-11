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

Use Python 3.11 or 3.12 (`faiss-cpu` and `torch` have no wheels for 3.14 yet).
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

### Docker Space on Hugging Face (recommended)

The embedding model needs roughly 1 GB of RAM, which is more than a 512 MB free
Render instance provides. A free CPU Space has far more headroom.

1. Create a Space: **New Space → Docker → Blank**, name it `documind-ai`.
2. Push this repo to the Space:
	```bash
	git remote add hf https://huggingface.co/spaces/YOUR_USER/documind-ai
	git push hf main
	```
3. In **Settings → Variables and secrets**, add a secret `GOOGLE_API_KEY`.
4. Wait for the build, then open `https://YOUR_USER-documind-ai.hf.space`.

The image installs dependencies and bakes in `all-MiniLM-L6-v2`, so the first
upload does not wait for a model download.

### Render

`render.yaml` deploys the backend from the repo root with the start command
`cd backend && uvicorn main:app`. Use **New → Blueprint** and pick this repo.

Set `GOOGLE_API_KEY` when prompted. The free plan has 512 MB RAM; if the service
restarts during an upload, move to a larger instance or to a Docker Space.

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
