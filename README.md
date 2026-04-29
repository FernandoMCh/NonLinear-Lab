# 📡 Non-Linear System Analysis Laboratory

An interactive educational Streamlit application for visualizing **non-linear distortion** in communication circuits. Students can explore how a polynomial non-linear system model affects different types of input signals, observing time-domain waveforms, frequency spectra, and key RF performance metrics.

The system model used throughout is:

$$y(t) = a_1\,x(t) + a_2\,x^2(t) + a_3\,x^3(t)$$

---

## 🗂️ Project Structure

```
NonLinear-Lab/
├── app.py                            # Entry point — welcome page
├── pages/
│   ├── 1_Harmonic_Distortion.py      # Single-tone analysis
│   └── 2_Intermodulation_Distortion.py  # Two-tone analysis
└── requirements.txt                  # Python dependencies
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9 or higher
- pip

### Installation

```bash
# Clone or download this repository, then install dependencies:
pip install -r requirements.txt
```

### Running the App

```bash
streamlit run app.py
```

The application will open automatically in your default browser at `http://localhost:8501`.

---

## 🔬 Experiment 1 — Harmonic Distortion (Single Tone)

Navigate to **"1 Harmonic Distortion"** in the sidebar.

### What it shows
- **Time Domain**: Input sine wave and output signal (real vs. ideal linear).
- **Frequency Domain**: Input and output spectra in dBV, with the ideal output overlaid for comparison.
- **Transfer Characteristic**: The $y$ vs $x$ curve showing non-linear deviation from the ideal straight line.
- **Gain Compression (P1dB)**: Output power vs. input power in dBm. The 1 dB compression point is calculated analytically and marked.

### Controls (Sidebar)
| Parameter | Description |
|---|---|
| `f1` | Fundamental frequency of the input tone [Hz] |
| `Ain` | Peak amplitude of the input [V] |
| `fs` | Sampling frequency [Hz] |
| `a1` | Linear coefficient — controls gain |
| `a2` | Quadratic coefficient — generates HD2 and DC offset |
| `a3` | Cubic coefficient — controls gain compression and HD3 |

### Key Metrics
- **HD2**: 2nd-order Harmonic Distortion (%) — driven by $a_2$
- **HD3**: 3rd-order Harmonic Distortion (%) — driven by $a_3$
- **THD**: Total Harmonic Distortion (%)
- **P1dB**: Input power at which gain compresses by 1 dB (requires $a_1 \cdot a_3 < 0$)

> 💡 **Try it**: Set `a1 = 1`, `a3 = -0.1` and increase `Ain` to watch the gain compress and the P1dB marker appear.

---

## 🔬 Experiment 2 — Intermodulation Distortion (Two Tones)

Navigate to **"2 Intermodulation Distortion"** in the sidebar.

### What it shows
- **Time Domain**: Two-tone input signal (showing the amplitude-modulated envelope) and the distorted output.
- **Frequency Domain**: Input and output spectra. IM2 and IM3 products are annotated when significant.
- **IIP3 Plot**: Output power (dBm) vs. input power (dBm) showing:
  - Fundamental curve (slope 1 dB/dB)
  - IM3 curve (slope 3 dB/dB)
  - IIP3 intercept point (calculated analytically)
  - Current operating point marker (orange dots)

### Controls (Sidebar)
| Parameter | Description |
|---|---|
| `fc` | Center frequency [Hz] |
| `Δf` | Tone spacing [Hz] (sets $f_1 = f_c - \Delta f/2$, $f_2 = f_c + \Delta f/2$) |
| `Ain` | Peak amplitude per tone [V] |
| `fs` | Sampling frequency [Hz] |
| `a1` | Linear coefficient |
| `a2` | Quadratic coefficient — drives IM2 |
| `a3` | Cubic coefficient — drives IM3 |

### Key Metrics
- **IM2**: 2nd-order intermodulation ratio (%) — products at $f_2 - f_1$ and $f_1 + f_2$
- **IM3**: 3rd-order intermodulation ratio (%) — products at $2f_1 - f_2$ and $2f_2 - f_1$
- **IIP3**: Third-order Input Intercept Point, computed as $A_{IIP3} = \sqrt{\frac{4}{3}\left|\frac{a_1}{a_3}\right|}$

> ⚠️ **Note**: The IIP3 is a **theoretical extrapolation point**. Neither the fundamental nor the IM3 curves account for gain compression at large signal levels. In practice, a real device saturates before reaching IIP3.

> 💡 **Try it**: Set `a1 = 1`, `a2 = 0`, `a3 = -0.1` and vary `Ain` to watch the orange operating-point markers move along the fundamental and IM3 curves.

---

## 📦 Dependencies

```
streamlit
numpy
plotly
```

Install them all with:

```bash
pip install -r requirements.txt
```

---

## 👤 Author

**Fernando Muñoz Chavero**  
Universidad de Sevilla — Departamento de Ingeniería Electrónica

---

## 📄 License

This project is intended for educational use within the course *Circuitos de Comunicaciones*.
