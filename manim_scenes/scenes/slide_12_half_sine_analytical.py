"""
SLIDE-12: HalfSineAnalyticalScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 2 (Mathematical Theory & Derivations)
Allocated Time: 24:00 – 26:30 (150 s)

Pedagogical Storytelling, Animated Derivations & Live Physics (10 Presenter-Paced Stops):
  - Stop 0 (0.0s -> 3.0s):   Half-sine input F(t) = F0 sin(wt), w = pi/t0, r = tau_n/(2*t0) + Amber pulse
  - Stop 1 (3.0s -> 6.0s):   Era 1 closed-form forced solution x1(t) + Coral response wave
  - Stop 2 (6.0s -> 8.5s):   Primary peak derivative dx1/dt = 0 -> cos(w*tm) = cos(wn*tm) -> tm
  - Stop 3 (8.5s -> 12.6s):  DLF_primary formula + t0 = 0.80 tau_n cutoff + DLF_max approx 1.77 peak
  - Stop 4 (12.6s -> 16.0s): Full-canvas cutoff state t = t0 (w*t0 = pi) & terminal (x1(t0), x1'(t0)/wn)
  - Stop 5 (16.0s -> 18.6s): Full-canvas Era 2 free vibration x2(t) sum of sines
  - Stop 6 (18.6s -> 21.8s): Prosthaphaeresis trig identity -> corrected -sin[...] x2(t)
  - Stop 7 (21.8s -> 24.6s): Phase-angle brace & UT-Blue framed DLF_res theorem
  - Stop 8 (24.6s -> 29.0s): Restored plot -> continuous Cyan residual wave & +/- DLF_res = 1.66 envelope
  - Stop 9 (29.0s -> 35.0s): Live ValueTracker sweep t0/tau_n: 0.80 -> 1.50 collapsing residual wave to
                              Zero Residual (DLF_res = 0) & lighting half-integer nodes (1.5, 2.5)

Strict Guardrails Enforced:
  - Pure #000000 canvas, zero top header banners, floating 2-word title ("Half-Sine Pulse")
  - <= 4 English words simultaneously on screen ("Half-Sine Pulse", "Zero Residual")
  - Strict AGENTS.md palette (#FF644E, #FFB703, #58C4DD, #83C167, #0097F1, #FFFFFF, #B0B8C4)
  - 65" TV readability: main eqs >= 40-50pt, all secondary labels & axis ticks >= 34pt, strokes >= 2.5/3.6
"""

from manim import *
import numpy as np


class HalfSineAnalyticalScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        CORAL      = ManimColor("#FF644E")   # Era 1 forced response x1(t) & DLF_max = 1.77
        AMBER      = ManimColor("#FFB703")   # Half-sine excitation F(t) & t0/tau_n
        CYAN       = ManimColor("#58C4DD")   # Era 2 residual ringdown x2(t) & DLF_res
        GREEN      = ManimColor("#83C167")   # Natural frequency w_n & zero-residual nodes
        UT_BLUE    = ManimColor("#0097F1")   # Frequency ratio r, braces, theorem frame
        TEXT_WHITE = ManimColor("#FFFFFF")
        TEXT_OFFWH = ManimColor("#ECEFF4")
        SLATE      = ManimColor("#B0B8C4")
        DIM        = ManimColor("#475569")
        BG_PANEL   = ManimColor("#061220")

        # ------------------------------------------------------------------
        # 2. Minimalist Floating Title (Rule 1: 2 words, zero banners)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Half-Sine Pulse}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.48, 0.0])

        # ------------------------------------------------------------------
        # 3. Coordinate Axes & Unobstructed >=34pt Ruler Ticks
        # ------------------------------------------------------------------
        axes = Axes(
            x_range=[0.0, 3.70, 0.5],
            y_range=[-1.85, 2.05, 1.0],
            x_length=10.30,
            y_length=3.75,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.6,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.14,
                "tip_height": 0.14,
            },
        )
        axes.shift([-4.65 - axes.c2p(0.0, 0.0)[0], -1.30 - axes.c2p(0.0, 0.0)[1], 0.0])

        lbl_y = MathTex(
            r"x/\delta_{\text{st}},\;F/F_0", font_size=34, color=SLATE
        ).next_to(axes.c2p(0.0, 2.05), UP, buff=0.14).shift(LEFT * 0.55)
        lbl_t = MathTex(r"t/\tau_n", font_size=34, color=SLATE).next_to(
            axes.c2p(3.70, 0.0), RIGHT, buff=0.14
        )

        # Horizontal Reference Guidelines & Left-Margin Labels (>=34pt)
        line_1 = DashedLine(
            axes.c2p(0.0, 1.0), axes.c2p(3.55, 1.0),
            dash_length=0.09, color=DIM, stroke_width=1.6,
        )
        lbl_1 = MathTex(r"1.0", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 1.0), LEFT, buff=0.18
        )
        lbl_0 = MathTex(r"0", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 0.0), LEFT, buff=0.18
        )
        line_neg1 = DashedLine(
            axes.c2p(0.0, -1.0), axes.c2p(3.55, -1.0),
            dash_length=0.09, color=DIM, stroke_width=1.4,
        )
        lbl_neg1 = MathTex(r"-1.0", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, -1.0), LEFT, buff=0.18
        )

        # Place x-tick numbers cleanly below the -1.66 trough & y-axis bottom (y = -3.44)
        y_tick_row = -3.44
        tick_marks = VGroup()
        tick_lbl_map = {}
        for val, text in [
            (0.5, r"0.5"),
            (1.0, r"1.0"),
            (1.5, r"1.5"),
            (2.0, r"2.0"),
            (2.5, r"2.5"),
            (3.0, r"3.0"),
        ]:
            tm = Line(axes.c2p(val, -0.07), axes.c2p(val, 0.07), stroke_width=2.0, color=SLATE)
            tl = MathTex(text, font_size=34, color=SLATE).move_to(
                [axes.c2p(val, 0.0)[0], y_tick_row, 0.0]
            )
            tick_marks.add(tm)
            tick_lbl_map[val] = tl
        x_tick_labels = VGroup(*tick_lbl_map.values())

        axes_group = VGroup(
            axes, lbl_y, lbl_t,
            line_1, lbl_1, lbl_0, line_neg1, lbl_neg1,
            tick_marks, x_tick_labels,
        )

        # ------------------------------------------------------------------
        # 4. Physics Builders & Exact T0 = 0.80 Static Geometry
        # ------------------------------------------------------------------
        T0_init = 0.80
        T0_final = 1.50

        def eval_x1(ts, t0v):
            r = 1.0 / (2.0 * t0v)
            return (1.0 / (1.0 - r**2)) * (
                np.sin(2.0 * np.pi * r * ts) - r * np.sin(2.0 * np.pi * ts)
            )

        def eval_x2(ts, t0v):
            amp = (4.0 * t0v / (1.0 - 4.0 * t0v**2)) * np.cos(np.pi * t0v)
            return amp * np.sin(2.0 * np.pi * (ts - 0.5 * t0v))

        def build_f_area(t0v):
            ts = np.linspace(0.0, t0v, 120)
            pts = [axes.c2p(0.0, 0.0)] + [
                axes.c2p(tv, np.sin(np.pi * tv / t0v)) for tv in ts
            ] + [axes.c2p(t0v, 0.0)]
            return Polygon(*pts, color=AMBER, stroke_width=0.0, fill_color=AMBER, fill_opacity=0.16)

        def build_f_curve(t0v):
            ts = np.linspace(0.0, t0v, 120)
            pts = [axes.c2p(tv, np.sin(np.pi * tv / t0v)) for tv in ts]
            return VMobject().set_points_smoothly(pts).set_color(AMBER).set_stroke(width=3.6)

        def build_lbl_f0(t0v):
            # Placed in open lower-center of half-sine lobe (clear of x1_curve and dash_v)
            return MathTex(r"F(t)", font_size=34, color=AMBER).move_to(
                axes.c2p(0.49 * t0v, 0.24)
            )

        def build_x1_curve(t0v):
            ts = np.linspace(0.0, t0v, 180)
            vals = eval_x1(ts, t0v)
            pts = [axes.c2p(tv, xv) for tv, xv in zip(ts, vals)]
            return VMobject().set_points_smoothly(pts).set_color(CORAL).set_stroke(width=4.2)

        def build_x2_curve(t0v, col=CYAN):
            ts = np.linspace(t0v, 3.55, 320)
            vals = eval_x2(ts, t0v)
            pts = [axes.c2p(tv, xv) for tv, xv in zip(ts, vals)]
            return VMobject().set_points_smoothly(pts).set_color(col).set_stroke(width=3.8)

        # Static T0 = 0.80 elements used across Stops 0-4 (clean Create/FadeOut)
        f_area_08 = build_f_area(T0_init)
        f_curve_08 = build_f_curve(T0_init)
        lbl_f0_08 = build_lbl_f0(T0_init)
        x1_08 = build_x1_curve(T0_init)
        x2_08 = build_x2_curve(T0_init, col=CYAN)

        boundary_08 = DashedLine(
            axes.c2p(T0_init, -1.78),
            axes.c2p(T0_init, 1.92),
            dash_length=0.09,
            color=AMBER,
            stroke_width=2.6,
        )
        lbl_t0_08 = MathTex(r"t_0", r"=", r"0.80", r"\tau_n", font_size=34)
        lbl_t0_08.set_color(AMBER)
        lbl_t0_08[1].set_color(TEXT_WHITE)
        lbl_t0_08.next_to(axes.c2p(T0_init, 1.88), RIGHT, buff=0.14)

        # Stop 1: Primary Peak at t_peak = 2*0.80/(2*0.80 + 1) = 0.6154, DLF = 1.7683 (~1.77)
        t_peak = 2.0 * T0_init / (2.0 * T0_init + 1.0)
        x_peak = float(eval_x1(np.array([t_peak]), T0_init)[0])  # 1.7683

        dash_h = DashedLine(
            axes.c2p(0.0, x_peak), axes.c2p(t_peak, x_peak),
            dash_length=0.08, color=CORAL, stroke_width=2.0,
        )
        dash_v = DashedLine(
            axes.c2p(t_peak, 0.0), axes.c2p(t_peak, x_peak),
            dash_length=0.08, color=CORAL, stroke_width=2.0,
        )
        lbl_y_177 = MathTex(r"1.77", font_size=34, color=CORAL).next_to(
            axes.c2p(0.0, x_peak), LEFT, buff=0.18
        )
        dot_peak = Dot(axes.c2p(t_peak, x_peak), color=CORAL, radius=0.085)
        halo_peak = Dot(axes.c2p(t_peak, x_peak), color=CORAL, radius=0.20, fill_opacity=0.35)
        lbl_peak = MathTex(
            r"\mathbf{DLF}_{\max}", r"\approx", r"1.77", font_size=34
        )
        lbl_peak[0].set_color(CORAL)
        lbl_peak[1].set_color(TEXT_WHITE)
        lbl_peak[2].set_color(CORAL)
        # Positioned cleanly above y_axis tip, boundary_08 top, and lbl_t0_08 (zero collision)
        lbl_peak.next_to(dot_peak, UP, buff=0.40).shift(RIGHT * 0.14)
        peak_group = VGroup(dash_h, dash_v, lbl_y_177, halo_peak, dot_peak, lbl_peak)

        # Stop 4: Residual Envelope Bounds (amp_res = 1.6595 ~ 1.66) & Second Positive Crest (T = 2.65)
        r_init = 1.0 / (2.0 * T0_init)
        amp_res = (2.0 * r_init / (1.0 - r_init**2)) * abs(np.cos(np.pi / (2.0 * r_init)))
        env_upper = DashedLine(
            axes.c2p(T0_init, amp_res), axes.c2p(3.55, amp_res),
            dash_length=0.09, color=CYAN, stroke_width=2.0, stroke_opacity=0.80,
        )
        env_lower = DashedLine(
            axes.c2p(T0_init, -amp_res), axes.c2p(3.55, -amp_res),
            dash_length=0.09, color=CYAN, stroke_width=2.0, stroke_opacity=0.80,
        )
        t_res_crest = 2.65
        dot_res_peak = Dot(axes.c2p(t_res_crest, amp_res), color=CYAN, radius=0.085)
        halo_res_peak = Dot(
            axes.c2p(t_res_crest, amp_res), color=CYAN, radius=0.19, fill_opacity=0.35
        )
        lbl_res_peak = MathTex(
            r"\mathbf{DLF}_{\text{res}}", r"=", r"1.66", font_size=34
        ).next_to(dot_res_peak, UP, buff=0.16)
        lbl_res_peak[0].set_color(CYAN)
        lbl_res_peak[1].set_color(TEXT_WHITE)
        lbl_res_peak[2].set_color(CYAN)
        res_peak_group = VGroup(halo_res_peak, dot_res_peak, lbl_res_peak)

        # ------------------------------------------------------------------
        # 5. Live ValueTracker Engine for Stop 5 (t0 / tau_n: 0.80 -> 1.50)
        # ------------------------------------------------------------------
        T0_tracker = ValueTracker(T0_init)

        f_area_live = always_redraw(lambda: build_f_area(T0_tracker.get_value()))
        f_curve_live = always_redraw(lambda: build_f_curve(T0_tracker.get_value()))
        lbl_f0_live = always_redraw(lambda: build_lbl_f0(T0_tracker.get_value()))
        x1_curve_live = always_redraw(lambda: build_x1_curve(T0_tracker.get_value()))

        def make_x2_live():
            t0v = T0_tracker.get_value()
            alpha = float(np.clip((t0v - T0_init) / (T0_final - T0_init), 0.0, 1.0))
            col = interpolate_color(CYAN, GREEN, alpha)
            return build_x2_curve(t0v, col=col)

        x2_curve_live = always_redraw(make_x2_live)

        def make_boundary_live():
            t0v = T0_tracker.get_value()
            alpha = float(np.clip((t0v - T0_init) / (T0_final - T0_init), 0.0, 1.0))
            col = interpolate_color(AMBER, GREEN, alpha)
            return DashedLine(
                axes.c2p(t0v, -1.78), axes.c2p(t0v, 1.92),
                dash_length=0.09, color=col, stroke_width=2.6,
            )

        boundary_live = always_redraw(make_boundary_live)

        t0_lhs = MathTex(r"t_0 =", font_size=34, color=AMBER)
        t0_num = DecimalNumber(T0_init, num_decimal_places=2, font_size=34, color=AMBER)
        t0_rhs = MathTex(r"\tau_n", font_size=34, color=AMBER)
        last_t0_state = {"val": None}

        def update_t0_label(mob):
            t0v = round(float(T0_tracker.get_value()), 4)
            if last_t0_state["val"] == t0v:
                return
            last_t0_state["val"] = t0v
            alpha = float(np.clip((t0v - T0_init) / (T0_final - T0_init), 0.0, 1.0))
            col = interpolate_color(AMBER, GREEN, alpha)
            t0_num.set_value(t0v)
            mob.set_color(col)
            mob.arrange(RIGHT, buff=0.08, aligned_edge=DOWN)
            t0_rhs.align_to(t0_lhs[0], DOWN)
            mob.next_to(axes.c2p(t0v, 1.88), RIGHT, buff=0.14)

        lbl_t0_live = VGroup(t0_lhs, t0_num, t0_rhs)
        update_t0_label(lbl_t0_live)
        lbl_t0_live.add_updater(update_t0_label)

        lbl_t0_exact = MathTex(r"t_0", r"=", r"1.50\tau_n", font_size=36)
        lbl_t0_exact[0].set_color(GREEN)
        lbl_t0_exact[1].set_color(TEXT_WHITE)
        lbl_t0_exact[2].set_color(GREEN)
        lbl_t0_exact.next_to(axes.c2p(T0_final, 1.88), RIGHT, buff=0.14)

        cancel_nodes = VGroup()
        for tnode, rad in [(1.5, 0.095), (2.5, 0.085)]:
            cancel_nodes.add(
                Dot(axes.c2p(tnode, 0.0), color=GREEN, radius=rad * 2.2, fill_opacity=0.40),
                Dot(axes.c2p(tnode, 0.0), color=GREEN, radius=rad),
            )
        lbl_zero_res = Tex(r"\textbf{Zero Residual}", font_size=36, color=GREEN).next_to(
            axes.c2p(2.60, 0.0), UP, buff=0.30
        )

        # ------------------------------------------------------------------
        # 6. Top & Full-Canvas Derivation Equations (Exact Token Indexing)
        # ------------------------------------------------------------------
        # Stop 0a: Pulse Definition & Frequency Ratio
        eq0_pulse = MathTex(
            r"F(t)", r"=", r"F_0 \sin(\omega t),",
            r"\quad", r"\omega", r"=", r"\frac{\pi}{t_0},",
            r"\quad", r"r", r"=", r"\frac{\omega}{\omega_n}", r"=", r"\frac{\tau_n}{2t_0}",
            font_size=42,
        ).move_to([0.0, 2.42, 0.0])
        eq0_pulse[0].set_color(AMBER)
        eq0_pulse[1].set_color(TEXT_WHITE)
        eq0_pulse[2].set_color(AMBER)
        eq0_pulse[4].set_color(AMBER)
        eq0_pulse[5].set_color(TEXT_WHITE)
        eq0_pulse[6].set_color(AMBER)
        eq0_pulse[8].set_color(UT_BLUE)
        eq0_pulse[9].set_color(TEXT_WHITE)
        eq0_pulse[10].set_color(UT_BLUE)
        eq0_pulse[11].set_color(TEXT_WHITE)
        eq0_pulse[12].set_color(UT_BLUE)

        # Stop 0b: Era 1 Forced Solution (0 <= t <= t0)
        eq0_era1 = MathTex(
            r"0 \le t \le t_0", r"\implies",
            r"x_1(t)", r"=",
            r"\frac{\delta_{\text{st}}}{1 - r^2}",
            r"\big[", r"\sin(\omega t)", r"-", r"r\sin(\omega_n t)", r"\big]",
            font_size=42,
        ).move_to([0.0, 2.42, 0.0])
        eq0_era1[0].set_color(AMBER)
        eq0_era1[1].set_color(SLATE)
        eq0_era1[2].set_color(CORAL)
        eq0_era1[3].set_color(TEXT_WHITE)
        eq0_era1[4].set_color(UT_BLUE)
        eq0_era1[5].set_color(TEXT_OFFWH)
        eq0_era1[6].set_color(AMBER)
        eq0_era1[7].set_color(TEXT_WHITE)
        eq0_era1[8].set_color(CORAL)
        eq0_era1[9].set_color(TEXT_OFFWH)

        # Stop 1a: Primary Peak Derivative Condition
        eq1_deriv = MathTex(
            r"\dot{x}_1(t_m) = 0", r"\implies",
            r"\cos(\omega t_m) = \cos(\omega_n t_m)", r"\implies",
            r"t_m", r"=", r"\frac{2t_0}{1 + 2t_0/\tau_n}",
            font_size=40,
        ).move_to([0.0, 2.42, 0.0])
        eq1_deriv[0].set_color(CORAL)
        eq1_deriv[1].set_color(SLATE)
        eq1_deriv[2].set_color(TEXT_OFFWH)
        eq1_deriv[3].set_color(SLATE)
        eq1_deriv[4].set_color(CORAL)
        eq1_deriv[5].set_color(TEXT_WHITE)
        eq1_deriv[6].set_color(UT_BLUE)

        # Stop 1b: Primary SRS Formula
        eq1_primary = MathTex(
            r"\mathbf{DLF}_{\text{primary}}", r"=",
            r"\left|\frac{1}{1 - r}\sin\!\left(\frac{2\pi r}{1 + r}\right)\right|,",
            r"\quad", r"\frac{t_0}{\tau_n} \ge \frac{1}{2}",
            font_size=42,
        ).move_to([0.0, 2.42, 0.0])
        eq1_primary[0].set_color(CORAL)
        eq1_primary[1].set_color(TEXT_WHITE)
        eq1_primary[2].set_color(CORAL)
        eq1_primary[4].set_color(AMBER)

        # Stop 2 (Full-Canvas Era 2 Cutoff State -> Free Vibration)
        eq2_cutoff_cond = MathTex(
            r"t = t_0", r"\implies",
            r"\omega t_0 = \pi,", r"\quad",
            r"\sin(\omega t_0) = 0,", r"\quad",
            r"\cos(\omega t_0) = -1",
            font_size=42,
        ).move_to([0.0, 2.25, 0.0])
        eq2_cutoff_cond[0].set_color(AMBER)
        eq2_cutoff_cond[1].set_color(SLATE)
        eq2_cutoff_cond[2].set_color(UT_BLUE)
        eq2_cutoff_cond[4].set_color(TEXT_OFFWH)
        eq2_cutoff_cond[6].set_color(TEXT_OFFWH)

        eq2_terminal = MathTex(
            r"x_1(t_0)", r"=",
            r"-\frac{r\,\delta_{\text{st}}}{1 - r^2}\sin(\omega_n t_0),",
            r"\qquad",
            r"\frac{\dot{x}_1(t_0)}{\omega_n}", r"=",
            r"-\frac{r\,\delta_{\text{st}}}{1 - r^2}\big[1 + \cos(\omega_n t_0)\big]",
            font_size=40,
        ).move_to([0.0, 0.72, 0.0])
        eq2_terminal[0].set_color(CORAL)
        eq2_terminal[1].set_color(TEXT_WHITE)
        eq2_terminal[2].set_color(UT_BLUE)
        eq2_terminal[4].set_color(CORAL)
        eq2_terminal[5].set_color(TEXT_WHITE)
        eq2_terminal[6].set_color(UT_BLUE)

        eq2_free = MathTex(
            r"t > t_0", r"\implies",
            r"x_2(t)", r"=",
            r"-\frac{r\,\delta_{\text{st}}}{1 - r^2}",
            r"\big[\sin(\omega_n t) + \sin\omega_n(t - t_0)\big]",
            font_size=44,
        ).move_to([0.0, -1.25, 0.0])
        eq2_free[0].set_color(CYAN)
        eq2_free[1].set_color(SLATE)
        eq2_free[2].set_color(CYAN)
        eq2_free[3].set_color(TEXT_WHITE)
        eq2_free[4].set_color(UT_BLUE)
        eq2_free[5].set_color(CYAN)

        # Stop 3 (Full-Canvas Prosthaphaeresis -> Corrected x2(t) & Framed DLF_res)
        eq3_top_ref = eq2_free.copy().scale(0.88).move_to([0.0, 2.28, 0.0]).set_opacity(0.75)

        eq3_prostha = MathTex(
            r"x_2(t)", r"=",
            r"-\frac{2r\,\delta_{\text{st}}}{1 - r^2}\cos\!\left(\frac{\pi}{2r}\right)",
            r"\sin\!\left[\omega_n\!\left(t - \frac{t_0}{2}\right)\right]",
            font_size=46,
        ).move_to([0.0, 0.75, 0.0])
        eq3_prostha[0].set_color(CYAN)
        eq3_prostha[1].set_color(TEXT_WHITE)
        eq3_prostha[2].set_color(CYAN)
        eq3_prostha[3].set_color(TEXT_OFFWH)

        brace_amp = Brace(eq3_prostha[2], DOWN, buff=0.08, color=UT_BLUE)
        lbl_ratio_note = MathTex(
            r"\frac{\omega_n t_0}{2}", r"=", r"\frac{\pi}{2r}", r"=", r"\pi\frac{t_0}{\tau_n}",
            font_size=36,
        ).next_to(brace_amp, DOWN, buff=0.10)
        lbl_ratio_note[0].set_color(GREEN)
        lbl_ratio_note[1].set_color(TEXT_WHITE)
        lbl_ratio_note[2].set_color(UT_BLUE)
        lbl_ratio_note[3].set_color(TEXT_WHITE)
        lbl_ratio_note[4].set_color(AMBER)

        eq3_dlf_box = MathTex(
            r"\mathbf{DLF}_{\text{res}}", r"=",
            r"\left|\frac{2\cos\!\left(\pi t_0/\tau_n\right)}{1 - \left(2t_0/\tau_n\right)^2}\right|",
            font_size=48,
        ).move_to([0.0, -2.20, 0.0]).set_z_index(2)
        eq3_dlf_box[0].set_color(CYAN)
        eq3_dlf_box[1].set_color(TEXT_WHITE)
        eq3_dlf_box[2].set_color(CYAN)

        box_dlf = RoundedRectangle(
            corner_radius=0.18,
            width=eq3_dlf_box.width + 0.90,
            height=eq3_dlf_box.height + 0.46,
            color=UT_BLUE,
            stroke_width=2.8,
            fill_color=BG_PANEL,
            fill_opacity=0.88,
        ).move_to(eq3_dlf_box).set_z_index(-1)

        # Stop 4 & Stop 5 Top Equations (Above Live Plot)
        eq4_top = MathTex(
            r"t > t_0", r"\implies", r"x_2(t)", r"\implies",
            r"\mathbf{DLF}_{\text{res}}", r"=",
            r"\left|\frac{2\cos(\pi t_0/\tau_n)}{1 - (2t_0/\tau_n)^2}\right|",
            font_size=42,
        ).move_to([0.0, 2.42, 0.0])
        eq4_top[0].set_color(CYAN)
        eq4_top[1].set_color(SLATE)
        eq4_top[2].set_color(CYAN)
        eq4_top[3].set_color(SLATE)
        eq4_top[4].set_color(CYAN)
        eq4_top[5].set_color(TEXT_WHITE)
        eq4_top[6].set_color(AMBER)

        eq5_cancel = MathTex(
            r"\frac{t_0}{\tau_n} \in \{1.5,\,2.5,\,3.5,\dots\}",
            r"\implies",
            r"\mathbf{DLF}_{\text{res}} = 0",
            r"\quad \big[x(t_0) = 0,\;\dot{x}(t_0) = 0\big]",
            font_size=42,
        ).move_to([0.0, 2.42, 0.0])
        eq5_cancel[0].set_color(AMBER)
        eq5_cancel[1].set_color(SLATE)
        eq5_cancel[2].set_color(GREEN)
        eq5_cancel[3].set_color(GREEN)

        # ==================================================================
        # TIMELINE CHOREOGRAPHY & EXACT CUEPOINTS
        # (3.0, 6.0, 8.5, 12.6, 16.0, 18.6, 21.8, 24.6, 29.0, 35.0)
        # ==================================================================

        # --- STOP 0 (0.0s -> 3.0s): Half-Sine Pulse Definition & Frequency Ratio ---
        self.play(FadeIn(title, shift=DOWN * 0.12), run_time=0.45)
        self.play(Write(eq0_pulse), run_time=1.10)
        self.play(
            FadeIn(axes_group),
            FadeIn(f_area_08),
            Create(f_curve_08),
            FadeIn(lbl_f0_08),
            run_time=0.90,
        )
        self.wait(0.55)  # Exact Cuepoint 0 = 3.00s

        # --- STOP 1 (3.0s -> 6.0s): Era 1 Closed-Form Forced Solution ---
        self.play(ReplacementTransform(eq0_pulse, eq0_era1), run_time=1.20)
        self.play(Create(x1_08), run_time=1.10)
        self.wait(0.70)  # Exact Cuepoint 1 = 6.00s

        # --- STOP 2 (6.0s -> 8.5s): Primary Peak Derivative Condition ---
        self.play(ReplacementTransform(eq0_era1, eq1_deriv), run_time=1.30)
        self.wait(1.20)  # Exact Cuepoint 2 = 8.50s

        # --- STOP 3 (8.5s -> 12.6s): Primary SRS Formula & Resonant Peak ---
        self.play(
            ReplacementTransform(eq1_deriv, eq1_primary),
            Create(boundary_08),
            FadeIn(lbl_t0_08),
            run_time=1.30,
        )
        self.play(
            Create(dash_h),
            Create(dash_v),
            FadeIn(lbl_y_177),
            FadeIn(halo_peak),
            FadeIn(dot_peak),
            FadeIn(lbl_peak, shift=UP * 0.08),
            run_time=1.10,
        )
        self.play(
            Flash(
                axes.c2p(t_peak, x_peak),
                color=CORAL,
                line_length=0.22,
                num_lines=8,
                flash_radius=0.34,
            ),
            run_time=0.70,
        )
        self.wait(1.00)  # Exact Cuepoint 3 = 12.60s

        # --- STOP 4 (12.6s -> 16.0s): Full-Canvas Cutoff State at t = t0 ---
        plot_static_all = VGroup(
            axes_group,
            f_area_08, f_curve_08, lbl_f0_08,
            x1_08, boundary_08, lbl_t0_08, peak_group,
        )
        self.play(
            FadeOut(plot_static_all),
            ReplacementTransform(eq1_primary, eq2_cutoff_cond),
            run_time=1.00,
        )
        self.play(Write(eq2_terminal), run_time=1.45)
        self.wait(0.95)  # Exact Cuepoint 4 = 16.00s

        # --- STOP 5 (16.0s -> 18.6s): Era 2 Free Vibration Substitution ---
        self.play(Write(eq2_free), run_time=1.50)
        self.wait(1.10)  # Exact Cuepoint 5 = 18.60s

        # --- STOP 6 (18.6s -> 21.8s): Prosthaphaeresis Trig Collapse -> x2(t) ---
        self.play(
            FadeOut(eq2_cutoff_cond),
            FadeOut(eq2_terminal),
            ReplacementTransform(eq2_free, eq3_top_ref),
            run_time=1.00,
        )
        self.play(Write(eq3_prostha), run_time=1.35)
        self.wait(0.85)  # Exact Cuepoint 6 = 21.80s

        # --- STOP 7 (21.8s -> 24.6s): Phase-Angle Brace & Framed DLF_res Theorem ---
        self.play(
            FadeIn(brace_amp),
            FadeIn(lbl_ratio_note),
            FadeIn(box_dlf),
            Write(eq3_dlf_box),
            run_time=1.60,
        )
        self.wait(1.20)  # Exact Cuepoint 7 = 24.60s

        # --- STOP 8 (24.6s -> 29.0s): Restore Plot -> Continuous Ringdown & Envelope ---
        self.play(
            FadeOut(eq3_top_ref),
            FadeOut(eq3_prostha),
            FadeOut(brace_amp),
            FadeOut(lbl_ratio_note),
            FadeOut(box_dlf),
            ReplacementTransform(eq3_dlf_box, eq4_top),
            FadeIn(plot_static_all),
            run_time=1.20,
        )
        self.play(Create(x2_08), run_time=1.40)
        self.play(
            Create(env_upper),
            Create(env_lower),
            FadeIn(res_peak_group, shift=UP * 0.08),
            run_time=0.95,
        )
        self.wait(0.85)  # Exact Cuepoint 8 = 29.00s

        # --- STOP 9 (29.0s -> 35.0s): Live ValueTracker Sweep t0/tau_n: 0.80 -> 1.50 ---
        self.play(
            FadeOut(env_upper),
            FadeOut(env_lower),
            FadeOut(res_peak_group),
            FadeOut(peak_group),
            ReplacementTransform(eq4_top, eq5_cancel),
            run_time=1.00,
        )
        # Swap static T0 = 0.80 geometry seamlessly to live ValueTracker curves
        self.remove(f_area_08, f_curve_08, lbl_f0_08, x1_08, x2_08, boundary_08, lbl_t0_08)
        self.add(
            f_area_live, f_curve_live, lbl_f0_live,
            x1_curve_live, x2_curve_live, boundary_live, lbl_t0_live,
        )
        self.play(
            T0_tracker.animate.set_value(T0_final),
            run_time=2.60,
            rate_func=smooth,
        )
        lbl_t0_live.clear_updaters()
        self.play(
            ReplacementTransform(lbl_t0_live, lbl_t0_exact),
            FadeIn(cancel_nodes, scale=1.20),
            FadeIn(lbl_zero_res, shift=UP * 0.10),
            tick_lbl_map[1.5].animate.set_color(GREEN),
            tick_lbl_map[2.5].animate.set_color(GREEN),
            run_time=1.00,
        )
        self.wait(1.40)  # Exact Cuepoint 9 = 35.00s
