"""
SLIDE-20A: WindBlastSRSScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 3 (Design Resolution & Applications)
Allocated Time: 60 s

3Blue1Brown Fullscreen Aesthetic:
  - 100% borderless pure #000000 canvas (zero #0B0F19 callout_box or nested pills)
  - <= 8 English words simultaneously on screen (Strict 10-Word Rule)
  - 65" TV readability: equations >= 36-48pt, ALL axis ticks & curve labels >= 34pt
  - Unobstructed ticks (0.5, 0.90, 1.5, 2.0 -> zero 0.903/1.0 collision)
  - Exact Half-Sine Primary & Residual closed-form SRS matching SLIDE-12..14
  - 3 Presenter-Paced Stops with ZERO dead pauses (Cuepoints: 3.6, 8.0, 12.6)
"""

from manim import *
from manim.utils.rate_functions import ease_out_cubic
import numpy as np


class WindBlastSRSScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        SLATE       = ManimColor("#B0B8C4")   # Axes, ticks, secondary terms
        DIM         = ManimColor("#475569")   # Subtle vertical divider & guides
        RED_SHOCK   = ManimColor("#FF644E")   # Maximax Half-Sine SRS curve & overshoot
        CYAN        = ManimColor("#58C4DD")   # Residual SRS dashed curve & x_max
        AMBER       = ManimColor("#FFB703")   # Operating point (beta=0.903, DLF=1.76)
        UT_BLUE     = ManimColor("#0097F1")   # Result frame
        TEXT_WHITE  = ManimColor("#FFFFFF")

        # ------------------------------------------------------------------
        # 2. Floating Minimalist Title & Subtle Vertical Divider (Rule 1)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Wind-Blast Shock Spectrum}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.48, 0.0])

        divider = DashedLine(
            [1.45, 2.85, 0.0],
            [1.45, -3.20, 0.0],
            color=DIM,
            stroke_width=1.6,
            stroke_opacity=0.45,
            dash_length=0.10,
        )

        # ==================================================================
        # 3. LEFT STAGE: Exact Half-Sine SRS Plot (x in [-5.6, +1.2])
        # ==================================================================
        axes_srs = Axes(
            x_range=[0.0, 2.30, 0.5],
            y_range=[0.0, 2.15, 0.5],
            x_length=5.65,
            y_length=4.70,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.6,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.13,
                "tip_height": 0.13,
            },
        )
        axes_srs.shift([-5.55 - axes_srs.c2p(0.0, 0.0)[0], -2.35 - axes_srs.c2p(0.0, 0.0)[1], 0.0])

        x_lbl = MathTex(r"\beta = \frac{t_0}{\tau_n}", font_size=34, color=SLATE).next_to(
            axes_srs.c2p(2.30, 0.0), RIGHT, buff=0.14
        )
        y_lbl = MathTex(r"\mathbf{DLF}", font_size=34, color=SLATE).next_to(
            axes_srs.c2p(0.0, 2.15), LEFT, buff=0.14
        )

        # Clean >= 34pt axis ticks (skip 1.0 on x so Amber 0.90 has clean space)
        y_ticks = VGroup()
        for val, col_y, lbl_s in [(0.0, SLATE, "0"), (1.0, SLATE, "1.0"), (2.0, SLATE, "2.0")]:
            if val > 0:
                y_ticks.add(Line(axes_srs.c2p(-0.05, val), axes_srs.c2p(0.05, val), color=col_y, stroke_width=2.4))
            y_ticks.add(MathTex(lbl_s, font_size=34, color=col_y).next_to(axes_srs.c2p(0.0, val), LEFT, buff=0.16))

        x_ticks = VGroup()
        for val, lbl_s in [(0.5, "0.5"), (1.5, "1.5"), (2.0, "2.0")]:
            x_ticks.add(Line(axes_srs.c2p(val, -0.06), axes_srs.c2p(val, 0.06), color=SLATE, stroke_width=2.4))
            x_ticks.add(MathTex(lbl_s, font_size=34, color=SLATE).next_to(axes_srs.c2p(val, 0.0), DOWN, buff=0.18))

        # Static reference dashed line at DLF = 1.0
        static_line = DashedLine(
            axes_srs.c2p(0.0, 1.0),
            axes_srs.c2p(2.25, 1.0),
            dash_length=0.10,
            color=DIM,
            stroke_width=2.0,
        ).set_z_index(1)

        # Exact closed-form Half-Sine SRS functions
        def dlf_maximax(b):
            if b <= 0.001:
                return 0.0
            if b <= 0.50:
                denom = abs(1.0 - 4.0 * b**2)
                if denom < 0.006:
                    return float(np.pi / 2.0)
                return float((4.0 * b / denom) * abs(np.cos(np.pi * b)))
            denom = abs(2.0 * b - 1.0)
            if denom < 0.006:
                return float(np.pi / 2.0)
            return float((2.0 * b / denom) * abs(np.sin(2.0 * np.pi / (2.0 * b + 1.0))))

        def dlf_residual(b):
            if b <= 0.001:
                return 0.0
            denom = abs(1.0 - 4.0 * b**2)
            if denom < 0.006:
                return float(np.pi / 2.0)
            return float((4.0 * b / denom) * abs(np.cos(np.pi * b)))

        b_max_grid = np.unique(np.concatenate([
            np.linspace(0.0, 0.495, 50),
            [0.50],
            np.linspace(0.505, 2.25, 160),
        ]))
        curve_maximax = (
            VMobject()
            .set_points_as_corners([axes_srs.c2p(b, dlf_maximax(b)) for b in b_max_grid])
            .set_color(RED_SHOCK)
            .set_stroke(width=4.4)
            .set_fill(opacity=0.0)
            .set_z_index(3)
        )

        b_res_grid = np.linspace(0.50, 2.25, 160)
        res_pts = [axes_srs.c2p(b, dlf_residual(b)) for b in b_res_grid]
        curve_res_solid = (
            VMobject()
            .set_points_as_corners(res_pts)
            .set_color(CYAN)
            .set_stroke(width=2.6, opacity=0.78)
            .set_fill(opacity=0.0)
        )
        curve_residual = DashedVMobject(curve_res_solid, num_dashes=34, dashed_ratio=0.55).set_z_index(2)

        lbl_max = Tex(r"\textbf{Maximax}", font_size=34, color=RED_SHOCK).move_to(
            axes_srs.c2p(1.62, 1.66)
        )
        lbl_res = Tex(r"\textbf{Residual}", font_size=34, color=CYAN).move_to(
            axes_srs.c2p(1.78, 0.68)
        )

        # Operating point beta = 0.9031 -> DLF = 1.7587
        beta_op = 0.9031
        dlf_op = 1.7587
        pt_op = axes_srs.c2p(beta_op, dlf_op)

        guide_v = DashedLine(axes_srs.c2p(beta_op, 0.0), pt_op, color=AMBER, stroke_width=2.4, dash_length=0.08).set_z_index(2)
        guide_h = DashedLine(axes_srs.c2p(0.0, dlf_op), pt_op, color=AMBER, stroke_width=2.4, dash_length=0.08).set_z_index(2)

        tick_op_x = Line(axes_srs.c2p(beta_op, -0.06), axes_srs.c2p(beta_op, 0.06), color=AMBER, stroke_width=2.8)
        lbl_op_x = MathTex(r"0.90", font_size=34, color=AMBER).next_to(axes_srs.c2p(beta_op, 0.0), DOWN, buff=0.18)

        dot_op = Dot(pt_op, radius=0.10, color=AMBER).set_z_index(5)
        halo_op = Circle(radius=0.19, color=AMBER, stroke_width=2.6).move_to(pt_op).set_z_index(4)
        lbl_op_pt = MathTex(r"\mathbf{1.76}", font_size=34, color=AMBER).move_to(
            axes_srs.c2p(0.95, 2.04)
        ).set_z_index(5)

        # ==================================================================
        # 4. RIGHT PANEL: Borderless SRS Evaluation (Center x_r = 4.20)
        # ==================================================================
        x_r = 4.20

        eq_srs_form = MathTex(
            r"\text{DLF} = \frac{2\beta}{|2\beta-1|}\!\left|\sin\!\left(\frac{2\pi}{2\beta+1}\right)\right|",
            font_size=34,
            color=SLATE,
        ).move_to([x_r, 2.25, 0.0])

        eq_regime = MathTex(
            r"\beta = 0.9031 \implies \textbf{Primary Era}",
            font_size=34,
            color=TEXT_WHITE,
        ).move_to([x_r, 1.05, 0.0])

        eq_dlf_val = MathTex(
            r"\mathbf{DLF} = \mathbf{1.7587}",
            font_size=48,
            color=AMBER,
        ).move_to([x_r, -0.05, 0.0])
        dlf_frame = SurroundingRectangle(
            eq_dlf_val, color=UT_BLUE, buff=0.22, corner_radius=0.14, stroke_width=2.8
        )

        eq_overshoot = MathTex(
            r"+75.9\%\;\textbf{Overshoot}",
            font_size=36,
            color=RED_SHOCK,
        ).move_to([x_r, -1.10, 0.0])

        eq_tm = MathTex(
            r"t_m = \frac{2t_0}{2\beta + 1} = 1.14\text{ s} < t_0",
            font_size=34,
            color=SLATE,
        ).move_to([x_r, -1.96, 0.0])

        eq_xmax = MathTex(
            r"x_{\max} = \mathbf{DLF}\cdot\delta_{\text{st}} = 80.76\text{ mm}",
            font_size=35,
            color=CYAN,
        ).move_to([x_r, -2.84, 0.0])

        # ==================================================================
        # 5. CHOREOGRAPHY & EXACT CUEPOINTS (3.6, 8.0, 12.6 — Zero Freeze)
        # ==================================================================
        # --- CUEPOINT 0 (0.0s -> 3.6s): SRS Axes, Curves & Formula ---
        self.play(
            FadeIn(title, shift=DOWN * 0.12),
            FadeIn(divider),
            Create(axes_srs),
            FadeIn(x_lbl, y_lbl, y_ticks, x_ticks),
            Create(static_line),
            run_time=1.2,
            rate_func=ease_out_cubic,
        )
        self.play(
            Create(curve_maximax),
            Create(curve_residual),
            FadeIn(lbl_max, lbl_res),
            Write(eq_srs_form),
            run_time=1.8,
            rate_func=ease_out_cubic,
        )
        self.wait(0.6)  # Exact Cuepoint 0 = 3.6s

        # --- CUEPOINT 1 (3.6s -> 8.0s): Project Operating Point -> DLF = 1.7587 ---
        self.play(
            Create(guide_v),
            FadeIn(tick_op_x, lbl_op_x),
            run_time=0.9,
        )
        self.play(
            FadeIn(halo_op, dot_op, scale=1.25),
            Create(guide_h),
            FadeIn(lbl_op_pt),
            run_time=1.1,
            rate_func=ease_out_cubic,
        )
        self.play(
            Write(eq_regime),
            Write(eq_dlf_val),
            Create(dlf_frame),
            FadeIn(eq_overshoot, shift=UP * 0.08),
            run_time=1.6,
        )
        self.wait(0.8)  # Exact Cuepoint 1 = 8.0s

        # --- CUEPOINT 2 (8.0s -> 12.6s): Peak Time tm & Dynamic Sway xmax ---
        self.play(
            Write(eq_tm),
            run_time=1.2,
        )
        self.play(
            Write(eq_xmax),
            run_time=1.6,
        )
        self.wait(1.8)  # Exact Cuepoint 2 = 12.6s

        # Settling buffer (12.6s -> 13.3s)
        self.wait(0.7)
