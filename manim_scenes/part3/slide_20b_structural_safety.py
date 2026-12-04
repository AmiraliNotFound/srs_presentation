"""
SLIDE-20B: WindBlastSafetyScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 3 (Design Resolution & Applications)
Allocated Time: 60 s

3Blue1Brown Fullscreen Aesthetic:
  - 100% borderless pure #000000 canvas (zero #0B0F19 empty card_r)
  - <= 4 English words simultaneously on screen (Strict 10-Word Rule)
  - 65" TV readability: main eqs >= 38-46pt, all labels >= 34pt
  - Fixed dome double-alpha stripe + fixed x_max label clearance above ticks
  - Live cantilever flexural animation from ghost undeflected shaft to 80.76 mm
  - 3 Presenter-Paced Stops (Cuepoints: 3.6, 7.8, 11.8)
"""

from manim import *
from manim.utils.rate_functions import ease_out_cubic, there_and_back
import numpy as np


class WindBlastSafetyScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        SLATE       = ManimColor("#B0B8C4")   # Shaft, labels, stress limits
        DIM         = ManimColor("#475569")   # Subtle divider & ghost outline
        CYAN        = ManimColor("#58C4DD")   # Deflection x_max & shear V_max
        AMBER       = ManimColor("#FFB703")   # Base moment M_b,max
        UT_BLUE     = ManimColor("#0097F1")   # Tank fill
        PASS_GREEN  = ManimColor("#83C167")   # Safe stress & FS certification
        TEXT_WHITE  = ManimColor("#FFFFFF")
        COL_FILL    = ManimColor("#141E2C")

        # ------------------------------------------------------------------
        # 2. Floating Minimalist Title & Subtle Vertical Divider (Rule 1)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Tower Structural Safety}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.48, 0.0])

        divider = DashedLine(
            [-1.15, 2.85, 0.0],
            [-1.15, -3.20, 0.0],
            color=DIM,
            stroke_width=1.6,
            stroke_opacity=0.45,
            dash_length=0.10,
        )

        # ==================================================================
        # 3. LEFT PANEL: Animated Flexing Water Tower (Base at x_t = -4.35)
        # ==================================================================
        x_t = -4.35
        y_ground = -2.42
        y_col_top = 0.42
        col_w = 0.72
        col_h = y_col_top - y_ground
        delta_max = 0.56

        ground_line = Line(
            [x_t - 1.65, y_ground, 0.0],
            [x_t + 2.15, y_ground, 0.0],
            color=SLATE,
            stroke_width=2.8,
        )
        ground_hatches = VGroup(*[
            Line([x, y_ground, 0.0], [x - 0.16, y_ground - 0.20, 0.0], color=DIM, stroke_width=1.6)
            for x in np.linspace(x_t - 1.45, x_t + 1.95, 12)
        ])
        ground_group = VGroup(ground_line, ground_hatches)

        # Undeflected static ghost column reference
        ghost_left = DashedLine([x_t - col_w / 2.0, y_ground, 0.0], [x_t - col_w / 2.0, y_col_top, 0.0], color=DIM, stroke_width=1.4, dash_length=0.10)
        ghost_center = DashedLine([x_t, y_ground, 0.0], [x_t, y_col_top, 0.0], color=DIM, stroke_width=1.4, dash_length=0.10)
        ghost_group = VGroup(ghost_left, ghost_center)

        defl_tracker = ValueTracker(0.0)
        tank_w = 1.90
        tank_cyl_h = 0.66
        tank_r = tank_w / 2.0

        def build_flexed_tower():
            dx_tip = defl_tracker.get_value()
            pts_l = []
            pts_r = []
            for s in np.linspace(0.0, 1.0, 32):
                yy = y_ground + s * col_h
                dx = dx_tip * (1.5 * s**2 - 0.5 * s**3)
                pts_l.append([x_t - col_w / 2.0 + dx, yy, 0.0])
                pts_r.append([x_t + col_w / 2.0 + dx, yy, 0.0])

            poly_pts = pts_l + pts_r[::-1]
            c_fill = Polygon(*poly_pts, stroke_width=0.0, fill_color=COL_FILL, fill_opacity=1.0).set_z_index(1)
            e_l = VMobject().set_points_as_corners(pts_l).set_color(SLATE).set_stroke(width=2.6).set_z_index(2)
            e_r = VMobject().set_points_as_corners(pts_r).set_color(SLATE).set_stroke(width=2.6).set_z_index(2)

            tx = x_t + dx_tip
            y_cyl_t = y_col_top + tank_cyl_h   # 1.08 (dome apex = 2.03)
            t_cyl = Rectangle(
                width=tank_w, height=tank_cyl_h, stroke_width=0.0, fill_color=UT_BLUE, fill_opacity=0.68
            ).move_to([tx, y_col_top + tank_cyl_h / 2.0, 0.0]).set_z_index(1)
            t_dome_f = Sector(
                radius=tank_r, start_angle=0.0, angle=PI, stroke_width=0.0, fill_color=UT_BLUE, fill_opacity=0.68
            ).shift([tx, y_cyl_t, 0.0]).set_z_index(1)
            t_out = VMobject().set_points_as_corners([
                [tx - tank_r, y_cyl_t, 0.0],
                [tx - tank_r, y_col_top, 0.0],
                [tx + tank_r, y_col_top, 0.0],
                [tx + tank_r, y_cyl_t, 0.0],
            ]).set_color(SLATE).set_stroke(width=2.6).set_z_index(2)
            t_arc = Arc(radius=tank_r, start_angle=0.0, angle=PI, color=SLATE, stroke_width=2.6).shift([tx, y_cyl_t, 0.0]).set_z_index(2)
            w_line = DashedLine(
                [tx - tank_r + 0.14, y_col_top + 0.42, 0.0],
                [tx + tank_r - 0.14, y_col_top + 0.42, 0.0],
                color=TEXT_WHITE, stroke_width=1.8, stroke_opacity=0.75,
            ).set_z_index(2)
            return VGroup(c_fill, e_l, e_r, t_cyl, t_dome_f, t_out, t_arc, w_line)

        tower_flexed = always_redraw(build_flexed_tower)

        # Clean deflection ticks stopping cleanly BELOW x_max = 80.76 mm label
        tank_apex_y = y_col_top + tank_cyl_h + tank_r   # 2.03
        y_arrow = 2.38
        ref_undef = DashedLine(
            [x_t, tank_apex_y + 0.06, 0.0],
            [x_t, y_arrow + 0.10, 0.0],
            color=DIM, stroke_width=1.8, dash_length=0.07,
        )
        ref_def = DashedLine(
            [x_t + delta_max, tank_apex_y + 0.06, 0.0],
            [x_t + delta_max, y_arrow + 0.10, 0.0],
            color=CYAN, stroke_width=1.8, dash_length=0.07,
        )
        defl_arrow = DoubleArrow(
            [x_t, y_arrow, 0.0],
            [x_t + delta_max, y_arrow, 0.0],
            color=CYAN, tip_length=0.12, stroke_width=2.6, buff=0.0,
        )
        defl_lbl = MathTex(r"x_{\max} = 80.76\text{ mm}", font_size=34, color=CYAN).move_to(
            [x_t + delta_max / 2.0 + 0.15, 2.86, 0.0]
        )
        defl_callout = VGroup(ref_undef, ref_def, defl_arrow, defl_lbl)

        # Base overturning moment arc & clean >= 34pt label
        moment_arc = CurvedArrow(
            [x_t - 0.72, y_ground + 0.34, 0.0],
            [x_t + 0.78, y_ground + 0.34, 0.0],
            radius=-0.92,
            color=AMBER,
            stroke_width=3.2,
            tip_length=0.18,
        ).set_z_index(3)
        moment_lbl = MathTex(
            r"M_{b,\max} = 11,080\text{ kN}\cdot\text{m}",
            font_size=34,
            color=AMBER,
        ).move_to([x_t + 0.25, -3.12, 0.0])
        base_moment_group = VGroup(moment_arc, moment_lbl)

        # ==================================================================
        # 4. RIGHT PANEL: Borderless Stress & Safety Verification (>= 34pt)
        # ==================================================================
        x_r = 2.75

        eq_shear = MathTex(
            r"V_{\max} = k\,x_{\max} = 316.57\text{ kN}",
            font_size=38,
            color=CYAN,
        ).move_to([x_r, 2.26, 0.0])

        eq_moment = MathTex(
            r"M_{b,\max} = V_{\max}\,l = 11,080\text{ kN}\cdot\text{m}",
            font_size=38,
            color=AMBER,
        ).move_to([x_r, 1.32, 0.0])

        eq_stress = MathTex(
            r"\sigma_{\max} = \frac{M_{b,\max}\,c}{I} = \mathbf{8.31\text{ MPa}}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([x_r, 0.18, 0.0])

        eq_check = MathTex(
            r"\sigma_{\max} = 8.31\text{ MPa}", r"\le", r"\sigma_{\text{allow}} = 12.0\text{ MPa}",
            font_size=36,
        ).move_to([x_r, -0.96, 0.0])
        eq_check[0].set_color(PASS_GREEN)
        eq_check[1].set_color(TEXT_WHITE)
        eq_check[2].set_color(SLATE)

        eq_fs = MathTex(
            r"\mathbf{FS} = \frac{12.0}{8.31} = \mathbf{1.44}",
            r"\quad",
            r"\checkmark\;\textbf{Safe}",
            font_size=46,
        ).move_to([x_r, -2.26, 0.0])
        eq_fs[0].set_color(PASS_GREEN)
        eq_fs[2].set_color(PASS_GREEN)

        fs_frame = SurroundingRectangle(
            eq_fs, color=PASS_GREEN, buff=0.24, corner_radius=0.14, stroke_width=3.0
        )

        # ==================================================================
        # 5. CHOREOGRAPHY & EXACT PRESENTER CUEPOINTS (3.6, 7.8, 11.8)
        # ==================================================================
        # --- CUEPOINT 0 (0.0s -> 3.6s): Dynamic Deflection, Shear & Moment ---
        self.play(
            FadeIn(title, shift=DOWN * 0.12),
            FadeIn(divider),
            FadeIn(ground_group, ghost_group),
            FadeIn(tower_flexed),
            run_time=0.9,
        )
        self.play(
            defl_tracker.animate.set_value(delta_max),
            run_time=1.3,
            rate_func=ease_out_cubic,
        )
        self.play(
            Create(defl_callout),
            Write(eq_shear),
            run_time=1.0,
        )
        self.wait(0.4)  # Exact Cuepoint 0 = 3.6s

        # --- CUEPOINT 1 (3.6s -> 7.8s): Overturning Moment & Bending Stress ---
        self.play(
            Create(base_moment_group),
            Write(eq_moment),
            run_time=1.5,
        )
        self.play(
            Write(eq_stress),
            run_time=1.4,
        )
        self.wait(1.3)  # Exact Cuepoint 1 = 7.8s

        # --- CUEPOINT 2 (7.8s -> 11.8s): Allowable Check & FS Certification ---
        self.play(
            Write(eq_check),
            run_time=1.3,
        )
        self.play(
            Write(eq_fs),
            Create(fs_frame),
            run_time=1.4,
        )
        self.play(
            VGroup(eq_fs, fs_frame).animate.scale(1.03),
            rate_func=there_and_back,
            run_time=0.6,
        )
        self.wait(0.7)  # Exact Cuepoint 2 = 11.8s

        # Settling buffer (11.8s -> 12.5s)
        self.wait(0.7)
