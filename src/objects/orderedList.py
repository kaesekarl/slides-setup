from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Iterable, Union

from manim import DOWN, LEFT, UL, Text, VGroup, VMobject

import src.config.config as c
from src.objects.slideText import SlideText

StyleFunc = Callable[[int], str]
BulletContent = Union[str, VMobject]  # str or SlideText or any prebuilt VMobject


# --------------------------------------------------------------------------- #
# Item normalization (plain strings / tuples / nested lists -> tree)
# --------------------------------------------------------------------------- #


@dataclass
class BulletItem:
    """One list item: its content, an optional marker/label override, and children."""

    content: BulletContent
    marker: object = None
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

    raise TypeError(f"Unsupported list item: {item!r}")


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
                    "A nested list must directly follow the item it indents under."
                )
            result[-1].children.extend(_normalize_list(item))
        else:
            result.append(_normalize_item(item))
    return result


# --------------------------------------------------------------------------- #
# Numbering style converters
# --------------------------------------------------------------------------- #


def _to_arabic(n: int) -> str:
    return str(n)


def _to_alpha(n: int, upper: bool = False) -> str:
    """1 -> a, 2 -> b, ..., 26 -> z, 27 -> aa, 28 -> ab, ... (spreadsheet-style)."""
    letters = []
    while n > 0:
        n, remainder = divmod(n - 1, 26)
        letters.append(chr(ord("a") + remainder))
    result = "".join(reversed(letters))
    return result.upper() if upper else result


def _to_roman(n: int, upper: bool = False) -> str:
    values = [
        (1000, "m"),
        (900, "cm"),
        (500, "d"),
        (400, "cd"),
        (100, "c"),
        (90, "xc"),
        (50, "l"),
        (40, "xl"),
        (10, "x"),
        (9, "ix"),
        (5, "v"),
        (4, "iv"),
        (1, "i"),
    ]
    parts = []
    for value, symbol in values:
        while n >= value:
            parts.append(symbol)
            n -= value
    result = "".join(parts)
    return result.upper() if upper else result


ORDERED_STYLES: dict[str, StyleFunc] = {
    "arabic": _to_arabic,
    "alpha": lambda n: _to_alpha(n, upper=False),
    "alpha_upper": lambda n: _to_alpha(n, upper=True),
    "roman": lambda n: _to_roman(n, upper=False),
    "roman_upper": lambda n: _to_roman(n, upper=True),
}


def register_style(name: str, func: StyleFunc) -> None:
    """Register (or overwrite) a named numbering style, usable via a string."""
    ORDERED_STYLES[name] = func


def _convert(style: str, n: int) -> str:
    try:
        func = ORDERED_STYLES[style]
    except KeyError as exc:
        raise ValueError(
            f"Unknown numbering style {style!r}. "
            f"Known styles: {sorted(ORDERED_STYLES)}. "
            f"Register new ones with register_style()."
        ) from exc
    return func(n)


@dataclass
class Literal:
    """Wrap a string to use as a fully explicit item label, bypassing numbering."""

    text: str


OrderedMarkerLike = Union[str, Literal, Callable[[int, int, list], str], None]


# --------------------------------------------------------------------------- #
# The Mobject
# --------------------------------------------------------------------------- #


class OrderedList(VMobject):
    """
    A recursive numbered list.

    Parameters
    ----------
    bulletpoints:
        Accepts plain strings, prebuilt SlideText (or any VMobject), tuples,
        nested lists, or explicit BulletItem.
        `marker` (2nd element of a tuple) means one of:
          - a numbering-style name (str), overriding just this item's own
            counter, e.g. ("first", "roman")
          - a `Literal("5)")`, hardcoding the label text entirely
          - a callable(index, depth, ancestors) -> str for full custom logic
          - None, to use this list's default style for that depth
    styles:
        Numbering style per depth, e.g. ["arabic", "alpha", "roman"].
        Cycles back to styles[0] if nesting goes deeper than the list length.
        Overrides c.OrderedList.styles for this instance only.
    compound:
        If True, joins every ancestor's own number with this depth's number
        (e.g. "1.1.", "1.a."), instead of each depth showing only its own
        counter (e.g. "1.", "a.", "i."). Overrides c.OrderedList.compound.
    separator:
        Joins the parts of a compound label. Overrides c.OrderedList.separator.
    suffix:
        Appended after the (possibly compound) number, e.g. "1." or "1)".
        Overrides c.OrderedList.suffix.

    Examples
    --------
    Classic outline style (default): 1. / a. / i.::

        OrderedList(["first", ["child one", "child two"], "second"])

    All arabic, dotted/compound numbering: 1. / 1.1. / 1.1.1.::

        OrderedList(
            ["first", ["child one"]],
            styles=["arabic"],
            compound=True,
        )

    Mixed compound: 1. / 1.a.::

        OrderedList(
            ["first", ["child one"]],
            styles=["arabic", "alpha"],
            compound=True,
        )

    Per-item style override (this item uses roman, siblings keep the default)::

        OrderedList([("first", "roman"), "second"])

    Fully explicit label, bypassing numbering entirely::

        OrderedList([("special item", Literal("5)")), "normal item"])

    Fully custom numbering logic::

        OrderedList([("first", lambda index, depth, ancestors: f"Step {index}")])

    Register a brand-new named numbering style globally::

        register_style("bullet_paren", lambda n: f"({n})")
        OrderedList([("first", "bullet_paren")])

    Indexing::

        ol = OrderedList([...])
        ol[0]           # VGroup: 0th TOP-LEVEL item's label + text
                        # AND its entire nested subtree, as one whole group.
        len(ol)          # number of top-level items
    """

    def __init__(
        self,
        bulletpoints: list[RawItem],
        styles: list[str] | None = None,
        compound: bool | None = None,
        separator: str | None = None,
        suffix: str | None = None,
        **kwargs,
    ):
        super().__init__(**kwargs)

        self._styles: list[str] = (
            styles if styles is not None else list(c.OrderedList.styles)
        )
        self._compound: bool = (
            compound if compound is not None else c.OrderedList.compound
        )
        self._separator: str = (
            separator if separator is not None else c.OrderedList.separator
        )
        self._suffix: str = suffix if suffix is not None else c.OrderedList.suffix

        self.items: list[BulletItem] = _normalize_list(bulletpoints)

        self._point_groups: VGroup = self._build()
        self.add(self._point_groups)

    # -- building ------------------------------------------------------------ #

    def _build(self) -> VGroup:
        top_level_groups = [
            self._build_node(item, depth=0, index=i + 1, ancestors=[])
            for i, item in enumerate(self.items)
        ]

        block = VGroup(*top_level_groups)
        block.arrange(DOWN, buff=c.OrderedList.vertical_spacing, aligned_edge=LEFT)
        block.move_to(c.OrderedList.anchor_point, UL)

        return block

    def _build_node(
        self, item: BulletItem, depth: int, index: int, ancestors: list[int]
    ) -> VGroup:
        text_mobject = self._make_text_mobject(item.content)
        label = self._make_label(item, depth, index, ancestors)
        self._place_label(label, text_mobject)

        own_line = VGroup(label, text_mobject)

        if not item.children:
            return VGroup(own_line)

        child_ancestors = ancestors + [index]
        children_groups = [
            self._build_node(
                child, depth=depth + 1, index=i + 1, ancestors=child_ancestors
            )
            for i, child in enumerate(item.children)
        ]
        children_block = VGroup(*children_groups)
        children_block.arrange(
            DOWN, buff=c.OrderedList.vertical_spacing, aligned_edge=LEFT
        )
        children_block.next_to(
            own_line, DOWN, buff=c.OrderedList.vertical_spacing, aligned_edge=LEFT
        )
        children_block.shift([c.OrderedList.indent_size, 0, 0])

        return VGroup(own_line, children_block)

    # -- text / label helpers -------------------------------------------------- #

    def _make_text_mobject(self, content: BulletContent) -> VMobject:
        if isinstance(content, str):
            return SlideText(
                content,
                font=c.OrderedList.font,
                font_size=c.OrderedList.font_size,
                color=c.OrderedList.color,
            )
        # Already a prebuilt mobject (SlideText or otherwise) -> use as-is.
        return content

    def _style_for_depth(self, depth: int) -> str:
        return self._styles[depth % len(self._styles)]

    def _make_label(
        self, item: BulletItem, depth: int, index: int, ancestors: list[int]
    ) -> VMobject:
        label_text = self._resolve_label_text(item, depth, index, ancestors)
        return SlideText(
            label_text,
            font=c.OrderedList.font,
            font_size=c.OrderedList.font_size,
            color=c.OrderedList.color,
        )

    def _resolve_label_text(
        self, item: BulletItem, depth: int, index: int, ancestors: list[int]
    ) -> str:
        marker = item.marker

        if isinstance(marker, Literal):
            return marker.text

        if callable(marker) and not isinstance(marker, str):
            return marker(index, depth, ancestors)

        own_style = marker if isinstance(marker, str) else self._style_for_depth(depth)
        own_number = _convert(own_style, index)

        if not self._compound:
            return f"{own_number}{self._suffix}"

        ancestor_numbers = [
            _convert(self._style_for_depth(d), n) for d, n in enumerate(ancestors)
        ]
        parts = ancestor_numbers + [own_number]
        return f"{self._separator.join(parts)}{self._suffix}"

    def _place_label(self, label: VMobject, text_mobject: VMobject) -> None:
        """Center label vertically on the FIRST LINE of text_mobject, to its left."""
        first_line_height = self._first_line_height(text_mobject)
        top_y = text_mobject.get_top()[1]

        label.next_to(text_mobject, LEFT, buff=c.OrderedList.label_buff)
        label.move_to([label.get_center()[0], top_y - first_line_height / 2, 0])

    def _first_line_height(self, text_mobject: VMobject) -> float:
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

    # -- public API -------------------------------------------------------- #

    def __getitem__(self, index: int) -> VGroup:
        """Return the whole top-level item (label + text + all nested children)."""
        if 0 <= index < len(self._point_groups):
            return self._point_groups[index]
        raise IndexError("Index out of range")

    def __len__(self) -> int:
        return len(self._point_groups)

    @property
    def num_of_bulletpoints(self) -> int:
        return len(self.items)
