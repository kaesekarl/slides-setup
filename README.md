# slides-setup

## Warning

This Project is still under Development! Breaking Changes can happen on any day i feel like or i just mess up.
The Documentation is de facto non-existant, i try to follow best practices when coding but you know how it is.
With caution and some apprechiation for bad Code go ahead :)

## Features

- Tailwind CSS Colorscheme for coherent looks

## What even is this here?

This is a Framework to create Presentations with Manim. Manim itself was Created by the Grant Sanderson,
better known as [3blue1brown](https://www.youtube.com/@3blue1brown). Afterwards the Community created the [Manim Community Edition](https://github.com/ManimCommunity/manim)
to make a better documented and more continued development.
This project was created because i found LaTeX-Beamer lacking in some areas for my personal taste of presentations
and i wanted to give other people a chance to look at my mess of a Codebase.

This Tool is intended to be used for Live-Presentations but it can also be used for normal Videos (like "Vanilla-Manim").
It is mostly based on Manim, i just added some Classes, Functions and CLI-Tools to help create a more visibly coherent presentation.

The Visual Style is **HEAVILY** influenced by [Karloso's LaTeX-Beamer Template](https://github.com/karlosos/zut-fibeamer) (Thx <3)

## Installation

Please follow the Instructions for [ManimCE](https://github.com/ManimCommunity/manim/) (Thx <3). Then you can just Fork this Repository and get started.

## Usage

You should have a basic familiarity with Manim itself. The Community has some great Resources:

The official [Manim Docs](https://docs.manim.community/en/stable/tutorials_guides.html)
Benjamin Hackl has a good video series on [YouTube](https://www.youtube.com/watch?v=rUsUrbWb2D4&list=PLsMrDyoG1sZm6-jIUQCgN3BVyEVOZz3LQ)

Afterwards you can use the Framework however you see fit. It is supplied with a lot of configuration in the config.py,
if you wanna tweak colors, or basic layout, this is the place to go

### Using it as an installable module

The repository is packaged as `slides-setup`, but the import name is
`slides_setup` (Python module names cannot contain hyphens). To use it from
another project, install it in that project's environment in editable mode:

```bash
pipenv install -e ../slides-setup
# or: pip install -e ../slides-setup
```

Then a scene file only needs:

```python
from slides_setup import *
```

Edits under `src/slides_setup/` are picked up the next time you run `manim`;
there is no build step. Re-run the editable install only when adding or
removing a subpackage or changing `pyproject.toml`.

To install it into this repository's own environment:

```bash
pipenv run pip install -e .
```

## Slide boundaries

Use `self.next_slide()` wherever a click should advance the presentation:

```python
from slides_setup import *


class MyScene(Slide):
    def construct(self):
        slide = BasicSlide("Title", count)
        self.add(slide)
        self.next_slide()

        self.play(Write(Text("Something")))
        self.next_slide()
```

`next_slide()`:

- holds the last frame for `c.Slide.NextSlide.hold` seconds (0.2s by default),
- records the slide boundary used to cut the rendered video,
- does **not** advance the shared `count` counter unless you ask it to.

Variants:

```python
self.next_slide(increase_counter=True)  # advance the shared counter
self.next_slide(counter=my_counter, increase_counter=True)
self.next_slide(hold=0.5)               # override the hold duration
```

The hold is important for slides without animations: it guarantees that at
least one video clip is rendered for the slide. Counter changes affect the next
`BasicSlide(..., count)` that is constructed. Change the global default in
`src/slides_setup/theme/config.py` under `Slide.NextSlide.hold`.

## License

I use the AGPLv3 License. For details look in the LICENSE file.
