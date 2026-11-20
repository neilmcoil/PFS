# -*- coding: utf-8 -*-
#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2010 Jens Goepfert
#

import os


class SubtitleSrt(object):

    def __init__(self, outFile, factor=1.0):
        self.__outFile = outFile
        self.__curTime = 0.0
        self.__factor = factor

    def __FormatTime(self, totalSecs):
        hours = int(totalSecs / 3600.0)
        minutes = int(totalSecs / 60.0) % 60
        seconds = int(totalSecs) % 60
        frac = int((totalSecs - int(totalSecs)) * 1000.0)
        return "%02d:%02d:%02d,%03d" % (hours, minutes, seconds, frac)

    def __GetPicDuration(self, pic):
        return pic.GetDuration() * self.__factor

    def __ProcessPic(self, idx, pic):
        text = pic.GetComment().strip()
        if not text:
            return None

        start = self.__FormatTime(self.__curTime)
        end = self.__FormatTime(self.__curTime + self.__GetPicDuration(pic))

        result = "%(idx)d\n" \
                 "%(start)s --> %(end)s\n" \
                 "%(text)s\n" \
                 "\n" % {'idx': idx,
                         'start': start,
                         'end': end,
                         'text': text}

        return result

    def Start(self, pics):
        if self.__outFile is None:
            return
        idx = 1
        fd = open(self.__outFile + ".srt", 'w', encoding="utf-8-sig", errors="replace", newline="")
        for pic in pics:
            data = self.__ProcessPic(idx, pic)
            if data is not None:
                idx += 1
                fd.write(data)

            self.__curTime += self.__GetPicDuration(pic) + \
                              (pic.GetTransitionDuration() * self.__factor)

        fd.close()


class SrtParser(object):

    def __init__(self, path, framerate):
        self.__path = path
        self.__framerate = framerate

        self.__data = []

        if os.path.exists(self.__path):
            self.Parse()

    def Parse(self):
        self.__data = []
        fd = open(self.__path, 'r', encoding="utf-8-sig")
        try:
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
        finally:
            fd.close()

    def __ParseTime(self, text):
        hours = int(text[:2])
        minutes = int(text[3:5])
        seconds = float(text[6:].replace(",", "."))

        millis = ((((hours * 60) + minutes) * 60) + seconds) * 1000.0

        return millis

    def Get(self, pic):
        '''
        Returns the subtitle for the given frame number considering the frame
        rate.
        :param pic: the frame number
        :type pic: int
        :rtype: int
        '''
        msec = pic * (1.0 / self.__framerate) * 1000.0
        for start, end, text in self.__data:
            if msec >= start and msec <= end:
                return text
        return ""

    def GetByIndex(self, idx):
        '''
        Returns a result tuple with the text, start time and end time for the
        given index. time stamps are in milliseconds
        :param idx: the index in the srt file
        :type idx: int
        :rtype: tuple
        :return: (text, start, end)
        '''
        for dIdx, (start, end, text) in enumerate(self.__data):
            if dIdx == idx:
                return text, start, end - start
        return None, None, None
