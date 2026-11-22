#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from .IVisualJobManager import IVisualJobManager

if TYPE_CHECKING:
    from .IVisualJob import IVisualJob

LOGGER = logging.getLogger(__name__)


class LogVisualJobManager(IVisualJobManager):
    def RegisterJob(self, job: IVisualJob) -> None:
        LOGGER.debug("RegisterJob %s", job.GetName())

    def RemoveJob(self, job: IVisualJob) -> None:
        LOGGER.debug("RemoveJob %s", job.GetName())
