import streamlit as st
import pandas as pd

# ------------------ PAGE CONFIG ------------------ #
st.set_page_config(
    page_title="Budget Analysis Dashboard",
    layout="wide",
    page_icon="📊"
)

# ------------------ STYLES ------------------ #
st.markdown("""
<style>
    .main { background-color: #F3F4F6; }
    .title { color: #1E3A8A; font-size: 32px; font-weight: 700; }
    .header { color: #1E40AF; font-size: 22px; margin-top: 14px; }
    .subheader { color: #1E3A8A; font-size: 16px; }
</style>
""", unsafe_allow_html=True)

# ------------------ SIDEBAR ------------------ #
st.sidebar.title("📂 Navigation")
section = st.sidebar.radio("Go to:", ["Home", "Data Overview", "Analysis", "Graphs"])

uploaded_file = st.sidebar.file_uploader(
    "📤 Upload Budget CSV (required to analyse)", type=["csv"],
    help="CSV must have a 'Department' column and year columns (e.g., 2014,2015,...)."
)

# ------------------ LOAD DATA ------------------ #
df = None
if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.error("❌ Could not read CSV. Ensure it's a valid CSV and has a 'Department' column.")
        st.stop()

# ------------------ HOME ------------------ #
if section == "Home":
    st.markdown("<div class='title'>📊 Budget Analysis Dashboard</div>", unsafe_allow_html=True)
    st.write("""
    Welcome — upload your CSV from the left sidebar to begin.
    The CSV should contain a `Department` column and numeric year columns (2014, 2015, …).
    """)
    if df is None:
        st.warning("⚠️ No file uploaded. Upload a CSV from the sidebar to enable analysis.")
    else:
        st.success("✅ File uploaded. Use the menu to explore data and charts.")

# ------------------ DATA OVERVIEW ------------------ #
elif section == "Data Overview":
    st.markdown("<div class='header'>📁 Dataset Overview</div>", unsafe_allow_html=True)
    if df is None:
        st.warning("⚠️ Please upload a CSV file to view the dataset.")
    else:
        st.subheader("Preview")
        st.dataframe(df.head(), use_container_width=True)
        st.subheader("Summary statistics (numeric columns)")
        st.write(df.describe())

# ------------------ ANALYSIS ------------------ #
elif section == "Analysis":
    st.markdown("<div class='header'>📌 Data Analysis</div>", unsafe_allow_html=True)
    if df is None:
        st.warning("⚠️ Upload a CSV file to continue.")
    else:
        cols = [c for c in df.columns if c.lower() != "department"]
        if not cols:
            st.error("CSV missing year columns. Expected columns like '2014','2015',...")
            st.stop()

        left, right = st.columns(2)
        with left:
            dept = st.selectbox("Select Department", df["Department"].unique())
        with right:
            mode = st.selectbox("Analysis Type", ["Year-wise Budget", "Compare Two Years"])

        row = df[df["Department"] == dept].iloc[0]

        if mode == "Year-wise Budget":
            st.subheader(f"Budget values for **{dept}**")
            # show as table
            year_values = row[cols].astype(float)
            display_df = pd.DataFrame({
                "Year": cols,
                "Budget": year_values.values
            })
            st.dataframe(display_df.set_index("Year"))
            st.metric(label="Total (selected years)", value=f"{year_values.sum():,.2f}")
        else:
            y1, y2 = st.selectbox("First year", cols, index=0), st.selectbox("Second year", cols, index=len(cols)-1)
            v1 = float(row[y1]); v2 = float(row[y2])
            st.metric(label=f"{dept} ({y2})", value=f"{v2:,.2f}", delta=f"{v2 - v1:,.2f}")
            st.write(f"**{y1}:** {v1:,.2f}  →  **{y2}:** {v2:,.2f}")

# ------------------ GRAPHS ------------------ #
elif section == "Graphs":
    st.markdown("<div class='header'>📈 Visualisations</div>", unsafe_allow_html=True)
    if df is None:
        st.warning("⚠️ Upload a CSV file to view charts.")
    else:
        cols = [c for c in df.columns if c.lower() != "department"]
        dept = st.selectbox("Select Department", df["Department"].unique())
        row = df[df["Department"] == dept].iloc[0]
        # build tidy dataframe for charts
        chart_df = pd.DataFrame({
            "Year": cols,
            "Budget": row[cols].astype(float).values
        }).set_index("Year")
        st.subheader(f"Bar chart — {dept}")
        st.bar_chart(chart_df)
        st.subheader(f"Line chart — {dept}")
        st.line_chart(chart_df)
        st.info(f"Highest: **{chart_df['Budget'].idxmax()}** = {chart_df['Budget'].max():,.2f} | "
                f"Lowest: **{chart_df['Budget'].idxmin()}** = {chart_df['Budget'].min():,.2f}")
