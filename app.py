import streamlit as st
import pandas as pd
import plotly.express as px
from supabase import create_client

# 1. PAGE SETUP
st.set_page_config(page_title="Tennis Intel Hub", layout="wide", page_icon="🎾")

# 2. UI STYLING & TOP GAP FIX
st.markdown("""
    <style>
        [data-testid="stHeader"] {display: none;}
        .block-container { padding-top: 1.5rem !important; }
        .stApp { background-color: #f8fafc; color: #1e293b; }
        [data-testid="stSidebar"] { background-color: #ffffff; border-right: 1px solid #e2e8f0; }
        div[data-testid="stMetricValue"] { color: #2563eb !important; font-weight: 800; }
    </style>
""", unsafe_allow_html=True)

# 3. DATABASE CONNECTION (Using Streamlit Secrets for Deployment)
# When deploying, you will add these keys to the Streamlit Cloud Dashboard
try:
    SUPABASE_URL = st.secrets["SUPABASE_URL"]
    SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
except Exception:
    st.error("Missing Secrets! Please add SUPABASE_URL and SUPABASE_KEY to your Streamlit Secrets.")
    st.stop()

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# 4. DATA LOADING
@st.cache_data(ttl=600)
def load_data():
    try:
        response = supabase.table("competitions").select(
            "competition_name, gender, competition_id, categories(category_name)"
        ).execute()
        df = pd.json_normalize(response.data)
        # Rename columns for clarity
        df.columns = ['Tournament', 'Gender', 'ID', 'Category']
        return df
    except Exception as e:
        st.error(f"Supabase Connection Error: {e}")
        return None

df = load_data()

# 5. DASHBOARD LOGIC
if df is not None:
    # --- SIDEBAR ---
    with st.sidebar:
        st.markdown("<h2 style='color:#0f172a;'>🎾 Search & Filter</h2>", unsafe_allow_html=True)
        search_query = st.text_input("🔍 Quick Search", placeholder="e.g. Open")
        selected_gender = st.selectbox("🚻 Filter Gender", ["All"] + list(df['Gender'].unique()))
        st.markdown("---")
        st.info(f"Connected: {len(df):,} items")

    # Filter Application
    filtered_df = df.copy()
    if selected_gender != "All":
        filtered_df = filtered_df[filtered_df['Gender'] == selected_gender]
    if search_query:
        filtered_df = filtered_df[filtered_df['Tournament'].str.contains(search_query, case=False)]

    # --- MAIN UI ---
    st.markdown("<h1 style='color: #0f172a; margin-top: -20px;'>Tennis Intelligence Platform</h1>", unsafe_allow_html=True)
    
    # KPI Row
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Events", f"{len(filtered_df):,}")
    m2.metric("Categories", filtered_df['Category'].nunique())
    m3.metric("Gender Focus", selected_gender.capitalize())
    m4.metric("Status", "Operational")

    st.divider()

    # --- VISUALIZATIONS ---
    r1_col1, r1_col2 = st.columns([0.6, 0.4])
    
    with r1_col1:
        st.subheader("📊 Category Distribution")
        fig1 = px.bar(filtered_df['Category'].value_counts().reset_index(), 
                      x='Category', y='count', color='count',
                      color_continuous_scale='Blues', template="plotly_white")
        st.plotly_chart(fig1, use_container_width=True)

    with r1_col2:
        st.subheader("🚻 Gender Breakdown")
        fig2 = px.pie(filtered_df, names='Gender', hole=0.6, 
                      color_discrete_sequence=['#3b82f6', '#10b981', '#f59e0b'],
                      template="plotly_white")
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    r2_col1, r2_col2 = st.columns(2)

    with r2_col1:
        st.subheader("📦 Market Density")
        fig3 = px.treemap(filtered_df, path=['Category'], template="plotly_white",
                         color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig3, use_container_width=True)

    with r2_col2:
        st.subheader("🧬 Structural Hierarchy")
        # Added color sequence to make it look more professional
        fig4 = px.sunburst(filtered_df, path=['Gender', 'Category'], template="plotly_white",
                          color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig4, use_container_width=True)

    st.subheader("📈 Statistical Overview")
    fig5 = px.histogram(filtered_df, x="Category", color="Gender", 
                        barmode="group", height=400, template="plotly_white",
                        color_discrete_map={'men':'#3b82f6', 'women':'#10b981'})
    st.plotly_chart(fig5, use_container_width=True)

    st.divider()

    # --- DATA EXPLORER & CSV ---
    st.subheader("📄 Tournament Data Explorer")
    st.dataframe(filtered_df[['Tournament', 'Gender', 'Category', 'ID']], use_container_width=True, hide_index=True)

    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Download Filtered Data as CSV", data=csv, file_name='tennis_data.csv', mime='text/csv')