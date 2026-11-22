#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

import base64
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from photofilmstrip.lib.jobimpl.IVisualJob import IVisualJob

from typing import Any

import gi

gi.require_version("Notify", "0.7")
gi.require_version("GdkPixbuf", "2.0")

from gi.repository import GdkPixbuf, Gio, GLib, Notify

from photofilmstrip import Constants
from photofilmstrip.core.RenderJob import RenderJob
from photofilmstrip.lib.jobimpl.IVisualJobManager import IVisualJobManager
from photofilmstrip.lib.jobimpl.JobManager import JobManager
from photofilmstrip.res.images import ICON
from photofilmstrip.ux.Ux import UxAdapter


class UxGnome(UxAdapter, IVisualJobManager):
    def __init__(self) -> None:
        JobManager().AddVisual(self)
        self.notifications: dict[int, Notify.Notification] = {}
        self.notificationKey = 0

    def OnInit(self) -> None:
        Notify.init(Constants.APP_NAME)

    def RegisterJob(self, job: IVisualJob) -> None:
        pass

    def ShowNotification(self, title: str, info: str, path: str) -> None:
        data = base64.b64decode(ICON)

        data_bytes = GLib.Bytes.new(data)
        data_stream = Gio.MemoryInputStream.new_from_bytes(data_bytes)

        icon = GdkPixbuf.Pixbuf.new_from_stream(data_stream)

        notification = Notify.Notification.new(title, info)
        notification.set_image_from_pixbuf(icon)
        notification.add_action(
            "default",
            _("Play video"),
            self._PlayVideoAction,
            self.notificationKey,
            path,
        )
        notification.add_action(
            "play", _("Play video"), self._PlayVideoAction, self.notificationKey, path
        )
        notification.show()

        # keep reference to make callback work
        self.notifications[self.notificationKey] = notification
        self.notificationKey += 1

    def RemoveJob(self, job: IVisualJob) -> None:
        if not isinstance(job, RenderJob):
            return
        if not job.IsAborted():
            self.ShowNotification(
                _("Slideshow created!"), job.GetName(), job.GetOutputFile()
            )

    def _PlayVideoAction(
        self, notification: Any, name: str, notificationKey: int, path: str
    ) -> None:  # @UnusedVariable pylint: disable=unused-argument
        from photofilmstrip.action.ActionPlayVideo import ActionPlayVideo

        ActionPlayVideo(path).Execute()
        del self.notifications[notificationKey]


def ux_init() -> UxGnome:
    return UxGnome()
