####################################################################################################################################################
# Python Imports
####################################################################################################################################################

import numpy as np
from manim import *
from manim_slides import Slide as _ManimSlide


class Slide(_ManimSlide):
    def pause(self):
        self.next_slide()


# from manim_presentation import (
#     Slide,
# )  # I don't use this for the presentation itself, i create separate files in the end (see concat_scenes.py)

import src.config.config as c

# To change the theme, set the "Theme" variable in the config.py
from src.config.config import ColorScheme as cs
from src.objects.orderedList import OrderedList

# All kinds of Tool-Types
from src.objects.slideCounter import Counter

# All kinds of Custom VMobject-Types
from src.objects.triangleGroup import TriangleGroup
from src.objects.unorderedList import UnorderedList

# All kinds of Slide-Types
from src.slides.basicSlide import BasicSlide
from src.slides.chapterTitleSlide import ChapterTitleSlide
from src.slides.titleSlide import TitleSlide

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

####################################################################################################################################################
# Some values/states that should be tracked across Classes
####################################################################################################################################################

count = Counter(1, 10)
SEPARATOR_COORDS = [(0, 3, 0), (0, -3, 0)]
SEPARATOR_TOP = SEPARATOR_COORDS[0]
SEPARATOR_BOT = SEPARATOR_COORDS[1]

####################################################################################################################################################
# Stuff to import at the Start of Files
####################################################################################################################################################

# import os
# import sys
# parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# sys.path.insert(0, parent_dir)
#
# from setup import *
