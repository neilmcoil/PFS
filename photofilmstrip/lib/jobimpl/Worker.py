#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

import logging
import queue
import sys
import threading
import traceback
from typing import TYPE_CHECKING

from .IJobContext import IWorker
from .IWorkLoad import IWorkLoad
from .JobAbortedException import JobAbortedException
from .ResultObject import ResultObject

if TYPE_CHECKING:
    from .IJobContext import IJobContext
    from .JobManager import JobManager

LOGGER = logging.getLogger(__name__)


class Worker(threading.Thread, IWorker):
    """
    A worker thread that processes workloads of a JobContext. The worker belongs
    to a specific group id that decides which JobContexts are executed.
    """

    def __init__(self, jobManager: JobManager, ctxGroupId: str, num: int):
        threading.Thread.__init__(self, name=f"{ctxGroupId}-{num}")

        self.__jobManager = jobManager
        self.__ctxGroupId = ctxGroupId

    def GetContextGroupId(self) -> str:
        return self.__ctxGroupId

    def run(self) -> None:
        LOGGER.debug("<%s> Started...", self.name)
        while 1:
            LOGGER.log(logging.NOTSET, "<%s> Worker alive", self.name)

            jobContext = None
            workLoad = None

            # jobContext = self.__jobManager._GetJobContext(self.GetContextGroupId())
            try:
                LOGGER.debug("<%s> waiting for job", self.name)
                jobContext, workLoad = self.__jobManager._GetWorkLoad(
                    self.GetContextGroupId()
                )
            except queue.Empty:
                continue
            except WorkerAbortSignal:
                break

            if not isinstance(workLoad, IWorkLoad):
                LOGGER.debug(
                    "<%s> Retrieved invalid job object '%s' from Queue: %s",
                    self.name,
                    jobContext,
                    workLoad,
                )
                continue

            self.__ProcessWorkLoad(jobContext, workLoad)

        LOGGER.debug("<%s> Worker gone...", self.name)

    def __ProcessWorkLoad(self, jobContext: IJobContext, workLoad: IWorkLoad) -> None:
        ro = ResultObject(workLoad)
        try:
            LOGGER.debug("<%s> processing work load %s", self.name, workLoad)
            ro.result = workLoad._Execute(jobContext)  # IGNORE:W0212
            LOGGER.debug("<%s> execution done, result = %.100s", self.name, ro.result)
        except Exception as exc:
            LOGGER.exception("<%s> job exception", self.name)
            ro.exception = exc
            ro.traceback = "Traceback (within worker):\n" + "".join(
                traceback.format_tb(sys.exc_info()[2])
            )

        if jobContext.IsAborted():
            ro.exception = JobAbortedException()

        try:
            LOGGER.debug("<%s> pushing result %s", self.name, workLoad)
            jobContext.PushResult(ro)
            LOGGER.debug("<%s> result pushed %s", self.name, workLoad)
        except BaseException:
            LOGGER.exception("<%s> push result exception", self.name)


class WorkerAbortSignal(Exception):
    pass
