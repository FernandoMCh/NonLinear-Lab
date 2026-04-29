import streamlit as st
import numpy as np
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Non-Linear Distortion Visualizer",
    page_icon="📡",
    layout="wide"
)

# Title and explanation
st.title("📡 Non-Linear Harmonic Distortion Visualizer")

col_title, col_help = st.columns([8, 1])
with col_title:
    st.markdown("""
This educational application demonstrates how a non-linear system modeled by a polynomial power series introduces harmonic distortion.
The system equation is:
$$ y(t) = a_1 x(t) + a_2 x^2(t) + a_3 x^3(t) $$

* **$a_1$ (Linear)**: Amplifies or attenuates the fundamental input signal.
* **$a_2$ (Quadratic)**: Introduces asymmetry in the time-domain signal. Generates even-order harmonics (e.g., **HD2** at $2f_1$) and a direct current (DC) component.
* **$a_3$ (Cubic)**: Causes gain compression (or expansion). Generates odd-order harmonics (e.g., **HD3** at $3f_1$).
""")
with col_help:
    with st.popover("❓ Help"):
        st.markdown(r"""
## How to use this page

### 1. Set the input signal
- **f1**: Fundamental frequency of the sine wave input.
- **Ain**: Peak amplitude of the input signal (V).
- **fs**: Sampling frequency — keep it at least 10× f1 for accurate spectra.

### 2. Adjust the system coefficients
| Coefficient | Effect |
|---|---|
| `a1` | Linear gain. The ideal output is simply `a1 · x`. |
| `a2` | Generates **even-order** products: a DC offset and **HD2** at $2f_1$. |
| `a3` | Generates **odd-order** products: **HD3** at $3f_1$ and **gain compression** when negative. |

### 3. Read the plots
- **Time Domain**: Compare the real (red) and ideal (grey dashed) output.
- **Spectra**: Identify harmonic peaks at $2f_1$ (HD2) and $3f_1$ (HD3).
- **Transfer Curve**: The green band shows the actual input range; deviation from the straight line means distortion.
- **Gain Compression (P1dB)**: The orange dot is your current operating power; the red star marks P1dB.
  - P1dB only appears when `a1` and `a3` have **opposite signs**.

### 4. Expand the panels
- **"How are these values calculated?"**: Full derivation of HD2, HD3, THD.
- **"How is the Power in dBm calculated?"**: Step-by-step conversion from peak voltage to dBm.
        """)

# --- Sidebar ---
st.sidebar.header("⚙️ Control Parameters")

st.sidebar.subheader("Signal Configuration")
f1 = st.sidebar.number_input("Fundamental Frequency (f1) [Hz]", min_value=1.0, max_value=1e6, value=1000.0, step=100.0)
Ain = st.sidebar.number_input("Input Amplitude (Ain) [V]", min_value=0.1, max_value=100.0, value=1.0, step=0.1)
fs = st.sidebar.number_input("Sampling Frequency (fs) [Hz]", min_value=float(f1*2.1), max_value=100e6, value=float(f1*20), step=1000.0)

st.sidebar.subheader("System Coefficients")
a1 = st.sidebar.number_input("a1 (Linear)", min_value=-100.0, max_value=100.0, value=1.0, step=0.1, format="%.3e")
a2 = st.sidebar.number_input("a2 (Quadratic - HD2)", min_value=-100.0, max_value=100.0, value=0.0, step=1e-3, format="%.3e")
a3 = st.sidebar.number_input("a3 (Cubic - HD3)", min_value=-100.0, max_value=100.0, value=0.0, step=1e-3, format="%.3e")

st.sidebar.markdown("---")
st.sidebar.markdown("**Author:** Fernando Muñoz Chavero")

# --- Processing Logic ---
# To get good spectral resolution, we generate a reasonable number of cycles
num_ciclos_fft = 1000
duracion = num_ciclos_fft / f1
# Adjust duration to avoid overloading if fs is very high, max 1M points
num_puntos = int(duracion * fs)
if num_puntos > 1000000:
    num_puntos = 1000000
    duracion = num_puntos / fs

# Time vector
t = np.arange(0, duracion, 1/fs)
N = len(t)

# Generate perfect sine wave input signal
x = Ain * np.sin(2 * np.pi * f1 * t)

# Apply the non-linear polynomial model
y = a1 * x + a2 * (x**2) + a3 * (x**3)

# Calculate FFT
# numpy.fft.rfft returns N/2 + 1 points as it is optimized for real signals
X_fft = np.fft.rfft(x) / N
Y_fft = np.fft.rfft(y) / N
Y_ideal_fft = np.fft.rfft(a1 * x) / N
f_eje = np.fft.rfftfreq(N, d=1/fs)

# Convert to magnitude (single-sided scale, multiply by 2 except for DC/Nyquist component)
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

# Avoid logs of zero using a noise floor of 1e-10 V (theoretical -200 dBV)
PISO_RUIDO_DB = -100.0
voltaje_minimo = 10**(PISO_RUIDO_DB / 20)

X_mag_db = 20 * np.log10(np.maximum(X_mag, voltaje_minimo))
Y_mag_db = 20 * np.log10(np.maximum(Y_mag, voltaje_minimo))
Y_ideal_mag_db = 20 * np.log10(np.maximum(Y_ideal_mag, voltaje_minimo))

# --- Visualization ---
# Prepare time-domain data (show only ~3 cycles)
t_max_plot = 3 / f1
mask_t = t <= t_max_plot
t_plot = t[mask_t]
x_plot = x[mask_t]
y_plot = y[mask_t]

# Frequency axis range: up to 5*f1 to show HD2, HD3 well with some margin
f_max_plot = 5 * f1
mask_f = f_eje <= f_max_plot
f_plot = f_eje[mask_f]
X_mag_db_plot = X_mag_db[mask_f]
Y_mag_db_plot = Y_mag_db[mask_f]
Y_ideal_mag_db_plot = Y_ideal_mag_db[mask_f]

# Modify units for plots based on f1
factor_freq = 1e3 if f1 >= 1000 else 1.0
unidad_freq = "kHz" if f1 >= 1000 else "Hz"

factor_tiempo = 1e3 if f1 >= 1 else 1.0
unidad_tiempo = "ms" if f1 >= 1 else "s"

# Layout in 2 columns
col1, col2 = st.columns(2)

# Row 1: Time domain
with col1:
    fig_t_in = go.Figure()
    fig_t_in.add_trace(go.Scatter(x=t_plot * factor_tiempo, y=x_plot, mode='lines', name='x(t)', line=dict(color='#1f77b4', width=2)))
    fig_t_in.update_layout(
        title="Input Signal (Time Domain)",
        xaxis_title=f"Time [{unidad_tiempo}]",
        yaxis_title="Amplitude [V]",
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40)
    )
    st.plotly_chart(fig_t_in, use_container_width=True)

with col2:
    fig_t_out = go.Figure()
    
    # Ideal signal (with a2=0, a3=0 -> y = a1*x)
    y_ideal_plot = a1 * x_plot
    fig_t_out.add_trace(go.Scatter(x=t_plot * factor_tiempo, y=y_ideal_plot, mode='lines', name='Ideal (a1·x)', line=dict(color='gray', dash='dash', width=1.5)))
    
    # Real signal (distorted)
    fig_t_out.add_trace(go.Scatter(x=t_plot * factor_tiempo, y=y_plot, mode='lines', name='Real y(t)', line=dict(color='#d62728', width=2.5)))
    
    fig_t_out.update_layout(
        title="Output Signal (Time Domain)",
        xaxis_title=f"Time [{unidad_tiempo}]",
        yaxis_title="Amplitude [V]",
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_t_out, use_container_width=True)

# Row 2: Frequency Domain
# Use dynamic re-range for the Y axis
y_max_f = max(10.0, np.max(Y_mag_db_plot) + 10)

with col1:
    fig_f_in = go.Figure()
    fig_f_in.add_trace(go.Scatter(x=f_plot / factor_freq, y=X_mag_db_plot, mode='lines', name='|X(f)|', fill='tozeroy', line=dict(color='#1f77b4', width=2)))
    fig_f_in.update_layout(
        title="Input Spectrum",
        xaxis_title=f"Frequency [{unidad_freq}]",
        yaxis_title="Magnitude [dBV]",
        yaxis_range=[PISO_RUIDO_DB, y_max_f],
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40)
    )
    st.plotly_chart(fig_f_in, use_container_width=True)

with col2:
    fig_f_out = go.Figure()
    # Ideal Output Spectrum
    fig_f_out.add_trace(go.Scatter(x=f_plot / factor_freq, y=Y_ideal_mag_db_plot, mode='lines', name='Ideal |Y(f)|', line=dict(color='gray', dash='dash', width=1.5)))
    # Real Output Spectrum
    fig_f_out.add_trace(go.Scatter(x=f_plot / factor_freq, y=Y_mag_db_plot, mode='lines', name='Real |Y(f)|', fill='tozeroy', line=dict(color='#d62728', width=2.5)))
    fig_f_out.update_layout(
        title="Output Spectrum",
        xaxis_title=f"Frequency [{unidad_freq}]",
        yaxis_title="Magnitude [dBV]",
        yaxis_range=[PISO_RUIDO_DB, y_max_f],
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_f_out, use_container_width=True)

# --- Distortion Metrics ---
st.markdown("---")
st.subheader("📊 Harmonic Distortion Analysis")

# Theoretical Calculation
V1 = abs(a1 * Ain + 0.75 * a3 * (Ain**3))
V2 = abs(0.5 * a2 * (Ain**2))
V3 = abs(0.25 * a3 * (Ain**3))

if V1 > 0:
    HD2_pct = (V2 / V1) * 100
    HD3_pct = (V3 / V1) * 100
    THD_pct = (np.sqrt(V2**2 + V3**2) / V1) * 100
else:
    HD2_pct = HD3_pct = THD_pct = 0.0

col_m1, col_m2, col_m3 = st.columns(3)
col_m1.metric("HD2 (2nd Harmonic Distortion)", f"{HD2_pct:.4f} %")
col_m2.metric("HD3 (3rd Harmonic Distortion)", f"{HD3_pct:.4f} %")
col_m3.metric("THD (Total Harmonic Distortion)", f"{THD_pct:.4f} %")

with st.expander("How are these values calculated?"):
    st.markdown(r"""
When a pure sine wave signal $x(t) = A_{in} \cos(\omega t)$ is introduced into a non-linear system $y = a_1 x + a_2 x^2 + a_3 x^3$, 
the trigonometric powers generate harmonic frequency components according to the following identities:
* $\cos^2(\omega t) = \frac{1}{2} + \frac{1}{2}\cos(2\omega t)$
* $\cos^3(\omega t) = \frac{3}{4}\cos(\omega t) + \frac{1}{4}\cos(3\omega t)$

Substituting this into the polynomial equation and grouping terms by frequency, the theoretical peak amplitudes at the output $y(t)$ are:
* **Fundamental ($V_1$ at $f_1$)**: $\left| a_1 A_{in} + \frac{3}{4} a_3 A_{in}^3 \right|$
* **Second Harmonic ($V_2$ at $2f_1$)**: $\left| \frac{1}{2} a_2 A_{in}^2 \right|$
* **Third Harmonic ($V_3$ at $3f_1$)**: $\left| \frac{1}{4} a_3 A_{in}^3 \right|$

Distortion metrics are defined as the amplitude ratio of each harmonic (or all together) with respect to the fundamental amplitude:
* **HD2** $= \frac{V_2}{V_1} \times 100\%$
* **HD3** $= \frac{V_3}{V_1} \times 100\%$
* **THD (Total Harmonic Distortion)** $= \frac{\sqrt{V_2^2 + V_3^2}}{V_1} \times 100\%$

*(Note: In a general case, THD includes an infinite series of harmonics, but in a model strictly restricted to a cubic polynomial, harmonics of order greater than 3 are zero, simplifying the error summation).*
    """)

# --- Row 3: Transfer Characteristic ---
st.markdown("---")
st.subheader("Transfer Characteristic ($y$ vs $x$)")

# Generate the theoretical polynomial curve for an extended input range for context
x_trans = np.linspace(-Ain * 1.5, Ain * 1.5, 500)
y_trans = a1 * x_trans + a2 * (x_trans**2) + a3 * (x_trans**3)

col_trans1, col_trans2, col_trans3 = st.columns([1, 4, 1])

with col_trans2:
    fig_trans = go.Figure()
    
    # Purely linear reference line
    fig_trans.add_trace(go.Scatter(x=x_trans, y=a1*x_trans, mode='lines', name='Ideal Linear', line=dict(color='gray', dash='dash', width=1.5)))
    
    # Real non-linear curve
    fig_trans.add_trace(go.Scatter(x=x_trans, y=y_trans, mode='lines', name='Real (Non-Linear)', line=dict(color='purple', width=2.5)))
    
    # Add an area to indicate the actual operating range of the current signal
    fig_trans.add_vrect(
        x0=-Ain, x1=Ain, 
        fillcolor="green", opacity=0.1, 
        layer="below", line_width=0, 
        annotation_text="Operating Range x(t)", 
        annotation_position="top left"
    )

    fig_trans.update_layout(
        title="Transfer Curve y = f(x)",
        xaxis_title="Input x [V]",
        yaxis_title="Output y [V]",
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    st.plotly_chart(fig_trans, use_container_width=True)

# --- 1dB Compression Point (P1dB) ---
st.markdown("---")
st.subheader("📉 Gain Compression & 1dB Point (P1dB)")
st.markdown("""
This graph shows the fundamental **Output Power (dBm)** vs the **Input Power (dBm)** assuming a $50\\Omega$ system impedance. 
It illustrates gain compression, where the real output power deviates from the ideal linear curve as the input increases.
""")

R_system = 50.0
def voltage_to_dbm(A):
    # P = V_rms^2 / R = (A/sqrt(2))^2 / R = A^2 / (2R)
    P_W = (A**2) / (2 * R_system)
    P_W = np.maximum(P_W, 1e-15)
    return 10 * np.log10(P_W * 1000)

A1dB_in = None
A1dB_out = None
P1dB_in_dbm = None
P1dB_out_dbm = None

# 1dB compression only occurs if a1 and a3 have opposite signs (gain compression)
if a1 * a3 < 0:
    c = 1 - 10**(-1/20)
    A1dB_in = np.sqrt((4/3) * abs(a1 / a3) * c)
    A1dB_out = abs(a1 * A1dB_in + 0.75 * a3 * (A1dB_in**3))
    P1dB_in_dbm = voltage_to_dbm(A1dB_in)
    P1dB_out_dbm = voltage_to_dbm(A1dB_out)

if A1dB_in is not None:
    A_max_plot = max(A1dB_in * 1.5, Ain * 1.5)
else:
    A_max_plot = Ain * 2.0

A_sweep = np.linspace(1e-3, A_max_plot, 500)
Pin_sweep_dbm = voltage_to_dbm(A_sweep)

V1_ideal_sweep = abs(a1 * A_sweep)
Pout_ideal_sweep_dbm = voltage_to_dbm(V1_ideal_sweep)

V1_real_sweep = abs(a1 * A_sweep + 0.75 * a3 * (A_sweep**3))
Pout_real_sweep_dbm = voltage_to_dbm(V1_real_sweep)

Pin_current_dbm = voltage_to_dbm(Ain)
V1_current = abs(a1 * Ain + 0.75 * a3 * (Ain**3))
Pout_current_dbm = voltage_to_dbm(V1_current)

col_p1, col_p2, col_p3 = st.columns([1, 4, 1])

with col_p2:
    fig_p1db = go.Figure()

    # Ideal curve
    fig_p1db.add_trace(go.Scatter(x=Pin_sweep_dbm, y=Pout_ideal_sweep_dbm, mode='lines', name='Ideal Linear Gain', line=dict(color='gray', dash='dash')))

    # Real curve
    fig_p1db.add_trace(go.Scatter(x=Pin_sweep_dbm, y=Pout_real_sweep_dbm, mode='lines', name='Real Fundamental Gain', line=dict(color='purple', width=2.5)))

    # Current point
    fig_p1db.add_trace(go.Scatter(x=[Pin_current_dbm], y=[Pout_current_dbm], mode='markers', name='Current Operating Point', marker=dict(color='orange', size=12, symbol='circle', line=dict(color='black', width=2))))

    # 1dB point
    if P1dB_in_dbm is not None:
        fig_p1db.add_trace(go.Scatter(x=[P1dB_in_dbm], y=[P1dB_out_dbm], mode='markers', name='1dB Compression Point', marker=dict(color='red', size=14, symbol='star', line=dict(color='black', width=1))))
        fig_p1db.add_annotation(x=P1dB_in_dbm, y=P1dB_out_dbm, text="P1dB", showarrow=True, arrowhead=1, ax=-40, ay=-40, font=dict(color="red", size=14))

    fig_p1db.update_layout(
        title="Gain Compression (Pout vs Pin)",
        xaxis_title="Input Power (Pin) [dBm] (50Ω)",
        yaxis_title="Output Power (Pout) [dBm] (50Ω)",
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01, bgcolor="rgba(255,255,255,0.8)")
    )
    st.plotly_chart(fig_p1db, use_container_width=True)

    if P1dB_in_dbm is not None:
        st.info(f"**Calculated P1dB Point**: Input = **{P1dB_in_dbm:.2f} dBm**, Output = **{P1dB_out_dbm:.2f} dBm**")
    else:
        st.info("ℹ️ The 1dB compression point does not exist with the current coefficients (requires $a_1$ and $a_3$ to have opposite signs to cause compression).")

with st.expander("How is the Power in dBm calculated?"):
    st.markdown(r"""
To convert a peak voltage amplitude $A$ (in Volts) to Power in dBm, we assume a standard system impedance of $R = 50\Omega$.

1. **RMS Voltage**: $V_{rms} = \frac{A}{\sqrt{2}}$
2. **Power in Watts**: $P (W) = \frac{V_{rms}^2}{R} = \frac{A^2}{2R}$
3. **Power in dBm**: $P (dBm) = 10 \cdot \log_{10}(P(W) \cdot 1000)$
    """)
    
    st.markdown("#### Current Operating Point Calculation")
    st.markdown(f"**Input Amplitude ($A_{{in}}$):** `{Ain:.4f} V`")
    st.markdown(f"**Fundamental Output Amplitude ($V_1$):** `{V1_current:.4f} V`")
    
    c1, c2 = st.columns(2)
    with c1:
        st.info(f"""
**Input Power ($P_{{in}}$)**  
$P_{{in}} (W) = \\frac{{{Ain:.4f}^2}}{{100}} = {((Ain**2)/100):.6e} \\text{{ W}}$  
**$P_{{in}} (dBm) = {Pin_current_dbm:.2f} \\text{{ dBm}}$**
        """)
    with c2:
        st.success(f"""
**Output Power ($P_{{out}}$)**  
$P_{{out}} (W) = \\frac{{{V1_current:.4f}^2}}{{100}} = {((V1_current**2)/100):.6e} \\text{{ W}}$  
**$P_{{out}} (dBm) = {Pout_current_dbm:.2f} \\text{{ dBm}}$**
        """)
