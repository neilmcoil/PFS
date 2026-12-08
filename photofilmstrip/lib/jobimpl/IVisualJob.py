#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .IVisualJobHandler import IVisualJobHandler


class IVisualJob:
    def GetName(self) -> str:
        raise NotImplementedError()

    def SetName(self, name: str) -> None:
        raise NotImplementedError()

    def GetInfo(self) -> str:
        raise NotImplementedError()

    def SetInfo(self, info: str) -> None:
        raise NotImplementedError()

    def GetMaxProgress(self) -> int:
        raise NotImplementedError()

    def SetMaxProgress(self, value: int) -> None:
        raise NotImplementedError()

    def GetProgress(self) -> int:
        raise NotImplementedError()

    def SetProgress(self, value: int) -> None:
        raise NotImplementedError()

    def StepProgress(self, info: str | None = None, progress: int = 1) -> None:
        raise NotImplementedError()

    def AddVisualJobHandler(self, visualJobHandler: IVisualJobHandler) -> None:
        raise NotImplementedError()

    def RemoveVisualJobHandler(self, visualJobHandler: IVisualJobHandler) -> None:
        raise NotImplementedError()
