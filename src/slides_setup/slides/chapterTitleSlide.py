from manim import *

from ..theme import config as c
from ..objects.slideText import SlideText


class ChapterTitleSlide(VMobject):
    """
    This Class is used to Create a Chapter Title Slide. It is inteded to be used to show a new chapter has started.
    It Contains a Chapter Title. It does not contain a slidecounter.
    """

    def __init__(
        self,
        title: str | list[str] = "Chapter Title",
        **kwargs,
    ):
        """
        Parameters
        ----------
        title : str | list
            The title of the chapter
        """
        super().__init__(**kwargs)

        self.title = title
        self.add(self.make_all())

    def make_title(self, title=None):
        conf = c.ChapterTitleSlide.Title

        if title is None:
            title = self.title

        # text = Text(title, weight=conf.Title.weight).set_color(conf.Title.color)
        text = SlideText(
            title,
            color=conf.color,
            font=conf.font,
            weight=conf.weight,
            alignment=conf.alignment,
        )
        text.scale(conf.scaling)
        return text

    def make_separator(self):
        conf = c.ChapterTitleSlide.Separator
        return DashedLine(start=conf.start, end=conf.end, color=conf.color)

    def make_all(self) -> VGroup:
        sep = self.make_separator()
        title = self.make_title().align_to(sep, UR).shift(DL * 0.2)
        return VGroup(sep, title)
