"""
SLIDE-01: TitleCardSeg1, TitleCardSeg2, TitleCardScene
Presentation: Shock Response Spectrum (SRS)
Academic Context: Mechanical Vibrations (Semester 5) — University of Tehran
Speaker: Person 1 (Physical Intuition & Foundations)

Strict 3Blue1Brown Minimalist Visual Choreography:
  - Pure #000000 canvas, zero top header banners, zero horizontal divider rules,
    zero generic textbook spring-damper boxes.
  - TitleCardSeg1: Signature 3b1b Write() stroke-draw-and-fill of
    "Shock Response Spectrum (SRS)" centered on black canvas, followed by subtitle
    fade-in. Holds clean resting frame.
  - TitleCardSeg2: Seamless handoff from centered title resting frame -> title
    glides up -> a half-sine shock pulse F(t) excites a continuous spectrum of
    SDOF oscillators across frequency ratio t0/tau_n -> real analytical dynamic
    oscillations surge and trace out the luminous Maximax SRS Envelope Curve.
  - TitleCardScene: Unified continuous sequence of both segments.
"""

from manim import *
import numpy as np


BG_BLACK   = ManimColor("#000000")
UT_BLUE    = ManimColor("#0097F1")
CYAN       = ManimColor("#58C4DD")
SHOCK_RED  = ManimColor("#FF644E")
AMBER      = ManimColor("#FFB703")
TEXT_WHITE = ManimColor("#FFFFFF")
TEXT_MUTED = ManimColor("#B0B8C4")
TEXT_DIM   = ManimColor("#475569")
AXIS_DIM   = ManimColor("#334155")
REF_DIM    = ManimColor("#1E293B")


def make_title_group():
    """Creates the canonical title + subtitle VGroup shared between Seg1 and Seg2."""
    main_title = Tex(
        r"\textbf{Shock Response Spectrum (SRS)}",
        font_size=56,
        color=TEXT_WHITE,
    )
    subtitle = Tex(
        r"Transient Shock Dynamics, SDOF Foundations \& Base Isolation Design",
        font_size=27,
        color=TEXT_MUTED,
    )
    return VGroup(main_title, subtitle).arrange(DOWN, buff=0.26).move_to(ORIGIN), main_title, subtitle


def eval_half_sine_dlf(t, betas):
    """
    Exact analytical normalized displacement x(t)/delta_st for an SDOF oscillator
    with period ratio beta = t0 / tau_n under a unit-duration half-sine pulse
    (0 <= t <= 1) followed by free vibration with light decay for visual settling.
    """
    betas = np.asarray(betas, dtype=float)
    wp = np.pi
    wn = 2.0 * np.pi * betas
    r = 1.0 / (2.0 * betas)

    if t <= 0.0:
        return np.zeros_like(betas)

    # Singularity-safe evaluation near r = 1 (beta = 0.5)
    near_res = np.abs(1.0 - r * r) < 1e-4
    r_safe = np.where(near_res, 2.0, r)
    c = 1.0 / (1.0 - r_safe * r_safe)

    if t <= 1.0:
        gen = c * (np.sin(wp * t) - r_safe * np.sin(wn * t))
        res = 0.5 * (np.sin(wp * t) - wp * t * np.cos(wp * t))
        return np.where(near_res, res, gen)

    # Boundary state at t = 1 (t = t0)
    x0_gen = c * (np.sin(wp) - r_safe * np.sin(wn))
    v0_gen = c * (wp * np.cos(wp) - r_safe * wn * np.cos(wn))

    x0_res = 0.5 * (np.sin(wp) - wp * np.cos(wp))
    v0_res = 0.0

    x0 = np.where(near_res, x0_res, x0_gen)
    v0 = np.where(near_res, v0_res, v0_gen)

    dt = t - 1.0
    # Undamped until all low-beta peaks complete (t ~ 3.0), then smooth settle
    settle = np.exp(-1.60 * max(0.0, t - 3.0))
    return settle * (x0 * np.cos(wn * dt) + (v0 / wn) * np.sin(wn * dt))


def precompute_srs_history(betas, t_samples):
    """
    Precomputes instantaneous displacement y(t, beta) and running maximax
    envelope env(t, beta) = max_{0 <= tau <= t} |y(tau, beta)| over t_samples.
    """
    n_t = len(t_samples)
    n_b = len(betas)
    y_hist = np.zeros((n_t, n_b))
    env_hist = np.zeros((n_t, n_b))
    running_max = np.zeros(n_b)

    for idx, t in enumerate(t_samples):
        y = eval_half_sine_dlf(t, betas)
        y_hist[idx] = y
        running_max = np.maximum(running_max, np.abs(y))
        env_hist[idx] = running_max

    return y_hist, env_hist


def interpolate_history(t, t_samples, hist):
    """Linearly interpolates precomputed array along time axis."""
    if t <= t_samples[0]:
        return hist[0]
    if t >= t_samples[-1]:
        return hist[-1]
    pos = np.searchsorted(t_samples, t)
    t0, t1 = t_samples[pos - 1], t_samples[pos]
    alpha = (t - t0) / (t1 - t0)
    return (1.0 - alpha) * hist[pos - 1] + alpha * hist[pos]


def play_srs_motif(scene):
    """
    Animates the minimal Shock Response Spectrum motif:
      1. Quiet baseline + 25 spectral oscillator nodes + subtle university mark.
      2. Minimal half-sine shock pulse F(t) enters on upper-left.
      3. Shock excites the 25 oscillators across t0/tau_n, dynamically tracing
         the continuous Maximax SRS envelope curve and highlighting its peak.
    """
    x_min, x_max = -5.1, 5.1
    y_base = -0.95
    y_scale = 0.92

    # Baseline & static DLF = 1 reference
    baseline = Arrow(
        start=[x_min - 0.15, y_base, 0],
        end=[x_max + 0.35, y_base, 0],
        buff=0,
        color=AXIS_DIM,
        stroke_width=1.8,
        tip_length=0.14,
        max_tip_length_to_length_ratio=0.04,
    )
    static_ref = DashedLine(
        start=[x_min, y_base + y_scale, 0],
        end=[x_max, y_base + y_scale, 0],
        dash_length=0.10,
        dashed_ratio=0.45,
        color=REF_DIM,
        stroke_width=1.4,
    )
    axis_lbl = MathTex(r"t_0 / \tau_n", font_size=28, color=ManimColor("#94A3B8")).next_to(
        baseline.get_end(), RIGHT, buff=0.14
    )
    ref_lbl = MathTex(r"1", font_size=26, color=ManimColor("#64748B")).next_to(
        static_ref.get_start(), LEFT, buff=0.16
    )

    # Subtle bottom-left institution mark (clear of bottom-right HUD counter)
    affiliation = Tex(
        r"\textsc{University of Tehran}",
        font_size=24,
        color=UT_BLUE,
    ).set_opacity(0.95).to_edge(DOWN, buff=0.38).to_edge(LEFT, buff=0.72)

    # Compact half-sine input shock pulse floating cleanly in upper-left space
    p_x0, p_x1 = -5.05, -3.55
    p_y0, p_h = 0.25, 0.72
    p_xs = np.linspace(p_x0, p_x1, 60)
    p_pts = [
        [x, p_y0 + p_h * np.sin(np.pi * (x - p_x0) / (p_x1 - p_x0)), 0]
        for x in p_xs
    ]
    pulse_base = Line([p_x0 - 0.12, p_y0, 0], [p_x1 + 0.20, p_y0, 0], color=AXIS_DIM, stroke_width=1.4)
    pulse_curve = VMobject().set_points_smoothly(p_pts).set_color(SHOCK_RED).set_stroke(width=3.4)
    pulse_fill = Polygon(
        [p_x0, p_y0, 0], *p_pts, [p_x1, p_y0, 0],
        stroke_width=0, fill_color=SHOCK_RED, fill_opacity=0.16,
    )
    pulse_lbl = MathTex(r"F(t)", font_size=30, color=SHOCK_RED).next_to(pulse_curve, RIGHT, buff=0.18)

    # Log-spaced spectral coordinates: beta = t0 / tau_n in [0.10, 4.0]
    n_stems = 25
    n_curve = 180
    beta_min, beta_max = 0.10, 4.0

    xs_stems = np.linspace(-4.85, 4.85, n_stems)
    betas_stems = np.geomspace(beta_min, beta_max, n_stems)

    xs_curve = np.linspace(-4.85, 4.85, n_curve)
    betas_curve = np.geomspace(beta_min, beta_max, n_curve)

    t_samples = np.linspace(0.0, 5.8, 360)
    y_stems_hist, _ = precompute_srs_history(betas_stems, t_samples)
    _, env_curve_hist = precompute_srs_history(betas_curve, t_samples)

    t_tracker = ValueTracker(0.0)

    def build_oscillators():
        t_now = t_tracker.get_value()
        y_now = interpolate_history(t_now, t_samples, y_stems_hist)
        group = VGroup()
        for x, y_val in zip(xs_stems, y_now):
            y_tip = y_base + y_scale * y_val
            # Color shifts subtly from cyan toward amber near high dynamic overshoot
            amp = min(1.0, max(0.0, (abs(y_val) - 0.85) / 0.92))
            node_col = interpolate_color(CYAN, AMBER, amp)
            stem = Line(
                [x, y_base, 0], [x, y_tip, 0],
                color=node_col, stroke_width=1.8, stroke_opacity=0.55,
            )
            dot = Dot([x, y_tip, 0], radius=0.055, color=node_col)
            group.add(stem, dot)
        return group

    def build_srs_envelope():
        t_now = t_tracker.get_value()
        if t_now <= 0.02:
            return Line([xs_curve[0], y_base, 0], [xs_curve[0], y_base, 0], stroke_width=0)
        env_now = interpolate_history(t_now, t_samples, env_curve_hist)
        pts = [[x, y_base + y_scale * e_val, 0] for x, e_val in zip(xs_curve, env_now)]
        curve = VMobject().set_points_as_corners(pts)
        curve.set_color(CYAN)
        curve.set_stroke(width=4.0)
        return curve

    def build_pulse_tracer():
        t_now = t_tracker.get_value()
        if t_now <= 0.01 or t_now >= 1.0:
            return Dot([p_x0, p_y0, 0], radius=0.001, fill_opacity=0)
        px = p_x0 + t_now * (p_x1 - p_x0)
        py = p_y0 + p_h * np.sin(np.pi * t_now)
        return Dot([px, py, 0], radius=0.07, color=AMBER)

    resting_nodes = VGroup(*[Dot([x, y_base, 0], radius=0.055, color=CYAN) for x in xs_stems])
    oscillators = always_redraw(build_oscillators)
    srs_envelope = always_redraw(build_srs_envelope)
    pulse_tracer = always_redraw(build_pulse_tracer)

    # Peak resonant marker (exact peak of half-sine SRS at beta ~ 0.808, DLF ~ 1.768)
    peak_idx = int(np.argmax(env_curve_hist[-1]))
    peak_pt = [xs_curve[peak_idx], y_base + y_scale * env_curve_hist[-1, peak_idx], 0]
    peak_dot = Dot(peak_pt, radius=0.08, color=SHOCK_RED)
    peak_halo = Circle(radius=0.16, color=SHOCK_RED, stroke_width=2.0, stroke_opacity=0.60).move_to(peak_pt)
    srs_lbl = MathTex(r"\text{SRS}", font_size=32, color=CYAN).next_to(peak_pt, UP + RIGHT, buff=0.16)

    # Reveal baseline & resting nodes
    scene.play(
        FadeIn(baseline),
        FadeIn(static_ref),
        FadeIn(axis_lbl),
        FadeIn(ref_lbl),
        FadeIn(resting_nodes),
        FadeIn(affiliation),
        run_time=0.8,
    )

    # Shock pulse enters & drives spectral excitation + SRS envelope trace
    scene.play(
        Create(pulse_base),
        FadeIn(pulse_fill),
        Create(pulse_curve),
        FadeIn(pulse_lbl),
        run_time=0.75,
    )

    scene.remove(resting_nodes)
    scene.add(oscillators, srs_envelope, pulse_tracer)
    scene.play(
        t_tracker.animate.set_value(5.8),
        run_time=4.0,
        rate_func=linear,
    )
    scene.remove(pulse_tracer)

    scene.play(
        FadeIn(peak_dot, scale=0.6),
        Create(peak_halo),
        FadeIn(srs_lbl, shift=UP * 0.12),
        run_time=0.65,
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
    Step 1: Seamless transition from centered title -> title glides upward ->
    minimal kinetic SRS construction motif animates cleanly below.
    """

    def construct(self):
        self.camera.background_color = BG_BLACK
        title_group, _, _ = make_title_group()
        self.add(title_group)

        self.play(
            title_group.animate.move_to([0, 2.30, 0]),
            run_time=1.1,
        )
        play_srs_motif(self)


class TitleCardScene(Scene):
    """Unified 2-step title sequence for single-file playback."""

    def construct(self):
        self.camera.background_color = BG_BLACK
        title_group, main_title, subtitle = make_title_group()

        self.play(Write(main_title), run_time=1.8)
        self.play(FadeIn(subtitle, shift=UP * 0.20), run_time=0.9)
        self.wait(1.5)

        self.play(
            title_group.animate.move_to([0, 2.30, 0]),
            run_time=1.1,
        )
        play_srs_motif(self)
