import streamlit as st
import duckdb
import plotly.express as px
import pandas as pd

st.set_page_config(page_title="GBIF Birds", page_icon=":bird:", layout="wide")
st.title("GBIF Birds")

SILVER_DATA = 'data/silver/gbif_birds_silver.parquet'

@st.cache_data
def load_data():
    con = duckdb.connect()
    df = con.execute(f"SELECT * FROM '{SILVER_DATA}'").df()
    return df

df = load_data()

st.sidebar.header("Filters")
selected_family = st.sidebar.multiselect(
    "Select Family",
    options=df['family'].unique(),
    default=df['family'].unique()[:5],
)

filtered_df = df[df['family'].isin(selected_family)]

col1, col2 = st.columns([2,1])

with col1:
    st.subheader("Geographic Distribution")
    fig = px.scatter_mapbox(
        filtered_df, 
        lat="latitude",
        lon="longitude",
        color="family",
        hover_name="scientific_name",
        zoom=7,
        height=500,
        mapbox_style="carto-positron"
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Top Species")
    top_species = filtered_df['scientific_name'].value_counts().head(10).reset_index()
    top_species.columns = ['scientific_name', 'count']

    fig_bar = px.bar(
        top_species,
        x='count',
        y='scientific_name',
        orientation='h',
        color='count',
        color_continuous_scale='Blues',
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with st.expander("check data"):
    st.write(filtered_df.head(100))