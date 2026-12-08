#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2008 Jens Goepfert
#

import logging

from photofilmstrip.lib.common.ObserverPattern import Observable

LOGGER = logging.getLogger(__name__)


class Picture(Observable):
    EFFECT_NONE = 0
    EFFECT_BLACK_WHITE = 1
    EFFECT_SEPIA = 2

    TRANS_NONE = 0
    TRANS_FADE = 1
    TRANS_ROLL = 2

    MOVE_LINEAR = 0
    MOVE_ACCEL = 1
    MOVE_DELAYED = 2

    def __init__(self, filename: str):
        Observable.__init__(self)
        self._filename = filename
        self._startRect = (0, 0, 1280, 720)
        self._targetRect = (0, 0, 1280, 720)
        self._isDummy = False

        self._duration = 7.0
        self._movement = Picture.MOVE_ACCEL
        self._rotation = 0
        self._comment = ""
        self._effect = Picture.EFFECT_NONE
        self._width = -1
        self._height = -1

        self._trans = Picture.TRANS_FADE
        self._transDur = 1.0

    def Copy(self):
        clone = Picture(self._filename)
        clone.SetStartRect(self._startRect[:])
        clone.SetTargetRect(self._targetRect[:])
        clone.SetDummy(self._isDummy)
        clone.SetDuration(self._duration)
        clone.SetRotation(self._rotation)
        clone.SetComment(self._comment)
        clone.SetEffect(self._effect)
        clone.SetWidth(self._width)
        clone.SetHeight(self._height)
        clone.SetTransition(self._trans)
        clone.SetTransitionDuration(self._transDur)
        return clone

    def GetFilename(self) -> str:
        return self._filename

    def SetStartRect(self, rect: tuple[int, int, int, int]):
        if rect == self._startRect or self._isDummy:
            return
        self._startRect = (int(rect[0]), int(rect[1]), int(rect[2]), int(rect[3]))
        self.Notify("start")

    def GetStartRect(self) -> tuple[int, int, int, int]:
        return self._startRect

    def SetTargetRect(self, rect: tuple[int, int, int, int]):
        if rect == self._targetRect or self._isDummy:
            return
        self._targetRect = (int(rect[0]), int(rect[1]), int(rect[2]), int(rect[3]))
        self.Notify("target")

    def GetTargetRect(self) -> tuple[int, int, int, int]:
        return self._targetRect

    def SetDummy(self, isDummy: bool):
        self._isDummy = isDummy

    def IsDummy(self) -> bool:
        return self._isDummy

    def SetDuration(self, duration: float):
        if duration == self._duration:
            return
        self._duration = duration
        self.Notify("duration")

    def GetDuration(self) -> float:
        return self._duration

    def SetMovement(self, movement: int):
        if movement == self._movement:
            return
        self._movement = movement
        self.Notify("movement")

    def GetMovement(self) -> int:
        return self._movement

    def SetComment(self, comment: str):
        if comment == self._comment:
            return
        self._comment = comment
        self.Notify("comment")

    def GetComment(self) -> str:
        return self._comment

    def SetEffect(self, effect: int):
        if effect == self._effect:
            return
        self._effect = effect
        self.Notify("effect")
        self.Notify("bitmap")

    def GetEffect(self) -> int:
        return self._effect

    def SetRotation(self, rotation: int):
        for __ in range(abs(rotation)):
            self.__Rotate(rotation > 0)
        self.Notify("rotation")

    def GetRotation(self) -> int:
        return self._rotation

    def SetWidth(self, width: int):
        self._width = width

    def GetWidth(self) -> int:
        if self._width == -1:
            LOGGER.debug("width not set yet!")
        return self._width

    def SetHeight(self, height: int):
        self._height = height

    def GetHeight(self) -> int:
        if self._height == -1:
            LOGGER.debug("height not set yet!")
        return self._height

    def SetTransition(self, transition: int):
        if transition == self._trans:
            return
        self._trans = transition
        self.Notify("transition")
        self.Notify("duration")  # if set to no transition

    def GetTransition(self) -> int:
        return self._trans

    def SetTransitionDuration(self, transDur: float):
        if transDur == self._transDur:
            return
        self._transDur = transDur
        self.Notify("duration")

    def GetTransitionDuration(self, rawValue: bool = False) -> float:
        if not rawValue and self._trans == Picture.TRANS_NONE:
            return 0.0
        return self._transDur

    def __Rotate(self, clockwise=True):
        if clockwise:
            self._rotation += 1
        else:
            self._rotation -= 1
        if self._rotation > 3:
            self._rotation = 0
        if self._rotation < -3:
            self._rotation = 0

        self._width, self._height = self._height, self._width

    def Rotate(self, clockwise=True):
        self.__Rotate(clockwise)
        self.Notify("bitmap")

    def GetKey(self) -> str:
        key = f"{self.GetFilename()}:{self.GetRotation()}:{self.GetEffect()}"
        return key
