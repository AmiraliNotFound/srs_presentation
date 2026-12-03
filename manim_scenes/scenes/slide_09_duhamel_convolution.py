"""
SLIDE-09: DuhamelConvolutionScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 2 (Mathematical Theory & Derivations)
Allocated Time: 17:00 – 19:30 (150 s)

Pedagogical Flow (S. S. Rao, Mechanical Vibrations, Ch. 4, Sec. 4.5):
  - Step 0 (0.0s -> 4.0s):  Unit impulse F = 1 -> x'(0+) = 1/m launches g(t) = (1/m*w_n) sin(w_n t); scaling x(t) = F * g(t)
  - Step 1 (4.0s -> 9.0s):  Aligned two-panel geometry: slice F(tau) into impulse dF_j = F(tau_j)*dtau -> causal shifted wavelet dx_j(t)
  - Step 2 (9.0s -> 15.0s): Superposition of shifted wavelets at time t -> Riemann sum -> general Duhamel convolution integral
  - Step 3 (15.0s -> 21.0s): Undamped kernel & F_eff(tau) = -m y''(tau) base-shock transformation -> z(t) SRS-ready kernel

Strict Guardrails Enforced:
  - Pure #000000 canvas, zero top header banners, minimal floating 2-word title
  - AGENTS.md palette (#0097F1, #58C4DD, #FF644E, #FFB703, #83C167, #FFFFFF, #B0B8C4)
  - Exact numerical quadrature convolution (no hardcoded damped/positive-only approximation)
  - 65" TV readability: main eqs >= 48pt, plot/curve labels >= 34pt, strokes >= 2.5
"""

from manim import *
import numpy as np


class DuhamelConvolutionScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        CORAL      = ManimColor("#FF644E")   # Impulse F, slice dF_j, ground accel y''(tau)
        CYAN       = ManimColor("#58C4DD")   # Impulse response g(t), wavelets dx_j(t), w_n
        AMBER      = ManimColor("#FFB703")   # Arbitrary force F(tau)
        UT_BLUE    = ManimColor("#0097F1")   # Total superposed response x(t) & z(t)
        GREEN      = ManimColor("#83C167")   # Elapsed delay interval (t - tau_j)
        TEXT_WHITE = ManimColor("#FFFFFF")
        TEXT_OFFWH = ManimColor("#ECEFF4")
        SLATE      = ManimColor("#B0B8C4")
        DIM        = ManimColor("#475569")
        BG_PANEL   = ManimColor("#061220")

        # ------------------------------------------------------------------
        # 2. Floating 2-Word Title (Rule 1: zero banners/dividers)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Duhamel's Integral}",
            font_size=42,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.48, 0.0])

        # ------------------------------------------------------------------
        # 3. Exact Physics Engine for Arbitrary Shock Pulse F(tau)
        # ------------------------------------------------------------------
        t0 = 1.80
        omega_n = 2.0 * np.pi / 1.50   # natural period tau_n = 1.50 s
        n_bars = 6
        dtau = t0 / n_bars             # 0.30 s per slice
        tau_bars = np.array([(j + 0.5) * dtau for j in range(n_bars)])

        def pulse_force(tau):
            u = tau / t0
            return np.where(
                (u >= 0.0) & (u <= 1.0),
                0.90 * np.sin(np.pi * u) + 0.25 * np.sin(2.0 * np.pi * u),
                0.0,
            )

        # Calibrate plot gain 1/(m*omega_n) so exact convolution peaks cleanly at ~0.85
        t_grid = np.linspace(0.0, 4.95, 650)
        tau_fine = np.linspace(0.0, t0, 900)
        f_fine = pulse_force(tau_fine)
        x_raw = np.array([
            np.trapezoid(
                f_fine * np.where(tau_fine <= tv, np.sin(omega_n * (tv - tau_fine)), 0.0),
                tau_fine,
            )
            for tv in t_grid
        ])
        gain_inv_mw = 0.85 / np.max(np.abs(x_raw))
        x_exact = gain_inv_mw * x_raw

        f_bars = pulse_force(tau_bars)
        x_bars_sum = np.sum(
            [
                gain_inv_mw * fb * dtau * np.where(t_grid >= tj, np.sin(omega_n * (t_grid - tj)), 0.0)
                for tj, fb in zip(tau_bars, f_bars)
            ],
            axis=0,
        )

        # Highlight strip index j = 2 (tau_j = 0.75 s) & observation time t_obs = 4.05 s
        j_focus = 2
        tau_focus = tau_bars[j_focus]   # 0.75 s
        f_focus = f_bars[j_focus]       # ~0.990
        t_obs = 4.05                    # Era 2 crest (+0.51) with t_obs - tau_focus = 3.30 s

        # ------------------------------------------------------------------
        # 4. Vertically Aligned Stacked Axes (Top: Input F(tau), Bottom: Response x(t))
        # ------------------------------------------------------------------
        ax_f = Axes(
            x_range=[0.0, 5.15, 1.0],
            y_range=[0.0, 1.32, 0.5],
            x_length=9.35,
            y_length=1.42,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.6,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.14,
                "tip_height": 0.14,
            },
        )
        ax_x = Axes(
            x_range=[0.0, 5.15, 1.0],
            y_range=[-1.05, 1.05, 0.5],
            x_length=9.35,
            y_length=2.08,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.6,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.14,
                "tip_height": 0.14,
            },
        )
        # Position origins identically at x = -4.25 so tau_j aligns strictly vertically with t = tau_j
        target_x0 = -4.25
        ax_f.shift([target_x0 - ax_f.c2p(0, 0)[0], 0.28 - ax_f.c2p(0, 0)[1], 0.0])
        ax_x.shift([target_x0 - ax_x.c2p(0, 0)[0], -1.72 - ax_x.c2p(0, 0)[1], 0.0])

        lbl_ax_f_y = MathTex(r"\mathcal{F}", font_size=38, color=CORAL).next_to(
            ax_f.c2p(0.0, 1.24), LEFT, buff=0.24
        )
        lbl_ax_f_t = MathTex(r"\tau", font_size=36, color=SLATE).next_to(
            ax_f.c2p(5.15, 0.0), RIGHT, buff=0.14
        )

        lbl_ax_x_y = MathTex(r"g(t)", font_size=38, color=CYAN).next_to(
            ax_x.c2p(0.0, 0.92), LEFT, buff=0.22
        )
        lbl_ax_x_t = MathTex(r"t", font_size=36, color=SLATE).next_to(
            ax_x.c2p(5.15, 0.0), RIGHT, buff=0.14
        )

        # ------------------------------------------------------------------
        # 5. Step 0 Elements: Unit Impulse F = 1 -> g(t) & Scaling F * g(t)
        # ------------------------------------------------------------------
        eq0_unit = MathTex(
            r"g(t)", r"=", r"\frac{1}{m\omega_n}", r"\sin(\omega_n t)",
            font_size=48,
        ).move_to([0.0, 2.52, 0.0])
        eq0_unit[0].set_color(CYAN)
        eq0_unit[1].set_color(TEXT_WHITE)
        eq0_unit[2].set_color(TEXT_OFFWH)
        eq0_unit[3].set_color(CYAN)

        eq0_scaled = MathTex(
            r"x(t)", r"=", r"\mathcal{F}", r"\,g(t)",
            r",\qquad",
            r"g(t)", r"=", r"\frac{1}{m\omega_n}", r"\sin(\omega_n t)",
            font_size=46,
        ).move_to([0.0, 2.52, 0.0])
        eq0_scaled[0].set_color(UT_BLUE)
        eq0_scaled[1].set_color(TEXT_WHITE)
        eq0_scaled[2].set_color(CORAL)
        eq0_scaled[3].set_color(CYAN)
        eq0_scaled[4].set_color(SLATE)
        eq0_scaled[5].set_color(CYAN)
        eq0_scaled[6].set_color(TEXT_WHITE)
        eq0_scaled[7].set_color(TEXT_OFFWH)
        eq0_scaled[8].set_color(CYAN)

        # Bold Dirac impulse spike bar + vector at tau = 0
        impulse_bar = Rectangle(
            width=0.08,
            height=ax_f.c2p(0.0, 1.12)[1] - ax_f.c2p(0.0, 0.0)[1],
            color=CORAL,
            stroke_width=2.2,
            fill_color=CORAL,
            fill_opacity=0.82,
        ).move_to([ax_f.c2p(0.03, 0.56)[0], (ax_f.c2p(0, 0)[1] + ax_f.c2p(0, 1.12)[1]) / 2.0, 0.0])

        impulse_arrow = Arrow(
            start=ax_f.c2p(0.03, 0.0),
            end=ax_f.c2p(0.03, 1.28),
            buff=0.0,
            color=CORAL,
            stroke_width=5.2,
            tip_length=0.22,
        )
        callout_unit = MathTex(
            r"\mathcal{F} = 1", r"\;\Longrightarrow\;", r"\dot{x}(0^+) = \frac{1}{m},\;\; x(0) = 0",
            font_size=36,
        ).move_to([ax_f.c2p(2.38, 0.72)[0], ax_f.c2p(0.0, 0.82)[1], 0.0])
        callout_unit[0].set_color(CORAL)
        callout_unit[1].set_color(SLATE)
        callout_unit[2].set_color(TEXT_OFFWH)

        # Unit impulse response wave g(t) on bottom axes ax_x
        t_step0 = np.linspace(0.0, 4.95, 220)
        pts_g0 = [ax_x.c2p(tv, 0.72 * np.sin(omega_n * tv)) for tv in t_step0]
        wave_g0 = VMobject().set_points_smoothly(pts_g0).set_color(CYAN).set_stroke(width=3.8)
        lbl_wave_g0 = MathTex(r"g(t)", font_size=36, color=CYAN).move_to(
            ax_x.c2p(4.42, 0.76)
        )

        # ------------------------------------------------------------------
        # 6. Step 1 Elements: Pulse F(tau), Single Strip dF_j, Delayed Wavelet dx_j(t)
        # ------------------------------------------------------------------
        eq1 = MathTex(
            r"\Delta x_j(t)", r"=", r"F(\tau_j)", r"\,g(t - \tau_j)", r"\,\Delta\tau",
            font_size=48,
        ).move_to([0.0, 2.52, 0.0])
        eq1[0].set_color(CYAN)
        eq1[1].set_color(TEXT_WHITE)
        eq1[2].set_color(AMBER)
        eq1[3].set_color(CYAN)
        eq1[4].set_color(CORAL)

        # Smooth pulse F(tau) on [0, t0] + zero baseline continuation
        tau_p = np.linspace(0.0, t0, 140)
        pts_pulse = [ax_f.c2p(tv, pulse_force(tv)) for tv in tau_p]
        pulse_curve = VMobject().set_points_smoothly(pts_pulse).set_color(AMBER).set_stroke(width=4.0)
        pulse_zero_tail = Line(
            ax_f.c2p(t0, 0.0), ax_f.c2p(4.95, 0.0), color=AMBER, stroke_width=2.6, stroke_opacity=0.65
        )
        pulse_area = Polygon(
            ax_f.c2p(0.0, 0.0),
            *pts_pulse,
            ax_f.c2p(t0, 0.0),
            stroke_width=0.0,
            fill_color=AMBER,
            fill_opacity=0.22,
        )
        lbl_pulse = MathTex(r"F(\tau)", font_size=38, color=AMBER).move_to(
            ax_f.c2p(1.92, 0.56)
        )

        # Highlighted slice j = 2 at tau_focus = 0.75
        strip_w = ax_f.c2p(dtau, 0.0)[0] - ax_f.c2p(0.0, 0.0)[0]
        strip_h = ax_f.c2p(0.0, f_focus)[1] - ax_f.c2p(0.0, 0.0)[1]
        focus_strip = Rectangle(
            width=strip_w,
            height=strip_h,
            color=CORAL,
            stroke_width=2.5,
            fill_color=CORAL,
            fill_opacity=0.68,
        ).move_to([ax_f.c2p(tau_focus, 0.0)[0], ax_f.c2p(0.0, f_focus * 0.5)[1], 0.0])

        # Clean open-space callout in right side of ax_f (tau > 2.4 has zero pulse!)
        callout_strip = MathTex(
            r"\Delta\mathcal{F}_j", r"=", r"F(\tau_j)", r"\,\Delta\tau",
            font_size=36,
        ).move_to([ax_f.c2p(3.55, 0.0)[0], ax_f.c2p(0.0, 1.12)[1], 0.0])
        callout_strip[0].set_color(CORAL)
        callout_strip[1].set_color(TEXT_WHITE)
        callout_strip[2].set_color(AMBER)
        callout_strip[3].set_color(CORAL)

        # Pointer rises cleanly above F(tau) and well above lbl_pulse
        strip_leader = VMobject().set_points_as_corners([
            ax_f.c2p(tau_focus + dtau * 0.5, f_focus),
            ax_f.c2p(1.42, 1.12),
            [callout_strip.get_left()[0] - 0.14, ax_f.c2p(0.0, 1.12)[1], 0.0],
        ]).set_color(CORAL).set_stroke(width=2.6)

        # Shared vertical guide lines down to bottom corridor y = -2.86
        y_corridor_tip = -2.86
        line_tau_focus = DashedLine(
            start=ax_f.c2p(tau_focus, 0.0),
            end=[ax_x.c2p(tau_focus, 0.0)[0], y_corridor_tip, 0.0],
            color=CORAL,
            stroke_width=2.4,
            dash_length=0.10,
            dashed_ratio=0.55,
        )
        lbl_tau_tick = MathTex(r"\tau_j", font_size=36, color=CORAL).move_to(
            [ax_x.c2p(tau_focus, 0.0)[0], -3.10, 0.0]
        )

        line_t_obs = DashedLine(
            start=[ax_x.c2p(t_obs, 0.0)[0], -0.68, 0.0],
            end=[ax_x.c2p(t_obs, 0.0)[0], y_corridor_tip, 0.0],
            color=TEXT_WHITE,
            stroke_width=2.4,
            dash_length=0.10,
            dashed_ratio=0.55,
        )
        lbl_t_tick = MathTex(r"t", font_size=36, color=TEXT_WHITE).move_to(
            [ax_x.c2p(t_obs, 0.0)[0], -3.10, 0.0]
        )

        # Green (t - tau_j) outward arrow indicator strictly below bottom waveform
        y_lag_bar = -3.52
        lbl_dt_lag = MathTex(r"t - \tau_j", font_size=36, color=GREEN).move_to(
            [(ax_x.c2p(tau_focus, 0.0)[0] + ax_x.c2p(t_obs, 0.0)[0]) / 2.0, y_lag_bar, 0.0]
        )
        arrow_lag_left = Arrow(
            start=[lbl_dt_lag.get_left()[0] - 0.14, y_lag_bar, 0.0],
            end=[ax_x.c2p(tau_focus, 0.0)[0], y_lag_bar, 0.0],
            buff=0.0,
            color=GREEN,
            stroke_width=3.2,
            tip_length=0.18,
        )
        arrow_lag_right = Arrow(
            start=[lbl_dt_lag.get_right()[0] + 0.14, y_lag_bar, 0.0],
            end=[ax_x.c2p(t_obs, 0.0)[0], y_lag_bar, 0.0],
            buff=0.0,
            color=GREEN,
            stroke_width=3.2,
            tip_length=0.18,
        )
        lag_group = VGroup(lbl_dt_lag, arrow_lag_left, arrow_lag_right)

        # Single delayed causal wavelet dx_j(t) for t >= tau_focus (exaggerated visibility on ax_x)
        amp_single = gain_inv_mw * f_focus * dtau
        t_dx_pre = np.linspace(tau_focus, t_obs, 160)
        pts_dx_pre = [ax_x.c2p(tv, amp_single * np.sin(omega_n * (tv - tau_focus))) for tv in t_dx_pre]
        wave_dx_main = VMobject().set_points_smoothly(pts_dx_pre).set_color(CYAN).set_stroke(width=4.0)

        t_dx_post = np.linspace(t_obs, 4.95, 50)
        pts_dx_post = [ax_x.c2p(tv, amp_single * np.sin(omega_n * (tv - tau_focus))) for tv in t_dx_post]
        wave_dx_tail = VMobject().set_points_smoothly(pts_dx_post).set_color(CYAN).set_stroke(width=2.4, opacity=0.45)

        dx_obs_val = amp_single * np.sin(omega_n * (t_obs - tau_focus))
        dot_dx_obs = Dot(ax_x.c2p(t_obs, dx_obs_val), radius=0.085, color=CYAN)
        lbl_dx_wave = MathTex(r"\Delta x_j(t)", font_size=36, color=CYAN).move_to(
            ax_x.c2p(4.42, 0.80)
        )

        # ------------------------------------------------------------------
        # 7. Step 2 Elements: Multiple Shifted Wavelets + Exact Convolution Sum -> Integral
        # ------------------------------------------------------------------
        eq2_sum = MathTex(
            r"x(t)", r"\approx", r"\sum_{j}", r"F(\tau_j)", r"\,g(t - \tau_j)", r"\,\Delta\tau",
            font_size=46,
        ).move_to([0.0, 2.52, 0.0])
        eq2_sum[0].set_color(UT_BLUE)
        eq2_sum[1].set_color(TEXT_WHITE)
        eq2_sum[2].set_color(CORAL)
        eq2_sum[3].set_color(AMBER)
        eq2_sum[4].set_color(CYAN)
        eq2_sum[5].set_color(CORAL)

        eq2_int = MathTex(
            r"x(t)", r"=", r"\int_0^t", r"F(\tau)", r"\,g(t - \tau)", r"\,d\tau",
            font_size=50,
        ).move_to([0.0, 2.52, 0.0])
        eq2_int[0].set_color(UT_BLUE)
        eq2_int[1].set_color(TEXT_WHITE)
        eq2_int[2].set_color(UT_BLUE)
        eq2_int[3].set_color(AMBER)
        eq2_int[4].set_color(CYAN)
        eq2_int[5].set_color(CORAL)

        riemann_bars = VGroup()
        wavelets_group = VGroup()
        obs_dots_group = VGroup()

        for j in range(n_bars):
            tj = tau_bars[j]
            fb = f_bars[j]
            bar_h = ax_f.c2p(0.0, fb)[1] - ax_f.c2p(0.0, 0.0)[1]
            bar_col = CORAL if (j % 2 == 0) else AMBER
            rect = Rectangle(
                width=strip_w,
                height=bar_h,
                color=bar_col,
                stroke_width=2.0,
                fill_color=bar_col,
                fill_opacity=0.48,
            ).move_to([ax_f.c2p(tj, 0.0)[0], ax_f.c2p(0.0, fb * 0.5)[1], 0.0])
            riemann_bars.add(rect)

            amp_j = gain_inv_mw * fb * dtau
            t_wj = np.linspace(tj, 4.95, 160)
            pts_wj = [ax_x.c2p(tv, amp_j * np.sin(omega_n * (tv - tj))) for tv in t_wj]
            wj_curve = VMobject().set_points_smoothly(pts_wj).set_color(CYAN).set_stroke(width=2.6, opacity=0.72)
            wavelets_group.add(wj_curve)

            val_obs_j = amp_j * np.sin(omega_n * (t_obs - tj))
            obs_dots_group.add(Dot(ax_x.c2p(t_obs, val_obs_j), radius=0.065, color=CYAN))

        # Discrete sum curve & continuous exact convolution integral curve (exact physics!)
        pts_sum = [ax_x.c2p(tv, xv) for tv, xv in zip(t_grid[::2], x_bars_sum[::2])]
        conv_sum_curve = VMobject().set_points_smoothly(pts_sum).set_color(UT_BLUE).set_stroke(width=4.4)

        pts_exact = [ax_x.c2p(tv, xv) for tv, xv in zip(t_grid[::2], x_exact[::2])]
        conv_exact_curve = VMobject().set_points_smoothly(pts_exact).set_color(UT_BLUE).set_stroke(width=4.6)

        idx_obs = int(np.argmin(np.abs(t_grid - t_obs)))
        dot_sum_obs = Dot(ax_x.c2p(t_obs, x_bars_sum[idx_obs]), radius=0.095, color=UT_BLUE)
        dot_exact_obs = Dot(ax_x.c2p(t_obs, x_exact[idx_obs]), radius=0.095, color=UT_BLUE)
        lbl_conv_x = MathTex(r"x(t)", font_size=38, color=UT_BLUE).move_to(
            ax_x.c2p(4.42, 0.78)
        )
        lbl_lim_dtau = MathTex(r"\Delta\tau \to 0", font_size=36, color=AMBER).move_to(
            ax_f.c2p(3.15, 0.92)
        )

        # ------------------------------------------------------------------
        # 8. Step 3 Elements: Undamped Kernel & Base-Shock Climax (Rule 4 Clean Stage)
        # ------------------------------------------------------------------
        eq3_gen = MathTex(
            r"x(t)", r"=", r"\int_0^t", r"F(\tau)", r"\,g(t - \tau)", r"\,d\tau",
            font_size=46,
        ).move_to([0.0, 2.26, 0.0])
        eq3_gen[0].set_color(UT_BLUE)
        eq3_gen[1].set_color(TEXT_WHITE)
        eq3_gen[2].set_color(UT_BLUE)
        eq3_gen[3].set_color(AMBER)
        eq3_gen[4].set_color(CYAN)
        eq3_gen[5].set_color(CORAL)

        eq3_undamped = MathTex(
            r"x(t)", r"=", r"\frac{1}{m\omega_n}", r"\int_0^t", r"F(\tau)", r"\sin\omega_n(t - \tau)", r"\,d\tau",
            font_size=50,
        ).move_to([0.0, 0.94, 0.0])
        eq3_undamped[0].set_color(UT_BLUE)
        eq3_undamped[1].set_color(TEXT_WHITE)
        eq3_undamped[2].set_color(TEXT_OFFWH)
        eq3_undamped[3].set_color(UT_BLUE)
        eq3_undamped[4].set_color(AMBER)
        eq3_undamped[5].set_color(CYAN)
        eq3_undamped[6].set_color(CORAL)

        bridge_arrow = Arrow(
            start=[0.0, 0.25, 0.0],
            end=[0.0, -0.82, 0.0],
            buff=0.0,
            color=UT_BLUE,
            stroke_width=3.8,
            tip_length=0.22,
        )
        bridge_sub = MathTex(
            r"F_{\text{eff}}(\tau)", r"=", r"-m\,\ddot{y}(\tau)",
            font_size=38,
        ).next_to(bridge_arrow, RIGHT, buff=0.32)
        bridge_sub[0].set_color(AMBER)
        bridge_sub[1].set_color(TEXT_WHITE)
        bridge_sub[2].set_color(CORAL)

        eq3_base = MathTex(
            r"z(t)", r"=", r"-\frac{1}{\omega_n}", r"\int_0^t", r"\ddot{y}(\tau)", r"\sin\omega_n(t - \tau)", r"\,d\tau",
            font_size=52,
        ).move_to([0.0, -1.92, 0.0])
        eq3_base[0].set_color(AMBER)
        eq3_base[1].set_color(TEXT_WHITE)
        eq3_base[2].set_color(TEXT_OFFWH)
        eq3_base[3].set_color(UT_BLUE)
        eq3_base[4].set_color(CORAL)
        eq3_base[5].set_color(CYAN)
        eq3_base[6].set_color(CORAL)

        box_base = RoundedRectangle(
            corner_radius=0.18,
            width=eq3_base.width + 0.85,
            height=eq3_base.height + 0.56,
            color=UT_BLUE,
            stroke_width=2.8,
            fill_color=BG_PANEL,
            fill_opacity=0.88,
        ).move_to(eq3_base)

        # ==================================================================
        # TIMELINE CHOREOGRAPHY & EXACT CUEPOINTS (4.0, 9.0, 15.0, 21.0)
        # ==================================================================

        # --- STEP 0 (0.0s -> 4.0s): Unit Impulse F=1 -> g(t) & Scaling F*g(t) ---
        self.play(
            FadeIn(title, shift=DOWN * 0.12),
            Create(ax_f),
            Create(ax_x),
            FadeIn(lbl_ax_f_y),
            FadeIn(lbl_ax_f_t),
            FadeIn(lbl_ax_x_y),
            FadeIn(lbl_ax_x_t),
            run_time=0.85,
        )
        self.play(
            Write(eq0_unit),
            FadeIn(impulse_bar, shift=UP * 0.15),
            GrowArrow(impulse_arrow),
            FadeIn(callout_unit, shift=LEFT * 0.12),
            run_time=0.95,
        )
        self.play(
            Create(wave_g0),
            FadeIn(lbl_wave_g0),
            run_time=1.00,
        )
        self.play(
            TransformMatchingTex(eq0_unit, eq0_scaled),
            run_time=0.70,
        )
        self.wait(0.50)  # Exact Cuepoint 0 = 4.00s

        # --- STEP 1 (4.0s -> 9.0s): Slice Arbitrary F(tau) & Time-Shifted Response dx_j(t) ---
        lbl_ax_f_y_step1 = MathTex(r"F(\tau)", font_size=38, color=AMBER).next_to(
            ax_f.c2p(0.0, 1.24), LEFT, buff=0.22
        )
        lbl_ax_x_y_step1 = MathTex(r"x(t)", font_size=38, color=UT_BLUE).next_to(
            ax_x.c2p(0.0, 0.92), LEFT, buff=0.22
        )

        self.play(
            FadeOut(impulse_bar),
            FadeOut(impulse_arrow),
            FadeOut(callout_unit),
            FadeOut(wave_g0),
            FadeOut(lbl_wave_g0),
            ReplacementTransform(lbl_ax_f_y, lbl_ax_f_y_step1),
            ReplacementTransform(lbl_ax_x_y, lbl_ax_x_y_step1),
            run_time=0.65,
        )

        self.play(
            Create(pulse_curve),
            FadeIn(pulse_zero_tail),
            FadeIn(pulse_area),
            FadeIn(lbl_pulse),
            run_time=0.90,
        )
        self.play(
            FadeIn(focus_strip, shift=DOWN * 0.08),
            Create(strip_leader),
            FadeIn(callout_strip, shift=LEFT * 0.10),
            Create(line_tau_focus),
            FadeIn(lbl_tau_tick),
            run_time=0.95,
        )
        self.play(
            Create(line_t_obs),
            FadeIn(lbl_t_tick),
            FadeIn(lag_group),
            Create(wave_dx_main),
            FadeIn(wave_dx_tail),
            FadeIn(dot_dx_obs),
            FadeIn(lbl_dx_wave),
            ReplacementTransform(eq0_scaled, eq1),
            run_time=1.35,
        )
        self.wait(1.15)  # Exact Cuepoint 1 = 9.00s

        # --- STEP 2 (9.0s -> 15.0s): Multiple Shifted Wavelets Superpose -> Integral ---
        self.play(
            FadeOut(strip_leader),
            FadeOut(callout_strip),
            FadeOut(line_tau_focus),
            FadeOut(lbl_tau_tick),
            FadeOut(lag_group),
            FadeOut(wave_dx_main),
            FadeOut(wave_dx_tail),
            FadeOut(dot_dx_obs),
            FadeOut(lbl_dx_wave),
            FadeOut(focus_strip),
            FadeOut(pulse_area),
            run_time=0.65,
        )
        self.play(
            LaggedStart(*[FadeIn(b, shift=UP * 0.05) for b in riemann_bars], lag_ratio=0.14),
            LaggedStart(*[Create(w) for w in wavelets_group], lag_ratio=0.14),
            LaggedStart(*[FadeIn(d, scale=0.6) for d in obs_dots_group], lag_ratio=0.14),
            ReplacementTransform(eq1, eq2_sum),
            run_time=1.95,
        )
        self.play(
            Create(conv_sum_curve),
            FadeIn(dot_sum_obs, scale=0.7),
            FadeIn(lbl_conv_x),
            wavelets_group.animate.set_stroke(opacity=0.26, width=1.8),
            obs_dots_group.animate.set_opacity(0.45),
            run_time=1.30,
        )
        self.play(
            FadeOut(riemann_bars),
            FadeIn(pulse_area),
            FadeIn(lbl_lim_dtau),
            ReplacementTransform(conv_sum_curve, conv_exact_curve),
            ReplacementTransform(dot_sum_obs, dot_exact_obs),
            ReplacementTransform(eq2_sum, eq2_int),
            run_time=1.20,
        )
        self.wait(0.90)  # Exact Cuepoint 2 = 15.00s

        # --- STEP 3 (15.0s -> 21.0s): Undamped Kernel & Base-Shock Climax ---
        plot_cleanup = VGroup(
            ax_f, ax_x, lbl_ax_f_y_step1, lbl_ax_f_t, lbl_ax_x_y_step1, lbl_ax_x_t,
            pulse_curve, pulse_zero_tail, pulse_area, lbl_pulse, lbl_lim_dtau,
            line_t_obs, lbl_t_tick, wavelets_group, obs_dots_group,
            conv_exact_curve, dot_exact_obs, lbl_conv_x,
        )
        self.play(
            FadeOut(plot_cleanup),
            ReplacementTransform(eq2_int, eq3_gen),
            run_time=0.95,
        )
        self.play(
            eq3_gen.animate.set_opacity(0.75),
            Write(eq3_undamped),
            run_time=1.35,
        )
        self.play(
            GrowArrow(bridge_arrow),
            FadeIn(bridge_sub, shift=LEFT * 0.14),
            run_time=1.00,
        )
        self.play(
            FadeIn(box_base),
            Write(eq3_base),
            run_time=1.40,
        )
        self.wait(1.30)  # Exact Cuepoint 3 = 21.00s
