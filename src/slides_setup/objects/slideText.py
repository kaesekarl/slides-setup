from manim import *
from manim.typing import Vector3D

from ..theme import config as c


class SlideText(VMobject):
    """
    Creates Text as used in Slides. Line breaks happen when a list of
    strings is given instead of a single string.

    Every line gets an invisible reference glyph (tallest ascender +
    lowest descender) prepended before rendering, so all lines report
    the same bounding-box height regardless of which letters they
    actually contain. This keeps vertical rhythm between lines
    consistent instead of depending on font metrics of that line's
    specific characters.

    Each line is rendered at a much larger font_size internally and then
    scaled back down. This works around a known Manim/Pango bug where
    small font_size values (roughly below 20) produce uneven, incorrect
    letter kerning (see ManimCommunity/manim#2844). Rendering large and
    scaling down avoids the bug while keeping the final on-screen size
    identical.

    No positioning or scaling of the overall result is done here.
    """

    _HEIGHT_REFERENCE = "|g"  # full ascender + full descender
    _RENDER_SCALE = 4  # render this many times larger, then scale down

    def __init__(
        self,
        text: str | list[str],
        color: ManimColor = c.Text.color,
        font: str = c.Text.font,
        weight: str = c.Text.weight,
        font_size: float = c.Text.font_size,
        alignment=c.Text.alignment,
        line_spacing: float = c.Text.line_spacing,
        **kwargs,
    ):
        super().__init__(**kwargs)

        self.text = text
        self.color = color
        self.font = font
        self.weight = weight
        self.font_size = font_size
        self.alignment = alignment
        self.line_spacing = line_spacing

        if isinstance(self.text, str):
            lines = [self.text]
        elif isinstance(self.text, list):
            lines = self.text
        else:
            raise TypeError(
                f"Type of text should be str or list[str] but is {type(self.text)}"
            )

        text_lines = VGroup(*[self._create_slide_text_line(line) for line in lines])

        if len(text_lines) > 1:
            text_lines.arrange(
                DOWN,
                buff=self.line_spacing,
                aligned_edge=self.alignment,
            )

        self.lines = text_lines
        self.add(text_lines)

    def _create_slide_text_line(self, text: str) -> Text:
        marked_text = f"{self._HEIGHT_REFERENCE}{text}"
        line = Text(
            marked_text,
            color=self.color,
            font=self.font,
            weight=self.weight,
            font_size=self.font_size * self._RENDER_SCALE,
        )
        line.scale(1 / self._RENDER_SCALE)
        line[: len(self._HEIGHT_REFERENCE)].set_opacity(0)
        return line

    def get_first_line_height(self) -> float:
        return self.lines[0].height

    def get_line(self, index: int) -> Text:
        return self.lines[index]
