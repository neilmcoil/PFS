#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2018 Jens Goepfert
#
from collections.abc import Iterator


class Point:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def __str__(self) -> str:
        return f"Point({self.x}, {self.y})"

    def __repr__(self) -> str:
        return str(self)

    def __iter__(self) -> Iterator[float]:
        yield self.x
        yield self.y


class Rect:
    def __init__(self, width: float, height: float) -> None:
        self.width = width
        self.height = height
        self.ratio = width / height

    def __str__(self) -> str:
        return f"Rect({self.width}, {self.height})"

    def __repr__(self) -> str:
        return str(self)

    def __iter__(self) -> Iterator[float]:
        yield self.width
        yield self.height

    def ApplyWidth(self, targetRect: "Rect") -> "Rect":
        return Rect(targetRect.width, targetRect.width / self.ratio)

    def ApplyHeight(self, targetRect: "Rect") -> "Rect":
        return Rect(targetRect.height * self.ratio, targetRect.height)

    def Invert(self) -> "Rect":
        return Rect(self.height, self.width)

    def CheckIsVertical(self) -> bool:
        return self.height > self.width

    def FitInside(self, targetRect: "Rect") -> "Rect":
        new_width = targetRect.height * self.ratio
        if new_width <= targetRect.width:
            result = Rect(new_width, targetRect.height)
        else:
            new_height = targetRect.width / self.ratio
            result = Rect(targetRect.width, new_height)
        return result

    def AlignCenter(self, targetRect: "Rect") -> "Point":
        new_x = (targetRect.width - self.width) / 2
        new_y = (targetRect.height - self.height) / 2
        return Point(new_x, new_y)
