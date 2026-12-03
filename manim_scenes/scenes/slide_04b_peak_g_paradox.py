"""
SLIDE-04B: PeakGParadoxScene (Option 1 Pair: Same Pulse — Two Structures)
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 1 (Physical Foundations & Modeling)

3Blue1Brown Fullscreen Aesthetic:
  - 100% pure black background (#000000), unified notation (t_0, tau_n, delta_st, DLF).
  - Step 0 (0.0s -> 2.0s, Cuepoint 2.0s): Identical shared pulse (F_0, t_0) + Stiff vs Flexible structures.
  - Step 1 (2.0s -> 7.5s, Cuepoint 7.5s): Simultaneous exact SDOF responses (beta=4.5 vs beta=0.80).
  - Step 2 (7.5s -> 12.0s, Cuepoint 12.0s): Motivating SRS question bridging directly to engineering problems.
"""

from manim import *
import numpy as np


def sdof_half_sine(t_norm, beta):
    """Exact normalized SDOF displacement x(t)/delta_st for half-sine pulse of duration beta = t_0/tau_n."""
    t_arr = np.atleast_1d(np.asarray(t_norm, dtype=float))
    omega = 2.0 * np.pi
    b2 = 2.0 * beta
    coeff = 1.0 / (1.0 - 1.0 / (b2 * b2))
    y_t0 = coeff * (-(1.0 / b2) * np.sin(omega * beta))
    yd_t0 = coeff * ((1.0 / b2) * (-1.0) - (1.0 / b2) * np.cos(omega * beta))

    out = np.zeros_like(t_arr, dtype=float)
    forced = t_arr <= beta
    tf = t_arr[forced]
    out[forced] = coeff * (np.sin(np.pi * tf / beta) - (1.0 / b2) * np.sin(omega * tf))

    free = ~forced
    tr = t_arr[free] - beta
    out[free] = y_t0 * np.cos(omega * tr) + yd_t0 * np.sin(omega * tr)
    return float(out[0]) if np.ndim(t_norm) == 0 else out


def half_sine_s(s_arr, s_end=1.0):
    """Normalized half-sine force pulse as a function of s = t / t_0 on [0, 1]."""
    s_np = np.atleast_1d(np.asarray(s_arr, dtype=float))
    out = np.zeros_like(s_np, dtype=float)
    mask = (s_np >= 0.0) & (s_np <= s_end)
    out[mask] = np.sin(np.pi * s_np[mask] / s_end)
    return float(out[0]) if np.ndim(s_arr) == 0 else out


def make_zigzag_spring(start_y, end_y, x_pos, num_coils=6, width=0.30, color=WHITE, stroke_width=2.3):
    """Vertical coil spring extending downward from start_y to end_y."""
    total_len = start_y - end_y
    lead = min(0.11, max(0.03, total_len * 0.14))
    coil_top = start_y - lead
    coil_bot = end_y + lead
    pts = [np.array([x_pos, start_y, 0.0]), np.array([x_pos, coil_top, 0.0])]
    n_pts = num_coils * 2
    for i in range(n_pts):
        frac = (i + 0.5) / n_pts
        y = coil_top - frac * (coil_top - coil_bot)
        side = 1.0 if (i % 2 == 0) else -1.0
        pts.append(np.array([x_pos + side * (width / 2.0), y, 0.0]))
    pts.append(np.array([x_pos, coil_bot, 0.0]))
    pts.append(np.array([x_pos, end_y, 0.0]))
    return VMobject().set_points_as_corners(pts).set_color(color).set_stroke(width=stroke_width)


class PeakGParadoxScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & Color Palette Invariants (Pure #000000)
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        CYAN = ManimColor("#58C4DD")        # Stiff structure (tracks static)
        SHOCK_RED = ManimColor("#FF644E")   # Flexible tuned structure (overshoots)
        AMBER = ManimColor("#FFB703")       # Shared pulse F(t), delta_st, SRS question
        SLATE = ManimColor("#B0B8C4")
        DIM = ManimColor("#5A6577")
        AXIS_GRAY = ManimColor("#64748B")
        WHITE_COL = ManimColor("#FFFFFF")

        # ------------------------------------------------------------------
        # 2. Title & Shared Input Shock Pulse (Top-Center)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Same Pulse --- Two Structures}",
            font_size=38,
            color=WHITE_COL,
        ).move_to([0.0, 3.44, 0.0])

        sub_tag = MathTex(
            r"F_0,\; t_0\text{ fixed}\quad\cdot\quad \tau_n\text{ varies}",
            font_size=23,
            color=SLATE,
        ).move_to([0.0, 2.94, 0.0])

        # Shared F(t) Pulse Box centered around x = 0
        s_max = 1.56
        px0, px1 = -1.65, 1.65
        pw = px1 - px0
        y_f_base = 1.62
        f_height = 0.64
        s2px = lambda s: px0 + (s / s_max) * pw

        f_y_axis = Arrow(
            [px0, y_f_base - 0.03, 0.0],
            [px0, y_f_base + f_height + 0.22, 0.0],
            color=AXIS_GRAY,
            stroke_width=1.6,
            buff=0,
            tip_length=0.11,
        )
        f_t_axis = Arrow(
            [px0 - 0.04, y_f_base, 0.0],
            [px1 + 0.22, y_f_base, 0.0],
            color=AXIS_GRAY,
            stroke_width=1.6,
            buff=0,
            tip_length=0.11,
        )
        f0_dash = DashedLine(
            [px0, y_f_base + f_height, 0.0],
            [px1, y_f_base + f_height, 0.0],
            color=SLATE,
            stroke_width=1.1,
            stroke_opacity=0.45,
            dash_length=0.08,
        )
        lbl_ft = MathTex(r"F(t)", font_size=19, color=SLATE).next_to(f_y_axis.get_top(), LEFT, buff=0.08)
        lbl_f0 = MathTex(r"F_0", font_size=19, color=WHITE_COL).move_to([px0 - 0.25, y_f_base + f_height, 0.0])
        lbl_t = MathTex(r"t", font_size=19, color=SLATE).next_to(f_t_axis.get_right(), RIGHT, buff=0.06)

        ts_f = np.linspace(0.0, 1.0, 70)
        pts_pulse = [[s2px(0.0), y_f_base, 0.0]] + [
            [s2px(si), y_f_base + f_height * half_sine_s(si), 0.0] for si in ts_f
        ] + [[s2px(1.0), y_f_base, 0.0]]
        pulse_fill = Polygon(*pts_pulse, stroke_width=0, fill_color=AMBER, fill_opacity=0.22)
        pulse_curve = VMobject().set_points_smoothly(
            [[s2px(si), y_f_base + f_height * half_sine_s(si), 0.0] for si in ts_f]
        ).set_color(AMBER).set_stroke(width=2.8)
        pulse_flat = Line([s2px(1.0), y_f_base, 0.0], [s2px(s_max), y_f_base, 0.0], color=AMBER, stroke_width=2.3)

        t0_tick = DashedLine(
            [s2px(1.0), y_f_base + 0.03, 0.0],
            [s2px(1.0), y_f_base - 0.11, 0.0],
            color=AMBER,
            stroke_width=1.5,
            dash_length=0.04,
        )
        lbl_t0 = MathTex(r"t_0", font_size=20, color=AMBER).move_to([s2px(1.0), y_f_base - 0.27, 0.0])

        shared_pulse_grp = VGroup(
            f_y_axis, f_t_axis, f0_dash, lbl_ft, lbl_f0, lbl_t,
            pulse_fill, pulse_curve, pulse_flat, t0_tick, lbl_t0,
        )

        # Synchronized normalized time s = t / t_0 across shared top pulse + both lower panels
        s_prog = ValueTracker(0.0)

        def get_top_cursor():
            sv = s_prog.get_value()
            cx = s2px(sv)
            cy = y_f_base + f_height * half_sine_s(sv)
            guide = DashedLine(
                [cx, y_f_base - 0.02, 0.0],
                [cx, y_f_base + f_height + 0.06, 0.0],
                color=WHITE_COL,
                stroke_width=1.1,
                stroke_opacity=0.35,
                dash_length=0.06,
            )
            dot = Dot([cx, cy, 0.0], radius=0.048, color=AMBER)
            return VGroup(guide, dot)

        top_cursor = always_redraw(get_top_cursor)

        # ------------------------------------------------------------------
        # 3. Left (Stiff) vs Right (Flexible) Structural Panels
        # ------------------------------------------------------------------
        divider = DashedLine(
            [0.0, 1.15, 0.0],
            [0.0, -2.55, 0.0],
            color=AXIS_GRAY,
            stroke_width=1.4,
            stroke_opacity=0.40,
            dash_length=0.14,
        )

        hdr_L = Tex(r"\textbf{Stiff Structure}", font_size=28, color=CYAN).move_to([-3.65, 1.38, 0.0])
        sub_L = MathTex(r"\tau_n = 0.22\,t_0 \ll t_0", font_size=22, color=SLATE).move_to([-3.65, 0.96, 0.0])

        hdr_R = Tex(r"\textbf{Flexible Structure}", font_size=28, color=SHOCK_RED).move_to([3.65, 1.38, 0.0])
        sub_R = MathTex(r"\tau_n = 1.25\,t_0 \sim t_0", font_size=22, color=SLATE).move_to([3.65, 0.96, 0.0])

        y_ceil = 0.24
        y_eq = -1.06
        m_w, m_h = 0.68, 0.36

        def build_struct_panel(
            plot_x0, plot_x1, spring_x, beta, color, disp_scale,
            num_coils, spring_stroke, peak_s, peak_dlf, res_tex
        ):
            plot_w = plot_x1 - plot_x0
            s2x = lambda sv: plot_x0 + (sv / s_max) * plot_w

            ceil_line = Line([spring_x - 0.56, y_ceil, 0.0], [spring_x + 0.56, y_ceil, 0.0], color=DIM, stroke_width=2.2)
            hatches = VGroup(*[
                Line(
                    [spring_x - 0.48 + i * 0.18, y_ceil, 0.0],
                    [spring_x - 0.38 + i * 0.18, y_ceil + 0.10, 0.0],
                    color=DIM,
                    stroke_width=1.2,
                )
                for i in range(6)
            ])
            ceiling = VGroup(ceil_line, hatches)

            line_eq = DashedLine(
                [spring_x - 0.48, y_eq, 0.0],
                [plot_x1, y_eq, 0.0],
                color=AXIS_GRAY,
                stroke_width=1.2,
                stroke_opacity=0.45,
                dash_length=0.10,
            )
            y_dst = y_eq - disp_scale
            line_dst = DashedLine(
                [spring_x - 0.48, y_dst, 0.0],
                [plot_x1, y_dst, 0.0],
                color=AMBER,
                stroke_width=1.6,
                stroke_opacity=0.80,
                dash_length=0.10,
            )
            lbl_dst = MathTex(r"\delta_{\text{st}}", font_size=20, color=AMBER).next_to(
                line_dst.get_right(), RIGHT, buff=0.16
            )

            # End-of-pulse t_0 guide across trace
            t0_x = s2x(1.0)
            t0_trace_dash = DashedLine(
                [t0_x, y_eq + 0.78, 0.0],
                [t0_x, y_eq - 0.90, 0.0],
                color=AMBER,
                stroke_width=1.1,
                stroke_opacity=0.30,
                dash_length=0.07,
            )

            x_v_axis = Arrow(
                [plot_x0, y_eq + 0.80, 0.0],
                [plot_x0, y_eq - 0.94, 0.0],
                color=AXIS_GRAY,
                stroke_width=1.6,
                buff=0,
                tip_length=0.11,
            )
            lbl_xt = MathTex(r"x(t)", font_size=20, color=SLATE).next_to(x_v_axis.get_end(), LEFT, buff=0.06)

            def get_spring():
                sv = s_prog.get_value()
                y_disp = sdof_half_sine(sv * beta, beta) if sv > 0 else 0.0
                ym = y_eq - y_disp * disp_scale
                return make_zigzag_spring(
                    y_ceil, ym + m_h / 2.0, spring_x,
                    num_coils=num_coils, width=0.28, color=color, stroke_width=spring_stroke
                )

            def get_mass():
                sv = s_prog.get_value()
                y_disp = sdof_half_sine(sv * beta, beta) if sv > 0 else 0.0
                ym = y_eq - y_disp * disp_scale
                box = RoundedRectangle(
                    width=m_w,
                    height=m_h,
                    corner_radius=0.07,
                    color=color,
                    stroke_width=2.3,
                    fill_color=color,
                    fill_opacity=0.20,
                ).move_to([spring_x, ym, 0.0])
                m_txt = MathTex(r"m", font_size=22, color=WHITE_COL).move_to([spring_x, ym, 0.0])
                return VGroup(box, m_txt)

            def get_trace():
                sv = s_prog.get_value()
                if sv <= 1e-4:
                    return VGroup(Dot([s2x(0.0), y_eq, 0.0], radius=0.045, color=color))
                n_pts = max(10, int(sv * 115))
                ss = np.linspace(0.0, sv, n_pts)
                ys = sdof_half_sine(ss * beta, beta)
                pts = [[s2x(si), y_eq - yi * disp_scale, 0.0] for si, yi in zip(ss, ys)]
                curve = VMobject().set_points_smoothly(pts).set_color(color).set_stroke(width=2.8)
                dot_x = Dot(pts[-1], radius=0.052, color=color)
                return VGroup(curve, dot_x)

            y_pk = y_eq - peak_dlf * disp_scale
            pk_dot = Dot([s2x(peak_s), y_pk, 0.0], radius=0.062, color=WHITE_COL)
            pk_ring = Circle(radius=0.11, color=color, stroke_width=2.0).move_to(pk_dot)
            pk_dash = DashedLine(
                [s2x(0.0), y_pk, 0.0],
                [s2x(peak_s), y_pk, 0.0],
                color=color,
                stroke_width=1.4,
                stroke_opacity=0.65,
                dash_length=0.06,
            )
            pk_grp = VGroup(pk_dash, pk_dot, pk_ring)

            res_label = MathTex(res_tex, font_size=23, color=color).move_to(
                [(spring_x + plot_x1) / 2.0, -2.42, 0.0]
            )

            static_bg = VGroup(ceiling, line_eq, line_dst, lbl_dst, t0_trace_dash, x_v_axis, lbl_xt)

            return {
                "static": static_bg,
                "init_spring": get_spring(),
                "init_mass": get_mass(),
                "spring": always_redraw(get_spring),
                "mass": always_redraw(get_mass),
                "trace": always_redraw(get_trace),
                "peak": pk_grp,
                "result": res_label,
            }

        left = build_struct_panel(
            plot_x0=-4.25,
            plot_x1=-1.05,
            spring_x=-5.35,
            beta=4.5,
            color=CYAN,
            disp_scale=0.28,
            num_coils=9,
            spring_stroke=2.8,
            peak_s=0.600,
            peak_dlf=1.07,
            res_tex=r"x_{\max} \approx 1.07\,\delta_{\text{st}}\quad (\text{DLF} \approx 1.1)",
        )
        right = build_struct_panel(
            plot_x0=2.55,
            plot_x1=5.75,
            spring_x=1.45,
            beta=0.80,
            color=SHOCK_RED,
            disp_scale=0.43,
            num_coils=5,
            spring_stroke=2.1,
            peak_s=0.769,
            peak_dlf=1.77,
            res_tex=r"x_{\max} = 1.77\,\delta_{\text{st}}\quad (\text{DLF} = 1.77)",
        )

        # ------------------------------------------------------------------
        # 4. Step 2 Callout: Motivating SRS Question
        # ------------------------------------------------------------------
        question = MathTex(
            r"\text{Predict } \text{DLF}(\tau_n)\text{ for ANY structure?}\;\;\Longrightarrow\;\;\textbf{SRS}",
            font_size=29,
            color=AMBER,
        ).move_to([0.0, -3.22, 0.0])

        # ------------------------------------------------------------------
        # 5. Cuepoint Choreography (2.0s, 7.5s, 12.0s)
        # ------------------------------------------------------------------
        # --- Step 0 (0.0s -> 2.0s, Cuepoint 0 = 2.0s): Setup ---
        self.play(
            FadeIn(title, shift=DOWN * 0.12),
            FadeIn(sub_tag, shift=DOWN * 0.08),
            FadeIn(shared_pulse_grp, shift=DOWN * 0.10),
            run_time=0.8,
        )
        self.play(
            Create(divider),
            FadeIn(hdr_L),
            FadeIn(sub_L),
            FadeIn(hdr_R),
            FadeIn(sub_R),
            FadeIn(left["static"]),
            FadeIn(right["static"]),
            FadeIn(left["init_spring"]),
            FadeIn(left["init_mass"]),
            FadeIn(right["init_spring"]),
            FadeIn(right["init_mass"]),
            run_time=0.8,
        )
        self.wait(0.4)  # Total = 2.0s

        # --- Step 1 (2.0s -> 7.5s, Cuepoint 1 = 7.5s): Simultaneous Response ---
        self.remove(left["init_spring"], left["init_mass"], right["init_spring"], right["init_mass"])
        self.add(left["spring"], left["mass"], right["spring"], right["mass"], top_cursor, left["trace"], right["trace"])
        self.play(
            s_prog.animate.set_value(s_max),
            run_time=3.6,
            rate_func=linear,
        )
        self.play(
            FadeIn(left["peak"]),
            FadeIn(right["peak"]),
            FadeIn(left["result"], shift=UP * 0.10),
            FadeIn(right["result"], shift=UP * 0.10),
            run_time=0.8,
        )
        self.wait(1.1)  # Total = 7.5s

        # --- Step 2 (7.5s -> 12.0s, Cuepoint 2 = 12.0s): SRS Motivating Question ---
        self.play(Write(question), run_time=1.3)
        self.play(question.animate.scale(1.04), run_time=0.3)
        self.play(question.animate.scale(1.0 / 1.04), run_time=0.3)
        self.wait(2.6)  # Total = 12.0s
