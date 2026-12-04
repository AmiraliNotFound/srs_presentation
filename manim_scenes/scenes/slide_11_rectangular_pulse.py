"""
SLIDE-11: RectangularPulseScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 2 (Mathematical Theory & Derivations)
Allocated Time: 21:30 – 24:00 (150 s)

Pedagogical Storytelling, Animated Derivations & Live Physics:
  - Stop 0 (0.0s -> 4.0s):  Era 1 Duhamel integration -> closed-form delta_st(1 - cos w_n t) -> DLF_max = 2.0 + plot
  - Stop 1 (4.0s -> 7.6s):  Piecewise Primary SRS regime (t0 < tau_n/2 vs t0 >= tau_n/2) & boundary t0 = 1.25 tau_n
  - Stop 2 (7.6s -> 10.6s): Full-canvas Era 2 frozen integral int_0^{t0} -> delta_st[cos w_n(t-t0) - cos w_n t]
  - Stop 3 (10.6s -> 14.2s): Prosthaphaeresis trig identity (cos A - cos B) -> framed DLF_res = 2|sin(pi t0/tau_n)|
  - Stop 4 (14.2s -> 17.5s): Restore plot -> live Cyan residual wave for t0 = 1.25 tau_n & DLF_res = 1.41 crest
  - Stop 5 (17.5s -> 22.8s): Real-time ValueTracker sweep t0/tau_n: 1.25 -> 1.00 collapsing residual amplitude smoothly
                             to zero, lighting integer period nodes (1, 2, 3) & "Zero Residual" (DLF_res = 0)

Strict Guardrails Enforced:
  - Pure #000000 canvas, zero top header banners, floating 2-word title ("Rectangular Pulse")
  - <= 4 English words simultaneously on screen ("Rectangular Pulse", "Zero Residual")
  - Strict AGENTS.md palette (#FF644E, #FFB703, #58C4DD, #83C167, #0097F1, #FFFFFF, #B0B8C4)
  - 65" TV readability: main eqs >= 42-52pt, all secondary labels & axis ticks >= 34pt, strokes >= 2.6
"""

from manim import *
import numpy as np


class RectangularPulseScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        CORAL      = ManimColor("#FF644E")   # Era 1 forced response & DLF_max = 2.0
        AMBER      = ManimColor("#FFB703")   # Rectangular pulse F0 & t0/tau_n
        CYAN       = ManimColor("#58C4DD")   # Era 2 residual oscillation wave & DLF_res
        GREEN      = ManimColor("#83C167")   # Zero-residual nodes & DLF_res = 0
        UT_BLUE    = ManimColor("#0097F1")   # Highlight frame & derivation accents
        TEXT_WHITE = ManimColor("#FFFFFF")
        TEXT_OFFWH = ManimColor("#ECEFF4")
        SLATE      = ManimColor("#B0B8C4")
        DIM        = ManimColor("#475569")
        BG_PANEL   = ManimColor("#061220")

        # ------------------------------------------------------------------
        # 2. Floating 2-Word Title (Rule 1: zero banners/dividers)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Rectangular Pulse}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.48, 0.0])

        # ------------------------------------------------------------------
        # 3. Axes Geometry & Unobstructed >=34pt Ruler Ticks
        # ------------------------------------------------------------------
        axes = Axes(
            x_range=[0.0, 3.70, 0.5],
            y_range=[-1.55, 2.35, 1.0],
            x_length=10.30,
            y_length=4.05,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.6,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.14,
                "tip_height": 0.14,
            },
        )
        axes.shift([-4.65 - axes.c2p(0.0, 0.0)[0], -1.50 - axes.c2p(0.0, 0.0)[1], 0.0])

        lbl_y = MathTex(
            r"x/\delta_{\text{st}},\;F/F_0", font_size=34, color=SLATE
        ).next_to(axes.c2p(0.0, 2.35), UP, buff=0.14).shift(LEFT * 0.42)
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

        line_2 = DashedLine(
            axes.c2p(0.0, 2.0), axes.c2p(3.55, 2.0),
            dash_length=0.09, color=CORAL, stroke_width=1.8, stroke_opacity=0.45,
        )
        lbl_2 = MathTex(r"2.0", font_size=34, color=CORAL).next_to(
            axes.c2p(0.0, 2.0), LEFT, buff=0.18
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

        # Place time tick marks on y=0 axis and labels cleanly below bottom curve excursion (y = -3.44)
        y_tick_row = -3.44
        tick_marks = VGroup()
        tick_lbl_map = {}
        for val, text in [(0.5, r"0.5"), (1.0, r"1.0"), (2.0, r"2.0"), (3.0, r"3.0")]:
            tm = Line(axes.c2p(val, -0.07), axes.c2p(val, 0.07), stroke_width=2.0, color=SLATE)
            tl = MathTex(text, font_size=34, color=SLATE).move_to(
                [axes.c2p(val, 0.0)[0], y_tick_row, 0.0]
            )
            tick_marks.add(tm)
            tick_lbl_map[val] = tl
        x_tick_labels = VGroup(*tick_lbl_map.values())

        axes_group = VGroup(
            axes, lbl_y, lbl_t,
            line_1, lbl_1, line_2, lbl_2, lbl_0, line_neg1, lbl_neg1,
            tick_marks, x_tick_labels,
        )

        # ------------------------------------------------------------------
        # 4. Live ValueTracker Physics Engine (T0 = t0 / tau_n in [1.00, 1.25])
        # ------------------------------------------------------------------
        T0_tracker = ValueTracker(1.25)

        def make_f_area():
            t0v = T0_tracker.get_value()
            pts = [
                axes.c2p(0.0, 0.0),
                axes.c2p(0.0, 1.0),
                axes.c2p(t0v, 1.0),
                axes.c2p(t0v, 0.0),
            ]
            return Polygon(*pts, color=AMBER, stroke_width=0.0, fill_color=AMBER, fill_opacity=0.18)

        def make_f_outline():
            t0v = T0_tracker.get_value()
            return VMobject().set_points_as_corners([
                axes.c2p(0.0, 1.0),
                axes.c2p(t0v, 1.0),
                axes.c2p(t0v, 0.0),
            ]).set_color(AMBER).set_stroke(width=3.4)

        f_area_live = always_redraw(make_f_area)
        f_outline_live = always_redraw(make_f_outline)
        # Centered strictly inside [0, 1] x [0, 1] amber zone -> zero overlap with Coral arch (y=2.0 @ 0.5)
        lbl_f0 = MathTex(r"F_0", font_size=36, color=AMBER).move_to(axes.c2p(0.50, 0.50))

        def make_x1_curve():
            t0v = T0_tracker.get_value()
            ts = np.linspace(0.0, t0v, 140)
            pts = [axes.c2p(tv, 1.0 - np.cos(2.0 * np.pi * tv)) for tv in ts]
            return VMobject().set_points_smoothly(pts).set_color(CORAL).set_stroke(width=4.2)

        x1_curve_live = always_redraw(make_x1_curve)

        # Primary Peak at T = 0.5 (DLF_max = 2.0)
        dot_peak = Dot(axes.c2p(0.50, 2.0), color=CORAL, radius=0.085)
        halo_peak = Dot(axes.c2p(0.50, 2.0), color=CORAL, radius=0.20, fill_opacity=0.35)
        lbl_peak = MathTex(
            r"\mathbf{DLF}_{\max}", r"=", r"2.0", font_size=34
        ).next_to(dot_peak, UP, buff=0.14)
        lbl_peak[0].set_color(CORAL)
        lbl_peak[1].set_color(TEXT_WHITE)
        lbl_peak[2].set_color(CORAL)
        peak_group = VGroup(halo_peak, dot_peak, lbl_peak)

        # Dynamic vertical boundary line & pre-built fast numeric label tracking T0 cleanly
        def make_boundary_line():
            t0v = T0_tracker.get_value()
            alpha = float(np.clip((1.25 - t0v) / 0.25, 0.0, 1.0))
            col = interpolate_color(AMBER, GREEN, alpha)
            return DashedLine(
                axes.c2p(t0v, -1.50),
                axes.c2p(t0v, 2.36),
                dash_length=0.09,
                color=col,
                stroke_width=2.6,
            )

        boundary_live = always_redraw(make_boundary_line)

        t0_lhs = MathTex(r"t_0 =", font_size=34, color=AMBER)
        t0_num = DecimalNumber(1.25, num_decimal_places=2, font_size=34, color=AMBER)
        t0_rhs = MathTex(r"\tau_n", font_size=34, color=AMBER)
        last_t0_state = {"val": None}

        def update_t0_label(mob):
            t0v = round(float(T0_tracker.get_value()), 4)
            if last_t0_state["val"] == t0v:
                return
            last_t0_state["val"] = t0v
            alpha = float(np.clip((1.25 - t0v) / 0.25, 0.0, 1.0))
            col = interpolate_color(AMBER, GREEN, alpha)
            t0_num.set_value(t0v)
            mob.set_color(col)
            mob.arrange(RIGHT, buff=0.08, aligned_edge=DOWN)
            t0_rhs.align_to(t0_lhs[0], DOWN)
            mob.next_to(axes.c2p(t0v, 2.23), RIGHT, buff=0.12)

        lbl_t0_live = VGroup(t0_lhs, t0_num, t0_rhs)
        update_t0_label(lbl_t0_live)
        lbl_t0_live.add_updater(update_t0_label)

        lbl_t0_exact = MathTex(r"t_0 = \tau_n", font_size=36, color=GREEN).next_to(
            axes.c2p(1.00, 2.23), RIGHT, buff=0.12
        )

        # Dynamic Era 2 residual curve tracking T0 in real time!
        def make_x2_curve():
            t0v = T0_tracker.get_value()
            alpha = float(np.clip((1.25 - t0v) / 0.25, 0.0, 1.0))
            col = interpolate_color(CYAN, GREEN, alpha)
            ts = np.linspace(t0v, 3.55, 240)
            amp = 2.0 * np.sin(np.pi * t0v)
            vals = amp * np.sin(2.0 * np.pi * (ts - t0v * 0.5))
            pts = [axes.c2p(tv, xv) for tv, xv in zip(ts, vals)]
            return VMobject().set_points_smoothly(pts).set_color(col).set_stroke(width=4.2)

        x2_curve_live = always_redraw(make_x2_curve)

        # Initial t0 = 1.25 envelope & single unobstructed crest label
        env_upper = DashedLine(
            axes.c2p(1.25, 1.414), axes.c2p(3.55, 1.414),
            dash_length=0.09, color=CYAN, stroke_width=2.0, stroke_opacity=0.80,
        )
        env_lower = DashedLine(
            axes.c2p(1.25, -1.414), axes.c2p(3.55, -1.414),
            dash_length=0.09, color=CYAN, stroke_width=2.0, stroke_opacity=0.80,
        )
        dot_res_peak = Dot(axes.c2p(2.375, 1.414), color=CYAN, radius=0.085)
        halo_res_peak = Dot(
            axes.c2p(2.375, 1.414), color=CYAN, radius=0.19, fill_opacity=0.35
        )
        lbl_res_peak = MathTex(
            r"\mathbf{DLF}_{\text{res}}", r"=", r"1.41", font_size=34
        ).next_to(dot_res_peak, UP, buff=0.12)
        lbl_res_peak[0].set_color(CYAN)
        lbl_res_peak[1].set_color(TEXT_WHITE)
        lbl_res_peak[2].set_color(CYAN)
        res_peak_group = VGroup(halo_res_peak, dot_res_peak, lbl_res_peak)

        # Stop 5 Green Cancellation Nodes at T = 1.0, 2.0, 3.0
        cancel_nodes = VGroup()
        for tnode, rad in [(1.0, 0.095), (2.0, 0.08), (3.0, 0.08)]:
            cancel_nodes.add(
                Dot(axes.c2p(tnode, 0.0), color=GREEN, radius=rad * 2.2, fill_opacity=0.40),
                Dot(axes.c2p(tnode, 0.0), color=GREEN, radius=rad),
            )
        lbl_zero_res = Tex(r"\textbf{Zero Residual}", font_size=36, color=GREEN).next_to(
            axes.c2p(2.30, 0.0), UP, buff=0.28
        )

        # ------------------------------------------------------------------
        # 5. Stop 0 & Stop 1 Equations (Era 1 Duhamel Integration & Primary Branches)
        # ------------------------------------------------------------------
        d_eq0_duhamel = MathTex(
            r"x_1(t)", r"=", r"\frac{F_0}{m\omega_n}", r"\int_0^t", r"\sin\omega_n(t - \tau)", r"\,d\tau",
            font_size=46,
        ).move_to([0.0, 2.44, 0.0])
        d_eq0_duhamel[0].set_color(CORAL)
        d_eq0_duhamel[1].set_color(TEXT_WHITE)
        d_eq0_duhamel[2].set_color(AMBER)
        d_eq0_duhamel[3].set_color(CORAL)
        d_eq0_duhamel[4].set_color(CYAN)
        d_eq0_duhamel[5].set_color(CORAL)

        d_eq0_closed = MathTex(
            r"0 \le t \le t_0", r"\implies",
            r"x_1(t)", r"=", r"\delta_{\text{st}}(1 - \cos\omega_n t)",
            r"\implies",
            r"\mathbf{DLF}_{\max}", r"=", r"2.0",
            font_size=42,
        ).move_to([0.0, 2.44, 0.0])
        d_eq0_closed[0].set_color(AMBER)
        d_eq0_closed[1].set_color(SLATE)
        d_eq0_closed[2].set_color(CORAL)
        d_eq0_closed[3].set_color(TEXT_WHITE)
        d_eq0_closed[4].set_color(CORAL)
        d_eq0_closed[5].set_color(SLATE)
        d_eq0_closed[6].set_color(CORAL)
        d_eq0_closed[7].set_color(TEXT_WHITE)
        d_eq0_closed[8].set_color(CORAL)

        d_eq1_primary = MathTex(
            r"\mathbf{DLF}_{\text{primary}}", r"=",
            r"\begin{cases}"
            r"1 - \cos\!\left(\frac{2\pi t_0}{\tau_n}\right), & t_0 < \frac{\tau_n}{2} \\"
            r"2.0, & t_0 \ge \frac{\tau_n}{2}"
            r"\end{cases}",
            font_size=40,
        ).move_to([0.0, 2.40, 0.0])
        d_eq1_primary[0].set_color(CORAL)
        d_eq1_primary[1].set_color(TEXT_WHITE)
        d_eq1_primary[2].set_color(TEXT_OFFWH)

        # ------------------------------------------------------------------
        # 6. Stops 2 & 3 Elements: Full-Canvas Era 2 Prosthaphaeresis Derivation
        # ------------------------------------------------------------------
        d_eq2_int = MathTex(
            r"t > t_0", r"\implies",
            r"x_2(t)", r"=", r"\frac{F_0}{m\omega_n}", r"\int_0^{t_0}", r"\sin\omega_n(t - \tau)", r"\,d\tau",
            font_size=46,
        ).move_to([0.0, 2.15, 0.0])
        d_eq2_int[0].set_color(CYAN)
        d_eq2_int[1].set_color(SLATE)
        d_eq2_int[2].set_color(CYAN)
        d_eq2_int[3].set_color(TEXT_WHITE)
        d_eq2_int[4].set_color(AMBER)
        d_eq2_int[5].set_color(UT_BLUE)
        d_eq2_int[6].set_color(CYAN)
        d_eq2_int[7].set_color(UT_BLUE)

        d_eq2_cos = MathTex(
            r"x_2(t)", r"=", r"\delta_{\text{st}}",
            r"\big[\cos\omega_n(t - t_0) - \cos\omega_n t\big]",
            font_size=48,
        ).move_to([0.0, 0.25, 0.0])
        d_eq2_cos[0].set_color(CYAN)
        d_eq2_cos[1].set_color(TEXT_WHITE)
        d_eq2_cos[2].set_color(AMBER)
        d_eq2_cos[3].set_color(CYAN)

        d_eq3_cos_top = d_eq2_cos.copy().scale(0.92).move_to([0.0, 2.22, 0.0]).set_opacity(0.75)

        d_eq3_prostha = MathTex(
            r"x_2(t)", r"=", r"2\,\delta_{\text{st}}\,",
            r"\sin\!\left(\pi\frac{t_0}{\tau_n}\right)",
            r"\,\sin\!\left(\omega_n t - \pi\frac{t_0}{\tau_n}\right)",
            font_size=46,
        ).move_to([0.0, 0.65, 0.0])
        d_eq3_prostha[0].set_color(CYAN)
        d_eq3_prostha[1].set_color(TEXT_WHITE)
        d_eq3_prostha[2].set_color(AMBER)
        d_eq3_prostha[3].set_color(CYAN)
        d_eq3_prostha[4].set_color(TEXT_OFFWH)

        brace_env = Brace(VGroup(d_eq3_prostha[2], d_eq3_prostha[3]), DOWN, buff=0.08, color=UT_BLUE)

        d_eq3_dlf_box = MathTex(
            r"\mathbf{DLF}_{\text{res}}", r"=",
            r"2\left|\sin\!\left(\pi\frac{t_0}{\tau_n}\right)\right|",
            font_size=52,
        ).move_to([0.0, -1.65, 0.0]).set_z_index(2)
        d_eq3_dlf_box[0].set_color(CYAN)
        d_eq3_dlf_box[1].set_color(TEXT_WHITE)
        d_eq3_dlf_box[2].set_color(CYAN)

        box_dlf = RoundedRectangle(
            corner_radius=0.18,
            width=d_eq3_dlf_box.width + 0.90,
            height=d_eq3_dlf_box.height + 0.56,
            color=UT_BLUE,
            stroke_width=2.8,
            fill_color=BG_PANEL,
            fill_opacity=0.88,
        ).move_to(d_eq3_dlf_box).set_z_index(-1)

        # ------------------------------------------------------------------
        # 7. Stops 4 & 5 Top Equations (Above Live Cancellation Plot)
        # ------------------------------------------------------------------
        d_eq4_top = MathTex(
            r"t > t_0", r"\implies", r"x_2(t)", r"\implies",
            r"\mathbf{DLF}_{\text{res}}", r"=",
            r"2\left|\sin\!\left(\pi\frac{t_0}{\tau_n}\right)\right|",
            font_size=44,
        ).move_to([0.0, 2.44, 0.0])
        d_eq4_top[0].set_color(CYAN)
        d_eq4_top[1].set_color(SLATE)
        d_eq4_top[2].set_color(CYAN)
        d_eq4_top[3].set_color(SLATE)
        d_eq4_top[4].set_color(CYAN)
        d_eq4_top[5].set_color(TEXT_WHITE)
        d_eq4_top[6].set_color(AMBER)

        d_eq5_cancel = MathTex(
            r"\frac{t_0}{\tau_n} \in \{1, 2, 3, \dots\}",
            r"\implies",
            r"\mathbf{DLF}_{\text{res}} = 0",
            r"\quad \big[x(t_0) = 0,\;\dot{x}(t_0) = 0\big]",
            font_size=40,
        ).move_to([0.0, 2.44, 0.0])
        d_eq5_cancel[0].set_color(AMBER)
        d_eq5_cancel[1].set_color(SLATE)
        d_eq5_cancel[2].set_color(GREEN)
        d_eq5_cancel[3].set_color(GREEN)

        # ==================================================================
        # TIMELINE CHOREOGRAPHY & EXACT CUEPOINTS (4.0, 7.6, 10.6, 14.2, 17.5, 22.8)
        # ==================================================================

        # --- STOP 0 (0.0s -> 4.0s): Era 1 Duhamel Integration -> DLF_max = 2.0 ---
        self.play(FadeIn(title, shift=DOWN * 0.12), run_time=0.45)
        self.play(Write(d_eq0_duhamel), run_time=0.85)
        self.play(
            ReplacementTransform(d_eq0_duhamel, d_eq0_closed),
            FadeIn(axes_group),
            run_time=0.90,
        )
        self.play(
            FadeIn(f_area_live),
            FadeIn(f_outline_live),
            FadeIn(lbl_f0),
            Create(x1_curve_live),
            run_time=1.00,
        )
        self.play(FadeIn(peak_group, shift=UP * 0.10), run_time=0.40)
        self.wait(0.40)  # Exact Cuepoint 0 = 4.00s

        # --- STOP 1 (4.0s -> 7.6s): Piecewise Primary Regime & Boundary t0 = 1.25 tau_n ---
        self.play(
            ReplacementTransform(d_eq0_closed, d_eq1_primary),
            Create(boundary_live),
            FadeIn(lbl_t0_live),
            run_time=1.20,
        )
        self.wait(2.40)  # Exact Cuepoint 1 = 7.60s

        # --- STOP 2 (7.6s -> 10.6s): Full-Canvas Frozen Integral -> [cos(t-t0) - cos(t)] ---
        plot_step1_all = VGroup(
            axes_group, f_area_live, f_outline_live, lbl_f0,
            x1_curve_live, peak_group, boundary_live, lbl_t0_live,
        )
        self.play(
            FadeOut(plot_step1_all),
            ReplacementTransform(d_eq1_primary, d_eq2_int),
            run_time=0.90,
        )
        self.play(
            Write(d_eq2_cos),
            run_time=1.15,
        )
        self.wait(0.95)  # Exact Cuepoint 2 = 10.60s

        # --- STOP 3 (10.6s -> 14.2s): Prosthaphaeresis Identity -> Framed DLF_res Theorem ---
        self.play(
            FadeOut(d_eq2_int),
            ReplacementTransform(d_eq2_cos, d_eq3_cos_top),
            run_time=0.75,
        )
        self.play(
            Write(d_eq3_prostha),
            run_time=1.05,
        )
        self.play(
            FadeIn(brace_env),
            FadeIn(box_dlf),
            Write(d_eq3_dlf_box),
            run_time=1.15,
        )
        self.wait(0.65)  # Exact Cuepoint 3 = 14.20s

        # --- STOP 4 (14.2s -> 17.5s): Restore Plot -> Residual Wave & 1.41 Envelope ---
        self.play(
            FadeOut(d_eq3_cos_top),
            FadeOut(d_eq3_prostha),
            FadeOut(brace_env),
            FadeOut(box_dlf),
            ReplacementTransform(d_eq3_dlf_box, d_eq4_top),
            FadeIn(plot_step1_all),
            run_time=1.05,
        )
        self.play(
            Create(x2_curve_live),
            run_time=1.10,
        )
        self.play(
            Create(env_upper),
            Create(env_lower),
            FadeIn(res_peak_group, shift=UP * 0.10),
            run_time=0.70,
        )
        self.wait(0.45)  # Exact Cuepoint 4 = 17.50s

        # --- STOP 5 (17.5s -> 22.8s): Real-Time ValueTracker Cancellation t0/tau_n: 1.25 -> 1.00 ---
        self.play(
            FadeOut(env_upper),
            FadeOut(env_lower),
            FadeOut(res_peak_group),
            ReplacementTransform(d_eq4_top, d_eq5_cancel),
            run_time=0.80,
        )
        # Re-add live updaters cleanly since VGroup(plot_step1_all) contains them and x2_curve_live is active
        self.play(
            T0_tracker.animate.set_value(1.00),
            run_time=2.20,
            rate_func=smooth,
        )
        # Snap exact green t_0 = tau_n label, light integer period nodes, and green bottom ticks
        lbl_t0_live.clear_updaters()
        self.play(
            ReplacementTransform(lbl_t0_live, lbl_t0_exact),
            FadeIn(cancel_nodes, scale=1.20),
            FadeIn(lbl_zero_res, shift=UP * 0.10),
            tick_lbl_map[1.0].animate.set_color(GREEN),
            tick_lbl_map[2.0].animate.set_color(GREEN),
            tick_lbl_map[3.0].animate.set_color(GREEN),
            run_time=0.95,
        )
        self.wait(1.35)  # Exact Cuepoint 5 = 22.80s
