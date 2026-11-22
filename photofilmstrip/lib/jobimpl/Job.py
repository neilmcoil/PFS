#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

import logging
import queue
from collections.abc import Collection
from typing import Any, Callable

from .IJobContext import IJobContext
from .IWorkLoad import IWorkLoad
from .JobAbortedException import JobAbortedException
from .ResultObject import NoResultObject
from .WorkLoad import WorkLoad


class Job(IJobContext):
    """
    A Job implements the JobContext interface and handles the smaller workloads
    in a queue.
    """

    def __init__(
        self,
        target: Callable | None = None,
        args: Collection[Any] | None = None,
        kwargs: dict[str, Any] | None = None,
        groupId: str = "general",
    ) -> None:
        IJobContext.__init__(self)
        self.__groupId = groupId

        self.__logger = logging.getLogger(f"{__name__}.job.{groupId}:{self}")

        self.__workQueue: queue.Queue[IWorkLoad] = queue.Queue()
        self.__resultObject = NoResultObject(WorkLoad())

        self.__done = False
        self.__aborted = False
        self.__idle = True

        if target:
            self.AddWorkLoad(SingleWorkLoad(self, target, args, kwargs))

    def GetGroupId(self) -> str:
        return self.__groupId

    def AddWorkLoad(self, workLoad: IWorkLoad) -> None:
        assert isinstance(workLoad, IWorkLoad)
        self.__workQueue.put(workLoad)

    def GetWorkLoad(self) -> IWorkLoad:
        if self.__aborted:
            while 1:
                self.__logger.debug("emptying task queue")
                try:
                    self.__workQueue.get(False)
                finally:
                    self.__logger.debug("task queue empty")
        else:
            return self.__workQueue.get(False)

    def PushResult(self, resultObject: Any) -> None:
        self.__resultObject = resultObject

    def _Begin(self) -> None:
        if self.__aborted:
            self.__done = True
            raise JobAbortedException()

        self.Begin()
        self.__idle = False

    def Begin(self) -> None:
        pass

    def IsIdle(self) -> bool:
        return self.__idle

    def _Done(self) -> None:
        try:
            self.Done()
        finally:
            self.__done = True

    def Done(self) -> None:
        pass

    def IsDone(self) -> bool:
        return self.__done

    def IsAborted(self) -> bool:
        return self.__aborted

    def Abort(self, msg: str | None = None) -> bool:
        if self.__aborted:
            return False

        if self.__done:
            self.__logger.debug("cannot abort finished job!")
            return False
        else:
            self.__aborted = True
            if self.__idle:
                # Abort() got called while job is idle
                # Begin() was not called yet so Done wont get called
                self.__idle = False
                self.__done = True
                return False

            self.__logger.debug("aborting... (%s)", msg)

        return True

    def GetResultObject(self) -> Any:  # , block=True):
        return self.__resultObject

    def GetName(self) -> str:
        return "generic job"


class SingleWorkLoad(WorkLoad):
    """
    A helper class to wrap a simple method call as a Workload.
    """

    def __init__(
        self,
        job: Job,
        target: Callable,
        args: Collection[Any] | None = None,
        kwargs: dict[str, Any] | None = None,
    ) -> None:
        WorkLoad.__init__(self)
        if args is None:
            args = []
        if kwargs is None:
            kwargs = {}

        assert callable(target), "target must be callable"
        assert isinstance(args, (list, tuple)), "args must be of type list or tuple"
        assert isinstance(kwargs, dict), "kwargs must be of type dict"

        self.__job = job
        self.__target = target
        self.__args = args
        self.__kwargs = kwargs

    def Run(self, jobContext: IJobContext) -> Any:
        return self.__target(*self.__args, job=jobContext, **self.__kwargs)

    def GetJob(self) -> Job:
        return self.__job
