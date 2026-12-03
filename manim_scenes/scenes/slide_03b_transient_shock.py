"""
SLIDE-03B: TransientShockScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 1 (Physical Intuition & Modeling)

Clean Qualitative Presentation-Grade Slide (Zero Numeric Clutter / Zero Overlap):
  - Step 0 (0.0s -> 2.0s): Minimal centered header + Governing transient excitation condition.
  - Step 1 (2.0s -> 7.0s): Roomy full-width graph + qualitative F(t) pulse, non-overlapping
    Static baseline on left, and Dynamic Overshoot peak callout cleanly above the crest.
  - Step 2 (7.0s -> 12.0s): Three clean qualitative bottom metrics matching Slide 03A.
"""

from manim import *
import numpy as np


class TransientShockScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & Color Palette Invariants (Pure Black & UT Blue)
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        TEHRAN_BLUE = ManimColor("#0097F1")   # University of Tehran Primary Accent
        FORCE_GOLD  = ManimColor("#F7CA3B")   # Static Baseline & Accents
        DANGER_RED  = ManimColor("#FF644E")   # Shock Pulse, Dynamic Overshoot & Failure Alert
        SPRING_CYAN = ManimColor("#58C4DD")   # Restoring Spring / Response Waveform
        TEXT_WHITE  = ManimColor("#FFFFFF")
        TEXT_OFFWH  = ManimColor("#ECEFF4")
        TEXT_MUTED  = ManimColor("#94A3B8")
        TEXT_DIM    = ManimColor("#64748B")

        # ------------------------------------------------------------------
        # 2. Header & Title (Minimal Floating Title - Matches Slide 03A)
        # ------------------------------------------------------------------
        main_title = Tex(
            r"\textbf{Dynamic Shock Pulse}",
            font_size=48,
            color=TEXT_WHITE,
        ).move_to([0, 3.25, 0])

        # ------------------------------------------------------------------
        # 3. Governing Excitation Condition (Qualitative & Clean)
        # ------------------------------------------------------------------
        formula_math = MathTex(
            r"F(t) \ne 0 \text{ only for } 0 \le t \le t_0 \quad (t_0 \lesssim \tau_n)",
            font_size=36,
            color=DANGER_RED,
        ).move_to([0, 2.30, 0])

        # ------------------------------------------------------------------
        # 4. Expansive 16:9 Waveform Graph (Zero Label Overlap / Zero Numbers)
        # ------------------------------------------------------------------
        axes = Axes(
            x_range=[0, 3.5, 1],
            y_range=[-2.2, 2.4, 1],
            x_length=10.2,
            y_length=2.8,
            axis_config={
                "color": TEXT_DIM,
                "stroke_width": 2.5,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.15,
                "tip_height": 0.15,
            },
        ).move_to([0.2, 0.05, 0])

        lbl_time = Tex(
            r"Time $t$",
            font_size=24,
            color=TEXT_MUTED,
        ).next_to(axes.c2p(3.5, 0), RIGHT, buff=0.14)

        # Rectangular Pulse Graphic (0 <= t <= 1.0, height = 1.0)
        pulse_pts = [
            axes.c2p(0.0, 0.0),
            axes.c2p(0.0, 1.0),
            axes.c2p(1.0, 1.0),
            axes.c2p(1.0, 0.0),
        ]
        pulse_box = Polygon(
            *pulse_pts,
            color=DANGER_RED,
            stroke_width=2.6,
            fill_color=DANGER_RED,
            fill_opacity=0.22,
        )

        # Exact pulse end marker t_0 aligned with the right vertical edge of the rectangle
        t0_tick = Line(
            axes.c2p(1.0, -0.09),
            axes.c2p(1.0, 0.09),
            color=DANGER_RED,
            stroke_width=2.4,
        )
        pulse_annot = VGroup(
            t0_tick,
            MathTex(r"t_0", font_size=28, color=DANGER_RED).next_to(axes.c2p(1.0, 0), DOWN, buff=0.18),
        )

        # Static Reference Line (placed off-curve on the left margin to eliminate collision)
        line_static = DashedLine(
            start=axes.c2p(0, 1.0),
            end=axes.c2p(3.5, 1.0),
            color=FORCE_GOLD,
            stroke_width=2.0,
            dash_length=0.10,
        )
        lbl_static = MathTex(
            r"\delta_{\text{static}}",
            font_size=28,
            color=FORCE_GOLD,
        ).next_to(axes.c2p(0, 1.0), LEFT, buff=0.16)

        # Dynamic Overshoot Peak Reference Line (cleanly above peak without clutter)
        line_overshoot = DashedLine(
            start=axes.c2p(0, 2.0),
            end=axes.c2p(3.5, 2.0),
            color=DANGER_RED,
            stroke_width=2.2,
            dash_length=0.10,
        )

        # Dynamic SDOF Shock Response Waveform
        t_shock = np.linspace(0, 3.5, 300)
        shock_pts = []
        for t in t_shock:
            if t <= 1.0:
                x_val = 1.0 - np.cos(np.pi * t)
            else:
                x_val = 2.0 * np.cos(np.pi * (t - 1.0)) * np.exp(-0.045 * np.pi * (t - 1.0))
            shock_pts.append(axes.c2p(t, x_val))

        curve_shock_x = VMobject().set_points_smoothly(shock_pts).set_color(SPRING_CYAN).set_stroke(width=4.0)

        # Peak Indicator Dot & Qualitative Callout cleanly above the peak line
        peak_coord = axes.c2p(1.0, 2.0)
        peak_dot = Dot(point=peak_coord, radius=0.095, color=DANGER_RED)
        peak_ring = Circle(
            radius=0.20,
            stroke_color=DANGER_RED,
            stroke_width=2.4,
        ).move_to(peak_coord)

        overshoot_callout = Tex(
            r"\textbf{Dynamic Overshoot}",
            font_size=26,
            color=DANGER_RED,
        ).next_to(peak_coord, UP, buff=0.26).shift(RIGHT * 0.45)

        # ------------------------------------------------------------------
        # 5. Bottom Stage: Clean Qualitative Metrics (Aligned Top Baseline)
        # ------------------------------------------------------------------
        title_y = -2.18

        c1_title = Tex(r"\textsc{Finite Duration}", font_size=24, color=TEXT_OFFWH).move_to([-4.40, title_y, 0])
        c1_main  = MathTex(r"t_0 \lesssim \tau_n", font_size=38, color=DANGER_RED).next_to(c1_title, DOWN, buff=0.18)
        col1 = VGroup(c1_title, c1_main)

        c2_title = Tex(r"\textsc{Governing Ratio}", font_size=24, color=TEXT_OFFWH).move_to([0.0, title_y, 0])
        c2_main  = MathTex(r"\frac{t_0}{\tau_n}", font_size=40, color=TEHRAN_BLUE).next_to(c2_title, DOWN, buff=0.14)
        col2 = VGroup(c2_title, c2_main)

        c3_title = Tex(r"\textsc{Primary Failure Mode}", font_size=24, color=TEXT_OFFWH).move_to([4.40, title_y, 0])
        c3_main  = Tex(r"\textbf{Peak Stress Rupture}", font_size=30, color=DANGER_RED).next_to(c3_title, DOWN, buff=0.22)
        col3 = VGroup(c3_title, c3_main)

        # ------------------------------------------------------------------
        # 6. Step-Controlled Timeline (Cuepoints: 2.0, 7.0, 12.0)
        # ------------------------------------------------------------------
        # Step 0 (0.0s -> 2.2s, paused at 2.0s)
        self.play(Write(main_title), run_time=0.8)
        self.play(FadeIn(formula_math, shift=UP * 0.15), run_time=0.6)
        self.wait(0.8)

        # Step 1 (2.2s -> 7.3s, paused at 7.0s)
        self.play(
            Create(axes),
            Write(lbl_time),
            FadeIn(pulse_box),
            FadeIn(pulse_annot),
            Create(line_static),
            FadeIn(lbl_static),
            run_time=0.8,
        )
        self.play(
            Create(curve_shock_x, run_time=2.0),
            rate_func=linear,
        )
        self.play(
            Create(line_overshoot),
            GrowFromCenter(peak_dot),
            GrowFromCenter(peak_ring),
            FadeIn(overshoot_callout, shift=UP * 0.1),
            run_time=0.7,
        )
        self.wait(1.6)

        # Step 2 (7.3s -> 12.6s, paused at 12.0s with 0.6s tail buffer)
        self.play(
            LaggedStart(
                FadeIn(col1, shift=UP * 0.25),
                FadeIn(col2, shift=UP * 0.25),
                FadeIn(col3, shift=UP * 0.25),
                lag_ratio=0.25,
            ),
            run_time=1.2,
        )
        self.play(c3_main.animate.scale(1.10), run_time=0.3)
        self.play(c3_main.animate.scale(1 / 1.10), run_time=0.3)
        self.wait(3.5)
