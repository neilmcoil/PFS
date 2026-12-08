# Boa:FramePanel:PnlJobManager
#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

from typing import TYPE_CHECKING

import wx
import wx.lib.scrolledpanel

from photofilmstrip.lib.jobimpl.JobManager import JobManager
from photofilmstrip.lib.jobimpl.PnlJobVisual import PnlJobVisual
from photofilmstrip.lib.jobimpl.VisualJob import VisualJob
from photofilmstrip.lib.jobimpl.WxVisualJobManager import (
    EVT_REGISTER_JOB,
    WxVisualJobManager,
)

if TYPE_CHECKING:
    from .WxVisualJobManager import JobEvent

[
    wxID_PNLJOBMANAGER,
    wxID_PNLJOBMANAGERCMDCLEAR,
    wxID_PNLJOBMANAGERPNLJOBS,
] = [wx.NewIdRef() for _init_ctrls in range(3)]


class PnlJobManager(wx.Panel, WxVisualJobManager):
    def _init_coll_szMain_Items(self, parent: wx.Sizer) -> None:
        # generated method, don't edit

        parent.Add(self.pnlJobs, 1, border=0, flag=wx.EXPAND)
        parent.Add(self.cmdClear, 0, border=self.FromDIP(8), flag=wx.ALL)

    def _init_sizers(self) -> None:
        # generated method, don't edit
        self.szMain = wx.BoxSizer(orient=wx.VERTICAL)

        self.szJobs = wx.BoxSizer(orient=wx.VERTICAL)

        self._init_coll_szMain_Items(self.szMain)

        self.SetSizer(self.szMain)
        self.pnlJobs.SetSizer(self.szJobs)

    def _init_ctrls(self, prnt: wx.Window) -> None:
        # generated method, don't edit
        wx.Panel.__init__(
            self,
            id=wxID_PNLJOBMANAGER,
            name="PnlJobManager",
            parent=prnt,
            pos=wx.Point(-1, -1),
            size=wx.Size(-1, -1),
            style=wx.TAB_TRAVERSAL,
        )
        self.SetClientSize(self.FromDIP(wx.Size(400, 250)))

        self.pnlJobs = wx.lib.scrolledpanel.ScrolledPanel(
            id=wxID_PNLJOBMANAGERPNLJOBS,
            name="pnlJobs",
            parent=self,
            pos=wx.Point(-1, -1),
            size=wx.Size(-1, -1),
            style=wx.SUNKEN_BORDER,
        )

        self.cmdClear = wx.Button(
            id=wxID_PNLJOBMANAGERCMDCLEAR,
            label=_("&Clear list"),
            name="cmdClear",
            parent=self,
            pos=wx.Point(-1, -1),
            size=wx.Size(-1, -1),
            style=0,
        )
        self.cmdClear.Bind(
            wx.EVT_BUTTON, self.OnCmdClearButton, id=wxID_PNLJOBMANAGERCMDCLEAR
        )

        self._init_sizers()

    def __init__(self, parent: wx.Window, pnlJobClass: type = PnlJobVisual) -> None:
        self._init_ctrls(parent)
        WxVisualJobManager.__init__(self)
        self.Bind(wx.EVT_LIST_ITEM_SELECTED, self.OnSelectItem)
        self.pnlJobs.Bind(wx.EVT_KEY_DOWN, self.OnKeyDown)

        self.pnlJobs.SetupScrolling(scroll_x=False)

        self.parentFrame = None
        if isinstance(parent, wx.Frame):
            self.parentFrame = parent

        self._selected: PnlJobVisual | None = None

        self.pnlJobVisuals: list[PnlJobVisual] = []
        self.pnlJobClass = pnlJobClass

        self.Bind(EVT_REGISTER_JOB, self.OnRegisterJob)

        JobManager().AddVisual(self)

    def OnRegisterJob(self, event: JobEvent) -> None:
        jobContext = event.GetJob()
        if jobContext.GetGroupId() != "render":
            return
        if not isinstance(jobContext, VisualJob):
            return

        pjv = self.pnlJobClass(self.pnlJobs, self, jobContext)
        pjv.Bind(wx.EVT_KEY_DOWN, self.OnKeyDown)

        self.szJobs.Add(pjv, 0, wx.EXPAND)
        self.szJobs.Layout()

        self.pnlJobs.SetupScrolling(scroll_x=False)

        self.pnlJobVisuals.append(pjv)

        if self._selected is None:
            pjv.Select(True)
            self._selected = pjv

        if self.parentFrame:
            self.parentFrame.Show()

    def OnSelectItem(self, event: wx.ListEvent) -> None:
        pnl = event.GetEventObject()
        if not isinstance(pnl, PnlJobVisual):
            return
        if pnl != self._selected:
            if self._selected is not None:
                self._selected.Select(False)
            self._selected = pnl
        self._selected.Select(True)

    def OnKeyDown(self, event: wx.KeyEvent) -> None:
        key = event.GetKeyCode()
        try:
            if self._selected is None:
                raise ValueError("No selected job")
            idx = self.pnlJobVisuals.index(self._selected)
        except ValueError:
            idx = -1
        if key == wx.WXK_DOWN:
            if self._selected is not None and len(self.pnlJobVisuals) > idx + 1:
                self._selected.Select(False)
                self._selected = self.pnlJobVisuals[idx + 1]
                self._selected.Select(True)
        elif key == wx.WXK_UP:
            if self._selected is not None and idx > 0:
                self._selected.Select(False)
                self._selected = self.pnlJobVisuals[idx - 1]
                self._selected.Select(True)
        else:
            event.Skip()

    def RemovePnlJobVisual(
        self, pnlJobVisual: PnlJobVisual, layout: bool = False
    ) -> bool:
        if pnlJobVisual.jobContext.IsDone():
            if pnlJobVisual is self._selected:
                self._selected = None
            self.pnlJobVisuals.remove(pnlJobVisual)
            self.szJobs.Detach(pnlJobVisual)
            pnlJobVisual.Destroy()

            if layout:
                self.szJobs.Layout()
                self.pnlJobs.SetupScrolling(scroll_x=False)
            return True
        else:
            return False

    def OnCmdClearButton(self, event: wx.CommandEvent) -> None:
        removedOne = False
        idx = 0
        while idx < len(self.pnlJobVisuals):
            pnlJobVis = self.pnlJobVisuals[idx]
            if self.RemovePnlJobVisual(pnlJobVis):
                removedOne = True
            else:
                idx += 1

        if removedOne:
            self.szJobs.Layout()
            self.pnlJobs.SetupScrolling(scroll_x=False)
