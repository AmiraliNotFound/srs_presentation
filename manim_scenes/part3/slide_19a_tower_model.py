"""
SLIDE-19A: MunicipalTowerModelScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 3 (Design Resolution & Applications)
Allocated Time: 60 s

3Blue1Brown Fullscreen Aesthetic:
  - 100% borderless pure #000000 canvas (zero placeholder cards or badges)
  - <= 5 English words simultaneously on screen (Strict 10-Word Rule)
  - 65" TV readability: main eqs >= 38-46pt, labels >= 34pt
  - Seamless dome-on-cylinder tank (zero alpha overlap band)
  - Exact Rayleigh 33/140 effective mass & cantilever stiffness k = 3EI/l^3
  - 3 Presenter-Paced Stops (Cuepoints: 3.6, 7.6, 11.4)
"""

from manim import *
from manim.utils.rate_functions import ease_out_cubic
import numpy as np


class MunicipalTowerModelScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        SLATE       = ManimColor("#B0B8C4")   # Shaft geometry, ticks, neutral labels
        DIM         = ManimColor("#475569")   # Subtle vertical divider & hatching
        CYAN        = ManimColor("#58C4DD")   # Stiffness k, length l, natural period
        AMBER       = ManimColor("#FFB703")   # Mass M, Rayleigh M_eff
        UT_BLUE     = ManimColor("#0097F1")   # Tank fill & highlight box
        TEXT_WHITE  = ManimColor("#FFFFFF")
        WALL_STROKE = ManimColor("#3B4D63")
        COL_FILL    = ManimColor("#141E2C")

        # ------------------------------------------------------------------
        # 2. Floating Minimalist Title & Subtle Vertical Divider (Rule 1)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Municipal Tower Model}",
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
        # 3. LEFT PANEL: Physical Water Tower Schematic (Center x = -3.70)
        # ==================================================================
        x_t = -3.70
        y_ground = -2.62
        y_col_top = 0.48
        col_w = 0.78
        col_h = y_col_top - y_ground

        # Ground baseline & foundation hatches (clean borderless style)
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

        # Hollow reinforced-concrete pedestal shaft (inner void walls dashed)
        col_body = Rectangle(
            width=col_w,
            height=col_h,
            color=SLATE,
            stroke_width=2.6,
            fill_color=COL_FILL,
            fill_opacity=1.0,
        ).move_to([x_t, (y_ground + y_col_top) / 2.0, 0.0])

        col_inner_l = DashedLine(
            [x_t - 0.23, y_ground + 0.05, 0.0],
            [x_t - 0.23, y_col_top - 0.05, 0.0],
            color=DIM,
            stroke_width=1.8,
            dash_length=0.10,
        )
        col_inner_r = DashedLine(
            [x_t + 0.23, y_ground + 0.05, 0.0],
            [x_t + 0.23, y_col_top - 0.05, 0.0],
            color=DIM,
            stroke_width=1.8,
            dash_length=0.10,
        )
        column_group = VGroup(col_body, col_inner_l, col_inner_r)

        # Height dimension l = 35.0 m cleanly on left inside frame margin
        dim_line = DoubleArrow(
            [x_t - 0.92, y_ground, 0.0],
            [x_t - 0.92, y_col_top, 0.0],
            color=CYAN,
            tip_length=0.18,
            stroke_width=2.8,
            buff=0.0,
        )
        dim_label = MathTex(r"l = 35.0\text{ m}", font_size=34, color=CYAN).next_to(
            dim_line, LEFT, buff=0.14
        )
        dim_group = VGroup(dim_line, dim_label)

        # Column distributed self-mass indicator cleanly right of column
        m_col_lbl = MathTex(r"m_{\text{col}} = 198\text{ t}", font_size=34, color=SLATE).move_to(
            [x_t + 1.38, -1.10, 0.0]
        )

        # Flush seamless Water Tank (cylinder bottom at y_col_top, dome tangent at y_cyl_top -> zero alpha overlap)
        tank_w = 2.10
        tank_cyl_h = 0.72
        y_cyl_top = y_col_top + tank_cyl_h   # 1.20
        tank_r = tank_w / 2.0                # 1.05

        tank_cyl = Rectangle(
            width=tank_w,
            height=tank_cyl_h,
            stroke_width=0.0,
            fill_color=UT_BLUE,
            fill_opacity=0.68,
        ).move_to([x_t, y_col_top + tank_cyl_h / 2.0, 0.0])

        tank_dome_fill = Sector(
            radius=tank_r,
            start_angle=0.0,
            angle=PI,
            stroke_width=0.0,
            fill_color=UT_BLUE,
            fill_opacity=0.68,
        ).shift([x_t, y_cyl_top, 0.0])

        # Clean outer perimeter & subtle water surface line
        tank_outline = VMobject().set_points_as_corners([
            [x_t - tank_r, y_cyl_top, 0.0],
            [x_t - tank_r, y_col_top, 0.0],
            [x_t + tank_r, y_col_top, 0.0],
            [x_t + tank_r, y_cyl_top, 0.0],
        ]).set_color(SLATE).set_stroke(width=2.8)
        tank_dome_arc = Arc(
            radius=tank_r,
            start_angle=0.0,
            angle=PI,
            color=SLATE,
            stroke_width=2.8,
        ).shift([x_t, y_cyl_top, 0.0])
        water_line = DashedLine(
            [x_t - tank_r + 0.14, y_col_top + 0.46, 0.0],
            [x_t + tank_r - 0.14, y_col_top + 0.46, 0.0],
            color=TEXT_WHITE,
            stroke_width=2.0,
            stroke_opacity=0.75,
        )
        tank_group = VGroup(tank_cyl, tank_dome_fill, tank_outline, tank_dome_arc, water_line)

        # Elevated Tank Mass Callout cleanly above dome apex (y_cyl_top + tank_r = 2.25)
        tank_mass_lbl = MathTex(r"M = 265\text{ t}", font_size=36, color=AMBER).move_to(
            [x_t, 2.74, 0.0]
        )
        tank_mass_arr = Arrow(
            [x_t, 2.48, 0.0],
            [x_t, 2.26, 0.0],
            color=AMBER,
            stroke_width=3.2,
            tip_length=0.14,
            buff=0.0,
        )
        mass_callout = VGroup(tank_mass_lbl, tank_mass_arr)

        # ==================================================================
        # 4. RIGHT PANEL: Borderless Derivations (>= 34-46pt)
        # ==================================================================
        x_r = 2.85

        eq_geom = MathTex(
            r"D_o = 2.80\text{ m},\;\; D_i = 2.20\text{ m},\;\; E = 30\text{ GPa}",
            font_size=34,
            color=SLATE,
        ).move_to([x_r, 2.52, 0.0])

        eq_inertia = MathTex(
            r"I = \frac{\pi}{64}\!\left(D_o^4 - D_i^4\right) = 1.8673\text{ m}^4",
            font_size=38,
            color=TEXT_WHITE,
        ).move_to([x_r, 1.62, 0.0])

        eq_stiffness = MathTex(
            r"k = \frac{3EI}{l^3} = 3,919.7\text{ kN/m}",
            font_size=40,
            color=CYAN,
        ).move_to([x_r, 0.60, 0.0])

        eq_mass = MathTex(
            r"M_{\text{eff}} = M + \frac{33}{140}\,m_{\text{col}} = 311,653\text{ kg}",
            font_size=40,
            color=AMBER,
        ).move_to([x_r, -0.38, 0.0])

        eq_omega = MathTex(
            r"\omega_n = \sqrt{\frac{k}{M_{\text{eff}}}} = 3.546\text{ rad/s}",
            font_size=38,
            color=TEXT_WHITE,
        ).move_to([x_r, -1.36, 0.0])

        eq_period = MathTex(
            r"\tau_n = \frac{2\pi}{\omega_n} = 1.7717\text{ s}",
            font_size=44,
            color=CYAN,
        ).move_to([x_r, -2.58, 0.0])

        period_frame = SurroundingRectangle(
            eq_period, color=UT_BLUE, buff=0.20, corner_radius=0.14, stroke_width=2.8
        )

        # ==================================================================
        # 5. TIMELINE & EXACT PRESENTER CUEPOINTS (3.6, 7.6, 11.4)
        # ==================================================================
        # --- CUEPOINT 0 (0.0s -> 3.6s): Tower Geometry & Section Inertia ---
        self.play(
            FadeIn(title, shift=DOWN * 0.12),
            FadeIn(divider),
            FadeIn(ground_group),
            Create(column_group),
            FadeIn(tank_group),
            run_time=1.3,
            rate_func=ease_out_cubic,
        )
        self.play(
            Create(dim_group),
            FadeIn(mass_callout),
            FadeIn(m_col_lbl),
            FadeIn(eq_geom),
            Write(eq_inertia),
            run_time=1.5,
        )
        self.wait(0.8)  # Exact Cuepoint 0 = 3.6s

        # --- CUEPOINT 1 (3.6s -> 7.6s): Stiffness & Rayleigh Modal Mass ---
        self.play(
            Write(eq_stiffness),
            col_body.animate.set_stroke(color=CYAN, width=3.4),
            run_time=1.4,
        )
        self.play(
            Write(eq_mass),
            col_body.animate.set_stroke(color=SLATE, width=2.6),
            tank_dome_arc.animate.set_stroke(color=AMBER, width=3.4),
            tank_outline.animate.set_stroke(color=AMBER, width=3.4),
            run_time=1.6,
        )
        self.wait(1.0)  # Exact Cuepoint 1 = 7.6s

        # --- CUEPOINT 2 (7.6s -> 11.4s): Fundamental Frequency & Period ---
        self.play(
            tank_dome_arc.animate.set_stroke(color=SLATE, width=2.8),
            tank_outline.animate.set_stroke(color=SLATE, width=2.8),
            Write(eq_omega),
            run_time=1.2,
        )
        self.play(
            Write(eq_period),
            Create(period_frame),
            run_time=1.4,
        )
        self.wait(1.2)  # Exact Cuepoint 2 = 11.4s

        # Settling buffer (11.4s -> 12.1s)
        self.wait(0.7)
