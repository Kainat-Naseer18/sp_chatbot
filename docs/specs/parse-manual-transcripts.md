# Spec: parse hand-pasted Hindi transcripts

Captions could not be downloaded on the dev machine, so Hindi (Devanagari) transcripts
were pasted by hand from YouTube's transcript panel into `data/manual/<video_id>.txt`.

## Input format (observed)
One segment per line. The timestamp is glued to YouTube's spoken label, then the text:
`0:000 secondsअ इसमें…`, `1:001 minute[संगीत]`, `1:17:501 hour, 17 minutes, 50 seconds…`.
Plain `57:21 text` / `1:02:15 text` is also accepted. Lines starting with `#` and blank lines are ignored.
A line with no timestamp is treated as a wrapped continuation of the previous segment.

## Output: `ingest/parse_manual.py`
`data/transcripts_yt/<id>.json`: `{"video_id", "source": "hi", "segments": [{"start", "end", "text"}]}`

- `start` in seconds, parsed from `m:ss`, `mm:ss` or `h:mm:ss`.
- `end` = the next segment's start. The last segment has no next start, so its `end` = its `start`.
- If a timestamp goes backwards, `end` is clamped to `start` and a warning is printed.
- File stem is the video id. If `data/videos.json` exists as `{"<file stem>": "<video id>"}` it maps stems to ids
  (it does not exist today, so this is optional and untested against a real file).
- Prints per video: segment count, last timestamp, first 5 lines.

## Out of scope
Chunking, indexing, committing data files, dropping `[संगीत]`-style tags (kept as text for now).
