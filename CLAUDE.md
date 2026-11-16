# Kainat: AI Course Assistant for Seed Programming

## Goal
A website chatbot that answers student questions from 100+ recorded YouTube lectures,
in the instructor's tone (mixed Urdu/English), with a link to the source lecture and timestamp.
v1 scope: lecture Q&A only (no pricing/FAQ routing yet).

## Stack (all free/local for development)
- Backend: FastAPI + Uvicorn (Python), SSE streaming
- Frontend: React (Vite) chat widget, built as one JS bundle to embed on any site
- Vector store: ChromaDB; keyword search: BM25 (rank_bm25)
- Embeddings: bge-m3 or multilingual-e5-small (sentence-transformers, CPU)
- Transcription: yt-dlp + faster-whisper large-v3, run on free Colab GPU (not locally)
- LLM: behind one function `generate(prompt)`; Gemini free tier now, Ollama (qwen2.5:3b) fallback
- Evaluation: LangSmith (tracing, datasets, experiments)

## Pipeline
Offline: YouTube -> audio (mp3) -> Whisper transcript JSON (start, end, text) ->
chunks (300-500 tokens, 15% overlap, cut at sentence ends, with metadata:
course, video_title, video_id, start, end) -> embeddings -> Chroma + BM25 index.
Online: question -> hybrid search (semantic top 10 + BM25 top 10, merged with
Reciprocal Rank Fusion -> top 5) -> if best score below threshold, reply "not covered"
and hand off to support -> else prompt (style guide + few-shot transcript excerpts +
chunks + question) -> answer in the student's language + source link (youtu.be/ID?t=seconds).

## Rules
- Answer only from retrieved chunks; never invent content.
- Lectures are mixed Urdu/English; keep technical terms in English.
- Keep API keys in .env, never in the frontend. Restrict CORS to the client's domain.
- Log every chat (question, chunks, answer, thumbs up/down).

## Constraints
- Dev machine: 8 GB RAM, no GPU, so no large local models. Run Whisper on Colab.
- Keep it simple: plain Python functions, no LangChain.

## Suggested layout
ingest/ (download, transcribe, chunk, index)  backend/ (FastAPI app, search, prompt, llm.py)
widget/ (React)  eval/ (test questions, LangSmith scripts)  data/ (audio, transcripts, chroma)

Each folder (ingest, backend, widget, eval, data) has its own CLAUDE.md with that area's rules and current state.
When a feature changes an area, update that folder's CLAUDE.md too (layout, rules, "Current state").

## Current status
Planning done. Next: transcribe 3 test videos and compare Whisper settings.