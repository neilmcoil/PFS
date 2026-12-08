#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

from collections.abc import Collection
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .IVisualJob import IVisualJob
    from .WxVisualJobHandler import WxInteractionEvent


class IVisualJobHandler:
    def OnHandleJobBegin(self, jobContext: IVisualJob) -> None:
        raise NotImplementedError()

    def OnHandleJobDone(self, jobContext: IVisualJob) -> None:
        raise NotImplementedError()

    def OnHandleJobUpdate(
        self, jobContext: IVisualJob, fields: Collection[str] | None = None
    ) -> None:
        raise NotImplementedError()

    def OnHandleJobInteraction(
        self, jobContext: IVisualJob, event: WxInteractionEvent
    ) -> bool:
        return True
