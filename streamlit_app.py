# streamlit_app.py
import streamlit as st
import pandas as pd
import numpy as np
import os

# Optional import for richer maps; handle if not installed
try:
    import pydeck as pdk
    _HAS_PYDECK = True
except Exception:
    _HAS_PYDECK = False

# components for iframe embedding
import streamlit.components.v1 as components

# ------------------------------
# Page Configuration
# ------------------------------
st.set_page_config(
    page_title="Jupiter Unified Dashboard",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------
# Custom Styling (Dark Sci-Fi UI)
# ------------------------------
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
    div[data-testid="stSidebar"] {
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

# ------------------------------
# Sidebar Navigation
# ------------------------------
st.sidebar.title("🪐 Jupiter Unified Control Deck")
page = st.sidebar.selectbox(
    "Navigate",
    [
        "Home",
        "Data Explorer",
        "Model Runner",
        "File Browser",
        "Visualization",
        "Logs",
        "Settings",
        "Celestial Gravity Lab",
        "Maps",
    ],
)

# ------------------------------
# Home Page
# ------------------------------
def home_page():
    st.title("🚀 Jupiter Streamlit App")
    st.write("Welcome to the Jupiter interface.")
    # Attempt to import a backend entrypoint if present
    try:
        from src import main as src_main  # type: ignore
        st.success("Backend `src.main` imported successfully.")
        if hasattr(src_main, "run"):
            if st.button("Run backend main.run()"):
                try:
                    result = src_main.run()
                    st.write("Output:", result)
                except Exception as e:
                    st.error(f"Error running main.run(): {e}")
    except Exception:
        st.info("No `src.main` available. If your project has a different entry module, update the import in this app.")

# ------------------------------
# Data Explorer
# ------------------------------
def data_explorer_page():
    st.title("📊 Data Explorer")
    uploaded_file = st.file_uploader("Upload CSV", type=["csv"])
    if uploaded_file:
        try:
            df = pd.read_csv(uploaded_file)
            st.subheader("Preview")
            st.dataframe(df.head(200))
            st.subheader("Summary")
            st.write(df.describe(include="all").transpose())
            st.subheader("Column Selector")
            cols = st.multiselect("Columns to show", df.columns.tolist(), default=df.columns.tolist()[:5])
            if cols:
                st.dataframe(df[cols].head(200))
        except Exception as e:
            st.error(f"Failed to read CSV: {e}")
    else:
        st.info("Upload a CSV to explore data.")

# ------------------------------
# Model Runner
# ------------------------------
def model_runner_page():
    st.title("🤖 Model Runner")
    st.write("Run simple inference functions discovered in `src` (if available).")
    input_val = st.text_input("Enter input text or JSON")
    run = st.button("Run model.predict(input)")
    if run:
        try:
            from src import model as src_model  # type: ignore
            if hasattr(src_model, "predict"):
                try:
                    out = src_model.predict(input_val)
                    st.subheader("Model output")
                    if isinstance(out, (pd.DataFrame, pd.Series)):
                        st.dataframe(out)
                    else:
                        st.write(out)
                except Exception as e:
                    st.error(f"Error calling model.predict: {e}")
            else:
                st.error("`src.model` does not expose `predict`.")
        except Exception as e:
            st.error(f"Could not import `src.model`: {e}")

# ------------------------------
# File Browser
# ------------------------------
def file_browser_page():
    st.title("📂 File Browser")
    repo_path = "."
    files = []
    for root, dirs, filenames in os.walk(repo_path):
        # skip hidden directories like .git and __pycache__
        if any(part.startswith(".") for part in root.split(os.sep)):
            continue
        for f in filenames:
            # skip large binary files
            if f.endswith((".png", ".jpg", ".jpeg", ".gif", ".db", ".sqlite")):
                continue
            files.append(os.path.join(root, f))
    files = sorted(files)
    if not files:
        st.info("No readable files found in repository root.")
        return
    selected = st.selectbox("Select a file", files)
    if selected:
        try:
            with open(selected, "r", encoding="utf-8") as fh:
                content = fh.read()
            st.subheader(selected)
            st.code(content, language="python")
        except Exception as e:
            st.error(f"Error reading file: {e}")

# ------------------------------
# Visualization Playground
# ------------------------------
def visualization_page():
    st.title("📈 Visualization Playground")
    uploaded_file = st.file_uploader("Upload CSV", type=["csv"])
    if uploaded_file:
        try:
            df = pd.read_csv(uploaded_file)
            st.subheader("Preview")
            st.dataframe(df.head())
            numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
            if not numeric_cols:
                st.info("No numeric columns available for plotting.")
                return
            chart_type = st.selectbox("Chart type", ["Line", "Bar", "Area", "Scatter"])
            x_col = st.selectbox("X column (for scatter)", numeric_cols, index=0)
            y_col = st.selectbox("Y column (for scatter)", numeric_cols, index=min(1, len(numeric_cols)-1))
            if chart_type == "Scatter":
                st.altair_chart(
                    (pd.DataFrame(df)[[x_col, y_col]].dropna()).plot(kind="scatter", x=x_col, y=y_col).get_figure(),
                    use_container_width=True,
                )
            elif chart_type == "Line":
                st.line_chart(df[numeric_cols])
            elif chart_type == "Bar":
                st.bar_chart(df[numeric_cols])
            else:
                st.area_chart(df[numeric_cols])
        except Exception as e:
            st.error(f"Failed to read or plot CSV: {e}")
    else:
        st.info("Upload a CSV to visualize.")

# ------------------------------
# Logs Viewer
# ------------------------------
def logs_page():
    st.title("📝 Logs Viewer")
    uploaded_file = st.file_uploader("Upload log file", type=["txt", "log"])
    if uploaded_file:
        try:
            content = uploaded_file.read().decode("utf-8", errors="replace")
            st.text_area("Log contents", content, height=400)
        except Exception as e:
            st.error(f"Failed to read log file: {e}")
    else:
        st.info("Upload a .txt or .log file to view its contents.")

# ------------------------------
# Settings
# ------------------------------
def settings_page():
    st.title("⚙️ Settings")
    theme = st.radio("Choose theme", ["Light", "Dark"])
    st.write(f"Selected theme: {theme}")
    st.checkbox("Enable experimental features")
    st.markdown("**Note:** Theme selection is cosmetic here; Streamlit theming is controlled via config or the app's theme settings.")

# ------------------------------
# Celestial Gravity Lab (Full Features)
# ------------------------------
def celestial_lab_page():
    st.title("🪐 JUPITER: Celestial Gravity & Galilean Moons Laboratory")
    st.caption("Interactive orbital gravity simulator with moons, missions, and astrobiology.")

    # Controls (use sidebar to keep consistent)
    time_scale = st.sidebar.slider("Time Warp Factor (speed)", 0.0, 3.0, 1.2, 0.1)
    jupiter_mass = st.sidebar.slider("Jupiter Mass Multiplier (M_J)", 0.5, 3.0, 1.0, 0.1)
    g_constant = st.sidebar.slider("Gravitational Constant (G)", 0.2, 2.5, 1.0, 0.1)
    launch_velocity = st.sidebar.slider("Sling Launch Speed Factor", 0.5, 2.0, 1.2, 0.1)

    st.markdown("---")
    # Metrics bar
    m_col1, m_col2, m_col3, m_col4, m_col5 = st.columns(5)
    m_col1.metric("Jupiter Mass", f"{jupiter_mass:.1f} M_J", delta=f"{((jupiter_mass - 1.0) * 100):+.0f}%")
    m_col2.metric("Laplace Phase Ratio", "4 : 2 : 1", delta="Coherent Resonance")
    m_col3.metric("G Constant", f"{g_constant:.1f} G₀")
    m_col4.metric("Max Slingshot Speed", "148.5 km/s", delta="Peak Assist")
    m_col5.metric("Sim Time Rate", f"{time_scale:.1f}x Days/s")

    # Tabs
    tab_canvas, tab_kepler, tab_missions, tab_astrobiology = st.tabs(
        ["🪐 Interactive Simulation Deck", "📊 Celestial Mechanics & Keplerian Dynamics", "🚀 Historic Space Missions & Slingshot Calculator", "🌌 Astrobiology & Galilean Moons Data"]
    )

    # TAB 1: Live Simulation Deck
    with tab_canvas:
        st.subheader("🪐 Live Jovian Orbital Laboratory")
        st.caption("Interactive HTML5 Canvas with Newtonian N-body flight engine. Drag and release to launch probes.")
        # Embed local dev server or remote app; if not available, show a placeholder
        try:
            components.iframe("http://localhost:3000", height=650, scrolling=False)
        except Exception:
            st.info("Embedded simulation not available. Run the frontend at http://localhost:3000 to view the live canvas.")

    # TAB 2: Keplerian Dynamics
    with tab_kepler:
        st.subheader("📊 Kepler's Third Law & Laplace Resonance")
        moons_df = pd.DataFrame(
            {
                "Moon": ["Io", "Europa", "Ganymede", "Callisto"],
                "Orbital Radius (10³ km)": [421.7, 670.9, 1070.4, 1882.7],
                "Orbital Period (Days)": [1.769, 3.551, 7.154, 16.689],
                "Physical Radius (km)": [1821.6, 1560.8, 2634.1, 2410.3],
                "Mass (x10^22 kg)": [8.93, 4.80, 14.8, 10.8],
                "Orbital Speed (km/s)": [17.3, 13.7, 10.9, 8.2],
                "Resonance Ratio": ["4 (Innermost)", "2 (Mid)", "1 (Outer)", "Non-resonant"],
            }
        )
        st.dataframe(moons_df, use_container_width=True)
        st.subheader("📈 Semi-Major Axis vs Orbital Period")
        chart_data = moons_df.set_index("Moon")[["Orbital Radius (10³ km)", "Orbital Period (Days)"]]
        st.bar_chart(chart_data)

    # TAB 3: Historic Missions & Slingshot Calculator
    with tab_missions:
        st.subheader("🚀 Historic Jovian Space Probes & Gravity Assists")
        missions = [
            {
                "name": "Voyager 1 Slingshot",
                "agency": "NASA",
                "year": "1979",
                "badge": "Hyperbolic Flyby",
                "color": "#f43f5e",
                "desc": "Utilized Io gravity assist to boost velocity to escape the Solar System into interstellar space.",
            },
            {
                "name": "Galileo Orbiter",
                "agency": "NASA",
                "year": "1995",
                "badge": "Orbital Insertion",
                "color": "#22d3ee",
                "desc": "First spacecraft to orbit Jupiter and drop an atmospheric entry probe into Jovian cloud layers.",
            },
            {
                "name": "Juno Mission",
                "agency": "NASA",
                "year": "2016",
                "badge": "Polar Orbit",
                "color": "#eab308",
                "desc": "Highly elliptical polar orbit threading between radiation belts to study Jupiter interior structure.",
            },
            {
                "name": "JUICE Explorer",
                "agency": "ESA",
                "year": "2023",
                "badge": "Resonant Tour",
                "color": "#a855f7",
                "desc": "Jupiter Icy Moons Explorer targeting multi-flyby tours of Europa, Ganymede, and Callisto.",
            },
            {
                "name": "Europa Clipper",
                "agency": "NASA",
                "year": "2024",
                "badge": "Ocean Reconnaissance",
                "color": "#38bdf8",
                "desc": "Multiple close flybys of Europa to study ice shell and subsurface ocean habitability.",
            },
        ]

        # Render mission cards in two columns
        col_left, col_right = st.columns(2)
        for idx, m in enumerate(missions):
            col = col_left if idx % 2 == 0 else col_right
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
                    unsafe_allow_html=True,
                )

        st.markdown("---")
        st.subheader("🧮 Gravitational Slingshot Velocity Calculator")
        st.caption("Calculate theoretical outbound velocity from a hyperbolic flyby around a moon.")

        c_v1, c_v2, c_v3 = st.columns(3)
        with c_v1:
            v_in = st.number_input("Inbound Speed v_in (km/s)", min_value=0.1, max_value=100.0, value=12.0, step=0.1)
        with c_v2:
            u_moon = st.number_input("Moon Orbital Velocity u_moon (km/s)", min_value=0.1, max_value=50.0, value=17.3, step=0.1)
        with c_v3:
            flyby_angle = st.slider("Flyby Deflection Angle (deg)", 1, 180, 60)

        # Slingshot formula (vector geometry approximation)
        rad = np.radians(flyby_angle)
        # v_out formula derived from vector addition with deflection angle
        v_out = np.sqrt(v_in ** 2 + 4 * u_moon ** 2 * np.sin(rad / 2) ** 2 + 4 * v_in * u_moon * np.sin(rad / 2))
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
                - **Subsurface Ocean**: Magma ocean under sulfur crust (hypothetical).
                - **Heat Source**: Tidal friction generated by Laplace resonance.
                - **Radiation**: Extreme (very high).
                - **Life Potential**: Extremely Low.
                """
            )
            st.markdown(
                """
                ### 🌊 Europa — The Ocean World
                - **Subsurface Ocean**: Deep liquid water ocean under an ice shell.
                - **Heat Source**: Tidal flexing heating seabed hydrothermal vents.
                - **Life Potential**: High (potential microbial ecosystems).
                """
            )

        with col_a2:
            st.markdown(
                """
                ### 🌌 Ganymede — The Magnetic Giant
                - **Subsurface Ocean**: Saline ocean between ice layers.
                - **Magnetosphere**: Intrinsic magnetic field creating auroras.
                - **Life Potential**: Medium.
                """
            )
            st.markdown(
                """
                ### 🌑 Callisto — The Ancient Crater Shield
                - **Surface**: Oldest, heavily cratered surface.
                - **Structure**: Undifferentiated mix of ice and rock.
                - **Radiation**: Lower than inner moons.
                - **Life Potential**: Low.
                """
            )

    st.markdown("---")
    st.caption("JUPITER CELESTIAL GRAVITY & GALILEAN MOONS LABORATORY • Unified Streamlit Dashboard")

# ------------------------------
# Maps Integration
# ------------------------------
def maps_page():
    st.title("🗺️ Maps Integration")
    st.caption("Visualize Earth or planetary data on interactive maps.")

    st.subheader("🌍 Example Earth Locations")
    df = pd.DataFrame(
        {
            "lat": [0.3476, 37.7749, 51.5074],
            "lon": [32.5825, -122.4194, -0.1278],
            "city": ["Kampala", "San Francisco", "London"],
        }
    )
    st.map(df)

    if _HAS_PYDECK:
        st.subheader("🛰️ Pydeck Globe Overlay")
        layer = pdk.Layer(
            "ScatterplotLayer",
            data=df,
            get_position="[lon, lat]",
            get_color="[200, 30, 0, 160]",
            get_radius=50000,
        )
        view_state = pdk.ViewState(latitude=20, longitude=0, zoom=1)
        st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view_state))
    else:
        st.info("pydeck not installed. Install pydeck to enable advanced map visualizations (pip install pydeck).")

# ------------------------------
# Page Routing
# ------------------------------
if page == "Home":
    home_page()
elif page == "Data Explorer":
    data_explorer_page()
elif page == "Model Runner":
    model_runner_page()
elif page == "File Browser":
    file_browser_page()
elif page == "Visualization":
    visualization_page()
elif page == "Logs":
    logs_page()
elif page == "Settings":
    settings_page()
elif page == "Celestial Gravity Lab":
    celestial_lab_page()
elif page == "Maps":
    maps_page()
else:
    st.write("Page not found.")