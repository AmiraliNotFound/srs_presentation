"""
SLIDE-15 (18 / 26): IterativeDesignScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 3 (Design Resolution & Applications)
Allocated Time: 150 s

3 Calm, Purely Symbolic Stops (Direct Continuation of SLIDE-07 CircularDilemmaScene):
  - Stop 0 (0.0s -> 4.0s):  Recall SLIDE-07's 6-node circular loop blocked at DLF = ?
  - Stop 1 (4.0s -> 9.6s):  Borderless Half-Sine SRS unlocks DLF(t0/tau_n) and dynamic load
                            F_dyn = DLF * m_eq * a_max
  - Stop 2 (9.6s -> 15.2s): Loop closes cleanly: sigma_max <= sigma_allow (Iterate d)
                            with one smooth perimeter energy pulse

Strict Guardrails Enforced:
  - Pure #000000 canvas, zero top header banners, zero numeric values (pure symbolic)
  - <= 7 English words simultaneously ("Closing the Dilemma Loop", "Half-Sine SRS", "Iterate")
  - Strict AGENTS.md palette (#FFB703, #58C4DD, #FF644E, #0097F1, #83C167, #FFFFFF, #B0B8C4)
  - 65" TV readability: main eqs >= 34-48pt, exact SLIDE-07 6-node footprint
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


def connect_curved(p_start, p_end, angle, color, stroke_width=3.0, buff=0.16):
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


def connect_straight(p_start, p_end, color, stroke_width=3.0, buff=0.16):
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
    u = np.linspace(0.0, 1.0, 320)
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

        AMBER      = ManimColor("#FFB703")   # Design variable d & sigma_max
        CYAN       = ManimColor("#58C4DD")   # Stiffness k, period tau_n, ratio t0/tau_n
        CORAL      = ManimColor("#FF644E")   # DLF, F_dyn, Half-Sine SRS curve
        UT_BLUE    = ManimColor("#0097F1")   # SRS unlock bridge
        GREEN_PASS = ManimColor("#83C167")   # Closed-loop criterion & pulse
        TEXT_WHITE = ManimColor("#FFFFFF")
        TEXT_OFFWH = ManimColor("#ECEFF4")
        SLATE      = ManimColor("#B0B8C4")
        DIM        = ManimColor("#475569")
        BG_DARK    = "#0B1120"

        # ------------------------------------------------------------------
        # 2. Floating 4-Word Title (Rule 1: zero banners)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Closing the Dilemma Loop}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.45, 0.0])

        # ------------------------------------------------------------------
        # 3. Exact 6-Node Footprint from SLIDE-07 (Shifted Left at x = -1.85)
        # ------------------------------------------------------------------
        pos_d     = np.array([-3.80,  1.88, 0.0])
        pos_k     = np.array([-5.50, -0.25, 0.0])
        pos_tau   = np.array([-3.80, -2.38, 0.0])
        pos_ratio = np.array([ 0.10, -2.38, 0.0])
        pos_dlf   = np.array([ 1.80, -0.25, 0.0])
        pos_sigma = np.array([ 0.10,  1.88, 0.0])

        badge_d = make_badge(r"d", AMBER, width=1.80, height=0.95, font_size=48).move_to(pos_d)
        badge_k = make_badge(r"k \propto d^3", CYAN, width=2.25, height=0.98, font_size=38).move_to(pos_k)
        badge_tau = make_badge(
            r"\tau_n = 2\pi\sqrt{\frac{m_{\text{eq}}}{k}}",
            CYAN, width=3.15, height=1.18, font_size=34,
        ).move_to(pos_tau)
        badge_ratio = make_badge(
            r"\frac{t_0}{\tau_n}",
            CYAN, width=1.90, height=1.18, font_size=40,
        ).move_to(pos_ratio)

        # Blocked barrier DLF = ? (Stop 0)
        dlf_glow = RoundedRectangle(
            corner_radius=0.20,
            width=2.60,
            height=1.08,
            color=CORAL,
            stroke_width=12.0,
            stroke_opacity=0.26,
            fill_opacity=0.0,
        ).move_to(pos_dlf)

        badge_dlf_unknown = make_badge(
            r"\mathbf{DLF} = \mathbf{?}",
            CORAL,
            width=2.60,
            height=1.08,
            font_size=42,
            tex_color=TEXT_WHITE,
        ).move_to(pos_dlf)
        badge_dlf_unknown[0].set_stroke(width=3.2)

        # Unlocked DLF(t0/tau_n) (Stop 1)
        badge_dlf_known = make_badge(
            r"\mathbf{DLF}\!\left(\frac{t_0}{\tau_n}\right)",
            CORAL,
            width=2.60,
            height=1.14,
            font_size=38,
        ).move_to(pos_dlf)
        badge_dlf_known[0].set_stroke(width=3.0)

        # Upper stress node (matching SLIDE-07)
        rect_sigma = RoundedRectangle(
            corner_radius=0.16,
            width=3.25,
            height=1.18,
            color=AMBER,
            stroke_width=2.6,
            fill_color=ManimColor(BG_DARK),
            fill_opacity=0.94,
        ).move_to(pos_sigma)
        tex_sigma = MathTex(
            r"\sigma_{\max}", r"=", r"\frac{6\,F_{\text{dyn}}\,l}{b\,d^2}",
            font_size=34,
        ).move_to(pos_sigma)
        tex_sigma[0].set_color(AMBER)
        tex_sigma[1].set_color(TEXT_WHITE)
        tex_sigma[2].set_color(TEXT_OFFWH)
        tex_sigma[2][1:5].set_color(CORAL)
        badge_sigma = VGroup(rect_sigma, tex_sigma)

        # ------------------------------------------------------------------
        # 4. Exact Perimeter Arrows (from SLIDE-07)
        # ------------------------------------------------------------------
        arrow_0 = connect_curved(
            badge_d[0].get_corner(DOWN + LEFT) + RIGHT * 0.25,
            badge_k[0].get_top(),
            angle=TAU / 18,
            color=AMBER,
        )
        arrow_1 = connect_curved(
            badge_k[0].get_bottom(),
            badge_tau[0].get_corner(UP + LEFT) + RIGHT * 0.35,
            angle=TAU / 18,
            color=CYAN,
        )
        arrow_2 = connect_straight(
            badge_tau[0].get_right(),
            badge_ratio[0].get_left(),
            color=CYAN,
        )
        arrow_3 = connect_curved(
            badge_ratio[0].get_corner(UP + RIGHT) + LEFT * 0.30,
            badge_dlf_unknown[0].get_bottom(),
            angle=TAU / 18,
            color=CYAN,
        )
        arrow_4 = connect_curved(
            badge_dlf_unknown[0].get_top(),
            badge_sigma[0].get_corner(DOWN + RIGHT) + LEFT * 0.35,
            angle=TAU / 18,
            color=CORAL,
        )
        arrow_5 = connect_straight(
            badge_sigma[0].get_left(),
            badge_d[0].get_right(),
            color=AMBER,
        )

        # Symbolic F_dyn equation beside arrow_4 (zero numbers)
        fdyn_tag = MathTex(
            r"F_{\text{dyn}} = \text{DLF}\,m_{\text{eq}}\,a_{\max}",
            font_size=34,
            color=CORAL,
        ).next_to(arrow_4.point_from_proportion(0.65), RIGHT, buff=0.22)

        # Dim upper return path during Stop 0 & Stop 1
        def set_arrow_opacity(arr, op):
            arr.set_stroke(opacity=op)
            if hasattr(arr, "tip"):
                arr.tip.set_fill(opacity=op)
                arr.tip.set_stroke(opacity=op)

        badge_sigma[0].set_stroke(opacity=0.35).set_fill(opacity=0.45)
        badge_sigma[1].set_opacity(0.35)
        set_arrow_opacity(arrow_4, 0.35)
        set_arrow_opacity(arrow_5, 0.35)

        # ------------------------------------------------------------------
        # 5. Stop 1: Clean Borderless Half-Sine SRS Curve on Right Half
        # ------------------------------------------------------------------
        srs_axes = Axes(
            x_range=[0.0, 3.0, 1.0],
            y_range=[0.0, 2.0, 1.0],
            x_length=2.35,
            y_length=1.45,
            axis_config={
                "color": SLATE,
                "stroke_width": 2.4,
                "include_ticks": False,
                "include_tip": True,
                "tip_width": 0.12,
                "tip_height": 0.12,
            },
        )
        srs_axes.shift([4.25 - srs_axes.c2p(0.0, 0.0)[0], -1.65 - srs_axes.c2p(0.0, 0.0)[1], 0.0])

        srs_base_1 = DashedLine(
            srs_axes.c2p(0.0, 1.0), srs_axes.c2p(2.85, 1.0),
            color=DIM, stroke_width=1.4, dash_length=0.07,
        )
        srs_lbl_x = MathTex(r"t_0/\tau_n", font_size=34, color=SLATE).next_to(
            srs_axes.c2p(3.0, 0.0), DOWN, buff=0.14
        ).align_to(srs_axes.c2p(3.0, 0.0), RIGHT)
        srs_lbl_y = MathTex(r"\mathbf{DLF}", font_size=34, color=CORAL).next_to(
            srs_axes.c2p(0.0, 2.0), UP, buff=0.12
        )
        srs_title = Tex(r"\textbf{Half-Sine SRS}", font_size=34, color=CORAL).move_to(
            [5.40, -2.65, 0.0]
        )

        t_dom = np.unique(np.concatenate([
            np.linspace(0.02, 0.50, 40),
            np.linspace(0.50, 2.85, 120),
        ]))
        srs_curve = (
            VMobject()
            .set_points_as_corners([srs_axes.c2p(t, exact_half_sine_dlf(t)) for t in t_dom])
            .set_color(CORAL)
            .set_stroke(width=4.0, opacity=1.0)
            .set_fill(opacity=0.0)
        )

        # Clean UT_BLUE unlock arrow from SRS plot -> DLF node
        arrow_srs_unlock = Arrow(
            start=[4.10, -0.55, 0.0],
            end=badge_dlf_known[0].get_right(),
            buff=0.14,
            color=UT_BLUE,
            stroke_width=3.8,
            tip_length=0.20,
        )

        # ------------------------------------------------------------------
        # 6. Stop 2: Clean Center Symbolic Condition (Zero Boxes, Zero Numbers)
        # ------------------------------------------------------------------
        center_iterate = Tex(
            r"\textbf{Iterate}\;$d$", font_size=38, color=AMBER
        ).move_to([-1.85, 0.18, 0.0])

        center_cond = MathTex(
            r"\sigma_{\max} \le \sigma_{\text{allow}}",
            font_size=46,
            color=GREEN_PASS,
        ).move_to([-1.85, -0.58, 0.0])

        loop_arrows = [arrow_0, arrow_1, arrow_2, arrow_3, arrow_4, arrow_5]

        # ==================================================================
        # 7. CALM 3-STOP CHOREOGRAPHY (Cuepoints: 3.8, 9.2, 14.8)
        # ==================================================================

        # --- STOP 0: Recall Blocked SLIDE-07 Loop (0.0s -> 3.8s) ---
        self.play(FadeIn(title, shift=DOWN * 0.12), run_time=0.6)
        self.play(
            FadeIn(
                badge_d, badge_k, badge_tau, badge_ratio, badge_sigma,
                arrow_0, arrow_1, arrow_2, arrow_3, arrow_4, arrow_5,
                badge_dlf_unknown, dlf_glow,
            ),
            run_time=1.4,
        )
        self.play(
            ShowPassingFlash(make_flash_arc(arrow_3, CORAL, 6.0), time_width=0.60),
            dlf_glow.animate.set_stroke(opacity=0.45),
            run_time=0.9,
        )
        self.wait(0.9)  # Exact Cuepoint 0 = 3.80s

        # --- STOP 1: Half-Sine SRS Unlocks DLF(t0/tau_n) & F_dyn (3.8s -> 9.2s) ---
        self.play(
            Create(srs_axes),
            FadeIn(srs_base_1, srs_lbl_x, srs_lbl_y, srs_title),
            Create(srs_curve),
            run_time=1.6,
        )
        self.play(
            GrowArrow(arrow_srs_unlock),
            FadeOut(dlf_glow),
            ReplacementTransform(badge_dlf_unknown[0], badge_dlf_known[0]),
            ReplacementTransform(badge_dlf_unknown[1], badge_dlf_known[1]),
            run_time=1.2,
        )
        def wake_arrow(arr, col=None):
            def _fn(m):
                if col is not None:
                    m.set_color(col)
                m.set_stroke(opacity=1.0)
                if hasattr(m, "tip"):
                    if col is not None:
                        m.tip.set_fill(col, opacity=1.0)
                        m.tip.set_stroke(col, opacity=1.0)
                    else:
                        m.tip.set_fill(opacity=1.0)
                        m.tip.set_stroke(opacity=1.0)
                return m
            return ApplyFunction(_fn, arr)

        self.play(
            wake_arrow(arrow_4),
            FadeIn(fdyn_tag, shift=RIGHT * 0.10),
            run_time=1.2,
        )
        self.wait(1.4)  # Exact Cuepoint 1 = 9.20s

        # --- STOP 2: Close Loop & Smooth Perimeter Trace (9.2s -> 14.8s) ---
        self.play(
            badge_sigma[0].animate.set_stroke(opacity=1.0).set_fill(opacity=0.94),
            badge_sigma[1].animate.set_opacity(1.0),
            wake_arrow(arrow_5, GREEN_PASS),
            FadeIn(center_iterate, shift=UP * 0.08),
            Write(center_cond),
            run_time=1.6,
        )
        self.play(
            LaggedStart(
                *[ShowPassingFlash(make_flash_arc(a, GREEN_PASS, 6.0), time_width=0.55) for a in loop_arrows],
                lag_ratio=0.72,
            ),
            run_time=2.8,
        )
        self.wait(1.2)  # Exact Cuepoint 2 = 14.80s

        # --- Settling buffer (14.8s -> 15.6s) ---
        self.wait(0.8)
