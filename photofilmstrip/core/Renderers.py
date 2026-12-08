#
# PhotoFilmStrip - Creates movies out of your pictures.
#
# Copyright (C) 2011 Jens Goepfert
#

import photofilmstrip.core.renderer.CairoRenderer as CR
import photofilmstrip.core.renderer.GStreamerRenderer as GSR
import photofilmstrip.core.renderer.SingleFileRenderer as SFR
from photofilmstrip.core.BaseRenderer import BaseRenderer

RENDERERS: list[type[BaseRenderer]] = [SFR.SingleFileRenderer]

RENDERERS.extend(
    [
        GSR.VCDFormat,
        GSR.SVCDFormat,
        GSR.DVDFormat,
        GSR.OggTheoraVorbis,
        GSR.MkvX264AC3,
        GSR.Mp4X264AAC,
        GSR.Mp4X265AAC,
    ]
)

RENDERERS.extend([CR.CairoRenderer])
