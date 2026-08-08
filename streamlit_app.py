import streamlit as st
import pandas as pd
import numpy as np
import os
import pydeck as pdk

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
# Celestial Gravity Lab (Merged Full Features)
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
            "Orbital Speed (km/s)": [17.3, 13.7, 10.9, 8.2],
        })
        st.dataframe(moons_df)
        st.bar_chart(moons_df.set_index("Moon"))

    with tab3:
        st.subheader("🚀 Historic Missions & Slingshot Calculator")
        missions = [
            {"name": "Voyager 1 Slingshot", "agency": "NASA", "year": "1979", "desc": "Boosted velocity to escape the Solar System."},
            {"name": "Galileo Orbiter", "agency": "NASA", "year": "1995", "desc": "First spacecraft to orbit Jupiter."},
            {"name": "Juno Mission", "agency": "NASA", "year": "2016", "desc": "Polar orbit studying Jupiter’s interior."},
            {"name": "JUICE Explorer", "agency": "ESA", "year": "2023", "desc": "Multi-flyby tour of Europa, Ganymede, Callisto."},
            {"name": "Europa Clipper", "agency": "NASA", "year": "2024",