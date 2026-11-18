"""Compare Whisper transcript settings A/B/C for each test video.

Settings: A = auto-detect language, B = language "ur",
          C = language "ur" + prompt in the instructor's style.

Reads data/transcripts/<video_id>_<A|B|C>.json, each shaped
{"language": ..., "segments": [{"start", "end", "text"}]}.

Prints, per video: the first 3 minutes of each setting, a summary table, and
counts of English technical terms. It does not pick a winner.

Usage: python ingest/compare.py [transcripts_dir]
"""
import json
import re
import sys
from pathlib import Path

DEFAULT_DIR = Path(__file__).resolve().parent.parent / "data" / "transcripts"
SETTINGS = ["A", "B", "C"]
PREVIEW_SECONDS = 180
MIN_REPEATS = 3

TECH_TERMS = [
    "loop", "for", "while", "if", "else", "function", "variable", "list",
    "string", "array", "integer", "float", "boolean", "print", "input",
    "return", "class", "object", "dictionary", "tuple", "set", "index",
    "value", "type", "condition", "operator", "parameter", "argument",
    "method", "module", "import", "code", "error", "python", "data",
]


def load_transcripts(folder):
    """Return {video_id: {setting: data}} from <video_id>_<A|B|C>.json files."""
    videos = {}
    for path in sorted(folder.glob("*_[ABC].json")):
        video_id, setting = path.stem.rsplit("_", 1)
        with open(path, encoding="utf-8") as f:
            videos.setdefault(video_id, {})[setting] = json.load(f)
    return videos


def fmt_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"


def word_count(segments):
    return sum(len(seg["text"].split()) for seg in segments)


def normalize(text):
    return re.sub(r"\s+", " ", text).strip()


def find_repeats(segments, min_repeats=MIN_REPEATS):
    """Runs of identical consecutive segment text: [(start, count, text)]."""
    runs = []
    i = 0
    while i < len(segments):
        text = normalize(segments[i]["text"])
        j = i
        while j + 1 < len(segments) and normalize(segments[j + 1]["text"]) == text:
            j += 1
        count = j - i + 1
        if text and count >= min_repeats:
            runs.append((segments[i]["start"], count, text))
        i = j + 1
    return runs


def count_terms(segments, terms=TECH_TERMS):
    """Case-insensitive whole-word counts (plurals allowed) of English terms."""
    text = " ".join(seg["text"] for seg in segments)
    counts = {}
    for term in terms:
        pattern = rf"(?<![A-Za-z]){re.escape(term)}(?:s|es)?(?![A-Za-z])"
        counts[term] = len(re.findall(pattern, text, flags=re.IGNORECASE))
    return counts


def latin_word_share(segments):
    words = " ".join(seg["text"] for seg in segments).split()
    if not words:
        return 0, 0.0
    latin = sum(1 for w in words if re.search(r"[A-Za-z]", w))
    return latin, 100.0 * latin / len(words)


def print_preview(video_id, available):
    for setting in SETTINGS:
        print(f"\n--- {video_id} | setting {setting} | first {PREVIEW_SECONDS // 60} min ---")
        if setting not in available:
            print("(file missing)")
            continue
        for seg in available[setting]["segments"]:
            if seg["start"] >= PREVIEW_SECONDS:
                break
            print(f"[{fmt_time(seg['start'])}] {seg['text'].strip()}")


def print_summary(video_id, available):
    print(f"\n=== Summary: {video_id} ===")
    print(f"{'Set':<4}{'Language':<10}{'Segments':>9}{'Words':>8}{'Latin words':>13}{'Latin %':>9}{'Repeats':>9}")
    for setting in SETTINGS:
        if setting not in available:
            print(f"{setting:<4}(file missing)")
            continue
        data = available[setting]
        segs = data["segments"]
        latin, share = latin_word_share(segs)
        repeats = find_repeats(segs)
        print(f"{setting:<4}{str(data.get('language')):<10}{len(segs):>9}"
              f"{word_count(segs):>8}{latin:>13}{share:>8.1f}%{len(repeats):>9}")
    for setting in SETTINGS:
        if setting not in available:
            continue
        for start, count, text in find_repeats(available[setting]["segments"]):
            print(f"  repeat in {setting}: x{count} at {fmt_time(start)}: {text[:80]!r}")


def print_terms(video_id, available):
    print(f"\n=== English technical terms: {video_id} ===")
    present = [s for s in SETTINGS if s in available]
    counts = {s: count_terms(available[s]["segments"]) for s in present}
    print(f"{'term':<12}" + "".join(f"{s:>6}" for s in present))
    for term in TECH_TERMS:
        row = [counts[s][term] for s in present]
        if any(row):
            print(f"{term:<12}" + "".join(f"{n:>6}" for n in row))
    print(f"{'TOTAL':<12}" + "".join(f"{sum(counts[s].values()):>6}" for s in present))


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    folder = Path(argv[1]) if len(argv) > 1 else DEFAULT_DIR
    videos = load_transcripts(folder)
    if not videos:
        print(f"No <video_id>_<A|B|C>.json files found in {folder}")
        return 1
    for video_id, available in videos.items():
        print("\n" + "#" * 78)
        print(f"# VIDEO {video_id}")
        print("#" * 78)
        print_preview(video_id, available)
        print_summary(video_id, available)
        print_terms(video_id, available)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
