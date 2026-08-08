import streamlit as st
import pandas as pd
import importlib
import os

# Try to import your src package
try:
    from src import main  # adjust if your entry file is different
except ImportError:
    main = None

st.set_page_config(page_title="Jupiter", layout="wide")

def home_page():
    st.title("🚀 Jupiter Streamlit App")
    st.write("Welcome to the Jupiter interface.")
    if main:
        st.success("Backend `src.main` imported successfully.")
        if hasattr(main, "run"):
            if st.button("Run backend main.run()"):
                try:
                    result = main.run()
                    st.write("Output:", result)
                except Exception as e:
                    st.error(f"Error running main.run(): {e}")
    else:
        st.warning("Backend not found. Check your `src/` folder.")

def data_explorer_page():
    st.title("📊 Data Explorer")
    uploaded_file = st.file_uploader("Upload CSV", type=["csv"])
    if uploaded_file:
        df = pd.read_csv(uploaded_file)
        st.write("Preview:")
        st.dataframe(df.head())
        st.write("Summary:")
        st.write(df.describe())

def model_runner_page():
    st.title("🤖 Model Runner")
    st.write("Integrate your Jupiter models here.")
    input_val = st.text_input("Enter input text:")
    if st.button("Run model"):
        try:
            # Example: call src.model.predict(input_val)
            from src import model
            result = model.predict(input_val)
            st.write("Model output:", result)
        except Exception as e:
            st.error(f"Error running model: {e}")

# Sidebar navigation
page = st.sidebar.selectbox("Navigate", ["Home", "Data Explorer", "Model Runner"])

if page == "Home":
    home_page()
elif page == "Data Explorer":
    data_explorer_page()
elif page == "Model Runner":
    model_runner_page()
