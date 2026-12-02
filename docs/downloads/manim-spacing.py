"""Manim-Slides-Beispiel: Vergessenskurve und verteiltes Wiederholen (Spacing).

Stilisiertes Modell, KEINE Messwerte:
  Behalten R(dt) = (1 + dt/S) ** -D            (Potenzgesetz des Vergessens)
  Bei jeder Wiederholung: S <- S * (1 + K * (1 - R))
  -> Ein Abruf, der aus dem Halb-Vergessen startet, stärkt mehr
     als einer direkt nach dem Lernen ("desirable difficulty").
Parameter frei gewählt; die Richtung des Effekts entspricht den Befunden
(Cepeda et al., 2006; Murre & Dros, 2015).

Rendern:  manim -qh spacing.py Spacing
Export:   manim-slides convert Spacing spacing.html --one-file
"""
from manim import *
from manim_slides import Slide

# ---- Parameter (Varianten kosten eine Zeile) --------------------------------
D = 0.6          # Steilheit des Vergessens
S0 = 0.5         # Anfangsstabilität (Tage)
K = 3.0          # Stärkungsfaktor pro Abruf
T_END = 30       # Testzeitpunkt (Tage)
MASSED = [0.1, 0.2, 0.3]   # 3 Wiederholungen am selben Tag (alle ~2,4 h)
SPACED = [1, 4, 11]        # 3 Wiederholungen an Tag 1, 4, 11

GREY_C, MASS_C, SPACE_C = GRAY_B, ORANGE, BLUE
HALF = 2 ** (1 / D) - 1     # Halbwertszeit = S * HALF


def schedule(reviews):
    """Liefert Segmente (start, ende, S) und das Behalten am Testtag."""
    S, last, segs = S0, 0.0, []
    for r in reviews:
        R = (1 + (r - last) / S) ** -D
        segs.append((last, r, S))
        S = S * (1 + K * (1 - R))
        last = r
    segs.append((last, T_END, S))
    return segs, (1 + (T_END - last) / S) ** -D


def retention(segs, t):
    for a, b, S in segs:
        if a <= t <= b:
            return (1 + (t - a) / S) ** -D
    return None


SEG_M, R_M = schedule(MASSED)
SEG_S, R_S = schedule(SPACED)
SEG_1, R_1 = schedule([])
HL_S = [round(S * HALF) for _, _, S in SEG_S]   # Halbwertszeiten verteilt
HL_M = [S * HALF for _, _, S in SEG_M]


class Spacing(Slide):
    skip_reversing = True

    # Kurve bis Zeitpunkt t als Polylinie, inkl. senkrechter Sprünge
    def curve_upto(self, ax, segs, t, color):
        pts = []
        for a, b, S in segs:
            if a > t:
                break
            end = min(b, t)
            n = max(2, int((end - a) * 12))
            for i in range(n + 1):
                x = a + (end - a) * i / n
                pts.append(ax.c2p(x, 100 * (1 + (x - a) / S) ** -D))
        if len(pts) < 2:
            pts = [ax.c2p(0, 100), ax.c2p(0, 100)]
        return VMobject(color=color, stroke_width=4).set_points_as_corners(pts)

    def construct(self):
        ax = Axes(
            x_range=[0, 30, 5], y_range=[0, 100, 20],
            x_length=9.6, y_length=4.3, tips=False,
            axis_config={"include_numbers": True, "font_size": 22,
                         "label_constructor": Text,
                         "decimal_number_config": {"group_with_commas": False,
                                                   "num_decimal_places": 0}},
        ).shift(LEFT * 0.7 + UP * 0.2)
        xl = Text("Tage seit dem ersten Lernen", font_size=22).next_to(ax.x_axis, DOWN, buff=0.38)
        yl = Text("Behalten (%)", font_size=22).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.45)
        src = VGroup(
            Text("Stilisiertes Modell R = (1 + t/S)^−0,6, Parameter frei gewählt; keine Messwerte. Richtung des Effekts:",
                 font_size=12, color=GRAY_B),
            Text("Cepeda et al. (2006), https://doi.org/10.1037/0033-2909.132.3.354 · "
                 "Murre & Dros (2015), https://doi.org/10.1371/journal.pone.0120644",
                 font_size=12, color=GRAY_B),
        ).arrange(DOWN, buff=0.06).to_edge(DOWN, buff=0.12)

        def headline(s, color=WHITE):
            h = Text(s, font_size=28, color=color)
            if h.width > 13.2:
                h.scale_to_fit_width(13.2)
            return h.to_edge(UP, buff=0.35)

        # 1 — Aufbau: Frage als Titel
        title = headline("Was bleibt nach 30 Tagen von heute Gelerntem?")
        self.add(title, ax, xl, yl, src)
        self.wait(0.5)
        self.next_slide()

        # 2 — Einmal lernen: die klassische Vergessenskurve
        single = ax.plot(lambda t: 100 * retention(SEG_1, t), x_range=[0, 30, 0.05],
                         color=GREY_C, stroke_width=4)
        lab1 = Text(f"einmal gelernt: {100 * R_1:.0f} %", font_size=20, color=GREY_C) \
            .next_to(ax.c2p(30, 100 * R_1), UP, buff=0.15).shift(LEFT * 1.0)
        self.play(Create(single), run_time=2.5, rate_func=linear)
        self.play(FadeIn(lab1))
        self.play(Transform(title, headline("Ohne Wiederholung ist nach zwei Tagen mehr als die Hälfte weg")))
        self.next_slide()

        # 3 — Zwei Lernpläne mit gleichem Aufwand einführen
        tick_m = VGroup(*[Triangle(color=MASS_C, fill_opacity=1).scale(0.09)
                          .rotate(PI).move_to(ax.c2p(r, 0) + DOWN * 0.0 + UP * 0.12) for r in MASSED])
        tick_s = VGroup(*[Triangle(color=SPACE_C, fill_opacity=1).scale(0.11)
                          .move_to(ax.c2p(r, 0) + UP * 0.12) for r in SPACED])
        legend = VGroup(
            Text("massiert: 4 Einheiten, alle an Tag 0", font_size=20, color=MASS_C),
            Text("verteilt: 4 Einheiten, an Tag 0, 1, 4, 11", font_size=20, color=SPACE_C),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
        legend.move_to(ax.c2p(12.3, 38), aligned_edge=LEFT)
        self.play(FadeOut(single, lab1))
        self.play(FadeIn(legend[0]), FadeIn(tick_m))
        self.play(FadeIn(legend[1]), FadeIn(tick_s))
        self.play(Transform(title, headline("Zwei Lernpläne, gleicher Aufwand: vier Lerneinheiten")))
        self.next_slide()

        # 4 — Vorhersagepause: nichts bewegt sich
        self.play(Transform(title, headline("Vorhersage: Welcher Plan behält an Tag 30 mehr – und wie viel?",
                                            color=YELLOW)))
        self.next_slide()

        # 5 — Beobachten: beide Kurven laufen gleichzeitig durch die Zeit
        t = ValueTracker(0.0)
        cm = always_redraw(lambda: self.curve_upto(ax, SEG_M, t.get_value(), MASS_C))
        cs = always_redraw(lambda: self.curve_upto(ax, SEG_S, t.get_value(), SPACE_C))
        dm = always_redraw(lambda: Dot(ax.c2p(t.get_value(), 100 * retention(SEG_M, t.get_value())),
                                       color=MASS_C, radius=0.07))
        ds = always_redraw(lambda: Dot(ax.c2p(t.get_value(), 100 * retention(SEG_S, t.get_value())),
                                       color=SPACE_C, radius=0.07))
        self.play(Transform(title, headline("Beobachten Sie beide Kurven")))
        self.add(cm, cs, dm, ds)
        self.play(t.animate.set_value(T_END), run_time=8, rate_func=linear)
        for m in (cm, cs, dm, ds):
            m.clear_updaters()
        self.next_slide()

        # 6 — Erklären: Mechanismus — jeder späte Abruf verlängert die Halbwertszeit
        marks = VGroup()
        for (a, b, S), hl in list(zip(SEG_S, HL_S))[1:]:
            x = a + 0.55 * (b - a)
            y = 100 * (1 + (x - a) / S) ** -D
            marks.add(Text(f"{hl} T", font_size=18, color=SPACE_C).move_to(ax.c2p(x, y + 21)))
        rings = VGroup(*[Circle(radius=0.16, color=YELLOW, stroke_width=3)
                         .move_to(ax.c2p(r, 100 * (1 + (r - SEG_S[i][0]) / SEG_S[i][2]) ** -D))
                         for i, r in enumerate(SPACED)])
        self.play(Transform(title, headline(
            "Abruf aus dem Halb-Vergessen verlängert die Halbwertszeit: "
            f"{max(HL_S[0], 1)} → {HL_S[1]} → {HL_S[2]} → {HL_S[3]} Tage", color=YELLOW)))
        self.play(LaggedStart(*[Create(c) for c in rings], lag_ratio=0.4))
        self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.1) for m in marks], lag_ratio=0.3))
        self.next_slide()

        # 7 — Aussage als Aktionstitel, Werte an Tag 30
        vline = DashedLine(ax.c2p(30, 0), ax.c2p(30, 100), color=GRAY_B, stroke_width=2)
        lm = Text(f"{100 * R_M:.0f} %", font_size=24, color=MASS_C).next_to(ax.c2p(30, 100 * R_M), RIGHT, buff=0.2)
        ls = Text(f"{100 * R_S:.0f} %", font_size=24, color=SPACE_C).next_to(ax.c2p(30, 100 * R_S), RIGHT, buff=0.2)
        self.play(FadeOut(rings), Create(vline), FadeIn(lm, ls))
        self.play(Transform(title, headline(
            f"Gleicher Aufwand, verteilt: {100 * R_S:.0f} % statt {100 * R_M:.0f} % an Tag 30 (Modell)",
            color=YELLOW)))
        self.next_slide()
