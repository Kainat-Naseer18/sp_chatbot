# backend/

FastAPI app that answers a question from retrieved lecture chunks. Root rules in `../CLAUDE.md` still apply.

## Flow
question -> hybrid search (semantic top 10 + BM25 top 10, merged with Reciprocal Rank Fusion -> top 5) -> if best score is below the threshold, reply "not covered" and hand off to support -> else build prompt (style guide + few-shot transcript excerpts + chunks + question) -> `generate(prompt)` -> answer in the student's language + source link `youtu.be/ID?t=seconds`.

## Layout (planned)
- `main.py`: FastAPI app, SSE streaming endpoint, CORS
- `search.py`: semantic + BM25 + RRF
- `prompt.py`: prompt building
- `llm.py`: the single `generate(prompt)` function; Gemini free tier now, Ollama `qwen2.5:3b` fallback, chosen by `LLM_PROVIDER` in `.env`

## Rules
- Answer only from retrieved chunks; never invent content.
- API keys only from `.env`; CORS restricted to `ALLOWED_ORIGINS`.
- Log every chat: question, chunks, answer, thumbs up/down.
- Plain functions, no LangChain. Tests with pytest.

## Current state
Nothing implemented yet.
