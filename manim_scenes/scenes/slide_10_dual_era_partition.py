"""
SLIDE-10: DualEraPartitionScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 2 (Mathematical Theory & Derivations)
Allocated Time: 19:30 – 21:30 (120 s)

Pedagogical Storytelling & Manim Animated Derivations:
  - Step 0 (0.0s -> 4.0s):  Era 1 Forced Phase (0 <= t <= t0): Duhamel integral + F(t) & x1(t) waveform + Primary Peak
  - Step 1 (4.0s -> 9.0s):  Causal Cutoff & Boundary State at t = t0:
      * TransformMatchingTex splits int_0^t -> int_0^{t0} + int_{t0}^t
      * F(tau) = 0 brace & Coral slash cancel second term -> frozen upper limit t0
      * Timeline draws t0 boundary (clean gap above label), F(t)=0, terminal state x(t0) & true tangent arrow x'(t0)
  - Step 2 (9.0s -> 15.5s): Full-Canvas Algebraic Derivation (Rule 4 Clean Canvas):
      * Split lag omega_n(t - tau) = omega_n(t - t0) + omega_n(t0 - tau)
      * Expand sin(alpha + beta) into cosine + sine integral rows (42pt)
      * Brace bracketed constants as x(t0) & x'(t0)/omega_n -> collapse into free vibration x2(t) (50pt framed)
  - Step 3 (15.5s -> 21.0s): Residual Launch & SRS Climax:
      * Float x2(t) equation to top, restore timeline, launch Cyan residual wave flush off true tangent vector
      * Mark Residual Peak & concise SRS = max(|x1|_max, |x2|_max)

Strict Guardrails Enforced:
  - Pure #000000 canvas, zero top header banners, floating 3-word title ("Dual Temporal Eras")
  - Strict AGENTS.md palette (#FF644E, #FFB703, #0097F1, #58C4DD, #83C167, #FFFFFF, #B0B8C4)
  - Exact screen-space tangent vector derivative at t0 (no attenuated fake slope)
  - 65" TV readability: main eqs >= 44-50pt, secondary plot/brace labels >= 34pt, strokes >= 2.6
"""

from manim import *
import numpy as np


class DualEraPartitionScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        CORAL      = ManimColor("#FF644E")   # Era 1 forced phase, x1(t), Primary Peak, cancellation slash
        AMBER      = ManimColor("#FFB703")   # Shock pulse F(t), F(tau), memory phase (t0 - tau)
        UT_BLUE    = ManimColor("#0097F1")   # Boundary t0, terminal state x(t0), x'(t0), SRS frame
        CYAN       = ManimColor("#58C4DD")   # Era 2 residual free vibration x2(t), Residual Peak
        GREEN      = ManimColor("#83C167")   # Natural frequency omega_n
        TEXT_WHITE = ManimColor("#FFFFFF")
        TEXT_OFFWH = ManimColor("#ECEFF4")
        SLATE      = ManimColor("#B0B8C4")
        DIM        = ManimColor("#475569")
        BG_PANEL   = ManimColor("#061220")

        # ------------------------------------------------------------------
        # 2. Floating 3-Word Title (Rule 1: zero banners/dividers)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Dual Temporal Eras}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.48, 0.0])

        # ------------------------------------------------------------------
        # 3. Physics Parameters & Waveform Data
        # ------------------------------------------------------------------
        t0 = 1.80
        tau_n = 2.00
        omega_n = 2.0 * np.pi / tau_n
        omega = np.pi / t0
        r_freq = omega / omega_n

        # Era 1: 0 <= t <= t0
        t_vals_1 = np.linspace(0.0, t0, 180)
        x1_vals = (1.0 / (1.0 - r_freq**2)) * (
            np.sin(omega * t_vals_1) - r_freq * np.sin(omega_n * t_vals_1)
        )
        peak1_idx = int(np.argmax(x1_vals))
        t_peak1 = float(t_vals_1[peak1_idx])     # ~1.288 s
        val_peak1 = float(x1_vals[peak1_idx])    # ~1.759

        # Terminal state at t = t0 (exact analytical derivative for flush tangent vector)
        x_t0 = float(x1_vals[-1])                # ~0.472
        v_t0 = float(
            (1.0 / (1.0 - r_freq**2))
            * (omega * np.cos(omega * t0) - r_freq * omega_n * np.cos(omega_n * t0))
        )                                        # ~-4.567

        # Era 2: t > t0 (first positive crest in [t0, t0 + tau_n] occurs at t ~ 3.40 s)
        t_vals_2 = np.linspace(t0, 5.35, 320)
        x2_vals = x_t0 * np.cos(omega_n * (t_vals_2 - t0)) + (
            v_t0 / omega_n
        ) * np.sin(omega_n * (t_vals_2 - t0))
        mask_first_crest = (t_vals_2 >= t0 + 0.5) & (t_vals_2 <= t0 + tau_n)
        sub_idx = int(np.argmax(x2_vals[mask_first_crest]))
        t_peak2 = float(t_vals_2[mask_first_crest][sub_idx])     # ~3.40 s
        val_peak2 = float(x2_vals[mask_first_crest][sub_idx])    # ~1.528

        # ------------------------------------------------------------------
        # 4. Geometric Axes & Curves (All Labels >= 34pt, Zero Overlaps)
        # ------------------------------------------------------------------
        axes = Axes(
            x_range=[0.0, 5.55, 1.0],
            y_range=[-1.95, 2.15, 1.0],
            x_length=10.50,
            y_length=3.30,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.6,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.14,
                "tip_height": 0.14,
            },
        )
        axes.shift([-4.95 - axes.c2p(0.0, 0.0)[0], -1.78 - axes.c2p(0.0, 0.0)[1], 0.0])

        lbl_y = MathTex(r"x,\,F", font_size=36, color=SLATE).next_to(
            axes.c2p(0.0, 2.02), LEFT, buff=0.20
        )
        lbl_t = MathTex(r"t", font_size=36, color=SLATE).next_to(
            axes.c2p(5.55, 0.0), RIGHT, buff=0.14
        )

        # Era 1 Force Pulse F(t)
        t_pulse = np.linspace(0.0, t0, 120)
        pts_f = [axes.c2p(tv, 1.00 * np.sin(omega * tv)) for tv in t_pulse]
        f_curve = VMobject().set_points_smoothly(pts_f).set_color(AMBER).set_stroke(width=3.2)
        f_area = Polygon(
            axes.c2p(0.0, 0.0),
            *pts_f,
            axes.c2p(t0, 0.0),
            stroke_width=0.0,
            fill_color=AMBER,
            fill_opacity=0.16,
        )
        # Placed cleanly high-left above x1(t) and clear of Primary Peak
        lbl_f = MathTex(r"F(t)", font_size=36, color=AMBER).move_to(
            axes.c2p(0.38, 1.12)
        )

        # Era 1 Forced Trajectory x1(t)
        pts_x1 = [axes.c2p(tv, xv) for tv, xv in zip(t_vals_1, x1_vals)]
        x1_curve = VMobject().set_points_smoothly(pts_x1).set_color(CORAL).set_stroke(width=4.2)

        dot_primary = Dot(axes.c2p(t_peak1, val_peak1), color=CORAL, radius=0.08)
        halo_primary = Dot(
            axes.c2p(t_peak1, val_peak1), color=CORAL, radius=0.18, fill_opacity=0.35
        )
        lbl_primary = Tex(r"\textbf{Primary Peak}", font_size=34, color=CORAL).next_to(
            dot_primary, UP, buff=0.18
        )
        primary_group = VGroup(halo_primary, dot_primary, lbl_primary)

        # Boundary at t = t0 (Dashed line ends strictly above t0 label so zero slashes cross text!)
        boundary_line = DashedLine(
            axes.c2p(t0, -1.90),
            axes.c2p(t0, 1.95),
            dash_length=0.10,
            dashed_ratio=0.55,
            color=UT_BLUE,
            stroke_width=2.6,
        )
        lbl_t0 = MathTex(r"t_0", font_size=36, color=UT_BLUE).next_to(
            axes.c2p(t0, -1.90), DOWN, buff=0.14
        )

        dot_boundary = Dot(axes.c2p(t0, x_t0), color=UT_BLUE, radius=0.09)
        halo_boundary = Dot(
            axes.c2p(t0, x_t0), color=UT_BLUE, radius=0.20, fill_opacity=0.40
        )

        # Exact screen-space tangent vector matching dx/dt ratio on (x_length, y_length)
        x_scale = 10.50 / 5.55
        y_scale = 3.30 / 4.10
        tan_dir = np.array([x_scale, y_scale * v_t0, 0.0])
        tan_unit = tan_dir / np.linalg.norm(tan_dir)
        p_t0_scr = axes.c2p(t0, x_t0)
        arrow_v = Arrow(
            start=p_t0_scr,
            end=p_t0_scr + tan_unit * 0.88,
            buff=0.0,
            color=UT_BLUE,
            stroke_width=3.6,
            tip_length=0.18,
        )
        lbl_boundary_state = MathTex(
            r"x(t_0),\,\dot{x}(t_0)",
            font_size=34,
            color=UT_BLUE,
        ).move_to(axes.c2p(t0 + 0.74, x_t0 + 0.56))
        boundary_group = VGroup(
            boundary_line, lbl_t0, halo_boundary, dot_boundary, arrow_v, lbl_boundary_state
        )

        # Era 2 Zero Force & Free Ringdown x2(t)
        f_zero_line = DashedLine(
            axes.c2p(t0, 0.0),
            axes.c2p(5.35, 0.0),
            dash_length=0.11,
            color=SLATE,
            stroke_width=2.2,
            stroke_opacity=0.70,
        )
        # Seated cleanly in open space above t = 4.40 trough where x2(4.40) = -1.53
        lbl_f_zero = MathTex(r"F(t) = 0", font_size=34, color=SLATE).move_to(
            axes.c2p(4.40, 0.42)
        )

        pts_x2 = [axes.c2p(tv, xv) for tv, xv in zip(t_vals_2, x2_vals)]
        x2_curve = VMobject().set_points_smoothly(pts_x2).set_color(CYAN).set_stroke(width=4.2)

        dot_residual = Dot(axes.c2p(t_peak2, val_peak2), color=CYAN, radius=0.08)
        halo_residual = Dot(
            axes.c2p(t_peak2, val_peak2), color=CYAN, radius=0.18, fill_opacity=0.35
        )
        lbl_residual = Tex(r"\textbf{Residual Peak}", font_size=34, color=CYAN).next_to(
            dot_residual, UP, buff=0.18
        )
        residual_group = VGroup(halo_residual, dot_residual, lbl_residual)

        # Crisp SRS envelope punchline cleanly positioned above flat zero tail
        eq_srs = MathTex(
            r"\text{SRS}", r"=", r"\max\!\big(", r"|x_1|_{\max}", r",\;", r"|x_2|_{\max}", r"\big)",
            font_size=36,
        ).move_to([3.35, 1.05, 0.0])
        eq_srs[0].set_color(TEXT_WHITE)
        eq_srs[1].set_color(TEXT_WHITE)
        eq_srs[2].set_color(SLATE)
        eq_srs[3].set_color(CORAL)
        eq_srs[4].set_color(SLATE)
        eq_srs[5].set_color(CYAN)
        eq_srs[6].set_color(SLATE)

        plot_base_grp = VGroup(axes, lbl_y, lbl_t, f_curve, f_area, lbl_f, x1_curve, primary_group)

        # ------------------------------------------------------------------
        # 5. Step 0 & Step 1 Top Equations (Causal Duhamel Integral Split)
        # ------------------------------------------------------------------
        d_eq0 = MathTex(
            r"0 \le t \le t_0",
            r"\implies",
            r"x_1(t)",
            r"=",
            r"\frac{1}{m\omega_n}",
            r"\int_0^t",
            r"F(\tau)",
            r"\sin\omega_n(t - \tau)",
            r"\,d\tau",
            font_size=46,
        ).move_to([0.0, 2.34, 0.0])
        d_eq0[0].set_color(CORAL)
        d_eq0[1].set_color(SLATE)
        d_eq0[2].set_color(CORAL)
        d_eq0[3].set_color(TEXT_WHITE)
        d_eq0[4].set_color(TEXT_OFFWH)
        d_eq0[5].set_color(CORAL)
        d_eq0[6].set_color(AMBER)
        d_eq0[7].set_color(CYAN)
        d_eq0[8].set_color(CORAL)

        # Split integral at tau = t0 (factored 1/mw_n fits comfortably inside margins at 40pt):
        d_eq1_split = MathTex(
            r"x_2(t)",
            r"=",
            r"\frac{1}{m\omega_n}\!\left(",
            r"\int_0^{t_0}",
            r"F(\tau)",
            r"\sin\omega_n(t - \tau)",
            r"\,d\tau",
            r"+",
            r"\int_{t_0}^{t}",
            r"F(\tau)",
            r"\sin\omega_n(t - \tau)",
            r"\,d\tau",
            r"\right)",
            font_size=40,
        ).move_to([0.0, 2.34, 0.0])
        d_eq1_split[0].set_color(CYAN)
        d_eq1_split[1].set_color(TEXT_WHITE)
        d_eq1_split[2].set_color(TEXT_OFFWH)
        d_eq1_split[3].set_color(UT_BLUE)
        d_eq1_split[4].set_color(AMBER)
        d_eq1_split[5].set_color(CYAN)
        d_eq1_split[6].set_color(UT_BLUE)
        d_eq1_split[7].set_color(TEXT_WHITE)
        d_eq1_split[8].set_color(SLATE)
        d_eq1_split[9].set_color(AMBER)
        d_eq1_split[10].set_color(SLATE)
        d_eq1_split[11].set_color(SLATE)
        d_eq1_split[12].set_color(TEXT_OFFWH)

        second_integral_grp = VGroup(*d_eq1_split[8:12])
        brace_f0 = Brace(d_eq1_split[9], DOWN, buff=0.08, color=CORAL)
        lbl_brace_f0 = MathTex(r"F(\tau) = 0", font_size=34, color=CORAL).next_to(
            brace_f0, DOWN, buff=0.08
        )
        slash_zero = Line(
            start=second_integral_grp.get_corner(DL) + np.array([-0.10, -0.06, 0.0]),
            end=second_integral_grp.get_corner(UR) + np.array([0.10, 0.06, 0.0]),
            color=CORAL,
            stroke_width=4.2,
        )

        # Surviving frozen-limit Duhamel integral at top (48pt)
        d_eq1_frozen = MathTex(
            r"t > t_0",
            r"\implies",
            r"x_2(t)",
            r"=",
            r"\frac{1}{m\omega_n}",
            r"\int_0^{t_0}",
            r"F(\tau)",
            r"\sin\omega_n(t - \tau)",
            r"\,d\tau",
            font_size=48,
        ).move_to([0.0, 2.34, 0.0])
        d_eq1_frozen[0].set_color(CYAN)
        d_eq1_frozen[1].set_color(SLATE)
        d_eq1_frozen[2].set_color(CYAN)
        d_eq1_frozen[3].set_color(TEXT_WHITE)
        d_eq1_frozen[4].set_color(TEXT_OFFWH)
        d_eq1_frozen[5].set_color(UT_BLUE)
        d_eq1_frozen[6].set_color(AMBER)
        d_eq1_frozen[7].set_color(CYAN)
        d_eq1_frozen[8].set_color(UT_BLUE)

        # ------------------------------------------------------------------
        # 6. Step 2 Elements: Full-Canvas Animated Trig Expansion -> Free Vibration
        # ------------------------------------------------------------------
        d_eq2_arg1 = MathTex(
            r"x_2(t)", r"=", r"\frac{1}{m\omega_n}", r"\int_0^{t_0}", r"F(\tau)",
            r"\,\sin\!\big[", r"\omega_n(t - \tau)", r"\big]", r"\,d\tau",
            font_size=44,
        ).move_to([0.0, 2.32, 0.0])
        d_eq2_arg1[0].set_color(CYAN)
        d_eq2_arg1[1].set_color(TEXT_WHITE)
        d_eq2_arg1[2].set_color(TEXT_OFFWH)
        d_eq2_arg1[3].set_color(UT_BLUE)
        d_eq2_arg1[4].set_color(AMBER)
        d_eq2_arg1[5].set_color(TEXT_WHITE)
        d_eq2_arg1[6].set_color(CYAN)
        d_eq2_arg1[7].set_color(TEXT_WHITE)
        d_eq2_arg1[8].set_color(UT_BLUE)

        d_eq2_arg2 = MathTex(
            r"x_2(t)", r"=", r"\frac{1}{m\omega_n}", r"\int_0^{t_0}", r"F(\tau)",
            r"\,\sin\!\big[", r"\omega_n(t - t_0)", r"+", r"\omega_n(t_0 - \tau)", r"\big]", r"\,d\tau",
            font_size=44,
        ).move_to([0.0, 2.32, 0.0])
        d_eq2_arg2[0].set_color(CYAN)
        d_eq2_arg2[1].set_color(TEXT_WHITE)
        d_eq2_arg2[2].set_color(TEXT_OFFWH)
        d_eq2_arg2[3].set_color(UT_BLUE)
        d_eq2_arg2[4].set_color(AMBER)
        d_eq2_arg2[5].set_color(TEXT_WHITE)
        d_eq2_arg2[6].set_color(CYAN)      # Era 2 clock (t - t0)
        d_eq2_arg2[7].set_color(TEXT_WHITE)
        d_eq2_arg2[8].set_color(AMBER)     # Memory age (t0 - tau)
        d_eq2_arg2[9].set_color(TEXT_WHITE)
        d_eq2_arg2[10].set_color(UT_BLUE)

        # Two clean 44pt aligned rows expanding sin(alpha + beta) & factoring time out
        d_eq2_row1 = MathTex(
            r"x_2(t)", r"=",
            r"\cos\omega_n(t - t_0)",
            r"\cdot",
            r"\left[\frac{1}{m\omega_n}\int_0^{t_0} F(\tau)\sin\omega_n(t_0 - \tau)\,d\tau\right]",
            font_size=42,
        ).move_to([0.0, 0.92, 0.0])
        d_eq2_row1[0].set_color(CYAN)
        d_eq2_row1[1].set_color(TEXT_WHITE)
        d_eq2_row1[2].set_color(CYAN)
        d_eq2_row1[3].set_color(SLATE)
        d_eq2_row1[4].set_color(UT_BLUE)

        d_eq2_row2 = MathTex(
            r"+",
            r"\sin\omega_n(t - t_0)",
            r"\cdot",
            r"\left[\frac{1}{m\omega_n}\int_0^{t_0} F(\tau)\cos\omega_n(t_0 - \tau)\,d\tau\right]",
            font_size=42,
        )
        # Align "+" vertically cleanly below "=" of Row 1
        d_eq2_row2.next_to(d_eq2_row1, DOWN, buff=1.18)
        d_eq2_row2.shift([(d_eq2_row1[2].get_left()[0] - d_eq2_row2[1].get_left()[0]), 0.0, 0.0])
        d_eq2_row2[0].set_color(TEXT_WHITE)
        d_eq2_row2[1].set_color(CYAN)
        d_eq2_row2[2].set_color(SLATE)
        d_eq2_row2[3].set_color(UT_BLUE)

        brace_x0 = Brace(d_eq2_row1[4], DOWN, buff=0.06, color=UT_BLUE)
        lbl_brace_x0 = MathTex(r"x(t_0)", font_size=36, color=UT_BLUE).next_to(
            brace_x0, DOWN, buff=0.06
        )
        brace_v0 = Brace(d_eq2_row2[3], DOWN, buff=0.06, color=UT_BLUE)
        lbl_brace_v0 = MathTex(
            r"\frac{\dot{x}(t_0)}{\omega_n}", font_size=36, color=UT_BLUE
        ).next_to(brace_v0, DOWN, buff=0.06)

        # Climax Equivalent Free Vibration Formula (50pt inside sleek frame, explicit z-order!)
        d_eq2_final = MathTex(
            r"x_2(t)", r"=", r"x(t_0)", r"\cos\omega_n(t - t_0)",
            r"+",
            r"\frac{\dot{x}(t_0)}{\omega_n}", r"\sin\omega_n(t - t_0)",
            font_size=50,
        ).move_to([0.0, -0.55, 0.0]).set_z_index(2)
        d_eq2_final[0].set_color(CYAN)
        d_eq2_final[1].set_color(TEXT_WHITE)
        d_eq2_final[2].set_color(UT_BLUE)
        d_eq2_final[3].set_color(CYAN)
        d_eq2_final[4].set_color(TEXT_WHITE)
        d_eq2_final[5].set_color(UT_BLUE)
        d_eq2_final[6].set_color(CYAN)

        box_final = RoundedRectangle(
            corner_radius=0.18,
            width=d_eq2_final.width + 0.85,
            height=d_eq2_final.height + 0.56,
            color=UT_BLUE,
            stroke_width=2.8,
            fill_color=BG_PANEL,
            fill_opacity=0.88,
        ).move_to(d_eq2_final).set_z_index(-1)

        eq_equiv_arrow = MathTex(r"\Updownarrow", font_size=48, color=UT_BLUE).move_to(
            [0.0, 1.05, 0.0]
        )

        # Compacted top equation for Step 3 above the plot
        d_eq3_top = MathTex(
            r"t > t_0", r"\implies", r"x_2(t)", r"=", r"x(t_0)", r"\cos\omega_n(t - t_0)",
            r"+", r"\frac{\dot{x}(t_0)}{\omega_n}", r"\sin\omega_n(t - t_0)",
            font_size=44,
        ).move_to([0.0, 2.34, 0.0])
        d_eq3_top[0].set_color(CYAN)
        d_eq3_top[1].set_color(SLATE)
        d_eq3_top[2].set_color(CYAN)
        d_eq3_top[3].set_color(TEXT_WHITE)
        d_eq3_top[4].set_color(UT_BLUE)
        d_eq3_top[5].set_color(CYAN)
        d_eq3_top[6].set_color(TEXT_WHITE)
        d_eq3_top[7].set_color(UT_BLUE)
        d_eq3_top[8].set_color(CYAN)

        # ==================================================================
        # TIMELINE CHOREOGRAPHY & EXACT CUEPOINTS (4.0, 7.8, 9.8, 12.2, 15.2, 17.5, 22.5)
        # ==================================================================

        # --- STEP 0 (0.0s -> 4.0s): Era 1 Forced Phase & Primary Peak ---
        self.play(FadeIn(title, shift=DOWN * 0.12), run_time=0.45)
        self.play(Write(d_eq0), run_time=0.95)
        self.play(
            Create(axes),
            FadeIn(lbl_y),
            FadeIn(lbl_t),
            run_time=0.55,
        )
        self.play(
            Create(f_curve),
            FadeIn(f_area),
            FadeIn(lbl_f),
            Create(x1_curve),
            run_time=1.05,
        )
        self.play(FadeIn(primary_group, shift=UP * 0.10), run_time=0.45)
        self.wait(0.55)  # Exact Cuepoint 0 = 4.00s

        # --- STEP 1 (4.0s -> 7.8s): Split Integral at t0 + Show F(tau)=0 Brace & Slash ---
        self.play(
            Create(boundary_line),
            FadeIn(lbl_t0),
            FadeIn(halo_boundary, scale=1.35),
            FadeIn(dot_boundary),
            run_time=0.70,
        )
        self.play(
            GrowArrow(arrow_v),
            FadeIn(lbl_boundary_state, shift=UR * 0.10),
            Create(f_zero_line),
            FadeIn(lbl_f_zero),
            run_time=0.75,
        )
        self.play(
            TransformMatchingTex(d_eq0, d_eq1_split),
            run_time=0.95,
        )
        self.play(
            FadeIn(brace_f0),
            FadeIn(lbl_brace_f0, shift=UP * 0.08),
            Create(slash_zero),
            run_time=0.85,
        )
        self.wait(0.55)  # Exact Cuepoint 1 = 7.80s (Stop on F(tau)=0 brace & full Coral slash)

        # --- STEP 2 (7.8s -> 9.8s): Collapse Vanished Integral -> Frozen Upper Limit t0 ---
        self.play(
            FadeOut(brace_f0),
            FadeOut(lbl_brace_f0),
            FadeOut(slash_zero),
            ReplacementTransform(d_eq1_split, d_eq1_frozen),
            run_time=0.95,
        )
        self.play(Indicate(d_eq1_frozen[5], color=UT_BLUE, scale_factor=1.18), run_time=0.55)
        self.wait(0.50)  # Exact Cuepoint 2 = 9.80s (Stop on frozen int_0^{t0})

        # --- STEP 3 (9.8s -> 12.2s): Clear Plot & Split Argument omega_n(t - tau) ---
        step1_plot_all = VGroup(plot_base_grp, boundary_group, f_zero_line, lbl_f_zero)
        self.play(
            FadeOut(step1_plot_all),
            ReplacementTransform(d_eq1_frozen, d_eq2_arg1),
            run_time=0.80,
        )
        self.play(
            TransformMatchingTex(d_eq2_arg1, d_eq2_arg2),
            run_time=1.00,
        )
        self.wait(0.60)  # Exact Cuepoint 3 = 12.20s (Stop on omega_n(t-t0) + omega_n(t0-tau))

        # --- STEP 4 (12.2s -> 15.2s): Expand sin(alpha + beta) & Brace x(t0), x'(t0)/w_n ---
        self.play(
            Write(d_eq2_row1),
            Write(d_eq2_row2),
            run_time=1.45,
        )
        self.play(
            FadeIn(brace_x0),
            FadeIn(lbl_brace_x0, shift=UP * 0.08),
            FadeIn(brace_v0),
            FadeIn(lbl_brace_v0, shift=UP * 0.08),
            run_time=0.90,
        )
        self.wait(0.65)  # Exact Cuepoint 4 = 15.20s (Stop on braced integral constants)

        # --- STEP 5 (15.2s -> 17.5s): Collapse Constants Into Framed Free-Vibration Theorem ---
        d_eq2_frozen_ref = MathTex(
            r"x_2(t)", r"=", r"\frac{1}{m\omega_n}", r"\int_0^{t_0}", r"F(\tau)",
            r"\sin\omega_n(t - \tau)", r"\,d\tau",
            font_size=44,
        ).move_to([0.0, 2.28, 0.0])
        d_eq2_frozen_ref[0].set_color(CYAN)
        d_eq2_frozen_ref[1].set_color(TEXT_WHITE)
        d_eq2_frozen_ref[2].set_color(TEXT_OFFWH)
        d_eq2_frozen_ref[3].set_color(UT_BLUE)
        d_eq2_frozen_ref[4].set_color(AMBER)
        d_eq2_frozen_ref[5].set_color(CYAN)
        d_eq2_frozen_ref[6].set_color(UT_BLUE)
        d_eq2_frozen_ref.set_opacity(0.68)

        # Ungroup rows into top-level tokens so each term glides cleanly into d_eq2_final
        r1_parts = [d_eq2_row1[i] for i in range(len(d_eq2_row1))]
        r2_parts = [d_eq2_row2[i] for i in range(len(d_eq2_row2))]
        self.remove(d_eq2_row1, d_eq2_row2)
        self.add(*r1_parts, *r2_parts)
        for p in (*r1_parts[:3], *r2_parts[:2], lbl_brace_x0, lbl_brace_v0):
            p.set_z_index(2)

        self.play(
            ReplacementTransform(d_eq2_arg2, d_eq2_frozen_ref),
            FadeIn(eq_equiv_arrow),
            FadeOut(brace_x0),
            FadeOut(brace_v0),
            FadeOut(VGroup(r1_parts[3], r1_parts[4], r2_parts[2], r2_parts[3])),
            FadeIn(box_final),
            ReplacementTransform(r1_parts[0], d_eq2_final[0]),
            ReplacementTransform(r1_parts[1], d_eq2_final[1]),
            ReplacementTransform(lbl_brace_x0, d_eq2_final[2]),
            ReplacementTransform(r1_parts[2], d_eq2_final[3]),
            ReplacementTransform(r2_parts[0], d_eq2_final[4]),
            ReplacementTransform(lbl_brace_v0, d_eq2_final[5]),
            ReplacementTransform(r2_parts[1], d_eq2_final[6]),
            run_time=1.45,
        )
        self.remove(*[d_eq2_final[k] for k in range(len(d_eq2_final))])
        self.add(d_eq2_final)
        self.wait(0.85)  # Exact Cuepoint 5 = 17.50s (Stop on equivalence theorem)

        # --- STEP 6 (17.5s -> 22.5s): Wave Launch Off True Tangent & Primary vs Residual Climax ---
        self.play(
            FadeOut(d_eq2_frozen_ref),
            FadeOut(eq_equiv_arrow),
            FadeOut(box_final),
            ReplacementTransform(d_eq2_final, d_eq3_top),
            FadeIn(step1_plot_all),
            run_time=1.05,
        )
        self.play(
            Create(x2_curve),
            run_time=1.65,
        )
        self.play(
            FadeIn(residual_group, shift=UP * 0.10),
            FadeIn(eq_srs, shift=LEFT * 0.12),
            run_time=0.80,
        )
        self.wait(1.50)  # Exact Cuepoint 6 = 22.50s
