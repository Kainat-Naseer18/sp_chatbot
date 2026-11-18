"""Convert hand-pasted Hindi transcripts into transcript JSON.

Reads data/manual/<video_id>.txt (pasted from YouTube's transcript panel) and writes
data/transcripts_yt/<video_id>.json as
{"video_id", "source": "hi", "segments": [{"start", "end", "text"}]}.

Line format: the timestamp is glued to YouTube's spoken label, then the text, e.g.
  0:000 secondsअ इसमें मैं
  1:001 minute[संगीत]
  1:17:501 hour, 17 minutes, 50 secondsबेटा? चल जी।
Plain "57:21 text" / "1:02:15 text" also works. Lines starting with '#' and blank
lines are ignored. A line with no timestamp continues the previous segment.

end = the next segment's start. The last segment has no next start, so end = start.

If data/videos.json exists as {"<file stem>": "<video id>"}, it maps stems to ids.

Usage: python ingest/parse_manual.py [manual_dir] [out_dir]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINE_RE = re.compile(
    r"^(?P<ts>\d+:\d{2}(?::\d{2})?)"
    r"(?:\d+ hours?(?:, )?)?(?:\d+ minutes?(?:, )?)?(?:\d+ seconds?)?"
    r"\s*(?P<text>.*)$"
)


def parse_timestamp(ts):
    """'m:ss', 'mm:ss' or 'h:mm:ss' -> seconds."""
    seconds = 0
    for part in ts.split(":"):
        seconds = seconds * 60 + int(part)
    return seconds


def parse_line(line):
    """Return (start_seconds, text), or None if the line has no timestamp."""
    m = LINE_RE.match(line.strip())
    if not m:
        return None
    return parse_timestamp(m.group("ts")), m.group("text").strip()


def parse_lines(lines):
    """Return [{"start", "end", "text"}] from pasted lines."""
    starts, texts = [], []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parsed = parse_line(line)
        if parsed is None:
            if texts:  # wrapped continuation of the previous segment
                texts[-1] = f"{texts[-1]} {line}".strip()
            continue
        starts.append(parsed[0])
        texts.append(parsed[1])
    segments = []
    for i, (start, text) in enumerate(zip(starts, texts)):
        end = max(starts[i + 1], start) if i + 1 < len(starts) else start
        segments.append({"start": start, "end": end, "text": text})
    return segments


def build_transcript(path, video_id):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return {"video_id": video_id, "source": "hi", "segments": parse_lines(lines)}


def fmt_time(seconds):
    h, rest = divmod(int(seconds), 3600)
    m, s = divmod(rest, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def load_id_map(root):
    path = root / "data" / "videos.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    manual_dir = Path(argv[1]) if len(argv) > 1 else ROOT / "data" / "manual"
    out_dir = Path(argv[2]) if len(argv) > 2 else ROOT / "data" / "transcripts_yt"
    out_dir.mkdir(parents=True, exist_ok=True)
    id_map = load_id_map(ROOT)
    files = sorted(manual_dir.glob("*.txt"))
    if not files:
        print(f"No .txt files found in {manual_dir}")
        return 1
    for path in files:
        video_id = id_map.get(path.stem, path.stem)
        data = build_transcript(path, video_id)
        segs = data["segments"]
        (out_dir / f"{video_id}.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        backwards = sum(1 for a, b in zip(segs, segs[1:]) if b["start"] < a["start"])
        print(f"\n{video_id} | segments: {len(segs)} | last timestamp: "
              f"{fmt_time(segs[-1]['start']) if segs else 'n/a'}")
        if backwards:
            print(f"  WARNING: {backwards} timestamp(s) go backwards")
        for seg in segs[:5]:
            print(f"  [{fmt_time(seg['start'])}-{fmt_time(seg['end'])}] {seg['text']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
