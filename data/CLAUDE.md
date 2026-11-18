# data/

Generated files only. Root rules in `../CLAUDE.md` still apply.

## Folders
- `audio/`: downloaded mp3 files (git-ignored)
- `transcripts/`: Whisper JSON, list of `{start, end, text}` per video
- `manual/`: hand-pasted Hindi transcripts, one `<video_id>.txt` per video (never committed)
- `transcripts_yt/`: JSON from `ingest/parse_manual.py`, `{video_id, source, segments}` per video (generated, not committed)
- `chroma/`: ChromaDB store (git-ignored)

## Rules
- Do not hand-edit generated files; re-run the ingest step instead.
- Audio and Chroma are never committed. Small test transcripts may be, if needed for tests.
- Everything here can be rebuilt from the YouTube videos with `ingest/`.

## Current state
`manual/` has 5 pasted transcripts; `transcripts_yt/` holds their parsed JSON (local only).
