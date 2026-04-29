import streamlit as st

st.set_page_config(
    page_title="Non-Linear System Analysis Lab",
    page_icon="📡",
    layout="centered"
)

st.title("📡 Non-Linear System Analysis Laboratory")

st.markdown("""
Welcome to the interactive laboratory for Non-Linear System Analysis in Communications!

This application allows you to explore how a non-linear component (like an amplifier or mixer), modeled by a polynomial series:
$$ y(t) = a_1 x(t) + a_2 x^2(t) + a_3 x^3(t) $$
affects different types of input signals.

### 🔬 Available Experiments:

👉 **Please select an experiment from the sidebar menu to the left.**

1. **Harmonic Distortion (1-Tone)**:
   - Uses a single sinusoidal tone input.
   - Observe how even ($HD_2$) and odd ($HD_3$) harmonics are generated.
   - Explore Gain Compression ($P_{1dB}$) due to the cubic coefficient.

2. **Intermodulation Distortion (2-Tone)**:
   - Uses a two-tone input signal ($f_1$ and $f_2$).
   - Discover the intermodulation products ($IM_2$, $IM_3$) that appear close to the fundamental frequencies.
   - Evaluate the Third-Order Intercept Point ($IIP_3$).

---
*Created for educational purposes.*
""")
st.sidebar.markdown("---")
st.sidebar.markdown("**Author:** Fernando Muñoz Chavero")
