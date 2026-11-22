#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2008 Jens Goepfert
#

from __future__ import annotations

import re
import threading
import urllib.request


class UpdateChecker(threading.Thread):
    URL = "http://www.photofilmstrip.org/update.txt"

    def __init__(self) -> None:
        threading.Thread.__init__(self, name="UpdateCheck")

        self._onlineVersion: str | None = None
        self._changes: list[str] = []
        self._checkDone = False
        self._isOk = False

        self.start()

    def run(self) -> None:
        try:
            fd = urllib.request.urlopen(self.URL)
            # fd = open('/home/jens/Projects/Python/PhotoFilmStrip/res/update.txt', 'r')

            data = fd.read()
        except OSError:
            self._checkDone = True
            return

        lines = data.decode("utf-8").split("\n")

        ovMatch = re.match(r"(\d+).(\d+).(\d+)?(.+)?", lines.pop(0))
        if ovMatch:
            self._onlineVersion = ".".join(ovMatch.groups()[:3])
        else:
            return

        self._changes = lines

        self._checkDone = True
        self._isOk = True

    def IsDone(self) -> bool:
        return self._checkDone

    def IsOk(self) -> bool:
        return self._isOk

    def IsNewer(self, currentVersion: str) -> bool:
        if self.IsDone() and self.IsOk() and self._onlineVersion is not None:
            curTup = currentVersion.split(".")
            newTup = self._onlineVersion.split(".")
            return newTup > curTup
        return False

    def GetChanges(self) -> str:
        return "\n".join(self._changes)

    def GetVersion(self) -> str | None:
        return self._onlineVersion
