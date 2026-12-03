"""
SLIDE-08: LaplaceTransferScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 2 (Mathematical Theory & Derivations)
Allocated Time: 15:00 – 17:00 (120 s)

3Blue1Brown Fullscreen Aesthetic & Continuous Storytelling:
  - 100% borderless, pure dark canvas (#000000)
  - Strict AGENTS.md palette (#FF644E Inertia, #83C167 Damping, #58C4DD Spring & g(t), #FFB703 F(t)/Z(s), #0097F1 H(s)/X(s))
  - Seamless narrative bridge from SLIDE-07 ("Requires SRS Theory") to SLIDE-09 ("g(t) & Duhamel Convolution"):
      Step 0 (0.0s - 3.5s): Arbitrary transient shock pulse F(t) hitting SDOF from rest x(0)=x'(0)=0 -> Time-domain ODE
      Step 1 (3.5s - 7.8s): Laplace operator L turns ODE into algebraic (ms^2+cs+k)X(s)=F(s) & pauses on Z(s) brace
      Step 2 (7.8s - 9.8s): Factor m into canonical damping form m(s^2 + 2*zeta*omega_n*s + omega_n^2) X(s) = F(s)
      Step 3 (9.8s - 15.8s): Transfer function H(s), signal-flow block F(s) -> [H(s)] -> X(s), and inverse-Laplace bridge g(t)
"""

from manim import *
import numpy as np


def make_mini_spring(x_pos, y_top, y_bot, coils=4, width=0.22, color=ManimColor("#58C4DD"), stroke_width=2.4):
    """Compact vertical zigzag spring for the Step 0 SDOF anchor."""
    lead = 0.08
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


def make_mini_damper(x_pos, y_top, y_bot, color=ManimColor("#83C167"), stroke_width=2.2):
    """Compact schematic dashpot damper beside the spring."""
    y_mid = (y_top + y_bot) / 2.0
    stem_top = Line([x_pos, y_top, 0.0], [x_pos, y_mid + 0.06, 0.0], color=color, stroke_width=stroke_width)
    piston = Line([x_pos - 0.08, y_mid + 0.06, 0.0], [x_pos + 0.08, y_mid + 0.06, 0.0], color=color, stroke_width=2.6)
    cyl = VGroup(
        Line([x_pos - 0.12, y_mid + 0.14, 0.0], [x_pos - 0.12, y_mid - 0.16, 0.0], color=color, stroke_width=stroke_width),
        Line([x_pos - 0.12, y_mid - 0.16, 0.0], [x_pos + 0.12, y_mid - 0.16, 0.0], color=color, stroke_width=stroke_width),
        Line([x_pos + 0.12, y_mid - 0.16, 0.0], [x_pos + 0.12, y_mid + 0.14, 0.0], color=color, stroke_width=stroke_width),
    )
    stem_bot = Line([x_pos, y_mid - 0.16, 0.0], [x_pos, y_bot, 0.0], color=color, stroke_width=stroke_width)
    return VGroup(stem_top, piston, cyl, stem_bot)


class LaplaceTransferScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        CORAL      = ManimColor("#FF644E")   # Inertia: m, x'', s^2
        GREEN      = ManimColor("#83C167")   # Damping: c, x', s, 2 zeta omega_n
        CYAN       = ManimColor("#58C4DD")   # Stiffness & Impulse Response: k, x, omega_n^2, g(t)
        AMBER      = ManimColor("#FFB703")   # Shock Excitation & Impedance: F(t), F(s), Z(s)
        UT_BLUE    = ManimColor("#0097F1")   # Transfer Function & Output: H(s), X(s), L operator
        TEXT_WHITE = ManimColor("#FFFFFF")
        TEXT_OFFWH = ManimColor("#ECEFF4")
        SLATE      = ManimColor("#B0B8C4")
        DIM        = ManimColor("#475569")
        BG_DARK    = ManimColor("#0B1120")

        # ------------------------------------------------------------------
        # 2. Minimalist Floating Title (2 words, no banner, no rule)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Laplace Formulation}",
            font_size=42,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.38, 0.0])

        # ------------------------------------------------------------------
        # 3. Step 0 Visual Anchor: Arbitrary Shock Pulse F(t) -> SDOF at Rest
        # ------------------------------------------------------------------
        # Left: mini transient pulse F(t)
        ax_mini = Axes(
            x_range=[0.0, 1.4, 0.5],
            y_range=[0.0, 1.2, 0.5],
            x_length=1.95,
            y_length=1.05,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.0,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.11,
                "tip_height": 0.11,
            },
        ).move_to([-3.95, 1.42, 0.0])

        ts_p = np.linspace(0.0, 1.0, 60)
        pts_p = [ax_mini.c2p(ti, np.sin(np.pi * ti) * (1.0 + 0.25 * np.sin(2.5 * np.pi * ti))) for ti in ts_p]
        pts_p_full = pts_p + [ax_mini.c2p(1.25, 0.0)]
        pulse_mini_fill = Polygon(
            ax_mini.c2p(0.0, 0.0), *pts_p, ax_mini.c2p(1.0, 0.0),
            stroke_width=0.0, fill_color=AMBER, fill_opacity=0.22
        )
        pulse_mini_curve = VMobject().set_points_smoothly(pts_p_full).set_color(AMBER).set_stroke(width=3.2)
        lbl_ft_mini = MathTex(r"F(t)", font_size=34, color=AMBER).next_to(ax_mini, UP, buff=0.14)
        mini_pulse_grp = VGroup(ax_mini, pulse_mini_fill, pulse_mini_curve, lbl_ft_mini)

        # Center: compact SDOF spring-damper-mass
        sdof_cx = -1.25
        y_ceil_m = 2.15
        y_mass_top = 1.25
        ceil_mini = Line([sdof_cx - 0.52, y_ceil_m, 0.0], [sdof_cx + 0.52, y_ceil_m, 0.0], color=DIM, stroke_width=2.6)
        spring_mini = make_mini_spring(sdof_cx - 0.22, y_ceil_m, y_mass_top, color=CYAN)
        damper_mini = make_mini_damper(sdof_cx + 0.22, y_ceil_m, y_mass_top, color=GREEN)
        mass_mini = RoundedRectangle(
            corner_radius=0.07, width=0.86, height=0.46,
            color=CORAL, stroke_width=2.4, fill_color=CORAL, fill_opacity=0.22
        ).move_to([sdof_cx, y_mass_top - 0.23, 0.0])
        lbl_m_mini = MathTex(r"m", font_size=30, color=TEXT_WHITE).move_to(mass_mini)
        lbl_k_mini = MathTex(r"k", font_size=26, color=CYAN).move_to([sdof_cx - 0.50, 1.72, 0.0])
        lbl_c_mini = MathTex(r"c", font_size=26, color=GREEN).move_to([sdof_cx + 0.50, 1.72, 0.0])
        mini_sdof_grp = VGroup(ceil_mini, spring_mini, damper_mini, mass_mini, lbl_m_mini, lbl_k_mini, lbl_c_mini)

        arrow_pulse_to_sdof = Arrow(
            start=[-2.80, 1.42, 0.0],
            end=[-1.82, 1.42, 0.0],
            buff=0.0,
            color=AMBER,
            stroke_width=3.2,
            tip_length=0.16,
        )

        # Right: Rest initial conditions justifying clean Laplace derivative transform
        ic_tex = MathTex(
            r"x(0) = 0,\;\;\dot{x}(0) = 0",
            font_size=36,
            color=SLATE,
        ).move_to([2.45, 1.42, 0.0])

        top_motif_grp = VGroup(mini_pulse_grp, arrow_pulse_to_sdof, mini_sdof_grp, ic_tex)

        # ------------------------------------------------------------------
        # 4. Equations — Exact Positional Index Coloring (Zero Substring Bugs)
        # ------------------------------------------------------------------
        # Step 0: Time-domain SDOF ODE (centered below visual anchor)
        # Indices:  0     1        2    3     4       5    6    7    8     9
        eq0 = MathTex(
            r"m", r"\ddot{x}", r"+", r"c", r"\dot{x}", r"+", r"k", r"x", r"=", r"F(t)",
            font_size=56,
        ).move_to([0.0, -0.58, 0.0])
        eq0[0].set_color(CORAL)
        eq0[1].set_color(CORAL)
        eq0[3].set_color(GREEN)
        eq0[4].set_color(GREEN)
        eq0[6].set_color(CYAN)
        eq0[7].set_color(CYAN)
        eq0[9].set_color(AMBER)

        # Step 1a: Laplace operator arrow pointing down from dimmed eq0
        laplace_arrow = Arrow(
            start=[0.0, 1.62, 0.0],
            end=[0.0, 0.86, 0.0],
            buff=0.0,
            color=UT_BLUE,
            stroke_width=3.4,
            tip_length=0.18,
        )
        laplace_op = MathTex(r"\mathcal{L}\{\cdot\}", font_size=36, color=UT_BLUE).next_to(laplace_arrow, RIGHT, buff=0.22)
        laplace_rule = MathTex(r"\frac{d}{dt} \;\mapsto\; s", font_size=32, color=SLATE).next_to(laplace_arrow, LEFT, buff=0.24)
        laplace_grp = VGroup(laplace_arrow, laplace_op, laplace_rule)

        # Step 1b: Algebraic s-domain polynomial
        # Indices:  0    1     2     3    4     5    6    7    8     9      10    11
        eq1 = MathTex(
            r"(", r"m", r"s^2", r"+", r"c", r"s", r"+", r"k", r")", r"X(s)", r"=", r"F(s)",
            font_size=52,
        ).move_to([0.0, 0.25, 0.0])
        eq1[1].set_color(CORAL)
        eq1[2].set_color(CORAL)
        eq1[4].set_color(GREEN)
        eq1[5].set_color(GREEN)
        eq1[7].set_color(CYAN)
        eq1[9].set_color(UT_BLUE)
        eq1[11].set_color(AMBER)

        # Dynamic Impedance Z(s) highlighted in its natural place under (m s^2 + c s + k)
        z_span = VGroup(*eq1[0:9])
        z_brace = Brace(z_span, DOWN, color=AMBER, buff=0.16)
        z_lbl = MathTex(
            r"Z(s)", r"\;\;\text{(Dynamic Impedance)}",
            font_size=34,
        ).next_to(z_brace, DOWN, buff=0.16)
        z_lbl[0].set_color(AMBER)
        z_lbl[1].set_color(SLATE)

        # Step 1c: Canonical factored damping form
        # Indices:  0    1    2     3     4               5    6            7    8      9     10
        eq2 = MathTex(
            r"m", r"(", r"s^2", r"+", r"2\zeta\omega_n s", r"+", r"\omega_n^2", r")", r"X(s)", r"=", r"F(s)",
            font_size=52,
        ).move_to([0.0, 0.25, 0.0])
        eq2[0].set_color(CORAL)
        eq2[2].set_color(CORAL)
        eq2[4].set_color(GREEN)
        eq2[6].set_color(CYAN)
        eq2[8].set_color(UT_BLUE)
        eq2[10].set_color(AMBER)

        # Step 2a: Transfer Function H(s) properly color-coded per token
        # Indices:  0      1    2      3    4      5    6    7      8      9     10
        eq3 = MathTex(
            r"H(s)", r"=", r"\frac{X(s)}{F(s)}", r"=", r"\frac{1}{m(s^2 + 2\zeta\omega_n s + \omega_n^2)}",
            font_size=48,
        ).move_to([0.0, 1.78, 0.0])
        eq3[0].set_color(UT_BLUE)
        eq3[2][0:4].set_color(UT_BLUE)   # X(s)
        eq3[2][5:9].set_color(AMBER)     # F(s)
        # Denominator of eq3[4]: "1", line, "m(s^2 + 2\zeta\omega_n s + \omega_n^2)"
        eq3[4][0].set_color(TEXT_WHITE)   # 1
        eq3[4][2].set_color(CORAL)        # m
        eq3[4][4:6].set_color(CORAL)      # s^2
        eq3[4][7:12].set_color(GREEN)     # 2\zeta\omega_n s
        eq3[4][13:16].set_color(CYAN)     # \omega_n^2

        box_h = SurroundingRectangle(
            eq3,
            buff=0.24,
            corner_radius=0.14,
            stroke_color=UT_BLUE,
            stroke_width=2.6,
        )

        # Step 2b: Input -> Transfer Block -> Output pipeline (symmetric equal-length arrows)
        y_flow = -0.30
        flow_in = MathTex(r"F(s)", font_size=44, color=AMBER).move_to([-4.25, y_flow, 0.0])
        flow_box_rect = RoundedRectangle(
            corner_radius=0.15, width=2.10, height=1.02,
            color=UT_BLUE, stroke_width=2.8, fill_color=ManimColor("#091A2E"), fill_opacity=0.95
        ).move_to([-1.35, y_flow, 0.0])
        flow_box_tex = MathTex(r"H(s)", font_size=46, color=TEXT_WHITE).move_to(flow_box_rect)
        flow_box = VGroup(flow_box_rect, flow_box_tex)

        flow_out = MathTex(r"X(s)", r"=", r"H(s)", r"\,F(s)", font_size=44).move_to([2.95, y_flow, 0.0])
        flow_out[0].set_color(UT_BLUE)
        flow_out[1].set_color(TEXT_WHITE)
        flow_out[2].set_color(UT_BLUE)
        flow_out[3].set_color(AMBER)

        flow_a1 = Arrow(start=flow_in.get_right(), end=flow_box_rect.get_left(), buff=0.22, color=AMBER, stroke_width=3.6, tip_length=0.20)
        flow_a2 = Arrow(start=flow_box_rect.get_right(), end=flow_out.get_left(), buff=0.22, color=UT_BLUE, stroke_width=3.6, tip_length=0.20)

        # Step 2c: Inverse-Laplace bridge directly into SLIDE-09's opening formula g(t)
        bridge_g = MathTex(
            r"g(t)", r"=", r"\mathcal{L}^{-1}\{H(s)\}", r"\;\xrightarrow{\;\zeta = 0\;}\;", r"\frac{1}{m\omega_n}", r"\sin(\omega_n t)",
            font_size=46,
        ).move_to([0.0, -2.08, 0.0])
        bridge_g[0].set_color(CYAN)
        bridge_g[1].set_color(TEXT_WHITE)
        bridge_g[2][0:3].set_color(UT_BLUE)   # L^{-1}
        bridge_g[2][4:8].set_color(UT_BLUE)   # H(s)
        bridge_g[3].set_color(SLATE)
        bridge_g[4].set_color(TEXT_OFFWH)
        bridge_g[5].set_color(CYAN)

        # ==================================================================
        # TIMELINE CHOREOGRAPHY & EXACT CUEPOINTS (3.5, 7.8, 9.8, 15.8)
        # ==================================================================

        # --- STEP 0: Physical SDOF + Transient Shock -> Time-Domain ODE (0.0s - 3.5s) ---
        self.play(FadeIn(title, shift=DOWN * 0.15), run_time=0.50)
        self.play(
            FadeIn(mini_pulse_grp),
            GrowArrow(arrow_pulse_to_sdof),
            FadeIn(mini_sdof_grp),
            FadeIn(ic_tex, shift=LEFT * 0.12),
            run_time=0.90,
        )
        self.play(Write(eq0), run_time=1.20)
        self.wait(0.90)  # Exact Cuepoint 0 = 3.50s

        # --- STEP 1: Laplace Transform & Pause on Dynamic Impedance Z(s) Brace (3.5s - 7.8s) ---
        self.play(
            FadeOut(top_motif_grp, shift=UP * 0.15),
            eq0.animate.scale(0.82).move_to([0.0, 2.08, 0.0]),
            run_time=0.80,
        )
        self.play(
            eq0.animate.set_opacity(0.55),
            GrowArrow(laplace_arrow),
            FadeIn(laplace_op, shift=LEFT * 0.10),
            FadeIn(laplace_rule, shift=RIGHT * 0.10),
            run_time=0.75,
        )
        self.play(Write(eq1), run_time=1.00)
        self.play(
            GrowFromCenter(z_brace),
            FadeIn(z_lbl, shift=UP * 0.10),
            run_time=0.90,
        )
        self.wait(0.85)  # Exact Cuepoint 1 = 7.80s (Pauses cleanly on Z(s) Dynamic Impedance brace)

        # --- STEP 2: Factor Mass into Canonical Damping Form (7.8s - 9.8s) ---
        self.play(
            FadeOut(z_brace),
            FadeOut(z_lbl),
            FadeTransform(eq1, eq2),
            run_time=1.05,
        )
        self.wait(0.95)  # Exact Cuepoint 2 = 9.80s

        # --- STEP 3: Transfer Function Block & Inverse-Laplace Bridge to SLIDE-09 (9.8s - 15.8s) ---
        self.play(
            FadeOut(eq0),
            FadeOut(laplace_grp),
            FadeTransform(eq2, eq3),
            run_time=1.10,
        )
        self.play(Create(box_h), run_time=0.55)
        self.play(
            FadeIn(flow_in, shift=RIGHT * 0.12),
            GrowArrow(flow_a1),
            FadeIn(flow_box, scale=0.92),
            GrowArrow(flow_a2),
            FadeIn(flow_out, shift=LEFT * 0.12),
            run_time=1.35,
        )
        self.play(Write(bridge_g), run_time=1.40)
        self.wait(1.60)  # Exact Cuepoint 3 = 15.80s
