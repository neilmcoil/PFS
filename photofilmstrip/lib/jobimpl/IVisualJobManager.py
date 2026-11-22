#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .IVisualJob import IVisualJob


class IVisualJobManager:
    def RegisterJob(self, job: IVisualJob) -> None:
        raise NotImplementedError()

    def RemoveJob(self, job: IVisualJob) -> None:
        raise NotImplementedError()
