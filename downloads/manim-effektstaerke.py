"""Manim-Slides-Beispiel: Was bedeutet eine Effektstärke von g = 0,51?

Testing-Effekt: Abrufübungen vs. Wiederlesen, g = 0,51 (Adesope et al., 2017).
Annahme: beide Gruppen normalverteilt mit gleicher Streuung.
Kennzahlen nach Cohen (1988):
  U3          = Phi(d)        Anteil der Vergleichsgruppe unter dem Mittel der Experimentalgruppe
  Überlappung = 2 * Phi(-d/2) gemeinsame Fläche beider Verteilungen

Rendern:  manim -qh effektstaerke.py Effektstaerke
Export:   manim-slides convert Effektstaerke effektstaerke.html --one-file
"""
import math
from statistics import NormalDist

from manim import *
from manim_slides import Slide

G = 0.51                      # Effektstärke Abruf vs. Wiederlesen
X_MIN, X_MAX = -3.5, 4.0
READ_C, TEST_C, OVL_C = GRAY_B, BLUE, YELLOW
Z = NormalDist()


def pdf(x, mu=0.0):
    return math.exp(-0.5 * (x - mu) ** 2) / math.sqrt(2 * math.pi)


def u3(d):
    return Z.cdf(d)


def overlap(d):
    return 2 * Z.cdf(-abs(d) / 2)


def pct(v):
    return f"{100 * v:.0f} %"


class Effektstaerke(Slide):
    skip_reversing = True

    def construct(self):
        ax = Axes(
            x_range=[X_MIN, X_MAX, 1], y_range=[0, 0.45, 0.1],
            x_length=11, y_length=4.4, tips=False,
            x_axis_config={"include_numbers": True, "font_size": 22,
                           "label_constructor": Text,
                           "numbers_to_exclude": [],
                           "decimal_number_config": {"num_decimal_places": 0}},
            y_axis_config={"include_numbers": False, "include_ticks": False},
        ).shift(UP * 0.15)
        xl = Text("Prüfungsleistung (Abstand vom Mittel der Lesegruppe, in Standardabweichungen)",
                  font_size=20).next_to(ax.x_axis, DOWN, buff=0.4)
        ax.y_axis.set_opacity(0)   # y-Achse ausblenden: sie läge sonst mitten in der Kurve
        zero = Text("0", font_size=22).next_to(ax.c2p(0, 0), DOWN, buff=0.24)
        src = VGroup(
            Text("Annahme: beide Gruppen normalverteilt, gleiche Streuung. Kennzahlen U3 und Überlappung nach Cohen (1988).",
                 font_size=12, color=GRAY_B),
            Text("g = 0,51 (Abrufübungen vs. Wiederlesen): Adesope, Trevisan & Sundararajan (2017), "
                 "https://doi.org/10.3102/0034654316689306",
                 font_size=12, color=GRAY_B),
        ).arrange(DOWN, buff=0.06).to_edge(DOWN, buff=0.12)

        def headline(s, color=WHITE):
            h = Text(s, font_size=28, color=color, line_spacing=0.8)
            if h.width > 13.2:
                h.scale_to_fit_width(13.2)
            return h.to_edge(UP, buff=0.35)

        def retitle(*anims, text, color=WHITE):
            nonlocal title
            new = headline(text, color)
            self.play(FadeOut(title), FadeIn(new), *anims)
            self.wait(0.2)
            title = new

        # 1 — Aufbau
        title = headline("Was heißt „g = 0,51“ für eine einzelne Studentin?")
        self.add(title, ax, zero, xl, src)
        self.wait(0.5)
        self.next_slide()

        # 2 — Lesegruppe
        read = ax.plot(lambda x: pdf(x), x_range=[X_MIN, X_MAX, 0.02], color=READ_C, stroke_width=4)
        read_mean = DashedLine(ax.c2p(0, 0), ax.c2p(0, 0.43), color=READ_C, stroke_width=2)
        read_lab = Text("Wiederlesen", font_size=22, color=READ_C).move_to(ax.c2p(-2.4, 0.22))
        self.play(Create(read), run_time=1.5)
        self.play(Create(read_mean), FadeIn(read_lab))
        retitle(text="Wer nur wiederliest: Leistungen streuen um einen Mittelwert")
        self.next_slide()

        # 3 — Abrufgruppe, zunächst deckungsgleich
        d = ValueTracker(0.0)
        test = always_redraw(lambda: ax.plot(lambda x: pdf(x, d.get_value()),
                                             x_range=[X_MIN, X_MAX, 0.02], color=TEST_C, stroke_width=4))
        test_mean = always_redraw(lambda: DashedLine(ax.c2p(d.get_value(), 0), ax.c2p(d.get_value(), 0.43),
                                                     color=TEST_C, stroke_width=2))
        test_lab = Text("Abrufübungen", font_size=22, color=TEST_C).move_to(ax.c2p(2.9, 0.22))
        self.play(FadeIn(test), FadeIn(test_mean), FadeIn(test_lab))
        retitle(text="Abrufübungen verschieben die Verteilung um 0,51 Standardabweichungen\n(noch liegen beide Kurven aufeinander)")
        self.next_slide()

        # 4 — Vorhersagepause
        retitle(text="Vorhersage: Wie viel Prozent der Lesegruppe\nliegen dann unter dem Mittel der Abrufgruppe?",
            color=YELLOW)
        self.next_slide()

        # 5 — Beobachten: Verschiebung, Anteil U3 wächst mit
        below = always_redraw(lambda: ax.get_area(read, x_range=[X_MIN, d.get_value()],
                                                  color=READ_C, opacity=0.35))
        u3_txt = always_redraw(lambda: Text(f"unter dem Abruf-Mittel: {pct(u3(d.get_value()))}",
                                            font_size=22, color=WHITE)
                               .move_to(ax.c2p(2.75, 0.41)))
        retitle(FadeIn(below), FadeIn(u3_txt), text="Beobachten Sie die Fläche")
        self.play(d.animate.set_value(G), run_time=4, rate_func=smooth)
        self.next_slide()

        # 6 — Erklären: Überlappung
        ovl = always_redraw(lambda: ax.get_area(
            ax.plot(lambda x: min(pdf(x), pdf(x, d.get_value())), x_range=[X_MIN, X_MAX, 0.02]),
            x_range=[X_MIN, X_MAX], color=OVL_C, opacity=0.3))
        ovl_txt = always_redraw(lambda: Text(f"Überlappung: {pct(overlap(d.get_value()))}",
                                             font_size=22, color=OVL_C)
                                .next_to(u3_txt, DOWN, buff=0.15, aligned_edge=LEFT))
        self.play(FadeOut(below), FadeIn(ovl), FadeIn(ovl_txt))
        retitle(text="Zugleich überlappen sich beide Gruppen zu 80 %:\nDer Effekt gilt für Gruppen, nicht für jede Person",
            color=YELLOW)
        self.next_slide()

        # 7 — Vergleich: klein, mittel, groß
        retitle(text="Zum Vergleich: kleiner Effekt 0,2 · großer Effekt 0,8 (Cohen, 1988)")
        for target in (0.2, 0.8, G):
            self.play(d.animate.set_value(target), run_time=2.5, rate_func=smooth)
            self.wait(0.6)
        self.next_slide()

        # 8 — Aussage
        self.play(FadeOut(ovl), FadeIn(below))
        retitle(text=f"g = 0,51: Die mittlere Person mit Abrufübungen liegt vor {pct(u3(G))} der Lesegruppe",
            color=YELLOW)
        self.next_slide()
