#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2008 Jens Goepfert
#

import logging

from photofilmstrip.lib.common.Singleton import Singleton

LOGGER = logging.getLogger(__name__)


class IDestroyable:
    def Destroy(self) -> None:
        raise NotImplementedError()


class Destroyable(IDestroyable):
    def __init__(self) -> None:
        DestructionManager().AddDestroyable(self)


class DestructionManager(Singleton):
    def __init__(self) -> None:
        self.__destroyables: list[IDestroyable] = []

    def AddDestroyable(self, destroyable: IDestroyable) -> None:
        assert isinstance(destroyable, IDestroyable)
        self.__destroyables.append(destroyable)

    def Destroy(self) -> None:
        while self.__destroyables:
            dest = self.__destroyables.pop(0)
            LOGGER.debug("destroying '%s'", dest)

            try:
                dest.Destroy()

                LOGGER.debug("destroyed '%s'", dest)
            except BaseException:
                LOGGER.exception("could not destroy '%s'", dest)

        LOGGER.debug("everything destroyed")
