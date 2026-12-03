"""
SLIDE-04A: ShockComparisonScene (Option 1: Short vs. Tuned Pulse)
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 1 (Physical Foundations & Modeling)

3Blue1Brown Fullscreen Aesthetic:
  - 100% pure black background (#000000), >90% physics & math canvas.
  - Identical SDOF system (m, k, tau_n) and identical peak force F_0 on both sides.
  - Step 0 (0.0s - 1.8s, Cuepoint 1.8s): Set up both identical systems & F_0 level.
  - Step 1 (1.8s - 5.8s, Cuepoint 5.8s): Left Short Pulse (t_0 = 0.10 tau_n) -> DLF = 0.40.
  - Step 2 (5.8s - 10.2s, Cuepoint 10.2s): Right Tuned Pulse (t_0 = 0.80 tau_n) -> DLF = 1.77 + takeaway.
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


def half_sine_force(t_norm, beta):
    """Normalized force pulse F(t)/F_0 on [0, beta]."""
    t_arr = np.atleast_1d(np.asarray(t_norm, dtype=float))
    out = np.zeros_like(t_arr, dtype=float)
    mask = (t_arr >= 0.0) & (t_arr <= beta)
    out[mask] = np.sin(np.pi * t_arr[mask] / beta)
    return float(out[0]) if np.ndim(t_norm) == 0 else out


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


class ShockComparisonScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & Color Palette Invariants (Pure #000000)
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        CYAN = ManimColor("#58C4DD")        # Short pulse (low overshoot)
        SHOCK_RED = ManimColor("#FF644E")   # Tuned pulse (large overshoot)
        AMBER = ManimColor("#FFB703")       # Static deflection delta_st reference
        SLATE = ManimColor("#B0B8C4")
        DIM = ManimColor("#5A6577")
        AXIS_GRAY = ManimColor("#64748B")
        WHITE_COL = ManimColor("#FFFFFF")

        # ------------------------------------------------------------------
        # 2. Minimal Title & Invariant Statement
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Short vs. Tuned Pulse}",
            font_size=40,
            color=WHITE_COL,
        ).move_to([0.0, 3.42, 0.0])

        sub_tag = MathTex(
            r"m,\; k\; (\tau_n)\text{ fixed}\quad\cdot\quad F_0\text{ identical}",
            font_size=24,
            color=SLATE,
        ).move_to([0.0, 2.90, 0.0])

        divider = DashedLine(
            [0.0, 2.38, 0.0],
            [0.0, -2.55, 0.0],
            color=AXIS_GRAY,
            stroke_width=1.4,
            stroke_opacity=0.40,
            dash_length=0.14,
        )

        # Column Headers
        hdr_L = Tex(r"\textbf{Short Pulse}", font_size=30, color=CYAN).move_to([-3.42, 2.38, 0.0])
        sub_L = MathTex(r"t_0 = 0.10\,\tau_n \ll \tau_n", font_size=24, color=SLATE).move_to([-3.42, 1.96, 0.0])

        hdr_R = Tex(r"\textbf{Tuned Pulse}", font_size=30, color=SHOCK_RED).move_to([3.42, 2.38, 0.0])
        sub_R = MathTex(r"t_0 = 0.80\,\tau_n \sim \tau_n", font_size=24, color=SLATE).move_to([3.42, 1.96, 0.0])

        # ------------------------------------------------------------------
        # 3. Side-by-Side Input Pulse F(t) + Vertical Spring-Mass + Strip-Chart x(t)
        # ------------------------------------------------------------------
        t_max = 1.56
        y_f_base = 0.62
        f_height = 0.70
        y_ceil = 0.30
        y_eq = -1.06
        disp_scale = 0.43
        m_w, m_h = 0.68, 0.36

        def build_panel(plot_x0, plot_x1, spring_x, beta, color, peak_t, peak_dlf, is_left):
            plot_w = plot_x1 - plot_x0
            t2x = lambda tn: plot_x0 + (tn / t_max) * plot_w

            # Top F(t) axes & F0 dashed ceiling
            f_y_axis = Arrow(
                [plot_x0, y_f_base - 0.03, 0.0],
                [plot_x0, y_f_base + f_height + 0.24, 0.0],
                color=AXIS_GRAY,
                stroke_width=1.6,
                buff=0,
                tip_length=0.12,
            )
            f_t_axis = Arrow(
                [plot_x0 - 0.04, y_f_base, 0.0],
                [plot_x1 + 0.22, y_f_base, 0.0],
                color=AXIS_GRAY,
                stroke_width=1.6,
                buff=0,
                tip_length=0.12,
            )
            f0_line = DashedLine(
                [plot_x0, y_f_base + f_height, 0.0],
                [plot_x1, y_f_base + f_height, 0.0],
                color=SLATE,
                stroke_width=1.2,
                stroke_opacity=0.45,
                dash_length=0.09,
            )
            lbl_ft = MathTex(r"F(t)", font_size=20, color=SLATE).next_to(f_y_axis.get_top(), LEFT, buff=0.08)
            lbl_f0 = MathTex(r"F_0", font_size=20, color=WHITE_COL).move_to(
                [plot_x0 - 0.26, y_f_base + f_height, 0.0]
            )
            lbl_t = MathTex(r"t", font_size=20, color=SLATE).next_to(f_t_axis.get_right(), RIGHT, buff=0.06)

            # Force pulse silhouette + filled area (pre-computed static geometry, clipped dynamically or drawn via always_redraw)
            ts_f = np.linspace(0.0, beta, 70)
            pts_pulse = [[t2x(0.0), y_f_base, 0.0]] + [
                [t2x(ti), y_f_base + f_height * half_sine_force(ti, beta), 0.0] for ti in ts_f
            ] + [[t2x(beta), y_f_base, 0.0]]
            pulse_fill_full = Polygon(*pts_pulse, stroke_width=0, fill_color=color, fill_opacity=0.22)
            pulse_curve_full = VMobject().set_points_smoothly(
                [[t2x(ti), y_f_base + f_height * half_sine_force(ti, beta), 0.0] for ti in ts_f]
            ).set_color(color).set_stroke(width=2.8)
            pulse_flat_full = Line(
                [t2x(beta), y_f_base, 0.0],
                [t2x(t_max), y_f_base, 0.0],
                color=color,
                stroke_width=2.4,
            )
            t0_tick = DashedLine(
                [t2x(beta), y_f_base + 0.03, 0.0],
                [t2x(beta), y_f_base - 0.11, 0.0],
                color=color,
                stroke_width=1.5,
                dash_length=0.04,
            )
            lbl_t0 = MathTex(r"t_0", font_size=20, color=color).move_to(
                [t2x(beta) + (0.14 if is_left else 0.0), y_f_base - 0.29, 0.0]
            )

            # Ceiling + Spring-Mass Base Setup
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

            # Shared equilibrium (0) and static deflection (delta_st) baselines across spring-mass + trace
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

            # Downward x(t) axis aligned with t_0 -> t_max
            x_v_axis = Arrow(
                [plot_x0, y_eq + 0.82, 0.0],
                [plot_x0, y_eq - 0.94, 0.0],
                color=AXIS_GRAY,
                stroke_width=1.6,
                buff=0,
                tip_length=0.12,
            )
            lbl_xt = MathTex(r"x(t)", font_size=20, color=SLATE).next_to(x_v_axis.get_end(), LEFT, buff=0.06)

            # Dynamic time tracker for live response sweep
            t_prog = ValueTracker(0.0)

            def get_spring():
                tn = t_prog.get_value()
                y_disp = sdof_half_sine(tn, beta) if tn > 0 else 0.0
                ym = y_eq - y_disp * disp_scale
                return make_zigzag_spring(y_ceil, ym + m_h / 2.0, spring_x, num_coils=6, width=0.28, color=color)

            def get_mass():
                tn = t_prog.get_value()
                y_disp = sdof_half_sine(tn, beta) if tn > 0 else 0.0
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

            def get_trace_and_cursor():
                tn = t_prog.get_value()
                if tn <= 1e-4:
                    dot = Dot([t2x(0.0), y_eq, 0.0], radius=0.045, color=color)
                    return VGroup(dot)
                n_pts = max(8, int(tn * 95))
                ts_cur = np.linspace(0.0, tn, n_pts)
                ys_cur = sdof_half_sine(ts_cur, beta)
                pts_x = [[t2x(ti), y_eq - yi * disp_scale, 0.0] for ti, yi in zip(ts_cur, ys_cur)]
                curve = VMobject().set_points_smoothly(pts_x).set_color(color).set_stroke(width=2.8)
                cursor_x = t2x(tn)
                cursor_y_top = y_f_base + f_height * half_sine_force(tn, beta)
                guide = DashedLine(
                    [cursor_x, y_f_base + f_height + 0.05, 0.0],
                    [cursor_x, y_eq - 0.85, 0.0],
                    color=WHITE_COL,
                    stroke_width=1.1,
                    stroke_opacity=0.28,
                    dash_length=0.07,
                )
                dot_f = Dot([cursor_x, cursor_y_top, 0.0], radius=0.045, color=color)
                dot_x = Dot(pts_x[-1], radius=0.052, color=color)
                return VGroup(guide, curve, dot_f, dot_x)

            dyn_spring = always_redraw(get_spring)
            dyn_mass = always_redraw(get_mass)
            dyn_trace = always_redraw(get_trace_and_cursor)
            init_spring = get_spring()
            init_mass = get_mass()

            # Peak excursion marker & result callout
            y_pk = y_eq - peak_dlf * disp_scale
            pk_dot = Dot([t2x(peak_t), y_pk, 0.0], radius=0.065, color=WHITE_COL)
            pk_ring = Circle(radius=0.115, color=color, stroke_width=2.0).move_to(pk_dot)
            pk_line = DashedLine(
                [t2x(0.0), y_pk, 0.0],
                [t2x(peak_t), y_pk, 0.0],
                color=color,
                stroke_width=1.4,
                stroke_opacity=0.65,
                dash_length=0.06,
            )
            pk_grp = VGroup(pk_line, pk_dot, pk_ring)

            res_label = MathTex(
                rf"x_{{\max}} = {peak_dlf:.2f}\,\delta_{{\text{{st}}}}\quad (\text{{DLF}} = {peak_dlf:.2f})",
                font_size=24,
                color=color,
            ).move_to([(spring_x + plot_x1) / 2.0, -2.42, 0.0])

            static_bg = VGroup(
                f_y_axis, f_t_axis, f0_line, lbl_ft, lbl_f0, lbl_t,
                ceiling, line_eq, line_dst, lbl_dst, x_v_axis, lbl_xt,
            )
            pulse_vis = VGroup(pulse_fill_full, pulse_curve_full, pulse_flat_full, t0_tick, lbl_t0)

            return {
                "static": static_bg,
                "pulse": pulse_vis,
                "init_spring": init_spring,
                "init_mass": init_mass,
                "spring": dyn_spring,
                "mass": dyn_mass,
                "trace": dyn_trace,
                "tracker": t_prog,
                "peak": pk_grp,
                "result": res_label,
            }

        left = build_panel(
            plot_x0=-4.25,
            plot_x1=-1.05,
            spring_x=-5.35,
            beta=0.10,
            color=CYAN,
            peak_t=0.300,
            peak_dlf=0.40,
            is_left=True,
        )
        right = build_panel(
            plot_x0=2.55,
            plot_x1=5.75,
            spring_x=1.45,
            beta=0.80,
            color=SHOCK_RED,
            peak_t=0.615,
            peak_dlf=1.77,
            is_left=False,
        )

        # Bottom unifying takeaway (safely clear of bottom-right HUD)
        takeaway = MathTex(
            r"\text{Same } F_0,\; \tau_n \;\;\Longrightarrow\;\; \frac{t_0}{\tau_n} \text{ governs DLF}",
            font_size=30,
            color=AMBER,
        ).move_to([0.0, -3.22, 0.0])

        # ------------------------------------------------------------------
        # 4. Step-Controlled Cuepoint Choreography (1.8s, 5.8s, 10.2s)
        # ------------------------------------------------------------------
        # --- Step 0 (0.0s -> 1.8s, Cuepoint 0 = 1.8s): Setup identical m, k, F0 ---
        self.play(
            FadeIn(title, shift=DOWN * 0.12),
            FadeIn(sub_tag, shift=DOWN * 0.08),
            run_time=0.6,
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
        self.wait(0.4)  # Total = 1.8s

        # --- Step 1 (1.8s -> 5.8s, Cuepoint 1 = 5.8s): Short Pulse Simulation ---
        self.remove(left["init_spring"], left["init_mass"])
        self.add(left["spring"], left["mass"], left["trace"])
        self.play(FadeIn(left["pulse"]), run_time=0.4)
        self.play(
            left["tracker"].animate.set_value(t_max),
            run_time=2.6,
            rate_func=linear,
        )
        self.play(
            FadeIn(left["peak"]),
            FadeIn(left["result"], shift=UP * 0.10),
            run_time=0.5,
        )
        self.wait(0.5)  # Total = 5.8s

        # --- Step 2 (5.8s -> 10.2s, Cuepoint 2 = 10.2s): Tuned Pulse Simulation ---
        self.remove(right["init_spring"], right["init_mass"])
        self.add(right["spring"], right["mass"], right["trace"])
        self.play(FadeIn(right["pulse"]), run_time=0.4)
        self.play(
            right["tracker"].animate.set_value(t_max),
            run_time=2.8,
            rate_func=linear,
        )
        self.play(
            FadeIn(right["peak"]),
            FadeIn(right["result"], shift=UP * 0.10),
            Write(takeaway),
            run_time=0.8,
        )
        self.wait(0.4)  # Total = 10.2s
