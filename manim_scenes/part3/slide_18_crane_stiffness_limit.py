"""
SLIDE-18: CraneStiffnessLimitScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 3 (Design Resolution & Applications)
Allocated Time: 150 s

Curriculum-Aligned Replacement (Undamped SDOF + Piecewise Design SRS):
  Source: seismic_derailment_analysis_of_an_undamped_overhead_crane.md
  - Undamped Design SRS (zeta = 0): 1.30g (tau_n <= 0.40s), 0.52g / tau_n (tau_n > 0.40s)
  - Critical period: tau_crit = 0.52 s where S_a(tau_crit) = 1.0g
  - Parametrized stiffness ceiling: k < k_max = 4*pi^2*m / tau_crit^2 = 365 kN/m
  - No quiz trigger on crane section (per curriculum scope)

4 Presenter-Paced Stops (3Blue1Brown Fullscreen Aesthetic):
  - Stop 0 (0.0s -> 4.2s):  Undamped Design SRS (zeta = 0) hazard plateau
                             where S_a >= 1.0g for tau_n <= 0.52 s -> req. tau_n > tau_crit
  - Stop 1 (4.2s -> 9.8s):  Closed-form stiffness inversion k < k_max = 4*pi^2*m / tau_crit^2
                             evaluated for m = 2500 kg, tau_crit = 0.52 s -> k < 365 kN/m
  - Stop 2 (9.8s -> 16.6s): Live stiffening sweep (k: 25 -> 650 kN/m) tracking dot along
                             SRS curve into 1.30g plateau + wheel lift-off at k >= 365 kN/m
  - Stop 3 (16.6s -> 19.8s): Clean contrast (k < 365 Safe vs k >= 365 Derails) and causal
                             chain (k up => tau_n down => S_a >= 1.0g)
"""

from manim import *
import numpy as np


class CraneStiffnessLimitScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        SLATE       = ManimColor("#B0B8C4")   # Axes, ticks, secondary labels
        DIM         = ManimColor("#475569")   # Subtle dividers and guides
        AMBER       = ManimColor("#FFB703")   # Mass m, tau_n, gravity mg, k-sweep arrow
        CYAN        = ManimColor("#58C4DD")   # Stiffness k, spectrum curve, contact N_min
        RED_SHOCK   = ManimColor("#FF644E")   # Danger zone (Sa >= 1.0g), derailment
        GREEN_PASS  = ManimColor("#83C167")   # Safe zone (Sa < 1.0g), safe contact
        UT_BLUE     = ManimColor("#0097F1")   # Highlight frame
        TEXT_WHITE  = ManimColor("#FFFFFF")
        RAIL_FILL   = ManimColor("#141E2C")

        # ------------------------------------------------------------------
        # 2. Floating Title & Subtle Vertical Divider (Rule 1: zero banners)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Counter-Intuitive Stiffness Limit}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.48, 0.0])

        divider = DashedLine(
            [0.55, 2.75, 0.0],
            [0.55, -3.10, 0.0],
            color=DIM,
            stroke_width=1.6,
            stroke_opacity=0.45,
            dash_length=0.10,
        )

        # ------------------------------------------------------------------
        # 3. Left Stage: Undamped Design SRS (zeta = 0)
        #    Piecewise law: 1.30g (tau_n <= 0.40s), 0.52g / tau_n (tau_n > 0.40s)
        #    -> Sa(0.52s) = 1.00g, Sa(2.00s) = 0.26g identically.
        # ------------------------------------------------------------------
        x_spec_c = -3.10
        lbl_spec = Tex(
            r"\textbf{Undamped Design SRS}\;($\zeta = 0$)",
            font_size=34,
            color=SLATE,
        ).move_to([x_spec_c, 2.68, 0.0])

        axes = Axes(
            x_range=[0.0, 2.35, 0.5],
            y_range=[0.0, 1.50, 0.5],
            x_length=4.95,
            y_length=4.30,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.6,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.14,
                "tip_height": 0.14,
            },
        )
        axes.shift([-5.65 - axes.c2p(0.0, 0.0)[0], -2.25 - axes.c2p(0.0, 0.0)[1], 0.0])

        lbl_x = MathTex(r"\tau_n\text{ (s)}", font_size=34, color=SLATE).next_to(
            axes.c2p(2.35, 0.0), RIGHT, buff=0.12
        )
        lbl_y = MathTex(r"S_a / g", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 1.50), LEFT, buff=0.14
        )

        # Clean explicit ticks >= 34pt matching SLIDE-17
        lbl_0 = MathTex(r"0", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 0.0), LEFT, buff=0.18
        )
        tick_1g = Line(axes.c2p(-0.06, 1.0), axes.c2p(0.06, 1.0), color=RED_SHOCK, stroke_width=2.6)
        lbl_1g = MathTex(r"1.0g", font_size=34, color=RED_SHOCK).next_to(
            axes.c2p(0.0, 1.0), LEFT, buff=0.16
        )
        tick_13g = Line(axes.c2p(-0.05, 1.30), axes.c2p(0.05, 1.30), color=DIM, stroke_width=2.2)
        lbl_13g = MathTex(r"1.3g", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 1.30), LEFT, buff=0.16
        )

        x_ticks = VGroup()
        for val, col_t, lbl_str in [
            (0.52, AMBER, "0.52"),
            (1.00, SLATE, "1.0"),
            (1.50, SLATE, "1.5"),
            (2.00, SLATE, "2.0"),
        ]:
            tm = Line(axes.c2p(val, -0.045), axes.c2p(val, 0.045), color=col_t, stroke_width=2.4)
            tl = MathTex(lbl_str, font_size=34, color=col_t).next_to(
                axes.c2p(val, 0.0), DOWN, buff=0.18
            )
            x_ticks.add(tm, tl)

        def spectrum_func(t):
            return 1.30 if t <= 0.40 else 0.52 / t

        # Dense sampling preserving exact plateau corner at 0.40s and cutoff 0.52s
        t_samples = np.unique(np.concatenate([
            np.linspace(0.0, 0.40, 24),
            np.linspace(0.40, 0.52, 20),
            np.linspace(0.52, 2.28, 180),
        ]))
        spectrum_curve = (
            VMobject()
            .set_points_as_corners([axes.c2p(t, spectrum_func(t)) for t in t_samples])
            .set_color(CYAN)
            .set_stroke(width=4.2, opacity=1.0)
            .set_fill(opacity=0.0)
            .set_z_index(3)
        )

        # Shaded regions strictly behind the spectrum curve (z_index=1)
        t_danger = np.unique(np.concatenate([
            np.linspace(0.0, 0.40, 16),
            np.linspace(0.40, 0.52, 16),
        ]))
        pts_danger = (
            [axes.c2p(0.0, 0.0)]
            + [axes.c2p(t, spectrum_func(t)) for t in t_danger]
            + [axes.c2p(0.52, 0.0)]
        )
        danger_area = Polygon(
            *pts_danger, stroke_width=0.0, fill_color=RED_SHOCK, fill_opacity=0.28
        ).set_z_index(1)

        t_safe = np.linspace(0.52, 2.28, 150)
        pts_safe = (
            [axes.c2p(0.52, 0.0)]
            + [axes.c2p(t, spectrum_func(t)) for t in t_safe]
            + [axes.c2p(2.28, 0.0)]
        )
        safe_area = Polygon(
            *pts_safe, stroke_width=0.0, fill_color=GREEN_PASS, fill_opacity=0.14
        ).set_z_index(1)

        # Threshold & cutoff dashed lines + exact triple-intersection dot
        thresh_line = DashedLine(
            axes.c2p(0.0, 1.0), axes.c2p(2.28, 1.0),
            color=RED_SHOCK, stroke_width=2.6, dash_length=0.09,
        ).set_z_index(2)
        thresh_label = MathTex(
            r"S_a = 1.0g", font_size=34, color=RED_SHOCK
        ).next_to(axes.c2p(2.28, 1.0), UP, buff=0.14).align_to(axes.c2p(2.28, 1.0), RIGHT)

        div_line = DashedLine(
            axes.c2p(0.52, 0.0), axes.c2p(0.52, 1.0),
            color=AMBER, stroke_width=2.6, dash_length=0.07,
        ).set_z_index(2)
        cutoff_dot = Dot(axes.c2p(0.52, 1.0), radius=0.075, color=AMBER).set_z_index(4)

        tag_danger = Tex(r"\textbf{Danger}", font_size=34, color=RED_SHOCK).move_to(
            axes.c2p(0.42, 1.44)
        )
        tag_safe = Tex(r"\textbf{Safe}", font_size=34, color=GREEN_PASS).move_to(
            axes.c2p(1.22, 0.19)
        )

        # ------------------------------------------------------------------
        # 4. Right Stage — Stop 0 & Stop 1 (Parametrized Stiffness Inversion)
        # ------------------------------------------------------------------
        x_r = 3.75

        param_ref = MathTex(
            r"m = 2500\text{ kg},\quad \zeta = 0",
            font_size=36,
            color=SLATE,
        ).move_to([x_r, 2.15, 0.0])

        eq_safe_cond = MathTex(r"S_a", r"<", r"1.0g", font_size=50).move_to([x_r, 0.90, 0.0])
        eq_safe_cond[0].set_color(TEXT_WHITE)
        eq_safe_cond[1].set_color(TEXT_WHITE)
        eq_safe_cond[2].set_color(RED_SHOCK)

        eq_imp_0 = MathTex(r"\Downarrow", font_size=44, color=SLATE).move_to([x_r, 0.08, 0.0])

        m_eq0 = MathTex(r"\tau_n", r">", r"\tau_{\text{crit}}", font_size=54).move_to([x_r, -0.78, 0.0])
        m_eq0[0].set_color(AMBER)
        m_eq0[1].set_color(TEXT_WHITE)
        m_eq0[2].set_color(GREEN_PASS)

        tau_crit_note = MathTex(
            r"S_a(\tau_{\text{crit}}) = 1.0g \;\implies\; \tau_{\text{crit}} = 0.52\text{ s}",
            font_size=34,
            color=AMBER,
        ).move_to([x_r, -1.82, 0.0])

        # Stop 1 morphed states
        m_eq1 = MathTex(
            r"2\pi\sqrt{\frac{m}{k}}", r">", r"\tau_{\text{crit}}",
            font_size=50,
        ).move_to([x_r, 0.95, 0.0])
        m_eq1[0].set_color(AMBER)
        m_eq1[1].set_color(TEXT_WHITE)
        m_eq1[2].set_color(GREEN_PASS)

        m_eq2 = MathTex(
            r"k < k_{\max}", r"=", r"\frac{4\pi^2 m}{\tau_{\text{crit}}^2}",
            font_size=48,
        ).move_to([x_r, 0.85, 0.0])
        m_eq2[0].set_color(CYAN)
        m_eq2[1].set_color(TEXT_WHITE)
        m_eq2[2].set_color(AMBER)

        m_eq3 = MathTex(
            r"k", r"<", r"365\text{ kN/m}",
            font_size=54,
        ).move_to([x_r, -1.10, 0.0])
        m_eq3[0].set_color(CYAN)
        m_eq3[1].set_color(TEXT_WHITE)
        m_eq3[2].set_color(CYAN)

        k_frame = SurroundingRectangle(
            m_eq3, color=UT_BLUE, buff=0.24, corner_radius=0.14, stroke_width=2.8
        )
        lbl_ceiling = Tex(
            r"\textbf{Stiffness Ceiling}", font_size=34, color=UT_BLUE
        ).next_to(k_frame, UP, buff=0.22)
        tau_sub_note = MathTex(
            r"\tau_{\text{crit}} = 0.52\text{ s}", font_size=34, color=AMBER
        ).next_to(k_frame, DOWN, buff=0.24)

        # ------------------------------------------------------------------
        # 5. Right Stage — Stop 2 (Live Stiffening Sweep via ValueTracker)
        #    Exponential sweep u in [0, 1] -> k in [24.674, 650.0] kN/m
        #    crossing k = 365 at u = 0.823 and reaching 1.30g plateau at 0.39s
        # ------------------------------------------------------------------
        M_KG = 2500.0
        K_START = (2.0 * np.pi / 2.0) ** 2 * M_KG / 1000.0   # 24.674 kN/m -> tau_n = 2.00 s
        K_END = 650.0
        u_sweep = ValueTracker(0.0)

        def eval_state(u_val):
            k_kn = K_START * ((K_END / K_START) ** u_val)
            tau = 2.0 * np.pi * np.sqrt(M_KG / (k_kn * 1000.0))
            sa = spectrum_func(tau)
            n_norm = max(0.0, 1.0 - sa)
            return k_kn, tau, sa, n_norm

        # Pre-built fast DecimalNumber readouts (zero LaTeX rebuilds inside updaters)
        lbl_k_pre = MathTex(r"k =", font_size=46, color=TEXT_WHITE)
        num_k = DecimalNumber(25, num_decimal_places=0, font_size=46, color=GREEN_PASS)
        lbl_k_unit = MathTex(r"\text{kN/m}", font_size=42, color=GREEN_PASS)
        readout_k = VGroup(lbl_k_pre, num_k, lbl_k_unit).arrange(RIGHT, buff=0.14)
        readout_k.move_to([x_r, 2.22, 0.0])

        lbl_tau_pre = MathTex(r"\tau_n =", font_size=36, color=AMBER)
        num_tau = DecimalNumber(2.00, num_decimal_places=2, font_size=36, color=AMBER)
        lbl_tau_u = MathTex(r"\text{s}\;\cdot\; S_a =", font_size=36, color=SLATE)
        num_sa = DecimalNumber(0.26, num_decimal_places=2, font_size=36, color=GREEN_PASS)
        lbl_sa_u = MathTex(r"g", font_size=36, color=GREEN_PASS)
        readout_sub = VGroup(
            lbl_tau_pre, num_tau, lbl_tau_u, num_sa, lbl_sa_u
        ).arrange(RIGHT, buff=0.10)
        lbl_sa_u.next_to(num_sa, RIGHT, buff=0.04).align_to(num_sa, DOWN)
        readout_sub.move_to([x_r, 1.44, 0.0])

        k_base_y = num_k.get_center()[1]

        def update_readouts(mob):
            k_kn, tau, sa, _ = eval_state(u_sweep.get_value())
            col = RED_SHOCK if k_kn >= 365.0 else GREEN_PASS
            num_k.set_value(k_kn)
            num_k.set_color(col)
            num_k.next_to(lbl_k_pre, RIGHT, buff=0.14)
            num_k.set_y(k_base_y)
            lbl_k_unit.set_color(col)
            lbl_k_unit.next_to(num_k, RIGHT, buff=0.14)
            lbl_k_unit.set_y(k_base_y)
            readout_k.shift([x_r - readout_k.get_center()[0], 0.0, 0.0])
            num_tau.set_value(tau)
            num_sa.set_value(sa)
            num_sa.set_color(col)
            lbl_sa_u.set_color(col)

        readout_group = VGroup(readout_k, readout_sub)

        # Left-spectrum dynamic operating dot + drop guide
        def build_op_dot():
            k_kn, tau, sa, _ = eval_state(u_sweep.get_value())
            col = RED_SHOCK if k_kn >= 365.0 else GREEN_PASS
            pt = axes.c2p(tau, sa)
            pt_base = axes.c2p(tau, 0.0)
            drop = DashedLine(pt_base, pt, color=col, stroke_width=2.0, dash_length=0.07)
            halo = Circle(radius=0.16, color=col, stroke_width=2.6, stroke_opacity=0.85).move_to(pt)
            core = Dot(pt, radius=0.085, color=col)
            return VGroup(drop, halo, core).set_z_index(5)

        op_dot = always_redraw(build_op_dot)

        # Right-panel minimalist crane rail & wheel contact visual
        y_rail = -1.45
        rail_head = RoundedRectangle(
            corner_radius=0.06, width=2.20, height=0.28,
            color=SLATE, stroke_width=2.4, fill_color=RAIL_FILL, fill_opacity=1.0,
        ).move_to([x_r, y_rail - 0.14, 0.0])
        rail_web = Rectangle(
            width=0.44, height=0.46,
            color=SLATE, stroke_width=2.2, fill_color=RAIL_FILL, fill_opacity=1.0,
        ).move_to([x_r, y_rail - 0.51, 0.0])
        rail_foot = Line([x_r - 1.35, y_rail - 0.74, 0.0], [x_r + 1.35, y_rail - 0.74, 0.0], color=DIM, stroke_width=2.6)
        rail_static = VGroup(rail_head, rail_web, rail_foot)

        # Fixed mg vector cleanly left of wheel
        arrow_mg = Arrow(
            [x_r - 1.25, y_rail + 1.15, 0.0],
            [x_r - 1.25, y_rail + 0.28, 0.0],
            color=AMBER, stroke_width=4.2, buff=0.0, tip_length=0.20,
        )
        lbl_mg = MathTex(r"mg", font_size=34, color=AMBER).next_to(arrow_mg, LEFT, buff=0.14)
        mg_static = VGroup(arrow_mg, lbl_mg)

        def build_wheel_and_contact():
            k_kn, _, sa, n_norm = eval_state(u_sweep.get_value())
            derailed = k_kn >= 365.0
            lift = 0.0 if not derailed else 0.34 * min(1.0, (sa - 1.0) / 0.10)
            r_w = 0.54
            yc = y_rail + r_w + lift

            wheel_col = RED_SHOCK if derailed else SLATE
            wheel_outer = Circle(
                radius=r_w, color=wheel_col, stroke_width=3.2,
                fill_color=ManimColor("#0F172A"), fill_opacity=0.96,
            ).move_to([x_r, yc, 0.0])
            wheel_hub = Dot([x_r, yc, 0.0], radius=0.10, color=AMBER)
            mass_bar = RoundedRectangle(
                corner_radius=0.10, width=1.80, height=0.40,
                color=AMBER, stroke_width=2.6, fill_color=ManimColor("#171E2B"), fill_opacity=0.96,
            ).move_to([x_r, yc + r_w + 0.28, 0.0])
            mass_sym = MathTex(r"m", font_size=34, color=AMBER).move_to(mass_bar.get_center())
            grp = VGroup(wheel_outer, wheel_hub, mass_bar, mass_sym)

            if not derailed:
                # Green rail contact glow + upward N_min arrow proportional to (1 - Sa)
                contact_glow = Line(
                    [x_r - 0.55, y_rail, 0.0], [x_r + 0.55, y_rail, 0.0],
                    color=GREEN_PASS, stroke_width=6.0,
                )
                n_len = max(0.18, 1.05 * n_norm)
                arrow_n = Arrow(
                    [x_r + 1.25, y_rail + 0.05, 0.0],
                    [x_r + 1.25, y_rail + 0.05 + n_len, 0.0],
                    color=CYAN, stroke_width=4.2, buff=0.0, tip_length=0.18,
                )
                lbl_n = MathTex(r"N_{\min}", font_size=34, color=CYAN).next_to(
                    [x_r + 1.25, y_rail + 0.48, 0.0], RIGHT, buff=0.14
                )
                lbl_status = Tex(r"\textbf{Safe Contact}", font_size=38, color=GREEN_PASS).move_to(
                    [x_r, -2.72, 0.0]
                )
                grp.add(contact_glow, arrow_n, lbl_n, lbl_status)
            else:
                # Separation gap indicator & N_min = 0
                gap_arr = DoubleArrow(
                    [x_r, y_rail, 0.0], [x_r, y_rail + lift, 0.0],
                    color=RED_SHOCK, stroke_width=2.8, buff=0.0, tip_length=0.10,
                )
                lbl_n0 = MathTex(r"N_{\min} = 0", font_size=34, color=RED_SHOCK).move_to(
                    [x_r + 1.55, y_rail + 0.48, 0.0]
                )
                lbl_status = Tex(r"\textbf{Derails!}", font_size=40, color=RED_SHOCK).move_to(
                    [x_r, -2.72, 0.0]
                )
                grp.add(gap_arr, lbl_n0, lbl_status)

            return grp

        wheel_dynamic = always_redraw(build_wheel_and_contact)

        # ------------------------------------------------------------------
        # 6. Stop 3 Components (Clean Takeaway + Spectrum K-Increase Arrow)
        # ------------------------------------------------------------------
        dot_safe_ref = Dot(axes.c2p(2.00, 0.26), radius=0.095, color=GREEN_PASS).set_z_index(5)
        dot_stiff_ref = Dot(axes.c2p(0.390, 1.30), radius=0.095, color=RED_SHOCK).set_z_index(5)
        sweep_arc = CurvedArrow(
            axes.c2p(1.94, 0.35),
            axes.c2p(0.52, 1.34),
            angle=0.38,
            color=AMBER,
            stroke_width=3.2,
            tip_length=0.20,
        ).set_z_index(4)
        lbl_kup = MathTex(r"k \uparrow", font_size=38, color=AMBER).move_to(
            axes.c2p(1.24, 1.28)
        )

        verdict_safe = VGroup(
            MathTex(r"k < 365\text{ kN/m} \implies", font_size=44, color=TEXT_WHITE),
            Tex(r"\textbf{Safe}", font_size=46, color=GREEN_PASS),
        ).arrange(RIGHT, buff=0.20).move_to([x_r, 1.20, 0.0])

        verdict_fail = VGroup(
            MathTex(r"k \ge 365\text{ kN/m} \implies", font_size=44, color=TEXT_WHITE),
            Tex(r"\textbf{Derails}", font_size=46, color=RED_SHOCK),
        ).arrange(RIGHT, buff=0.20).move_to([x_r, -0.05, 0.0])

        causal_chain = MathTex(
            r"k \uparrow", r"\;\implies\;", r"\tau_n \downarrow", r"\;\implies\;", r"S_a \ge 1.0g",
            font_size=42,
        ).move_to([x_r, -1.55, 0.0])
        causal_chain[0].set_color(CYAN)
        causal_chain[1].set_color(SLATE)
        causal_chain[2].set_color(AMBER)
        causal_chain[3].set_color(SLATE)
        causal_chain[4].set_color(RED_SHOCK)

        causal_box = SurroundingRectangle(
            causal_chain, color=UT_BLUE, buff=0.22, corner_radius=0.14, stroke_width=2.6
        )

        # ==================================================================
        # 7. ANIMATION CHOREOGRAPHY (Exact Cuepoints: 4.2, 9.8, 16.6, 19.8)
        # ==================================================================

        # --- STOP 0: Earthquake Hazard Zone (0.0s -> 4.2s) ---
        # 0.0s - 0.7s: Title & divider
        self.play(
            FadeIn(title, shift=DOWN * 0.12),
            FadeIn(divider),
            run_time=0.7,
        )

        # 0.7s - 2.7s: Left Spectrum Plane + Shaded Zones + Cutoff
        self.play(
            FadeIn(lbl_spec),
            Create(axes),
            FadeIn(lbl_x, lbl_y, lbl_0, tick_1g, lbl_1g, tick_13g, lbl_13g, x_ticks),
            run_time=0.9,
        )
        self.play(
            Create(spectrum_curve),
            FadeIn(danger_area, safe_area),
            Create(thresh_line),
            Create(div_line),
            FadeIn(cutoff_dot, thresh_label, tag_danger, tag_safe),
            run_time=1.1,
        )

        # 2.7s - 3.6s: Right Hazard Requirement
        self.play(
            FadeIn(param_ref),
            FadeIn(eq_safe_cond, shift=UP * 0.08),
            FadeIn(eq_imp_0),
            Write(m_eq0),
            FadeIn(tau_crit_note),
            run_time=0.9,
        )

        # 3.6s - 4.2s: Hold -> Cuepoint 0 = 4.2s
        self.wait(0.6)

        # --- STOP 1: Parametrized Stiffness Ceiling (4.2s -> 9.8s) ---
        # 4.2s - 5.0s: Clear Stop 0 clutter and float tau_n > tau_crit to top
        self.play(
            FadeOut(eq_safe_cond, eq_imp_0, tau_crit_note),
            param_ref.animate.move_to([x_r, 2.25, 0.0]),
            m_eq0.animate.move_to([x_r, 1.05, 0.0]),
            run_time=0.8,
        )

        # 5.0s - 6.2s: Substitute tau_n = 2*pi*sqrt(m/k) cleanly without overlap
        self.play(
            FadeOut(m_eq0[0], shift=UP * 0.12),
            ReplacementTransform(m_eq0[1], m_eq1[1]),
            ReplacementTransform(m_eq0[2], m_eq1[2]),
            run_time=0.45,
        )
        self.play(
            FadeIn(m_eq1[0], shift=DOWN * 0.10),
            run_time=0.75,
        )
        self.wait(0.4)  # 6.6s

        # 6.6s - 7.8s: Invert inequality symbolically for k < k_max = 4*pi^2*m / tau_crit^2
        self.play(
            FadeOut(m_eq1, shift=UP * 0.14),
            run_time=0.45,
        )
        self.play(
            FadeIn(m_eq2, shift=UP * 0.14),
            run_time=0.75,
        )

        # 7.8s - 8.9s: Copy & evaluate numeric stiffness ceiling
        self.play(
            TransformFromCopy(m_eq2, m_eq3),
            FadeIn(lbl_ceiling, tau_sub_note),
            Create(k_frame),
            run_time=1.1,
        )

        # 8.9s - 9.8s: Hold -> Cuepoint 1 = 9.8s
        self.wait(0.9)

        # --- STOP 2: Live Stiffening Sweep (9.8s -> 16.6s) ---
        # 9.8s - 10.9s: Replace derivation with live crane rail + operating dot
        readout_group.add_updater(update_readouts)

        self.play(
            FadeOut(param_ref, m_eq2, m_eq3, k_frame, lbl_ceiling, tau_sub_note),
            FadeIn(readout_group, rail_static, mg_static),
            FadeIn(op_dot, wheel_dynamic),
            run_time=1.1,
        )
        self.wait(0.5)  # 11.4s: pause briefly on safe k = 25 kN/m state

        # 11.4s - 15.6s: Smooth exponential stiffness sweep (25 -> 650 kN/m)
        self.play(
            u_sweep.animate.set_value(1.0),
            run_time=4.2,
            rate_func=linear,
        )

        # 15.6s - 16.6s: Hold on derailed state -> Cuepoint 2 = 16.6s
        readout_group.remove_updater(update_readouts)
        self.wait(1.0)

        # --- STOP 3: Clean Verdict & Causal Chain (16.6s -> 19.8s) ---
        # 16.6s - 17.1s: Clear dynamic wheel & readout first (zero crossfade clash)
        wheel_dynamic.clear_updaters()
        self.add(dot_stiff_ref)
        self.remove(op_dot)
        self.play(
            FadeOut(readout_group, rail_static, mg_static, wheel_dynamic),
            run_time=0.5,
        )

        # 17.1s - 18.0s: Show safe reference dot, sweep arrow, and 2-line verdict
        self.play(
            FadeIn(dot_safe_ref),
            Create(sweep_arc),
            FadeIn(lbl_kup),
            FadeIn(verdict_safe, shift=UP * 0.08),
            FadeIn(verdict_fail, shift=UP * 0.08),
            run_time=0.9,
        )

        # 18.0s - 19.0s: Causal intuition chain (k up => tau_n down => S_a >= 1.0g)
        self.play(
            Write(causal_chain),
            Create(causal_box),
            run_time=1.0,
        )

        # 19.0s - 19.8s: Hold -> Cuepoint 3 = 19.8s
        self.wait(0.8)

        # --- Settling buffer (19.8s -> 20.5s) ---
        self.wait(0.7)
