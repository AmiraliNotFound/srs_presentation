"""
SLIDE-14: AsymptoticLimitsScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 2 (Mathematical Theory & Derivations — Hand-Off to Person 3)
Allocated Time: 28:30 – 30:00 (90 s)

5 Presenter-Paced Stops (Three-Pulse Asymptotic Comparison & Hand-Off):
  - Stop 0 (0.0s -> 4.2s):   Spectrum plane (t0/tau_n vs DLF) & 3 canonical Maximax curves
                             with miniature pulse icons (Rectangular, Half-Sine, Triangular)
  - Stop 1 (4.2s -> 9.4s):   Impulsive Regime (t0 << tau_n): linear origin tangent slopes
                             governed strictly by net impulse I = integral F(t) dt
  - Stop 2 (9.4s -> 15.0s):  Dynamic Resonance (0.5 <= t0/tau_n <= 2.4): canonical peaks
                             2.00 (Rectangular) | 1.77 (Half-Sine) | 1.52 (Symmetric Triangle)
  - Stop 3 (15.0s -> 20.6s): Quasi-Static Limit (t0 >> tau_n): smooth pulses converge to
                             DLF -> 1.0 (DLF_res -> 0) vs step plateau at 2.0
  - Stop 4 (20.6s -> 25.8s): Part 3 Hand-Off focusing on Half-Sine SRS (1.77 -> QUIZ-02)

Strict Guardrails Enforced:
  - Pure #000000 background, zero top header banners or divider bars
  - <= 11 English words simultaneously ("Asymptotic Limits", "Rectangular", "Half-Sine",
    "Triangular", "Impulsive", "Dynamic", "Quasi-Static", "smooth")
  - Strict AGENTS.md palette (#FF644E, #FFB703, #58C4DD, #0097F1, #83C167, #FFFFFF, #B0B8C4)
  - 65" TV readability: main eqs >= 40-42pt, labels/ticks >= 34pt, curves >= 3.5
"""

from manim import *
import numpy as np


class AsymptoticLimitsScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        CORAL      = ManimColor("#FF644E")   # Half-Sine Maximax Curve (peak 1.77, matches SLIDE-13)
        CYAN       = ManimColor("#58C4DD")   # Rectangular Maximax Curve (plateau 2.00)
        AMBER      = ManimColor("#FFB703")   # Symmetric Triangular Maximax Curve (peak 1.52)
        UT_BLUE    = ManimColor("#0097F1")   # Impulsive Regime (t0 << tau_n)
        GREEN      = ManimColor("#83C167")   # Quasi-Static Regime (t0 >> tau_n, DLF -> 1.0) & Pass
        TEXT_WHITE = ManimColor("#FFFFFF")   # Primary Headings & Dynamic Zone Accent
        SLATE      = ManimColor("#B0B8C4")   # Secondary Axis Labels & Dividers
        DIM        = ManimColor("#475569")   # Baseline Reference Guides

        # ------------------------------------------------------------------
        # 2. Floating 2-Word Title (Rule 1: zero banners/dividers)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Asymptotic Limits}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.50, 0.0])

        # ------------------------------------------------------------------
        # 3. Spectrum Plane (t0 / tau_n in [0, 4.0], DLF in [0, 2.25])
        # ------------------------------------------------------------------
        axes = Axes(
            x_range=[0.0, 4.0, 0.5],
            y_range=[0.0, 2.25, 0.5],
            x_length=10.4,
            y_length=4.10,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.6,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.14,
                "tip_height": 0.14,
            },
        )
        axes.shift([-5.45 - axes.c2p(0.0, 0.0)[0], -2.72 - axes.c2p(0.0, 0.0)[1], 0.0])

        lbl_x = MathTex(r"t_0/\tau_n", font_size=34, color=SLATE).next_to(
            axes.c2p(4.0, 0.0), RIGHT, buff=0.14
        )
        # Placed LEFT of tip so Impulsive zone tag has full room to the right
        lbl_y = MathTex(r"\mathbf{DLF}", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 2.25), LEFT, buff=0.18
        )

        # Static 1.0 and Plateau 2.0 subtle horizontal baselines
        line_1 = DashedLine(
            axes.c2p(0.0, 1.0), axes.c2p(3.92, 1.0),
            dash_length=0.09, color=DIM, stroke_width=1.6,
        )
        line_2 = DashedLine(
            axes.c2p(0.0, 2.0), axes.c2p(3.92, 2.0),
            dash_length=0.09, color=DIM, stroke_width=1.4, stroke_opacity=0.65,
        )

        lbl_0 = MathTex(r"0", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 0.0), LEFT, buff=0.18
        )
        lbl_1 = MathTex(r"1.0", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 1.0), LEFT, buff=0.18
        )
        lbl_2 = MathTex(r"2.0", font_size=34, color=SLATE).next_to(
            axes.c2p(0.0, 2.0), LEFT, buff=0.18
        )

        x_ticks = VGroup()
        for val in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]:
            tm = Line(axes.c2p(val, -0.06), axes.c2p(val, 0.06), stroke_width=2.0, color=SLATE)
            tl = MathTex(f"{val:g}", font_size=34, color=SLATE).next_to(
                axes.c2p(val, 0.0), DOWN, buff=0.20
            )
            x_ticks.add(tm, tl)

        axes_group = VGroup(axes, lbl_x, lbl_y, line_1, line_2, lbl_0, lbl_1, lbl_2, x_ticks)

        # ------------------------------------------------------------------
        # 4. Exact Canonical Maximax SRS Curves (0.015 <= t0/tau_n <= 3.90)
        # ------------------------------------------------------------------
        def calc_rect(T):
            pri = 1.0 - np.cos(2.0 * np.pi * T) if T < 0.5 else 2.0
            res = 2.0 * abs(np.sin(np.pi * T))
            return max(pri, res)

        def calc_half_sine(T):
            u = np.linspace(0.0, 1.0, 500)
            if np.isclose(T, 0.5, atol=1e-4):
                x1 = 0.5 * (np.sin(np.pi * u) - np.pi * u * np.cos(np.pi * u))
                return max(float(np.max(np.abs(x1))), 0.5 * np.pi)
            r = 1.0 / (2.0 * T)
            x1 = (1.0 / (1.0 - r**2)) * (np.sin(np.pi * u) - r * np.sin(2.0 * np.pi * T * u))
            pri = float(np.max(np.abs(x1)))
            res = float(abs((2.0 * r / (1.0 - r**2)) * np.cos(np.pi * T)))
            return max(pri, res)

        def calc_sym_tri(T):
            a = 2.0 * np.pi * T
            u1 = np.linspace(0.0, 0.5, 350)
            x1 = 2.0 * u1 - (2.0 / a) * np.sin(a * u1)
            u2 = np.linspace(0.5, 1.0, 350)
            x2 = 2.0 * (1.0 - u2) + (2.0 / a) * (2.0 * np.sin(a * (u2 - 0.5)) - np.sin(a * u2))
            pri = float(max(np.max(np.abs(x1)), np.max(np.abs(x2))))
            res = float((4.0 / (np.pi * T)) * (np.sin(0.5 * np.pi * T) ** 2))
            return max(pri, res)

        # Sample densely across [0.015, 3.90] so cusps at T=0.50 and T=2.50 are razor crisp
        T_dom = np.unique(np.concatenate([
            np.linspace(0.015, 0.50, 120),
            np.linspace(0.50, 3.90, 360),
        ]))

        curve_rect = (
            VMobject()
            .set_points_as_corners([axes.c2p(t, calc_rect(t)) for t in T_dom])
            .set_color(CYAN)
            .set_stroke(width=3.8, opacity=1.0)
            .set_fill(opacity=0.0)
            .set_z_index(2)
        )
        curve_hs = (
            VMobject()
            .set_points_as_corners([axes.c2p(t, calc_half_sine(t)) for t in T_dom])
            .set_color(CORAL)
            .set_stroke(width=4.2, opacity=1.0)
            .set_fill(opacity=0.0)
            .set_z_index(3)
        )
        curve_tri = (
            VMobject()
            .set_points_as_corners([axes.c2p(t, calc_sym_tri(t)) for t in T_dom])
            .set_color(AMBER)
            .set_stroke(width=3.6, opacity=1.0)
            .set_fill(opacity=0.0)
            .set_z_index(2)
        )

        # Miniature geometric pulse-shape icons + clean labels (Right Zone Stack, zero collisions)
        def make_pulse_icon(kind, color):
            w, h = 0.36, 0.23
            base = Line([-w * 0.68, 0.0, 0.0], [w * 0.68, 0.0, 0.0], color=DIM, stroke_width=1.4)
            if kind == "rect":
                pts = [[-w / 2, 0.0, 0.0], [-w / 2, h, 0.0], [w / 2, h, 0.0], [w / 2, 0.0, 0.0]]
                shape = Polygon(*pts, color=color, stroke_width=2.6, fill_color=color, fill_opacity=0.22)
            elif kind == "hs":
                xs = np.linspace(-w / 2, w / 2, 24)
                pts = [[-w / 2, 0.0, 0.0]] + [
                    [x, h * np.sin(np.pi * (x + w / 2) / w), 0.0] for x in xs
                ] + [[w / 2, 0.0, 0.0]]
                shape = Polygon(*pts, color=color, stroke_width=2.6, fill_color=color, fill_opacity=0.22)
            else:
                pts = [[-w / 2, 0.0, 0.0], [0.0, h, 0.0], [w / 2, 0.0, 0.0]]
                shape = Polygon(*pts, color=color, stroke_width=2.6, fill_color=color, fill_opacity=0.22)
            grp = VGroup(base, shape)
            grp.move_to(ORIGIN)
            return grp

        icon_rect = make_pulse_icon("rect", CYAN)
        txt_rect = Tex(r"\textbf{Rectangular}", font_size=34, color=CYAN)
        key_rect = VGroup(icon_rect, txt_rect).arrange(RIGHT, buff=0.14).move_to([2.74, 0.50, 0.0]).set_z_index(5)

        icon_hs = make_pulse_icon("hs", CORAL)
        txt_hs = Tex(r"\textbf{Half-Sine}", font_size=34, color=CORAL)
        key_hs = VGroup(icon_hs, txt_hs).arrange(RIGHT, buff=0.14).move_to([2.74, -0.06, 0.0]).set_z_index(5)

        icon_tri = make_pulse_icon("tri", AMBER)
        txt_tri = Tex(r"\textbf{Triangular}", font_size=34, color=AMBER)
        key_tri = VGroup(icon_tri, txt_tri).arrange(RIGHT, buff=0.14).move_to([2.74, -1.68, 0.0]).set_z_index(5)

        # ------------------------------------------------------------------
        # 5. Contiguous Three-Regime Spectrum Zones & Top Labels
        # ------------------------------------------------------------------
        def make_zone_rect(t_left, t_right, color, opacity):
            bl = axes.c2p(t_left, 0.0)
            tr = axes.c2p(t_right, 2.12)
            return Polygon(
                bl, [tr[0], bl[1], 0.0], tr, [bl[0], tr[1], 0.0],
                stroke_width=0.0, stroke_opacity=0.0,
                fill_color=color, fill_opacity=opacity,
            ).set_z_index(0)

        imp_poly = make_zone_rect(0.0, 0.45, UT_BLUE, 0.14)
        dyn_poly = make_zone_rect(0.45, 2.40, TEXT_WHITE, 0.07)
        stat_poly = make_zone_rect(2.40, 3.90, GREEN, 0.12)

        div_imp = DashedLine(
            axes.c2p(0.45, 0.0), axes.c2p(0.45, 2.12),
            dash_length=0.08, color=SLATE, stroke_width=1.6, stroke_opacity=0.65,
        ).set_z_index(1)
        div_stat = DashedLine(
            axes.c2p(2.40, 0.0), axes.c2p(2.40, 2.12),
            dash_length=0.08, color=SLATE, stroke_width=1.6, stroke_opacity=0.65,
        ).set_z_index(1)

        # Unobstructed >=34pt zone labels positioned cleanly above zone ceiling (y=1.14)
        lbl_imp = Tex(r"\textbf{Impulsive}", font_size=34, color=UT_BLUE).move_to([-4.46, 1.44, 0.0])
        imp_arrow = Arrow(
            [-4.86, 1.24, 0.0], [-4.86, 1.02, 0.0],
            buff=0.0, color=UT_BLUE, stroke_width=2.4, tip_length=0.12,
        )
        lbl_dyn = Tex(r"\textbf{Dynamic}", font_size=34, color=TEXT_WHITE).move_to([-1.75, 1.44, 0.0])
        lbl_stat = Tex(r"\textbf{Quasi-Static}", font_size=34, color=GREEN).move_to([2.74, 1.44, 0.0])

        # Stop 1: 3 linear origin tangent rays clipped cleanly inside [0, 0.45] (slopes 2*pi, 4, pi)
        tan_rect = DashedLine(
            axes.c2p(0.0, 0.0), axes.c2p(1.82 / (2.0 * np.pi), 1.82),
            dash_length=0.06, color=CYAN, stroke_width=2.6,
        ).set_z_index(4)
        tan_hs = DashedLine(
            axes.c2p(0.0, 0.0), axes.c2p(0.45, 1.80),
            dash_length=0.06, color=CORAL, stroke_width=2.6,
        ).set_z_index(4)
        tan_tri = DashedLine(
            axes.c2p(0.0, 0.0), axes.c2p(0.45, np.pi * 0.45),
            dash_length=0.06, color=AMBER, stroke_width=2.6,
        ).set_z_index(4)

        # Stop 2: 3 canonical Dynamic Resonance peak dots & >=34pt values
        pt_rect = axes.c2p(1.50, 2.00)
        dot_rect = VGroup(
            Dot(pt_rect, color=CYAN, radius=0.14, fill_opacity=0.32),
            Dot(pt_rect, color=CYAN, radius=0.07),
        ).set_z_index(4)
        val_rect = MathTex(r"2.00", font_size=34, color=CYAN).next_to(dot_rect, DOWN, buff=0.12).set_z_index(5)
        pk_rect_grp = VGroup(dot_rect, val_rect)

        pt_hs = axes.c2p(0.812, 1.768)
        dot_hs = VGroup(
            Dot(pt_hs, color=CORAL, radius=0.14, fill_opacity=0.35),
            Dot(pt_hs, color=CORAL, radius=0.07),
        ).set_z_index(4)
        val_hs = MathTex(r"1.77", font_size=34, color=CORAL).move_to(
            [pt_hs[0] + 0.54, 0.69, 0.0]
        ).set_z_index(5)
        pk_hs_grp = VGroup(dot_hs, val_hs)

        pt_tri = axes.c2p(0.905, 1.517)
        dot_tri = VGroup(
            Dot(pt_tri, color=AMBER, radius=0.14, fill_opacity=0.32),
            Dot(pt_tri, color=AMBER, radius=0.07),
        ).set_z_index(4)
        val_tri = MathTex(r"1.52", font_size=34, color=AMBER).next_to(dot_tri, DR, buff=0.09).set_z_index(5)
        pk_tri_grp = VGroup(dot_tri, val_tri)

        # Stop 3: Bright Green static asymptote line over Quasi-Static zone
        stat_asym = DashedLine(
            axes.c2p(2.40, 1.0), axes.c2p(3.90, 1.0),
            dash_length=0.09, color=GREEN, stroke_width=3.2,
        ).set_z_index(4)

        # ------------------------------------------------------------------
        # 6. Focused Single Top Equation Slot (y = 2.42, >=40-42pt, FadeTransform)
        # ------------------------------------------------------------------
        eq_imp = MathTex(
            r"t_0 \ll \tau_n",
            r"\implies",
            r"\mathbf{DLF}",
            r"=",
            r"2\pi\!\left(",
            r"\frac{\mathcal{I}}{F_0 t_0}",
            r"\right)\!",
            r"\frac{t_0}{\tau_n}",
            r",\qquad",
            r"\mathcal{I} = \int_0^{t_0}\! F(t)\,dt",
            font_size=40,
        ).move_to([0.0, 2.42, 0.0])
        eq_imp[0].set_color(UT_BLUE)
        eq_imp[1].set_color(SLATE)
        eq_imp[2:9].set_color(TEXT_WHITE)
        eq_imp[9].set_color(UT_BLUE)

        eq_dyn = MathTex(
            r"0.5 \le \frac{t_0}{\tau_n} \le 2.4",
            r"\implies",
            r"\mathbf{DLF}_{\max}",
            r"=",
            r"2.00",
            r"\;\big|\;",
            r"1.77",
            r"\;\big|\;",
            r"1.52",
            font_size=42,
        ).move_to([0.0, 2.42, 0.0])
        eq_dyn[0].set_color(TEXT_WHITE)
        eq_dyn[1].set_color(SLATE)
        eq_dyn[2:4].set_color(TEXT_WHITE)
        eq_dyn[4].set_color(CYAN)
        eq_dyn[5].set_color(SLATE)
        eq_dyn[6].set_color(CORAL)
        eq_dyn[7].set_color(SLATE)
        eq_dyn[8].set_color(AMBER)

        eq_stat = MathTex(
            r"t_0 \gg \tau_n",
            r"\implies",
            r"\mathbf{DLF}_{\text{smooth}}",
            r"\to",
            r"1.0",
            r",\qquad",
            r"\mathbf{DLF}_{\text{res}}",
            r"\to",
            r"0",
            font_size=42,
        ).move_to([0.0, 2.42, 0.0])
        eq_stat[0].set_color(GREEN)
        eq_stat[1].set_color(SLATE)
        eq_stat[2:5].set_color(GREEN)
        eq_stat[5].set_color(SLATE)
        eq_stat[6:8].set_color(TEXT_WHITE)
        eq_stat[8].set_color(GREEN)

        eq_handoff = MathTex(
            r"\text{Half-Sine SRS:}",
            r"\quad",
            r"\mathbf{DLF}\!\left(\frac{t_0}{\tau_n}\right)",
            r"\longmapsto",
            r"\sigma_{\max} \le \sigma_{\text{allow}}",
            font_size=42,
        ).move_to([0.0, 2.42, 0.0])
        eq_handoff[0].set_color(CORAL)
        eq_handoff[2].set_color(CORAL)
        eq_handoff[3].set_color(SLATE)
        eq_handoff[4].set_color(GREEN)

        def dim_animations(mobj, factor=0.40):
            """Proportional stroke/fill dimming that preserves open-curve fill_opacity=0."""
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

        # ==================================================================
        # TIMELINE CHOREOGRAPHY & EXACT CUEPOINTS (4.2, 9.4, 15.0, 20.6, 25.8)
        # ==================================================================

        # --- STOP 0 (0.0s -> 4.2s): 3 Canonical SRS Envelopes & Shape Keys ---
        self.play(FadeIn(title, shift=DOWN * 0.12), run_time=0.45)
        self.play(FadeIn(axes_group), run_time=0.85)
        self.play(Create(curve_rect), FadeIn(key_rect, shift=UP * 0.06), run_time=0.65)
        self.play(Create(curve_hs), FadeIn(key_hs, shift=UP * 0.06), run_time=0.65)
        self.play(Create(curve_tri), FadeIn(key_tri, shift=UP * 0.06), run_time=0.65)
        self.wait(0.95)  # Exact Cuepoint 0 = 4.20s

        # --- STOP 1 (4.2s -> 9.4s): Impulsive Regime & Linear Net-Impulse Slopes ---
        self.play(
            FadeIn(imp_poly),
            Create(div_imp),
            FadeIn(lbl_imp),
            FadeIn(imp_arrow),
            run_time=1.10,
        )
        self.play(
            Create(tan_rect),
            Create(tan_hs),
            Create(tan_tri),
            Write(eq_imp),
            run_time=1.80,
        )
        self.play(
            ShowPassingFlash(tan_rect.copy().set_color(WHITE), time_width=0.45),
            ShowPassingFlash(tan_hs.copy().set_color(WHITE), time_width=0.45),
            ShowPassingFlash(tan_tri.copy().set_color(WHITE), time_width=0.45),
            run_time=0.80,
        )
        self.wait(1.50)  # Exact Cuepoint 1 = 9.40s

        # --- STOP 2 (9.4s -> 15.0s): Dynamic Resonance & Peak Comparison ---
        self.play(
            *dim_animations(VGroup(tan_rect, tan_hs, tan_tri), factor=0.30),
            *dim_animations(imp_poly, factor=0.55),
            *dim_animations(VGroup(lbl_imp, imp_arrow), factor=0.70),
            FadeTransform(eq_imp, eq_dyn),
            run_time=1.10,
        )
        self.play(
            FadeIn(dyn_poly),
            Create(div_stat),
            FadeIn(lbl_dyn),
            run_time=1.10,
        )
        self.play(
            FadeIn(pk_rect_grp, scale=1.10),
            FadeIn(pk_hs_grp, scale=1.10),
            FadeIn(pk_tri_grp, scale=1.10),
            run_time=1.20,
        )
        self.play(
            Flash(pt_hs, color=CORAL, line_length=0.20, num_lines=8, flash_radius=0.32),
            run_time=0.70,
        )
        self.wait(1.50)  # Exact Cuepoint 2 = 15.00s

        # --- STOP 3 (15.0s -> 20.6s): Quasi-Static Asymptote & Smooth Convergence ---
        self.play(
            *dim_animations(dyn_poly, factor=0.55),
            *dim_animations(lbl_dyn, factor=0.70),
            FadeTransform(eq_dyn, eq_stat),
            run_time=1.10,
        )
        self.play(
            FadeIn(stat_poly),
            FadeIn(lbl_stat),
            Create(stat_asym),
            lbl_1.animate.set_color(GREEN),
            run_time=1.50,
        )
        self.play(
            ShowPassingFlash(stat_asym.copy().set_color(WHITE), time_width=0.45),
            run_time=1.10,
        )
        self.wait(1.90)  # Exact Cuepoint 3 = 20.60s

        # --- STOP 4 (20.6s -> 25.8s): Part 3 Hand-Off (Isolating Half-Sine SRS) ---
        self.play(
            FadeTransform(eq_stat, eq_handoff),
            *dim_animations(
                VGroup(
                    curve_rect, key_rect, curve_tri, key_tri,
                    pk_rect_grp, pk_tri_grp,
                    tan_rect, tan_hs, tan_tri,
                    imp_poly, dyn_poly, stat_poly, stat_asym,
                    lbl_imp, imp_arrow, lbl_dyn, lbl_stat,
                ),
                factor=0.35,
            ),
            lbl_1.animate.set_color(SLATE),
            curve_hs.animate.set_stroke(width=4.8),
            run_time=1.60,
        )
        self.play(
            ShowPassingFlash(curve_hs.copy().set_color(WHITE), time_width=0.35),
            run_time=1.10,
        )
        self.wait(2.50)  # Exact Cuepoint 4 = 25.80s
