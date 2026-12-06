"""
SLIDE-01: TitleCardSeg1, TitleCardSeg2, TitleCardScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 1 (Physical Intuition & Foundations)

Visual Choreography:
  - TitleCardSeg1: Signature 3b1b Write() stroke-draw-and-fill of
    "Shock Response Spectrum (SRS)" centered on pure #000000 canvas, followed by
    subtitle fade-in. Holds clean resting frame.
  - TitleCardSeg2: Seamless handoff from centered title resting frame -> title
    glides up while University of Tehran & Department of Mechanical Engineering
    header animates in at the top -> slow-motion elastic bouncy ball shock
    simulator on the left (fall -> coral compression -> rebound with decaying
    elastic ringdown) drives a label-free glowing waveform to the right.
  - TitleCardScene: Unified continuous sequence of both segments.
"""

from manim import *
import numpy as np
from pathlib import Path

ASSETS_IMG_DIR = Path(__file__).resolve().parents[2] / "presentation" / "assets" / "images"


BG_BLACK   = ManimColor("#000000")
UT_BLUE    = ManimColor("#0097F1")
CYAN       = ManimColor("#58C4DD")
SHOCK_RED  = ManimColor("#FF644E")
AMBER      = ManimColor("#FFB703")
TEXT_WHITE = ManimColor("#FFFFFF")
TEXT_MUTED = ManimColor("#B0B8C4")
DEPT_MUTED = ManimColor("#94A3B8")
FLOOR_COL  = ManimColor("#475569")
BASE_DIM   = ManimColor("#1E293B")


def make_title_group():
    """Creates the canonical title + subtitle VGroup shared between Seg1 and Seg2."""
    main_title = Tex(
        r"\textbf{Shock Response Spectrum (SRS)}",
        font_size=52,
        color=TEXT_WHITE,
    )
    subtitle = Tex(
        r"Transient Shock Dynamics, SDOF Foundations \& Base Isolation Design",
        font_size=26,
        color=TEXT_MUTED,
    )
    return VGroup(main_title, subtitle).arrange(DOWN, buff=0.22).move_to(ORIGIN), main_title, subtitle


def make_top_institution_header():
    """Creates the University of Tehran, Department, Prof. name & flanking logos top ribbon."""
    univ_header = Tex(
        r"\textsc{University of Tehran}",
        font_size=26,
        color=UT_BLUE,
    ).move_to([0, 3.55, 0])

    dept_header = Tex(
        r"Department of Mechanical Engineering \quad $\bullet$ \quad Mechanical Vibrations",
        font_size=19,
        color=DEPT_MUTED,
    ).next_to(univ_header, DOWN, buff=0.09)

    prof_header = Tex(
        r"Instructor: Prof.\ Yousofi Koma",
        font_size=19,
        color=TEXT_MUTED,
    ).next_to(dept_header, DOWN, buff=0.08)

    header_rule = Line(
        start=LEFT * 5.9,
        end=RIGHT * 5.9,
        color=UT_BLUE,
        stroke_width=1.5,
    ).next_to(prof_header, DOWN, buff=0.13)

    ribbon_mid_y = 0.5 * (univ_header.get_top()[1] + prof_header.get_bottom()[1]) + 0.03

    logo_ut = ImageMobject(str(ASSETS_IMG_DIR / "logo_ut_blue.png"))
    logo_ut.set_height(0.82)
    logo_ut.move_to([-5.32, ribbon_mid_y, 0])

    logo_eng = ImageMobject(str(ASSETS_IMG_DIR / "logo_eng_blue.png"))
    logo_eng.set_height(0.82)
    logo_eng.move_to([5.18, ribbon_mid_y, 0])

    return univ_header, dept_header, prof_header, header_rule, logo_ut, logo_eng


def eval_ball_physics(t):
    """
    Returns (y_center, semi_a, semi_b, stress_norm, wave_val)
    for slow-motion drop, elastic impact compression, and rebound ringdown:
      - Phase 0 (0.00 <= t < 0.70): Free fall from y_start (+0.45) to impact (-1.83)
      - Phase 1 (0.70 <= t <= 1.60): Elastic ground compression (half-sine squash)
      - Phase 2 (1.60 <  t <= 5.40): Upward parabolic rebound + C1-continuous
                                     decaying elastic squash/stretch ringdown
    """
    R = 0.52
    y_floor = -2.35
    y_contact = y_floor + R  # -1.83
    y_start = 0.45

    t_hit = 0.70
    t0 = 0.90
    t_off = t_hit + t0       # 1.60
    t_end = 5.40

    delta_b = 0.21           # max vertical compression radius reduction (52 -> 31)
    omega_ring = 8.4         # rad/s (~4.8 cycles during rebound)
    zeta_ring = 0.088        # smooth decaying ringdown

    # Match C1 vertical expansion rate at liftoff
    a_ring = (delta_b * np.pi / t0) / omega_ring

    if t < t_hit:
        u = max(0.0, t / t_hit)
        y_c = y_start - (y_start - y_contact) * (u * u)
        return y_c, R, R, 0.0, 0.0

    if t <= t_off:
        u = (t - t_hit) / t0
        squash = np.sin(np.pi * u)
        b = R - delta_b * squash
        a = (R * R) / b      # area-preserving horizontal stretch
        y_c = y_floor + b    # bottom remains flush on floor
        return y_c, a, b, squash, squash

    dt = min(t - t_off, t_end - t_off)
    dt_max = t_end - t_off

    # Smooth slow-motion gravity arc rising to apex near dt = 2.95s, hovering gently
    dt_apex = 2.95
    h_rebound = 1.90
    tau = dt / dt_apex
    y_c = y_contact + h_rebound * (2.0 * tau - tau * tau)

    # C1-continuous damped elastic ringdown of sphere (R - b > 0 = squash, < 0 = stretch)
    decay = np.exp(-zeta_ring * omega_ring * dt)
    tail = 1.0 - 0.65 * max(0.0, (dt - 0.75 * dt_max) / (0.25 * dt_max)) ** 2
    comp_air = -a_ring * decay * tail * np.sin(omega_ring * dt)
    b = R - comp_air
    a = (R * R) / b
    wave_val = comp_air / delta_b
    stress_norm = 0.25 * decay * abs(np.sin(omega_ring * dt))
    return y_c, a, b, stress_norm, wave_val


def play_ball_shock_simulator(scene):
    """
    Animates the minimal, completely label-free bouncy ball shock simulator:
      - Steady slate floor on left + faint baseline on right (floor stays slate).
      - Ball falls, compresses against floor (ball shifts to coral-red), and
        rebounds with visible elastic ringdown while drawing the impact pulse
        and residual shock wave continuously to the right.
    """
    ball_x = -4.35
    y_floor = -2.35

    x_wave_start = -2.65
    x_wave_end = 5.45
    y_wave_base = -1.52
    wave_amp = 1.70

    t_hit = 0.70
    t_off = 1.60
    t_end = 5.40

    floor_line = Line(
        [-5.60, y_floor, 0], [-3.10, y_floor, 0],
        color=FLOOR_COL, stroke_width=2.6,
    )
    wave_baseline = Line(
        [x_wave_start, y_wave_base, 0], [x_wave_end, y_wave_base, 0],
        color=BASE_DIM, stroke_width=1.5,
    )

    # Pre-sample full waveform trajectory for crisp smooth rendering
    n_pts = 480
    ts_grid = np.linspace(0.0, t_end, n_pts)
    xs_grid = x_wave_start + (ts_grid / t_end) * (x_wave_end - x_wave_start)
    ys_grid = np.zeros(n_pts)
    for idx, tv in enumerate(ts_grid):
        _, _, _, _, w_val = eval_ball_physics(tv)
        ys_grid[idx] = y_wave_base + wave_amp * w_val

    t_tracker = ValueTracker(0.0)

    def t_to_x(t_val):
        return x_wave_start + (t_val / t_end) * (x_wave_end - x_wave_start)

    def build_ball():
        t_now = t_tracker.get_value()
        y_c, a, b, stress, _ = eval_ball_physics(t_now)

        body_col = interpolate_color(CYAN, SHOCK_RED, min(1.0, stress * 1.15))
        outer = Ellipse(
            width=2.0 * a,
            height=2.0 * b,
            color=body_col,
            stroke_width=3.6,
            fill_color=body_col,
            fill_opacity=0.20 + 0.16 * stress,
        ).move_to([ball_x, y_c, 0])

        inner = Ellipse(
            width=0.78 * a,
            height=0.78 * b,
            color=interpolate_color(UT_BLUE, AMBER, stress),
            stroke_width=1.6,
            stroke_opacity=0.55,
            fill_opacity=0.0,
        ).move_to([ball_x, y_c, 0])

        return VGroup(outer, inner)

    def build_emitted_wave():
        t_now = t_tracker.get_value()
        _, _, _, _, w_now = eval_ball_physics(t_now)
        x_now = t_to_x(t_now)
        y_now = y_wave_base + wave_amp * w_now

        group = VGroup()

        # Segment 0: Pre-impact calm baseline (0 .. min(t_now, t_hit))
        if t_now > 0.02:
            x_calm_end = t_to_x(min(t_now, t_hit))
            group.add(
                Line(
                    [x_wave_start, y_wave_base, 0],
                    [x_calm_end, y_wave_base, 0],
                    color=FLOOR_COL,
                    stroke_width=2.4,
                )
            )

        # Segment 1: Coral-red impact pulse + translucent fill (t_hit .. min(t_now, t_off))
        if t_now > t_hit:
            t_p_end = min(t_now, t_off)
            mask = (ts_grid >= t_hit) & (ts_grid <= t_p_end)
            p_pts = [[xs_grid[i], ys_grid[i], 0] for i in np.where(mask)[0]]
            p_pts.insert(0, [t_to_x(t_hit), y_wave_base, 0])
            p_pts.append([t_to_x(t_p_end), y_wave_base + wave_amp * eval_ball_physics(t_p_end)[4], 0])

            if len(p_pts) >= 2:
                pulse_line = VMobject().set_points_as_corners(p_pts)
                pulse_line.set_color(SHOCK_RED).set_stroke(width=3.8)
                fill_pts = [[t_to_x(t_hit), y_wave_base, 0]] + p_pts + [[t_to_x(t_p_end), y_wave_base, 0]]
                pulse_fill = Polygon(
                    *fill_pts,
                    stroke_width=0,
                    fill_color=SHOCK_RED,
                    fill_opacity=0.16,
                )
                group.add(pulse_fill, pulse_line)

        # Segment 2: Cyan damped residual oscillations (t_off .. t_now)
        if t_now > t_off:
            mask = (ts_grid >= t_off) & (ts_grid <= t_now)
            r_pts = [[xs_grid[i], ys_grid[i], 0] for i in np.where(mask)[0]]
            r_pts.insert(0, [t_to_x(t_off), y_wave_base, 0])
            r_pts.append([x_now, y_now, 0])

            if len(r_pts) >= 2:
                res_line = VMobject().set_points_as_corners(r_pts)
                res_line.set_color(CYAN).set_stroke(width=3.4)
                group.add(res_line)

        # Active glowing tracer head while drawing
        if 0.02 < t_now < t_end - 0.03:
            dot_col = SHOCK_RED if (t_hit <= t_now <= t_off) else CYAN
            group.add(Dot([x_now, y_now, 0], radius=0.065, color=dot_col))

        return group

    init_ball = build_ball()
    live_ball = always_redraw(build_ball)
    live_wave = always_redraw(build_emitted_wave)

    scene.play(
        FadeIn(floor_line),
        FadeIn(wave_baseline),
        FadeIn(init_ball, shift=DOWN * 0.15),
        run_time=0.75,
    )

    scene.remove(init_ball)
    scene.add(live_ball, live_wave)
    scene.play(
        t_tracker.animate.set_value(t_end),
        run_time=4.8,
        rate_func=linear,
    )
    scene.wait(2.4)


class TitleCardSeg1(Scene):
    """
    Step 0: Center screen 3b1b Write() stroke-draw-and-fill of main title and subtitle.
    Holds resting frame for seamless transition into TitleCardSeg2.
    """

    def construct(self):
        self.camera.background_color = BG_BLACK
        _, main_title, subtitle = make_title_group()

        self.play(Write(main_title), run_time=1.8)
        self.play(FadeIn(subtitle, shift=UP * 0.20), run_time=0.9)
        self.wait(2.0)


class TitleCardSeg2(Scene):
    """
    Step 1: Seamless transition from centered title -> title glides up while
    University of Tehran & Department header enters at the top -> slow-motion
    bouncy ball shock simulator runs below.
    """

    def construct(self):
        self.camera.background_color = BG_BLACK
        title_group, _, _ = make_title_group()
        self.add(title_group)

        univ_header, dept_header, prof_header, header_rule, logo_ut, logo_eng = make_top_institution_header()

        self.play(
            title_group.animate.move_to([0, 1.88, 0]),
            FadeIn(univ_header, shift=DOWN * 0.25),
            FadeIn(dept_header, shift=DOWN * 0.20),
            FadeIn(prof_header, shift=DOWN * 0.15),
            GrowFromCenter(header_rule),
            FadeIn(logo_ut, shift=DOWN * 0.20),
            FadeIn(logo_eng, shift=DOWN * 0.20),
            run_time=1.2,
        )
        play_ball_shock_simulator(self)


class TitleCardScene(Scene):
    """Unified 2-step title sequence for single-file playback."""

    def construct(self):
        self.camera.background_color = BG_BLACK
        title_group, main_title, subtitle = make_title_group()
        univ_header, dept_header, prof_header, header_rule, logo_ut, logo_eng = make_top_institution_header()

        self.play(Write(main_title), run_time=1.8)
        self.play(FadeIn(subtitle, shift=UP * 0.20), run_time=0.9)
        self.wait(1.5)

        self.play(
            title_group.animate.move_to([0, 1.88, 0]),
            FadeIn(univ_header, shift=DOWN * 0.25),
            FadeIn(dept_header, shift=DOWN * 0.20),
            FadeIn(prof_header, shift=DOWN * 0.15),
            GrowFromCenter(header_rule),
            FadeIn(logo_ut, shift=DOWN * 0.20),
            FadeIn(logo_eng, shift=DOWN * 0.20),
            run_time=1.2,
        )
        play_ball_shock_simulator(self)
