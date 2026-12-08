from manim_presentation import Slide as ManimPresentationSlide

from ..objects.slideCounter import Counter
from ..state import count
from ..theme import config as c


class Slide(ManimPresentationSlide):
    """
    A manim_presentation Slide with a convenience boundary method.

    `next_slide()` holds the last frame briefly, records a slide boundary,
    and optionally advances the shared slide counter.
    """

    def next_slide(
        self,
        counter: Counter | None = None,
        *,
        hold: float | None = None,
        increase_counter: bool = False,
    ) -> None:
        """
        End the current slide and start a new one.

        Parameters
        ----------
        counter : Counter, optional
            Counter to increase when ``increase_counter`` is True. Defaults to
            the shared ``slides_setup.count``.
        hold : float, optional
            Seconds to hold the last frame before the boundary. Defaults to
            ``c.Slide.NextSlide.hold``.
        increase_counter : bool
            Set to True to advance the counter after the boundary.
        """
        if hold is None:
            hold = c.Slide.NextSlide.hold

        if hold > 0:
            self.wait(hold)

        # Records start/end animation and increments manim_presentation's
        # internal slide number.
        self.pause()

        if increase_counter:
            (counter if counter is not None else count).inc_slide()
