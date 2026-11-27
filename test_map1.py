import streamlit as st
import folium
from streamlit_folium import st_folium

st.title("Minimal Map Test")
accident_map = folium.Map(location=[22.5937, 78.9629], zoom_start=5)
st_folium(accident_map, width=900, height=600, key="main_map")