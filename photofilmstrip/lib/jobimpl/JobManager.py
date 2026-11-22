#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

import logging
import multiprocessing
import queue
import threading
from typing import TYPE_CHECKING, Any, Self

from photofilmstrip.lib.common.Singleton import Singleton
from photofilmstrip.lib.DestructionManager import Destroyable

from .IVisualJob import IVisualJob
from .IVisualJobManager import IVisualJobManager
from .JobAbortedException import JobAbortedException
from .LogVisualJobManager import LogVisualJobManager
from .Worker import Worker, WorkerAbortSignal

if TYPE_CHECKING:
    from .IJobContext import IJobContext

LOGGER = logging.getLogger(__name__)


class _JobCtxGroup:
    """
    Handles the processing state of a JobContext and manages a queue with
    JobContexts that are waiting to be processed.
    """

    def __init__(self, workers: list[Worker]) -> None:
        self.__idleQueue: queue.Queue[IJobContext | None] = queue.Queue()

        # holds the JobContext that is currently active
        self.__active: IJobContext | None = None

        # counts how many workers has finished working on the active JobContext
        self.__doneCount = 0

        # if set the acitve JobContext has finshed
        self.__doneEvent = threading.Event()

        # a list with workers working for this context group
        self.__workers = workers

        self.__lock = threading.Lock()

    def Put(self, jobContext: IJobContext | None) -> None:
        """
        Adds a JobContext to the queue
        :param jobContext:
        """
        self.__idleQueue.put(jobContext)

    def Get(self) -> IJobContext | None:
        """
        Returns a JobContext from the queue. Blocks if no JobContext is waiting.
        """
        return self.__idleQueue.get()

    def __enter__(self) -> Self:
        self.__lock.acquire()
        return self

    def __exit__(self, typ, value, traceback) -> None:
        self.__lock.release()

    def Active(self) -> IJobContext | None:
        """
        Return the currently active JobContext.
        """
        return self.__active

    def SetActive(self, jobContext: IJobContext | None) -> None:
        """
        Sets the given JobContext as active. Resets the counter of finished
        workers and the doneEvent.
        :param jobContext:
        """
        self.__active = jobContext
        if jobContext is not None:
            self.__doneCount = 0
            self.__doneEvent.clear()

    def DoneCount(self) -> int:
        """
        Returns the number of finished workers for the active JobContext.
        Only used for logging purposes.
        """
        return self.__doneCount

    def CheckBusy(self) -> bool:
        """
        Returns True if workers are still busy with the active JobContext.
        """
        return self.__doneCount < len(self.__workers)

    def IncDoneCount(self) -> None:
        """
        Must be called when a worker finished the last workload of the active
        JobContext.
        """
        self.__doneCount += 1

    def SetDoneEvent(self) -> None:
        """
        Must be called when the last worker finished the last workload of the
        active JobContext.
        """
        self.__doneEvent.set()

    def WaitDoneEvent(self) -> None:
        """
        Must be called to block a finished worker until the last worker has
        finished.
        """
        self.__doneEvent.wait()

    def Workers(self) -> list[Worker]:
        return self.__workers


class JobManager(Singleton, Destroyable):
    DEFAULT_CTXGROUP_ID = "general"

    def __init__(self) -> None:
        Destroyable.__init__(self)
        self.__defaultVisual = LogVisualJobManager()
        self.__visuals: list[IVisualJobManager] = [self.__defaultVisual]

        self.__destroying = False
        self.__jobCtxGroups: dict[str, _JobCtxGroup] = {}

    def AddVisual(self, visual: IVisualJobManager) -> None:
        assert isinstance(visual, IVisualJobManager)
        if self.__defaultVisual in self.__visuals:
            self.__visuals.remove(self.__defaultVisual)

        if visual not in self.__visuals:
            self.__visuals.append(visual)

    def RemoveVisual(self, visual: IVisualJobManager) -> None:
        if visual in self.__visuals:
            self.__visuals.remove(visual)

        if len(self.__visuals) == 0:
            self.__visuals.append(self.__defaultVisual)

    def Init(self, workerCtxGroup=None, workerCount=None) -> None:
        if workerCtxGroup is None:
            workerCtxGroup = JobManager.DEFAULT_CTXGROUP_ID
        if workerCount is None:
            workerCount = multiprocessing.cpu_count()

        if workerCtxGroup in self.__jobCtxGroups:
            raise RuntimeError("group already initialized")

        workers = []
        i = 0
        while i < workerCount:
            LOGGER.debug("creating worker for group %s", workerCtxGroup)
            worker = Worker(self, workerCtxGroup, i)
            workers.append(worker)

            i += 1

        jcGroup = _JobCtxGroup(workers)
        self.__jobCtxGroups[workerCtxGroup] = jcGroup

        for worker in workers:
            worker.start()

    def EnqueueContext(self, jobContext: IJobContext) -> None:
        if jobContext.GetGroupId() not in self.__jobCtxGroups:
            raise RuntimeError(f"job group {jobContext.GetGroupId()} not available")

        LOGGER.debug("%s: register job", jobContext)

        jcGroup = self.__jobCtxGroups[jobContext.GetGroupId()]
        jcGroup.Put(jobContext)

        for visual in self.__visuals:
            if isinstance(jobContext, IVisualJob):
                try:
                    visual.RegisterJob(jobContext)
                except Exception:
                    LOGGER.exception(
                        "RegisterJob for visual <%s> failed",
                        visual,
                    )

    def _GetWorkLoad(self, workerCtxGroup) -> Any:
        """
        Retrieves a workload of the given context group.
        :param workerCtxGroup:
        """
        jcGroup = self.__jobCtxGroups[workerCtxGroup]

        try:
            with jcGroup:
                while jcGroup.Active() is None:
                    jcIdle = jcGroup.Get()
                    if jcIdle is None:
                        raise WorkerAbortSignal()
                    if self.__StartCtx(jcIdle):
                        jcGroup.SetActive(jcIdle)

                if self.__destroying:
                    # if in destroying state raise Queue.Empty() to enter
                    # the except section and get FinishCtx() called
                    raise queue.Empty()
                jobCtxActive = jcGroup.Active()
                assert jobCtxActive is not None
                workLoad = jobCtxActive.GetWorkLoad()
                return jobCtxActive, workLoad  # FIXME: no tuple
        except queue.Empty:
            # no more workloads, job done, only __FinishCtx() needs to be done
            # wait for all workers to be done
            with jcGroup:
                jcGroup.IncDoneCount()

            if jcGroup.CheckBusy():
                LOGGER.debug(
                    "<%s> block until ready... %s",
                    threading.current_thread().name,
                    jcGroup.DoneCount(),
                )
                jcGroup.WaitDoneEvent()
                LOGGER.debug(
                    "<%s> block released continuing... %s",
                    threading.current_thread().name,
                    jcGroup.DoneCount(),
                )
            else:
                with jcGroup:
                    jobCtxActive = jcGroup.Active()
                    if jobCtxActive is not None:
                        jcGroup.SetActive(None)
                        self.__FinishCtx(jobCtxActive)

                LOGGER.debug(
                    "<%s> set done... %s",
                    threading.current_thread().name,
                    jcGroup.DoneCount(),
                )
                jcGroup.SetDoneEvent()

            if self.__destroying:
                raise WorkerAbortSignal()
            else:
                raise queue.Empty()

    def __StartCtx(self, ctx) -> bool:
        LOGGER.debug(
            "<%s> starting %s...", threading.current_thread().name, ctx.GetName()
        )
        try:
            ctx._Begin()  # pylint: disable=protected-access
        except JobAbortedException:
            return False
        except Exception as exc:
            LOGGER.exception("error starting %s", ctx.GetName())
            try:
                ctx.Abort(f"Error: {exc}")
            except:
                LOGGER.exception(
                    "error while aborting faulty started %s",
                    ctx.GetName(),
                )
            return False

        LOGGER.debug("started %s", ctx.GetName())
        return True

    def __FinishCtx(self, ctx) -> None:
        LOGGER.debug(
            "<%s> finalizing %s...", threading.current_thread().name, ctx.GetName()
        )
        try:
            ctx._Done()  # pylint: disable=protected-access
        except:
            LOGGER.exception("error finishing %s", ctx.GetName())
        finally:
            LOGGER.debug("finished %s", ctx.GetName())

        for visual in self.__visuals:
            if isinstance(ctx, IVisualJob):
                try:
                    visual.RemoveJob(ctx)
                except Exception:
                    LOGGER.exception("RemoveJob for visual <%s> failed", visual)

    def Destroy(self) -> None:
        LOGGER.debug("start destroying")
        self.__destroying = True
        for jcGroup in self.__jobCtxGroups.values():
            for worker in jcGroup.Workers():
                # put invalid jobs in idle queue to release the blocking state
                jcGroup.Put(None)

            for worker in jcGroup.Workers():
                LOGGER.debug("<%s> joining...", worker.name)
                worker.join(3)
                if worker.is_alive():
                    LOGGER.warning("<%s> join failed", worker.name)
                else:
                    LOGGER.debug("<%s> joined!", worker.name)

        LOGGER.debug("destroyed")
