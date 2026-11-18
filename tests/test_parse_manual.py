import json

import pytest

from parse_manual import build_transcript, parse_line, parse_lines, parse_timestamp


@pytest.mark.parametrize("ts,secs", [("0:00", 0), ("57:21", 3441), ("1:02:15", 3735), ("0:09", 9)])
def test_parse_timestamp_mmss_and_hmmss(ts, secs):
    assert parse_timestamp(ts) == secs


@pytest.mark.parametrize("line,secs,text", [
    ("0:000 secondsअ इसमें मैं", 0, "अ इसमें मैं"),
    ("0:099 secondsऑलराइट। सो", 9, "ऑलराइट। सो"),
    ("0:1717 secondsठीक है?", 17, "ठीक है?"),
    ("1:001 minute[संगीत]", 60, "[संगीत]"),
    ("1:011 minute, 1 secondठीक है।", 61, "ठीक है।"),
    ("1:051 minute, 5 secondsएंड लेस", 65, "एंड लेस"),
    ("45:2845 minutes, 28 secondsअसाइनमेंट", 2728, "असाइनमेंट"),
    ("1:17:501 hour, 17 minutes, 50 secondsबेटा? चल जी।", 4670, "बेटा? चल जी।"),
    ("1:32:041 hour, 32 minutes, 4 secondsसो मच", 5524, "सो मच"),
])
def test_parse_line_glued_youtube_label(line, secs, text):
    assert parse_line(line) == (secs, text)


def test_parse_line_plain_format():
    assert parse_line("57:21 लूप क्या है") == (3441, "लूप क्या है")
    assert parse_line("1:02:15 for loop") == (3735, "for loop")


def test_parse_line_without_timestamp_is_none():
    assert parse_line("बस टेक्स्ट") is None


def test_comments_and_blank_lines_ignored():
    segs = parse_lines(["# PASTE HERE", "", "0:000 secondsएक", "  ", "0:055 secondsदो"])
    assert [s["text"] for s in segs] == ["एक", "दो"]


def test_end_is_next_start_and_last_end_is_its_start():
    segs = parse_lines(["0:000 secondsएक", "0:1717 secondsदो", "1:001 minuteतीन"])
    assert [(s["start"], s["end"]) for s in segs] == [(0, 17), (17, 60), (60, 60)]


def test_continuation_line_joins_previous_segment():
    segs = parse_lines(["0:000 secondsएक", "और आगे", "0:1717 secondsदो"])
    assert segs[0]["text"] == "एक और आगे"
    assert len(segs) == 2


def test_backwards_timestamp_never_gives_negative_duration():
    segs = parse_lines(["0:3030 secondsएक", "0:1010 secondsदो"])
    assert segs[0]["end"] >= segs[0]["start"]


def test_build_transcript_shape(tmp_path):
    (tmp_path / "abc.txt").write_text("# header\n0:000 secondsएक\n0:1717 secondsदो\n", encoding="utf-8")
    out = build_transcript(tmp_path / "abc.txt", "abc")
    assert out == {
        "video_id": "abc",
        "source": "hi",
        "segments": [
            {"start": 0, "end": 17, "text": "एक"},
            {"start": 17, "end": 17, "text": "दो"},
        ],
    }
    json.dumps(out, ensure_ascii=False)
