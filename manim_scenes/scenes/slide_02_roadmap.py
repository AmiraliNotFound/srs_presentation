"""
SLIDE-02: RoadmapOverviewScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 1 (A. Navidi)

Dedicated Slide 2: Minimalist 3-speaker curricular overview with sequential
Spacebar-driven card highlighting:
  - Cuepoint 0 (3.6s): Header & all 3 speaker cards enter (no dot before PART 1);
    Card 1 (A. Navidi) lights up cleanly.
  - Cuepoint 1 (5.2s): Card 1 dims, Card 2 (S. Asadi) lights up.
  - Cuepoint 2 (6.8s): Card 2 dims, Card 3 (S. Sharifi) lights up.
"""

from manim import *


class RoadmapOverviewScene(Scene):
    def construct(self):
        # ------------------------------------------------------------------
        # 1. Canvas & Color Palette Invariants (Pure Black & UT Blue)
        # ------------------------------------------------------------------
        self.camera.background_color = ManimColor("#000000")

        TEHRAN_BLUE = ManimColor("#0097F1")   # Part 1: A. Navidi
        PART2_PURP  = ManimColor("#818CF8")   # Part 2: S. Asadi
        PART3_TEAL  = ManimColor("#2DD4BF")   # Part 3: S. Sharifi
        TEXT_WHITE  = ManimColor("#FFFFFF")
        TEXT_MUTED  = ManimColor("#94A3B8")
        CARD_BG     = ManimColor("#080D1A")
        CARD_BG_LIT = ManimColor("#0D1528")
        BORDER_DIM  = ManimColor("#1E293B")
        BORDER_MID  = ManimColor("#334155")

        # ------------------------------------------------------------------
        # 2. Header & Title (Centered at top)
        # ------------------------------------------------------------------
        header_tag = Tex(
            r"\textsc{Presentation Architecture}",
            font_size=22,
            color=TEHRAN_BLUE,
        ).move_to([0, 3.12, 0])

        main_title = Tex(
            r"\textbf{Three-Act Curricular Roadmap}",
            font_size=40,
            color=TEXT_WHITE,
        ).next_to(header_tag, DOWN, buff=0.16)

        header_rule = Line(
            start=LEFT * 5.2,
            end=RIGHT * 5.2,
            color=TEHRAN_BLUE,
            stroke_width=1.6,
        ).next_to(main_title, DOWN, buff=0.20)

        # ------------------------------------------------------------------
        # 3. Centered 3-Speaker Progression Cards (Names inside, no dot)
        # ------------------------------------------------------------------
        card_y = -0.72
        card_w = 4.10
        card_h = 2.85

        def make_roadmap_card(part_num, speaker_name, title_lines, color):
            box = RoundedRectangle(
                width=card_w,
                height=card_h,
                corner_radius=0.18,
                stroke_color=BORDER_DIM,
                stroke_width=1.4,
                fill_color=CARD_BG,
                fill_opacity=0.95,
            )

            badge_str = rf"\textbf{{PART {part_num}}} \quad $\bullet$ \quad \textsc{{{speaker_name}}}"
            badge = Tex(badge_str, font_size=22, color=color)
            badge.set_fill(opacity=0.60)

            card_line = Line(
                start=LEFT * 1.5,
                end=RIGHT * 1.5,
                color=BORDER_DIM,
                stroke_width=1.1,
            )

            title = Tex(
                rf"\textbf{{{title_lines}}}",
                font_size=28,
                color=TEXT_WHITE,
            )
            title.set_fill(opacity=0.55)

            text_content = VGroup(badge, card_line, title).arrange(DOWN, buff=0.26)
            text_content.move_to(box.get_center())

            card = VGroup(box, badge, card_line, title)
            card.accent_color = color
            return card

        def card_light_up_anims(card):
            box, badge, card_line, title = card
            c = card.accent_color
            return [
                box.animate.set_stroke(color=c, width=3.2).set_fill(color=CARD_BG_LIT, opacity=0.98),
                card_line.animate.set_color(c).set_stroke(width=1.5),
                badge.animate.set_fill(opacity=1.0),
                title.animate.set_fill(opacity=1.0),
            ]

        def card_dim_anims(card):
            box, badge, card_line, title = card
            return [
                box.animate.set_stroke(color=BORDER_DIM, width=1.4).set_fill(color=CARD_BG, opacity=0.95),
                card_line.animate.set_color(BORDER_DIM).set_stroke(width=1.1),
                badge.animate.set_fill(opacity=0.55),
                title.animate.set_fill(opacity=0.45),
            ]

        card1 = make_roadmap_card(
            1, "A. Navidi",
            r"Physical Intuition \\ \& SDOF Modeling",
            TEHRAN_BLUE,
        ).move_to([-4.55, card_y, 0])

        card2 = make_roadmap_card(
            2, "S. Asadi",
            r"Mathematical Rigor \\ \& SRS Theory",
            PART2_PURP,
        ).move_to([0.0, card_y, 0])

        card3 = make_roadmap_card(
            3, "S. Sharifi",
            r"Case Studies \\ \& Isolator Sizing",
            PART3_TEAL,
        ).move_to([4.55, card_y, 0])

        chev1 = Arrow(
            start=[-2.38, card_y, 0],
            end=[-2.14, card_y, 0],
            color=BORDER_MID,
            stroke_width=2.8,
            tip_length=0.13,
        )
        chev2 = Arrow(
            start=[2.14, card_y, 0],
            end=[2.38, card_y, 0],
            color=BORDER_MID,
            stroke_width=2.8,
            tip_length=0.13,
        )

        # ------------------------------------------------------------------
        # 4. Frame-Accurate Step Choreography (Cuepoints: 3.6, 5.2, 6.8)
        # ------------------------------------------------------------------
        # Segment 0 (0.0s -> 4.0s): Reveal all, light up Card 1 -> Pause at 3.6s
        self.play(
            FadeIn(header_tag, shift=DOWN * 0.2),
            Write(main_title),
            GrowFromCenter(header_rule),
            run_time=1.1,
        )
        self.wait(0.2)

        self.play(
            LaggedStart(
                FadeIn(card1, shift=UP * 0.35),
                GrowArrow(chev1),
                FadeIn(card2, shift=UP * 0.35),
                GrowArrow(chev2),
                FadeIn(card3, shift=UP * 0.35),
                lag_ratio=0.18,
            ),
            run_time=1.3,
        )

        self.play(*card_light_up_anims(card1), run_time=0.6)
        self.wait(0.8)  # Cumulative: 4.0s (Cuepoint 0 = 3.6s)

        # Segment 1 (4.0s -> 5.6s): Dim Card 1, highlight Card 2 -> Pause at 5.2s
        self.play(
            *card_dim_anims(card1),
            *card_light_up_anims(card2),
            chev1.animate.set_color(PART2_PURP),
            run_time=0.8,
        )
        self.wait(0.8)  # Cumulative: 5.6s (Cuepoint 1 = 5.2s)

        # Segment 2 (5.6s -> 7.6s): Dim Card 2, highlight Card 3 -> Pause at 6.8s
        self.play(
            *card_dim_anims(card2),
            *card_light_up_anims(card3),
            chev1.animate.set_color(BORDER_MID),
            chev2.animate.set_color(PART3_TEAL),
            run_time=0.8,
        )
        self.wait(1.2)  # Cumulative: 7.6s (Cuepoint 2 = 6.8s, 0.8s tail padding)
