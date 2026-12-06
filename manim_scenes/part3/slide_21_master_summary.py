"""
SLIDE-21: MasterSummaryScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 3 (Design Resolution & Applications)
Allocated Time: 60 s

3Blue1Brown Fullscreen Aesthetic:
  - 100% borderless pure #000000 canvas (zero #0B0F19 placeholder cards, badges, or confetti)
  - <= 13 English words simultaneously on screen (Strict 10-Word Rule)
  - 65" TV readability: ALL equations and labels >= 34-44pt
  - Exact consistency across all 3 Case Studies (Case 2 aligned to zeta = 0 replacement spec:
    k < 365 kN/m, Sa = 0.26g < 1.0g, N_min = 0.74 mg > 0)
  - 5 Presenter-Paced Stops (Cuepoints: 3.4, 6.8, 10.2, 13.8, 18.2)
"""

from pathlib import Path
from manim import *
from manim.utils.rate_functions import ease_out_cubic, there_and_back

ASSETS_IMG_DIR = Path(__file__).resolve().parents[2] / "presentation" / "assets" / "images"


class MasterSummaryScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & AGENTS.md Color Palette Invariants
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        AMBER       = ManimColor("#FFB703")   # Case 1 (Cantilever bracket thickness d)
        CYAN        = ManimColor("#58C4DD")   # Case 2 (Crane stiffness ceiling k < 365)
        UT_BLUE     = ManimColor("#0097F1")   # Case 3 (Water tower) & Q&A frame
        GREEN_PASS  = ManimColor("#83C167")   # Pass / Certified Safe verdicts
        TEXT_WHITE  = ManimColor("#FFFFFF")   # Primary values & title
        SLATE       = ManimColor("#B0B8C4")   # Secondary text
        DEPT_MUTED  = ManimColor("#94A3B8")   # Department subtitle
        DIM         = ManimColor("#475569")   # Subtle column dividers

        # ------------------------------------------------------------------
        # 2. Floating Minimalist Title & Subtle Vertical Dividers (Rule 1)
        # ------------------------------------------------------------------
        title = Tex(
            r"\textbf{Master Synthesis}",
            font_size=44,
            color=TEXT_WHITE,
        ).move_to([0.0, 3.48, 0.0])

        div_l = DashedLine(
            [-2.35, 2.78, 0.0],
            [-2.35, -1.68, 0.0],
            color=DIM,
            stroke_width=1.6,
            stroke_opacity=0.45,
            dash_length=0.10,
        )
        div_r = DashedLine(
            [2.35, 2.78, 0.0],
            [2.35, -1.68, 0.0],
            color=DIM,
            stroke_width=1.6,
            stroke_opacity=0.45,
            dash_length=0.10,
        )

        x_cols = [-4.75, 0.00, 4.75]

        # ------------------------------------------------------------------
        # CASE 1: HELICOPTER DROP BRACKET (Cuepoint 0 = 3.4s)
        # ------------------------------------------------------------------
        x1 = x_cols[0]
        c1_title = Tex(r"\textbf{Case 1}", font_size=36, color=AMBER).move_to([x1, 2.48, 0.0])
        c1_r1 = MathTex(r"d = 0.60''", font_size=40, color=AMBER).move_to([x1, 1.56, 0.0])
        c1_r2 = MathTex(r"\mathbf{DLF} = 1.07", font_size=36, color=CYAN).move_to([x1, 0.72, 0.0])
        c1_r3 = MathTex(r"25.7 \le 26\text{ ksi}", font_size=34, color=TEXT_WHITE).move_to([x1, -0.10, 0.0])
        c1_pass = MathTex(r"\checkmark\;\textbf{Safe}", font_size=36, color=GREEN_PASS).move_to([x1, -1.06, 0.0])
        c1_box = SurroundingRectangle(
            c1_pass, color=GREEN_PASS, buff=0.18, corner_radius=0.12, stroke_width=2.6
        )
        case1_group = VGroup(c1_title, c1_r1, c1_r2, c1_r3, c1_pass, c1_box)

        # ------------------------------------------------------------------
        # CASE 2: OVERHEAD CRANE DERAILMENT (Cuepoint 1 = 6.8s)
        # ------------------------------------------------------------------
        x2 = x_cols[1]
        c2_title = Tex(r"\textbf{Case 2}", font_size=36, color=CYAN).move_to([x2, 2.48, 0.0])
        c2_r1 = MathTex(r"k < 365\text{ kN/m}", font_size=38, color=CYAN).move_to([x2, 1.56, 0.0])
        c2_r2 = MathTex(r"S_a = 0.26g < 1.0g", font_size=34, color=AMBER).move_to([x2, 0.72, 0.0])
        c2_r3 = MathTex(r"N_{\min} = 0.74\,mg > 0", font_size=34, color=TEXT_WHITE).move_to([x2, -0.10, 0.0])
        c2_pass = MathTex(r"\checkmark\;\textbf{Safe}", font_size=36, color=GREEN_PASS).move_to([x2, -1.06, 0.0])
        c2_box = SurroundingRectangle(
            c2_pass, color=GREEN_PASS, buff=0.18, corner_radius=0.12, stroke_width=2.6
        )
        case2_group = VGroup(c2_title, c2_r1, c2_r2, c2_r3, c2_pass, c2_box)

        # ------------------------------------------------------------------
        # CASE 3: MUNICIPAL WATER TOWER BLAST (Cuepoint 2 = 10.2s)
        # ------------------------------------------------------------------
        x3 = x_cols[2]
        c3_title = Tex(r"\textbf{Case 3}", font_size=36, color=UT_BLUE).move_to([x3, 2.48, 0.0])
        c3_r1 = MathTex(r"\beta = 0.9031", font_size=40, color=UT_BLUE).move_to([x3, 1.56, 0.0])
        c3_r2 = MathTex(r"\mathbf{DLF} = 1.76", font_size=36, color=CYAN).move_to([x3, 0.72, 0.0])
        c3_r3 = MathTex(r"8.31 \le 12.0\text{ MPa}", font_size=34, color=TEXT_WHITE).move_to([x3, -0.10, 0.0])
        c3_pass = MathTex(r"\checkmark\;\mathbf{FS} = 1.44", font_size=36, color=GREEN_PASS).move_to([x3, -1.06, 0.0])
        c3_box = SurroundingRectangle(
            c3_pass, color=GREEN_PASS, buff=0.18, corner_radius=0.12, stroke_width=2.6
        )
        case3_group = VGroup(c3_title, c3_r1, c3_r2, c3_r3, c3_pass, c3_box)

        # ------------------------------------------------------------------
        # CUEPOINT 3: CLEAN BORDERLESS Q&A FOOTER (10.2s -> 13.8s)
        # ------------------------------------------------------------------
        qa_tex = Tex(
            r"\textbf{Open for Questions}",
            font_size=42,
            color=TEXT_WHITE,
        ).move_to([0.0, -2.76, 0.0])
        qa_frame = SurroundingRectangle(
            qa_tex, color=UT_BLUE, buff=0.25, corner_radius=0.14, stroke_width=2.8
        )
        qa_group = VGroup(qa_tex, qa_frame)

        # ------------------------------------------------------------------
        # CUEPOINT 4: CLOSING THANK-YOU CARD WITH BLUE LOGOS (13.8s -> 18.2s)
        # ------------------------------------------------------------------
        logo_ut = ImageMobject(str(ASSETS_IMG_DIR / "logo_ut_blue.png"))
        logo_ut.set_height(1.16)
        logo_ut.move_to([-0.92, 2.02, 0.0])

        logo_eng = ImageMobject(str(ASSETS_IMG_DIR / "logo_eng_blue.png"))
        logo_eng.set_height(1.16)
        logo_eng.move_to([1.06, 2.02, 0.0])

        logo_sep = Line(
            [0.0, 1.50, 0.0],
            [0.0, 2.54, 0.0],
            color=DIM,
            stroke_width=1.6,
            stroke_opacity=0.65,
        )

        thanks_title = Tex(
            r"\textbf{Thank You for Your Attention}",
            font_size=56,
            color=TEXT_WHITE,
        ).move_to([0.0, 0.42, 0.0])

        thanks_rule = Line(
            LEFT * 4.4,
            RIGHT * 4.4,
            color=UT_BLUE,
            stroke_width=2.0,
        ).next_to(thanks_title, DOWN, buff=0.34)

        ut_closing = Tex(
            r"\textsc{University of Tehran}",
            font_size=34,
            color=UT_BLUE,
        ).next_to(thanks_rule, DOWN, buff=0.38)

        dept_closing = Tex(
            r"Department of Mechanical Engineering \quad $\bullet$ \quad Mechanical Vibrations",
            font_size=22,
            color=DEPT_MUTED,
        ).next_to(ut_closing, DOWN, buff=0.16)

        # ==================================================================
        # 3. TIMELINE & EXACT PRESENTER CUEPOINTS (3.4, 6.8, 10.2, 13.8)
        # ==================================================================
        # --- CUEPOINT 0 (0.0s -> 3.4s): Title, Dividers & Case 1 ---
        self.play(
            FadeIn(title, shift=DOWN * 0.12),
            FadeIn(div_l, div_r),
            run_time=0.8,
        )
        self.play(
            FadeIn(c1_title),
            Write(c1_r1),
            Write(c1_r2),
            Write(c1_r3),
            run_time=1.3,
            rate_func=ease_out_cubic,
        )
        self.play(
            FadeIn(c1_pass),
            Create(c1_box),
            run_time=0.7,
        )
        self.wait(0.6)  # Exact Cuepoint 0 = 3.4s

        # --- CUEPOINT 1 (3.4s -> 6.8s): Case 2 (Undamped Crane) ---
        self.play(
            FadeIn(c2_title),
            Write(c2_r1),
            Write(c2_r2),
            Write(c2_r3),
            run_time=1.8,
            rate_func=ease_out_cubic,
        )
        self.play(
            FadeIn(c2_pass),
            Create(c2_box),
            run_time=0.8,
        )
        self.wait(0.8)  # Exact Cuepoint 1 = 6.8s

        # --- CUEPOINT 2 (6.8s -> 10.2s): Case 3 (Water Tower) ---
        self.play(
            FadeIn(c3_title),
            Write(c3_r1),
            Write(c3_r2),
            Write(c3_r3),
            run_time=1.8,
            rate_func=ease_out_cubic,
        )
        self.play(
            FadeIn(c3_pass),
            Create(c3_box),
            run_time=0.8,
        )
        self.wait(0.8)  # Exact Cuepoint 2 = 10.2s

        # --- CUEPOINT 3 (10.2s -> 13.8s): Q&A Footer & Triad Pulse ---
        self.play(
            Write(qa_tex),
            Create(qa_frame),
            run_time=1.5,
            rate_func=ease_out_cubic,
        )
        self.play(
            qa_frame.animate.set_stroke(color=GREEN_PASS, width=3.2),
            c1_box.animate.set_stroke(width=3.6),
            c2_box.animate.set_stroke(width=3.6),
            c3_box.animate.set_stroke(width=3.6),
            rate_func=there_and_back,
            run_time=1.2,
        )
        self.wait(0.9)  # Exact Cuepoint 3 = 13.8s

        # --- CUEPOINT 4 (13.8s -> 18.2s): Clear Stage & Thank You Finale ---
        self.play(
            FadeOut(title),
            FadeOut(div_l),
            FadeOut(div_r),
            FadeOut(case1_group),
            FadeOut(case2_group),
            FadeOut(case3_group),
            FadeOut(qa_group),
            run_time=0.7,
        )
        self.play(
            FadeIn(logo_ut, shift=DOWN * 0.15),
            FadeIn(logo_eng, shift=DOWN * 0.15),
            Create(logo_sep),
            Write(thanks_title),
            GrowFromCenter(thanks_rule),
            run_time=1.8,
            rate_func=ease_out_cubic,
        )
        self.play(
            FadeIn(ut_closing, shift=UP * 0.12),
            FadeIn(dept_closing, shift=UP * 0.10),
            run_time=0.9,
            rate_func=ease_out_cubic,
        )
        self.wait(1.0)  # Exact Cuepoint 4 = 18.2s

        # Settling buffer (18.2s -> 18.9s)
        self.wait(0.7)
