#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

import sys
from typing import Any

from .IWorkLoad import IWorkLoad


class ResultObject:
    def __init__(self, source: IWorkLoad) -> None:
        assert isinstance(source, IWorkLoad)
        self.__source = source
        self.result: Any = None
        self.exception: Exception | None = None
        self.traceback: str | None = None

    def GetSource(self) -> IWorkLoad:
        return self.__source

    def GetResult(self, printTraceback: bool = True) -> Any:
        if self.exception:
            if printTraceback and self.traceback is not None:
                print(self.traceback, end=" ", file=sys.stderr)
            raise self.exception  # pylint: disable=raising-bad-type
        else:
            return self.result


class NoResultObject(ResultObject):
    pass
