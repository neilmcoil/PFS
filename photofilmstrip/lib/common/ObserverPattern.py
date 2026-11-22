#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2008 Jens Goepfert
from typing import Any


class Observer:
    def ObservableUpdate(self, obj: object, arg: Any) -> None:
        raise NotImplementedError()


class Observable:
    def __init__(self) -> None:
        self.__observers: list[Observer] = []

    def AddObserver(self, observer: Observer) -> None:
        if isinstance(observer, Observer):
            if observer not in self.__observers:
                self.__observers.append(observer)
        else:
            raise TypeError()

    def RemoveObserver(self, observer: Observer) -> None:
        self.__observers.remove(observer)

    def Notify(self, arg: Any = None) -> None:
        for observer in self.__observers:
            observer.ObservableUpdate(self, arg)
