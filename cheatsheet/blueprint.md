# SRS Theory Exam Cheat Sheet — Blueprint

> **Stage 3 Approval Gate** (`exam-cheatsheet` skill). Review the confirmed parameters, kept equations, pruned derivations, and proposed figures below. Once approved, Stage 4 (figure generation) and Stage 5–6 (XeLaTeX typesetting + 3-pass visual QA) will execute.

---

## 1. Confirmed Parameters

| Parameter | Confirmed Setting |
|---|---|
| **Sources & Scope** | Presentation **Slides 03A–14** (`manim_scenes/scenes/slide_03*` to `slide_14*`, `docs/syllabus_and_problems.md` Sec. 1–5, Yousefi Session 18–19 pp. 68–74, Rao Ch. 4 Sec. 4.5–4.7 & Ch. 9 Sec. 9.10). **Excludes** the 3 engineering case studies (Slides 15–20B). |
| **Page Budget & Layout** | **2 pages** (1 double-sided A4 sheet), **Landscape**, **3 columns** (`\CheatColCount = 3`), hard readability floor $\ge 7\text{pt}$. |
| **Exam Policy Mode** | **`full-reference`** (canonical equations, validity tags `\vtag{...}`, sign/notation traps, print-safe monochrome plots/diagrams, and 3–4 step workflows). |
| **Language Mode** | **English only** (`\CheatBilingualfalse`). |
| **Output Location** | `cheatsheet/cheatsheet.tex` & `cheatsheet/cheatsheet.pdf` (plus `cheatsheet/figs/`). |

---

## 2. Section Outline & Kept Equations

### Page 1 — Foundations, Laplace/Duhamel & Dual-Era Partition

#### Section 1: Shock vs. Harmonic & Why Statics Fails (`SLIDE-03A`–`04B`)
- **Harmonic vs. Shock Classification**:
  - Harmonic: $F(t)=F_0\sin(\omega t),\ t\in[0,\infty)$ $\implies$ steady-state $X_{\text{st}} = M(r,\zeta)\,\delta_{\text{st}}$ \vtag{high-cycle fatigue}
  - Shock: finite pulse $t_0 \lesssim \tau_n = 2\pi/\omega_n$ $\implies$ transient overshoot before steady state \vtag{peak-stress rupture}
- **Failure of Classical Statics**:
  - $\delta_{\text{st}} = \frac{F_0}{k}$, $\quad x_{\max} = \mathbf{DLF}\cdot\delta_{\text{st}}$ \vtag{linear elastic SDOF}
  - Quadratic Strain Energy Scaling: $U_{\text{dyn}} = \frac{1}{2}k x_{\max}^2 = \mathbf{DLF}^2\,U_{\text{st}}$ \vtag{$\text{DLF}=2 \Rightarrow 4U_{\text{st}}$}
- **Governing Dimensionless Ratio**: $t_0/\tau_n$ (or $\omega_n t_0 = 2\pi\,t_0/\tau_n$) uniquely governs $\mathbf{DLF}$ for a given pulse shape.

#### Section 2: SDOF Idealization & Rayleigh Equivalence (`SLIDE-06`)
- **Forced & Base-Shock Equations of Motion**:
  - $m\ddot{x} + c\dot{x} + kx = F(t) \iff \ddot{x} + 2\zeta\omega_n\dot{x} + \omega_n^2 x = \frac{F(t)}{m}$ \vtag{external force}
  - $\ddot{z} + 2\zeta\omega_n\dot{z} + \omega_n^2 z = -\ddot{y}(t), \quad z(t) \equiv x(t) - y(t)$ \vtag{base motion}
- **Modal Parameters**:
  - $\omega_n = \sqrt{\frac{k}{m}}$, $\quad \tau_n = \frac{2\pi}{\omega_n} = 2\pi\sqrt{\frac{m}{k}}$, $\quad \zeta = \frac{c}{2m\omega_n} = \frac{c}{2\sqrt{km}}$, $\quad \omega_d = \omega_n\sqrt{1-\zeta^2}$ \vtag{$\zeta < 1$}
- **Rayleigh Continuous-to-Lumped Cantilever Reduction** (`SLIDE-06`):
  - $m_{\text{eq}} = m_{\text{tip}} + \frac{33}{140} m_{\text{beam}} \approx m_{\text{tip}} + 0.23\,m_{\text{beam}}$ \vtag{static shape $\psi(y)=\frac{y^2}{2l^3}(3l-y)$}
  - $k = \frac{3EI}{l^3} = \frac{Ebd^3}{4l^3}$ \vtag{rectangular cross-section $I=\frac{1}{12}bd^3$}

#### Section 3: Laplace Formulation, Impedance & Impulse Response (`SLIDE-08`)
- **Unilateral Laplace Transform** ($\frac{d}{dt}\mapsto s$):
  - $\underbrace{(ms^2 + cs + k)}_{Z(s)} X(s) = F(s) + (ms + c)x_0 + m\dot{x}_0$ \vtag{general ICs}
- **System Transfer Function & Dynamic Impedance** (zero ICs):
  - $Z(s) = ms^2 + cs + k$, $\quad H(s) = \frac{X(s)}{F(s)} = \frac{1}{m(s^2 + 2\zeta\omega_n s + \omega_n^2)}$ \vtag{rest ICs}
- **Unit Impulse Response** ($\mathcal{F}=1 \implies x(0)=0,\ \dot{x}(0^+)=1/m$):
  - $g(t) = \mathcal{L}^{-1}\{H(s)\} = \frac{1}{m\omega_d} e^{-\zeta\omega_n t}\sin(\omega_d t)\,u(t)$ \vtag{$\zeta < 1$}
  - Undamped: $g(t) = \frac{1}{m\omega_n}\sin(\omega_n t)\,u(t)$ \vtag{$\zeta = 0$}

#### Section 4: Duhamel Convolution Integral (`SLIDE-09`)
- **General Damped Response (Arbitrary ICs + Forcing)**:
  - $x(t) = e^{-\zeta\omega_n t}\!\left[x_0\cos\omega_d t + \frac{\dot{x}_0 + \zeta\omega_n x_0}{\omega_d}\sin\omega_d t\right] + \frac{1}{m\omega_d}\int_0^t F(\tau)\,e^{-\zeta\omega_n(t-\tau)}\sin\omega_d(t-\tau)\,d\tau$ \vtag{$\zeta < 1$}
- **Undamped Rest Specializations** ($\zeta=0$, $x_0=\dot{x}_0=0$):
  - External Force: $x(t) = \int_0^t F(\tau)\,g(t-\tau)\,d\tau = \frac{1}{m\omega_n}\int_0^t F(\tau)\sin\omega_n(t-\tau)\,d\tau$ \vtag{$\zeta=0$, rest}
  - Base Acceleration: $z(t) = -\frac{1}{\omega_n}\int_0^t \ddot{y}(\tau)\sin\omega_n(t-\tau)\,d\tau$ \vtag{$F_{\text{eff}}(\tau)=-m\ddot{y}(\tau)$}

#### Section 5: Dual-Era Partitioning & SRS Definition (`SLIDE-10`, `SLIDE-13`)
- **Era 1 (Forced, $0 \le t \le t_0$)**: $x_1(t) = \frac{1}{m\omega_n}\int_0^t F(\tau)\sin\omega_n(t-\tau)\,d\tau$ \vtag{active pulse}
- **Era 2 (Residual Ringdown, $t > t_0$, where $F(\tau)=0$ for $\tau > t_0$)**:
  - $x_2(t) = \frac{1}{m\omega_n}\int_0^{t_0} F(\tau)\sin\omega_n(t-\tau)\,d\tau \equiv x(t_0)\cos\omega_n(t-t_0) + \frac{\dot{x}(t_0)}{\omega_n}\sin\omega_n(t-t_0)$ \vtag{free vibration}
  - Residual Amplitude: $|x_2|_{\max} = \sqrt{x(t_0)^2 + \left(\frac{\dot{x}(t_0)}{\omega_n}\right)^2}$ \vtag{$\zeta=0$}
- **Shock Response Spectrum (SRS) Definitions** (`SLIDE-13`):
  - $\mathbf{DLF}_{\text{primary}} = \max_{0\le t\le t_0}\frac{|x(t)|}{\delta_{\text{st}}}$, $\quad \mathbf{DLF}_{\text{res}} = \max_{t > t_0}\frac{|x(t)|}{\delta_{\text{st}}}$, $\quad \mathbf{SRS}_{\max}\!\left(\frac{t_0}{\tau_n}\right) = \max\!\big(\mathbf{DLF}_{\text{primary}},\,\mathbf{DLF}_{\text{res}}\big)$ \vtag{maximax}

---

### Page 2 — Canonical Pulses, Asymptotic Limits, Workflows & Traps

#### Section 6: Canonical Shock Pulses ($\zeta = 0$, Rest ICs) (`SLIDE-11`, `SLIDE-12`, `SLIDE-14`)
- **Rectangular (Step-Dwell) Pulse**: $F(t) = F_0[u(t) - u(t-t_0)]$
  - Era 1 ($0\le t\le t_0$): $\frac{x_1(t)}{\delta_{\text{st}}} = 1 - \cos\omega_n t$
  - Era 2 ($t>t_0$): $\frac{x_2(t)}{\delta_{\text{st}}} = \cos\omega_n(t-t_0) - \cos\omega_n t = 2\sin\!\left(\pi\frac{t_0}{\tau_n}\right)\sin\!\left(\omega_n t - \pi\frac{t_0}{\tau_n}\right)$
  - $\mathbf{DLF}_{\text{primary}} = \begin{cases} 1 - \cos\!\left(\frac{2\pi t_0}{\tau_n}\right), & t_0/\tau_n < 0.5 \\ 2.0, & t_0/\tau_n \ge 0.5 \end{cases}$, $\quad \mathbf{DLF}_{\text{res}} = 2\left|\sin\!\left(\pi\frac{t_0}{\tau_n}\right)\right|$
  - Zero-Residual Nodes: $\frac{t_0}{\tau_n} \in \{1, 2, 3, \dots\} \implies x(t_0)=\dot{x}(t_0)=0$
- **Half-Sine Pulse**: $F(t) = F_0\sin(\omega t)$ on $[0,t_0]$, $\omega=\frac{\pi}{t_0}$, $r=\frac{\omega}{\omega_n}=\frac{\tau_n}{2t_0}$
  - Era 1 ($0\le t\le t_0$): $\frac{x_1(t)}{\delta_{\text{st}}} = \frac{1}{1-r^2}\big[\sin(\omega t) - r\sin(\omega_n t)\big]$ \vtag{$r\ne 1$}
  - Peak Time & Primary SRS: $t_m = \frac{2t_0}{1 + 2t_0/\tau_n}$, $\quad \mathbf{DLF}_{\text{primary}} = \left|\frac{1}{1-r}\sin\!\left(\frac{2\pi r}{1+r}\right)\right|$ \vtag{$t_0/\tau_n \ge 0.5$; peak $\approx 1.77$ at $0.80$}
  - Era 2 ($t>t_0$): $\frac{x_2(t)}{\delta_{\text{st}}} = -\frac{2r}{1-r^2}\cos\!\left(\frac{\pi}{2r}\right)\sin\!\left[\omega_n\!\left(t-\frac{t_0}{2}\right)\right]$
  - $\mathbf{DLF}_{\text{res}} = \left|\frac{2\cos(\pi t_0/\tau_n)}{1 - (2t_0/\tau_n)^2}\right|$; $\quad$ Zero-Residual Nodes: $\frac{t_0}{\tau_n} \in \{1.5, 2.5, 3.5, \dots\}$
- **Triangular Pulses** (Compact Cards):
  - **Symmetric Triangle** (`SLIDE-14`, peak $F_0$ at $t_0/2$): $\mathbf{DLF}_{\max} \approx 1.52$; $\quad \mathbf{DLF}_{\text{res}} = \frac{4}{\pi(t_0/\tau_n)}\sin^2\!\left(\frac{\pi t_0}{2\tau_n}\right)$ \vtag{zeros at $2,4,6,\dots$}
  - **Decaying Blast Ramp** (Rao Ex. 4.13, $F_0(1-t/t_0)$): $\frac{x_1(t)}{\delta_{\text{st}}} = 1 - \frac{t}{t_0} - \cos\omega_n t + \frac{\sin\omega_n t}{\omega_n t_0}$; $\quad \mathbf{DLF}_{\text{res}} = \frac{\sqrt{(1-\cos\omega_n t_0)^2 + (\omega_n t_0 - \sin\omega_n t_0)^2}}{\omega_n t_0}$ \vtag{peak $\approx 1.55$}

#### Section 7: Master Pulse Comparison & Asymptotic Regimes (`SLIDE-14`)
- **Comparison Table**: Pulse Shape | Net Impulse $\mathcal{I}$ | Impulsive Slope $\frac{d(\text{DLF})}{d(t_0/\tau_n)}$ | $\mathbf{DLF}_{\max}$ | Quasi-Static ($t_0/\tau_n \to \infty$) | Zero-Residual Nodes.
- **3 Asymptotic Regimes**:
  1. **Impulsive** ($t_0/\tau_n \ll 1$, typ. $<0.25$): $\Delta p = m\dot{x}(0^+) = \mathcal{I} = \int_0^{t_0} F\,dt \implies x_{\max} = \frac{\mathcal{I}}{m\omega_n}$; $\quad \mathbf{DLF} = 2\pi\!\left(\frac{\mathcal{I}}{F_0 t_0}\right)\!\left(\frac{t_0}{\tau_n}\right)$. *Shape irrelevant; only $\mathcal{I}$ matters.*
  2. **Dynamic Resonance** ($0.5 \le t_0/\tau_n \le 2.4$): Constructive phase addition; peak overshoot $1.52$–$2.00$.
  3. **Quasi-Static** ($t_0/\tau_n \gg 1$, typ. $>3.0$): Smooth pulses track $x(t)\approx F(t)/k$ ($\mathbf{DLF}_{\text{primary}}\to 1.0$, $\mathbf{DLF}_{\text{res}}\to 0$); Rectangular stays at $2.0$ due to $t=0^+$ step.

#### Section 8: Workflows (`full-reference`) & Sign/Notation Traps
- **Workflow 1 — SRS Peak Response & Stress Check** (`workflowbox`):
  1. Idealize structure to SDOF ($m_{\text{eq}}, k, \omega_n, \tau_n$).
  2. Compute $t_0/\tau_n$ (or $r = \tau_n/(2t_0)$) and identify regime (Impulsive / Dynamic / Quasi-Static).
  3. Evaluate $\mathbf{DLF} = \max(\mathbf{DLF}_{\text{primary}}, \mathbf{DLF}_{\text{res}})$ (or impulsive $\mathcal{I}/(m\omega_n\delta_{\text{st}})$).
  4. Recover $x_{\max} = \mathbf{DLF}\,\delta_{\text{st}}$, $F_{\text{dyn}} = k x_{\max} = \mathbf{DLF}\,F_0$ (or $\mathbf{DLF}\,m_{\text{eq}}a_{\max}$), and $\sigma_{\max} = M_{\max}c/I$.
- **Workflow 2 — Arbitrary Pulse Dual-Era Evaluation** (`workflowbox`):
  1. Evaluate Era 1 Duhamel $x_1(t)$ on $0\le t\le t_0$; find $\max |x_1(t)|$ via $\dot{x}_1(t_m)=0$ & endpoints.
  2. Compute terminal state $x(t_0)$ and $\dot{x}(t_0)$.
  3. Compute Era 2 free-vibration envelope $|x_2|_{\max} = \sqrt{x(t_0)^2 + (\dot{x}(t_0)/\omega_n)^2}$.
  4. Normalize by $\delta_{\text{st}} = F_0/k$ and take $\mathbf{DLF} = \max(\mathbf{DLF}_{\text{primary}}, \mathbf{DLF}_{\text{res}})$.
- **Sign, Notation & Edge-Case Traps** (`trapbox`):
  1. **$r$ vs. $\beta$ Inversion**: `SLIDE-12` defines $r = \omega/\omega_n = \tau_n/(2t_0)$, whereas Part 3 (`SLIDE-19/20`) uses $\beta = t_0/\tau_n$, so $r = \frac{1}{2\beta}$.
  2. **Half-Sine $t_0/\tau_n = 0.5$ Singularity**: At $t_0/\tau_n = 0.5$ ($r=1$), $\mathbf{DLF}_{\text{res}}$ evaluates to $0/0$, **NOT zero**! By L'Hôpital: $\mathbf{DLF}_{\text{res}}(0.5) = \frac{\pi}{2} \approx 1.571$. True zeros occur at $t_0/\tau_n \in \{1.5, 2.5, 3.5, \dots\}$.
  3. **Relative vs. Absolute Base Shock**: $z(t) = x(t)-y(t)$ uses $F_{\text{eff}}=-m\ddot{y}(t)$ and yields *relative* deflection (stress/clearance), whereas absolute acceleration is $\ddot{x}_{\text{abs}} = \ddot{z}+\ddot{y} = -\omega_n^2 z$ (for $\zeta=0$).
  4. **Two Triangular Pulses**: `SLIDE-14` uses the *Symmetric* Triangle ($\mathbf{DLF}_{\max}\approx 1.52$, $\mathcal{I}=\frac{1}{2}F_0 t_0$); `Rao Ex. 4.13` / syllabus uses the *Decaying Ramp* ($\mathbf{DLF}_{\max}\approx 1.55$, same $\mathcal{I}$ and impulsive slope $\pi$).
  5. **Step Discontinuity at $t=0^+$**: Rectangular pulse never decays to $\mathbf{DLF}=1.0$ as $t_0/\tau_n\to\infty$; its instantaneous jump forces $\mathbf{DLF}_{\text{primary}}=2.0$ forever.

---

## 3. Pruned / Omitted List

| Omitted Item | Reason Pruned |
|---|---|
| Step-by-step algebraic rearrangements of $\omega_n, \tau_n, \zeta$ | Trivially derivable from $m\ddot{x}+c\dot{x}+kx=F(t)$. |
| Intermediate prosthaphaeresis trig steps ($\sin\alpha + \sin\beta$) | Redundant once Era 1, Era 2, and final $\mathbf{DLF}_{\text{res}}$ forms are listed. |
| Harmonic magnification formula $M(r,\zeta) = [(1-r^2)^2+(2\zeta r)^2]^{-1/2}$ | Out of primary SRS transient scope (only qualitative harmonic contrast kept). |
| Intermediate Rayleigh integral $\int_0^l \rho A \psi(y)^2 dy = \frac{33}{140} m_b$ | Kept final coefficient $\frac{33}{140} \approx 0.23$ with shape $\psi(y)$. |
| Case Study 1, 2, 3 numerical tables & workflows (Slides 15–20B) | Excluded per confirmed scope ("Theory & derivations only, Slides 03–14"). |

---

## 4. Proposed Figures (`full-reference` Mode)

Note: `SRS_Presentation.pdf` uses a pure `#000000` black stage and `Mechanical_Vibrations_Sample_Problems.pdf` contains no figures (`0` embedded images). To guarantee **print-safe, razor-sharp monochrome diagrams** with exact presentation formulas and zero black-ink flooding, we will generate 3 high-DPI (300 DPI) white-background monochrome figures via Python (`matplotlib` with Computer Modern math font) directly matching `SLIDE-09`/`10`, `SLIDE-13`, and `SLIDE-14`:

| Figure ID | Target Placement | Content & Reason Needed |
|---|---|---|
| `figs/fig1_dual_era_timeline.png` | Page 1, Col 3 (Sec. 5) | Visualizes $F(t)$ pulse $[0, t_0]$, Era 1 forced peak, hand-off state $(x(t_0), \dot{x}(t_0))$, and Era 2 free ringdown $x_2(t)$ — makes Dual-Era partitioning & $t_0$ continuity instant to read. |
| `figs/fig2_half_sine_srs.png` | Page 2, Col 2 (Sec. 6) | Exact Half-Sine Primary, Residual, and Maximax SRS curves vs. $t_0/\tau_n \in [0, 3.8]$, annotating the $0.5$ crossover, $\mathbf{DLF}_{\max}\approx 1.77$ at $0.80$, and zero-residual nodes ($1.5, 2.5, 3.5$). |
| `figs/fig3_asymptotic_master.png` | Page 2, Col 2/3 (Sec. 7) | Exact Maximax SRS comparison of Rectangular (`2.00`), Half-Sine (`1.77`), and Symmetric Triangular (`1.52`) across Impulsive (slopes $2\pi, 4, \pi$), Dynamic, and Quasi-Static (`1.0` vs `2.0`) zones. |

---

**Please confirm if you approve this `blueprint.md` (or let me know any edits/additions) so I can generate the figures, build `cheatsheet.tex`, and run the QA calibration passes!**
