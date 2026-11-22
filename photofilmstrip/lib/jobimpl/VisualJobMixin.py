#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

from collections.abc import Collection
from typing import Any

from .IVisualJob import IVisualJob
from .IVisualJobHandler import IVisualJobHandler
from .LogVisualJobHandler import LogVisualJobHandler


class VisualJobMixin(IVisualJob):
    def __init__(
        self,
        name: str,
        maxProgress: int = -1,
        visualJobHandler: IVisualJobHandler | None = None,
    ):
        IVisualJob.__init__(self)

        self.__defaultVisualJobHdl = LogVisualJobHandler()
        self.__visualJobHandler: list[IVisualJobHandler] = []
        if visualJobHandler is not None:
            self.AddVisualJobHandler(visualJobHandler)

        self.__name = name
        self.__maxProgress = maxProgress
        self.__progress = 0
        self.__info = _("Waiting...")

    def __NotifyHandler(self, funcName: str, args: Collection[Any] | None = None):
        if args is None:
            args = ()
        for hdl in self.__visualJobHandler:
            if hdl:
                func = getattr(hdl, funcName)
                func(self, *args)

    def AddVisualJobHandler(self, visualJobHandler: IVisualJobHandler):
        assert isinstance(visualJobHandler, IVisualJobHandler)
        if self.__defaultVisualJobHdl in self.__visualJobHandler:
            self.__visualJobHandler.remove(self.__defaultVisualJobHdl)

        self.__visualJobHandler.append(visualJobHandler)
        # if a new visual is added, notify it about all fields possible
        # for an inital update
        visualJobHandler.OnHandleJobUpdate(
            self,
            ("name", "maxProgress", "info", "progress"),
        )

    def RemoveVisualJobHandler(self, visualJobHandler: IVisualJobHandler):
        if visualJobHandler in self.__visualJobHandler:
            self.__visualJobHandler.remove(visualJobHandler)

        if len(self.__visualJobHandler) == 0:
            self.__visualJobHandler.append(self.__defaultVisualJobHdl)

    def _VJMBegin(self) -> None:
        self.__NotifyHandler("OnHandleJobBegin")

    def _VJMDone(self) -> None:
        self.__NotifyHandler("OnHandleJobDone")

    def _VJMAbort(self) -> None:
        self.SetInfo(_("Aborted"))

    def GetName(self) -> str:
        return self.__name

    def SetName(self, name: str) -> None:
        self.__name = name
        self.__NotifyHandler("OnHandleJobUpdate", (("name",),))

    def GetMaxProgress(self) -> int:
        return self.__maxProgress

    def SetMaxProgress(self, maxProgress: int) -> None:
        self.__maxProgress = maxProgress
        self.__NotifyHandler("OnHandleJobUpdate", (("maxProgress",),))

    def StepProgress(self, info: str | None = None, progress: int = 1) -> None:
        notifyFields: tuple[str, ...] = ("progress",)
        self.__progress += progress
        if info is not None:
            self.__info = info
            notifyFields = ("progress", "info")
        self.__NotifyHandler("OnHandleJobUpdate", (notifyFields,))

    def GetInfo(self) -> str:
        return self.__info

    def SetInfo(self, info: str) -> None:
        self.__info = info
        self.__NotifyHandler("OnHandleJobUpdate", (("info",),))

    def GetProgress(self) -> int:
        return self.__progress

    def SetProgress(self, progress: int) -> None:
        self.__progress = progress
        self.__NotifyHandler("OnHandleJobUpdate", (("progress",),))
