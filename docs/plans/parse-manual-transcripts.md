# Plan: parse manual transcripts

- [ ] 1. Write failing tests in `tests/test_parse_manual.py` (timestamp forms, glued label, plain format,
      comments, continuation lines, end = next start, backwards timestamps, JSON shape).
- [ ] 2. Implement `ingest/parse_manual.py` until tests pass.
- [ ] 3. Run on the 5 files in `data/manual/`; print count, last timestamp, first 5 lines; sanity-check.
- [ ] 4. Update `ingest/CLAUDE.md`, `data/CLAUDE.md`; commit code only (no data); open PR.
