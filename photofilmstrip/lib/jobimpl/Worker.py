#
# Copyright (C) 2018 Jens Goepfert
#

import logging
import queue
import sys
import threading
import traceback

from .IJobContext import IWorker
from .IWorkLoad import IWorkLoad
from .JobAbortedException import JobAbortedException
from .ResultObject import ResultObject

LOGGER = logging.getLogger(__name__)


class Worker(threading.Thread, IWorker):
    """
    A worker thread that processes workloads of a JobContext. The worker belongs
    to a specific group id that decides which JobContexts are executed.
    """

    def __init__(self, jobManager, ctxGroupId, num):
        threading.Thread.__init__(self, name=f"{ctxGroupId}-{num}")

        self.__jobManager = jobManager
        self.__ctxGroupId = ctxGroupId

    def GetContextGroupId(self):
        return self.__ctxGroupId

    def run(self):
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

    def __ProcessWorkLoad(self, jobContext, workLoad):
        ro = ResultObject(workLoad)
        try:
            LOGGER.debug("<%s> processing work load %s", self.name, workLoad)
            ro.result = workLoad._Execute(jobContext)  # IGNORE:W0212
            LOGGER.debug("<%s> execution done, result = %.100s", self.name, ro.result)
        except Exception as inst:  # IGNORE:R0703
            LOGGER.error("<%s> job exception: %s", self.name, inst, exc_info=1)
            ro.exception = inst
            ro.traceback = "Traceback (within worker):\n" + "".join(
                traceback.format_tb(sys.exc_info()[2])
            )

        if jobContext.IsAborted():
            ro.exception = JobAbortedException()

        try:
            LOGGER.debug("<%s> pushing result %s", self.name, workLoad)
            jobContext.PushResult(ro)
            LOGGER.debug("<%s> result pushed %s", self.name, workLoad)
        except BaseException as err:
            LOGGER.error("<%s> push result exception: %s", self.name, err, exc_info=1)


class WorkerAbortSignal(Exception):
    pass
