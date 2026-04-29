import streamlit as st
import numpy as np
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Intermodulation Distortion (2-Tone)",
    page_icon="📡",
    layout="wide"
)

# Title and explanation
st.title("📡 Intermodulation Distortion (2-Tone Test)")

col_title, col_help = st.columns([8, 1])
with col_title:
    st.markdown("""
This page demonstrates **Intermodulation Distortion (IMD)** by applying a **two-tone input signal** to the non-linear polynomial system:
$$ y(t) = a_1 x(t) + a_2 x^2(t) + a_3 x^3(t) $$

When the input contains two frequencies ($f_1$ and $f_2$), the non-linear terms generate new frequencies (intermodulation products) that were not present in the input. 
These products often fall very close to the fundamental frequencies and cannot be easily filtered out.
* **$a_2$ (Quadratic)** generates **IM2** products at $|f_1 \pm f_2|$ and $2f_{1,2}$.
* **$a_3$ (Cubic)** generates **IM3** products at $2f_1 - f_2$ and $2f_2 - f_1$ which are especially problematic in narrow-band systems.
""")
with col_help:
    with st.popover("❓ Help"):
        st.markdown(r"""
## How to use this page

### 1. Set the input signal
- **fc**: Center frequency of the two tones [Hz].
- **Δf**: Frequency spacing between the two tones. Sets $f_1 = f_c - \Delta f/2$ and $f_2 = f_c + \Delta f/2$.
- **Ain**: Peak amplitude per tone [V] — both tones have the same amplitude.
- **fs**: Sampling frequency — keep it well above $2 f_c$.

### 2. Adjust the system coefficients
| Coefficient | Effect |
|---|---|
| `a1` | Linear gain applied to both tones. |
| `a2` | Generates **IM2** products at $f_2-f_1$ and $f_1+f_2$. |
| `a3` | Generates **IM3** products at $2f_1-f_2$ and $2f_2-f_1$ — the most critical in RF systems. |

### 3. Read the plots
- **Time Domain**: Notice the beating envelope of the two-tone signal. Distortion in the output is visible when `a2` or `a3` ≠ 0.
- **Output Spectrum**: IM3 products appear just outside the two fundamental tones. The grey dashed line shows the ideal (linear) output.
- **IIP3 Graph**: Shows the fundamental (slope 1) and IM3 (slope 3) extrapolated lines. Their intersection is the IIP3.
  - The **orange dots** mark your current operating power on both curves.
  - The **black star** marks the IIP3 point.

### 4. Key concept: IIP3
The IIP3 is a figure of merit for linearity. A **higher IIP3** means the device can handle stronger signals before intermodulation becomes significant.

> ⚠️ IIP3 is a **theoretical extrapolation** — it cannot actually be reached because the device saturates first.
        """)

# --- Sidebar ---

st.sidebar.header("⚙️ Control Parameters")

st.sidebar.subheader("Signal Configuration")
fc = st.sidebar.number_input("Center Frequency (fc) [Hz]", min_value=10.0, max_value=1e6, value=1000.0, step=100.0)
delta_f = st.sidebar.number_input("Tone Spacing (\u0394f) [Hz]", min_value=1.0, max_value=fc/2, value=100.0, step=10.0)
Ain = st.sidebar.number_input("Input Amplitude per Tone (Ain) [V]", min_value=0.01, max_value=100.0, value=1.0, step=0.1)

f1 = fc - delta_f / 2
f2 = fc + delta_f / 2

fs = st.sidebar.number_input("Sampling Frequency (fs) [Hz]", min_value=float(fc*5), max_value=100e6, value=float(fc*20), step=1000.0)

st.sidebar.subheader("System Coefficients")
a1 = st.sidebar.number_input("a1 (Linear)", min_value=-100.0, max_value=100.0, value=1.0, step=0.1, format="%.3e")
a2 = st.sidebar.number_input("a2 (Quadratic - IM2)", min_value=-100.0, max_value=100.0, value=0.0, step=1e-3, format="%.3e")
a3 = st.sidebar.number_input("a3 (Cubic - IM3)", min_value=-100.0, max_value=100.0, value=0.0, step=1e-3, format="%.3e")

st.sidebar.markdown("---")
st.sidebar.markdown("**Author:** Fernando Muñoz Chavero")

# --- Processing Logic ---
# To get good spectral resolution, we need to capture multiple beats.
# The beat period is 1 / delta_f. Let's capture at least 10 beats.
num_beats = 10
duracion = num_beats / delta_f

num_puntos = int(duracion * fs)
if num_puntos > 1000000:
    num_puntos = 1000000
    duracion = num_puntos / fs

# Time vector
t = np.arange(0, duracion, 1/fs)
N = len(t)

# Generate perfect two-tone input signal (using cos to match theoretical standard formulas)
x = Ain * np.cos(2 * np.pi * f1 * t) + Ain * np.cos(2 * np.pi * f2 * t)

# Apply the non-linear polynomial model
y = a1 * x + a2 * (x**2) + a3 * (x**3)

# Calculate FFT
X_fft = np.fft.rfft(x) / N
Y_fft = np.fft.rfft(y) / N
Y_ideal_fft = np.fft.rfft(a1 * x) / N
f_eje = np.fft.rfftfreq(N, d=1/fs)

X_mag = np.abs(X_fft) * 2
X_mag[0] /= 2
Y_mag = np.abs(Y_fft) * 2
Y_mag[0] /= 2
Y_ideal_mag = np.abs(Y_ideal_fft) * 2
Y_ideal_mag[0] /= 2

if N % 2 == 0:
    X_mag[-1] /= 2
    Y_mag[-1] /= 2
    Y_ideal_mag[-1] /= 2

PISO_RUIDO_DB = -100.0
voltaje_minimo = 10**(PISO_RUIDO_DB / 20)

X_mag_db = 20 * np.log10(np.maximum(X_mag, voltaje_minimo))
Y_mag_db = 20 * np.log10(np.maximum(Y_mag, voltaje_minimo))
Y_ideal_mag_db = 20 * np.log10(np.maximum(Y_ideal_mag, voltaje_minimo))

# --- Visualization ---
# Prepare time-domain data (show ~3 beats to clearly see the envelope)
t_max_plot = 3 / delta_f
mask_t = t <= t_max_plot
t_plot = t[mask_t]
x_plot = x[mask_t]
y_plot = y[mask_t]

# Frequency axis range: up to 4*fc to show all relevant IMD products
f_max_plot = 4 * fc
mask_f = f_eje <= f_max_plot
f_plot = f_eje[mask_f]
X_mag_db_plot = X_mag_db[mask_f]
Y_mag_db_plot = Y_mag_db[mask_f]
Y_ideal_mag_db_plot = Y_ideal_mag_db[mask_f]

factor_freq = 1e3 if fc >= 1000 else 1.0
unidad_freq = "kHz" if fc >= 1000 else "Hz"

factor_tiempo = 1e3 if t_max_plot < 1 else 1.0
unidad_tiempo = "ms" if t_max_plot < 1 else "s"

# Layout in 2 columns
col1, col2 = st.columns(2)

# Row 1: Time domain
with col1:
    fig_t_in = go.Figure()
    fig_t_in.add_trace(go.Scatter(x=t_plot * factor_tiempo, y=x_plot, mode='lines', name='x(t)', line=dict(color='#1f77b4', width=2)))
    fig_t_in.update_layout(
        title="Input 2-Tone Signal",
        xaxis_title=f"Time [{unidad_tiempo}]",
        yaxis_title="Amplitude [V]",
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40)
    )
    st.plotly_chart(fig_t_in, use_container_width=True)

with col2:
    fig_t_out = go.Figure()
    y_ideal_plot = a1 * x_plot
    fig_t_out.add_trace(go.Scatter(x=t_plot * factor_tiempo, y=y_ideal_plot, mode='lines', name='Ideal (a1·x)', line=dict(color='gray', dash='dash', width=1.5)))
    fig_t_out.add_trace(go.Scatter(x=t_plot * factor_tiempo, y=y_plot, mode='lines', name='Real y(t)', line=dict(color='#d62728', width=2.5)))
    
    fig_t_out.update_layout(
        title="Output Signal",
        xaxis_title=f"Time [{unidad_tiempo}]",
        yaxis_title="Amplitude [V]",
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_t_out, use_container_width=True)

# Row 2: Frequency Domain
y_max_f = max(10.0, np.max(Y_mag_db_plot) + 10)

with col1:
    fig_f_in = go.Figure()
    fig_f_in.add_trace(go.Scatter(x=f_plot / factor_freq, y=X_mag_db_plot, mode='lines', name='|X(f)|', fill='tozeroy', line=dict(color='#1f77b4', width=2)))
    fig_f_in.update_layout(
        title="Input Spectrum (2 Tones)",
        xaxis_title=f"Frequency [{unidad_freq}]",
        yaxis_title="Magnitude [dBV]",
        yaxis_range=[PISO_RUIDO_DB, y_max_f],
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40)
    )
    st.plotly_chart(fig_f_in, use_container_width=True)

with col2:
    fig_f_out = go.Figure()
    fig_f_out.add_trace(go.Scatter(x=f_plot / factor_freq, y=Y_ideal_mag_db_plot, mode='lines', name='Ideal |Y(f)|', line=dict(color='gray', dash='dash', width=1.5)))
    fig_f_out.add_trace(go.Scatter(x=f_plot / factor_freq, y=Y_mag_db_plot, mode='lines', name='Real |Y(f)|', fill='tozeroy', line=dict(color='#d62728', width=2.5)))
    
    # Add annotations for IM products if they are significantly above noise floor
    VIM3_approx = abs(0.75 * a3 * (Ain**3))
    if VIM3_approx > voltaje_minimo * 10:
        f_im3_1 = 2*f1 - f2
        f_im3_2 = 2*f2 - f1
        fig_f_out.add_annotation(x=f_im3_1/factor_freq, y=20*np.log10(VIM3_approx), text="IM3", showarrow=True, arrowhead=1, ax=0, ay=-30)
        fig_f_out.add_annotation(x=f_im3_2/factor_freq, y=20*np.log10(VIM3_approx), text="IM3", showarrow=True, arrowhead=1, ax=0, ay=-30)
    
    fig_f_out.update_layout(
        title="Output Spectrum (Intermodulation)",
        xaxis_title=f"Frequency [{unidad_freq}]",
        yaxis_title="Magnitude [dBV]",
        yaxis_range=[PISO_RUIDO_DB, y_max_f],
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_f_out, use_container_width=True)


# --- Intermodulation Metrics ---
st.markdown("---")
st.subheader("📊 Intermodulation Distortion Analysis")

# Theoretical Calculations
# When x(t) = A cos(w1 t) + A cos(w2 t)
V_fund = abs(a1 * Ain + (9/4) * a3 * (Ain**3))
V_IM2 = abs(a2 * (Ain**2))             # At f2-f1 and f1+f2
V_IM3 = abs((3/4) * a3 * (Ain**3))     # At 2f1-f2 and 2f2-f1

if V_fund > 0:
    IM2_pct = (V_IM2 / V_fund) * 100
    IM3_pct = (V_IM3 / V_fund) * 100
else:
    IM2_pct = IM3_pct = 0.0

col_m1, col_m2 = st.columns(2)
col_m1.metric("IM2 (2nd Order Intermodulation)", f"{IM2_pct:.4f} %")
col_m2.metric("IM3 (3rd Order Intermodulation)", f"{IM3_pct:.4f} %")

with st.expander("How are these values calculated?"):
    st.markdown(r"""
When a two-tone signal $x(t) = A_{in} \cos(\omega_1 t) + A_{in} \cos(\omega_2 t)$ passes through the non-linear system $y = a_1 x + a_2 x^2 + a_3 x^3$:

1. **Linear Term ($a_1 x$)** amplifies the fundamentals at $\omega_1$ and $\omega_2$ by $a_1$.
2. **Quadratic Term ($a_2 x^2$)** generates the **IM2** products. Using the identity $\cos(A)\cos(B) = \frac{1}{2}[\cos(A+B) + \cos(A-B)]$, it creates components at:
   - Baseband/Difference: $|\omega_1 - \omega_2|$ with amplitude $a_2 A_{in}^2$
   - Sum frequencies: $\omega_1 + \omega_2$ with amplitude $a_2 A_{in}^2$
   - Second harmonics: $2\omega_1$, $2\omega_2$ with amplitude $\frac{1}{2} a_2 A_{in}^2$
3. **Cubic Term ($a_3 x^3$)** generates the **IM3** products. It produces components at $2\omega_1 \pm \omega_2$ and $2\omega_2 \pm \omega_1$. The most critical ones are those close to the fundamentals:
   - $2\omega_1 - \omega_2$ with amplitude $\frac{3}{4} a_3 A_{in}^3$
   - $2\omega_2 - \omega_1$ with amplitude $\frac{3}{4} a_3 A_{in}^3$
   - It also causes gain compression/expansion on the fundamentals, adding $\frac{9}{4} a_3 A_{in}^3$ to their amplitude.

Therefore, the relative distortion percentages are calculated as the ratio of the IM product amplitude over the fundamental amplitude $V_{fund}$.
    """)

# --- IIP3 Point Plot ---
st.markdown("---")
st.subheader("📈 Third-Order Intercept Point (IIP3)")
st.markdown("""
The **IIP3** is a theoretical input power level where the ideal extrapolated linear fundamental output power equals the extrapolated IM3 output power.
""")

R_system = 50.0
def voltage_to_dbm(A):
    P_W = (A**2) / (2 * R_system)
    P_W = np.maximum(P_W, 1e-15)
    return 10 * np.log10(P_W * 1000)

A_IIP3 = None
P_IIP3_in_dbm = None
P_IIP3_out_dbm = None

# IIP3 calculation
if a1 != 0 and a3 != 0:
    # At IIP3: |a1| * A = (3/4) * |a3| * A^3  =>  A^2 = (4/3) * |a1/a3|
    A_IIP3 = np.sqrt((4/3) * abs(a1 / a3))
    P_IIP3_in_dbm = voltage_to_dbm(A_IIP3)
    P_IIP3_out_dbm = voltage_to_dbm(abs(a1 * A_IIP3)) # The theoretical intersection is on the ideal linear line

if A_IIP3 is not None:
    A_max_iip3 = A_IIP3 * 2.0  # Sweep up to past IIP3
else:
    A_max_iip3 = Ain * 5.0

A_sweep_iip3 = np.linspace(1e-4, A_max_iip3, 200)
Pin_sweep_dbm = voltage_to_dbm(A_sweep_iip3)

# Ideal Fundamental Power (Slope 1 -> 1dB/dB)
Pout_fund_ideal_dbm = voltage_to_dbm(abs(a1 * A_sweep_iip3))

# Ideal IM3 Power (Slope 3 -> 3dB/dB)
Pout_im3_ideal_dbm = voltage_to_dbm(abs(0.75 * a3 * (A_sweep_iip3**3)))

# Current operating powers
Pin_current_dbm = voltage_to_dbm(Ain)
Pout_fund_current_dbm = voltage_to_dbm(abs(a1 * Ain))
Pout_im3_current_dbm = voltage_to_dbm(abs(0.75 * a3 * (Ain**3))) if a3 != 0 else -100

col_iip3_1, col_iip3_2 = st.columns([2, 1])

with col_iip3_1:
    fig_iip3 = go.Figure()

    # Fundamental curve
    fig_iip3.add_trace(go.Scatter(x=Pin_sweep_dbm, y=Pout_fund_ideal_dbm, mode='lines', name='Fundamental (Slope 1)', line=dict(color='blue')))
    
    if a3 != 0:
        # IM3 curve
        fig_iip3.add_trace(go.Scatter(x=Pin_sweep_dbm, y=Pout_im3_ideal_dbm, mode='lines', name='IM3 (Slope 3)', line=dict(color='red')))

    # Current operating point
    fig_iip3.add_trace(go.Scatter(x=[Pin_current_dbm, Pin_current_dbm], y=[Pout_fund_current_dbm, Pout_im3_current_dbm], mode='markers', name='Current Operation', marker=dict(color='orange', size=10, symbol='circle', line=dict(color='black', width=1))))

    # IIP3 point
    if P_IIP3_in_dbm is not None:
        fig_iip3.add_trace(go.Scatter(x=[P_IIP3_in_dbm], y=[P_IIP3_out_dbm], mode='markers', name='IIP3 Point', marker=dict(color='black', size=14, symbol='star')))
        fig_iip3.add_annotation(x=P_IIP3_in_dbm, y=P_IIP3_out_dbm, text="IIP3", showarrow=True, arrowhead=1, ax=-40, ay=30)

    fig_iip3.update_layout(
        title="Third-Order Intercept Point (IIP3) Extrapolation",
        xaxis_title="Input Power per Tone [dBm] (50Ω)",
        yaxis_title="Output Power [dBm] (50Ω)",
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01, bgcolor="rgba(255,255,255,0.8)")
    )
    
    # Constrain y-axis to a reasonable view avoiding -infinity
    y_min_plot = max(np.min(Pout_fund_ideal_dbm), np.min(Pout_im3_ideal_dbm) if a3!=0 else -100) - 10
    y_max_plot = max(np.max(Pout_fund_ideal_dbm), np.max(Pout_im3_ideal_dbm) if a3!=0 else -100) + 10
    if P_IIP3_out_dbm is not None:
        fig_iip3.update_yaxes(range=[y_min_plot, P_IIP3_out_dbm + 20])
        fig_iip3.update_xaxes(range=[np.min(Pin_sweep_dbm), P_IIP3_in_dbm + 10])

    st.plotly_chart(fig_iip3, use_container_width=True)

with col_iip3_2:
    with st.expander("How are the IIP3 parameters calculated?", expanded=True):
        st.markdown("### 📐 IIP3 — Theory & Calculation")

        st.markdown(r"""
#### The two curves on the plot

In a weakly non-linear system driven by a two-tone signal
$x(t) = A\cos(\omega_1 t) + A\cos(\omega_2 t)$, the output contains:

| Product | Frequency | Amplitude |
|---|---|---|
| **Fundamental** | $f_1$, $f_2$ | $\|a_1\| A$ |
| **IM3** (close-in) | $2f_1-f_2$, $2f_2-f_1$ | $\frac{3}{4}\|a_3\| A^3$ |

#### Slopes in the dBm–dBm plot

Because output power scales as $A^n$ (i.e. as $P_{in}^{n/2}$ in linear, or $n$ dB per dB in log scale):

* **Fundamental**: slope **1 dB/dB** — a straight line.
* **IM3**: slope **3 dB/dB** — rises three times faster.

When extrapolated, these two ideal lines cross at the **Third-Order Intercept Point**.

#### Analytical formula

At the intercept, their amplitudes are equal:
$$|a_1| A_{IIP3} = \frac{3}{4}|a_3| A_{IIP3}^3$$
$$\Rightarrow \boxed{A_{IIP3} = \sqrt{\frac{4}{3}\left|\frac{a_1}{a_3}\right|}}$$
        """)

        if P_IIP3_in_dbm is not None:
            st.success(f"""
**Intercept Point (current coefficients)**

$A_{{IIP3}}$ = `{A_IIP3:.4f} V` (peak amplitude)

**IIP3 (input)** = `{P_IIP3_in_dbm:.2f} dBm`  
**OIP3 (output)** = `{P_IIP3_out_dbm:.2f} dBm`
            """)
        else:
            st.info("Set both $a_1 \\neq 0$ and $a_3 \\neq 0$ to see the IIP3.")

        st.warning(r"""
⚠️ **Important note on the graph**

Both the **Fundamental** and **IM3** curves shown are **ideal extrapolations**:

* The **Fundamental** grows as $|a_1| A$ (slope 1) — ignoring the $\frac{9}{4}a_3 A^3$ gain-compression term.
* The **IM3** grows as $\frac{3}{4}|a_3| A^3$ (slope 3) — ignoring higher-order corrections.

In a real device both curves eventually saturate and deviate from these straight lines.  
Therefore, **IIP3 is a purely theoretical intercept point obtained by extrapolation**, not an actual operating point that can be reached in practice.
        """)

# --- Current Operating Point (always visible, below the graph) ---
st.markdown("#### 🔵 Current Operating Point")
cop_c1, cop_c2, cop_c3 = st.columns(3)
cop_c1.metric("Pin (per tone)", f"{Pin_current_dbm:.2f} dBm")
cop_c2.metric("Pout (Fundamental)", f"{Pout_fund_current_dbm:.2f} dBm")
if a3 != 0:
    cop_c3.metric("Pout (IM3)", f"{Pout_im3_current_dbm:.2f} dBm")


