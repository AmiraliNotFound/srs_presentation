# Seismic Derailment Analysis of an Undamped Overhead Crane

## 1. Introduction & Physical Context

Overhead bridge cranes operating in industrial and nuclear facilities are typically unbolted to their supporting steel rails in the vertical direction. Because the trolley wheels rest on the rails purely under gravity, the wheel-rail interface acts as a **unilateral contact constraint**: it can resist downward compressive forces, but it cannot sustain upward tensile forces.

During a vertical seismic event, vertical ground motion excites the crane's suspension system. If the upward inertial acceleration of the crane trolley exceeds the downward acceleration of gravity, the wheel-rail normal contact force drops to zero. This results in **wheel lift-off (decoupling)** and potential **seismic derailment**.

This document presents a complete, parametrized derivation using an **undamped Single-Degree-of-Freedom (SDOF)** model and a **Shock Response Spectrum (SRS)** to determine the maximum allowable vertical suspension stiffness $k_{\max}$ that guarantees continuous rail contact.

---

## 2. System Idealization & Parameters

To capture the primary vertical bounce mode of the crane trolley during vertical ground motion, the system is idealized as an undamped SDOF oscillator subjected to vertical base excitation:

* **$m$**: Effective vertical mass of the crane trolley and payload ($\text{kg}$)
* **$k$**: Effective vertical stiffness of the crane suspension/girder assembly ($\text{N/m}$)
* **$g$**: Acceleration due to gravity ($9.81\text{ m/s}^2$)
* **$y_v(t)$**: Vertical seismic ground displacement at the support base ($\text{m}$)
* **$x(t)$**: Absolute vertical displacement of the trolley mass measured upward from static equilibrium ($\text{m}$)
* **$z(t) = x(t) - y_v(t)$**: Relative vertical displacement between the trolley mass and the supporting rail ($\text{m}$)
* **$N(t)$**: Instantaneous upward normal contact force exerted by the rail on the trolley wheels ($\text{N}$)

> **Undamped Assumption:** Structural damping is omitted ($\zeta = 0$). In seismic design, evaluating the undamped Shock Response Spectrum provides a conservative upper bound on peak inertial response while isolating the fundamental relationship between mass, stiffness, and spectral demand.

---

## 3. Equation of Motion & Contact Force Formulation

### 3.1 Static Equilibrium
Prior to the earthquake ($y_v(t) = 0, x(t) = 0$), the trolley rests motionless on the rail. The static spring deflection $\delta_{\text{st}}$ balances the gravitational weight $mg$:

$$k\,\delta_{\text{st}} = mg$$

Under static conditions, the normal contact force between the wheel and the rail equals the weight of the trolley:

$$N_{\text{st}} = mg$$

### 3.2 Dynamic Force Balance
During vertical ground motion $y_v(t)$, the total vertical force acting on the mass $m$ consists of gravity ($-mg$), the dynamic spring restoring force ($-k(x - y_v)$), and the unilateral rail reaction force. Applying Newton's Second Law in the upward vertical direction ($+x$):

$$m\,\ddot{x}_{\text{abs}}(t) = -k\big(x(t) - y_v(t)\big)$$

Assuming the wheel remains in contact with the rail, the dynamic normal contact force $N(t)$ supported through the suspension onto the rail is:

$$N(t) = mg + k\big(x(t) - y_v(t)\big)$$

Substituting $-k(x(t) - y_v(t)) = m\,\ddot{x}_{\text{abs}}(t)$ into the contact force expression yields the fundamental dynamic contact equation:

$$N(t) = m\big(g + \ddot{x}_{\text{abs}}(t)\big)$$

---

## 4. Derailment Criterion & Link to the Shock Response Spectrum (SRS)

### 4.1 Minimum Contact Force
Because the wheel is unbolted, the rail cannot pull downward on the wheel. Thus, physical contact is maintained if and only if the normal force remains strictly positive at all instants $t$:

$$N(t) > 0 \quad \forall t$$

The minimum normal contact force $N_{\min}$ occurs at the instant of peak **downward** absolute acceleration (i.e., when $\ddot{x}_{\text{abs}}(t)$ reaches its most negative value):

$$N_{\min} = m\Big(g - \max_t |\ddot{x}_{\text{abs}}(t)|\Big)$$

### 4.2 Spectral Acceleration Substitution
By definition, the **Shock Response Spectrum (SRS)**—specifically the absolute acceleration response spectrum $S_a(\tau_n)$—gives the maximum absolute acceleration experienced by an undamped SDOF oscillator of natural period $\tau_n$ subjected to a given base excitation:

$$S_a(\tau_n) \equiv \max_t |\ddot{x}_{\text{abs}}(t)|$$

Substituting $S_a$ into the minimum contact force equation eliminates the need for full time-history integration:

$$N_{\min} = m\big(g - S_a(\tau_n)\big)$$

### 4.3 Universal Acceleration Threshold
Enforcing the no-derailment condition $N_{\min} > 0$:

$$m\big(g - S_a(\tau_n)\big) > 0$$

Since $m > 0$, dividing both sides by $m$ yields a **mass-independent** safety threshold:

$$S_a(\tau_n) < 1.0\,g$$

* **If $S_a \ge 1.0\,g$:** The upward inertial force exceeds gravity ($N_{\min} \le 0$), causing the wheel to lift off the rail ($\Delta z > 0$) and derail.
* **If $S_a < 1.0\,g$:** Gravity exceeds peak inertial uplift ($N_{\min} > 0$), preserving continuous wheel-rail contact.

---

## 5. Parametrized Stiffness Sizing ($k_{\max}$)

### 5.1 Identifying the Critical Period ($\tau_{\text{crit}}$)
A typical seismic design spectrum exhibits high spectral acceleration amplification at short natural periods (stiff systems) followed by a hyperbolic decay ($S_a \propto 1/\tau_n$) at longer natural periods (flexible systems).

We define the **critical natural period** $\tau_{\text{crit}}$ as the period on the descending branch of the undamped SRS where the spectral acceleration equals exactly $1.0\,g$:

$$S_a(\tau_{\text{crit}}) = 1.0\,g$$

Because $S_a(\tau_n)$ decreases monotonically for $\tau_n > \tau_{\text{crit}}$, satisfying $S_a(\tau_n) < 1.0\,g$ requires the crane's natural period to exceed this critical boundary:

$$\tau_n > \tau_{\text{crit}}$$

### 5.2 Closed-Form Stiffness Ceiling
For an undamped SDOF system, the natural circular frequency $\omega_n$ and natural period $\tau_n$ are governed solely by mass $m$ and stiffness $k$:

$$\omega_n = \sqrt{\frac{k}{m}} \quad \Longrightarrow \quad \tau_n = \frac{2\pi}{\omega_n} = 2\pi\sqrt{\frac{m}{k}}$$

Substituting $\tau_n$ into the period requirement $\tau_n > \tau_{\text{crit}}$:

$$2\pi\sqrt{\frac{m}{k}} > \tau_{\text{crit}}$$

Squaring both sides (all terms are strictly positive) and solving for $k$:

$$\frac{4\pi^2 m}{k} > \tau_{\text{crit}}^2 \quad \Longrightarrow \quad k < \frac{4\pi^2 m}{\tau_{\text{crit}}^2}$$

Thus, the **maximum allowable vertical stiffness** $k_{\max}$ is given in closed parametrized form by:

$$k_{\max} = \frac{4\pi^2 m}{\tau_{\text{crit}}^2}$$

### 5.3 Physical Interpretation & Scaling Laws
This closed-form expression highlights a counter-intuitive structural engineering principle: **stiffening the vertical suspension increases seismic derailment risk**.

| Parameter Change | Effect on $k_{\max}$ | Physical Explanation |
| :--- | :--- | :--- |
| **Increase Mass ($m$)** | Increases linearly ($k_{\max} \propto m$) | A heavier trolley requires a stiffer spring to maintain the same long natural period $\tau_n$. |
| **Increase Critical Period ($\tau_{\text{crit}}$)** | Decreases quadratically ($k_{\max} \propto 1/\tau_{\text{crit}}^2$) | Earthquakes with rich low-frequency energy push the $1.0\,g$ boundary to longer periods, demanding much softer isolation springs. |
| **Increase Stiffness ($k > k_{\max}$)** | **Causes Derailment** | Shifts $\tau_n$ into the short-period resonant plateau where $S_a \ge 1.0\,g$. |

---

## 6. Worked Numerical Example

### 6.1 Problem Parameters
* **Trolley Mass:** $m = 2500\text{ kg}$
* **Gravitational Acceleration:** $g = 9.81\text{ m/s}^2$
* **Undamped Design SRS:**
  $$S_a(\tau_n) = \begin{cases} 1.30\,g, & \tau_n \le 0.40\text{ s} \\[6pt] \dfrac{0.52\,g}{\tau_n}, & \tau_n > 0.40\text{ s} \end{cases}$$

### 6.2 Step-by-Step Calculation

1. **Determine Critical Period ($\tau_{\text{crit}}$):**
   In the constant-acceleration plateau ($\tau_n \le 0.40\text{ s}$), $S_a = 1.30\,g > 1.0\,g$, which violates the contact criterion. Setting $S_a(\tau_{\text{crit}}) = 1.0\,g$ along the descending branch ($\tau_n > 0.40\text{ s}$):
   $$\frac{0.52\,g}{\tau_{\text{crit}}} = 1.0\,g \implies \tau_{\text{crit}} = 0.52\text{ s}$$

2. **Calculate Stiffness Ceiling ($k_{\max}$):**
   Substitute $m = 2500\text{ kg}$ and $\tau_{\text{crit}} = 0.52\text{ s}$ into the parametrized stiffness equation:
   $$k_{\max} = \frac{4\pi^2 (2500\text{ kg})}{(0.52\text{ s})^2} = \frac{98,696.04\text{ kg}}{0.2704\text{ s}^2} \approx 365,000\text{ N/m} = 365\text{ kN/m}$$

3. **Design Verification (Flexible Case Check):**
   Suppose we select a flexible suspension with $k = 24.67\text{ kN/m}$ (yielding $\tau_n = 2.0\text{ s} > 0.52\text{ s}$):
   $$S_a(2.0\text{ s}) = \frac{0.52\,g}{2.0} = 0.26\,g < 1.0\,g$$
   $$N_{\min} = m(g - 0.26\,g) = 0.74\,mg = 18.15\text{ kN} > 0 \quad (\text{Safe Contact Maintained})$$

### 6.3 Summary Design Rule
To prevent seismic derailment for this crane and seismic spectrum, the vertical suspension stiffness must be designed strictly below the stiffness ceiling:

$$k < 365\text{ kN/m}$$