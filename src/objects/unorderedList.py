from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Iterable, Union

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    PI,
    UL,
    UP,
    Dot,
    Line,
    Square,
    Text,
    Triangle,
    VGroup,
    VMobject,
)

import src.config.config as c
from src.objects.slideText import SlideText  # adjust to your actual module path

MarkerLike = Union[str, VMobject, Callable[..., VMobject]]
BulletContent = Union[str, VMobject]  # str or SlideText or any prebuilt VMobject


# --------------------------------------------------------------------------- #
# Marker factories
# --------------------------------------------------------------------------- #
# color has no default here on purpose: resolve_marker() always supplies
# c.Bulletpoints.color (or whatever this list's config resolves to) explicitly,
# so there's no hardcoded fallback color hiding anywhere in this module.

def _marker_dot(size: float, color) -> VMobject:
    return Dot(radius=size / 2, color=color, fill_opacity=1)


def _marker_dash(size: float, color) -> VMobject:
    line = Line(LEFT, RIGHT, color=color)
    line.set_length(size)
    line.set_stroke(width=size * 54)
    return line


def _marker_arrow(size: float, color) -> VMobject:
    tri = Triangle(color=color, fill_color=color, fill_opacity=1)
    tri.set_height(size)
    tri.rotate(-PI / 2)
    return tri


def _marker_plus(size: float, color) -> VMobject:
    horizontal = Line(LEFT, RIGHT, color=color).set_length(size)
    vertical = Line(UP, DOWN, color=color).set_length(size)
    horizontal.set_stroke(width=size * 10)
    vertical.set_stroke(width=size * 10)
    return VGroup(horizontal, vertical)


def _marker_square(size: float, color) -> VMobject:
    return Square(side_length=size, color=color, fill_color=color, fill_opacity=1)


DEFAULT_MARKERS: dict[str, Callable[..., VMobject]] = {
    "dot": _marker_dot,
    "dash": _marker_dash,
    "arrow": _marker_arrow,
    "plus": _marker_plus,
    "square": _marker_square,
}


def register_marker(name: str, factory: Callable[..., VMobject]) -> None:
    """Register (or overwrite) a named marker factory, usable via a string."""
    DEFAULT_MARKERS[name] = factory


def resolve_marker(marker: MarkerLike | None, size: float, color) -> VMobject:
    """Turn a marker spec (name / VMobject / factory / None) into a fresh VMobject."""
    if marker is None:
        marker = "dot"

    if isinstance(marker, str):
        try:
            factory = DEFAULT_MARKERS[marker]
        except KeyError as exc:
            raise ValueError(
                f"Unknown marker type {marker!r}. "
                f"Known types: {sorted(DEFAULT_MARKERS)}. "
                f"Register new ones with register_marker()."
            ) from exc
        return factory(size=size, color=color)

    if isinstance(marker, VMobject):
        return marker.copy()

    if callable(marker):
        result = marker(size=size, color=color)
        if not isinstance(result, VMobject):
            raise TypeError("Marker factory must return a VMobject.")
        return result

    raise TypeError(f"Unsupported marker specification: {marker!r}")


# --------------------------------------------------------------------------- #
# Input normalization: raw nested lists/tuples/strings -> BulletItem tree
# --------------------------------------------------------------------------- #

@dataclass
class BulletItem:
    """One bullet point: its content, an optional marker override, and children."""

    content: BulletContent
    marker: MarkerLike | None = None
    children: list["BulletItem"] = field(default_factory=list)


RawItem = Union[BulletContent, BulletItem, tuple, list]


def _normalize_item(item: RawItem) -> BulletItem:
    if isinstance(item, BulletItem):
        return item

    if isinstance(item, tuple):
        if len(item) == 2:
            content, marker = item
            return BulletItem(content=content, marker=marker)
        if len(item) == 3:
            content, marker, children = item
            return BulletItem(
                content=content,
                marker=marker,
                children=_normalize_list(children),
            )
        raise ValueError(
            "Tuple items must be (content, marker) or (content, marker, children), "
            f"got a tuple of length {len(item)}."
        )

    if isinstance(item, (str, VMobject)):
        return BulletItem(content=item)

    raise TypeError(f"Unsupported bullet item: {item!r}")


def _normalize_list(items: Iterable[RawItem]) -> list[BulletItem]:
    """
    Walk a flat list where a nested `list` right after an item means
    "these are that item's children" (recursively).
    """
    result: list[BulletItem] = []
    for item in items:
        if isinstance(item, list):
            if not result:
                raise ValueError(
                    "A nested list must directly follow the bullet item it indents under."
                )
            result[-1].children.extend(_normalize_list(item))
        else:
            result.append(_normalize_item(item))
    return result


# --------------------------------------------------------------------------- #
# The Mobject
# --------------------------------------------------------------------------- #

class UnorderedList(VMobject):
    """
    A recursive, arbitrarily-markered bullet list.

    Parameters
    ----------
    bulletpoints:
        See module docstring for accepted shapes (strings, SlideText mobjects,
        (content, marker) tuples, nested lists for indentation, BulletItem).
    default_marker:
        Overrides c.Bulletpoints.default_marker for this list instance only.
        Any individual item can still override this via its own marker spec.


    Usage
    -----
    Plain strings (auto-wrapped in SlideText, uses default marker):
        UnorderedList(["first point", "second point"])

    Mixed markers per item, via (content, marker) tuples:
        UnorderedList([
            ("first point", "arrow"),
            "second point",                 # uses list/global default marker
            ("third point", "plus"),
        ])

    Nested / indented items: a list right after an item becomes its children:
        UnorderedList([
            "top level",
            [
                "child one",
                ("child two", "dash"),
                [
                    "grandchild",
                ],
            ],
            "another top level",
        ])

    Pass your own pre-built SlideText for extra formatting (e.g. multi-line,
    custom weight) instead of a plain string:
        UnorderedList([
            (SlideText(["line one", "line two"], weight=BOLD), "arrow"),
        ])

    Custom marker as a raw VMobject or a factory callable(size, color) -> VMobject:
        UnorderedList(["point"], default_marker=Star(...))
        UnorderedList(["point"], default_marker=my_marker_factory)

    Register a brand-new named marker globally:
        register_marker("star", lambda size, color: Star(outer_radius=size/2, color=color))
        UnorderedList([("special point", "star")])

    Explicit BulletItem construction (equivalent, if you prefer no tuple/list magic):
        UnorderedList([
            BulletItem("top", marker="arrow", children=[BulletItem("child")]),
        ])

    Indexing:
        ul = UnorderedList([...])
        ul[0]           # VGroup containing the 0th TOP-LEVEL bullet's marker + text
                         # AND all of its nested children, as one whole subtree.
        len(ul)          # number of top-level bulletpoints
    """

    def __init__(
        self,
        bulletpoints: list[RawItem],
        default_marker: MarkerLike | None = None,
        **kwargs,
    ):
        super().__init__(**kwargs)

        self.default_marker: MarkerLike = (
            default_marker if default_marker is not None else c.UnorderedList.default_marker
        )
        self.items: list[BulletItem] = _normalize_list(bulletpoints)

        self._point_groups: VGroup = self._build()
        self.add(self._point_groups)

    # -- public API -------------------------------------------------------- #

    def __getitem__(self, index: int) -> VGroup:
        """Return the whole top-level bulletpoint (marker + text + all nested children)."""
        if 0 <= index < len(self._point_groups):
            return self._point_groups[index]
        raise IndexError("Index out of range")

    def __len__(self) -> int:
        return len(self._point_groups)

    @property
    def num_of_bulletpoints(self) -> int:
        return len(self.items)

    # -- building ------------------------------------------------------------ #

    def _build(self) -> VGroup:
        top_level_groups = [self._build_node(item, depth=0) for item in self.items]

        block = VGroup(*top_level_groups)
        block.arrange(DOWN, buff=c.UnorderedList.vertical_spacing, aligned_edge=LEFT)
        block.move_to(c.UnorderedList.anchor_point, UL)

        return block

    def _build_node(self, item: BulletItem, depth: int) -> VGroup:
        """Build one bullet's (marker + text) line, plus its indented children below it."""
        text_mobject = self._make_text_mobject(item.content)

        marker_size = (c.UnorderedList.font_size / 300) * (c.UnorderedList.marker_scale ** depth)
        marker = resolve_marker(
            item.marker if item.marker is not None else self.default_marker,
            size=marker_size,
            color=c.UnorderedList.color,
        )
        self._place_marker(marker, text_mobject)

        own_line = VGroup(marker, text_mobject)

        if not item.children:
            return VGroup(own_line)

        children_groups = [self._build_node(child, depth + 1) for child in item.children]
        children_block = VGroup(*children_groups)
        children_block.arrange(DOWN, buff=c.UnorderedList.vertical_spacing, aligned_edge=LEFT)
        children_block.next_to(
            own_line, DOWN, buff=c.UnorderedList.vertical_spacing, aligned_edge=LEFT
        )
        children_block.shift([c.UnorderedList.indent_size, 0, 0])

        return VGroup(own_line, children_block)

    # -- text / marker helpers ------------------------------------------------ #

    def _make_text_mobject(self, content: BulletContent) -> VMobject:
        if isinstance(content, str):
            return SlideText(
                content,
                font=c.UnorderedList.font,
                font_size=c.UnorderedList.font_size,
                color=c.UnorderedList.color,
            )
        # Already a prebuilt mobject (SlideText or otherwise) -> use as-is.
        return content

    def _place_marker(self, marker: VMobject, text_mobject: VMobject) -> None:
        """Center the marker vertically on the FIRST LINE of text_mobject, to its left."""
        first_line_height = self._first_line_height(text_mobject)
        top_y = text_mobject.get_top()[1]

        marker.next_to(text_mobject, LEFT, buff=c.UnorderedList.marker_buff)
        marker.move_to([marker.get_center()[0], top_y - first_line_height / 2, 0])

    def _first_line_height(self, text_mobject: VMobject) -> float:
        """
        Height of just the first line of text_mobject, so the marker can be
        centered on it even when the bullet text spans multiple lines.
        Prefers SlideText.get_first_line_height() (stable across lines thanks
        to its invisible ascender/descender reference glyph). Falls back to a
        scratch Text render for plain manim Text, and to full-height for
        anything else.
        """
        first_line_getter = getattr(text_mobject, "get_first_line_height", None)
        if callable(first_line_getter):
            return first_line_getter()

        if isinstance(text_mobject, Text):
            first_line_str = text_mobject.text.split("\n")[0] or " "
            scratch = Text(
                first_line_str,
                font=text_mobject.font,
                font_size=text_mobject.font_size,
            )
            return scratch.height

        return text_mobject.height

