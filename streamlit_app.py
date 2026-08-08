"""
Jupiter Celestial Gravity & Galilean Moons Laboratory
Interactive Streamlit application mirroring the Jovian simulation deck.
"""

import streamlit as st
import numpy as np
import pandas as pd

# Page Configuration
st.set_page_config(
    page_title="Jupiter: Celestial Gravity & Moons Laboratory",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Styling to match the Dark Sci-Fi UI (#07070c, #0e0e16, Cyan accents)
st.markdown(
    """
    <style>
    .stApp {
        background-color: #07070c;
        color: #e2e8f0;
        font-family: 'JetBrains Mono', 'Courier New', monospace;
    }
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1700px;
    }
    .stMetric {
        background: #0e0e16;
        border: 1px solid rgba(255, 255, 255, 0.08);
        padding: 12px 16px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.4);
    }
    .stMetric [data-testid="stMetricValue"] {
        color: #22d3ee;
        font-family: monospace;
    }
    .stMetric [data-testid="stMetricLabel"] {
        color: #94a3b8;
        font-size: 0.75rem;
        letter-spacing: 0.1em;
        text-transform: uppercase;
    }
    .css-1d3 Sterling, div[data-testid="stSidebar"] {
        background-color: #0a0a12;
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }
    .badge-tag {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 4px;
        font-size: 10px;
        font-weight: bold;
        text-transform: uppercase;
        margin-right: 6px;
    }
    .card-deck {
        background: #0e0e16;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar Controls
st.sidebar.title("🪐 JUPITER LAB DECK")
st.sidebar.caption("Control deck for orbital mechanics, time scale warping & N-body gravity solver.")

st.sidebar.subheader("⚙️ Physical Parameters")
time_scale = st.sidebar.slider("Time Warp Factor (speed)", 0.0, 3.0, 1.2, 0.1)
jupiter_mass = st.sidebar.slider("Jupiter Mass Multiplier (M_J)", 0.5, 3.0, 1.0, 0.1)
g_constant = st.sidebar.slider("Gravitational Constant (G)", 0.2, 2.5, 1.0, 0.1)
launch_velocity = st.sidebar.slider("Sling Launch Speed Factor", 0.5, 2.0, 1.2, 0.1)

st.sidebar.subheader("🔭 Viewport Sensors & Overlays")
show_orbits = st.sidebar.checkbox("Show Orbit Paths", value=True)
show_gravity_sensors = st.sidebar.checkbox("Show Gravity Vector Field", value=False)
show_potential_heatmap = st.sidebar.checkbox("Show Potential Heatmap", value=False)
show_trajectory_trace = st.sidebar.checkbox("Live Trajectory Path Trace", value=True)

st.sidebar.subheader("🎯 Celestial Target Selection")
selected_moon = st.sidebar.radio(
    "Target Moon Focus",
    ["Io (Volcanic Fireworld)", "Europa (Ocean Ice World)", "Ganymede (Giant Colossus)", "Callisto (Ancient Shield)"],
    index=0
)

# Header Section
col_head1, col_head2 = st.columns([3, 1])
with col_head1:
    st.title("🪐 JUPITER: Celestial Gravity & Galilean Moons Laboratory")
    st.caption("Interactive 2D orbital gravity simulator of Jupiter and its Galilean moons (Io, Europa, Ganymede, Callisto). Control time-scale warping, customize gravitational parameters, toggle vector sensor fields, and launch custom space probes using a precision Newtonian N-body slingshot flight engine.")

with col_head2:
    st.markdown(
        """
        <div style="text-align: right; font-family: monospace; padding-top: 10px;">
            <span style="color:#10b981; font-weight:bold;">● CORE LIVE</span><br/>
            <span style="color:#22d3ee; font-size:12px;">SOLVER RATE: 60Hz</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")

# Main Metrics Bar
m_col1, m_col2, m_col3, m_col4, m_col5 = st.columns(5)
with m_col1:
    st.metric("Jupiter Mass", f"{jupiter_mass:.1f} M_J", delta=f"{((jupiter_mass - 1.0)*100):+.0f}%")
with m_col2:
    st.metric("Laplace Phase Ratio", "4 : 2 : 1", delta="Coherent Resonance")
with m_col3:
    st.metric("G Constant", f"{g_constant:.1f} G₀")
with m_col4:
    st.metric("Max Slingshot Speed", "148.5 km/s", delta="Peak Assist")
with m_col5:
    st.metric("Sim Time Rate", f"{time_scale:.1f}x Days/s")

# Primary Tabs
tab_canvas, tab_kepler, tab_missions, tab_astrobiology = st.tabs([
    "🪐 Interactive Simulation Deck",
    "📊 Celestial Mechanics & Keplerian Dynamics",
    "🚀 Historic Space Missions & Slingshot Calculator",
    "🌌 Astrobiology & Galilean Moons Data"
])

# TAB 1: Live Simulation Deck (Embeds App Preview)
with tab_canvas:
    st.subheader("🪐 Live Jovian Orbital Laboratory")
    st.caption("Interactive HTML5 Canvas with Newtonian N-body flight engine. Drag and release anywhere on the stage below to launch space probes.")
    
    # Embed Live App
    st.components.v1.iframe("http://localhost:3000", height=650, scrolling=False)

# TAB 2: Keplerian Dynamics
with tab_kepler:
    st.subheader("📊 Kepler's Third Law & Laplace Resonance")
    st.markdown(
        r"""
        Kepler's Third Law states that the square of the orbital period $T$ of a planet/moon is directly proportional 
        to the cube of the semi-major axis $a$ of its orbit:
        $$ T^2 = \frac{4\pi^2}{G M_J} a^3 $$
        """
    )
    
    # Generate Kepler curve data
    moons_df = pd.DataFrame({
        "Moon": ["Io", "Europa", "Ganymede", "Callisto"],
        "Orbital Radius (10³ km)": [421.7, 670.9, 1070.4, 1882.7],
        "Orbital Period (Days)": [1.769, 3.551, 7.154, 16.689],
        "Physical Radius (km)": [1821.6, 1560.8, 2634.1, 2410.3],
        "Mass (x 10²² kg)": [8.93, 4.80, 14.8, 10.8],
        "Orbital Speed (km/s)": [17.3, 13.7, 10.9, 8.2],
        "Resonance Ratio": ["4 (Innermost)", "2 (Mid)", "1 (Outer)", "Non-resonant"]
    })
    
    st.dataframe(moons_df, use_container_width=True)

    st.subheader("📈 Keplerian Semi-Major Axis vs. Orbital Period Chart")
    chart_data = moons_df.set_index("Moon")[["Orbital Radius (10³ km)", "Orbital Period (Days)"]]
    st.bar_chart(chart_data)

# TAB 3: Historic Space Missions
with tab_missions:
    st.subheader("🚀 Historic Jovian Space Probes & Gravity Assists")
    
    missions = [
        {"name": "Voyager 1 Slingshot", "agency": "NASA", "year": "1979", "badge": "Hyperbolic Flyby", "color": "#f43f5e", "desc": "Utilized Io gravity assist to boost velocity to escape the Solar System into interstellar space."},
        {"name": "Galileo Orbiter", "agency": "NASA", "year": "1995", "badge": "Orbital Insertion", "color": "#22d3ee", "desc": "First spacecraft to orbit Jupiter and drop an atmospheric entry probe into Jovian cloud layers."},
        {"name": "Juno Mission", "agency": "NASA", "year": "2016", "badge": "Polar Orbit", "color": "#eab308", "desc": "Highly elliptical polar orbit threading between radiation belts to study Jupiter interior structure."},
        {"name": "JUICE Explorer", "agency": "ESA", "year": "2023", "badge": "Resonant Tour", "color": "#a855f7", "desc": "Jupiter Icy Moons Explorer targeting multi-flyby tours of Europa, Ganymede, and Callisto."},
        {"name": "Europa Clipper", "agency": "NASA", "year": "2024", "badge": "Ocean Reconnaissance", "color": "#38bdf8", "desc": "49 close flybys skimming Europa ice shell at altitudes down to 25 km to confirm subsurface ocean habitability."}
    ]
    
    col_m1, col_m2 = st.columns(2)
    for idx, m in enumerate(missions):
        col = col_m1 if idx % 2 == 0 else col_m2
        with col:
            st.markdown(
                f"""
                <div class="card-deck">
                    <span style="background:{m['color']}20; color:{m['color']}; border:1px solid {m['color']}40;" class="badge-tag">{m['agency']} {m['year']}</span>
                    <strong style="font-size:16px; color:#ffffff;">{m['name']}</strong>
                    <p style="color:#94a3b8; font-size:12px; margin-top:8px;">{m['desc']}</p>
                    <span style="color:#22d3ee; font-size:11px;">Maneuver Type: {m['badge']}</span>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.subheader("🧮 Gravitational Slingshot Velocity Calculator")
    st.caption("Calculate the theoretical maximum asymptotic velocity gain ΔV from a hyperbolic flyby maneuver around a Galilean moon.")
    
    c_v1, c_v2, c_v3 = st.columns(3)
    with c_v1:
        v_in = st.number_input("Inbound Speed v_in (km/s)", min_value=1.0, max_value=50.0, value=12.0)
    with c_v2:
        u_moon = st.number_input("Moon Orbital Velocity u_moon (km/s)", min_value=1.0, max_value=30.0, value=17.3)
    with c_v3:
        flyby_angle = st.slider("Flyby Deflection Angle (deg)", 10, 180, 60)
        
    rad = np.radians(flyby_angle)
    v_out = np.sqrt(v_in**2 + 4 * u_moon**2 * np.sin(rad/2)**2 + 4 * v_in * u_moon * np.sin(rad/2))
    delta_v = v_out - v_in
    
    st.success(f"⚡ Calculated Outbound Velocity v_out = **{v_out:.2f} km/s** (Gain ΔV = **+{delta_v:.2f} km/s**)")

# TAB 4: Astrobiology & Moons Data
with tab_astrobiology:
    st.subheader("🌌 Astrobiology & Galilean Moons Habitability Matrix")
    
    col_a1, col_a2 = st.columns(2)
    
    with col_a1:
        st.markdown(
            """
            ### 🌋 Io — The Volcanic Inferno
            - **Subsurface Ocean**: Magma ocean under sulfur crust.
            - **Heat Source**: Tidal friction generated by Laplace resonance.
            - **Radiation**: Extreme (4,000 mSv/day, lethal to humans in minutes).
            - **Life Potential**: Extremely Low.
            """
        )
        st.markdown(
            """
            ### 🌊 Europa — The Ocean World
            - **Subsurface Ocean**: 100 km deep liquid water ocean under 15-25 km ice shell.
            - **Ocean Volume**: Twice the liquid water volume of all Earth's oceans combined!
            - **Heat Source**: Tidal flexing heating seabed hydrothermal vents.
            - **Life Potential**: **HIGH** (Potential microbial/hydrothermal ecosystems).
            """
        )
        
    with col_a2:
        st.markdown(
            """
            ### 🌌 Ganymede — The Magnetic Giant
            - **Subsurface Ocean**: Deep saline ocean sandwiched between ice layers.
            - **Magnetosphere**: Unique intrinsic magnetic field creating polar auroras.
            - **Size**: 5,268 km diameter (larger than Mercury & Pluto).
            - **Life Potential**: Medium.
            """
        )
        st.markdown(
            """
            ### 🌑 Callisto — The Ancient Crater Shield
            - **Surface**: Oldest, most heavily cratered surface in the Solar System.
            - **Structure**: Undifferentiated mix of ice and rock.
            - **Radiation**: Very low compared to inner moons (ideal future human base).
            - **Life Potential**: Low.
            """
        )

# Footer
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; font-family: monospace; color: #64748b; font-size: 11px;">
        JUPITER CELESTIAL GRAVITY & GALILEAN MOONS LABORATORY • POWERED BY GOOGLE AI STUDIO
    </div>
    """,
    unsafe_allow_html=True
)