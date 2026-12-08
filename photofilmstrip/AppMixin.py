#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2011 Jens Goepfert
#

import logging
import logging.config
import os
import sys

from photofilmstrip.lib.DestructionManager import DestructionManager


class AppMixin:
    def __init__(self):
        self.InitLogging()

    def InitLogging(self):
        cfg_path = os.path.join(os.getcwd(), "logging.conf")
        config_error = None
        if os.path.isfile(cfg_path):
            try:
                logging.config.fileConfig(cfg_path, disable_existing_loggers=False)
                return
            except Exception as exc:  # noqa: BLE001
                config_error = exc

        lvl = logging.DEBUG if "-d" in sys.argv else logging.INFO
        logging.basicConfig(
            level=lvl,
            format=self._GetLogFormat(),
            filename=self._GetLogFilename(),
            force=config_error is not None,
        )
        if config_error is not None:
            logging.getLogger(__name__).warning(
                "Cannot load logging configuration %s; using default logging: %s",
                cfg_path,
                config_error,
            )

    def InitI18N(self):
        from photofilmstrip.action.ActionI18N import ActionI18N

        ActionI18N().Execute()

    def InitGLib(self):
        import gi

        gi.require_version("Gst", "1.0")
        gi.require_version("GstController", "1.0")
        gi.require_version("GES", "1.0")
        gi.require_version("Pango", "1.0")
        gi.require_version("GstPbutils", "1.0")

        from gi.repository import GES, Gst

        Gst.init(None)
        GES.init()

    def Start(self):
        self.InitI18N()
        self.InitGLib()

        DestructionManager()

        from photofilmstrip.lib.jobimpl.JobManager import JobManager

        JobManager().Init(workerCount=2)
        JobManager().Init("render")
        JobManager().Init("scale", workerCount=1)

        try:
            return self._OnStart()
        finally:
            DestructionManager().Destroy()

    def _GetLogFormat(self):
        return "%(asctime)s (%(levelname)s) [%(process)d:%(threadName)s] %(name)s: %(message)s"

    def _GetLogFilename(self):
        return None

    def _OnStart(self):
        raise NotImplementedError()
