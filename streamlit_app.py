import streamlit as st
import pandas as pd
import numpy as np

# Import your project modules here
# Example: from jupiter import core, utils

def main():
    st.set_page_config(page_title="Jupiter App", layout="wide")

    st.title("🚀 Jupiter Streamlit App")
    st.sidebar.header("Navigation")

    # Sidebar options
    page = st.sidebar.selectbox("Choose a page:", ["Home", "Data Explorer", "Model Runner"])

    if page == "Home":
        st.write("Welcome to the Jupiter Streamlit interface!")
        st.info("Use the sidebar to navigate between features.")

    elif page == "Data Explorer":
        st.subheader("📊 Data Explorer")
        uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])
        if uploaded_file:
            df = pd.read_csv(uploaded_file)
            st.write("Preview of your data:")
            st.dataframe(df.head())
            st.write("Basic statistics:")
            st.write(df.describe())

    elif page == "Model Runner":
        st.subheader("🤖 Model Runner")
        st.write("This section can integrate your Jupiter models.")
        # Example placeholder
        input_val = st.number_input("Enter a value:", min_value=0, max_value=100)
        st.write(f"Model output for {input_val}: {np.sqrt(input_val)}")

if __name__ == "__main__":
    main()
