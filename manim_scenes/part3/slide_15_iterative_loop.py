"""
SLIDE-15 (18 / 26): IterativeDesignScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 3 (Design Resolution & Applications)
Allocated Time: 150 s

4 Presenter-Paced Stops (Cohesive with SLIDE-07 CircularDilemmaScene):
  - Stop 0 (0.0s -> 4.2s):   Recall SLIDE-07 circular trap blocked at glowing DLF = ?
  - Stop 1 (4.2s -> 9.6s):   Exact Half-Sine Maximax SRS plot bridges t0/tau_n -> DLF
  - Stop 2 (9.6s -> 15.0s):  Forward path unlocks F_dyn = 100 * DLF * W_eq,
                             sigma_max = 6 F_dyn l / (b d^2), and check <= 26 ksi?
  - Stop 3 (15.0s -> 20.0s): Explicit Iterate (> 26 ksi -> d) vs Safe (<= 26 ksi)
                             branches + perimeter ShowPassingFlash circuit pulse

Strict Guardrails Enforced:
  - Pure #000000 canvas, zero top header banners
  - <= 9 English words simultaneously on screen (Strict 10-Word Rule)
  - Strict AGENTS.md palette (#FFB703, #58C4DD, #FF644E, #0097F1, #83C167, #FFFFFF, #B0B8C4)
  - 65" TV readability: main equations/nodes >= 34-48pt, zero clipped labels/arrows
"""

from manim import *
import numpy as np


def make_badge(tex_str, border_color, width, height, font_size=36, fill_color="#0B1120", tex_color=None):
    """Creates a clean dark-filled rounded badge with centered MathTex."""
    rect = RoundedRectangle(
        corner_radius=0.16,
        width=width,
        height=height,
        color=border_color,
        stroke_width=2.6,
        fill_color=ManimColor(fill_color),
        fill_opacity=0.94,
    )
    tex = MathTex(tex_str, font_size=font_size, color=tex_color or border_color)
    tex.move_to(rect.get_center())
    return VGroup(rect, tex)


def connect_curved(p_start, p_end, angle, color, stroke_width=3.0, buff=0.15):
    """Creates a CurvedArrow trimmed cleanly by buff along the chord from both endpoints."""
    vec = p_end - p_start
    dist = np.linalg.norm(vec)
    u = vec / max(dist, 1e-6)
    return CurvedArrow(
        p_start + u * buff,
        p_end - u * buff,
        angle=angle,
        color=color,
        stroke_width=stroke_width,
        tip_length=0.18,
    )


def connect_straight(p_start, p_end, color, stroke_width=3.0, buff=0.15):
    """Creates a straight Arrow with exact endpoint buff and consistent tip size."""
    return Arrow(
        start=p_start,
        end=p_end,
        buff=buff,
        color=color,
        stroke_width=stroke_width,
        tip_length=0.18,
    )


def make_flash_arc(arrow_mob, color, stroke_width=6.0):
    """Extracts a fill-free stroke copy of an arrow shaft for clean ShowPassingFlash."""
    arc = VMobject().set_points(arrow_mob.points.copy())
    arc.set_stroke(color=color, width=stroke_width, opacity=1.0)
    arc.set_fill(opacity=0.0)
    return arc


def exact_half_sine_dlf(T):
    """Exact undamped Half-Sine Maximax SRS DLF as a function of t0/tau_n."""
    if T <= 1e-4:
        return 0.0
    u = np.linspace(0.0, 1.0, 350)
    if np.isclose(T, 0.5, atol=1e-4):
        x1 = 0.5 * (np.sin(np.pi * u) - np.pi * u * np.cos(np.pi * u))
        return max(float(np.max(np.abs(x1))), 0.5 * np.pi)
    r = 1.0 / (2.0 * T)
    x1 = (1.0 / (1.0 - r**2)) * (np.sin(np.pi * u) - r * np.sin(2.0 * np.pi * T * u))
    pri = float(np.max(np.abs(x1)))
    res = float(abs((2.0 * r / (1.0 - r**2)) * np.cos(np.pi * T)))
    return max(pri, res)


class IterativeDesignScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        AMBER      = ManimColor("#FFB703")   # Design parameter d, sigma_max, lookup tracer
        CYAN       = ManimColor("#58C4DD")   # Stiffness k, period tau_n, ratio t0/tau_n
        CORAL      = ManimColor("#FF644E")   # Half-Sine SRS, DLF, iterate warning
        UT_BLUE    = ManimColor("#0097F1")   # Dynamic force F_dyn & stress threshold check
        GREEN_PASS = ManimColor("#83C167")   # Safe exit & perimeter loop closure
        TEXT_WHITE = ManimColor("#FFFFFF")
        TEXT_OFFWH = ManimColor("#ECEFF4")
        SLATE      = ManimColor("#B0B8C4")
        DIM        = ManimColor("#475569")
        BG_DARK    = "#0B1120"

        # ------------------------------------------------------------------
        # 2. Floating 4-Word Title (Rule 1: zero banners or divider bars)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Closing the Dilemma Loop}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.45, 0.0])

        # ------------------------------------------------------------------
        # 3. Node Coordinates & TV-Scale Badges (>= 34-48pt)
        # ------------------------------------------------------------------
        pos_d     = np.array([-4.40,  2.05, 0.0])
        pos_k     = np.array([-5.40,  0.10, 0.0])
        pos_tau   = np.array([-4.25, -2.05, 0.0])
        pos_ratio = np.array([-0.95, -2.05, 0.0])

        pos_barrier = np.array([ 2.15, -2.05, 0.0])
        pos_dlf     = np.array([ 5.55, -0.45, 0.0])
        pos_fdyn    = np.array([ 4.85,  1.55, 0.0])
        pos_sigma   = np.array([-0.20,  2.05, 0.0])
        pos_check   = np.array([-1.45, -0.05, 0.0])
        pos_safe    = np.array([ 1.85,  0.30, 0.0])

        badge_d = make_badge(r"d", AMBER, width=1.60, height=0.95, font_size=48).move_to(pos_d)
        badge_k = make_badge(r"k \propto d^3", CYAN, width=2.15, height=0.95, font_size=38).move_to(pos_k)
        badge_tau = make_badge(
            r"\tau_n = 2\pi\sqrt{\frac{W_{\text{eq}}}{g k}}",
            CYAN, width=3.20, height=1.18, font_size=34,
        ).move_to(pos_tau)
        badge_ratio = make_badge(
            r"\frac{t_0}{\tau_n}",
            CYAN, width=1.75, height=1.18, font_size=40,
        ).move_to(pos_ratio)

        # Dimmed upper stress node recalled from SLIDE-07 during Stop 0
        rect_sigma = RoundedRectangle(
            corner_radius=0.16,
            width=3.55,
            height=1.18,
            color=AMBER,
            stroke_width=2.6,
            fill_color=ManimColor(BG_DARK),
            fill_opacity=0.94,
        ).move_to(pos_sigma)
        tex_sigma = MathTex(
            r"\sigma_{\max}", r"=", r"\frac{6\,F_{\text{dyn}}\,l}{b\,d^2}",
            font_size=36,
        ).move_to(pos_sigma)
        tex_sigma[0].set_color(AMBER)
        tex_sigma[1].set_color(TEXT_WHITE)
        tex_sigma[2].set_color(TEXT_OFFWH)
        tex_sigma[2][1:5].set_color(UT_BLUE)
        badge_sigma = VGroup(rect_sigma, tex_sigma)

        # Blocked DLF = ? barrier (recalled from SLIDE-07)
        dlf_glow = RoundedRectangle(
            corner_radius=0.20,
            width=2.55,
            height=1.10,
            color=CORAL,
            stroke_width=12.0,
            stroke_opacity=0.24,
            fill_opacity=0.0,
        ).move_to(pos_barrier)
        badge_barrier = make_badge(
            r"\mathbf{DLF} = \mathbf{?}",
            CORAL,
            width=2.55,
            height=1.10,
            font_size=44,
            tex_color=TEXT_WHITE,
        ).move_to(pos_barrier)
        badge_barrier[0].set_stroke(width=3.2)

        # ------------------------------------------------------------------
        # 4. Stop 0 Dilemma Connectors & Dimmed Upper Trap Arc
        # ------------------------------------------------------------------
        arrow_d_k = connect_curved(
            badge_d[0].get_corner(DOWN + LEFT) + RIGHT * 0.25,
            badge_k[0].get_top(),
            angle=TAU / 18,
            color=AMBER,
        )
        arrow_k_tau = connect_curved(
            badge_k[0].get_bottom(),
            badge_tau[0].get_corner(UP + LEFT) + RIGHT * 0.35,
            angle=TAU / 18,
            color=CYAN,
        )
        arrow_tau_ratio = connect_straight(
            badge_tau[0].get_right(),
            badge_ratio[0].get_left(),
            color=CYAN,
        )
        arrow_ratio_barrier = connect_straight(
            badge_ratio[0].get_right(),
            badge_barrier[0].get_left(),
            color=CORAL,
        )

        # Dimmed recall connections from barrier -> sigma_max -> d (from SLIDE-07)
        arrow_barrier_sigma = connect_curved(
            badge_barrier[0].get_top(),
            badge_sigma[0].get_corner(DOWN + RIGHT) + LEFT * 0.35,
            angle=TAU / 18,
            color=CORAL,
        )
        arrow_sigma_d_recall = connect_straight(
            badge_sigma[0].get_left(),
            badge_d[0].get_right(),
            color=AMBER,
        )

        # Dim upper recall loop cleanly during Stop 0
        for obj in [badge_sigma[0], badge_sigma[1], arrow_barrier_sigma, arrow_sigma_d_recall]:
            if isinstance(obj, CurvedArrow):
                obj.set_stroke(opacity=0.35)
                if hasattr(obj, "tip"):
                    obj.tip.set_fill(opacity=0.35)
                    obj.tip.set_stroke(opacity=0.35)
            elif isinstance(obj, Arrow):
                obj.set_opacity(0.35)
            elif obj is badge_sigma[0]:
                obj.set_stroke(opacity=0.38).set_fill(opacity=0.45)
            else:
                obj.set_opacity(0.38)

        # ------------------------------------------------------------------
        # 5. Stop 1: Borderless Exact Half-Sine SRS Bridge -> Unlocked DLF
        # ------------------------------------------------------------------
        srs_axes = Axes(
            x_range=[0.0, 3.0, 1.0],
            y_range=[0.0, 2.0, 1.0],
            x_length=2.85,
            y_length=1.75,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.4,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.12,
                "tip_height": 0.12,
            },
        )
        srs_axes.shift([1.15 - srs_axes.c2p(0.0, 0.0)[0], -2.55 - srs_axes.c2p(0.0, 0.0)[1], 0.0])

        srs_base_1 = DashedLine(
            srs_axes.c2p(0.0, 1.0), srs_axes.c2p(2.90, 1.0),
            color=DIM, stroke_width=1.5, dash_length=0.07,
        )
        srs_lbl_x = MathTex(r"t_0/\tau_n", font_size=34, color=SLATE).next_to(
            srs_axes.c2p(3.0, 0.0), RIGHT, buff=0.10
        )
        srs_lbl_y = MathTex(r"\mathbf{DLF}", font_size=34, color=CORAL).next_to(
            srs_axes.c2p(0.0, 2.0), LEFT, buff=0.14
        )
        srs_title = Tex(r"\textbf{Half-Sine SRS}", font_size=34, color=CORAL).move_to(
            [2.85, -0.68, 0.0]
        )

        # Exact Half-Sine Maximax curve sampled cleanly across [0.02, 2.90]
        t_dom = np.unique(np.concatenate([
            np.linspace(0.02, 0.50, 45),
            np.linspace(0.50, 2.90, 140),
        ]))
        srs_curve = (
            VMobject()
            .set_points_as_corners([srs_axes.c2p(t, exact_half_sine_dlf(t)) for t in t_dom])
            .set_color(CORAL)
            .set_stroke(width=4.0, opacity=1.0)
            .set_fill(opacity=0.0)
            .set_z_index(3)
        )

        # Lookup ValueTracker sweeping smoothly along SRS curve
        t_lookup = ValueTracker(0.35)

        def build_lookup_dot():
            tv = t_lookup.get_value()
            dv = exact_half_sine_dlf(tv)
            pt = srs_axes.c2p(tv, dv)
            gx = DashedLine(srs_axes.c2p(tv, 0.0), pt, color=AMBER, stroke_width=2.0, dash_length=0.06)
            gy = DashedLine(srs_axes.c2p(0.0, dv), pt, color=AMBER, stroke_width=2.0, dash_length=0.06)
            halo = Circle(radius=0.14, color=AMBER, stroke_width=2.4, stroke_opacity=0.85).move_to(pt)
            core = Dot(pt, radius=0.075, color=AMBER)
            return VGroup(gx, gy, halo, core).set_z_index(5)

        lookup_dot = always_redraw(build_lookup_dot)

        arrow_ratio_srs = connect_straight(
            badge_ratio[0].get_right(),
            srs_axes.c2p(0.0, 0.0) + UP * 0.50,
            color=CYAN,
            buff=0.14,
        )

        badge_dlf = make_badge(
            r"\mathbf{DLF}", CORAL, width=1.75, height=0.95, font_size=44,
        ).move_to(pos_dlf)

        arrow_srs_dlf = connect_curved(
            srs_axes.c2p(2.75, 0.90),
            badge_dlf[0].get_bottom(),
            angle=TAU / 14,
            color=CORAL,
            buff=0.14,
        )

        # ------------------------------------------------------------------
        # 6. Stop 2 & Stop 3: F_dyn -> sigma_max -> Check -> Iterate / Safe
        # ------------------------------------------------------------------
        badge_fdyn = make_badge(
            r"F_{\text{dyn}} = 100 \cdot \text{DLF} \cdot W_{\text{eq}}",
            UT_BLUE,
            width=3.85,
            height=1.08,
            font_size=34,
        ).move_to(pos_fdyn)

        arrow_dlf_fdyn = connect_straight(
            badge_dlf[0].get_top(),
            badge_fdyn[0].get_bottom() + RIGHT * 0.70,
            color=UT_BLUE,
            buff=0.14,
        )

        arrow_fdyn_sigma = connect_curved(
            badge_fdyn[0].get_left() + UP * 0.15,
            badge_sigma[0].get_right(),
            angle=TAU / 24,
            color=AMBER,
            buff=0.14,
        )

        badge_check = make_badge(
            r"\sigma_{\max} \le 26\text{ ksi}?",
            UT_BLUE,
            width=3.20,
            height=1.02,
            font_size=36,
            tex_color=TEXT_WHITE,
        ).move_to(pos_check)

        arrow_sigma_check = connect_straight(
            badge_sigma[0].get_bottom() + LEFT * 0.45,
            badge_check[0].get_top() + RIGHT * 0.80,
            color=UT_BLUE,
            buff=0.14,
        )

        # Branch A (Fail: > 26 ksi -> Iterate back to d)
        arrow_iterate = connect_curved(
            badge_check[0].get_left() + UP * 0.15,
            badge_d[0].get_bottom() + RIGHT * 0.45,
            angle=-TAU / 12,
            color=CORAL,
            stroke_width=3.4,
            buff=0.14,
        )
        lbl_iterate = Tex(
            r"\textbf{Iterate}", font_size=34, color=CORAL
        ).move_to([-2.90, 1.05, 0.0])

        # Branch B (Pass: <= 26 ksi -> Safe)
        safe_rect = RoundedRectangle(
            corner_radius=0.16,
            width=1.65,
            height=0.80,
            color=GREEN_PASS,
            stroke_width=2.6,
            fill_color=ManimColor(BG_DARK),
            fill_opacity=0.94,
        ).move_to(pos_safe)
        safe_tex = Tex(r"\textbf{Safe}", font_size=38, color=GREEN_PASS).move_to(pos_safe)
        badge_safe = VGroup(safe_rect, safe_tex)

        arrow_safe = connect_straight(
            badge_check[0].get_right() + UP * 0.10,
            badge_safe[0].get_left(),
            color=GREEN_PASS,
            stroke_width=3.4,
            buff=0.14,
        )

        # Full unlocked circuit arrows for ShowPassingFlash
        circuit_arrows = [
            arrow_d_k,
            arrow_k_tau,
            arrow_tau_ratio,
            arrow_ratio_srs,
            srs_curve,
            arrow_srs_dlf,
            arrow_dlf_fdyn,
            arrow_fdyn_sigma,
            arrow_sigma_check,
            arrow_iterate,
        ]

        # ==================================================================
        # 7. ANIMATION CHOREOGRAPHY (Exact Cuepoints: 4.2, 9.6, 15.0, 20.0)
        # ==================================================================

        # --- STOP 0: Recall Circular Trap (0.0s -> 4.2s) ---
        self.play(FadeIn(title, shift=DOWN * 0.12), run_time=0.6)
        self.play(
            LaggedStart(
                FadeIn(badge_d, scale=0.92),
                Create(arrow_d_k),
                FadeIn(badge_k, scale=0.92),
                Create(arrow_k_tau),
                FadeIn(badge_tau, scale=0.92),
                Create(arrow_tau_ratio),
                FadeIn(badge_ratio, scale=0.92),
                Create(arrow_ratio_barrier),
                AnimationGroup(FadeIn(badge_barrier, scale=0.95), FadeIn(dlf_glow)),
                AnimationGroup(
                    Create(arrow_barrier_sigma),
                    FadeIn(badge_sigma),
                    Create(arrow_sigma_d_recall),
                ),
                lag_ratio=0.12,
            ),
            run_time=2.0,
        )
        self.play(
            ShowPassingFlash(make_flash_arc(arrow_ratio_barrier, CORAL, 6.0), time_width=0.60),
            dlf_glow.animate.set_stroke(opacity=0.45),
            run_time=0.8,
        )
        self.wait(0.8)  # Exact Cuepoint 0 = 4.20s

        # --- STOP 1: Exact Half-Sine SRS Unlocks DLF (4.2s -> 9.6s) ---
        self.play(
            FadeOut(badge_barrier, dlf_glow, arrow_ratio_barrier, arrow_barrier_sigma),
            run_time=0.6,
        )
        self.play(
            Create(arrow_ratio_srs),
            Create(srs_axes),
            FadeIn(srs_base_1, srs_lbl_x, srs_lbl_y, srs_title),
            Create(srs_curve),
            run_time=1.6,
        )
        self.play(FadeIn(lookup_dot), run_time=0.4)
        self.play(t_lookup.animate.set_value(1.15), run_time=1.0, rate_func=smooth)
        self.play(
            Create(arrow_srs_dlf),
            FadeIn(badge_dlf, scale=0.90),
            run_time=1.0,
        )
        self.wait(0.8)  # Exact Cuepoint 1 = 9.60s

        # --- STOP 2: Forward Deterministic Load & Stress Check (9.6s -> 15.0s) ---
        # Freeze lookup dot cleanly so no unnecessary updater runs later
        lookup_dot.clear_updaters()
        self.play(
            Create(arrow_dlf_fdyn),
            FadeIn(badge_fdyn, shift=UP * 0.10),
            run_time=1.5,
        )
        self.play(
            Create(arrow_fdyn_sigma),
            badge_sigma[0].animate.set_stroke(opacity=1.0).set_fill(opacity=0.94),
            badge_sigma[1].animate.set_opacity(1.0),
            FadeOut(arrow_sigma_d_recall),
            run_time=1.4,
        )
        self.play(
            Create(arrow_sigma_check),
            FadeIn(badge_check, scale=0.92),
            run_time=1.3,
        )
        self.wait(1.2)  # Exact Cuepoint 2 = 15.00s

        # --- STOP 3: Explicit Iterate vs Safe Loop Closure (15.0s -> 20.0s) ---
        self.play(
            Create(arrow_iterate),
            FadeIn(lbl_iterate, shift=UP * 0.08),
            Create(arrow_safe),
            FadeIn(badge_safe, scale=0.92),
            run_time=1.5,
        )
        self.play(
            LaggedStart(
                *[ShowPassingFlash(make_flash_arc(a, GREEN_PASS, 6.2), time_width=0.45) for a in circuit_arrows],
                lag_ratio=0.18,
            ),
            run_time=2.2,
        )
        self.wait(1.3)  # Exact Cuepoint 3 = 20.00s

        # --- Settling buffer (20.0s -> 20.8s) ---
        self.wait(0.8)
