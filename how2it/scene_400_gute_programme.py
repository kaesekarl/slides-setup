import os
import sys

parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

from setup import *


class Chapter_400_Gute_Programme(Slide):
    def construct(self):
        slide = ChapterTitleSlide(["ggg", "PPP"])
        # slide = ChapterTitleSlide(["aaa", "aaa"])

        self.add(slide)


class Chapter_410_Gute_Programme(Slide):
    def construct(self):
        slide = BasicSlide("Auswahlkriterien", count)

        self.add(slide)
        self.wait()
        self.pause()

        kriterien_positiv = (
            UnorderedList(
                ["Open Source", "Kostenlos", "Offene Dateiformate", "Cloudlos"]
            )
            .set_color(cs.accent_good)
            .to_corner(UL, 1.5)
        )

        kriterien_negativ = (
            UnorderedList(
                [
                    ("Abo-Modelle", "dash"),
                    "Proprietäre Dateiformate",
                    "Datenkraken",
                    "Politische Gründe",
                ]
            )
            .set_color(cs.accent_bad)
            .to_corner(UR, 1.5)
        )

        t_kriterien = VGroup(kriterien_positiv, kriterien_negativ)

        self.add(t_kriterien)
        self.wait()
        self.pause()

        self.wait()


class Chapter_420_Gute_Programme(Slide):
    def construct(self):
        slide = BasicSlide("Wechselkriterien", count)

        self.add(slide)
        self.wait()
        self.pause()

        self.remove(slide)
        self.wait()
        self.pause()

        self.wait()
