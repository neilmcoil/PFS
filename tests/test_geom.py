# -*- coding: utf-8 -*-
#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2018 Jens Goepfert
#

import pytest

from photofilmstrip.core.geom import Point, Rect


@pytest.fixture
def geom_setup():
    return {
        "tgt": Rect(1280, 720),
        "point": Point(10, 20),
        "src": Rect(1080, 1920),
    }


def testRectIter(geom_setup):
    tgt = geom_setup["tgt"]
    w, h = tgt
    assert w == tgt.width
    assert h == tgt.height


def testRectInvert(geom_setup):
    tgt = geom_setup["tgt"]
    inv = tgt.Invert()
    assert inv.width == tgt.height
    assert inv.height == tgt.width


def testPointIter(geom_setup):
    point = geom_setup["point"]
    x, y = point
    assert x == point.x
    assert y == point.y


def testRectApplyWidth(geom_setup):
    tgt = geom_setup["tgt"]
    src = geom_setup["src"]
    src_scale = src.ApplyWidth(tgt)
    assert src_scale.width == tgt.width
    assert int(src_scale.height) == 2275


def testRectApplyHeight(geom_setup):
    tgt = geom_setup["tgt"]
    src = geom_setup["src"]
    src_scale = src.ApplyHeight(tgt)
    assert src_scale.height == tgt.height
    assert int(src_scale.width) == 405


def testRectAlignCenter(geom_setup):
    tgt = geom_setup["tgt"]
    r = Rect(1024, 768)
    src_pos = r.AlignCenter(tgt)
    assert src_pos.x == 128
    assert int(src_pos.y) == -24


def testRectFitInside(geom_setup):
    tgt = geom_setup["tgt"]
    src = geom_setup["src"]
    src_fit = src.FitInside(tgt)
    assert src_fit.width == 405
    assert src_fit.height == 720
