"""
SLIDE-07: CircularDilemmaScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 1 (Physical Foundations & Modeling — Hand-Off to Person 2)
Allocated Time: 12:00 – 15:00 (180 s)

3Blue1Brown Fullscreen Aesthetic:
  - 100% borderless, pure dark canvas (#000000)
  - Strict AGENTS.md palette (#FFB703 Amber, #58C4DD Cyan, #FF644E Shock-Red, #0097F1 UT Blue)
  - Spacious widescreen 16:9 cycle, 65-inch TV legible typography (>= 34–58pt), zero text/arrow overlaps
  - Under 10 English words total on canvas ("The Circular Dilemma", "Thickness", "Requires SRS Theory" = 7 words)
  - Step 0 (0.0s - 3.0s): Title & center-stage design variable d
  - Step 1 (3.0s - 7.5s): Sequential causal cycle build + arrow-path energy pulse (zero text occlusion)
  - Step 2 (7.5s - 13.0s): Cycle shifts smoothly left, DLF morphs to DLF = ? barrier, UT-Blue breakout to SRS Theory
"""

from manim import *
import numpy as np


def make_badge(tex_str, border_color, width, height, font_size=36, fill_color="#0B1120", tex_color=None):
    """Creates a spacious, clean rounded badge with centered MathTex."""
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


class CircularDilemmaScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        AMBER      = ManimColor("#FFB703")   # Design parameter d & stress target
        CYAN       = ManimColor("#58C4DD")   # Stiffness k, period tau_n, ratio t0/tau_n
        CORAL      = ManimColor("#FF644E")   # DLF, F_dyn, and unknown barrier DLF = ?
        UT_BLUE    = ManimColor("#0097F1")   # SRS Theory breakout resolution
        TEXT_WHITE = ManimColor("#FFFFFF")
        TEXT_OFFWH = ManimColor("#ECEFF4")
        SLATE      = ManimColor("#B0B8C4")
        BG_DARK    = "#0B1120"

        # ------------------------------------------------------------------
        # 2. Minimal Floating Title (3 words, no banner, no rule)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{The Circular Dilemma}",
            font_size=42,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.38, 0.0])

        # ------------------------------------------------------------------
        # 3. Step 0 Center-Stage Design Parameter d
        # ------------------------------------------------------------------
        d_center_box = RoundedRectangle(
            corner_radius=0.18,
            width=2.55,
            height=1.50,
            color=AMBER,
            stroke_width=2.8,
            fill_color=ManimColor(BG_DARK),
            fill_opacity=0.94,
        ).move_to([0.0, -0.15, 0.0])

        d_center_tex = MathTex(r"d", font_size=58, color=AMBER).move_to([0.0, 0.08, 0.0])
        d_center_sub = Tex(r"Thickness", font_size=30, color=SLATE).move_to([0.0, -0.50, 0.0])
        d_center_group = VGroup(d_center_box, d_center_tex, d_center_sub)

        # ------------------------------------------------------------------
        # 4. Spacious Widescreen 6-Node Loop Geometry (Symmetric at x = 0)
        # ------------------------------------------------------------------
        pos_d     = np.array([-1.95,  1.88, 0.0])
        pos_k     = np.array([-3.65, -0.25, 0.0])
        pos_tau   = np.array([-1.95, -2.38, 0.0])
        pos_ratio = np.array([ 1.95, -2.38, 0.0])
        pos_dlf   = np.array([ 3.65, -0.25, 0.0])
        pos_sigma = np.array([ 1.95,  1.88, 0.0])

        badge_d = make_badge(r"d", AMBER, width=1.80, height=0.95, font_size=48).move_to(pos_d)
        badge_k = make_badge(r"k \propto d^3", CYAN, width=2.25, height=0.98, font_size=38).move_to(pos_k)
        badge_tau = make_badge(
            r"\tau_n = 2\pi\sqrt{\frac{m_{\text{eq}}}{k}}",
            CYAN, width=3.15, height=1.18, font_size=34
        ).move_to(pos_tau)
        badge_ratio = make_badge(
            r"\frac{t_0}{\tau_n}",
            CYAN, width=1.90, height=1.18, font_size=40
        ).move_to(pos_ratio)
        badge_dlf = make_badge(
            r"\mathbf{DLF}",
            CORAL, width=2.10, height=0.98, font_size=42
        ).move_to(pos_dlf)

        # Color-coded sigma_max badge linking F_dyn (CORAL) -> DLF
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
        tex_sigma[2][1:5].set_color(CORAL)  # F_dyn highlighted in CORAL matching DLF
        badge_sigma = VGroup(rect_sigma, tex_sigma)

        # ------------------------------------------------------------------
        # 5. Exact Perimeter-Trimmed Connecting Arrows (Zero Overlap)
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
            badge_dlf[0].get_bottom(),
            angle=TAU / 18,
            color=CYAN,
        )
        arrow_4 = connect_curved(
            badge_dlf[0].get_top(),
            badge_sigma[0].get_corner(DOWN + RIGHT) + LEFT * 0.35,
            angle=TAU / 18,
            color=CORAL,
        )
        arrow_5 = connect_straight(
            badge_sigma[0].get_left(),
            badge_d[0].get_right(),
            color=AMBER,
        )

        fdyn_tag = MathTex(
            r"F_{\text{dyn}} \propto \text{DLF}",
            font_size=28,
            color=CORAL,
        ).next_to(arrow_4.point_from_proportion(0.45), RIGHT, buff=0.20)

        arrows = [arrow_0, arrow_1, arrow_2, arrow_3, arrow_4, arrow_5]

        # ------------------------------------------------------------------
        # 6. Step 2 Shift, DLF = ? Barrier & UT-Blue SRS Breakout
        # ------------------------------------------------------------------
        shift_vec = LEFT * 1.85
        dlf_shifted_pos = pos_dlf + shift_vec  # [1.80, -0.25, 0] -> right edge +3.05

        dlf_glow = RoundedRectangle(
            corner_radius=0.20,
            width=2.50,
            height=1.08,
            color=CORAL,
            stroke_width=12.0,
            stroke_opacity=0.24,
            fill_opacity=0.0,
        ).move_to(dlf_shifted_pos)

        badge_dlf_unknown = make_badge(
            r"\mathbf{DLF} = \mathbf{?}",
            CORAL,
            width=2.50,
            height=1.08,
            font_size=42,
            tex_color=TEXT_WHITE,
        ).move_to(dlf_shifted_pos)
        badge_dlf_unknown[0].set_stroke(width=3.2)

        # UT-Blue breakout card cleanly separated on right half (left edge = +3.95, 0.90 gap)
        srs_card_pos = np.array([5.25, -0.25, 0.0])
        srs_rect = RoundedRectangle(
            corner_radius=0.16,
            width=2.60,
            height=1.22,
            color=UT_BLUE,
            stroke_width=2.8,
            fill_color=ManimColor("#091A2E"),
            fill_opacity=0.95,
        ).move_to(srs_card_pos)
        srs_text = Tex(
            r"\textbf{Requires}\\\textbf{SRS Theory}",
            font_size=34,
            color=TEXT_WHITE,
        ).move_to(srs_card_pos)
        srs_card = VGroup(srs_rect, srs_text)

        arrow_srs = Arrow(
            start=badge_dlf_unknown[0].get_right(),
            end=srs_rect.get_left(),
            buff=0.14,
            color=UT_BLUE,
            stroke_width=4.0,
            tip_length=0.22,
        )

        # ==================================================================
        # TIMELINE CHOREOGRAPHY & EXACT CUEPOINTS (3.0, 7.5, 13.0)
        # ==================================================================

        # --- STEP 0: Title & Design Variable d (0.0s - 3.0s) ---
        self.play(FadeIn(title, shift=DOWN * 0.15), run_time=0.50)
        self.play(FadeIn(d_center_group, scale=0.88), run_time=0.60)
        self.play(d_center_group.animate.scale(1.07), run_time=0.35)
        self.play(d_center_group.animate.scale(1.0 / 1.07), run_time=0.35)
        self.wait(1.20)  # Exact Cuepoint 0 = 3.00s

        # --- STEP 1: Causal Cycle Build & Arrow-Path Pulse (3.0s - 7.5s) ---
        self.play(FadeOut(d_center_sub), run_time=0.30)
        self.play(
            ReplacementTransform(d_center_box, badge_d[0]),
            ReplacementTransform(d_center_tex, badge_d[1]),
            run_time=0.65,
        )

        self.play(
            LaggedStart(
                Create(arrow_0),
                FadeIn(badge_k, scale=0.90),
                Create(arrow_1),
                FadeIn(badge_tau, scale=0.90),
                Create(arrow_2),
                FadeIn(badge_ratio, scale=0.90),
                Create(arrow_3),
                FadeIn(badge_dlf, scale=0.90),
                AnimationGroup(Create(arrow_4), FadeIn(fdyn_tag, shift=RIGHT * 0.10)),
                FadeIn(badge_sigma, scale=0.90),
                Create(arrow_5),
                lag_ratio=0.16,
            ),
            run_time=1.85,
        )

        # Fill-free directional flash strictly along arrow shafts
        self.play(
            LaggedStart(
                *[ShowPassingFlash(make_flash_arc(a, AMBER, 6.0), time_width=0.50) for a in arrows],
                lag_ratio=0.32,
            ),
            run_time=1.30,
        )
        self.wait(0.40)  # Exact Cuepoint 1 = 7.50s

        # --- STEP 2: Shift Left, DLF = ? Roadblock & SRS Breakout (7.5s - 13.0s) ---
        self.play(
            LaggedStart(
                *[ShowPassingFlash(make_flash_arc(a, CORAL, 6.5), time_width=0.50) for a in arrows[:4]],
                lag_ratio=0.30,
            ),
            run_time=0.95,
        )

        # Non-overlapping shift + opacity fade (preserve CurvedArrow fill_opacity=0.0 & glued tips!)
        def make_shift_dim_arrow_fn(vec, op):
            def _fn(m):
                m.shift(vec)
                m.set_stroke(opacity=op)
                if hasattr(m, "tip"):
                    m.tip.set_fill(opacity=op)
                    m.tip.set_stroke(opacity=op)
                return m
            return _fn

        bg_badges = [badge_d, badge_k, badge_tau, badge_ratio, badge_sigma]
        dim_anims = [
            badge_dlf.animate.shift(shift_vec),
            fdyn_tag.animate.shift(shift_vec).set_opacity(0.40),
        ]
        for b in bg_badges:
            dim_anims.append(b[0].animate.shift(shift_vec).set_stroke(opacity=0.40).set_fill(opacity=0.50))
            dim_anims.append(b[1].animate.shift(shift_vec).set_opacity(0.40))
        for a in arrows:
            dim_anims.append(ApplyFunction(make_shift_dim_arrow_fn(shift_vec, 0.40), a))

        self.play(*dim_anims, run_time=0.80)
        self.play(
            ReplacementTransform(badge_dlf[0], badge_dlf_unknown[0]),
            ReplacementTransform(badge_dlf[1], badge_dlf_unknown[1]),
            FadeIn(dlf_glow, scale=1.06),
            run_time=0.55,
        )

        # UT-Blue breakout arrow and SRS Theory resolution card
        self.play(
            GrowArrow(arrow_srs),
            FadeIn(srs_card, shift=RIGHT * 0.18),
            run_time=1.30,
        )
        self.wait(1.90)  # Exact Cuepoint 2 = 13.00s
