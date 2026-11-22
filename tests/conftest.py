import gettext

gettext.NullTranslations().install()

import gi

gi.require_version("Gst", "1.0")
gi.require_version("GES", "1.0")
