#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

from typing import TYPE_CHECKING

import wx

from photofilmstrip.lib.jobimpl.IVisualJobManager import IVisualJobManager
from photofilmstrip.lib.jobimpl.Job import Job
from photofilmstrip.lib.jobimpl.JobManager import JobManager

if TYPE_CHECKING:
    from photofilmstrip.lib.jobimpl.IVisualJob import IVisualJob


_EVT_REGISTER_JOB_TYPE = wx.NewEventType()
EVT_REGISTER_JOB: wx.PyEventBinder = wx.PyEventBinder(_EVT_REGISTER_JOB_TYPE, 1)

_EVT_REMOVE_JOB_TYPE = wx.NewEventType()
EVT_REMOVE_JOB: wx.PyEventBinder = wx.PyEventBinder(_EVT_REMOVE_JOB_TYPE, 1)


class WxVisualJobManager(IVisualJobManager):
    def __init__(self, win: wx.Window | None = None) -> None:
        self.__id = wx.NewIdRef()
        if win is None:
            assert isinstance(self, wx.Window)
            win = self
        assert isinstance(win, wx.Window)
        self.__win = win
        JobManager().AddVisual(self)

    def GetId(self) -> int:
        return self.__id

    def RegisterJob(self, job: IVisualJob) -> None:
        if not self.__win:
            return
        assert isinstance(job, Job)
        evt = JobEvent(self.__win.GetId(), job, _EVT_REGISTER_JOB_TYPE)
        wx.PostEvent(self.__win, evt)

    def RemoveJob(self, job: IVisualJob) -> None:
        if not self.__win:
            return
        assert isinstance(job, Job)
        evt = JobEvent(self.__win.GetId(), job, _EVT_REMOVE_JOB_TYPE)
        wx.PostEvent(self.__win, evt)


class JobEvent(wx.PyEvent):
    def __init__(self, ident: int, job: Job, evtType: int) -> None:
        wx.PyEvent.__init__(self, ident, evtType)
        assert isinstance(job, Job)
        self.__job = job

    def GetJob(self) -> Job:
        return self.__job
