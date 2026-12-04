"""
SLIDE-17: CraneSeismicScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 3 (Design Resolution & Applications)
Allocated Time: 150 s

Curriculum-Aligned Replacement (Undamped SDOF + Piecewise Design SRS):
  Source: seismic_derailment_analysis_of_an_undamped_overhead_crane.md
  - Undamped (zeta = 0) SDOF crane suspension model with +x upward convention
  - Dynamic contact reaction: N(t) = mg + k(x - y_v) = m(g + x_ddot_abs(t))
  - Universal threshold: N_min = m(g - S_a(tau_n)) > 0 <=> S_a(tau_n) < 1.0g
  - Closed-form Undamped Design SRS:
      S_a(tau_n) = 1.30g (tau_n <= 0.40s), 0.52g / tau_n (tau_n > 0.40s)
  - Flexible case verification (m = 2500 kg, tau_n = 2.0s, k = 24.67 kN/m):
      S_a(2.0s) = 0.26g < 1.0g  =>  N_min = 0.74 mg = 18.15 kN > 0 (Safe)

3 Presenter-Paced Stops (Pure #000000 3Blue1Brown Aesthetic):
  - Cuepoint 0 (0.0s -> 4.2s):  Unilateral Contact Balance & N(t) = m(g + x_ddot_abs)
  - Cuepoint 1 (4.2s -> 9.8s):  Lift-Off & Mass-Independent Criterion S_a(tau_n) < 1.0g
  - Cuepoint 2 (9.8s -> 16.0s): Undamped Design SRS & Safe Verification at tau_n = 2.0s
"""

from manim import *
from manim.utils.rate_functions import ease_out_cubic, ease_in_out_sine
import numpy as np


class CraneSeismicScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        SLATE       = ManimColor("#B0B8C4")   # Rail, wheel, axes, neutral symbols
        DIM         = ManimColor("#475569")   # Subtle vertical divider & ground ticks
        AMBER       = ManimColor("#FFB703")   # Trolley mass m, gravity mg, +x, tau_crit
        CYAN        = ManimColor("#58C4DD")   # Spring k, reaction N(t), SRS curve
        RED_SHOCK   = ManimColor("#FF644E")   # Seismic motion y_v, lift-off, S_a >= 1.0g
        GREEN_PASS  = ManimColor("#83C167")   # Seated safe contact, N_min > 0
        UT_BLUE     = ManimColor("#0097F1")   # Highlight boxes & wheel hub
        TEXT_WHITE  = ManimColor("#FFFFFF")
        RAIL_FILL   = ManimColor("#141E2C")

        # ------------------------------------------------------------------
        # 2. Floating Minimalist Title & Subtle Vertical Divider (Rule 1)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Overhead Crane Derailment}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.48, 0.0])

        divider = DashedLine(
            [-0.90, 2.85, 0.0],
            [-0.90, -3.20, 0.0],
            color=DIM,
            stroke_width=1.6,
            stroke_opacity=0.45,
            dash_length=0.10,
        )

        # ==================================================================
        # 3. LEFT PANEL: Undamped Suspension + Unbolted Wheel-Rail Model
        # ==================================================================
        x_c = -4.25
        y_ground = -2.55
        y_contact = -1.21
        r_wheel = 0.54
        y_w0 = y_contact + r_wheel   # -0.67

        # Ground baseline & structural hatches (no opaque bedrock box)
        ground_line = Line(
            [x_c - 1.55, y_ground, 0.0],
            [x_c + 1.55, y_ground, 0.0],
            color=SLATE,
            stroke_width=2.8,
        )
        ground_hatches = VGroup(*[
            Line([x, y_ground, 0.0], [x - 0.16, y_ground - 0.20, 0.0], color=DIM, stroke_width=1.6)
            for x in np.linspace(x_c - 1.35, x_c + 1.35, 10)
        ])
        ground_group = VGroup(ground_line, ground_hatches)

        # Support pier & ASCE crane rail cross-section (top surface cleanly at y_contact)
        support_pier = Rectangle(
            width=0.92, height=0.60,
            color=SLATE, stroke_width=2.0,
            fill_color=RAIL_FILL, fill_opacity=1.0,
        ).move_to([x_c, y_ground + 0.30, 0.0])

        rail_base = RoundedRectangle(
            corner_radius=0.04, width=1.80, height=0.16,
            color=SLATE, stroke_width=2.0,
            fill_color=RAIL_FILL, fill_opacity=1.0,
        ).move_to([x_c, -1.87, 0.0])

        rail_web = Rectangle(
            width=0.38, height=0.32,
            color=SLATE, stroke_width=2.0,
            fill_color=RAIL_FILL, fill_opacity=1.0,
        ).move_to([x_c, -1.63, 0.0])

        rail_head = RoundedRectangle(
            corner_radius=0.06, width=1.42, height=0.26,
            color=SLATE, stroke_width=2.4,
            fill_color=ManimColor("#1E2A3B"), fill_opacity=1.0,
        ).move_to([x_c, -1.34, 0.0])

        rail_group = VGroup(support_pier, rail_base, rail_web, rail_head)

        # Wheel assembly (tread cleanly tangent to y_contact, behind-rail flange rim)
        wheel_flange_bg = Circle(
            radius=r_wheel + 0.10,
            color=DIM,
            stroke_width=1.6,
            stroke_opacity=0.65,
            fill_opacity=0.0,
        ).move_to([x_c, y_w0, 0.0]).set_z_index(0)

        wheel_tread = Circle(
            radius=r_wheel,
            color=SLATE,
            stroke_width=3.0,
            fill_color=ManimColor("#0F172A"),
            fill_opacity=0.98,
        ).move_to([x_c, y_w0, 0.0]).set_z_index(2)

        wheel_rim = Circle(
            radius=0.39,
            color=DIM,
            stroke_width=1.5,
        ).move_to([x_c, y_w0, 0.0]).set_z_index(2)

        spoke1 = Line(
            [x_c - 0.27, y_w0 - 0.27, 0.0],
            [x_c + 0.27, y_w0 + 0.27, 0.0],
            color=SLATE, stroke_width=1.4,
        ).set_z_index(2)
        spoke2 = Line(
            [x_c - 0.27, y_w0 + 0.27, 0.0],
            [x_c + 0.27, y_w0 - 0.27, 0.0],
            color=SLATE, stroke_width=1.4,
        ).set_z_index(2)
        wheel_hub = Circle(
            radius=0.17,
            color=UT_BLUE, stroke_width=2.2,
            fill_color=RAIL_FILL, fill_opacity=1.0,
        ).move_to([x_c, y_w0, 0.0]).set_z_index(3)
        axle_pin = Dot([x_c, y_w0, 0.0], radius=0.07, color=AMBER).set_z_index(4)

        # Axle suspension yoke & vertical coil spring k (between wheel and trolley mass)
        y_yoke = 0.04
        y_spr_top = 1.04
        yoke_l = Line([x_c, y_w0, 0.0], [x_c - 0.24, y_yoke, 0.0], color=SLATE, stroke_width=2.8).set_z_index(2)
        yoke_r = Line([x_c, y_w0, 0.0], [x_c + 0.24, y_yoke, 0.0], color=SLATE, stroke_width=2.8).set_z_index(2)
        yoke_bar = Line([x_c - 0.30, y_yoke, 0.0], [x_c + 0.30, y_yoke, 0.0], color=SLATE, stroke_width=3.2).set_z_index(2)

        # Helical coil spring path (6 turns)
        n_turns = 6
        spr_pts = [[x_c, y_yoke, 0.0], [x_c, y_yoke + 0.10, 0.0]]
        y_coil_0 = y_yoke + 0.10
        y_coil_1 = y_spr_top - 0.10
        for i in range(n_turns * 2 + 1):
            frac = i / (n_turns * 2)
            yy = y_coil_0 + frac * (y_coil_1 - y_coil_0)
            if i == 0 or i == n_turns * 2:
                xx = x_c
            else:
                xx = x_c + (0.23 if i % 2 == 1 else -0.23)
            spr_pts.append([xx, yy, 0.0])
        spr_pts.append([x_c, y_spr_top, 0.0])
        spring_k = VMobject().set_points_as_corners(spr_pts).set_color(CYAN).set_stroke(width=3.2).set_z_index(3)
        lbl_k = MathTex(r"k", font_size=36, color=CYAN).move_to([x_c + 0.56, 0.54, 0.0])

        # Flush trolley payload block seated directly on spring top y = 1.04
        mass_box = RoundedRectangle(
            corner_radius=0.14, width=2.45, height=0.84,
            color=AMBER, stroke_width=2.8,
            fill_color=ManimColor("#141B26"), fill_opacity=0.96,
        ).move_to([x_c, y_spr_top + 0.42, 0.0]).set_z_index(2)
        mass_label = MathTex(r"m = 2500\text{ kg}", font_size=34, color=AMBER).move_to(mass_box.get_center()).set_z_index(3)

        trolley_group = VGroup(
            wheel_flange_bg, wheel_tread, wheel_rim, spoke1, spoke2, wheel_hub, axle_pin,
            yoke_l, yoke_r, yoke_bar, spring_k, lbl_k, mass_box, mass_label,
        )

        # Upward +x coordinate convention indicator (clear of wheel & divider)
        x_axis_datum = DashedLine(
            [x_c + 1.38, y_spr_top + 0.42, 0.0],
            [x_c + 1.72, y_spr_top + 0.42, 0.0],
            color=DIM, stroke_width=2.0, dash_length=0.06,
        )
        arrow_x_up = Arrow(
            [x_c + 1.56, y_spr_top + 0.42, 0.0],
            [x_c + 1.56, y_spr_top + 1.18, 0.0],
            color=AMBER, stroke_width=3.4, buff=0.0, tip_length=0.16,
        )
        lbl_x_up = MathTex(r"+x", font_size=34, color=AMBER).next_to(arrow_x_up, UP, buff=0.08)
        coord_group = VGroup(x_axis_datum, arrow_x_up, lbl_x_up)

        # Unobstructed External FBD Force Vectors (zero spoke overlap, zero pill boxes)
        arrow_mg = Arrow(
            [x_c - 1.50, 1.50, 0.0],
            [x_c - 1.50, 0.35, 0.0],
            color=AMBER, stroke_width=4.2, buff=0.0, tip_length=0.20,
        )
        lbl_mg = MathTex(r"mg", font_size=36, color=AMBER).next_to(arrow_mg, LEFT, buff=0.14)
        gravity_vector = VGroup(arrow_mg, lbl_mg)

        contact_glow = Line(
            [x_c - 0.56, y_contact, 0.0],
            [x_c + 0.56, y_contact, 0.0],
            color=CYAN, stroke_width=5.5,
        ).set_z_index(4)
        arrow_n = Arrow(
            [x_c + 1.36, y_contact, 0.0],
            [x_c + 1.36, y_contact + 1.05, 0.0],
            color=CYAN, stroke_width=4.2, buff=0.0, tip_length=0.20,
        )
        lbl_n = MathTex(r"N(t)", font_size=36, color=CYAN).next_to(arrow_n, RIGHT, buff=0.14)
        normal_vector = VGroup(arrow_n, lbl_n)

        # Seismic ground waves (Stop 2 surge, Stop 3 subdued ambient quake)
        wave_origin = [x_c, -3.55, 0.0]
        arc_w1 = Arc(radius=0.38, start_angle=0.18 * PI, angle=0.64 * PI, color=RED_SHOCK, stroke_width=2.8, arc_center=wave_origin)
        arc_w2 = Arc(radius=0.64, start_angle=0.18 * PI, angle=0.64 * PI, color=RED_SHOCK, stroke_width=2.8, arc_center=wave_origin)
        arc_w3 = Arc(radius=0.90, start_angle=0.18 * PI, angle=0.64 * PI, color=RED_SHOCK, stroke_width=2.8, arc_center=wave_origin)
        arrow_seis_l = Arrow([x_c - 1.30, -3.38, 0.0], [x_c - 1.30, -2.72, 0.0], color=RED_SHOCK, stroke_width=3.8, buff=0.0, tip_length=0.18)
        arrow_seis_r = Arrow([x_c + 1.30, -3.38, 0.0], [x_c + 1.30, -2.72, 0.0], color=RED_SHOCK, stroke_width=3.8, buff=0.0, tip_length=0.18)
        lbl_yv = MathTex(r"y_v(t)", font_size=34, color=RED_SHOCK).next_to(arrow_seis_r, RIGHT, buff=0.16)
        seismic_pulse_group = VGroup(arc_w1, arc_w2, arc_w3, arrow_seis_l, arrow_seis_r, lbl_yv)

        # Stop 2 lift-off gap & N = 0
        lift_dz = 0.42
        gap_arrow = DoubleArrow(
            [x_c, y_contact, 0.0],
            [x_c, y_contact + lift_dz, 0.0],
            color=RED_SHOCK, stroke_width=3.2, buff=0.0, tip_length=0.12,
        ).set_z_index(4)
        lbl_n_zero = MathTex(r"N = 0", font_size=36, color=RED_SHOCK).move_to([x_c + 1.65, y_contact + 0.22, 0.0])
        gap_group = VGroup(gap_arrow, lbl_n_zero)

        # Stop 3 seated safe contact glow & 0.74 mg reaction arrow
        safe_glow = Line(
            [x_c - 0.58, y_contact, 0.0],
            [x_c + 0.58, y_contact, 0.0],
            color=GREEN_PASS, stroke_width=6.0,
        ).set_z_index(4)
        arrow_n_safe = Arrow(
            [x_c + 1.00, y_contact, 0.0],
            [x_c + 1.00, y_contact + 0.78, 0.0],
            color=CYAN, stroke_width=4.2, buff=0.0, tip_length=0.18,
        )
        lbl_n_safe = MathTex(r"N_{\min} = 0.74\,mg", font_size=34, color=CYAN).next_to(arrow_n_safe, RIGHT, buff=0.10)
        safe_contact_group = VGroup(safe_glow, arrow_n_safe, lbl_n_safe)

        # ==================================================================
        # 4. RIGHT PANEL: Clean 3b1b Typography & Exact Replacement Math
        # ==================================================================
        x_r = 2.95

        # --- Stop 1 Equations (0.0s -> 4.2s) ---
        tag_s1 = Tex(
            r"\textbf{Unilateral Contact}\;($\zeta = 0$)",
            font_size=34, color=CYAN,
        ).move_to([x_r, 2.52, 0.0])

        eq_stat = MathTex(
            r"k\,\delta_{\text{st}} = mg \;\implies\; N_{\text{st}} = mg",
            font_size=34, color=SLATE,
        ).move_to([x_r, 1.72, 0.0])

        eq_eom = MathTex(
            r"m\,\ddot{x}_{\text{abs}}(t) = -k\big(x(t) - y_v(t)\big)",
            font_size=38, color=TEXT_WHITE,
        ).move_to([x_r, 0.88, 0.0])

        eq_n_spring = MathTex(
            r"N(t) = mg + k\big(x(t) - y_v(t)\big)",
            font_size=38, color=SLATE,
        ).move_to([x_r, 0.02, 0.0])

        eq_nt = MathTex(
            r"N(t)", r"=", r"m\big(", r"g", r"+", r"\ddot{x}_{\text{abs}}(t)", r"\big)",
            font_size=48,
        ).move_to([x_r, -1.04, 0.0])
        eq_nt[0].set_color(CYAN)
        eq_nt[1].set_color(TEXT_WHITE)
        eq_nt[2].set_color(TEXT_WHITE)
        eq_nt[3].set_color(AMBER)
        eq_nt[4].set_color(TEXT_WHITE)
        eq_nt[5].set_color(RED_SHOCK)
        eq_nt[6].set_color(TEXT_WHITE)

        nt_frame = SurroundingRectangle(
            eq_nt, color=UT_BLUE, buff=0.22, corner_radius=0.14, stroke_width=2.6,
        )

        eq_cond = MathTex(
            r"\text{Contact} \iff N(t) > 0",
            font_size=38, color=AMBER,
        ).move_to([x_r, -2.30, 0.0])

        # --- Stop 2 Equations (4.2s -> 9.8s) ---
        eq_nmin_max = MathTex(
            r"N_{\min}", r"=", r"m\Big(", r"g", r"-", r"\max_t |\ddot{x}_{\text{abs}}(t)|", r"\Big)",
            font_size=42,
        ).move_to([x_r, 1.24, 0.0])
        eq_nmin_max[0].set_color(CYAN)
        eq_nmin_max[1].set_color(TEXT_WHITE)
        eq_nmin_max[2].set_color(TEXT_WHITE)
        eq_nmin_max[3].set_color(AMBER)
        eq_nmin_max[4].set_color(TEXT_WHITE)
        eq_nmin_max[5].set_color(RED_SHOCK)
        eq_nmin_max[6].set_color(TEXT_WHITE)

        eq_sa_def = MathTex(
            r"S_a(\tau_n)", r"\equiv", r"\max_t |\ddot{x}_{\text{abs}}(t)|",
            font_size=36,
        ).move_to([x_r, 0.24, 0.0])
        eq_sa_def[0].set_color(CYAN)
        eq_sa_def[1].set_color(SLATE)
        eq_sa_def[2].set_color(RED_SHOCK)

        eq_nmin_sa = MathTex(
            r"N_{\min}", r"=", r"m\big(", r"g", r"-", r"S_a(\tau_n)", r"\big)",
            font_size=46,
        ).move_to([x_r, -0.78, 0.0])
        eq_nmin_sa[0].set_color(CYAN)
        eq_nmin_sa[1].set_color(TEXT_WHITE)
        eq_nmin_sa[2].set_color(TEXT_WHITE)
        eq_nmin_sa[3].set_color(AMBER)
        eq_nmin_sa[4].set_color(TEXT_WHITE)
        eq_nmin_sa[5].set_color(RED_SHOCK)
        eq_nmin_sa[6].set_color(TEXT_WHITE)

        eq_thresh = MathTex(
            r"N_{\min} > 0", r"\iff", r"S_a(\tau_n) < 1.0\,g",
            font_size=46,
        ).move_to([x_r, -1.94, 0.0])
        eq_thresh[0].set_color(GREEN_PASS)
        eq_thresh[1].set_color(SLATE)
        eq_thresh[2].set_color(GREEN_PASS)

        thresh_frame = SurroundingRectangle(
            eq_thresh, color=UT_BLUE, buff=0.20, corner_radius=0.14, stroke_width=2.6,
        )

        lbl_derail = MathTex(
            r"S_a \ge 1.0\,g \;\implies\; \textbf{Derails}",
            font_size=36, color=RED_SHOCK,
        ).move_to([x_r, -2.86, 0.0])

        # --- Stop 3: Exact Undamped Design SRS & Verification (9.8s -> 16.0s) ---
        x_spec = x_r + 0.15
        lbl_srs = Tex(
            r"\textbf{Undamped Design SRS}\;($\zeta = 0$)",
            font_size=34, color=SLATE,
        ).move_to([x_spec, 2.82, 0.0])

        axes = Axes(
            x_range=[0.0, 2.35, 0.5],
            y_range=[0.0, 1.50, 0.5],
            x_length=5.30,
            y_length=3.05,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.6,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.13,
                "tip_height": 0.13,
            },
        )
        axes.shift([x_spec - 2.48 - axes.c2p(0.0, 0.0)[0], -0.84 - axes.c2p(0.0, 0.0)[1], 0.0])

        lbl_x_ax = MathTex(r"\tau_n\text{ (s)}", font_size=34, color=SLATE).next_to(
            axes.c2p(2.35, 0.0), RIGHT, buff=0.10
        )
        lbl_y_ax = MathTex(r"S_a / g", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 1.50), LEFT, buff=0.12
        )

        lbl_y0 = MathTex(r"0", font_size=34, color=SLATE).next_to(axes.c2p(0.0, 0.0), LEFT, buff=0.16)
        tick_1g = Line(axes.c2p(-0.06, 1.0), axes.c2p(0.06, 1.0), color=RED_SHOCK, stroke_width=2.6)
        lbl_1g = MathTex(r"1.0g", font_size=34, color=RED_SHOCK).next_to(axes.c2p(0.0, 1.0), LEFT, buff=0.14)
        tick_13g = Line(axes.c2p(-0.05, 1.30), axes.c2p(0.05, 1.30), color=DIM, stroke_width=2.2)
        lbl_13g = MathTex(r"1.3g", font_size=34, color=SLATE).next_to(axes.c2p(0.0, 1.30), LEFT, buff=0.14)

        x_ticks = VGroup()
        for val, col_t, s_txt in [
            (0.52, AMBER, "0.52"),
            (1.00, SLATE, "1.0"),
            (1.50, SLATE, "1.5"),
            (2.00, AMBER, "2.0"),
        ]:
            tm = Line(axes.c2p(val, -0.05), axes.c2p(val, 0.05), color=col_t, stroke_width=2.4)
            tl = MathTex(s_txt, font_size=34, color=col_t).next_to(axes.c2p(val, 0.0), DOWN, buff=0.16)
            x_ticks.add(tm, tl)

        # Exact closed-form piecewise SRS from replacement document (Sec. 6.1):
        #   Sa(tau_n) = 1.30g (tau_n <= 0.40s),  0.52g / tau_n (tau_n > 0.40s)
        #   -> Sa(0.52s) = 1.00g,  Sa(2.00s) = 0.26g identically.
        def srs_func(t):
            return 1.30 if t <= 0.40 else 0.52 / t

        t_vals = np.unique(np.concatenate([
            np.linspace(0.0, 0.40, 24),
            np.linspace(0.40, 0.52, 20),
            np.linspace(0.52, 2.28, 160),
        ]))
        srs_curve = (
            VMobject()
            .set_points_as_corners([axes.c2p(t, srs_func(t)) for t in t_vals])
            .set_color(CYAN)
            .set_stroke(width=4.2)
            .set_fill(opacity=0.0)
            .set_z_index(3)
        )

        t_danger = np.unique(np.concatenate([np.linspace(0.0, 0.40, 16), np.linspace(0.40, 0.52, 16)]))
        danger_poly = Polygon(
            axes.c2p(0.0, 0.0),
            *[axes.c2p(t, srs_func(t)) for t in t_danger],
            axes.c2p(0.52, 0.0),
            stroke_width=0.0, fill_color=RED_SHOCK, fill_opacity=0.25,
        ).set_z_index(1)

        t_safe = np.linspace(0.52, 2.28, 120)
        safe_poly = Polygon(
            axes.c2p(0.52, 0.0),
            *[axes.c2p(t, srs_func(t)) for t in t_safe],
            axes.c2p(2.28, 0.0),
            stroke_width=0.0, fill_color=GREEN_PASS, fill_opacity=0.14,
        ).set_z_index(1)

        thresh_dash = DashedLine(
            axes.c2p(0.0, 1.0), axes.c2p(2.28, 1.0),
            color=RED_SHOCK, stroke_width=2.5, dash_length=0.09,
        ).set_z_index(2)
        crit_dash = DashedLine(
            axes.c2p(0.52, 0.0), axes.c2p(0.52, 1.0),
            color=AMBER, stroke_width=2.4, dash_length=0.07,
        ).set_z_index(2)
        crit_dot = Dot(axes.c2p(0.52, 1.0), radius=0.075, color=AMBER).set_z_index(4)
        lbl_1g_line = MathTex(r"S_a = 1.0g", font_size=34, color=RED_SHOCK).next_to(
            axes.c2p(2.28, 1.0), UP, buff=0.12
        ).align_to(axes.c2p(2.28, 1.0), RIGHT)

        # Operating point at tau_n = 2.0 s -> Sa = 0.26g
        op_pt = axes.c2p(2.0, 0.26)
        proj_v = DashedLine(axes.c2p(2.0, 0.0), op_pt, color=AMBER, stroke_width=2.4).set_z_index(2)
        proj_h = DashedLine(axes.c2p(0.0, 0.26), op_pt, color=AMBER, stroke_width=2.4).set_z_index(2)
        op_dot = Dot(op_pt, radius=0.095, color=AMBER).set_z_index(5)
        op_halo = Circle(radius=0.17, color=AMBER, stroke_width=2.4).move_to(op_pt).set_z_index(4)
        lbl_op = MathTex(r"S_a = 0.26g", font_size=34, color=AMBER).move_to(axes.c2p(1.66, 0.62)).set_z_index(5)

        calc_sa = MathTex(
            r"\tau_n = 2.0\text{ s}", r"\implies", r"S_a = \frac{0.52\,g}{2.0} = 0.26\,g < 1.0\,g",
            font_size=36,
        ).move_to([x_r, -1.94, 0.0])
        calc_sa[0].set_color(AMBER)
        calc_sa[1].set_color(SLATE)
        calc_sa[2].set_color(CYAN)

        calc_nmin = MathTex(
            r"N_{\min} = 0.74\,mg = 18.15\text{ kN} > 0", r"\quad", r"\textbf{Safe}",
            font_size=38,
        ).move_to([x_r, -2.80, 0.0])
        calc_nmin[0].set_color(TEXT_WHITE)
        calc_nmin[2].set_color(GREEN_PASS)

        # ==================================================================
        # 5. CHOREOGRAPHY & EXACT PRESENTER CUEPOINTS (4.2, 9.8, 16.0)
        # ==================================================================

        # --- CUEPOINT 0 (0.0s -> 4.2s): Unilateral Contact Balance ---
        # 0.0s - 0.9s: Title, divider, rail, ground
        self.play(
            FadeIn(title, shift=DOWN * 0.12),
            FadeIn(divider),
            FadeIn(ground_group),
            FadeIn(rail_group, shift=UP * 0.10),
            run_time=0.9,
        )

        # 0.9s - 2.1s: Spring-wheel trolley + FBD arrows (mg, N(t), +x)
        self.play(
            FadeIn(trolley_group, shift=DOWN * 0.14),
            FadeIn(coord_group),
            Create(contact_glow),
            GrowArrow(arrow_mg),
            FadeIn(lbl_mg),
            GrowArrow(arrow_n),
            FadeIn(lbl_n),
            run_time=1.2,
        )

        # 2.1s - 3.7s: Contact formulation N(t) = m(g + x_ddot_abs)
        self.play(
            FadeIn(tag_s1),
            FadeIn(eq_stat),
            run_time=0.5,
        )
        self.play(
            Write(eq_eom),
            FadeIn(eq_n_spring),
            run_time=0.6,
        )
        self.play(
            Write(eq_nt),
            Create(nt_frame),
            FadeIn(eq_cond),
            run_time=0.6,
        )

        # 3.8s - 4.2s: Hold -> Exact Cuepoint 0 = 4.2s
        self.wait(0.4)

        # --- CUEPOINT 1 (4.2s -> 9.8s): Lift-Off & Criterion S_a < 1.0g ---
        # 4.2s - 5.2s: Seismic ground wave arcs surge & lift N(t) into focus
        self.play(
            Create(arc_w1),
            Create(arc_w2),
            Create(arc_w3),
            GrowArrow(arrow_seis_l),
            GrowArrow(arrow_seis_r),
            FadeIn(lbl_yv),
            FadeOut(tag_s1, eq_stat, eq_eom, eq_n_spring, eq_cond, nt_frame),
            eq_nt.animate.move_to([x_r, 2.26, 0.0]).scale(42.0 / 48.0),
            run_time=1.0,
        )

        # 5.2s - 6.7s: Derive N_min = m(g - max|x_ddot|) & define S_a(tau_n)
        self.play(
            TransformFromCopy(eq_nt[0], eq_nmin_max[0]),
            TransformFromCopy(eq_nt[1], eq_nmin_max[1]),
            TransformFromCopy(eq_nt[2], eq_nmin_max[2]),
            TransformFromCopy(eq_nt[3], eq_nmin_max[3]),
            FadeIn(eq_nmin_max[4], eq_nmin_max[5], eq_nmin_max[6]),
            run_time=0.9,
        )
        self.play(
            FadeIn(eq_sa_def, shift=UP * 0.08),
            run_time=0.6,
        )

        # 6.7s - 8.4s: Substitute S_a, wheel lifts off rail (N = 0!)
        self.play(
            TransformFromCopy(eq_nmin_max, eq_nmin_sa),
            trolley_group.animate.shift(UP * lift_dz),
            gravity_vector.animate.shift(UP * lift_dz),
            FadeOut(normal_vector, contact_glow),
            FadeIn(gap_group),
            run_time=1.2,
            rate_func=ease_out_cubic,
        )
        self.wait(0.2)  # 8.1s

        # 8.1s - 9.2s: Mass-independent threshold S_a(tau_n) < 1.0g
        self.play(
            Write(eq_thresh),
            Create(thresh_frame),
            FadeIn(lbl_derail),
            run_time=1.1,
        )

        # 9.2s - 9.8s: Hold -> Exact Cuepoint 1 = 9.8s
        self.wait(0.6)

        # --- CUEPOINT 2 (9.8s -> 16.0s): Undamped Design SRS & Safe Check ---
        # 9.8s - 10.9s: Clear Stop 2 equations & draw Design SRS axes
        self.play(
            FadeOut(eq_nt, eq_nmin_max, eq_sa_def, eq_nmin_sa, eq_thresh, thresh_frame, lbl_derail),
            FadeIn(lbl_srs),
            Create(axes),
            FadeIn(lbl_x_ax, lbl_y_ax, lbl_y0, tick_1g, lbl_1g, tick_13g, lbl_13g, x_ticks),
            run_time=1.1,
        )

        # 10.9s - 12.2s: Trace exact piecewise SRS + danger/safe regions + 1.0g threshold
        self.play(
            Create(srs_curve),
            FadeIn(danger_poly, safe_poly),
            Create(thresh_dash),
            Create(crit_dash),
            FadeIn(crit_dot, lbl_1g_line),
            run_time=1.3,
        )

        # 12.2s - 13.7s: Locate tau_n = 2.0s -> Sa = 0.26g & wheel returns firmly onto rail
        self.play(
            Create(proj_v),
            Create(proj_h),
            FadeIn(op_halo, op_dot, scale=1.25),
            FadeIn(lbl_op),
            trolley_group.animate.shift(DOWN * lift_dz),
            gravity_vector.animate.shift(DOWN * lift_dz),
            FadeOut(gap_group),
            arc_w1.animate.set_stroke(opacity=0.45),
            arc_w2.animate.set_stroke(opacity=0.45),
            arc_w3.animate.set_stroke(opacity=0.45),
            arrow_seis_l.animate.set_opacity(0.45),
            arrow_seis_r.animate.set_opacity(0.45),
            lbl_yv.animate.set_opacity(0.45),
            FadeIn(safe_contact_group),
            run_time=1.5,
            rate_func=ease_in_out_sine,
        )

        # 13.7s - 15.1s: Present exact numerical verification
        self.play(
            Write(calc_sa),
            run_time=0.8,
        )
        self.play(
            Write(calc_nmin),
            run_time=0.7,
        )

        # 15.1s - 16.0s: Hold -> Exact Cuepoint 2 = 16.0s
        self.wait(0.8)  # Check: total 9.8+1.1+1.3+1.5+0.8+0.7 = 15.2s + 0.8s = 16.0s!

        # Settling buffer (16.0s -> 16.7s)
        self.wait(0.7)
