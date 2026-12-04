"""
SLIDE-19B: WindBlastPulseScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 3 (Design Resolution & Applications)
Allocated Time: 60 s

3Blue1Brown Fullscreen Aesthetic:
  - 100% borderless pure #000000 canvas (zero card_r, zero badges)
  - <= 6 English words simultaneously on screen (Strict 10-Word Rule)
  - 65" TV readability: equations >= 36-44pt, axis ticks >= 34pt
  - Exact piecewise corner-clean Half-Sine curve (zero Bezier dip below zero)
  - Synchronized subtle flexural sway of tower under dynamic blast front
  - 3 Presenter-Paced Stops (Cuepoints: 3.4, 7.2, 11.0)
"""

from manim import *
from manim.utils.rate_functions import ease_out_cubic, there_and_back
import numpy as np


class WindBlastPulseScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        SLATE       = ManimColor("#B0B8C4")   # Ground, column, axes, delta_st
        DIM         = ManimColor("#475569")   # Subtle vertical divider
        CYAN        = ManimColor("#58C4DD")   # Stiffness ratio / beta
        AMBER       = ManimColor("#FFB703")   # Peak load F_0 = 180 kN
        RED_SHOCK   = ManimColor("#FF644E")   # Wind blast pulse & shock regime
        UT_BLUE     = ManimColor("#0097F1")   # Tank fill & beta frame
        TEXT_WHITE  = ManimColor("#FFFFFF")
        COL_FILL    = ManimColor("#141E2C")

        # ------------------------------------------------------------------
        # 2. Floating Minimalist Title & Subtle Vertical Divider (Rule 1)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Wind-Blast Shock Pulse}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.48, 0.0])

        divider = DashedLine(
            [-1.50, 2.85, 0.0],
            [-1.50, -3.20, 0.0],
            color=DIM,
            stroke_width=1.6,
            stroke_opacity=0.45,
            dash_length=0.10,
        )

        # ==================================================================
        # 3. LEFT PANEL: Water Tower + Dynamic Wind-Gust Front (x_t = -4.15)
        # ==================================================================
        x_t = -4.15
        y_ground = -2.62
        y_col_top = 0.48
        col_w = 0.78
        col_h = y_col_top - y_ground

        ground_line = Line(
            [x_t - 1.75, y_ground, 0.0],
            [x_t + 1.75, y_ground, 0.0],
            color=SLATE,
            stroke_width=2.8,
        )
        ground_hatches = VGroup(*[
            Line([x, y_ground, 0.0], [x - 0.16, y_ground - 0.22, 0.0], color=DIM, stroke_width=1.6)
            for x in np.linspace(x_t - 1.55, x_t + 1.55, 11)
        ])
        ground_group = VGroup(ground_line, ground_hatches)

        # Reactive flexible tower builder via ValueTracker sway amplitude
        sway_tracker = ValueTracker(0.0)
        tank_w = 2.00
        tank_cyl_h = 0.70
        tank_r = tank_w / 2.0

        def build_tower_sway():
            dx_tip = sway_tracker.get_value()
            pts_l = []
            pts_r = []
            for s in np.linspace(0.0, 1.0, 28):
                yy = y_ground + s * col_h
                dx = dx_tip * (1.5 * s**2 - 0.5 * s**3)
                pts_l.append([x_t - col_w / 2.0 + dx, yy, 0.0])
                pts_r.append([x_t + col_w / 2.0 + dx, yy, 0.0])

            poly_pts = pts_l + pts_r[::-1]
            col_fill = Polygon(*poly_pts, stroke_width=0.0, fill_color=COL_FILL, fill_opacity=1.0)
            edge_l = VMobject().set_points_as_corners(pts_l).set_color(SLATE).set_stroke(width=2.6)
            edge_r = VMobject().set_points_as_corners(pts_r).set_color(SLATE).set_stroke(width=2.6)

            tx = x_t + dx_tip
            y_cyl_t = y_col_top + tank_cyl_h
            t_cyl = Rectangle(
                width=tank_w, height=tank_cyl_h, stroke_width=0.0, fill_color=UT_BLUE, fill_opacity=0.68
            ).move_to([tx, y_col_top + tank_cyl_h / 2.0, 0.0])
            t_dome_f = Sector(
                radius=tank_r, start_angle=0.0, angle=PI, stroke_width=0.0, fill_color=UT_BLUE, fill_opacity=0.68
            ).shift([tx, y_cyl_t, 0.0])
            t_out = VMobject().set_points_as_corners([
                [tx - tank_r, y_cyl_t, 0.0],
                [tx - tank_r, y_col_top, 0.0],
                [tx + tank_r, y_col_top, 0.0],
                [tx + tank_r, y_cyl_t, 0.0],
            ]).set_color(SLATE).set_stroke(width=2.6)
            t_arc = Arc(radius=tank_r, start_angle=0.0, angle=PI, color=SLATE, stroke_width=2.6).shift([tx, y_cyl_t, 0.0])
            w_line = DashedLine(
                [tx - tank_r + 0.14, y_col_top + 0.44, 0.0],
                [tx + tank_r - 0.14, y_col_top + 0.44, 0.0],
                color=TEXT_WHITE, stroke_width=2.0, stroke_opacity=0.75,
            )
            return VGroup(col_fill, edge_l, edge_r, t_cyl, t_dome_f, t_out, t_arc, w_line)

        tower_dynamic = always_redraw(build_tower_sway)

        # Wind-blast impact arrows cleanly hitting tank flank
        wind_arrows = VGroup(*[
            Arrow(
                [x_t - 2.38, y_col_top + 0.42 + dy, 0.0],
                [x_t - 1.15, y_col_top + 0.42 + dy, 0.0],
                color=RED_SHOCK, stroke_width=3.8, tip_length=0.18, buff=0.0,
            )
            for dy in (-0.30, 0.0, 0.30)
        ])
        wind_lbl = MathTex(r"F(t)", font_size=38, color=RED_SHOCK).next_to(wind_arrows, UP, buff=0.18)
        wind_front = VGroup(wind_arrows, wind_lbl)

        # ==================================================================
        # 4. RIGHT PANEL: Half-Sine Blast Plot & Ratio (>= 34pt)
        # ==================================================================
        x_r = 2.75

        eq_pulse_def = MathTex(
            r"F(t) = F_0 \sin\!\left(\frac{\pi t}{t_0}\right)",
            font_size=36,
            color=RED_SHOCK,
        ).move_to([4.85, 2.38, 0.0])

        axes_pulse = Axes(
            x_range=[0.0, 2.50, 0.80],
            y_range=[0.0, 215.0, 50.0],
            x_length=5.55,
            y_length=2.65,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.6,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.13,
                "tip_height": 0.13,
            },
        )
        axes_pulse.shift([0.15 - axes_pulse.c2p(0.0, 0.0)[0], -0.58 - axes_pulse.c2p(0.0, 0.0)[1], 0.0])

        x_lbl = MathTex(r"t\text{ (s)}", font_size=34, color=SLATE).next_to(
            axes_pulse.c2p(2.50, 0.0), RIGHT, buff=0.12
        )
        y_lbl = MathTex(r"F(t)\text{ (kN)}", font_size=34, color=SLATE).next_to(
            axes_pulse.c2p(0.0, 215.0), LEFT, buff=0.14
        )

        # Clean explicit >= 34pt axis ticks
        y_ticks = VGroup(
            MathTex(r"0", font_size=34, color=SLATE).next_to(axes_pulse.c2p(0.0, 0.0), LEFT, buff=0.16),
            Line(axes_pulse.c2p(-0.06, 180.0), axes_pulse.c2p(0.06, 180.0), color=AMBER, stroke_width=2.6),
            MathTex(r"180", font_size=34, color=AMBER).next_to(axes_pulse.c2p(0.0, 180.0), LEFT, buff=0.14),
        )
        x_ticks = VGroup()
        for val, col_t, lbl_s in [(0.80, SLATE, "0.8"), (1.60, TEXT_WHITE, "1.6"), (2.40, SLATE, "2.4")]:
            tm = Line(axes_pulse.c2p(val, -8.0), axes_pulse.c2p(val, 8.0), color=col_t, stroke_width=2.4)
            tl = MathTex(lbl_s, font_size=34, color=col_t).next_to(axes_pulse.c2p(val, 0.0), DOWN, buff=0.16)
            x_ticks.add(tm, tl)

        # Corner-exact half-sine pulse curve (zero Bezier undershoot below 0 at t0=1.60)
        t0_val = 1.60
        f0_val = 180.0
        t_lobe = np.linspace(0.0, t0_val, 140)
        lobe_pts = [axes_pulse.c2p(t, f0_val * np.sin(np.pi * t / t0_val)) for t in t_lobe]
        trail_pts = [axes_pulse.c2p(t0_val, 0.0), axes_pulse.c2p(2.40, 0.0)]

        curve_pulse = (
            VMobject()
            .set_points_as_corners(lobe_pts + trail_pts)
            .set_color(RED_SHOCK)
            .set_stroke(width=4.2)
            .set_fill(opacity=0.0)
            .set_z_index(3)
        )
        area_pulse = Polygon(
            axes_pulse.c2p(0.0, 0.0),
            *lobe_pts,
            axes_pulse.c2p(t0_val, 0.0),
            stroke_width=0.0,
            fill_color=RED_SHOCK,
            fill_opacity=0.25,
        ).set_z_index(1)

        peak_pt = axes_pulse.c2p(0.80, f0_val)
        peak_dot = Dot(peak_pt, radius=0.09, color=AMBER).set_z_index(4)
        peak_dash = DashedLine(
            axes_pulse.c2p(0.0, f0_val), peak_pt, color=AMBER, stroke_width=2.2, dash_length=0.07
        ).set_z_index(2)
        peak_lbl = MathTex(r"F_0 = 180\text{ kN}", font_size=34, color=AMBER).next_to(
            peak_dot, UP, buff=0.16
        )
        t0_tag = MathTex(r"t_0 = 1.60\text{ s}", font_size=34, color=TEXT_WHITE).move_to(
            axes_pulse.c2p(1.92, 52.0)
        ).set_z_index(4)

        # Bottom analytical ratios (>= 36pt, cleanly inside [-1.2, +6.8])
        eq_delta_st = MathTex(
            r"\delta_{\text{st}} = \frac{F_0}{k} = \frac{180\text{ kN}}{3,919.7\text{ kN/m}} = 45.92\text{ mm}",
            font_size=36,
            color=SLATE,
        ).move_to([2.65, -1.68, 0.0])

        eq_beta = MathTex(
            r"\beta = \frac{t_0}{\tau_n} = 0.9031",
            font_size=42,
            color=CYAN,
        ).move_to([1.25, -2.72, 0.0])

        beta_frame = SurroundingRectangle(
            eq_beta, color=UT_BLUE, buff=0.18, corner_radius=0.14, stroke_width=2.6
        )
        regime_tag = Tex(
            r"\textbf{Dynamic Regime}",
            font_size=34,
            color=RED_SHOCK,
        ).next_to(beta_frame, RIGHT, buff=0.35)

        # ==================================================================
        # 5. CHOREOGRAPHY & EXACT PRESENTER CUEPOINTS (3.2, 6.8, 10.6)
        # ==================================================================
        # --- CUEPOINT 0 (0.0s -> 3.2s): Wind Front & Time Axis Setup ---
        self.play(
            FadeIn(title, shift=DOWN * 0.12),
            FadeIn(divider),
            FadeIn(ground_group),
            FadeIn(tower_dynamic),
            run_time=0.9,
        )
        self.play(
            FadeIn(wind_front, shift=RIGHT * 0.50),
            Create(axes_pulse),
            FadeIn(x_lbl, y_lbl, y_ticks, x_ticks),
            Write(eq_pulse_def),
            run_time=1.6,
            rate_func=ease_out_cubic,
        )
        self.wait(0.7)  # Exact Cuepoint 0 = 3.2s

        # --- CUEPOINT 1 (3.2s -> 6.8s): Half-Sine Pulse & Transient Sway ---
        self.play(
            Create(curve_pulse),
            FadeIn(area_pulse),
            sway_tracker.animate(rate_func=there_and_back).set_value(0.24),
            run_time=1.4,
        )
        self.play(
            Create(peak_dash),
            FadeIn(peak_dot, scale=1.25),
            FadeIn(peak_lbl),
            FadeIn(t0_tag),
            run_time=1.3,
        )
        self.wait(0.9)  # Exact Cuepoint 1 = 6.8s

        # --- CUEPOINT 2 (6.8s -> 10.6s): Static Deflection & Beta Ratio ---
        self.play(
            Write(eq_delta_st),
            run_time=1.2,
        )
        self.play(
            Write(eq_beta),
            Create(beta_frame),
            FadeIn(regime_tag, shift=LEFT * 0.12),
            run_time=1.6,
        )
        self.wait(1.0)  # Exact Cuepoint 2 = 10.6s

        # Settling buffer (10.6s -> 11.3s)
        self.wait(0.7)
