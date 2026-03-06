import streamlit as st
import random


def sensor_panel(simulate=True, heart_rate=None, lighting=None, crowd_density=None):
    """
    Render the live safety monitoring panel.
    Pass values directly or set simulate=True for random demo data.
    """
    if simulate:
        heart_rate   = random.randint(68, 128)
        lighting     = random.randint(15, 95)
        crowd_density = random.randint(10, 100)

    # Danger score
    lighting_risk = 100 - lighting
    danger_score = round(
        (0.40 * heart_rate + 0.30 * crowd_density + 0.30 * lighting_risk) / 3, 1
    )

    # Heart-rate status
    if heart_rate > 110:
        hr_delta = "⚠ Elevated"
    elif heart_rate > 90:
        hr_delta = "↑ Slightly High"
    else:
        hr_delta = "✓ Normal"

    st.subheader("📡 Live Safety Monitoring")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("❤️ Heart Rate",     f"{heart_rate} BPM",   hr_delta)
    col2.metric("💡 Lighting",       f"{lighting} Lux",     "Good" if lighting > 50 else "Low")
    col3.metric("👥 Crowd Density",  crowd_density,          "High" if crowd_density > 70 else "Normal")
    col4.metric("⚠️ Danger Score",   danger_score,           "ALERT" if danger_score > 65 else "OK")

    st.markdown(f"**Danger Meter:** `{danger_score}/100`")
    st.progress(min(int(danger_score), 100))
    st.divider()

    if danger_score < 40:
        st.success("🟢  Environment is **SAFE** — No immediate threats detected.")
    elif danger_score < 65:
        st.warning("🟡  **MODERATE RISK** — Stay alert. Elevated sensor readings detected.")
    else:
        st.error(
            "🔴  **HIGH RISK DETECTED** — Unusual activity in your area. "
            "Consider pressing the SOS button if you feel unsafe."
        )

    return {
        "heart_rate":    heart_rate,
        "lighting":      lighting,
        "crowd_density": crowd_density,
        "danger_score":  danger_score,
    }