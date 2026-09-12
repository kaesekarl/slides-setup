"""
OrderedList: a flexible, recursive numbered-list Mobject for Manim.

Built on ListBase (see list_base.py), sharing all recursion, indentation,
label centering, and SlideText integration with UnorderedList. This file
only adds the numbering system: per-depth styles (arabic/alpha/roman/etc.),
optional compound (dotted) numbering across ancestors, and per-item overrides.

Adjust the SlideText / ListBase import paths below to match your project layout.

Config additions needed in src/config/config.py:
    class OrderedList(Text):
        vertical_spacing, indent_size, label_buff, compound, separator, suffix,
        and `styles` (a plain, non-annotated class attribute, since it's a
        mutable list -- same trick as Text.alignment / your anchor_point fix).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Union

from manim import VMobject

import src.config.config as c
from src.objects.unorderedList import BulletItem, ListBase, RawItem
from src.objects.slideText import SlideText

StyleFunc = Callable[[int], str]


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
        (1000, "m"), (900, "cm"), (500, "d"), (400, "cd"),
        (100, "c"), (90, "xc"), (50, "l"), (40, "xl"),
        (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i"),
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

class OrderedList(ListBase):
    """
    A recursive numbered list.

    Parameters
    ----------
    bulletpoints:
        Same accepted shapes as UnorderedList (strings, SlideText mobjects,
        (content, marker) tuples, nested lists for indentation, BulletItem).
        `marker` here means one of:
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

    Indexing works exactly like UnorderedList::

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
        # Must be set before super().__init__(), since it builds the tree immediately.
        self._styles: list[str] = styles if styles is not None else list(c.OrderedList.styles)
        self._compound: bool = compound if compound is not None else c.OrderedList.compound
        self._separator: str = separator if separator is not None else c.OrderedList.separator
        self._suffix: str = suffix if suffix is not None else c.OrderedList.suffix

        super().__init__(bulletpoints, **kwargs)

    @property
    def _config(self):
        return c.OrderedList

    @property
    def _label_buff(self) -> float:
        return c.OrderedList.label_buff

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

