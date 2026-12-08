#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2018 Jens Goepfert
#
from __future__ import annotations

import importlib
import logging

from photofilmstrip.lib.DestructionManager import Destroyable

LOGGER = logging.getLogger(__name__)


class UxService(Destroyable):
    __instance = None

    @classmethod
    def GetInstance(cls) -> UxService:
        if cls.__instance is None:
            cls.__instance = UxService()
        return cls.__instance

    def __init__(self) -> None:
        Destroyable.__init__(self)

        self.uxAdapters = []

        for modname in ("gnome", "uwp"):
            try:
                ux_module = importlib.import_module("photofilmstrip.ux." + modname)
            except:
                LOGGER.debug("importing UxAdapter '%s' failed", modname, exc_info=True)
                continue

            if hasattr(ux_module, "ux_init"):
                try:
                    uxAdapter = ux_module.ux_init()
                    if isinstance(uxAdapter, UxAdapter):
                        self.uxAdapters.append(uxAdapter)
                except:
                    LOGGER.exception("initializing UxAdapter '%s' failed", ux_module)

    def Initialize(self) -> None:
        for uxAdapter in self.uxAdapters:
            uxAdapter.OnInit()

    def Start(self) -> None:
        for uxAdapter in self.uxAdapters:
            uxAdapter.OnStart()

    def Destroy(self) -> None:
        for uxAdapter in self.uxAdapters:
            uxAdapter.OnDestroy()


class UxAdapter:
    def OnInit(self) -> None:
        """
        Triggers on right before GUI is started.
        """
        raise NotImplementedError()

    def OnStart(self) -> None:
        """
        Triggers right after the process has started. Raise
        PreventStartupSignal if startup may be prevented
        """

    def OnDestroy(self) -> None:
        """
        Triggers on shut down to clean up stuff.
        """


class Ux:
    """
    Entity for user experience information
    """

    def __init__(self) -> None:
        self.uxEvents: list[str] = []

    def AddUxEvent(self, uxEvent: str) -> None:
        self.uxEvents.append(uxEvent)

    def GetUxEvents(self) -> list[str]:
        return self.uxEvents


class UxPreventStartupSignal(Exception):
    pass
