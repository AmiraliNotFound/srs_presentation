"""Audience-first curated content, KaTeX formulas, and verified reference links for all 26 slides.
Formatted for 3Blue1Brown pure-#000000 mobile portrait readability.
"""
from __future__ import annotations

from typing import Any

LINK_WIKI_SRS = {
    "label": "Shock Response Spectrum",
    "url": "https://en.wikipedia.org/wiki/Shock_response_spectrum",
    "kind": "external",
}
LINK_WIKI_DUHAMEL = {
    "label": "Duhamel's Integral",
    "url": "https://en.wikipedia.org/wiki/Duhamel%27s_integral",
    "kind": "external",
}
LINK_WIKI_IMPULSE = {
    "label": "Impulse Response",
    "url": "https://en.wikipedia.org/wiki/Impulse_response",
    "kind": "external",
}
LINK_WIKI_RAYLEIGH = {
    "label": "Rayleigh Quotient",
    "url": "https://en.wikipedia.org/wiki/Rayleigh_quotient",
    "kind": "external",
}
LINK_WIKI_RESPONSE_SPEC = {
    "label": "Response Spectrum",
    "url": "https://en.wikipedia.org/wiki/Response_spectrum",
    "kind": "external",
}
LINK_WIKI_MIL810 = {
    "label": "MIL-STD-810",
    "url": "https://en.wikipedia.org/wiki/MIL-STD-810",
    "kind": "external",
}
LINK_NASA_7003A = {
    "label": "NASA-STD-7003A PDF",
    "url": "https://s3vi.ndc.nasa.gov/codescc/uploads/standard/NASA-STD-7003A_1672.pdf",
    "kind": "external",
}
LINK_MIT_OCW = {
    "label": "MIT OCW 2.003SC",
    "url": "https://ocw.mit.edu/courses/2-003sc-engineering-dynamics-fall-2011/",
    "kind": "external",
}
LINK_CHEATSHEET_PDF = {
    "label": "SRS Theory Cheat Sheet PDF",
    "url": "/assets/docs/SRS_Theory_Cheatsheet.pdf",
    "kind": "pdf",
}
LINK_CASE1_PDF = {
    "label": "Case 1 Solution PDF",
    "url": "/assets/docs/Case_Study_1_Helicopter_Drop_Box.pdf",
    "kind": "pdf",
}
LINK_CASE2_PDF = {
    "label": "Case 2 Solution PDF",
    "url": "/assets/docs/Case_Study_2_Overhead_Crane_Derailment.pdf",
    "kind": "pdf",
}
LINK_CASE3_PDF = {
    "label": "Case 3 Solution PDF",
    "url": "/assets/docs/Case_Study_3_Municipal_Water_Tower_Blast.pdf",
    "kind": "pdf",
}


def explorer_link(pulse: str = "half_sine", ratio: float = 0.80, label: str = "SRS Explorer") -> dict[str, str]:
    return {
        "label": label,
        "url": f"/explorer?pulse={pulse}&ratio={ratio:.2f}",
        "kind": "interactive",
    }


SLIDE_CONTENT: dict[str, dict[str, Any]] = {
    "SLIDE-01": {
        "headline": "Shock Response Spectrum",
        "equations": [
            r"m\ddot{x} + c\dot{x} + kx = F(t), \qquad 0 \le t \le t_0"
        ],
        "takeaways": [
            "Violent transient pulse lasting $t_0 \\lesssim \\tau_n$.",
            "No steady state — survival depends on first-cycle peak stress.",
        ],
        "deepDive": "Mechanical Vibrations (Semester 5), University of Tehran. Sources: Dr. H. Yousefi (Sessions 18–19) and S. S. Rao (6th Ed., Ch. 4 & 9).",
        "links": [explorer_link("half_sine", 0.80), LINK_CHEATSHEET_PDF, LINK_CASE1_PDF, LINK_CASE2_PDF, LINK_CASE3_PDF, LINK_WIKI_SRS],
    },
    "SLIDE-02": {
        "headline": "Lecture Architecture",
        "equations": [],
        "takeaways": [
            "Act I (A. Navidi): Physical shock, SDOF modeling & drop-box dilemma.",
            "Act II (S. Asadi): Laplace, Duhamel convolution & canonical SRS.",
            "Act III (S. Sharifi): Helicopter bracket, EOT crane & water tower.",
        ],
        "deepDive": "Part I raises a circular design trap; Part II derives the SRS curve that resolves it; Part III applies the SRS across three engineering case studies.",
        "links": [LINK_CASE1_PDF, LINK_CASE2_PDF, LINK_CASE3_PDF, LINK_MIT_OCW],
    },
    "SLIDE-03A": {
        "headline": "Harmonic Vibration",
        "equations": [
            r"F(t) = F_0 \sin(\omega t)",
            r"M = \frac{1}{\sqrt{(1 - r^2)^2 + (2\zeta r)^2}}"
        ],
        "takeaways": [
            "Periodic forcing ($r = \\omega/\\omega_n$) persists after transients decay.",
            "Failure mode is fatigue ($S$-$N$) over millions of cycles.",
        ],
        "deepDive": "Under steady harmonic excitation, damping $\\zeta$ strictly bounds the resonant peak ($M_{\\max} \\approx 1/(2\\zeta)$).",
        "links": [LINK_MIT_OCW],
    },
    "SLIDE-03B": {
        "headline": "Transient Shock",
        "equations": [
            r"F(t) \neq 0 \quad (0 \le t \le t_0 \lesssim \tau_n)",
            r"\text{DLF} = \frac{|x|_{\max}}{\delta_{\text{st}}}"
        ],
        "takeaways": [
            "Pulse ends in $t_0 \\lesssim \\tau_n$ before equilibrium can form.",
            "Failure occurs via first-cycle yield rupture or contact lift-off.",
        ],
        "deepDive": "Shock qualification standards (MIL-STD-810H Method 516, NASA-STD-7003A) specify SRS envelopes rather than single time waveforms.",
        "links": [LINK_WIKI_MIL810, LINK_NASA_7003A, LINK_WIKI_SRS],
    },
    "SLIDE-03C": {
        "headline": "Why Statics Fails",
        "equations": [
            r"\delta_{\text{st}} = \frac{F_0}{k}",
            r"x_{\max} \le 2\,\delta_{\text{st}} \implies U_{\max} = 4\,U_{\text{st}}"
        ],
        "takeaways": [
            "Inertia carries the mass past $\\delta_{\text{st}}$ up to $2.0\\,\\delta_{\text{st}}$.",
            "Doubling peak deflection quadruples stored strain energy ($4\\,U_{\\text{st}}$).",
        ],
        "deepDive": "At $x = \\delta_{\\text{st}}$, spring force balances $F_0$ so acceleration vanishes, but peak velocity drives the mass to $2\\delta_{\\text{st}}$.",
        "links": [explorer_link("rect", 0.60, "Step Overshoot")],
    },
    "SLIDE-04A": {
        "headline": "Short vs. Tuned Pulse",
        "equations": [
            r"\text{Short: } \frac{t_0}{\tau_n} = 0.10 \implies \text{DLF} = 0.40",
            r"\text{Tuned: } \frac{t_0}{\tau_n} = 0.80 \implies \text{DLF} = 1.77"
        ],
        "takeaways": [
            "Identical oscillators ($m, k, \\tau_n$) under the same peak force $F_0$.",
            "Short pulse ($0.10\\tau_n$): $\\text{DLF} = 0.40$. Tuned ($0.80\\tau_n$): $\\text{DLF} = 1.77$.",
        ],
        "deepDive": "Peak force $F_0$ alone cannot predict damage; the governing parameter is the duration-to-period ratio $t_0 / \\tau_n$.",
        "links": [explorer_link("half_sine", 0.10, "Compare 0.10 vs 0.80")],
    },
    "SLIDE-04B": {
        "headline": "Same Pulse, Two Structures",
        "equations": [
            r"\text{Stiff: } \tau_n = 0.22\,t_0 \implies \text{DLF} \approx 1.07",
            r"\text{Flexible: } \tau_n = 1.25\,t_0 \implies \text{DLF} = 1.77"
        ],
        "takeaways": [
            "Stiff structure ($\\tau_n \\ll t_0$): tracks pulse quasi-statically ($1.07\\times$).",
            "Flexible structure ($\\tau_n \\approx 1.25\\,t_0$): surges $1.77\\times$ with ringdown.",
        ],
        "deepDive": "We need a master curve mapping $t_0/\\tau_n \\mapsto \\text{DLF}$ for any structure — the Shock Response Spectrum (SRS).",
        "links": [explorer_link("half_sine", 0.80), LINK_WIKI_SRS],
    },
    "SLIDE-05": {
        "headline": "Helicopter Drop-Box",
        "equations": [
            r"a(t) = 100g \sin\!\left(\frac{\pi t}{t_0}\right), \quad t_0 = 0.10\text{ s}",
            r"\sigma_{\max} \le \sigma_{\text{allow}} = 26\text{ ksi}"
        ],
        "takeaways": [
            "Cantilever ($l=10\\text{ in}$, $b=0.5\\text{ in}$, $E=10^7\\text{ psi}$) holds $0.40\\text{ lb}$ PCB.",
            "Find thickness $d$ so root bending stress stays $\\le 26\\text{ ksi}$.",
        ],
        "deepDive": "Adapted from S. S. Rao (6th Ed., Ex. 4.18) and Dr. Yousefi's Session 19 Notes (pp. 74–76). Aluminum weight density $\\gamma = 0.10\\text{ lb/in}^3$.",
        "links": [LINK_CASE1_PDF, LINK_WIKI_MIL810],
    },
    "SLIDE-06": {
        "headline": "Rayleigh SDOF Model",
        "equations": [
            r"m_{\text{eq}} = m_{\text{PCB}} + \frac{33}{140} m_{\text{beam}}",
            r"k = \frac{E b d^3}{4 l^3}, \qquad \tau_n = 2\pi\sqrt{\frac{m_{\text{eq}}}{k}}"
        ],
        "takeaways": [
            "Rayleigh quotient lumps $33/140 \\approx 23.6\\%$ of beam mass at the tip.",
            "Stiffness scales as $k \\propto d^3$; both $m_{\\text{eq}}$ and $k$ depend on $d$.",
        ],
        "deepDive": "Integrating kinetic energy along the static mode $\\psi(y) = \\frac{y^2}{2l^3}(3l - y)$ gives the exact $33/140$ beam mass coefficient.",
        "links": [LINK_WIKI_RAYLEIGH, LINK_CASE1_PDF],
    },
    "SLIDE-07": {
        "headline": "The Circular Dilemma",
        "equations": [
            r"d \to k \to \tau_n \to \frac{t_0}{\tau_n} \to \text{DLF}",
            r"\sigma_{\max} = \frac{6 F_{\text{dyn}} l}{b d^2}"
        ],
        "takeaways": [
            "Stress needs $F_{\\text{dyn}} = 100\\,\\text{DLF}\\,W_{\\text{eq}}$, which needs $\\tau_n(d)$.",
            "Doubling $d$ cuts $Z \\propto d^2$, but shifts $k \\propto d^3$ and $\\text{DLF}$.",
        ],
        "deepDive": "Part II breaks this circular trap by deriving the exact analytical curve $\\text{DLF}(t_0/\\tau_n)$ from Duhamel's integral.",
        "links": [explorer_link("half_sine", 0.80)],
    },
    "SLIDE-08": {
        "headline": "Laplace Transfer Function",
        "equations": [
            r"H(s) = \frac{X(s)}{F(s)} = \frac{1}{m(s^2 + 2\zeta\omega_n s + \omega_n^2)}",
            r"g(t) = \frac{1}{m\omega_n}\sin(\omega_n t)"
        ],
        "takeaways": [
            "Dynamic impedance $Z(s) = ms^2 + cs + k$ converts the ODE to algebra.",
            "Inverse Laplace of $H(s) = 1/Z(s)$ gives the unit impulse response $g(t)$.",
        ],
        "deepDive": "With viscous damping $\\zeta < 1$, $g(t) = \\frac{1}{m\\omega_d}e^{-\\zeta\\omega_n t}\\sin(\\omega_d t)\\,u(t)$.",
        "links": [LINK_WIKI_IMPULSE, LINK_MIT_OCW],
    },
    "SLIDE-09": {
        "headline": "Duhamel Convolution",
        "equations": [
            r"x(t) = \frac{1}{m\omega_n}\int_0^t F(\tau)\sin\omega_n(t-\tau)\,d\tau",
            r"z(t) = -\frac{1}{\omega_n}\int_0^t \ddot{y}(\tau)\sin\omega_n(t-\tau)\,d\tau"
        ],
        "takeaways": [
            "Slice $F(\\tau)$ into impulses $F(\\tau)\\,d\\tau$ and superpose delayed wavelets.",
            "For base shock $\\ddot{y}(\\tau)$, mass cancels — response depends solely on $\\omega_n$.",
        ],
        "deepDive": "Derived from Rao Ch. 4, Sec. 4.5 using linear superposition of unit impulse responses $g(t - \\tau)$.",
        "links": [LINK_WIKI_DUHAMEL, LINK_MIT_OCW],
    },
    "SLIDE-10": {
        "headline": "Dual Temporal Eras",
        "equations": [
            r"\text{Era 1 } (0 \le t \le t_0): \;\; \int_0^t F(\tau)\,g(t-\tau)\,d\tau",
            r"\text{Era 2 } (t > t_0): \;\; \int_0^{t_0} F(\tau)\,g(t-\tau)\,d\tau"
        ],
        "takeaways": [
            "Era 1 ($0 \\le t \\le t_0$): forced response yields the Primary Peak.",
            "Era 2 ($t > t_0$): $F(\\tau)=0$ freezes the limit at $t_0$ as free ringdown.",
        ],
        "deepDive": "Expanding $\\sin\\omega_n(t-\\tau)$ separates terminal state $(x(t_0), \\dot{x}(t_0))$; the SRS is $\\max(|x_1|_{\\max}, |x_2|_{\\max})$.",
        "links": [explorer_link("rect", 1.25, "Era 1 & Era 2")],
    },
    "SLIDE-11": {
        "headline": "Rectangular Pulse SRS",
        "equations": [
            r"\text{DLF}_{\text{primary}} = 2.0 \quad \left(\tfrac{t_0}{\tau_n} \ge 0.5\right)",
            r"\text{DLF}_{\text{res}} = 2\left|\sin\!\left(\frac{\pi t_0}{\tau_n}\right)\right|"
        ],
        "takeaways": [
            "Primary response hits $\\text{DLF} = 2.0$ whenever $t_0 \\ge \\tau_n/2$.",
            "Zero residual vibration occurs at integer ratios $t_0/\\tau_n = 1, 2, 3\\dots$",
        ],
        "deepDive": "At $t_0 = 1.25\\tau_n$, $\\text{DLF}_{\\text{res}} = 1.41$; at exact integer multiples $t_0/\\tau_n \\in \\mathbb{Z}^+$, both $x(t_0)=0$ and $\\dot{x}(t_0)=0$.",
        "links": [explorer_link("rect", 1.00, "Zero Residual Demo")],
    },
    "SLIDE-12": {
        "headline": "Half-Sine Pulse SRS",
        "equations": [
            r"\text{DLF}_{\max} \approx 1.77 \quad \text{at } \frac{t_0}{\tau_n} \approx 0.80",
            r"\text{DLF}_{\text{res}} = \left|\frac{2\cos(\pi t_0/\tau_n)}{1 - (2 t_0/\tau_n)^2}\right|"
        ],
        "takeaways": [
            "Primary SRS peaks at $\\text{DLF} \\approx 1.77$ near $t_0/\\tau_n = 0.80$ ($t_m = \\frac{2t_0}{1 + 2t_0/\\tau_n}$).",
            "Zero residual occurs at half-integers $t_0/\\tau_n = 1.5, 2.5, 3.5\\dots$",
        ],
        "deepDive": "At $t_0/\\tau_n = 0.5$ ($r=1$), L'Hôpital resolves the $0/0$ residual limit to $\\pi/2 \\approx 1.57$; true cancellation starts at $1.5$.",
        "links": [explorer_link("half_sine", 0.80, "Half-Sine Peak")],
    },
    "SLIDE-13": {
        "headline": "Constructing the SRS",
        "equations": [
            r"\text{Maximax SRS} = \max\!\left(\text{Primary SRS},\; \text{Residual SRS}\right)"
        ],
        "takeaways": [
            "Flexible ($0.35$) peaks in Era 2 ($1.25$); Tuned ($0.80$) & Stiff ($2.00$) peak in Era 1.",
            "Plotting $\\max|x|/\\delta_{\\text{st}}$ vs. $t_0/\\tau_n$ forms the Maximax envelope.",
        ],
        "deepDive": "Each point on the SRS summarizes the full time-history peak of an SDOF oscillator with period ratio $t_0/\\tau_n$.",
        "links": [explorer_link("half_sine", 0.80), LINK_WIKI_RESPONSE_SPEC],
    },
    "SLIDE-14": {
        "headline": "Asymptotic Limits",
        "equations": [
            r"\text{Impulsive } (t_0 \ll \tau_n): \quad \text{DLF} < 1",
            r"\text{Quasi-Static } (t_0 \gg \tau_n): \quad \text{DLF} \to 1.0"
        ],
        "takeaways": [
            "Impulsive ($t_0 \\ll \\tau_n$): short shock duration attenuates response ($\\text{DLF} < 1$).",
            "Quasi-static ($t_0 \\gg \\tau_n$): smooth pulses approach $1.0$; step stays $2.0$.",
            "Resonance peaks: $2.00$ (Rect), $1.77$ (Half-Sine), $1.52$ (Sym. Triangle).",
        ],
        "deepDive": "Isolating the Half-Sine Maximax curve provides the exact DLF lookup needed for Part III.",
        "links": [explorer_link("triangle", 0.85, "Compare 3 Pulses"), LINK_NASA_7003A],
    },
    "SLIDE-15": {
        "headline": "Closing the Design Loop",
        "equations": [
            r"F_{\text{dyn}} = 100\,\text{DLF}\!\left(\frac{t_0}{\tau_n}\right) W_{\text{eq}}",
            r"\sigma_{\max} = \frac{6 F_{\text{dyn}} l}{b d^2} \le 26\text{ ksi}"
        ],
        "takeaways": [
            "Half-Sine SRS supplies $\\text{DLF}(t_0/\\tau_n)$, breaking Slide 07's trap.",
            "Iterate trial thickness $d \\to k, \\tau_n \\to \\text{DLF} \\to \\sigma_{\\max} \\le 26\\text{ ksi}$.",
        ],
        "deepDive": "Thicker $d$ increases beam self-weight $W_{\\text{eq}}$ slightly, yet section modulus ($\\propto d^2$) reduces bending stress quadratically.",
        "links": [LINK_CASE1_PDF, explorer_link("half_sine", 0.80)],
    },
    "SLIDE-16": {
        "headline": "Stress Verification ($d = 0.60\\text{ in}$)",
        "equations": [
            r"d = 0.60\text{ in}: \quad k = 540\text{ lb/in}, \quad \frac{t_0}{\tau_n} = 9.91",
            r"\text{DLF} = 1.07 \implies \sigma_{\max} = 25.7\text{ ksi} \le 26\text{ ksi}"
        ],
        "takeaways": [
            "Trial 1 ($0.40\\text{ in}$): $\\text{DLF}=1.12 \\implies 41.3\\text{ ksi}$ (FAIL).",
            "Trial 2 ($0.50\\text{ in}$): $\\text{DLF}=1.11 \\implies 34.3\\text{ ksi}$ (FAIL).",
            "Trial 3 ($0.60\\text{ in}$): $\\text{DLF}=1.07 \\implies 25.7\\text{ ksi} \\le 26\\text{ ksi}$ (PASS).",
        ],
        "deepDive": "At $d = 0.60\\text{ in}$ ($15.24\\text{ mm}$), $W_{\\text{eq}} = 0.538\\text{ lb}$ and $F_{\\text{dyn}} = 57.6\\text{ lb}$, yielding $25,664\\text{ psi}$.",
        "links": [LINK_CASE1_PDF],
    },
    "SLIDE-17": {
        "headline": "Crane Seismic Derailment",
        "equations": [
            r"N_{\min} = m(g - S_a) > 0 \iff S_a(\tau_n) < 1.0g",
            r"\tau_n = 2.0\text{ s} \implies S_a = 0.26g \quad (N_{\min} = 0.74\,mg)"
        ],
        "takeaways": [
            "Unbolted rail contact holds only when $S_a(\\tau_n) < 1.0g$ (mass cancels).",
            "At $\\tau_n = 2.0\\text{ s}$, $S_a = 0.26g \\implies N_{\\min} = 0.74\\,mg = 18.15\\text{ kN} > 0$ (Safe).",
        ],
        "deepDive": "Evaluated on the undamped Design SRS ($\\zeta=0$: $1.30g$ plateau for $\\tau_n \\le 0.40\\text{ s}$, then $0.52g/\\tau_n$; Rao Ex. 4.17 & 4.57).",
        "links": [LINK_CASE2_PDF, LINK_WIKI_RESPONSE_SPEC],
    },
    "SLIDE-18": {
        "headline": "Crane Stiffness Ceiling",
        "equations": [
            r"\tau_n > \tau_{\text{crit}} = 0.52\text{ s} \implies k < k_{\max} = \frac{4\pi^2 m}{\tau_{\text{crit}}^2} = 365\text{ kN/m}"
        ],
        "takeaways": [
            "On $0.52g/\\tau_n$, spectral acceleration hits $1.0g$ at $\\tau_{\\text{crit}} = 0.52\\text{ s}$.",
            "Over-stiffening ($k > 365\\text{ kN/m}$) climbs into the $1.30g$ plateau and derails.",
        ],
        "deepDive": "For $m = 2,500\\text{ kg}$, maintaining girder compliance ($k < 365\\text{ kN/m}$) isolates the trolley from vertical ground shock.",
        "links": [LINK_CASE2_PDF],
    },
    "SLIDE-19A": {
        "headline": "Municipal Water Tower",
        "equations": [
            r"M_{\text{eff}} = 311,653\text{ kg}, \qquad k = 3,919.7\text{ kN/m}",
            r"\tau_n = 2\pi\sqrt{\frac{M_{\text{eff}}}{k}} = 1.7717\text{ s}"
        ],
        "takeaways": [
            "$35\\text{ m}$ hollow concrete shaft ($D_o=2.8\\text{ m}, D_i=2.2\\text{ m}$) + $265\\text{-ton}$ tank.",
            "Rayleigh mass ($M + \\frac{33}{140}m_{\\text{col}}$) yields $\\tau_n = 1.7717\\text{ s}$.",
        ],
        "deepDive": "Adapted from Rao Ex. 2.2, 2.10 & Fig. 9.49: $I = 1.8673\\text{ m}^4$, $E = 30\\text{ GPa}$, $\\omega_n = 3.546\\text{ rad/s}$.",
        "links": [LINK_CASE3_PDF, LINK_WIKI_RAYLEIGH],
    },
    "SLIDE-19B": {
        "headline": "Wind-Blast Shock Pulse",
        "equations": [
            r"F_0 = 180\text{ kN}, \quad t_0 = 1.60\text{ s}, \quad \delta_{\text{st}} = 45.92\text{ mm}",
            r"\beta = \frac{t_0}{\tau_n} = 0.9031"
        ],
        "takeaways": [
            "Half-sine blast ($F_0 = 180\\text{ kN}$, $t_0 = 1.60\\text{ s}$) gives $\\delta_{\\text{st}} = 45.92\\text{ mm}$.",
            "Period ratio $\\beta = 0.9031$ sits near the peak resonance shock regime.",
        ],
        "deepDive": "Because gust duration nearly matches $\\tau_n$, static analysis significantly underestimates dynamic sway and base moment.",
        "links": [LINK_CASE3_PDF, explorer_link("half_sine", 0.90, "Simulate beta = 0.90")],
    },
    "SLIDE-20A": {
        "headline": "Tower SRS Amplification",
        "equations": [
            r"\beta = 0.9031 \implies \text{DLF} = 1.7587",
            r"x_{\max} = \text{DLF}\cdot\delta_{\text{st}} = 80.76\text{ mm}"
        ],
        "takeaways": [
            "Primary SRS at $\\beta = 0.9031$ gives $\\text{DLF} = 1.7587$ ($+75.9\\%$ overshoot).",
            "Peak sway reaches $x_{\\max} = 80.76\\text{ mm}$ at $t_m = 1.140\\text{ s}$.",
        ],
        "deepDive": "Closed-form check: $\\text{DLF}_{\\text{primary}} = 1.7587$ governs over $\\text{DLF}_{\\text{residual}} = 1.5231$.",
        "links": [LINK_CASE3_PDF, explorer_link("half_sine", 0.90)],
    },
    "SLIDE-20B": {
        "headline": "Structural Safety Check",
        "equations": [
            r"M_{b,\max} = 11,080\text{ kN}\cdot\text{m}",
            r"\sigma_{\max} = 8.31\text{ MPa} \le 12.0\text{ MPa} \quad (\text{FS} = 1.44)"
        ],
        "takeaways": [
            "Base shear $V_{\\max} = 316.57\\text{ kN}$ produces $M_{b,\\max} = 11,080\\text{ kN}\\cdot\\text{m}$.",
            "Bending stress $\\sigma_{\\max} = 8.31\\text{ MPa} \\le 12.0\\text{ MPa}$ ($\\text{FS} = 1.44$, Safe).",
        ],
        "deepDive": "Outer-fiber flexure $\\sigma_{\\max} = M_{b,\\max}c/I$ at $c = 1.40\\text{ m}$ maintains a $44\\%$ margin below concrete working stress.",
        "links": [LINK_CASE3_PDF],
    },
    "SLIDE-21": {
        "headline": "Thank You — SRS Archive & Cheat Sheet",
        "isClosing": True,
        "equations": [
            r"m\ddot{x} + c\dot{x} + kx = F(t) \;\longrightarrow\; \mathbf{SRS}_{\max}\!\left(\frac{t_0}{\tau_n}\right)"
        ],
        "takeaways": [
            "Drop Bracket: $d = 0.60\\text{ in}$ certified at $25.7\\text{ ksi} \\le 26\\text{ ksi}$.",
            "EOT Crane: $k < 365\\text{ kN/m}$ guarantees $S_a < 1.0g$ (no derailment).",
            "Water Tower: $\\text{DLF} = 1.76$, $\\sigma_{\\max} = 8.31\\text{ MPa}$ ($\\text{FS} = 1.44$).",
        ],
        "deepDive": "Thank you for attending! Download the 2-page SRS Theory Cheat Sheet, explore the interactive SRS curve simulator, or review the three worked case studies.",
        "links": [LINK_CHEATSHEET_PDF, explorer_link("half_sine", 0.80), LINK_CASE1_PDF, LINK_CASE2_PDF, LINK_CASE3_PDF],
    },
}
