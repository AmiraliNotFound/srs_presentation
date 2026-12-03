"""
SLIDE-03C: StaticsFailureScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 1 (Physical Intuition & Modeling)

Visual Side-by-Side Comparison (Option 1 — Zero Text Clipping / Minimal Words):
  - Step 0 (0.0s -> 2.0s): "Why Statics Fails" + Left (Static) spring-mass settles
    gently to delta_st = F_0/k with 1-unit strain energy bar U_st.
  - Step 1 (2.0s -> 6.0s): Right (Dynamic Shock) spring-mass receives identical F_0
    suddenly, overshoots past delta_st down to 2*delta_st via inertial lag while
    its energy bar grows quadratically (U ~ x^2).
  - Step 2 (6.0s -> 11.0s): 4-block energy subdivision reveals U_dyn = 4 * U_st
    alongside crisp summary relation x_max = 2*delta_st => U_dyn = 4*U_st.
"""

from manim import *
import numpy as np


def make_vertical_spring(x_pos, y_top, y_bot, coils=6, width=0.34, color=WHITE, stroke_width=2.5):
    """Creates a crisp vertical zigzag spring between y_top and y_bot."""
    lead = 0.16
    y0 = y_top - lead
    y1 = y_bot + lead
    pts = [[x_pos, y_top, 0], [x_pos, y0, 0]]
    n_pts = coils * 2
    for i in range(n_pts):
        frac = (i + 0.5) / n_pts
        y = y0 + frac * (y1 - y0)
        side = 1 if i % 2 == 0 else -1
        pts.append([x_pos + side * (width / 2.0), y, 0])
    pts.extend([[x_pos, y1, 0], [x_pos, y_bot, 0]])
    return VMobject().set_points_as_corners(pts).set_color(color).set_stroke(width=stroke_width)


def make_ceiling(x_center, y_ceil, half_w=0.85, color=ManimColor("#475569")):
    """Creates a clean rigid ceiling support with hatch ticks."""
    bar = Line([x_center - half_w, y_ceil, 0], [x_center + half_w, y_ceil, 0], color=color, stroke_width=2.6)
    hatches = VGroup(*[
        Line([x, y_ceil, 0], [x + 0.12, y_ceil + 0.14, 0], color=color, stroke_width=1.4)
        for x in np.linspace(x_center - half_w + 0.08, x_center + half_w - 0.12, 7)
    ])
    return VGroup(bar, hatches)


class StaticsFailureScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & Color Palette Invariants (Pure Black & UT Blue)
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        TEHRAN_BLUE = ManimColor("#0097F1")
        FORCE_GOLD  = ManimColor("#F7CA3B")
        DANGER_RED  = ManimColor("#FF644E")
        SPRING_CYAN = ManimColor("#58C4DD")
        TEXT_WHITE  = ManimColor("#FFFFFF")
        TEXT_MUTED  = ManimColor("#94A3B8")
        WALL_COL    = ManimColor("#475569")
        CARD_BG     = ManimColor("#080D1A")
        BORDER_DIM  = ManimColor("#1E293B")

        # ------------------------------------------------------------------
        # 2. Title & Column Headers (Minimalist 6 Words Total)
        # ------------------------------------------------------------------
        main_title = Tex(
            r"\textbf{Why Statics Fails}",
            font_size=48,
            color=TEXT_WHITE,
        ).move_to([0, 3.28, 0])

        x_s_left, x_b_left = -4.35, -2.45
        x_s_right, x_b_right = 2.45, 4.35

        lbl_static_hdr = Tex(
            r"\textbf{Static}",
            font_size=32,
            color=FORCE_GOLD,
        ).move_to([(x_s_left + x_b_left) / 2.0, 2.30, 0])

        lbl_dyn_hdr = Tex(
            r"\textbf{Dynamic Shock}",
            font_size=32,
            color=DANGER_RED,
        ).move_to([(x_s_right + x_b_right) / 2.0, 2.30, 0])

        # Vertical subtle divider between Static and Dynamic halves
        center_sep = DashedLine(
            [0, -1.75, 0], [0, 2.45, 0],
            dash_length=0.12,
            color=BORDER_DIM,
            stroke_width=1.4,
        )

        # ------------------------------------------------------------------
        # 3. Geometry Constants for Springs, Masses & Energy Bars
        # ------------------------------------------------------------------
        y_ceil = 1.65
        m_w, m_h = 1.08, 0.50
        y_center_0 = 0.42
        delta_st = 0.72
        y_center_st = y_center_0 - delta_st         # -0.30
        y_center_dyn = y_center_0 - 2.0 * delta_st  # -1.02

        y_bar_bot = -1.32
        bar_w = 0.64
        unit_h = 0.56                               # 4 * 0.56 = 2.24 (top at +0.92)

        # Rigid ceilings
        ceil_left = make_ceiling(x_s_left, y_ceil, color=WALL_COL)
        ceil_right = make_ceiling(x_s_right, y_ceil, color=WALL_COL)

        # Reference deflection lines
        ref_0_left = DashedLine(
            [x_s_left - 0.85, y_center_0, 0], [x_s_left + 0.85, y_center_0, 0],
            dash_length=0.07, color=BORDER_DIM, stroke_width=1.3,
        )
        ref_st_left = DashedLine(
            [x_s_left - 0.90, y_center_st, 0], [x_s_left + 0.90, y_center_st, 0],
            dash_length=0.08, color=FORCE_GOLD, stroke_width=1.8,
        )
        lbl_delta_st = MathTex(
            r"\delta_{\text{st}}",
            font_size=30,
            color=FORCE_GOLD,
        ).next_to(ref_st_left, LEFT, buff=0.14)

        ref_st_right = DashedLine(
            [x_s_right - 0.90, y_center_st, 0], [x_s_right + 0.90, y_center_st, 0],
            dash_length=0.08, color=FORCE_GOLD, stroke_width=1.6, stroke_opacity=0.65,
        )
        ref_dyn_right = DashedLine(
            [x_s_right - 0.90, y_center_dyn, 0], [x_s_right + 0.90, y_center_dyn, 0],
            dash_length=0.08, color=DANGER_RED, stroke_width=2.0,
        )
        lbl_delta_dyn = MathTex(
            r"2\,\delta_{\text{st}}",
            font_size=30,
            color=DANGER_RED,
        ).next_to(ref_dyn_right, LEFT, buff=0.14)

        # ------------------------------------------------------------------
        # 4. Left Side: Static Compression Tracker & Energy Bar
        # ------------------------------------------------------------------
        u_left = ValueTracker(0.0)  # 0 -> 1.0 (displacement = u * delta_st)

        def build_left_rig():
            u = u_left.get_value()
            yc = y_center_0 - u * delta_st
            spring = make_vertical_spring(x_s_left, y_ceil, yc + m_h / 2.0, color=SPRING_CYAN, stroke_width=2.6)
            box = RoundedRectangle(
                width=m_w, height=m_h, corner_radius=0.08,
                stroke_color=FORCE_GOLD, stroke_width=2.6,
                fill_color=CARD_BG, fill_opacity=0.95,
            ).move_to([x_s_left, yc, 0])
            lbl_m = MathTex(r"m", font_size=26, color=TEXT_WHITE).move_to(box)
            f_arrow = Arrow(
                start=[x_s_left, yc - m_h / 2.0, 0],
                end=[x_s_left, yc - m_h / 2.0 - 0.48, 0],
                buff=0, color=FORCE_GOLD, stroke_width=3.0, tip_length=0.14,
            )
            f_lbl = MathTex(r"F_0", font_size=26, color=FORCE_GOLD).next_to(f_arrow, RIGHT, buff=0.10)
            return VGroup(spring, box, lbl_m, f_arrow, f_lbl)

        def build_left_bar():
            u = u_left.get_value()
            h = max(0.02, (u * u) * unit_h)
            base = Line([x_b_left - 0.50, y_bar_bot, 0], [x_b_left + 0.50, y_bar_bot, 0], color=WALL_COL, stroke_width=2.0)
            rect = Rectangle(
                width=bar_w, height=h,
                stroke_color=FORCE_GOLD, stroke_width=2.2,
                fill_color=FORCE_GOLD, fill_opacity=0.35,
            ).move_to([x_b_left, y_bar_bot + h / 2.0, 0])
            return VGroup(base, rect)

        init_left_rig = build_left_rig()
        init_left_bar = build_left_bar()
        left_rig = always_redraw(build_left_rig)
        left_bar = always_redraw(build_left_bar)
        lbl_u_st = MathTex(r"U_{\text{st}}", font_size=30, color=FORCE_GOLD).move_to(
            [x_b_left, y_bar_bot + unit_h + 0.28, 0]
        )

        # ------------------------------------------------------------------
        # 5. Right Side: Dynamic Shock Tracker & Quadratic Energy Bar
        # ------------------------------------------------------------------
        theta_right = ValueTracker(0.0)  # 0 -> pi, displacement = delta_st * (1 - cos(theta))

        def build_right_rig():
            th = theta_right.get_value()
            ratio = 1.0 - np.cos(th)  # 0 -> 2.0
            yc = y_center_0 - ratio * delta_st
            col = interpolate_color(SPRING_CYAN, DANGER_RED, min(1.0, max(0.0, (ratio - 0.6) / 1.4)))
            spring = make_vertical_spring(x_s_right, y_ceil, yc + m_h / 2.0, color=col, stroke_width=2.6)
            box = RoundedRectangle(
                width=m_w, height=m_h, corner_radius=0.08,
                stroke_color=DANGER_RED, stroke_width=2.6,
                fill_color=CARD_BG, fill_opacity=0.95,
            ).move_to([x_s_right, yc, 0])
            lbl_m = MathTex(r"m", font_size=26, color=TEXT_WHITE).move_to(box)
            f_arrow = Arrow(
                start=[x_s_right, yc - m_h / 2.0, 0],
                end=[x_s_right, yc - m_h / 2.0 - 0.48, 0],
                buff=0, color=DANGER_RED, stroke_width=3.2, tip_length=0.14,
            )
            f_lbl = MathTex(r"F_0", font_size=26, color=DANGER_RED).next_to(f_arrow, RIGHT, buff=0.10)
            return VGroup(spring, box, lbl_m, f_arrow, f_lbl)

        def build_right_bar():
            th = theta_right.get_value()
            ratio = 1.0 - np.cos(th)  # 0 -> 2.0
            h = max(0.02, (ratio * ratio) * unit_h)  # U ~ x^2 -> 4 * unit_h at ratio=2
            base = Line([x_b_right - 0.50, y_bar_bot, 0], [x_b_right + 0.50, y_bar_bot, 0], color=WALL_COL, stroke_width=2.0)
            rect = Rectangle(
                width=bar_w, height=h,
                stroke_color=DANGER_RED, stroke_width=2.4,
                fill_color=DANGER_RED, fill_opacity=0.36,
            ).move_to([x_b_right, y_bar_bot + h / 2.0, 0])
            return VGroup(base, rect)

        init_right_rig = build_right_rig()
        init_right_bar = build_right_bar()
        right_rig = always_redraw(build_right_rig)
        right_bar = always_redraw(build_right_bar)

        # 4-block subdivision lines inside the right energy bar (Step 2 reveal)
        bar_ticks = VGroup(*[
            Line(
                [x_b_right - bar_w / 2.0, y_bar_bot + k * unit_h, 0],
                [x_b_right + bar_w / 2.0, y_bar_bot + k * unit_h, 0],
                color=DANGER_RED, stroke_width=1.4, stroke_opacity=0.75,
            )
            for k in (1, 2, 3)
        ])
        lbl_u_dyn = MathTex(r"4\,U_{\text{st}}", font_size=32, color=DANGER_RED).move_to(
            [x_b_right, y_bar_bot + 4.0 * unit_h + 0.30, 0]
        )

        # ------------------------------------------------------------------
        # 6. Bottom Summary Equation (Safe Margins, Zero Clipping)
        # ------------------------------------------------------------------
        summary_eq = MathTex(
            r"x_{\max} = 2\,\delta_{\text{st}}",
            r"\quad \implies \quad",
            r"U_{\text{dyn}} = \tfrac{1}{2}k\left(2\,\delta_{\text{st}}\right)^2 = 4\,U_{\text{st}}",
            font_size=40,
        ).move_to([0, -2.72, 0])
        summary_eq[0].set_color(FORCE_GOLD)
        summary_eq[1].set_color(TEXT_MUTED)
        summary_eq[2].set_color(DANGER_RED)

        # ------------------------------------------------------------------
        # 7. Step-Controlled Timeline (Cuepoints: 2.0, 6.0, 11.0)
        # ------------------------------------------------------------------
        # Step 0 (0.0s -> 2.20s, paused cleanly at 2.0s): Static Baseline
        self.play(
            Write(main_title),
            FadeIn(lbl_static_hdr, shift=DOWN * 0.12),
            FadeIn(ceil_left),
            FadeIn(ref_0_left),
            FadeIn(init_left_rig),
            FadeIn(init_left_bar),
            run_time=0.7,
        )
        self.remove(init_left_rig, init_left_bar)
        self.add(left_rig, left_bar)
        self.play(
            u_left.animate.set_value(1.0),
            Create(ref_st_left),
            FadeIn(lbl_delta_st),
            run_time=0.8,
        )
        self.play(FadeIn(lbl_u_st, shift=UP * 0.1), run_time=0.25)
        self.wait(0.45)  # 2.20s cumulative

        # Step 1 (2.20s -> 6.20s, paused cleanly at 6.0s): Dynamic Inertial Lag
        self.play(
            FadeIn(center_sep),
            FadeIn(lbl_dyn_hdr, shift=DOWN * 0.12),
            FadeIn(ceil_right),
            Create(ref_st_right),
            FadeIn(init_right_rig),
            FadeIn(init_right_bar),
            run_time=0.7,
        )
        self.remove(init_right_rig, init_right_bar)
        self.add(right_rig, right_bar)
        self.play(
            theta_right.animate.set_value(np.pi),
            run_time=1.8,
            rate_func=smooth,
        )
        self.play(
            Create(ref_dyn_right),
            FadeIn(lbl_delta_dyn, shift=LEFT * 0.1),
            run_time=0.5,
        )
        self.wait(1.0)  # 6.20s cumulative

        # Step 2 (6.20s -> 11.60s, paused cleanly at 11.0s): Quadrupled Strain Energy
        self.play(
            Create(bar_ticks),
            FadeIn(lbl_u_dyn, shift=UP * 0.12),
            run_time=0.8,
        )
        self.play(Write(summary_eq), run_time=1.2)
        self.play(lbl_u_dyn.animate.scale(1.12), run_time=0.3)
        self.play(lbl_u_dyn.animate.scale(1 / 1.12), run_time=0.3)
        self.wait(2.8)  # 11.60s cumulative (0.6s tail after Cuepoint 2 = 11.0s)
