#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

from collections.abc import Collection
from typing import TYPE_CHECKING, Any, Callable

from .IVisualJob import IVisualJob
from .IVisualJobHandler import IVisualJobHandler
from .Job import Job
from .LogVisualJobHandler import LogVisualJobHandler

if TYPE_CHECKING:
    from .WxVisualJobHandler import WxInteractionEvent


class VisualJob(Job, IVisualJob):
    def __init__(
        self,
        name: str,
        target: Callable | None = None,
        args: Collection[Any] | None = None,
        kwargs: dict[str, Any] | None = None,
        maxProgress: int = -1,
        visualJobHandler: IVisualJobHandler | None = None,
        groupId: str = "general",
    ) -> None:
        Job.__init__(self, target, args, kwargs, groupId)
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

    def _Interact(self, event: WxInteractionEvent) -> None:
        for hdl in self.__visualJobHandler:
            if not hdl.OnHandleJobInteraction(self, event):
                return

    def AddVisualJobHandler(self, visualJobHandler: IVisualJobHandler) -> None:
        assert isinstance(visualJobHandler, IVisualJobHandler)
        if self.__defaultVisualJobHdl in self.__visualJobHandler:
            self.__visualJobHandler.remove(self.__defaultVisualJobHdl)

        self.__visualJobHandler.append(visualJobHandler)
        # if a new visual is added, notify it about all fields possible
        # for an inital update
        visualJobHandler.OnHandleJobUpdate(
            self, ("name", "maxProgress", "info", "progress")
        )

    def RemoveVisualJobHandler(self, visualJobHandler: IVisualJobHandler) -> None:
        if visualJobHandler in self.__visualJobHandler:
            self.__visualJobHandler.remove(visualJobHandler)

        if len(self.__visualJobHandler) == 0:
            self.__visualJobHandler.append(self.__defaultVisualJobHdl)

    def _Begin(self) -> None:
        self.__NotifyHandler("OnHandleJobBegin")
        Job._Begin(self)

    def _Done(self) -> None:
        if self.IsAborted():
            self.SetInfo(_("Aborted"))
        else:
            self.SetInfo(_("Done"))
        try:
            Job._Done(self)
        finally:
            self.__NotifyHandler("OnHandleJobDone")

    def Abort(self, msg: str | None = None) -> bool:
        if Job.Abort(self, msg):
            if msg is None:
                msg = _("Aborting...")
            self.SetInfo(msg)
            return True
        else:
            if self.IsDone() and self.IsAborted():
                if msg is None:
                    msg = _("Aborted")
                self.SetInfo(msg)
            return False

    def GetName(self) -> str:
        return self.__name

    def SetName(self, name: str) -> None:
        self.__name = name
        self.__NotifyHandler("OnHandleJobUpdate", (("name",),))

    def GetMaxProgress(self) -> int:
        return self.__maxProgress

    def SetMaxProgress(self, value: int) -> None:
        self.__maxProgress = value
        self.__NotifyHandler("OnHandleJobUpdate", (("value",),))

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
