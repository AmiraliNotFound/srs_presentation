"""
SLIDE-13: SRSConstructionScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 2 (Mathematical Theory & Derivations)
Allocated Time: 26:30 – 28:30 (120 s)

Pedagogical Storytelling & Live Physics (6 Presenter-Paced Stops):
  - Stop 0 (0.0s -> 4.2s):  3 stacked horizontal SDOF resonators (t0/tau_n = 0.35, 0.80, 2.00)
                             sharing the half-sine shock pulse F(t) = F0 sin(pi*t/t0)
  - Stop 1 (4.2s -> 9.4s):  Real-time shock simulation (u = t/t0: 0 -> 2.5): oscillators vibrate
                             at true relative frequencies while normalized traces highlight
                             Era 2 Residual peak (1.25) vs Era 1 Primary peaks (1.77, 1.27)
  - Stop 2 (9.4s -> 14.5s): Spectrum Plane (t0/tau_n vs DLF), Master DLF definition, and clean
                             dot projections onto (0.35, 1.25), (0.80, 1.77), (2.00, 1.27)
  - Stop 3 (14.5s -> 18.8s): Primary SRS definition & Amber curve (max over 0 <= t <= t0)
  - Stop 4 (18.8s -> 23.0s): Residual SRS definition & dashed Cyan curve (nodes at 1.5, 2.5)
  - Stop 5 (23.0s -> 28.6s): Composite Maximax envelope (bold Coral over Amber Primary dashes
                             & Cyan Residual dashes) + SRS_max = max(Primary, Residual)

Strict Guardrails Enforced:
  - Pure #000000 canvas, zero top header banners, floating 3-word title ("Constructing the SRS")
  - <= 6 English words simultaneously ("Constructing the SRS", "Primary", "Residual", "Maximax")
  - Strict AGENTS.md palette (#FF644E, #FFB703, #58C4DD, #0097F1, #83C167, #FFFFFF, #B0B8C4)
  - 65" TV readability: main eqs >= 40-44pt, all labels/ticks >= 34pt, waveforms >= 3.2-5.0
"""

from manim import *
import numpy as np


def make_h_spring(start_pt, end_pt, num_coils=6, height=0.28, color=WHITE, stroke_width=2.5):
    """Generates a clean horizontal zigzag spring VMobject between start_pt and end_pt."""
    lead = 0.14
    sx = start_pt[0] + lead
    ex = end_pt[0] - lead
    y0 = start_pt[1]
    span = max(ex - sx, 0.20)
    pts = [np.array(start_pt), np.array([sx, y0, 0.0])]
    n_pts = num_coils * 2
    for i in range(n_pts):
        frac = (i + 0.5) / n_pts
        x = sx + frac * span
        side = 1 if (i % 2 == 0) else -1
        y = y0 + side * (height / 2.0)
        pts.append(np.array([x, y, 0.0]))
    pts.append(np.array([ex, y0, 0.0]))
    pts.append(np.array(end_pt))
    return VMobject().set_points_as_corners(pts).set_color(color).set_stroke(width=stroke_width)


class SRSConstructionScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        CORAL      = ManimColor("#FF644E")   # Maximax Envelope & Resonant Row (t0/tau_n = 0.80)
        AMBER      = ManimColor("#FFB703")   # Primary SRS Curve & Half-Sine Shock Pulse F(t)
        CYAN       = ManimColor("#58C4DD")   # Residual SRS Curve & Flexible Row (t0/tau_n = 0.35)
        UT_BLUE    = ManimColor("#0097F1")   # Stiff Row (t0/tau_n = 2.00) & Delta_st accent
        GREEN      = ManimColor("#83C167")   # Zero-node / secondary accent
        TEXT_WHITE = ManimColor("#FFFFFF")
        TEXT_OFFWH = ManimColor("#ECEFF4")
        SLATE      = ManimColor("#B0B8C4")
        DIM        = ManimColor("#475569")
        BORDER_MID = ManimColor("#334155")

        # ------------------------------------------------------------------
        # 2. Floating 3-Word Title (Rule 1: zero banners/dividers)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Constructing the SRS}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.48, 0.0])

        # ------------------------------------------------------------------
        # 3. Physics Evaluators (Exact Half-Sine Normalized Time History)
        # ------------------------------------------------------------------
        def eval_history(u_arr, T0):
            r = 1.0 / (2.0 * T0)
            u_arr = np.asarray(u_arr, dtype=float)
            out = np.zeros_like(u_arr)
            m1 = u_arr <= 1.0
            if np.any(m1):
                u1 = u_arr[m1]
                out[m1] = (1.0 / (1.0 - r**2)) * (
                    np.sin(np.pi * u1) - r * np.sin(2.0 * np.pi * T0 * u1)
                )
            m2 = u_arr > 1.0
            if np.any(m2):
                u2 = u_arr[m2]
                out[m2] = -(2.0 * r / (1.0 - r**2)) * np.cos(np.pi * T0) * np.sin(
                    2.0 * np.pi * T0 * (u2 - 0.5)
                )
            return out

        def srs_curves_data(T_arr):
            pri, res, mx = [], [], []
            for T in T_arr:
                r = 1.0 / (2.0 * T)
                if np.isclose(T, 0.5, atol=1e-3):
                    u_f = np.linspace(0.0, 1.0, 400)
                    x1 = 0.5 * (np.sin(np.pi * u_f) - np.pi * u_f * np.cos(np.pi * u_f))
                    p = float(np.max(np.abs(x1)))
                    rs = 0.5 * np.pi
                else:
                    u_f = np.linspace(0.0, 1.0, 400)
                    x1 = (1.0 / (1.0 - r**2)) * (
                        np.sin(np.pi * u_f) - r * np.sin(2.0 * np.pi * T * u_f)
                    )
                    p = float(np.max(np.abs(x1)))
                    rs = float(abs((2.0 * r / (1.0 - r**2)) * np.cos(np.pi * T)))
                pri.append(p)
                res.append(rs)
                mx.append(max(p, rs))
            return np.array(pri), np.array(res), np.array(mx)

        # ------------------------------------------------------------------
        # 4. Left Stage: 3 Stacked SDOF Resonators & Live Time Histories
        # ------------------------------------------------------------------
        # Shared forcing equation tag above left bank (zero English words)
        pulse_tag = MathTex(
            r"F(t)", r"=", r"F_0 \sin\!\left(\frac{\pi t}{t_0}\right)",
            font_size=36,
        ).move_to([-3.65, 2.38, 0.0])
        pulse_tag[0].set_color(AMBER)
        pulse_tag[1].set_color(TEXT_WHITE)
        pulse_tag[2].set_color(AMBER)

        row_configs = [
            {"T0": 0.35, "y_c":  1.05, "coils":  4, "col": CYAN,    "lbl": r"t_0/\tau_n = 0.35", "peak_u": 1.214, "peak_v": 1.246, "peak_str": r"1.25"},
            {"T0": 0.80, "y_c": -0.55, "coils":  7, "col": CORAL,   "lbl": r"t_0/\tau_n = 0.80", "peak_u": 0.769, "peak_v": 1.768, "peak_str": r"1.77"},
            {"T0": 2.00, "y_c": -2.15, "coils": 11, "col": UT_BLUE, "lbl": r"t_0/\tau_n = 2.00", "peak_u": 0.401, "peak_v": 1.268, "peak_str": r"1.27"},
        ]

        # Resonator horizontal coordinates
        x_wall = -6.42
        x_m_eq = -5.18
        m_w, m_h = 0.50, 0.42
        disp_scale = 0.21  # maps normalized x/delta_st = 1.77 -> 0.37 horizontal travel

        # Trace horizontal coordinates (u = t/t0 in [0.0, 2.5])
        x_tr0 = -4.25
        x_tr1 = -0.85
        u_max = 2.50
        tr_y_scale = 0.24  # maps +/-1.77 -> +/-0.425 around y_base

        def u_to_x(u_val):
            return x_tr0 + (u_val / u_max) * (x_tr1 - x_tr0)

        x_t0_line = u_to_x(1.0)

        # Shared translucent Amber pulse shade behind trace region [0 <= u <= 1]
        pulse_band = Rectangle(
            width=x_t0_line - x_tr0,
            height=4.45,
            stroke_width=0.0,
            fill_color=AMBER,
            fill_opacity=0.11,
        ).move_to([(x_tr0 + x_t0_line) * 0.5, -0.58, 0.0])

        t0_v_line = DashedLine(
            [x_t0_line, -2.80, 0.0],
            [x_t0_line,  1.65, 0.0],
            dash_length=0.09,
            color=AMBER,
            stroke_width=2.0,
            stroke_opacity=0.75,
        )
        lbl_t0_left = MathTex(r"t_0", font_size=34, color=AMBER).next_to(
            [x_t0_line, -2.80, 0.0], DOWN, buff=0.14
        )
        lbl_t_left = MathTex(r"t", font_size=34, color=SLATE).next_to(
            [x_tr1, -2.25, 0.0], RIGHT, buff=0.12
        )

        row_static_frames = VGroup()
        init_resonators = []
        final_resonators = []
        final_traces = []
        row_peak_dots = []
        row_peak_labels = []

        def build_resonator(cfg, u_val):
            y_m = cfg["y_c"] - 0.14
            x_norm = float(eval_history(u_val, cfg["T0"]))
            x_m = x_m_eq + (x_norm / 1.77) * disp_scale
            sp = make_h_spring(
                [x_wall, y_m, 0.0],
                [x_m - m_w * 0.5, y_m, 0.0],
                num_coils=cfg["coils"],
                height=0.26,
                color=cfg["col"],
                stroke_width=2.4,
            )
            box = RoundedRectangle(
                width=m_w, height=m_h, corner_radius=0.07,
                color=cfg["col"], stroke_width=2.4,
                fill_color=cfg["col"], fill_opacity=0.22,
            ).move_to([x_m, y_m, 0.0])
            txt_m = MathTex(r"m", font_size=26, color=TEXT_WHITE).move_to([x_m, y_m, 0.0])
            return VGroup(sp, box, txt_m)

        def build_trace(cfg, u_end):
            y_base = cfg["y_c"] - 0.14
            u_end_clamped = max(float(u_end), 0.02)
            us = np.linspace(0.0, u_end_clamped, max(int(u_end_clamped * 90), 8))
            xs = eval_history(us, cfg["T0"])
            pts = [np.array([u_to_x(uv), y_base + xv * tr_y_scale, 0.0]) for uv, xv in zip(us, xs)]
            return VMobject().set_points_smoothly(pts).set_color(cfg["col"]).set_stroke(width=3.4)

        for cfg in row_configs:
            y_m = cfg["y_c"] - 0.14
            # Rigid left anchor wall + hatches
            wall_v = Line([x_wall, y_m - 0.30, 0.0], [x_wall, y_m + 0.30, 0.0], color=SLATE, stroke_width=2.6)
            hatches = VGroup(*[
                Line([x_wall - 0.12, y_m - 0.28 + k * 0.11, 0.0], [x_wall, y_m - 0.18 + k * 0.11, 0.0], color=DIM, stroke_width=1.4)
                for k in range(6)
            ])
            # Row parameter label cleanly above resonator (zero curve overlap)
            lbl_row = MathTex(cfg["lbl"], font_size=34, color=cfg["col"]).move_to(
                [-5.45, cfg["y_c"] + 0.44, 0.0]
            )
            # Trace horizontal baseline & subtle left tick
            tr_axis = Arrow(
                [x_tr0, y_m, 0.0], [x_tr1 + 0.12, y_m, 0.0],
                buff=0.0, color=BORDER_MID, stroke_width=2.0,
                max_tip_length_to_length_ratio=0.04,
            )
            row_static_frames.add(VGroup(wall_v, hatches, lbl_row, tr_axis))

            init_resonators.append(build_resonator(cfg, 0.0))
            final_resonators.append(build_resonator(cfg, u_max))
            final_traces.append(build_trace(cfg, u_max))

            # Peak dot & value callout cleanly above trace crest (clear of t0 dashed line)
            p_pt = np.array([u_to_x(cfg["peak_u"]), y_m + cfg["peak_v"] * tr_y_scale, 0.0])
            p_dot = Dot(p_pt, color=cfg["col"], radius=0.08)
            p_halo = Dot(p_pt, color=cfg["col"], radius=0.18, fill_opacity=0.35)
            p_lbl = MathTex(cfg["peak_str"], font_size=34, color=cfg["col"]).next_to(
                p_dot, UP, buff=0.14
            )
            if abs(cfg["T0"] - 0.35) < 1e-3:
                p_lbl.shift(RIGHT * 0.20)
            elif abs(cfg["T0"] - 0.80) < 1e-3:
                p_lbl.shift(LEFT * 0.20)
            row_peak_dots.append(VGroup(p_halo, p_dot))
            row_peak_labels.append(p_lbl)

        # Live u_tracker for Stop 1 real-time shock animation
        u_tracker = ValueTracker(0.0)
        live_resonators = [
            always_redraw(lambda c=cfg: build_resonator(c, u_tracker.get_value()))
            for cfg in row_configs
        ]
        live_traces = [
            always_redraw(lambda c=cfg: build_trace(c, u_tracker.get_value()))
            for cfg in row_configs
        ]

        # ------------------------------------------------------------------
        # 5. Right Stage: Spectrum Plane & Exact SRS Curves
        # ------------------------------------------------------------------
        axes = Axes(
            x_range=[0.0, 3.15, 0.5],
            y_range=[0.0, 2.15, 0.5],
            x_length=5.35,
            y_length=3.65,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.6,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.14,
                "tip_height": 0.14,
            },
        )
        axes.shift([0.65 - axes.c2p(0.0, 0.0)[0], -2.55 - axes.c2p(0.0, 0.0)[1], 0.0])

        lbl_x = MathTex(r"t_0/\tau_n", font_size=34, color=SLATE).next_to(
            axes.c2p(3.15, 0.0), RIGHT, buff=0.12
        )
        lbl_y = MathTex(r"\mathbf{DLF}", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 2.15), UP, buff=0.14
        )

        line_1 = DashedLine(
            axes.c2p(0.0, 1.0), axes.c2p(3.05, 1.0),
            dash_length=0.09, color=DIM, stroke_width=1.6,
        )
        lbl_1 = MathTex(r"1.0", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 1.0), LEFT, buff=0.16
        )
        lbl_2 = MathTex(r"2.0", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 2.0), LEFT, buff=0.16
        )
        lbl_0 = MathTex(r"0", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 0.0), LEFT, buff=0.16
        )

        x_ticks = VGroup()
        for val, txt in [
            (0.5, r"0.5"), (1.0, r"1.0"), (1.5, r"1.5"),
            (2.0, r"2.0"), (2.5, r"2.5"), (3.0, r"3.0"),
        ]:
            tm = Line(axes.c2p(val, -0.06), axes.c2p(val, 0.06), stroke_width=2.0, color=SLATE)
            tl = MathTex(txt, font_size=34, color=SLATE).next_to(
                axes.c2p(val, 0.0), DOWN, buff=0.22
            )
            x_ticks.add(tm, tl)

        axes_group = VGroup(axes, lbl_x, lbl_y, line_1, lbl_0, lbl_1, lbl_2, x_ticks)

        # Sample points projected onto Spectrum Plane
        sample_dots = VGroup()
        sample_guides = VGroup()
        target_coords = []
        for cfg in row_configs:
            t_v = cfg["T0"]
            d_v = cfg["peak_v"]
            pt = axes.c2p(t_v, d_v)
            target_coords.append(pt)
            dot = Dot(pt, color=cfg["col"], radius=0.085).set_z_index(4)
            halo = Dot(pt, color=cfg["col"], radius=0.20, fill_opacity=0.35).set_z_index(3)
            dv = DashedLine(pt, axes.c2p(t_v, 0.0), dash_length=0.07, color=cfg["col"], stroke_width=1.6, stroke_opacity=0.65)
            dh = DashedLine(axes.c2p(0.0, d_v), pt, dash_length=0.07, color=cfg["col"], stroke_width=1.6, stroke_opacity=0.65)
            sample_dots.add(VGroup(halo, dot))
            sample_guides.add(VGroup(dv, dh))

        lbl_peak_srs = MathTex(
            r"\mathbf{DLF}_{\max}", r"\approx", r"1.77", font_size=34
        ).next_to(target_coords[1], UP, buff=0.26).shift(RIGHT * 0.30)
        lbl_peak_srs[0].set_color(CORAL)
        lbl_peak_srs[1].set_color(TEXT_WHITE)
        lbl_peak_srs[2].set_color(CORAL)

        # Exact SRS curves across [0.04, 3.05]
        T_dom = np.linspace(0.04, 3.05, 340)
        pri_vals, res_vals, max_vals = srs_curves_data(T_dom)

        pri_pts = [axes.c2p(t, p) for t, p in zip(T_dom, pri_vals)]
        res_pts = [axes.c2p(t, r) for t, r in zip(T_dom, res_vals)]
        max_pts = [axes.c2p(t, m) for t, m in zip(T_dom, max_vals)]

        pri_solid = VMobject().set_points_smoothly(pri_pts).set_color(AMBER).set_stroke(width=3.6).set_z_index(2)
        pri_dashed = DashedVMobject(
            VMobject().set_points_smoothly(pri_pts), num_dashes=42, dashed_ratio=0.58
        ).set_color(AMBER).set_stroke(width=3.2).set_z_index(3)

        res_curve = DashedVMobject(
            VMobject().set_points_smoothly(res_pts), num_dashes=42, dashed_ratio=0.62
        ).set_color(CYAN).set_stroke(width=3.4).set_z_index(2)

        max_curve = VMobject().set_points_smoothly(max_pts).set_color(CORAL).set_stroke(width=5.2).set_z_index(2)

        # Unobstructed >=34pt curve tags
        lbl_pri = Tex(r"\textbf{Primary}", font_size=34, color=AMBER).move_to(
            axes.c2p(2.45, 1.48)
        )
        lbl_res = Tex(r"\textbf{Residual}", font_size=34, color=CYAN).move_to(
            axes.c2p(2.48, 0.76)
        )
        lbl_max = Tex(r"\textbf{Maximax}", font_size=34, color=CORAL).next_to(
            target_coords[1], UP, buff=0.28
        )

        # ------------------------------------------------------------------
        # 6. Upper-Right Mathematical Equations (Exact Token & Glyph Colors)
        # ------------------------------------------------------------------
        eq_master = MathTex(
            r"\mathbf{DLF}", r"\!\left(", r"\frac{t_0}{\tau_n}", r"\right)",
            r"=",
            r"\frac{\max_{t \ge 0}|x(t)|}{\delta_{\text{st}}}",
            font_size=44,
        ).move_to([3.35, 2.38, 0.0])
        eq_master[0].set_color(CORAL)
        eq_master[1:5].set_color(TEXT_WHITE)
        eq_master[5][:12].set_color(AMBER)     # \max_{t >= 0}|x(t)|
        eq_master[5][12].set_color(TEXT_WHITE) # fraction bar
        eq_master[5][13:].set_color(UT_BLUE)   # \delta_{st}

        eq_pri = MathTex(
            r"\mathbf{DLF}_{\text{primary}}",
            r"=",
            r"\max_{0 \le t \le t_0}",
            r"\frac{|x(t)|}{\delta_{\text{st}}}",
            font_size=42,
        ).move_to([3.35, 2.38, 0.0])
        eq_pri[0].set_color(AMBER)
        eq_pri[1].set_color(TEXT_WHITE)
        eq_pri[2].set_color(AMBER)
        eq_pri[3][:6].set_color(AMBER)         # |x(t)|
        eq_pri[3][6].set_color(TEXT_WHITE)     # fraction bar
        eq_pri[3][7:].set_color(UT_BLUE)       # \delta_{st}

        eq_res = MathTex(
            r"\mathbf{DLF}_{\text{res}}",
            r"=",
            r"\max_{t > t_0}",
            r"\frac{|x(t)|}{\delta_{\text{st}}}",
            font_size=42,
        ).move_to([3.35, 2.38, 0.0])
        eq_res[0].set_color(CYAN)
        eq_res[1].set_color(TEXT_WHITE)
        eq_res[2].set_color(CYAN)
        eq_res[3][:6].set_color(CYAN)          # |x(t)|
        eq_res[3][6].set_color(TEXT_WHITE)     # fraction bar
        eq_res[3][7:].set_color(UT_BLUE)       # \delta_{st}

        eq_max = MathTex(
            r"\mathbf{SRS}_{\max}",
            r"=",
            r"\max\!\big(",
            r"\mathbf{DLF}_{\text{primary}}",
            r",\,",
            r"\mathbf{DLF}_{\text{res}}",
            r"\big)",
            font_size=38,
        ).move_to([3.35, 2.38, 0.0])
        eq_max[0].set_color(CORAL)
        eq_max[1].set_color(TEXT_WHITE)
        eq_max[2].set_color(TEXT_WHITE)
        eq_max[3].set_color(AMBER)
        eq_max[4].set_color(TEXT_WHITE)
        eq_max[5].set_color(CYAN)
        eq_max[6].set_color(TEXT_WHITE)

        # ==================================================================
        # TIMELINE CHOREOGRAPHY & EXACT CUEPOINTS (4.2, 9.4, 14.5, 18.8, 23.0, 28.6)
        # ==================================================================

        # --- STOP 0 (0.0s -> 4.2s): SDOF Oscillator Ensemble & Shared Pulse Window ---
        self.play(FadeIn(title, shift=DOWN * 0.12), run_time=0.45)
        self.play(
            FadeIn(pulse_tag),
            FadeIn(row_static_frames),
            *[FadeIn(r) for r in init_resonators],
            run_time=1.80,
        )
        self.play(
            FadeIn(pulse_band),
            Create(t0_v_line),
            FadeIn(lbl_t0_left),
            FadeIn(lbl_t_left),
            run_time=0.95,
        )
        self.wait(1.00)  # Exact Cuepoint 0 = 4.20s

        # --- STOP 1 (4.2s -> 9.4s): Live Shock Time Histories & Peak Identification ---
        self.remove(*init_resonators)
        self.add(*live_resonators, *live_traces)
        self.play(
            u_tracker.animate.set_value(u_max),
            run_time=3.20,
            rate_func=linear,
        )
        self.remove(*live_resonators, *live_traces)
        self.add(*final_resonators, *final_traces)
        self.play(
            *[FadeIn(d, scale=1.15) for d in row_peak_dots],
            *[FadeIn(l, shift=UP * 0.08) for l in row_peak_labels],
            run_time=0.90,
        )
        self.wait(1.10)  # Exact Cuepoint 1 = 9.40s

        # --- STOP 2 (9.4s -> 14.5s): Spectrum Plane & Clean Peak Projections ---
        self.play(
            FadeIn(axes_group),
            Write(eq_master),
            run_time=1.30,
        )
        self.play(
            *[TransformFromCopy(src, dst) for src, dst in zip(row_peak_dots, sample_dots)],
            *[Create(g) for g in sample_guides],
            run_time=1.80,
        )
        self.play(FadeIn(lbl_peak_srs, shift=UP * 0.08), run_time=0.70)
        self.wait(1.30)  # Exact Cuepoint 2 = 14.50s

        # --- STOP 3 (14.5s -> 18.8s): Primary SRS Curve ---
        self.play(FadeTransform(eq_master, eq_pri), run_time=1.00)
        self.play(Create(pri_solid), run_time=1.60)
        self.play(FadeIn(lbl_pri, shift=UP * 0.08), run_time=0.60)
        self.wait(1.10)  # Exact Cuepoint 3 = 18.80s

        # --- STOP 4 (18.8s -> 23.0s): Residual SRS Curve & Zero Nodes ---
        self.play(FadeTransform(eq_pri, eq_res), run_time=1.00)
        self.play(Create(res_curve), run_time=1.60)
        self.play(FadeIn(lbl_res, shift=UP * 0.08), run_time=0.60)
        self.wait(1.00)  # Exact Cuepoint 4 = 23.00s

        # --- STOP 5 (23.0s -> 28.6s): Composite Maximax Envelope & Peak Flash ---
        def dim_animations(mobj, factor=0.40):
            anims = []
            for sub in mobj.family_members_with_points():
                kw = {}
                if sub.get_stroke_opacity() > 0:
                    kw["stroke_opacity"] = sub.get_stroke_opacity() * factor
                if sub.get_fill_opacity() > 0:
                    kw["fill_opacity"] = sub.get_fill_opacity() * factor
                if kw:
                    anims.append(sub.animate.set_style(**kw))
            return anims

        left_bank = VGroup(
            pulse_tag, row_static_frames, pulse_band, t0_v_line,
            lbl_t0_left, lbl_t_left, *final_resonators, *final_traces,
            *row_peak_dots, *row_peak_labels,
        )
        self.play(
            *dim_animations(left_bank, factor=0.40),
            FadeTransform(eq_res, eq_max),
            FadeOut(pri_solid),
            run_time=0.70,
        )
        self.play(
            Create(max_curve),
            FadeTransform(lbl_peak_srs, lbl_max),
            run_time=1.70,
        )
        self.play(
            FadeIn(pri_dashed),
            Flash(
                target_coords[1],
                color=CORAL,
                line_length=0.22,
                num_lines=8,
                flash_radius=0.35,
            ),
            run_time=0.80,
        )
        self.wait(2.40)  # Exact Cuepoint 5 = 28.60s
