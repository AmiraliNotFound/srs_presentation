"""
SLIDE-05: HelicopterDropScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 1 (Physical Foundations & Modeling)

3Blue1Brown Fullscreen Aesthetic:
  - 100% borderless, pure dark canvas (#000000)
  - Zero header banners, zero dividing bars, zero bulky cards
  - Pure symbolic problem formulation (zero numeric values/solutions on canvas)
  - Under 10 English words total on canvas ("Avionics Drop Shock", "Find d" = 5 words)
  - Step 0 (0.0s - 3.0s): Avionics drop-box cutaway & symbolic geometry (l, b, d = ?, m_PCB)
  - Step 1 (3.0s - 7.5s): Drop impact, synchronized half-sine base pulse y''(t) = a_max sin(pi t / t0), live flexure
  - Step 2 (7.5s - 13.0s): Peak bending state, root stress sigma_max <= sigma_allow, goal Find d
"""

from manim import *
import numpy as np


def sdof_half_sine_norm(s, beta=2.2):
    """Normalized SDOF response x(t)/delta_st for half-sine pulse over s = t / t_0."""
    omega = 2.0 * np.pi
    b2 = 2.0 * beta
    coeff = 1.0 / (1.0 - 1.0 / (b2 * b2))
    if s <= 1.0:
        return coeff * (np.sin(np.pi * s) - (1.0 / b2) * np.sin(omega * beta * s))
    y_t0 = coeff * (-(1.0 / b2) * np.sin(omega * beta))
    yd_t0 = coeff * (-(1.0 / b2) - (1.0 / b2) * np.cos(omega * beta))
    sr = s - 1.0
    return (y_t0 * np.cos(omega * beta * sr) + yd_t0 * np.sin(omega * beta * sr)) * np.exp(-0.4 * sr)


class HelicopterDropScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & Color Palette Invariants (3Blue1Brown Aesthetic)
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        SPRING_CYAN      = ManimColor("#58C4DD")   # Cantilever bracket & unknown thickness d
        FORCE_GOLD       = ManimColor("#FFB703")   # Tip mass (m_PCB) & peak a_max
        DANGER_RED       = ManimColor("#FF644E")   # Shock pulse / impact / root stress
        SAFE_GREEN       = ManimColor("#83C167")   # Allowable stress limit (sigma_allow)
        TEXT_WHITE       = ManimColor("#FFFFFF")
        TEXT_OFFWH       = ManimColor("#ECEFF4")
        TEXT_MUTED       = ManimColor("#B0B8C4")
        TEXT_DIM         = ManimColor("#64748B")
        CONTAINER_DARK   = ManimColor("#1E293B")
        CONTAINER_STROKE = ManimColor("#475569")
        CONTAINER_ACCENT = ManimColor("#334155")

        # ------------------------------------------------------------------
        # 2. Minimal Floating Title (3 words, no banner, no rule)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Avionics Drop Shock}",
            font_size=42,
            color=TEXT_WHITE
        ).move_to([0.0, 3.38, 0.0])

        # ------------------------------------------------------------------
        # 3. Parametric Cantilever & Tip Mass Geometry Helpers
        # ------------------------------------------------------------------
        x0 = -5.35
        y0_base = 0.15
        L  = 3.05
        h  = 0.18
        w_m, h_m = 0.88, 0.54
        drop_offset = 0.28

        def get_cantilever_state(delta, y_shift=0.0):
            y0 = y0_base + y_shift
            xi_vals = np.linspace(0.0, L, 60)
            if abs(delta) < 1e-6:
                w_vals = np.zeros_like(xi_vals)
                theta = np.zeros_like(xi_vals)
            else:
                # Euler-Bernoulli static cubic mode shape: w(xi) = -delta * [1.5*(xi/L)^2 - 0.5*(xi/L)^3]
                w_vals = -delta * (1.5 * (xi_vals / L) ** 2 - 0.5 * (xi_vals / L) ** 3)
                w_prime = -delta * (3.0 * xi_vals / (L ** 2) - 1.5 * (xi_vals ** 2) / (L ** 3))
                theta = np.arctan(w_prime)

            top_pts = []
            bot_pts = []
            for xi, wi, th in zip(xi_vals, w_vals, theta):
                x = x0 + xi
                y = y0 + wi
                nx = -np.sin(th)
                ny = np.cos(th)
                top_pts.append([x + (h / 2.0) * nx, y + (h / 2.0) * ny, 0.0])
                bot_pts.append([x - (h / 2.0) * nx, y - (h / 2.0) * ny, 0.0])

            beam_poly = Polygon(
                *(top_pts + bot_pts[::-1]),
                stroke_color=SPRING_CYAN,
                stroke_width=2.5,
                fill_color=SPRING_CYAN,
                fill_opacity=0.88,
            )
            tip_x = x0 + L
            tip_y = y0 + w_vals[-1]
            tip_angle = theta[-1]
            return beam_poly, tip_x, tip_y, tip_angle

        def get_pcb_mass(tip_x, tip_y, tip_angle):
            box = RoundedRectangle(
                corner_radius=0.06,
                width=w_m,
                height=h_m,
                color=FORCE_GOLD,
                stroke_width=2.5,
                fill_color=FORCE_GOLD,
                fill_opacity=0.92,
            )
            chip = Rectangle(
                width=0.34,
                height=0.24,
                color=ManimColor("#78350F"),
                stroke_width=1.4,
                fill_color=CONTAINER_DARK,
                fill_opacity=1.0,
            )
            pin1 = Line(LEFT * 0.20, LEFT * 0.16, color=FORCE_GOLD, stroke_width=1.6)
            pin2 = Line(RIGHT * 0.16, RIGHT * 0.20, color=FORCE_GOLD, stroke_width=1.6)
            pcb = VGroup(box, chip, pin1, pin2)

            cx = tip_x + (w_m / 2.0) * np.cos(tip_angle)
            cy = tip_y + (w_m / 2.0) * np.sin(tip_angle)
            pcb.move_to([cx, cy, 0.0])
            pcb.rotate(tip_angle, about_point=[cx, cy, 0.0])
            return pcb

        def get_pcb_label(tip_x, tip_y, tip_angle):
            cx = tip_x + (w_m / 2.0) * np.cos(tip_angle)
            cy = tip_y + (w_m / 2.0) * np.sin(tip_angle)
            nx = -np.sin(tip_angle)
            ny = np.cos(tip_angle)
            offset = h_m / 2.0 + 0.34
            return MathTex(r"m_{\mathrm{PCB}}", font_size=34, color=FORCE_GOLD).move_to(
                [cx + offset * nx, cy + offset * ny, 0.0]
            )

        # ------------------------------------------------------------------
        # 4. Container Structure & Ground (Separated for Drop Impact)
        # ------------------------------------------------------------------
        wall = Rectangle(
            width=0.36,
            height=3.60,
            color=CONTAINER_STROKE,
            stroke_width=2.2,
            fill_color=CONTAINER_DARK,
            fill_opacity=1.0,
        ).move_to([-5.53, 0.0, 0.0])

        wall_hatches = VGroup(*[
            Line([-5.88, y - 0.15, 0.0], [-5.71, y + 0.05, 0.0], color=CONTAINER_ACCENT, stroke_width=1.5)
            for y in np.linspace(-1.60, 1.60, 9)
        ])

        clamp_mount = Rectangle(
            width=0.18,
            height=0.56,
            color=CONTAINER_STROKE,
            stroke_width=2.0,
            fill_color=CONTAINER_ACCENT,
            fill_opacity=1.0,
        ).move_to([-5.35, y0_base, 0.0])
        bolt1 = Dot([-5.35, y0_base + 0.16, 0.0], radius=0.035, color=TEXT_MUTED)
        bolt2 = Dot([-5.35, y0_base - 0.16, 0.0], radius=0.035, color=TEXT_MUTED)

        # Container spans x in [-5.71, -0.45] -> plenty of clear room right of PCB (-1.42)
        floor = Rectangle(
            width=5.26,
            height=0.30,
            color=CONTAINER_STROKE,
            stroke_width=2.2,
            fill_color=CONTAINER_DARK,
            fill_opacity=1.0,
        ).move_to([-3.08, -1.80, 0.0])

        ceiling = Line([-5.71, 1.80, 0.0], [-0.45, 1.80, 0.0], color=CONTAINER_ACCENT, stroke_width=2.2)
        right_border = DashedLine(
            [-0.45, 1.80, 0.0], [-0.45, -1.65, 0.0],
            color=CONTAINER_ACCENT, stroke_width=1.8, dash_length=0.15
        )

        container_grp = VGroup(wall, wall_hatches, clamp_mount, bolt1, bolt2, floor, ceiling, right_border)

        # Stationary ground line below container (y = -1.96)
        ground_line = Line([-6.10, -1.96, 0.0], [0.05, -1.96, 0.0], color=CONTAINER_STROKE, stroke_width=2.8)
        ground_hatches = VGroup(*[
            Line([x, -1.96, 0.0], [x - 0.22, -2.24, 0.0], color=CONTAINER_ACCENT, stroke_width=1.6)
            for x in np.linspace(-5.85, -0.10, 17)
        ])
        ground_grp = VGroup(ground_line, ground_hatches)

        # ------------------------------------------------------------------
        # 5. Initial Drop-Ready State (Step 0: Hovering at +drop_offset)
        # ------------------------------------------------------------------
        container_grp.shift(UP * drop_offset)

        beam0, tx0, ty0, th0 = get_cantilever_state(0.0, y_shift=drop_offset)
        pcb0 = get_pcb_mass(tx0, ty0, th0)
        lbl_mass0 = get_pcb_label(tx0, ty0, th0)

        # Symbolic Dimensions (inside hovering box, pure symbolic, zero overlap)
        y_dim_l = 1.24 + drop_offset
        dim_l_arrow = DoubleArrow(
            start=[x0, y_dim_l, 0.0],
            end=[x0 + L, y_dim_l, 0.0],
            color=TEXT_MUTED,
            buff=0.0,
            tip_length=0.14,
            stroke_width=2.2,
        )
        tick_root = Line([x0, y0_base + drop_offset + 0.36, 0.0], [x0, y_dim_l + 0.14, 0.0], color=TEXT_DIM, stroke_width=1.6)
        tick_tip  = Line([x0 + L, y0_base + drop_offset + 0.36, 0.0], [x0 + L, y_dim_l + 0.14, 0.0], color=TEXT_DIM, stroke_width=1.6)
        lbl_l     = MathTex(r"l", font_size=36, color=TEXT_OFFWH).next_to(dim_l_arrow, UP, buff=0.10)
        dim_l_grp = VGroup(dim_l_arrow, tick_root, tick_tip, lbl_l)

        # Opposing clamping arrows for unknown thickness d = ?
        x_d = -4.25
        y_beam_mid = y0_base + drop_offset
        arrow_d_top = Arrow(
            start=[x_d, y_beam_mid + h / 2.0 + 0.42, 0.0],
            end=[x_d, y_beam_mid + h / 2.0 + 0.02, 0.0],
            color=SPRING_CYAN,
            buff=0.0,
            stroke_width=2.4,
            tip_length=0.12,
        )
        arrow_d_bot = Arrow(
            start=[x_d, y_beam_mid - h / 2.0 - 0.42, 0.0],
            end=[x_d, y_beam_mid - h / 2.0 - 0.02, 0.0],
            color=SPRING_CYAN,
            buff=0.0,
            stroke_width=2.4,
            tip_length=0.12,
        )
        lbl_d = MathTex(r"d = \text{?}", font_size=34, color=SPRING_CYAN).next_to(arrow_d_bot, DOWN, buff=0.12)

        # Clean miniature cross-section showing width b (distinct from d = ?)
        sec_rect = Rectangle(
            width=0.68,
            height=0.22,
            color=SPRING_CYAN,
            stroke_width=2.2,
            fill_color=SPRING_CYAN,
            fill_opacity=0.22,
        ).move_to([-2.45, -0.78 + drop_offset, 0.0])
        sec_b_arrow = DoubleArrow(
            start=[-2.45 - 0.34, -1.04 + drop_offset, 0.0],
            end=[-2.45 + 0.34, -1.04 + drop_offset, 0.0],
            color=TEXT_MUTED,
            buff=0.0,
            stroke_width=1.8,
            tip_length=0.10,
        )
        lbl_b = MathTex(r"b", font_size=34, color=TEXT_OFFWH).next_to(sec_b_arrow, DOWN, buff=0.10)
        dim_props_grp = VGroup(arrow_d_top, arrow_d_bot, lbl_d, sec_rect, sec_b_arrow, lbl_b)
        dims_group = VGroup(dim_l_grp, dim_props_grp)

        # ------------------------------------------------------------------
        # 6. Step 1 Elements: Ground Impact & Synchronized Shock Pulse Plot
        # ------------------------------------------------------------------
        impact_cx = -3.08
        ground_impact = Line([-6.10, -1.96, 0.0], [0.05, -1.96, 0.0], color=DANGER_RED, stroke_width=5.5)
        ripple1 = Arc(radius=0.42, start_angle=0.0, angle=-PI, color=DANGER_RED, stroke_width=2.6, arc_center=[impact_cx, -1.96, 0.0])
        ripple2 = Arc(radius=0.78, start_angle=0.0, angle=-PI, color=DANGER_RED, stroke_width=1.8, arc_center=[impact_cx, -1.96, 0.0])
        accel_arrow = Arrow(
            start=[impact_cx, -3.45, 0.0],
            end=[impact_cx, -2.02, 0.0],
            color=DANGER_RED,
            stroke_width=5.0,
            buff=0.0,
            tip_length=0.24,
        )
        # Placed cleanly left of ripple2 (x = -3.86) and well below ground hatches (y = -2.24)
        accel_lbl = MathTex(r"\ddot{y}(t)", font_size=38, color=DANGER_RED).move_to([-4.62, -2.92, 0.0])

        # Right-half Half-Sine Shock Pulse Axes (65" TV legible strokes & labels)
        ax = Axes(
            x_range=[0.0, 1.42, 0.5],
            y_range=[0.0, 1.25, 0.5],
            x_length=4.75,
            y_length=2.45,
            axis_config={
                "color": TEXT_MUTED,
                "stroke_width": 2.5,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.14,
                "tip_height": 0.14,
            },
        ).move_to([3.55, 0.30, 0.0])

        lbl_t = MathTex(r"t", font_size=34, color=TEXT_MUTED).next_to(ax.c2p(1.42, 0.0), RIGHT, buff=0.14)
        lbl_a = MathTex(r"\ddot{y}", font_size=36, color=TEXT_MUTED).next_to(ax.c2p(0.0, 1.25), UP, buff=0.12)

        peak_line = DashedLine(ax.c2p(0.0, 1.0), ax.c2p(0.5, 1.0), color=FORCE_GOLD, stroke_width=1.8, dash_length=0.10)
        peak_dot  = Dot(ax.c2p(0.5, 1.0), radius=0.06, color=FORCE_GOLD)
        lbl_peak  = MathTex(r"a_{\max}", font_size=36, color=FORCE_GOLD).next_to(ax.c2p(0.0, 1.0), LEFT, buff=0.14)

        t0_line = DashedLine(ax.c2p(1.0, 0.0), ax.c2p(1.0, 1.0), color=TEXT_DIM, stroke_width=1.6, dash_length=0.10)
        lbl_t0  = MathTex(r"t_0", font_size=36, color=TEXT_OFFWH).next_to(ax.c2p(1.0, 0.0), DOWN, buff=0.20)

        formula_pulse = MathTex(
            r"\ddot{y}(t)", r"=", r"a_{\max}", r"\sin\left(\frac{\pi t}{t_0}\right)",
            font_size=38,
        ).next_to(ax, UP, buff=0.35)
        formula_pulse[0].set_color(DANGER_RED)
        formula_pulse[1].set_color(TEXT_WHITE)
        formula_pulse[2].set_color(FORCE_GOLD)
        formula_pulse[3].set_color(DANGER_RED)

        # Synchronized pulse progress tracker (s = t / t_0 on [0, 1.35])
        s_prog = ValueTracker(0.0)

        def get_pulse_draw():
            sv = s_prog.get_value()
            if sv <= 1e-4:
                return VGroup(Dot(ax.c2p(0.0, 0.0), radius=0.055, color=DANGER_RED))

            s_sine_end = min(sv, 1.0)
            n_sine = max(12, int(s_sine_end * 90))
            ss = np.linspace(0.0, s_sine_end, n_sine)
            pts_sine = [ax.c2p(si, np.sin(np.pi * si)) for si in ss]

            fill_poly = Polygon(
                ax.c2p(0.0, 0.0), *pts_sine, ax.c2p(s_sine_end, 0.0),
                stroke_width=0.0,
                fill_color=DANGER_RED,
                fill_opacity=0.20,
            )

            all_pts = list(pts_sine)
            if sv > 1.0:
                ss_flat = np.linspace(1.0, sv, 20)
                all_pts.extend([ax.c2p(si, 0.0) for si in ss_flat[1:]])

            curve = VMobject().set_points_smoothly(all_pts).set_color(DANGER_RED).set_stroke(width=4.0)
            if sv >= 1.34:
                return VGroup(fill_poly, curve)
            head_dot = Dot(all_pts[-1], radius=0.06, color=DANGER_RED)
            return VGroup(fill_poly, curve, head_dot)

        live_pulse = always_redraw(get_pulse_draw)

        # ------------------------------------------------------------------
        # 7. Step 2 Elements: Peak Bending State, Root Stress & Pure Goal
        # ------------------------------------------------------------------
        ref_centerline = DashedLine(
            [x0, y0_base, 0.0], [x0 + L, y0_base, 0.0],
            color=TEXT_DIM, stroke_width=1.6, dash_length=0.12
        )

        # Peak downward flexure geometry (delta = 0.72)
        beam_peak, tx_pk, ty_pk, th_pk = get_cantilever_state(0.72, y_shift=0.0)
        pcb_peak = get_pcb_mass(tx_pk, ty_pk, th_pk)
        lbl_mass_peak = get_pcb_label(tx_pk, ty_pk, th_pk)

        # Root stress indicator positioned cleanly above-right of clamp (zero wall overlap)
        root_pt = np.array([x0 + 0.08, y0_base + h / 2.0, 0.0])
        stress_dot = Dot(root_pt, radius=0.075, color=FORCE_GOLD)
        stress_ring = Circle(radius=0.14, color=DANGER_RED, stroke_width=3.2).move_to(root_pt)
        stress_leader = Line(
            root_pt + np.array([0.11, 0.11, 0.0]),
            root_pt + np.array([0.45, 0.45, 0.0]),
            color=DANGER_RED, stroke_width=2.6
        )
        lbl_sigma = MathTex(r"\sigma_{\max}", font_size=36, color=DANGER_RED).next_to(
            stress_leader.get_end(), RIGHT + UP * 0.15, buff=0.08
        )
        root_stress_grp = VGroup(stress_ring, stress_dot, stress_leader, lbl_sigma)

        # Pure symbolic design constraint
        constraint = MathTex(
            r"\sigma_{\max}", r"\ \le\ ", r"\sigma_{\text{allow}}",
            font_size=50,
        ).move_to([3.55, -1.78, 0.0])
        constraint[0].set_color(DANGER_RED)
        constraint[1].set_color(TEXT_WHITE)
        constraint[2].set_color(SAFE_GREEN)

        goal_lbl = MathTex(
            r"\text{Find } d",
            font_size=40,
            color=SPRING_CYAN,
        ).next_to(constraint, DOWN, buff=0.30)

        # ==================================================================
        # TIMELINE CHOREOGRAPHY & FRAME-ACCURATE CUEPOINTS (3.0, 7.5, 13.0)
        # ==================================================================

        # --- STEP 0: Physical Schematic & Symbolic Inputs (0.0s - 3.0s) ---
        self.play(FadeIn(title, shift=DOWN * 0.15), run_time=0.5)
        self.play(
            FadeIn(ground_grp),
            FadeIn(container_grp),
            FadeIn(beam0),
            FadeIn(pcb0),
            FadeIn(lbl_mass0),
            run_time=0.8,
        )
        self.play(FadeIn(dims_group, shift=UP * 0.08), run_time=0.7)
        self.wait(1.0)  # Exact Cuepoint 0 = 3.0s

        # --- STEP 1: Drop Impact + Synchronized Pulse & Dynamic Flexure (3.0s - 7.5s) ---
        drop_group = VGroup(container_grp, beam0, pcb0, lbl_mass0, dims_group)
        self.play(drop_group.animate.shift(DOWN * drop_offset), run_time=0.35, rate_func=rush_into)

        self.play(
            FadeIn(ground_impact),
            FadeIn(ripple1, scale=0.6),
            FadeIn(ripple2, scale=0.6),
            GrowArrow(accel_arrow),
            FadeIn(accel_lbl, shift=RIGHT * 0.10),
            run_time=0.80,
        )
        self.play(
            FadeOut(dims_group),
            FadeIn(ax),
            FadeIn(lbl_t),
            FadeIn(lbl_a),
            FadeIn(t0_line),
            FadeIn(lbl_t0),
            FadeIn(peak_line),
            FadeIn(lbl_peak),
            Write(formula_pulse),
            run_time=0.80,
        )

        # Live beam updater coupled to normalized shock pulse s_prog
        beam_dyn = beam0.copy()
        pcb_dyn = pcb0.copy()
        lbl_dyn = lbl_mass0.copy()
        self.remove(beam0, pcb0, lbl_mass0)
        self.add(beam_dyn, pcb_dyn, lbl_dyn, live_pulse)

        def sync_beam_updater(mob):
            sv = s_prog.get_value()
            disp = 0.50 * sdof_half_sine_norm(sv, beta=2.2)
            b_c, tx_c, ty_c, th_c = get_cantilever_state(disp, y_shift=0.0)
            p_c = get_pcb_mass(tx_c, ty_c, th_c)
            l_c = get_pcb_label(tx_c, ty_c, th_c)
            beam_dyn.become(b_c)
            pcb_dyn.become(p_c)
            lbl_dyn.become(l_c)

        beam_dyn.add_updater(sync_beam_updater)
        self.play(s_prog.animate.set_value(1.35), run_time=1.80, rate_func=linear)
        beam_dyn.clear_updaters()
        self.play(FadeIn(peak_dot, scale=0.6), run_time=0.25)
        self.wait(0.50)  # Exact Cuepoint 1 = 7.5s

        # --- STEP 2: Peak Bending State, Root Stress & Design Goal (7.5s - 13.0s) ---
        self.play(
            Create(ref_centerline),
            Transform(beam_dyn, beam_peak),
            Transform(pcb_dyn, pcb_peak),
            Transform(lbl_dyn, lbl_mass_peak),
            run_time=1.30,
            rate_func=smooth,
        )
        self.play(
            FadeIn(root_stress_grp, scale=0.85),
            Write(constraint),
            FadeIn(goal_lbl, shift=UP * 0.12),
            run_time=1.40,
        )
        self.wait(2.80)  # Exact Cuepoint 2 = 13.0s
