#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from .IWorkLoad import IWorkLoad

if TYPE_CHECKING:
    from .IJobContext import IJobContext


class WorkLoad(IWorkLoad):
    def __init__(self) -> None:
        pass

    def _Execute(self, jobContext: IJobContext) -> Any:
        """
        internal - called by the framework
        """
        try:
            return self.Run(jobContext)
        finally:
            self._Finish()

    def _Finish(self) -> None:
        pass
