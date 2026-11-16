# eval/

Test questions and LangSmith scripts to measure answer quality. Root rules in `../CLAUDE.md` still apply.

## Purpose
- Dataset of test questions with expected source video/timestamp.
- LangSmith tracing, datasets and experiments (keys come from `.env`: `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`).
- Compare changes (Whisper settings, chunk size, retrieval, prompt) by experiment, not by feel.

## Rules
- Include questions that are **not** covered by the lectures, to check the "not covered" hand-off.
- Include Urdu, English and mixed questions.
- Never commit API keys.

## Current state
Nothing implemented yet.
