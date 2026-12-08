#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

import threading
from collections.abc import Collection
from typing import TYPE_CHECKING, Any

import wx

from .IVisualJobHandler import IVisualJobHandler
from .Job import Job
from .ResultObject import ResultObject

if TYPE_CHECKING:
    from .IVisualJob import IVisualJob
    from .IWorkLoad import IWorkLoad
    from .VisualJob import VisualJob


_EVT_JOB_RESULT_TYPE = wx.NewEventType()
EVT_JOB_RESULT: wx.PyEventBinder = wx.PyEventBinder(_EVT_JOB_RESULT_TYPE, 1)

_EVT_JOB_UPDATE_TYPE = wx.NewEventType()
EVT_JOB_UPDATE: wx.PyEventBinder = wx.PyEventBinder(_EVT_JOB_UPDATE_TYPE, 1)

_EVT_JOB_UIINTERACT_TYPE = wx.NewEventType()
EVT_JOB_UIINTERACT: wx.PyEventBinder = wx.PyEventBinder(_EVT_JOB_UIINTERACT_TYPE, 1)


class WxVisualJobHandler(IVisualJobHandler):
    def __init__(self, win: wx.Window | None = None):
        if win is None:
            assert isinstance(self, wx.Window)
            win = self
        self.__win: wx.Window = win

        self.__win.Bind(EVT_JOB_UIINTERACT, self.__OnInteract)

    def OnHandleJobBegin(self, jobContext: IVisualJob) -> None:
        evt = UpdateEvent(self.__win.GetId(), None, UpdateEvent.KIND_BEGIN)
        wx.PostEvent(self.__win, evt)

    def OnHandleJobDone(self, jobContext: IVisualJob):
        assert isinstance(jobContext, Job)
        resultEvt = ResultEvent(self.__win.GetId(), jobContext.GetResultObject())
        wx.PostEvent(self.__win, resultEvt)

        updateEvt = UpdateEvent(self.__win.GetId(), None, UpdateEvent.KIND_DONE)
        wx.PostEvent(self.__win, updateEvt)

    def OnHandleJobUpdate(
        self, jobContext: IVisualJob, fields: Collection[str] | None = None
    ) -> None:
        evt = UpdateEvent(self.__win.GetId(), fields, UpdateEvent.KIND_UPDATE)
        wx.PostEvent(self.__win, evt)

    def OnHandleJobInteraction(
        self, jobContext: IVisualJob, event: WxInteractionEvent
    ) -> bool:
        assert isinstance(event, WxInteractionEvent)
        event._threadEvt = threading.Event()  # pylint: disable=protected-access
        event._job = jobContext  # pylint: disable=protected-access
        wx.PostEvent(self.__win, event)
        event._threadEvt.wait()  # pylint: disable=protected-access
        return event.GetSkipped()

    def __OnInteract(self, event):
        assert wx.IsMainThread()
        try:
            event.OnProcess(self.__win)
        finally:
            event._threadEvt.set()  # pylint: disable=protected-access


class ResultEvent(wx.PyEvent):
    def __init__(self, ident: int, resultObj: ResultObject) -> None:
        wx.PyEvent.__init__(self, ident, _EVT_JOB_RESULT_TYPE)
        assert isinstance(resultObj, ResultObject)
        self.__resultObj = resultObj

    def GetResult(self, printTraceback: bool = True) -> Any:
        return self.__resultObj.GetResult(printTraceback)

    def GetSource(self) -> IWorkLoad:
        return self.__resultObj.GetSource()


class UpdateEvent(wx.PyEvent):
    KIND_UPDATE = 1
    KIND_BEGIN = 2
    KIND_DONE = 4

    def __init__(self, ident: int, fields: Collection[str] | None, kind: int) -> None:
        wx.PyEvent.__init__(self, ident, _EVT_JOB_UPDATE_TYPE)
        if fields is None:
            self.__fields: Collection[str] = []
        else:
            self.__fields = fields
        self.__kind = kind

    def GetFields(self) -> Collection[str]:
        return self.__fields

    def IsBegin(self) -> bool:
        return self.__kind == UpdateEvent.KIND_BEGIN

    def IsDone(self) -> bool:
        return self.__kind == UpdateEvent.KIND_DONE

    def IsUpdate(self) -> bool:
        return self.__kind == UpdateEvent.KIND_UPDATE


class WxInteractionEvent(wx.PyEvent):
    def __init__(self):
        wx.PyEvent.__init__(self, eventType=_EVT_JOB_UIINTERACT_TYPE)
        self._threadEvt = None
        self._job = None

    def GetJob(self) -> VisualJob:
        assert self._job is not None
        return self._job

    def OnProcess(self, wxParent: wx.Window) -> None:
        raise NotImplementedError()
