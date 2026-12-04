"""
SLIDE-16 (19 / 26): StressVerificationScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 3 (Design Resolution & Applications)
Allocated Time: 150 s

3 Presenter-Paced Stops (3Blue1Brown Borderless Comparison):
  - Stop 0 (0.0s -> 4.2s):  Benchmark sigma_allow = 26 ksi + Trial 1 (d = 0.40'' -> 41.3 ksi FAIL)
  - Stop 1 (4.2s -> 9.0s):  Trial 2 (d = 0.50'' -> 34.3 ksi FAIL)
  - Stop 2 (9.0s -> 14.8s): Trial 3 (d = 0.60'' -> 25.7 ksi PASS, certified)

Strict Guardrails Enforced:
  - Pure #000000 canvas, zero top header banners, zero #0B0F19 nested cards/gauge tracks
  - <= 6 English words simultaneously on screen ("Evaluating Bracket Thickness", "FAIL", "PASS")
  - Strict AGENTS.md palette (#FFB703, #58C4DD, #FF644E, #0097F1, #83C167, #FFFFFF, #B0B8C4)
  - 65" TV readability: headers 44pt, parameters >= 34pt, stress readouts 40pt
"""

from manim import *
from manim.utils.rate_functions import ease_out_cubic
import numpy as np


class StressVerificationScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        AMBER      = ManimColor("#FFB703")   # Candidate thickness d & allowable line (26 ksi)
        CYAN       = ManimColor("#58C4DD")   # Stiffness k
        RED_SHOCK  = ManimColor("#FF644E")   # Stress exceedance (> 26 ksi) & FAIL
        GREEN_PASS = ManimColor("#83C167")   # Permissible stress (<= 26 ksi) & PASS
        UT_BLUE    = ManimColor("#0097F1")   # Dynamic inertia load F_dyn
        TEXT_WHITE = ManimColor("#FFFFFF")
        SLATE      = ManimColor("#B0B8C4")
        DIM        = ManimColor("#475569")

        # ------------------------------------------------------------------
        # 2. Floating Title & Allowable Benchmark (Zero Header Banners)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Evaluating Bracket Thickness}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.48, 0.0])

        allow_sub = MathTex(
            r"\sigma_{\text{allow}} = 26\text{ ksi}",
            font_size=34,
            color=AMBER,
        ).move_to([0.0, 2.92, 0.0])

        # ------------------------------------------------------------------
        # 3. Shared Stress Axis Geometry & Subtle Column Dividers
        # ------------------------------------------------------------------
        x_cols = [-3.75, 0.45, 4.65]
        x_line_l = -5.35
        x_line_r = 6.35
        y_base = -2.35
        y_allow = -1.15
        scale_ksi = (y_allow - y_base) / 26.0   # 1.20 / 26.0 units per ksi

        div_1 = DashedLine(
            [-1.65, 2.25, 0.0], [-1.65, -3.35, 0.0],
            color=DIM, stroke_width=1.4, stroke_opacity=0.38, dash_length=0.09,
        )
        div_2 = DashedLine(
            [2.55, 2.25, 0.0], [2.55, -3.35, 0.0],
            color=DIM, stroke_width=1.4, stroke_opacity=0.38, dash_length=0.09,
        )

        zero_line = Line(
            [x_line_l, y_base, 0.0], [x_line_r, y_base, 0.0],
            color=SLATE, stroke_width=2.4,
        ).set_z_index(3)
        tick_0 = MathTex(r"0", font_size=34, color=SLATE).next_to(
            [x_line_l, y_base, 0.0], LEFT, buff=0.18
        )

        # Uninterrupted 26 ksi allowable line drawn cleanly over the bars (z_index=4)
        allow_line = DashedLine(
            [x_line_l, y_allow, 0.0], [x_line_r, y_allow, 0.0],
            color=AMBER, stroke_width=2.8, dash_length=0.12,
        ).set_z_index(4)
        tick_26 = MathTex(r"26", font_size=34, color=AMBER).next_to(
            [x_line_l, y_allow, 0.0], LEFT, buff=0.18
        )

        # ------------------------------------------------------------------
        # 4. Helper to Build One Clean Unboxed Trial Column (>= 34pt)
        # ------------------------------------------------------------------
        def build_trial(x_c, d_tex, k_tex, tau_tex, dlf_tex, fdyn_tex, target_ksi, is_pass):
            hdr = MathTex(d_tex, font_size=44, color=AMBER).move_to([x_c, 2.15, 0.0])
            r1 = MathTex(k_tex, font_size=34, color=CYAN).move_to([x_c, 1.50, 0.0])
            r2 = MathTex(tau_tex, font_size=34, color=SLATE).move_to([x_c, 1.00, 0.0])
            r3 = MathTex(
                dlf_tex,
                font_size=34,
                color=GREEN_PASS if is_pass else RED_SHOCK,
            ).move_to([x_c, 0.50, 0.0])
            r4 = MathTex(fdyn_tex, font_size=34, color=UT_BLUE).move_to([x_c, 0.00, 0.0])
            params = VGroup(r1, r2, r3, r4)

            tracker = ValueTracker(0.0)

            def make_bar():
                val = tracker.get_value()
                h = max(0.008, val * scale_ksi)
                if is_pass:
                    col = GREEN_PASS if val >= 25.0 else AMBER
                else:
                    col = RED_SHOCK if val > 26.0 else AMBER
                return Rectangle(
                    width=1.10,
                    height=h,
                    stroke_width=0.0,
                    fill_color=col,
                    fill_opacity=0.92,
                ).move_to([x_c, y_base + h / 2.0, 0.0]).set_z_index(2)

            bar = always_redraw(make_bar)

            # Live centered stress readout cleanly below baseline (zero threshold collision)
            num_mob = DecimalNumber(0.0, num_decimal_places=1, font_size=40, color=AMBER)
            unit_mob = MathTex(r"\text{ksi}", font_size=36, color=AMBER)
            readout = VGroup(num_mob, unit_mob).arrange(RIGHT, buff=0.12)
            readout.move_to([x_c, -2.76, 0.0])
            base_y = num_mob.get_center()[1]

            def update_readout(mob):
                val = tracker.get_value()
                if is_pass:
                    col = GREEN_PASS if val >= 25.0 else AMBER
                else:
                    col = RED_SHOCK if val > 26.0 else AMBER
                num_mob.set_value(val)
                num_mob.set_color(col)
                num_mob.set_y(base_y)
                unit_mob.set_color(col)
                unit_mob.next_to(num_mob, RIGHT, buff=0.12)
                unit_mob.set_y(base_y)
                readout.shift([x_c - readout.get_center()[0], 0.0, 0.0])

            verdict_tex = r"\textbf{PASS}" if is_pass else r"\textbf{FAIL}"
            verdict_col = GREEN_PASS if is_pass else RED_SHOCK
            verdict = Tex(verdict_tex, font_size=38, color=verdict_col).move_to([x_c, -3.34, 0.0])

            return {
                "hdr": hdr,
                "params": params,
                "tracker": tracker,
                "bar": bar,
                "readout": readout,
                "update_readout": update_readout,
                "verdict": verdict,
                "target": target_ksi,
            }

        t1 = build_trial(
            x_cols[0],
            r"d = 0.40''",
            r"k = 160\text{ lb/in}",
            r"\tau_n = 0.0177\text{ s}",
            r"\mathbf{DLF} = 1.12",
            r"F_{\text{dyn}} = 55.1\text{ lb}",
            41.328,
            is_pass=False,
        )
        t2 = build_trial(
            x_cols[1],
            r"d = 0.50''",
            r"k = 312.5\text{ lb/in}",
            r"\tau_n = 0.0130\text{ s}",
            r"\mathbf{DLF} = 1.11",
            r"F_{\text{dyn}} = 57.2\text{ lb}",
            34.315,
            is_pass=False,
        )
        t3 = build_trial(
            x_cols[2],
            r"d = 0.60''",
            r"k = 540\text{ lb/in}",
            r"\tau_n = 0.0101\text{ s}",
            r"\mathbf{DLF} = 1.07",
            r"F_{\text{dyn}} = 57.6\text{ lb}",
            25.664,
            is_pass=True,
        )

        pass_frame = SurroundingRectangle(
            t3["hdr"], color=GREEN_PASS, buff=0.18, corner_radius=0.14, stroke_width=3.0
        )

        # ==================================================================
        # 5. CHOREOGRAPHY (Exact Cuepoints: 4.2, 9.0, 14.8)
        # ==================================================================

        # --- STOP 0: Allowable Benchmark & Trial 1 (0.0s -> 4.2s) ---
        self.play(
            FadeIn(title, shift=DOWN * 0.12),
            FadeIn(allow_sub, shift=DOWN * 0.08),
            Create(zero_line),
            Create(allow_line),
            FadeIn(tick_0, tick_26, div_1, div_2),
            run_time=0.8,
        )
        self.play(
            FadeIn(t1["hdr"], shift=DOWN * 0.08),
            FadeIn(t1["params"], shift=DOWN * 0.08),
            FadeIn(t1["readout"]),
            run_time=0.9,
        )
        self.add(t1["bar"])
        t1["readout"].add_updater(t1["update_readout"])
        self.play(
            t1["tracker"].animate.set_value(t1["target"]),
            run_time=1.3,
            rate_func=ease_out_cubic,
        )
        t1["readout"].remove_updater(t1["update_readout"])
        self.play(FadeIn(t1["verdict"], scale=1.08), run_time=0.5)
        self.wait(0.7)  # Exact Cuepoint 0 = 4.20s

        # --- STOP 1: Trial 2 Evaluation (4.2s -> 9.0s) ---
        self.play(
            FadeIn(t2["hdr"], shift=DOWN * 0.08),
            FadeIn(t2["params"], shift=DOWN * 0.08),
            FadeIn(t2["readout"]),
            run_time=1.0,
        )
        self.add(t2["bar"])
        t2["readout"].add_updater(t2["update_readout"])
        self.play(
            t2["tracker"].animate.set_value(t2["target"]),
            run_time=1.4,
            rate_func=ease_out_cubic,
        )
        t2["readout"].remove_updater(t2["update_readout"])
        self.play(FadeIn(t2["verdict"], scale=1.08), run_time=0.6)
        self.wait(1.8)  # Exact Cuepoint 1 = 9.00s

        # --- STOP 2: Trial 3 Certification (9.0s -> 14.8s) ---
        self.play(
            FadeIn(t3["hdr"], shift=DOWN * 0.08),
            FadeIn(t3["params"], shift=DOWN * 0.08),
            FadeIn(t3["readout"]),
            run_time=1.0,
        )
        self.add(t3["bar"])
        t3["readout"].add_updater(t3["update_readout"])
        self.play(
            t3["tracker"].animate.set_value(t3["target"]),
            run_time=1.7,
            rate_func=ease_out_cubic,
        )
        t3["readout"].remove_updater(t3["update_readout"])
        self.play(
            FadeIn(t3["verdict"], scale=1.08),
            t3["hdr"].animate.set_color(GREEN_PASS),
            Create(pass_frame),
            run_time=1.3,
        )
        self.wait(1.8)  # Exact Cuepoint 2 = 14.80s

        # --- Settling buffer (14.8s -> 15.6s) ---
        self.wait(0.8)
