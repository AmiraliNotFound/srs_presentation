"""
SLIDE-04A: ShockComparisonScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 1 (Physical Foundations & Modeling)

Option 1 — Physical Source Silhouettes + True-Contrast Waveforms:
  - Step 0 (0.0s -> 1.8s): Title + Drop Impact / Pyroshock headers + empty axes.
  - Step 1 (1.8s -> 5.5s): Falling drop-box impact icon -> broad 50 ms / 50g half-sine
    pulse with shaded impulse area (Delta v) -> "Structural Flexure".
  - Step 2 (5.5s -> 9.5s): Aerospace stage-separation bolt flash -> sharp narrow
    < 1 ms / 5,000g (> 1 kHz) ringing burst -> "Fractures Electronics".
"""

from manim import *
import numpy as np


class ShockComparisonScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & Color Palette Invariants (Pure Black Canvas)
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        SPRING_CYAN = ManimColor("#58C4DD")   # Drop Impact Waveform
        DANGER_RED  = ManimColor("#FF644E")   # Pyroshock Waveform
        AMBER       = ManimColor("#FFB703")   # Pyro Flash Accent
        TEXT_WHITE  = ManimColor("#FFFFFF")
        TEXT_MUTED  = ManimColor("#B0B8C4")
        TEXT_DIM    = ManimColor("#64748B")
        BORDER_DIM  = ManimColor("#1E293B")
        CARD_BG     = ManimColor("#080D1A")

        # ------------------------------------------------------------------
        # 2. Title & Column Headers
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Two Extremes of Mechanical Shock}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0, 3.32, 0])

        col_x = 3.45
        center_sep = DashedLine(
            [0, -2.95, 0], [0, 2.65, 0],
            dash_length=0.12, color=BORDER_DIM, stroke_width=1.4,
        )

        lbl_left = Tex(r"\textbf{Drop Impact}", font_size=32, color=SPRING_CYAN).move_to([-col_x, 2.48, 0])
        lbl_right = Tex(r"\textbf{Pyroshock}", font_size=32, color=DANGER_RED).move_to([col_x, 2.48, 0])

        # ------------------------------------------------------------------
        # 3. Physical Source Icons (Top Half: y in [1.05, 1.95])
        # ------------------------------------------------------------------
        # Left Icon: Dropping Box onto Ground
        drop_ground = Line([-col_x - 1.15, 1.05, 0], [-col_x + 1.15, 1.05, 0], color=TEXT_DIM, stroke_width=2.6)
        drop_box = RoundedRectangle(
            width=0.88, height=0.58, corner_radius=0.08,
            stroke_color=SPRING_CYAN, stroke_width=2.6,
            fill_color=CARD_BG, fill_opacity=0.95,
        ).move_to([-col_x, 1.72, 0])
        drop_arrow = Arrow(
            start=[-col_x - 0.72, 1.85, 0],
            end=[-col_x - 0.72, 1.28, 0],
            buff=0, color=SPRING_CYAN, stroke_width=2.6, tip_length=0.14,
        )
        drop_v0 = MathTex(r"v_0", font_size=26, color=SPRING_CYAN).next_to(drop_arrow, LEFT, buff=0.10)

        # Right Icon: Stage-Separation Bolt Joint Splitting with Coral Flash
        plate_l = Polygon(
            [col_x - 1.20, 1.22, 0], [col_x - 0.12, 1.22, 0],
            [col_x - 0.12, 1.72, 0], [col_x - 0.90, 1.72, 0],
            stroke_color=TEXT_MUTED, stroke_width=2.2,
            fill_color=CARD_BG, fill_opacity=0.95,
        )
        plate_r = Polygon(
            [col_x + 0.12, 1.22, 0], [col_x + 1.20, 1.22, 0],
            [col_x + 0.90, 1.72, 0], [col_x + 0.12, 1.72, 0],
            stroke_color=TEXT_MUTED, stroke_width=2.2,
            fill_color=CARD_BG, fill_opacity=0.95,
        )
        bolt_bar = Line([col_x - 0.25, 1.47, 0], [col_x + 0.25, 1.47, 0], color=AMBER, stroke_width=4.0)
        flash_rays = VGroup(*[
            Line(
                [col_x + 0.16 * np.cos(ang), 1.47 + 0.16 * np.sin(ang), 0],
                [col_x + 0.42 * np.cos(ang), 1.47 + 0.42 * np.sin(ang), 0],
                color=DANGER_RED if i % 2 == 0 else AMBER,
                stroke_width=2.8,
            )
            for i, ang in enumerate(np.linspace(0, TAU, 9)[:-1])
        ])

        # ------------------------------------------------------------------
        # 4. True-Contrast Waveforms (Middle Stage: y centered at -0.32)
        # ------------------------------------------------------------------
        ax_y = -0.32
        ax_left = Axes(
            x_range=[0, 1.4, 0.5],
            y_range=[0, 1.25, 0.5],
            x_length=4.6,
            y_length=1.55,
            axis_config={
                "color": TEXT_DIM,
                "stroke_width": 2.0,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.12,
                "tip_height": 0.12,
            },
        ).move_to([-col_x, ax_y, 0])

        lbl_t_left = MathTex(r"t", font_size=24, color=TEXT_MUTED).next_to(ax_left.c2p(1.4, 0), RIGHT, buff=0.10)
        lbl_a_left = MathTex(r"a(t)", font_size=24, color=TEXT_MUTED).next_to(ax_left.c2p(0, 1.25), LEFT, buff=0.12)

        # Broad smooth 50 ms half-sine pulse (spanning x in [0.08, 1.08])
        t_drop = np.linspace(0.08, 1.08, 120)
        pts_drop = [ax_left.c2p(t, 0.86 * np.sin(np.pi * (t - 0.08) / 1.00)) for t in t_drop]
        pts_drop_tail = [ax_left.c2p(t, 0.0) for t in np.linspace(1.08, 1.32, 20)]
        curve_drop = VMobject().set_points_as_corners(
            [ax_left.c2p(0.0, 0.0), ax_left.c2p(0.08, 0.0)] + pts_drop + pts_drop_tail
        ).set_color(SPRING_CYAN).set_stroke(width=3.8)

        area_drop = Polygon(
            ax_left.c2p(0.08, 0.0), *pts_drop, ax_left.c2p(1.08, 0.0),
            stroke_width=0, fill_color=SPRING_CYAN, fill_opacity=0.20,
        )
        lbl_dv = MathTex(r"\Delta v", font_size=28, color=SPRING_CYAN).move_to(ax_left.c2p(0.58, 0.36))
        lbl_drop_peak = MathTex(r"\sim 50g", font_size=24, color=SPRING_CYAN).next_to(ax_left.c2p(0.58, 0.86), UP, buff=0.12)
        lbl_drop_dt = MathTex(r"\sim 50\text{ ms}", font_size=24, color=TEXT_MUTED).next_to(ax_left.c2p(0.58, 0.0), DOWN, buff=0.14)

        # Right Plot: Narrow, tall high-frequency ringing spike (< 1 ms, ~5,000g)
        ax_right = Axes(
            x_range=[0, 1.4, 0.5],
            y_range=[-1.25, 1.25, 0.5],
            x_length=4.6,
            y_length=1.70,
            axis_config={
                "color": TEXT_DIM,
                "stroke_width": 2.0,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.12,
                "tip_height": 0.12,
            },
        ).move_to([col_x, ax_y, 0])

        lbl_t_right = MathTex(r"t", font_size=24, color=TEXT_MUTED).next_to(ax_right.c2p(1.4, 0), RIGHT, buff=0.10)
        lbl_a_right = MathTex(r"a(t)", font_size=24, color=TEXT_MUTED).next_to(ax_right.c2p(0, 1.25), LEFT, buff=0.12)

        # Narrow violent burst concentrated cleanly in t in [0.05, 0.50], then quiet tail
        t_pyro = np.linspace(0.05, 1.32, 420)
        pts_pyro = [ax_right.c2p(0.0, 0.0), ax_right.c2p(0.05, 0.0)]
        for t in t_pyro:
            dt = t - 0.05
            val = 1.24 * np.exp(-9.5 * dt) * np.sin(2.0 * np.pi * 16.0 * dt)
            pts_pyro.append(ax_right.c2p(t, val))
        curve_pyro = VMobject().set_points_as_corners(pts_pyro).set_color(DANGER_RED).set_stroke(width=2.8)

        lbl_pyro_peak = MathTex(r"\sim 5{,}000g", font_size=24, color=DANGER_RED).next_to(
            ax_right.c2p(0.09, 1.15), RIGHT, buff=0.18
        )
        lbl_pyro_dt = MathTex(r"< 1\text{ ms}", font_size=24, color=TEXT_MUTED).next_to(
            ax_right.c2p(0.22, -0.95), DOWN, buff=0.16
        )

        # ------------------------------------------------------------------
        # 5. Bottom Cause -> Failure Contrast (Zero Duplication, Aligned)
        # ------------------------------------------------------------------
        drop_spec = Tex(
            r"High Impulse ($\Delta v$)",
            font_size=28,
            color=SPRING_CYAN,
        ).move_to([-col_x, -2.02, 0])
        drop_fail = Tex(
            r"\textbf{Structural Flexure}",
            font_size=30,
            color=TEXT_WHITE,
        ).next_to(drop_spec, DOWN, buff=0.20)

        pyro_spec = Tex(
            r"High Frequency ($> 1\text{ kHz}$)",
            font_size=28,
            color=DANGER_RED,
        ).move_to([col_x, -2.02, 0])
        pyro_fail = Tex(
            r"\textbf{Fractures Electronics}",
            font_size=30,
            color=TEXT_WHITE,
        ).next_to(pyro_spec, DOWN, buff=0.20)

        # ------------------------------------------------------------------
        # 6. Step-Controlled Timeline (Cuepoints: 1.8, 5.5, 9.5)
        # ------------------------------------------------------------------
        # Step 0 (0.0s -> 2.1s, Cuepoint 0 = 1.8s)
        self.play(
            FadeIn(title, shift=DOWN * 0.12),
            FadeIn(center_sep),
            run_time=0.6,
        )
        self.play(
            FadeIn(lbl_left),
            FadeIn(lbl_right),
            Create(ax_left),
            Write(lbl_t_left),
            Write(lbl_a_left),
            Create(ax_right),
            Write(lbl_t_right),
            Write(lbl_a_right),
            run_time=0.8,
        )
        self.wait(0.7)  # 2.1s cumulative

        # Step 1 (2.1s -> 5.8s, Cuepoint 1 = 5.5s): Drop Impact
        self.play(
            FadeIn(drop_ground),
            FadeIn(drop_box),
            GrowArrow(drop_arrow),
            FadeIn(drop_v0),
            run_time=0.6,
        )
        self.play(
            drop_box.animate.move_to([-col_x, 1.35, 0]),
            run_time=0.5,
            rate_func=rush_into,
        )
        self.play(
            Create(curve_drop),
            FadeIn(area_drop),
            run_time=1.2,
            rate_func=linear,
        )
        self.play(
            FadeIn(lbl_dv),
            FadeIn(lbl_drop_peak),
            FadeIn(lbl_drop_dt),
            FadeIn(drop_spec, shift=UP * 0.12),
            FadeIn(drop_fail, shift=UP * 0.12),
            run_time=0.6,
        )
        self.wait(0.8)  # 5.8s cumulative

        # Step 2 (5.8s -> 10.2s, Cuepoint 2 = 9.5s): Pyroshock
        self.play(
            FadeIn(plate_l),
            FadeIn(plate_r),
            FadeIn(bolt_bar),
            run_time=0.5,
        )
        self.play(
            FadeOut(bolt_bar, run_time=0.2),
            FadeIn(flash_rays, scale=0.6, run_time=0.25),
            plate_l.animate.shift(LEFT * 0.28),
            plate_r.animate.shift(RIGHT * 0.28),
            run_time=0.5,
        )
        self.play(
            FadeOut(flash_rays, run_time=0.4),
            Create(curve_pyro, run_time=1.3, rate_func=linear),
        )
        self.play(
            FadeIn(lbl_pyro_peak),
            FadeIn(lbl_pyro_dt),
            FadeIn(pyro_spec, shift=UP * 0.12),
            FadeIn(pyro_fail, shift=UP * 0.12),
            run_time=0.6,
        )
        self.wait(1.5)  # 10.2s cumulative (0.7s tail past Cuepoint 2 = 9.5s)
