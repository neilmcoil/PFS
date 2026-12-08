#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2017 Jens Goepfert
#
from __future__ import annotations

import os
from collections.abc import Iterable
from typing import TYPE_CHECKING

from photofilmstrip.core import PILBackend
from photofilmstrip.core.Subtitle import SubtitleSrt

if TYPE_CHECKING:
    from PIL.Image import Image

    from photofilmstrip.core.geom import Rect
    from photofilmstrip.core.Picture import Picture
    from photofilmstrip.core.RenderJob import RenderJob


class Task:
    def __init__(self) -> None:
        self.info = ""
        self.subTasks: list[Task] = []

    def __str__(self) -> str:
        return f"{self.__class__.__name__}: {self.info}"

    def IterSubTasks(self) -> Iterable[Task]:
        for subTask in self.subTasks:
            yield from subTask.IterSubTasks()
            yield subTask

    def GetInfo(self) -> str:
        return self.info

    def SetInfo(self, info: str) -> None:
        self.info = info

    def GetKey(self) -> str:
        raise NotImplementedError()

    def Run(self, jobContext: RenderJob) -> Image | None:
        raise NotImplementedError()


class TaskSubtitle(Task):
    def __init__(self, picCountFactor: float, pics: list[Picture]):
        Task.__init__(self)
        self.__picCountFactor = picCountFactor
        self.__pics = pics
        self.SetInfo(_("generating subtitle"))

    def __HasComments(self) -> bool:
        for pic in self.__pics:
            if pic.GetComment():
                return True
        return False

    def GetKey(self) -> str:
        return "subtitle"

    def Run(self, jobContext: RenderJob) -> None:
        if self.__HasComments():
            outFile = jobContext.GetOutputFile()
            baseFile = os.path.splitext(outFile)[0]
            st = SubtitleSrt(baseFile, self.__picCountFactor)
            st.Start(self.__pics)


class TaskLoadPic(Task):
    def __init__(self, picture: Picture) -> None:
        Task.__init__(self)
        self.picture = picture

    def GetKey(self) -> str:
        return f"LoadPic_{self.picture.GetKey()}"

    def Run(self, jobContext: RenderJob) -> Image:
        return PILBackend.GetImage(self.picture)


class TaskImaging(Task):
    def __init__(self, resolution) -> None:
        Task.__init__(self)
        self.resolution = resolution
        self.draft = False

    def SetDraft(self, value: bool):
        self.draft = value


class TaskCropResize(TaskImaging):
    def __init__(
        self, picture: Picture, rect: Rect, resolution: tuple[int, int]
    ) -> None:
        TaskImaging.__init__(self, resolution)
        self.picture = picture
        self.rect = rect
        self.taskLoadPic = TaskLoadPic(picture)
        self.subTasks.append(self.taskLoadPic)

    def GetKey(self) -> str:
        return (
            f"CropAndResize_{self.taskLoadPic.GetKey()}_{self.rect}_{self.resolution}"
        )

    def Run(self, jobContext: RenderJob) -> Image:
        image = jobContext.ProcessSubTask(self.taskLoadPic)
        img = PILBackend.CropAndResize(image, self.rect, self.resolution, self.draft)
        return img


class TaskTrans(TaskImaging):
    def __init__(
        self,
        kind: int,
        percentage: float,
        pic1: Picture,
        rect1: Rect,
        pic2: Picture,
        rect2: Rect,
        resolution: tuple[int, int],
    ):
        TaskImaging.__init__(self, resolution)
        self.kind = kind
        self.percentage = percentage
        self.taskPic1 = TaskCropResize(pic1, rect1, resolution)
        self.taskPic2 = TaskCropResize(pic2, rect2, resolution)
        self.subTasks.append(self.taskPic1)
        self.subTasks.append(self.taskPic2)

    def SetDraft(self, value: bool) -> None:
        TaskImaging.SetDraft(self, value)
        self.taskPic1.SetDraft(self.draft)
        self.taskPic2.SetDraft(self.draft)

    def GetKey(self) -> str:
        return f"TaskTrans_{self.kind}_{self.percentage}_{self.taskPic1.GetKey()}_{self.taskPic2.GetKey()}"

    def Run(self, jobContext: RenderJob) -> Image:
        image1 = jobContext.ProcessSubTask(self.taskPic1)
        image2 = jobContext.ProcessSubTask(self.taskPic2)
        img = PILBackend.Transition(self.kind, image1, image2, self.percentage)

        return img
