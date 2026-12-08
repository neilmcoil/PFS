#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2010 Jens Goepfert
#
from __future__ import annotations

import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .Picture import Picture


class SubtitleSrt:
    def __init__(self, outFile: str, factor: float = 1.0):
        self.__outFile = outFile
        self.__curTime = 0.0
        self.__factor = factor

    def __FormatTime(self, totalSecs: float) -> str:
        hours = int(totalSecs / 3600.0)
        minutes = int(totalSecs / 60.0) % 60
        seconds = int(totalSecs) % 60
        frac = int((totalSecs - int(totalSecs)) * 1000.0)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{frac:03d}"

    def __GetPicDuration(self, pic: Picture) -> float:
        return pic.GetDuration() * self.__factor

    def __ProcessPic(self, idx: int, pic: Picture) -> str | None:
        text = pic.GetComment().strip()
        if not text:
            return None

        start = self.__FormatTime(self.__curTime)
        end = self.__FormatTime(self.__curTime + self.__GetPicDuration(pic))

        result = f"{idx:d}\n{start} --> {end}\n{text}\n\n"

        return result

    def Start(self, pics: list[Picture]) -> None:
        if self.__outFile is None:
            return
        idx = 1
        with open(
            self.__outFile + ".srt",
            "w",
            encoding="utf-8-sig",
            errors="replace",
            newline="",
        ) as fd:
            for pic in pics:
                data = self.__ProcessPic(idx, pic)
                if data is not None:
                    idx += 1
                    fd.write(data)

                self.__curTime += self.__GetPicDuration(pic) + (
                    pic.GetTransitionDuration() * self.__factor
                )


class SrtParser:
    def __init__(self, path: str, framerate: int) -> None:
        self.__path = path
        self.__framerate = framerate

        self.__data: list[tuple[float, float, str]] = []

        if os.path.exists(self.__path):
            self.Parse()

    def Parse(self) -> None:
        self.__data = []
        with open(self.__path, "r", encoding="utf-8-sig") as fd:
            while 1:
                lineIdx = fd.readline()
                if not lineIdx:
                    break
                lineIdx = lineIdx.strip()
                if not lineIdx:
                    continue
                try:
                    _idx = int(lineIdx)
                except:
                    break

                lineTime = fd.readline()
                start = self.__ParseTime(lineTime[:12])
                end = self.__ParseTime(lineTime[17:])
                lineTxt = []
                while 1:
                    _line = fd.readline().rstrip()
                    if _line:
                        lineTxt.append(_line)
                    else:
                        break

                self.__data.append((start, end, "\n".join(lineTxt)))

    def __ParseTime(self, text: str) -> float:
        hours = int(text[:2])
        minutes = int(text[3:5])
        seconds = float(text[6:].replace(",", "."))

        millis = ((((hours * 60) + minutes) * 60) + seconds) * 1000.0

        return millis

    def Get(self, pic: int) -> str:
        """
        Returns the subtitle for the given frame number considering the frame
        rate.
        :param pic: the frame number
        :type pic: int
        :rtype: int
        """
        msec = pic * (1.0 / self.__framerate) * 1000.0
        for start, end, text in self.__data:
            if msec >= start and msec <= end:
                return text
        return ""

    def GetByIndex(
        self, idx: int
    ) -> tuple[str, float, float] | tuple[None, None, None]:
        """
        Returns a result tuple with the text, start time and end time for the
        given index. time stamps are in milliseconds
        :param idx: the index in the srt file
        :type idx: int
        :rtype: tuple
        :return: (text, start, end)
        """
        for dIdx, (start, end, text) in enumerate(self.__data):
            if dIdx == idx:
                return text, start, end - start
        return None, None, None
