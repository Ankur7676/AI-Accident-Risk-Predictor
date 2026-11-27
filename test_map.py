import streamlit as st
import folium
from streamlit_folium import st_folium

m = folium.Map(location=[22.5937, 78.9629], zoom_start=5, tiles="OpenStreetMap", attr="© OpenStreetMap contributors")
st_folium(m, width=700, height=500)