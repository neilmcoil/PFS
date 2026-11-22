#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

import logging
import optparse
import os
import subprocess
import sys
from typing import TYPE_CHECKING

from photofilmstrip.core.RenderJob import RenderJob
from photofilmstrip.lib.jobimpl.IVisualJobManager import IVisualJobManager
from photofilmstrip.lib.jobimpl.JobManager import JobManager
from photofilmstrip.ux.Ux import Ux, UxAdapter, UxPreventStartupSignal

if TYPE_CHECKING:
    from photofilmstrip.lib.jobimpl.IVisualJob import IVisualJob

LOGGER = logging.getLogger(__name__)


class UwpAdapter(UxAdapter, IVisualJobManager):
    def __init__(self, svcClientPath: str) -> None:
        self.svcClientPath = svcClientPath
        self.svcClient: subprocess.Popen[bytes] | None = None

    def OnInit(self) -> None:
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        self.svcClient = subprocess.Popen(
            [self.svcClientPath], stdin=subprocess.PIPE, startupinfo=startupinfo
        )

        JobManager().AddVisual(self)

    def __SendLines(self, lines: list[str]) -> None:
        if self.svcClient is None:
            return
        if self.svcClient.stdin is None:
            return

        LOGGER.debug("Current Exit-Code %s", self.svcClient.poll())

        for line in lines:
            self.svcClient.stdin.write(line.encode("utf-8"))
            self.svcClient.stdin.write(b"\r\n")
        self.svcClient.stdin.flush()

    def OnDestroy(self) -> None:
        lines = ["exit"]
        self.__SendLines(lines)

    def ShowToast(self, title: str, msg: str, image: str, launch: str) -> None:
        lines = ["notify", title, msg, image, '--uwp-open "' + launch + '"', "process"]
        self.__SendLines(lines)

    def LogEvent(self, eventName: str) -> None:
        lines = ["event", eventName, "process"]
        self.__SendLines(lines)

    def RegisterJob(self, job: IVisualJob) -> None:
        if isinstance(job, Ux):
            for uxEvent in job.GetUxEvents():
                self.LogEvent(uxEvent)

    def RemoveJob(self, job: IVisualJob) -> None:
        if not isinstance(job, RenderJob):
            return
        if not job.IsAborted():
            self.ShowToast(
                _("Slideshow created!"),
                job.GetName(),
                job.GetOutputFile(),
                job.GetOutputFile(),
            )

    def OnStart(self) -> None:
        parser = optparse.OptionParser(usage=optparse.SUPPRESS_USAGE)
        parser.error = lambda msg: None
        parser.add_option("-u", "--uwp-open", help="opens a folder from uwp-bridge")
        options = parser.parse_args()[0]

        if options.uwp_open:
            from photofilmstrip.action.ActionOpenFolder import ActionOpenFolder

            ActionOpenFolder(options.uwp_open).Execute()

            raise UxPreventStartupSignal()


def ux_init() -> UwpAdapter | None:
    pfsPath = os.path.dirname(sys.argv[0])
    svcClientPath = os.path.join(pfsPath, "..", "UwpBridge", "UwpBridge.exe")
    LOGGER.debug("trying UwpBridge.exe in '%s'", svcClientPath)

    if os.path.isfile(svcClientPath):
        return UwpAdapter(svcClientPath)
    return None
