#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2008 Jens Goepfert
#

from typing import Any


class SingletonType(type):
    def __init__(self, name: str, bases: tuple[type, ...], dict: dict) -> None:
        super().__init__(name, bases, dict)
        self.instance: Any = None

    def __call__(self) -> Any:
        if self.instance is None:
            self.instance = super().__call__()
        return self.instance


class Singleton(metaclass=SingletonType):
    pass
