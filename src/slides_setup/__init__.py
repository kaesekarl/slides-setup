####################################################################################################################################################
# Python Imports
####################################################################################################################################################

import numpy as np
from manim import *


from .theme import config as c

# To change the theme, set the "Theme" variable in the config.py
from .theme.config import ColorScheme as cs
from .objects.orderedList import OrderedList

# All kinds of Tool-Types
from .objects.slideCounter import Counter

# All kinds of Custom VMobject-Types
from .objects.triangleGroup import TriangleGroup
from .objects.unorderedList import UnorderedList

# All kinds of Slide-Types
from .slides.basicSlide import BasicSlide
from .slides.chapterTitleSlide import ChapterTitleSlide
from .slides.presentationSlide import Slide
from .slides.titleSlide import TitleSlide

# Shared state (global counter, separator coordinates)
from .state import SEPARATOR_BOT, SEPARATOR_COORDS, SEPARATOR_TOP, count

####################################################################################################################################################
# Manim Imports
####################################################################################################################################################


####################################################################################################################################################
# Slides-Setup Imports
####################################################################################################################################################


####################################################################################################################################################
# Some basic settings for scene. Can be changed. Values should be stored in config
####################################################################################################################################################

config.background_color = c.Slide.Background.color
Text.set_default(font=c.Slide.Text.font)
Text.set_default(font_size=c.Slide.Text.font_size)
# MarkupText.set_default(font=c.Slide.Text.font)
# MarkupText.set_default(font_size=c.Slide.Text.font_size)
# BulletedList.set_default(font=c.Slide.Text.font)
# BulletedList.set_default(font_size=c.Slide.Text.font_size)
