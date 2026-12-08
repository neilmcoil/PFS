#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2017 Jens Goepfert
#

import logging
import threading

from photofilmstrip.lib.jobimpl.VisualJob import VisualJob
from photofilmstrip.lib.jobimpl.Worker import JobAbortedException
from photofilmstrip.lib.jobimpl.WorkLoad import WorkLoad
from photofilmstrip.ux.Ux import Ux

LOGGER = logging.getLogger(__name__)


class RenderJob(VisualJob, Ux):
    def __init__(self, name, renderer, tasks):
        VisualJob.__init__(self, name, groupId="render")
        Ux.__init__(self)
        self.renderer = renderer
        self.tasks = tasks
        self.outputFile = renderer.GetOutputFile()

        self.SetMaxProgress(len(tasks))

        self.resultsForRendererLock = threading.Lock()
        self.resultForRendererIdx = 0
        self.resultsForRendererCache = {}

        self.taskResultCacheLock = threading.Lock()
        self.taskResultCache = {}
        self.finalizeHandler = self.renderer.GetFinalizeHandler()

    def GetOutputFile(self):
        return self.outputFile

    def Done(self):
        if self.IsAborted():
            self.renderer.ProcessAbort()
        self.renderer.Finalize()

        LOGGER.debug(
            "task cache: %s; result cache: %s",
            len(self.taskResultCache),
            len(self.resultsForRendererCache),
        )
        self.taskResultCache = {}
        self.resultsForRendererCache = {}
        self.finalizeHandler = None
        self.renderer = None
        self.tasks = None

    def Begin(self):
        # prepare task queue
        LOGGER.debug("%s: prepare task queue", self.GetName())

        # dirty hack to get subtitle file created before renderer got prepared
        if self.tasks and self.tasks[0].GetKey() == "subtitle":
            task = self.tasks.pop(0)
            task.Run(self)

        for idx, task in enumerate(self.tasks):
            self._RegisterTaskResult(task, False)

            prt = RendererResultTask(idx, task)
            self.AddWorkLoad(prt)

        # prepare the renderer, creates the sink pipe
        self.renderer.Prepare()

    def _RegisterTaskResult(self, task, isSubTask):
        if isSubTask:
            # no finalize for subtasks
            finalizeHandler = None
        else:
            finalizeHandler = self.finalizeHandler
        # make sure that a real sub task is not processed from FinalizeHandler
        # so generate a special key for subtasks
        key = f"{task.GetKey()}{isSubTask}"
        if key in self.taskResultCache:
            trce = self.taskResultCache[key]
            isNew = False
        else:
            trce = TaskResultCacheEntry(task, self, finalizeHandler)
            self.taskResultCache[key] = trce
            isNew = True

        LOGGER.debug(
            "Registering %s (isSubTask=%s) -> new refCount=%d",
            task.GetKey(),
            isSubTask,
            trce.refCount,
        )
        trce.refCount += 1
        if isNew:
            # A cached task runs only once, regardless of its consumer count.
            # Register only its direct inputs, recursively once per cache entry.
            for subTask in task.subTasks:
                self._RegisterTaskResult(subTask, True)
        return isNew

    def GetWorkLoad(self):
        task = VisualJob.GetWorkLoad(self)
        self.SetInfo(task.GetInfo())

        LOGGER.debug(
            "%s: %s - start",
            self.GetName(),
            task.GetKey(),
        )

        return task

    def PushResult(self, resultObject):
        """
        overrides IJobContext.PushResult
        """
        task = resultObject.GetSource()
        LOGGER.debug(
            "%s: %s - done",
            self.GetName(),
            task.GetKey(),
        )

        try:
            result = resultObject.GetResult()
            self.resultsForRendererCache[task.idx] = result
        except JobAbortedException:
            pass
        with self.resultsForRendererLock:
            while self.resultForRendererIdx in self.resultsForRendererCache:
                idx = self.resultForRendererIdx

                LOGGER.debug(
                    "%s: resultToFetch: %s, remaining %s",
                    self.GetName(),
                    idx,
                    len(self.resultsForRendererCache),
                )

                imgData = self.resultsForRendererCache[idx]
                if imgData:
                    self.renderer.ToSink(imgData)
                del self.resultsForRendererCache[idx]
                self.resultForRendererIdx += 1

                self.StepProgress()
            LOGGER.debug(
                "%s: result not available: %s, remaining %s",
                self.GetName(),
                self.resultForRendererIdx,
                len(self.resultsForRendererCache),
            )

    def ProcessSubTask(self, task, isSubTask=True):
        key = f"{task.GetKey()}{isSubTask}"
        with self.taskResultCacheLock:
            trce = self.taskResultCache[key]
        # Do not hold the cache lock while running recursive subtasks.
        result = trce.GetResult()
        with self.taskResultCacheLock:
            trce.refCount -= 1
            if trce.refCount < 0:
                LOGGER.warning("%s: refCount went negative for %s", self.GetName(), key)
                trce.refCount = 0
            if trce.refCount == 0:
                LOGGER.debug(
                    "%s: clear cached result %s",
                    self.GetName(),
                    key,
                )
                del self.taskResultCache[key]
            else:
                LOGGER.debug(
                    "%s: result ref count %s %s",
                    self.GetName(),
                    trce.refCount,
                    key,
                )

        return result


class RendererResultTask(WorkLoad):
    """
    its more like a dummy task just to assure the correct reference counting
    of task results especially concerning sub tasks.
    """

    def __init__(self, idx, task):
        WorkLoad.__init__(self)
        self.idx = idx
        self.task = task

    def GetKey(self):
        return self.idx

    def Run(self, jobContext):
        # self.task is not really a sub task, but is processed as a sub task to
        # use the result cache
        return jobContext.ProcessSubTask(self.task, False)

    def GetInfo(self):
        return self.task.GetInfo()


class TaskResultCacheEntry:
    NO_RESULT = object()

    def __init__(self, task, renderJob, finalizeHandler):
        self.task = task
        self.renderJob = renderJob
        self.finalizeHandler = finalizeHandler
        self.refCount = 0
        self.result = TaskResultCacheEntry.NO_RESULT
        self.lock = threading.Lock()

    def SetResult(self, result):
        assert self.result is TaskResultCacheEntry.NO_RESULT
        self.result = result

    def GetResult(self):
        with self.lock:
            if self.result is TaskResultCacheEntry.NO_RESULT:
                result = self.task.Run(self.renderJob)
                if self.finalizeHandler and result:
                    result = self.finalizeHandler.ProcessFinalize(result)
                self.result = result
            return self.result
