#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2008 Jens Goepfert
#

import logging
import os
import threading

from gi.repository import GObject

from photofilmstrip.lib.DestructionManager import Destroyable

LOGGER = logging.getLogger(__name__)


class GMainLoop(threading.Thread, Destroyable):
    __instance = None

    def __init__(self):
        threading.Thread.__init__(self, name="GMainLoop")
        Destroyable.__init__(self)

        self.__gMainloop = None

        if os.name == "nt":
            LOGGER.debug("creating GObject MainLoop")
            self.start()

    def run(self):
        LOGGER.debug("GObject MainLoop starting...")

        GObject.threads_init()
        self.__gMainloop = GObject.MainLoop()
        self.__gMainloop.run()

        LOGGER.debug("GObject MainLoop finished")

    def Destroy(self):
        if self.__gMainloop is not None:
            LOGGER.debug("destroying GObject MainLoop thread...")

            self.__gMainloop.quit()
            self.join(1.0)

            LOGGER.debug("GObject MainLoop thread is dead")

            self.__gMainloop = None
        GMainLoop.__instance = None

    @classmethod
    def EnsureRunning(cls):
        if cls.__instance is None:
            cls.__instance = GMainLoop()
