# ingest/

Offline pipeline: YouTube -> audio -> transcript -> chunks -> indexes. Root rules in `../CLAUDE.md` still apply.

## Steps (plain Python functions, one module per step)
1. **download**: yt-dlp, audio only (mp3) into `data/audio/`
2. **transcribe**: faster-whisper large-v3, **run on Colab GPU, never locally**. Output JSON per video: list of `{start, end, text}` into `data/transcripts/`
2b. **parse_manual** (`parse_manual.py`): when captions cannot be downloaded, Hindi transcripts pasted by hand into `data/manual/<id>.txt` (YouTube transcript panel format, timestamp glued to its spoken label) become `data/transcripts_yt/<id>.json` as `{video_id, source: "hi", segments: [{start, end, text}]}`. `end` = next segment start; the last segment has `end = start`. Tests: `tests/test_parse_manual.py`.
3. **chunk**: 300-500 tokens, 15% overlap, cut at sentence ends. Metadata per chunk: `course, video_title, video_id, start, end`
4. **index**: embed (bge-m3 or multilingual-e5-small, CPU) into Chroma at `data/chroma/`, and build the BM25 index

## Rules
- Lectures are mixed Urdu/English; keep technical terms in English, do not strip or "fix" Urdu text.
- Each step reads the previous step's files, so steps can be re-run independently.
- Dev machine has 8 GB RAM: embed in small batches.
- No LangChain.

## Current state
`parse_manual.py` is implemented and tested. Hand-pasted Hindi transcripts for 5 videos parse cleanly. Chunk and index steps are not built yet.
