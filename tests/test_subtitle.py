#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2019 Jens Goepfert
#

import codecs
import os

import pytest

from photofilmstrip.core.Picture import Picture
from photofilmstrip.core.Subtitle import SrtParser, SubtitleSrt

SRT_DATA = """
1
00:00:00,000 --> 00:00:17,309
Cooles Auto

2
00:00:19,781 --> 00:00:37,090
Kleine süße Schweine

3
00:00:39,563 --> 00:00:56,872
*Schnacksel*
*schnurksel*
+pieksel+

4
00:00:59,345 --> 00:01:16,654
Uuuh uuuh aaah

5
00:01:19,127 --> 00:01:36,436
Großstadtrevier

6
00:01:38,909 --> 00:01:56,218
!"§$%&/()=?
+++ cool ---

7
00:01:58,690 --> 00:02:16,000
14.08.2020
<b>fett</b>
*format*

"""


@pytest.fixture
def srt_file(tmp_path):
    tmp_file = tmp_path / "test.srt"
    with open(tmp_file, "w", encoding="utf-8", newline="\n") as f:
        f.write(SRT_DATA)
    return str(tmp_file)


def test1(srt_file):
    sp = SrtParser(srt_file, 25.0)
    sp.Parse()

    assert sp.Get(400) == "Cooles Auto"
    assert sp.Get(432) == "Cooles Auto"

    assert sp.Get(433) == ""

    assert sp.Get(479) == ""
    assert sp.Get(480) != "Großstadtrevier"
    assert sp.Get(494) != "Großstadtrevier"
    assert sp.Get(495) == "Kleine süße Schweine"


@pytest.fixture
def srt_file_from_pictures(tmp_path):
    p1 = Picture(None)
    p1.SetComment("this is my first picture")
    p1.SetDuration(25)
    p1.SetTransitionDuration(0.0)

    p2 = Picture(None)
    p2.SetComment("this is my second picture")
    p2.SetDuration(10)
    p2.SetTransitionDuration(0.0)

    p3 = Picture(None)
    p3.SetComment("this is my third picture")
    p3.SetDuration(20)
    p3.SetTransitionDuration(0.0)

    p4 = Picture(None)
    p4.SetComment("this is my third picture")
    p4.SetDuration(3740)
    p4.SetTransitionDuration(0.0)

    srt_base = str(tmp_path / "output")
    s = SubtitleSrt(srt_base)
    s.Start([p1, p2, p3, p4])
    return str(tmp_path / "output.srt")


def test_write_creates_file(tmp_path):
    p1 = Picture(None)
    p1.SetComment("test")
    p1.SetDuration(1)
    p1.SetTransitionDuration(0.0)

    srt_base = str(tmp_path / "test_output")
    s = SubtitleSrt(srt_base)
    s.Start([p1])

    assert os.path.exists(srt_base + ".srt")


def test_read_from_generated_file(srt_file_from_pictures):
    stp = SrtParser(srt_file_from_pictures, 25.0)

    # p1: 0-25s, "this is my first picture"
    # p2: 25-35s, "this is my second picture"
    # p3: 35-55s, "this is my third picture"
    # p4: 55-3795s, "this is my third picture"

    assert stp.Get(0) == "this is my first picture"
    assert stp.Get(624) == "this is my first picture"
    assert stp.Get(625) == "this is my first picture"
    assert stp.Get(626) == "this is my second picture"
    assert stp.Get(799) == "this is my second picture"


@pytest.mark.parametrize(
    "comment",
    [
        "Zeile eins\nZeile zwei\nZeile drei",
        "Zeile eins\r\nZeile zwei\r\nZeile drei",
        "Zeile eins\r\nZeile zwei\nZeile drei",
    ],
    ids=["lf", "crlf", "mixed"],
)
def test_multiline_comment_roundtrip(tmp_path, comment):
    p1 = Picture(None)
    p1.SetComment(comment)
    p1.SetDuration(2)
    p1.SetTransitionDuration(0.0)

    p2 = Picture(None)
    p2.SetComment("Nächster Untertitel")
    p2.SetDuration(1)
    p2.SetTransitionDuration(0.0)

    srt_base = tmp_path / "multiline"
    SubtitleSrt(str(srt_base)).Start([p1, p2])
    srt_file = srt_base.with_suffix(".srt")

    expected = (
        f"1\n00:00:00,000 --> 00:00:02,000\n{comment}\n\n"
        "2\n00:00:02,000 --> 00:00:03,000\nNächster Untertitel\n\n"
    )
    assert srt_file.read_bytes() == codecs.BOM_UTF8 + expected.encode("utf-8")

    parser = SrtParser(str(srt_file), 25.0)
    assert parser.GetByIndex(0) == (
        "Zeile eins\nZeile zwei\nZeile drei",
        0.0,
        2000.0,
    )
    assert parser.GetByIndex(1) == ("Nächster Untertitel", 2000.0, 1000.0)


def test_missing_subtitle_index(srt_file):
    parser = SrtParser(srt_file, 25)
    assert parser.GetByIndex(-1) == (None, None, None)
    assert parser.GetByIndex(7) == (None, None, None)
