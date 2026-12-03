"""
SLIDE-06: RayleighSDOFScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 1 (Physical Foundations & Modeling)

3Blue1Brown Fullscreen Aesthetic:
  - 100% borderless, pure dark canvas (#000000)
  - Zero header banners, zero dividing bars, zero bulky cards
  - Color continuity with SLIDE-05: CYAN (#58C4DD) = elastic beam & spring stiffness k; AMBER (#FFB703) = mass (m_PCB, m_eq)
  - Scientifically accurate vertical SDOF morph: horizontal cantilever bending transversely in y
    condenses via Rayleigh quotient (m_eq = m_PCB + 0.23 m_beam) and morphs cleanly into a
    vertical transverse spring (k = 3EI/l^3 = Ebd^3/(4l^3)) oscillating vertically in y(t).
  - Step 0 (0.0s - 3.0s): Continuous cantilever beam vibrating vertically (transverse bending)
  - Step 1 (3.0s - 7.5s): Rayleigh kinetic-energy mass condensation -> m_eq = m_PCB + 0.23 m_beam
  - Step 2 (7.5s - 13.0s): Clean morph to vertical SDOF spring-mass, stiffness k, natural period tau_n, vertical ringdown
"""

from manim import *
import numpy as np


def make_vertical_spring(x_pos, y_top, y_bot, coils=7, width=0.38, color=ManimColor("#58C4DD"), stroke_width=2.8):
    """Creates a crisp vertical zigzag spring between y_top and y_bot with deterministic point count."""
    total_len = y_top - y_bot
    lead = min(0.18, max(0.05, total_len * 0.10))
    y0 = y_top - lead
    y1 = y_bot + lead
    pts = [np.array([x_pos, y_top, 0.0]), np.array([x_pos, y0, 0.0])]
    n_pts = coils * 2
    for i in range(n_pts):
        frac = (i + 0.5) / n_pts
        y = y0 + frac * (y1 - y0)
        side = 1.0 if (i % 2 == 0) else -1.0
        pts.append(np.array([x_pos + side * (width / 2.0), y, 0.0]))
    pts.append(np.array([x_pos, y1, 0.0]))
    pts.append(np.array([x_pos, y_bot, 0.0]))
    return VMobject().set_points_as_corners(pts).set_color(color).set_stroke(width=stroke_width)


def make_ceiling(x_center, y_ceil, half_w=0.82, color=ManimColor("#475569")):
    """Creates a rigid ceiling support with diagonal hatches matching SLIDE-03C/04A/04B."""
    bar = Line([x_center - half_w, y_ceil, 0.0], [x_center + half_w, y_ceil, 0.0], color=color, stroke_width=2.8)
    hatches = VGroup(*[
        Line([x, y_ceil, 0.0], [x + 0.12, y_ceil + 0.14, 0.0], color=color, stroke_width=1.5)
        for x in np.linspace(x_center - half_w + 0.08, x_center + half_w - 0.12, 7)
    ])
    return VGroup(bar, hatches)


class RayleighSDOFScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & Color Palette Invariants (Pure #000000 & Unified Roles)
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        CYAN        = ManimColor("#58C4DD")   # Elastic beam & vertical spring stiffness k
        AMBER       = ManimColor("#FFB703")   # PCB mass, distributed inertia, m_eq
        TEXT_WHITE  = ManimColor("#FFFFFF")
        TEXT_OFFWH  = ManimColor("#ECEFF4")
        TEXT_MUTED  = ManimColor("#B0B8C4")
        DIM         = ManimColor("#64748B")
        WALL_DARK   = ManimColor("#1E293B")
        WALL_STROKE = ManimColor("#475569")
        WALL_ACCENT = ManimColor("#334155")

        # ------------------------------------------------------------------
        # 2. Minimal Floating Title (3 words, no banner, no rule)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Continuous to SDOF}",
            font_size=42,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.38, 0.0])

        # ------------------------------------------------------------------
        # 3. Cantilever Geometry & Helpers (Left Half, Vertical Transverse Flex)
        # ------------------------------------------------------------------
        x0 = -5.25
        y0 = -0.35
        L  = 2.85
        h  = 0.20
        w_m, h_m = 0.90, 0.56

        def get_cantilever_state(delta, fill_opacity=0.86):
            xi_vals = np.linspace(0.0, L, 60)
            if abs(delta) < 1e-6:
                w_vals = np.zeros_like(xi_vals)
                theta = np.zeros_like(xi_vals)
            else:
                w_vals = delta * (1.5 * (xi_vals / L) ** 2 - 0.5 * (xi_vals / L) ** 3)
                w_prime = delta * (3.0 * xi_vals / (L ** 2) - 1.5 * (xi_vals ** 2) / (L ** 3))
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
                stroke_color=CYAN,
                stroke_width=2.6,
                fill_color=CYAN,
                fill_opacity=fill_opacity,
            )
            tip_x = x0 + L
            tip_y = y0 + w_vals[-1]
            tip_angle = theta[-1]
            return beam_poly, tip_x, tip_y, tip_angle

        def get_pcb_mass(center_x, center_y, angle=0.0):
            box = RoundedRectangle(
                corner_radius=0.08,
                width=w_m,
                height=h_m,
                color=AMBER,
                stroke_width=2.5,
                fill_color=AMBER,
                fill_opacity=0.92,
            )
            chip = Rectangle(
                width=0.34,
                height=0.25,
                color=ManimColor("#78350F"),
                stroke_width=1.4,
                fill_color=WALL_DARK,
                fill_opacity=1.0,
            )
            pin1 = Line(LEFT * 0.20, LEFT * 0.16, color=AMBER, stroke_width=1.6)
            pin2 = Line(RIGHT * 0.16, RIGHT * 0.20, color=AMBER, stroke_width=1.6)
            pcb = VGroup(box, chip, pin1, pin2)
            pcb.move_to([center_x, center_y, 0.0])
            if abs(angle) > 1e-6:
                pcb.rotate(angle, about_point=[center_x, center_y, 0.0])
            return pcb

        def get_pcb_tip_center(tip_x, tip_y, tip_angle):
            return (
                tip_x + (w_m / 2.0) * np.cos(tip_angle),
                tip_y + (w_m / 2.0) * np.sin(tip_angle),
            )

        def get_pcb_label(tip_x, tip_y, tip_angle):
            cx, cy = get_pcb_tip_center(tip_x, tip_y, tip_angle)
            nx = -np.sin(tip_angle)
            ny = np.cos(tip_angle)
            off = h_m / 2.0 + 0.34
            return MathTex(r"m_{\text{PCB}}", font_size=34, color=AMBER).move_to(
                [cx + off * nx, cy + off * ny, 0.0]
            )

        def get_beam_label(delta):
            mid_w = delta * (1.5 * 0.25 - 0.5 * 0.125)
            lbl = MathTex(r"m_{\text{beam}}", r"=", r"\rho b d l", font_size=34)
            lbl[0].set_color(CYAN)
            lbl[1].set_color(TEXT_WHITE)
            lbl[2].set_color(TEXT_OFFWH)
            lbl.move_to([x0 + L / 2.0 - 0.08, y0 + mid_w + 0.62, 0.0])
            return lbl

        # ------------------------------------------------------------------
        # 4. Clamped Support Wall
        # ------------------------------------------------------------------
        wall = Rectangle(
            width=0.36,
            height=2.55,
            color=WALL_STROKE,
            stroke_width=2.2,
            fill_color=WALL_DARK,
            fill_opacity=1.0,
        ).move_to([-5.43, y0, 0.0])

        wall_hatches = VGroup(*[
            Line([-5.78, y - 0.15, 0.0], [-5.61, y + 0.05, 0.0], color=WALL_ACCENT, stroke_width=1.5)
            for y in np.linspace(y0 - 1.10, y0 + 1.10, 8)
        ])

        clamp_plate = Rectangle(
            width=0.18,
            height=0.60,
            color=WALL_STROKE,
            stroke_width=2.0,
            fill_color=WALL_ACCENT,
            fill_opacity=1.0,
        ).move_to([-5.25, y0, 0.0])
        bolt1 = Dot([-5.25, y0 + 0.18, 0.0], radius=0.035, color=TEXT_MUTED)
        bolt2 = Dot([-5.25, y0 - 0.18, 0.0], radius=0.035, color=TEXT_MUTED)
        wall_group = VGroup(wall, wall_hatches, clamp_plate, bolt1, bolt2)

        # ------------------------------------------------------------------
        # 5. Baseline State (Step 0)
        # ------------------------------------------------------------------
        beam0, tx0, ty0, th0 = get_cantilever_state(0.0)
        cx0, cy0 = get_pcb_tip_center(tx0, ty0, th0)
        pcb0 = get_pcb_mass(cx0, cy0, th0)
        lbl_pcb0 = get_pcb_label(tx0, ty0, th0)
        lbl_beam0 = get_beam_label(0.0)

        # ------------------------------------------------------------------
        # 6. Right-Side Aligned Derivation Stack (Zero Overlaps, >= 42pt)
        # ------------------------------------------------------------------
        x_eq = 3.25

        formula_meq = MathTex(
            r"m_{\text{eq}}", r"=", r"m_{\text{PCB}}", r"+", r"0.23\,m_{\text{beam}}",
            font_size=42,
        ).move_to([x_eq, 1.60, 0.0])
        formula_meq[0].set_color(AMBER)
        formula_meq[1].set_color(TEXT_WHITE)
        formula_meq[2].set_color(AMBER)
        formula_meq[3].set_color(TEXT_WHITE)
        formula_meq[4].set_color(CYAN)

        formula_k = MathTex(
            r"k", r"=", r"\frac{3EI}{l^3}", r"=", r"\frac{E b \, d^3}{4 l^3}",
            font_size=44,
        ).move_to([x_eq, 0.05, 0.0])
        formula_k[0].set_color(CYAN)
        formula_k[1].set_color(TEXT_WHITE)
        formula_k[2].set_color(TEXT_OFFWH)
        formula_k[3].set_color(TEXT_WHITE)
        formula_k[4].set_color(CYAN)

        formula_tau = MathTex(
            r"\tau_n", r"=", r"2\pi", r"\sqrt{\frac{m_{\text{eq}}}{k}}",
            font_size=50,
        ).move_to([x_eq, -1.65, 0.0])
        formula_tau[0].set_color(TEXT_WHITE)
        formula_tau[1].set_color(TEXT_WHITE)
        formula_tau[2].set_color(TEXT_WHITE)
        formula_tau[3].set_color(TEXT_WHITE)
        formula_tau[3][2:5].set_color(AMBER)
        formula_tau[3][6].set_color(CYAN)

        # ------------------------------------------------------------------
        # 7. Step 2 Vertical SDOF Coordinates & Elements
        # ------------------------------------------------------------------
        x_sdof = -3.45
        y_ceil = 1.85
        y_eq   = -0.60
        y_spring_bot = y_eq + h_m / 2.0

        ceiling = make_ceiling(x_sdof, y_ceil, half_w=0.86, color=WALL_STROKE)
        eq_dash = DashedLine(
            [x_sdof - 0.96, y_eq, 0.0],
            [x_sdof + 0.54, y_eq, 0.0],
            color=DIM,
            stroke_width=1.6,
            dash_length=0.10,
        )

        # Vertical degree-of-freedom coordinate y(t) arrow left of mass
        y_dof_arrow = DoubleArrow(
            start=[x_sdof - 1.18, y_eq - 0.48, 0.0],
            end=[x_sdof - 1.18, y_eq + 0.48, 0.0],
            color=TEXT_MUTED,
            buff=0.0,
            stroke_width=2.0,
            tip_length=0.11,
        )
        lbl_yt = MathTex(r"y(t)", font_size=34, color=TEXT_MUTED).next_to(y_dof_arrow, LEFT, buff=0.14)

        # Matching-topology vertical line -> vertical spring (zero vertex twisting)
        beam_center_horiz = Line([x0, y0, 0.0], [tx0, y0, 0.0], color=CYAN, stroke_width=4.0)
        vert_rod = make_vertical_spring(
            x_sdof, y_ceil, y_spring_bot, coils=7, width=0.0, color=CYAN, stroke_width=3.6
        )
        spring_vert = make_vertical_spring(
            x_sdof, y_ceil, y_spring_bot, coils=7, width=0.40, color=CYAN, stroke_width=3.0
        )

        lbl_k_vert = MathTex(r"k", font_size=40, color=CYAN).move_to([x_sdof - 0.66, (y_ceil + y_spring_bot) / 2.0, 0.0])
        lbl_meq_vert = MathTex(r"m_{\text{eq}}", font_size=36, color=AMBER).move_to([x_sdof + w_m / 2.0 + 0.66, y_eq, 0.0])

        # ==================================================================
        # TIMELINE CHOREOGRAPHY & FRAME-ACCURATE CUEPOINTS (3.0, 7.5, 13.0)
        # ==================================================================

        # --- STEP 0: Continuous Cantilever Vibrating Vertically (0.0s - 3.0s) ---
        self.play(FadeIn(title, shift=DOWN * 0.15), run_time=0.5)
        self.play(
            FadeIn(wall_group),
            FadeIn(beam0),
            FadeIn(pcb0),
            FadeIn(lbl_pcb0),
            FadeIn(lbl_beam0),
            run_time=0.6,
        )

        vgroup_cantilever = VGroup(beam0, pcb0, lbl_pcb0, lbl_beam0)

        def flex_update(mob, alpha):
            delta = 0.42 * np.sin(2.0 * np.pi * 1.5 * alpha) * (1.0 - alpha)
            b_curr, tx, ty, th = get_cantilever_state(delta)
            cx, cy = get_pcb_tip_center(tx, ty, th)
            p_curr = get_pcb_mass(cx, cy, th)
            lp_curr = get_pcb_label(tx, ty, th)
            lb_curr = get_beam_label(delta)
            mob[0].become(b_curr)
            mob[1].become(p_curr)
            mob[2].become(lp_curr)
            mob[3].become(lb_curr)

        self.play(UpdateFromAlphaFunc(vgroup_cantilever, flex_update), run_time=1.4, rate_func=linear)
        self.wait(0.5)  # Exact Cuepoint 0 = 3.0s

        # --- STEP 1: Rayleigh Kinetic-Energy Mass Condensation (3.0s - 7.5s) ---
        beam_translucent, _, _, _ = get_cantilever_state(0.0, fill_opacity=0.14)
        self.play(
            FadeOut(lbl_beam0, run_time=0.4),
            Transform(beam0, beam_translucent, run_time=0.7),
        )

        # Distributed mass packets weighted by Rayleigh shape psi(xi) across full span
        xi_fracs = np.linspace(0.14, 0.94, 8)
        packets = VGroup(*[
            Dot(
                [x0 + f * L, y0, 0.0],
                radius=0.040 + 0.065 * (1.5 * f ** 2 - 0.5 * f ** 3),
                color=AMBER,
            )
            for f in xi_fracs
        ])
        self.play(FadeIn(packets, scale=0.5), run_time=0.35)

        # Write Rayleigh formula in sync with packets gliding into the tip mass
        self.play(
            LaggedStart(
                *[p.animate.move_to([cx0, cy0, 0.0]).set_opacity(0.0) for p in packets],
                lag_ratio=0.08,
                run_time=1.35,
            ),
            Write(formula_meq, run_time=1.35),
        )
        self.remove(packets)

        # Tip mass absorbs beam inertia & label transforms m_PCB -> m_eq
        lbl_meq_horiz = MathTex(r"m_{\text{eq}}", font_size=36, color=AMBER).move_to(lbl_pcb0.get_center())
        self.play(
            pcb0.animate.scale(1.09),
            Transform(lbl_pcb0, lbl_meq_horiz),
            run_time=0.55,
        )
        self.play(pcb0.animate.scale(1.0 / 1.09), run_time=0.35)
        self.wait(1.20)  # Exact Cuepoint 1 = 7.50s

        # --- STEP 2: Clean Morph to Vertical Spring-Mass SDOF (7.50s - 13.00s) ---
        # 2a. Cleanly dissolve translucent beam into neutral axis & remove wall (zero vertex hook)
        self.play(
            FadeOut(wall_group, run_time=0.45),
            FadeTransform(beam0, beam_center_horiz, run_time=0.45),
        )

        # 2b. Reorient beam axis upright above m_eq as m_eq settles to vertical SDOF center
        vert_line_target = Line([x_sdof, y_ceil, 0.0], [x_sdof, y_spring_bot, 0.0], color=CYAN, stroke_width=3.6)
        self.play(
            ReplacementTransform(beam_center_horiz, vert_line_target),
            pcb0.animate.move_to([x_sdof, y_eq, 0.0]),
            lbl_pcb0.animate.move_to(lbl_meq_vert.get_center()),
            FadeIn(ceiling, shift=DOWN * 0.12),
            run_time=0.75,
        )

        # 2c. Unfold vertical rod cleanly into vertical coiled spring (1-to-1 point mapping)
        self.remove(vert_line_target)
        self.add(vert_rod)
        self.play(
            ReplacementTransform(vert_rod, spring_vert),
            FadeIn(eq_dash),
            FadeIn(y_dof_arrow),
            FadeIn(lbl_yt),
            FadeIn(lbl_k_vert),
            Write(formula_k),
            run_time=1.15,
        )

        # 2d. Reveal master natural period formula
        self.play(Write(formula_tau), run_time=1.05)

        # 2e. Vertical transverse SDOF oscillation resolving cleanly to rest
        sdof_grp = VGroup(spring_vert, pcb0, lbl_pcb0)

        def sdof_vertical_osc(mob, alpha):
            disp = 0.40 * np.cos(2.0 * np.pi * 2.0 * alpha) * np.exp(-2.3 * alpha) * (1.0 - alpha)
            ym = y_eq + disp
            curr_spring = make_vertical_spring(
                x_sdof, y_ceil, ym + h_m / 2.0, coils=7, width=0.40, color=CYAN, stroke_width=3.0
            )
            curr_pcb = get_pcb_mass(x_sdof, ym, 0.0)
            curr_lbl = MathTex(r"m_{\text{eq}}", font_size=36, color=AMBER).move_to([x_sdof + w_m / 2.0 + 0.66, ym, 0.0])
            mob[0].become(curr_spring)
            mob[1].become(curr_pcb)
            mob[2].become(curr_lbl)

        self.play(UpdateFromAlphaFunc(sdof_grp, sdof_vertical_osc), run_time=1.60, rate_func=linear)
        self.wait(0.50)  # Exact Cuepoint 2 = 13.00s
