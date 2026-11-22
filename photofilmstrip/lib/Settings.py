#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2011 Jens Goepfert
#
from __future__ import annotations

import locale
import logging
import os
import tempfile
from configparser import ConfigParser
from typing import Any

from photofilmstrip import Constants
from photofilmstrip.lib.common.Singleton import Singleton
from photofilmstrip.lib.util import IsPathWritable

LOGGER = logging.getLogger(__name__)


class Settings(Singleton):
    def __init__(self) -> None:
        self.cp = ConfigParser()

        if IsPathWritable(Constants.APP_DIR):
            setPath = Constants.APP_DIR
        else:
            userpath = os.path.expanduser("~")
            if userpath == "~":
                userpath = tempfile.gettempdir()
            setPath = userpath

        self.filename = os.path.join(setPath, f".{Constants.APP_NAME}")

        LOGGER.debug("settings file: %s", self.filename)

        self.Load()

    def Load(self) -> None:
        if os.path.isfile(self.filename):
            self.cp.read(self.filename, "utf-8")

        if not self.cp.has_section("General"):
            self.cp.add_section("General")

        if not self.cp.has_section("History"):
            self.cp.add_section("History")

        if not self.cp.has_section("Profiles"):
            self.cp.add_section("Profiles")

    def Save(self) -> None:
        try:
            with open(self.filename, "w", encoding="utf-8") as fd:
                self.cp.write(fd)
        except OSError:
            pass

    def SetLanguage(self, lang: str) -> None:
        self.Load()
        self.cp.set("General", "Language", lang)
        self.Save()

    def GetLanguage(self) -> str:
        self.Load()
        if self.cp.has_option("General", "Language"):
            return self.cp.get("General", "Language")
        defLang = locale.getdefaultlocale()[0]
        if defLang is None:
            defLang = ""
        return defLang

    def SetFileHistory(self, fileList: list[str]) -> None:
        self.Load()
        self.cp.remove_section("History")
        self.cp.add_section("History")
        for idx, filename in enumerate(fileList):
            if idx < 10 and os.path.exists(filename):
                self.cp.set("History", str(idx), os.path.abspath(filename))
        self.Save()

    def GetFileHistory(self) -> list[str]:
        self.Load()
        fileList = []
        for idx in range(10):
            if self.cp.has_option("History", str(idx)):
                filename = self.cp.get("History", str(idx))
                if os.path.exists(filename) and filename not in fileList:
                    fileList.append(filename)

        return fileList

    def ClearFileHistory(self) -> None:
        self.Load()
        self.cp.remove_section("History")
        self.cp.add_section("History")
        self.Save()

    def SetProjectPath(self, path: str) -> None:
        self.Load()
        self.cp.set("General", "ProjectPath", path)
        self.Save()

    def GetProjectPath(self) -> str:
        self.Load()
        if self.cp.has_option("General", "ProjectPath"):
            return self.cp.get("General", "ProjectPath")
        return ""

    def SetImagePath(self, path: str) -> None:
        self.Load()
        self.cp.set("General", "ImagePath", path)
        self.Save()

    def GetImagePath(self) -> str:
        self.Load()
        if self.cp.has_option("General", "ImagePath"):
            return self.cp.get("General", "ImagePath")
        return ""

    def SetAudioPath(self, path: str) -> None:
        self.Load()
        self.cp.set("General", "AudioPath", path)
        self.Save()

    def GetAudioPath(self) -> str:
        self.Load()
        if self.cp.has_option("General", "AudioPath"):
            return self.cp.get("General", "AudioPath")
        return ""

    def SetLastProfile(self, profile: str) -> None:
        self.Load()
        self.cp.set("General", "LastProfile", str(profile))
        self.Save()

    def GetLastProfile(self) -> str | None:
        self.Load()
        if self.cp.has_option("General", "LastProfile"):
            try:
                return self.cp.get("General", "LastProfile")
            except:  # noqa: S110
                pass
        return None

    def SetUsedRenderer(self, renderer: Any) -> None:
        self.Load()
        self.cp.set("General", "Renderer", str(renderer))
        self.Save()

    def GetUsedRenderer(self) -> int | None:
        self.Load()
        if self.cp.has_option("General", "Renderer"):
            try:
                return self.cp.getint("General", "Renderer")
            except:  # noqa: S110
                pass
        return None

    def SetLastKnownVersion(self, version: str) -> None:
        self.Load()
        self.cp.set("General", "LastKnownVersion", version)
        self.Save()

    def GetLastKnownVersion(self) -> str:
        self.Load()
        if self.cp.has_option("General", "LastKnownVersion"):
            return self.cp.get("General", "LastKnownVersion")
        return "0.0.0"

    def SetRenderProperties(self, renderer: str, props: dict[str, str]) -> None:
        self.Load()
        if self.cp.has_section(renderer):
            self.cp.remove_section(renderer)
        self.cp.add_section(renderer)
        for prop, value in props.items():
            self.cp.set(renderer, prop, value)
        self.Save()

    def GetRenderProperties(self, renderer: str) -> dict[str, str]:
        self.Load()
        result: dict[str, str] = {}
        if not self.cp.has_section(renderer):
            return result
        for prop, value in self.cp.items(renderer):
            result[prop] = value

        return result
