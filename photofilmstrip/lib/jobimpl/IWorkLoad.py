#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .IJobContext import IJobContext


class IWorkLoad:
    def _Execute(self, jobContext: IJobContext) -> Any:
        raise NotImplementedError()

    def _Finish(self) -> None:
        raise NotImplementedError()

    def Run(self, jobContext: IJobContext) -> Any:
        raise NotImplementedError()
