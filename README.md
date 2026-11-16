# Kainat: AI Course Assistant for Seed Programming

A website chatbot that answers student questions from 100+ recorded YouTube lectures, in the instructor's tone (mixed Urdu/English), and links to the source lecture at the exact timestamp.

**v1 scope:** lecture Q&A only (no pricing/FAQ routing yet).

## How it works

**Offline (ingest):**
YouTube -> audio (mp3) -> Whisper transcript JSON (start, end, text) -> chunks (300-500 tokens, 15% overlap, cut at sentence ends, with metadata) -> embeddings -> Chroma + BM25 index.

**Online (per question):**
1. Hybrid search: semantic top 10 + BM25 top 10, merged with Reciprocal Rank Fusion, keep top 5.
2. If the best score is below the threshold, reply "not covered" and hand off to support.
3. Otherwise build a prompt (style guide + few-shot transcript excerpts + chunks + question) and answer in the student's language with a source link (`youtu.be/ID?t=seconds`).

## Stack

| Part | Tech |
|------|------|
| Backend | FastAPI + Uvicorn, SSE streaming |
| Frontend | React (Vite) chat widget, built as one JS bundle to embed on any site |
| Vector store / keyword search | ChromaDB / BM25 (`rank_bm25`) |
| Embeddings | bge-m3 or multilingual-e5-small (sentence-transformers, CPU) |
| Transcription | yt-dlp + faster-whisper large-v3, run on free Colab GPU |
| LLM | behind one function `generate(prompt)`: Gemini free tier, Ollama (`qwen2.5:3b`) fallback |
| Evaluation | LangSmith (tracing, datasets, experiments) |

## Project layout

```
ingest/    download, transcribe, chunk, index
backend/   FastAPI app, search, prompt, llm.py
widget/    React chat widget
eval/      test questions, LangSmith scripts
data/      audio, transcripts, chroma (not committed)
```

## Setup

Requirements: Python 3.11+, Node.js LTS, ffmpeg.

```bash
# Python environment
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt

# Widget
cd widget
npm install
```

Create a `.env` in the project root (never commit it):

```
GEMINI_API_KEY=
LANGSMITH_API_KEY=
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=kainat
ALLOWED_ORIGINS=http://localhost:5173
LLM_PROVIDER=gemini
OLLAMA_MODEL=qwen2.5:3b
```

Optional fallback LLM: install [Ollama](https://ollama.com) and run `ollama pull qwen2.5:3b`.

## Running

```bash
# Widget dev server
cd widget
npm run dev
```

The backend is not built yet. When it is, it will run with `uvicorn backend.main:app --reload`.

Whisper transcription is run on Colab (the dev machine has no GPU), not locally.

## Rules

- Answer only from retrieved chunks; never invent content.
- Keep technical terms in English; answer in the student's language.
- API keys live in `.env`, never in the frontend. CORS is restricted to the client's domain.
- Every chat is logged (question, chunks, answer, thumbs up/down).
- Keep it simple: plain Python functions, no LangChain.

## Status

Planning done. Next: transcribe 3 test videos and compare Whisper settings.
