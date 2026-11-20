#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2019 Jens Goepfert
#

import pytest

from photofilmstrip.core.Subtitle import SrtParser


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
