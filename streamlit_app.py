import streamlit as st
import pandas as pd
import numpy as np
import os
import pydeck as pdk

# Page Configuration
st.set_page_config(
    page_title="Jupiter Unified Dashboard",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded",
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
        "Maps"
    ]
)

# ------------------------------
# Home Page
# ------------------------------
def home_page():
    st.title("🚀 Jupiter Streamlit App")
    st.write("Welcome to the Jupiter interface.")
    try:
        from src import main
        st.success("Backend `src.main` imported successfully.")
        if hasattr(main, "run"):
            if st.button("Run backend main.run()"):
                result = main.run()
                st.write("Output:", result)
    except ImportError:
        st.warning("Backend not found. Check your `src/` folder.")

# ------------------------------
# Data Explorer
# ------------------------------
def data_explorer_page():
    st.title("📊 Data Explorer")
    uploaded_file = st.file_uploader("Upload CSV", type=["csv"])
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.write("Preview:")
        st.dataframe(df.head())
        st.write("Summary:")
        st.write(df.describe())

# ------------------------------
# Model Runner
# ------------------------------
def model_runner_page():
    st.title("🤖 Model Runner")
    input_val = st.text_input("Enter input text:")
    if st.button("Run model"):
        try:
            from src import model
            result = model.predict(input_val)
            st.write("Model output:", result)
        except Exception as e:
            st.error(f"Error running model: {e}")

# ------------------------------
# File Browser
# ------------------------------
def file_browser_page():
    st.title("📂 File Browser")
    repo_path = "."
    files = []
    for root, dirs, filenames in os.walk(repo_path):
        for f in filenames:
            files.append(os.path.join(root, f))
    selected = st.selectbox("Select a file", files)
    if selected:
        try:
            with open(selected, "r", encoding="utf-8") as fh:
                content = fh.read()
            st.text_area("File contents", content, height=400)
        except Exception as e:
            st.error(f"Error reading file: {e}")

# ------------------------------
# Visualization Playground
# ------------------------------
def visualization_page():
    st.title("📈 Visualization Playground")
    uploaded_file = st.file_uploader("Upload CSV", type=["csv"])
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.write("Preview:", df.head())
        chart_type = st.selectbox("Chart type", ["Line", "Bar", "Area"])
        col = st.selectbox("Column to plot", df.columns)
        if chart_type == "Line":
            st.line_chart(df[col])
        elif chart_type == "Bar":
            st.bar_chart(df[col])
        else:
            st.area_chart(df[col])

# ------------------------------
# Logs Viewer
# ------------------------------
def logs_page():
    st.title("📝 Logs Viewer")
    uploaded_file = st.file_uploader("Upload log file", type=["txt", "log"])
    if uploaded_file:
        content = uploaded_file.read().decode("utf-8", errors="replace")
        st.text_area("Log contents", content, height=400)

# ------------------------------
# Settings
# ------------------------------
def settings_page():
    st.title("⚙️ Settings")
    theme = st.radio("Choose theme", ["Light", "Dark"])
    st.write(f"Selected theme: {theme}")
    st.checkbox("Enable experimental features")

# ------------------------------
# Celestial Gravity Lab
# ------------------------------
def celestial_lab_page():
    st.title("🪐 JUPITER: Celestial Gravity & Galilean Moons Laboratory")
    st.caption("Interactive orbital gravity simulator with moons, missions, and astrobiology.")

    # Controls
    time_scale = st.sidebar.slider("Time Warp Factor", 0.0, 3.0, 1.2, 0.1)
    jupiter_mass = st.sidebar.slider("Jupiter Mass Multiplier (M_J)", 0.5, 3.0, 1.0, 0.1)
    g_constant = st.sidebar.slider("Gravitational Constant (G)", 0.2, 2.5, 1.0, 0.1)

    # Metrics
    m_col1, m_col2, m_col3 = st.columns(3)
    m_col1.metric("Jupiter Mass", f"{jupiter_mass:.1f} M_J")
    m_col2.metric("G Constant", f"{g_constant:.1f} G₀")
    m_col3.metric("Sim Time Rate", f"{time_scale:.1f}x Days/s")

    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "Simulation Deck",
        "Keplerian Dynamics",
        "Historic Missions",
        "Astrobiology"
    ])

    with tab1:
        st.subheader("🪐 Live Simulation Deck")
        st.components.v1.iframe("http://localhost:3000", height=650, scrolling=False)

    with tab2:
        st.subheader("📊 Kepler's Third Law")
        moons_df = pd.DataFrame({
            "Moon": ["Io", "Europa", "Ganymede", "Callisto"],
            "Orbital Radius (10³ km)": [421.7, 670.9, 1070.4, 1882.7],
            "Orbital Period (Days)": [1.769, 3.551, 7.154, 16.689],
        })
        st.dataframe(moons_df)
        st.bar_chart(moons_df.set_index("Moon"))

    with tab3:
        st.subheader("🚀 Historic Missions & Slingshot Calculator")
        v_in = st.number_input("Inbound Speed v_in (km/s)", 1.0, 50.0, 12.0)
        u_moon = st.number_input("Moon Orbital Velocity u_moon (km/s)", 1.0, 30.0, 17.3)
        flyby_angle = st.slider("Flyby Deflection Angle (deg)", 10, 180, 60)
        rad = np.radians(flyby_angle)
        v_out = np.sqrt(v_in**2 + 4*u_moon**2*np.sin(rad/2)**2 + 4*v_in*u_moon*np.sin(rad/2))
        delta_v = v_out - v_in
        st.success(f"Outbound Velocity = {v_out:.2f} km/s (ΔV = +{delta_v:.2f} km/s)")

    with tab4:
        st.subheader("🌌 Astrobiology & Moons")
        st.markdown("**Io**: Volcanic, extreme radiation, low life potential.")
        st.markdown("**Europa**: Deep ocean, high life potential.")
        st.markdown("**Ganymede**: Magnetic field, medium life potential.")
        st.markdown("**Callisto**: Ancient surface, low radiation, low life potential.")

# ------------------------------
# Maps Integration
# ------------------------------
def maps_page():
    st.title("🗺️ Maps Integration")
    st.caption("Visualize Earth or planetary data on interactive maps.")

    # Example: Earth locations
    df = pd.DataFrame({
        "lat": [0.3476, 37.7749, 51.5074],   # Kampala, San Francisco, London
        "lon": [32.5825, -122.4194, -0.1278],
        "city": ["Kampala", "San Francisco", "London"]
    })
    st.map(df)

    # Pydeck visualization
    layer = pdk.Layer(
        "ScatterplotLayer",
        data=df,
        get_position='[lon, lat]',
        get_color='[200, 30, 0, 160]',
        get_radius=50000,
    )
    view_state = pdk.ViewState(latitude=20, longitude=0, zoom=1)
    st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view_state))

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