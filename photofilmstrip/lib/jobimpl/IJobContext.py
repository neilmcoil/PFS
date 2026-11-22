#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .IWorkLoad import IWorkLoad
    from .ResultObject import ResultObject


class IJobContext:
    """
    The JobContext interface handles the processing of a long running job.
    A Job can contain of multiple tasks (smaller workloads) that may processed
    on different worker threads. The JobContext belongs to a group that decides
    on which workers the workloads are processed.
    """

    def GetGroupId(self) -> str:
        raise NotImplementedError()

    def GetWorkLoad(self) -> IWorkLoad:
        raise NotImplementedError()

    def PushResult(self, resultObject: ResultObject) -> None:
        raise NotImplementedError()

    def _Begin(self) -> None:
        """
        internal - called from the framework
        """
        raise NotImplementedError()

    def Begin(self) -> None:
        raise NotImplementedError()

    def _Done(self) -> None:
        """
        internal - called from the framework
        """
        raise NotImplementedError()

    def Done(self) -> None:
        raise NotImplementedError()

    def IsDone(self) -> bool:
        raise NotImplementedError()

    def IsAborted(self) -> bool:
        raise NotImplementedError()

    def Abort(self, msg: str | None = None) -> bool:
        raise NotImplementedError()

    def IsIdle(self) -> bool:
        raise NotImplementedError()


class IWorker:
    def GetContextGroupId(self) -> str:
        raise NotImplementedError()
