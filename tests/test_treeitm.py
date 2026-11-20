# -*- coding: utf-8 -*-
#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2018 Jens Goepfert
#

import pytest

from photofilmstrip.gui.PnlStory import TreeItm


@pytest.fixture
def tree_setup():
    root = TreeItm()

    child1 = TreeItm()
    child2 = TreeItm()
    child3 = TreeItm()

    for idx in range(3):
        child1.Insert(idx, TreeItm())
        child2.Insert(idx, TreeItm())
        child3.Insert(idx, TreeItm())

    root.Insert(0, child1)
    root.Insert(1, child2)
    root.Insert(2, child3)

    return {
        "root": root,
        "child1": child1,
        "child2": child2,
        "child3": child3,
    }


def testIndex3(tree_setup):
    child3 = tree_setup["child3"]
    idx = child3.Index()
    assert idx == 2


def testRow1(tree_setup):
    child1 = tree_setup["child1"]
    row = child1.Row()
    assert row == 1


def testRow2(tree_setup):
    child2 = tree_setup["child2"]
    row = child2.Row()
    assert row == 5


def testRow3(tree_setup):
    child3 = tree_setup["child3"]
    row = child3.Row()
    assert row == 9


def testRowLast(tree_setup):
    child3 = tree_setup["child3"]
    lastChild = child3.GetChildren()[-1]
    row = lastChild.Row()
    assert row == 12
