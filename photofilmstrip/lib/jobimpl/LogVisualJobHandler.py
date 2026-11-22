#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

from collections.abc import Collection
from typing import TYPE_CHECKING

from .IVisualJobHandler import IVisualJobHandler
from .LogVisualJobManager import LOGGER

if TYPE_CHECKING:
    from .IVisualJob import IVisualJob


class LogVisualJobHandler(IVisualJobHandler):
    def OnHandleJobBegin(self, jobContext: IVisualJob) -> None:
        LOGGER.debug("OnHandleJobBegin %s", jobContext)

    def OnHandleJobDone(self, jobContext: IVisualJob) -> None:
        LOGGER.debug("OnHandleJobDone %s", jobContext)

    def OnHandleJobUpdate(
        self, jobContext: IVisualJob, fields: Collection[str] | None = None
    ) -> None:
        LOGGER.debug("OnHandleJobUpdate %s -> %s", jobContext, fields)
