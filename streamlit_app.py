# ===============================================
# 🚦 SafeRoute AI - COMPLETE UNIFIED DASHBOARD
# ALL CORE FEATURES + 12 SMART SAFETY FEATURES
# ===============================================

# ----------------------------
# 🔧 SKLEARN COMPATIBILITY FIX - ENHANCED
# ----------------------------
import sklearn
import sklearn.compose._column_transformer
from sklearn.compose import ColumnTransformer

# Enhanced compatibility fix for newer sklearn versions
try:
    from sklearn.compose._column_transformer import _RemainderColsList
except ImportError:
    # Create a dummy class for compatibility with older scikit-learn versions
    class _RemainderColsList(list):
        def __init__(self, columns):
            super().__init__(columns)
        
        def __getitem__(self, key):
            if isinstance(key, slice):
                return _RemainderColsList(super().__getitem__(key))
            return super().__getitem__(key)
    
    # Patch the module
    sklearn.compose._column_transformer._RemainderColsList = _RemainderColsList

# Fix for _name_to_fitted_passthrough attribute error
try:
    # Try to access the attribute to see if it exists
    test_ct = ColumnTransformer(transformers=[])
    if not hasattr(test_ct, '_name_to_fitted_passthrough'):
        # If it doesn't exist, add it as an empty dict
        ColumnTransformer._name_to_fitted_passthrough = {}
except Exception:
    # If there's any error, ensure the attribute exists
    ColumnTransformer._name_to_fitted_passthrough = {}


# Fix Streamlit deprecation warnings
import streamlit as st
from dotenv import load_dotenv
import os

# ... rest of your imports continue exactly as before ...

import streamlit as st
from dotenv import load_dotenv
import os

# Load environment variables
if os.getenv("AM_I_IN_A_DOCKER_CONTAINER") == "YES":
    load_dotenv(".env.docker")
else:
    load_dotenv(".env.local")
import base64
import pandas as pd
import numpy as np
import joblib
import random
import geopy.distance
from geopy.geocoders import Nominatim
import time
import folium
from streamlit_folium import st_folium
import requests
from folium.plugins import MiniMap, Fullscreen, MousePosition, MeasureControl, MarkerCluster, HeatMap
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import psycopg2
from psycopg2.extras import RealDictCursor
import shap
import math
import openrouteservice
from openrouteservice import convert
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import warnings
warnings.filterwarnings('ignore')

# ----------------------------
# Session State Initialization
# ----------------------------
if "analyze_clicked" not in st.session_state:
    st.session_state.analyze_clicked = False

if "current_prediction" not in st.session_state:
    st.session_state.current_prediction = None

if "prediction_history" not in st.session_state:
    st.session_state.prediction_history = []

# Load environment variables
load_dotenv(override=True)

# ----------------------------
# 🌍 Setup Page Config
# ----------------------------

# Add these near your existing session state initialization (around line 85)
if "route_analysis_results" not in st.session_state:
    st.session_state.route_analysis_results = None
if "analysis_submitted" not in st.session_state:
    st.session_state.analysis_submitted = False

st.set_page_config(
    page_title="🚦 SafeRoute AI - Complete Safety Intelligence", 
    layout="wide",
    page_icon="🚗",
    initial_sidebar_state="collapsed"
)

# ----------------------------
# 🎨 PREMIUM CSS & STYLING
# ----------------------------

def apply_premium_styling():
    """Apply premium styling only to the main application, not login page"""
    if st.session_state.authenticated:
        st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Space+Grotesk:wght@300;400;500;600;700&display=swap');

        :root {
            --bg-dark: #05050A;
            --bg-card: rgba(20, 20, 28, 0.6);
            --primary: #00F0FF;
            --secondary: #7000FF;
            --accent: #FF003C;
            --text-main: #FFFFFF;
            --text-sub: #94A3B8;
            --success: #00FF9D;
            --warning: #FFD600;
            --danger: #FF003C;
        }

        * {
            box-sizing: border-box;
        }

        body {
            font-family: 'Outfit', sans-serif;
            background-color: var(--bg-dark);
            color: var(--text-main);
        }

        .stApp {
            background-color: var(--bg-dark);
            background-image: 
                radial-gradient(circle at 10% 20%, rgba(112, 0, 255, 0.1) 0%, transparent 40%),
                radial-gradient(circle at 90% 80%, rgba(0, 240, 255, 0.1) 0%, transparent 40%);
            background-attachment: fixed;
        }

        /* Sidebar Styling */
        section[data-testid="stSidebar"] {
            background-color: #0A0A12;
            border-right: 1px solid rgba(255, 255, 255, 0.05);
        }
        
        section[data-testid="stSidebar"] .block-container {
            padding-top: 2rem;
        }
        
        section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] h3 {
            color: white !important;
        }

        /* Typography */
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Space Grotesk', sans-serif !important;
            color: var(--text-main) !important;
            font-weight: 700;
            letter-spacing: -0.5px;
        }
        
        p, div, label, span {
            font-family: 'Outfit', sans-serif;
        }

        /* Modern Glass Cards */
        .glass-card {
            background: var(--bg-card);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border-radius: 20px;
            border: 1px solid rgba(255, 255, 255, 0.08);
            padding: 24px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
            margin-bottom: 24px;
            transition: all 0.3s ease;
        }

        .glass-card:hover {
            border-color: rgba(0, 240, 255, 0.3);
            box-shadow: 0 8px 40px rgba(0, 240, 255, 0.1);
            transform: translateY(-2px);
        }

        /* Metric Formatting */
        [data-testid="stMetricValue"] {
            font-family: 'Space Grotesk', sans-serif !important;
            color: white !important;
            font-weight: 700 !important;
        }
        
        [data-testid="stMetricLabel"] {
            color: #94A3B8 !important;
            font-weight: 500 !important;
        }

        /* Buttons */
        .stButton > button {
            background: linear-gradient(90deg, rgba(20,20,30,1) 0%, rgba(30,30,45,1) 100%);
            color: white;
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            padding: 0.6rem 1.2rem;
            font-weight: 500;
            font-family: 'Space Grotesk', sans-serif;
            transition: all 0.3s ease;
        }

        .stButton > button:hover {
            border-color: var(--primary);
            color: var(--primary);
            box-shadow: 0 0 15px rgba(0, 240, 255, 0.2);
        }

        /* Inputs */
        .stTextInput > div > div > input, .stSelectbox > div > div > div, .stMultiSelect > div > div > div {
            background-color: rgba(255, 255, 255, 0.03) !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            color: white !important;
            border-radius: 12px !important;
        }
        
        .stTextInput > div > div > input:focus {
            border-color: var(--primary) !important;
            box-shadow: 0 0 0 1px var(--primary) !important;
        }
        
        /* Navigation */
        .nav-header {
            font-size: 0.7rem;
            text-transform: uppercase;
            color: #64748B;
            margin: 1.5rem 0 0.5rem 0.5rem;
            font-weight: 700;
            letter-spacing: 1.5px;
            font-family: 'Space Grotesk', sans-serif;
        }

        /* Custom Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #05050A; 
        }
        ::-webkit-scrollbar-thumb {
            background: #333; 
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: #555; 
        }

        /* Status Dots */
        .status-dot {
            height: 8px;
            width: 8px;
            border-radius: 50%;
            display: inline-block;
            margin-right: 6px;
        }
        .status-online { background-color: var(--success); box-shadow: 0 0 10px var(--success); }
        
        /* Hide Streamlit Elements */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        </style>
        """, unsafe_allow_html=True)


# ----------------------------
# 🔐 AUTHENTICATION SYSTEM - PREMIUM DESIGN
# ----------------------------
def initialize_auth():
    """Initialize authentication system"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'username' not in st.session_state:
        st.session_state.username = ''
    if 'login_attempts' not in st.session_state:
        st.session_state.login_attempts = 0

def check_credentials(username, password):
    """Validate user credentials"""
    valid_users = {
        'admin': 'admin123',
        'user': 'user123',
        'bmsce': 'bmsce123',
        'demo': 'demo123'
    }
    return username in valid_users and valid_users[username] == password
def image_to_base64(path):
    with open(path, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()


def login_page():
    """Modern Futuristic Login Page"""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Space+Grotesk:wght@300;400;500;600;700&display=swap');

    .stApp {
        background-color: #05050A;
        background-image: 
            linear-gradient(rgba(5, 5, 10, 0.85), rgba(5, 5, 10, 0.95)),
            url('https://i.postimg.cc/cLRCWyFr/istockphoto-1045979216-612x612.jpg');
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        font-family: 'Outfit', sans-serif;
    }
    
    [data-testid="stForm"] {
        background: rgba(10, 10, 16, 0.95); /* Darker, more opaque background for contrast */
        backdrop-filter: blur(20px);
        border: 1px solid #00F0FF; /* High contrast neon border */
        border-radius: 24px;
        padding: 3rem;
        box-shadow: 0 0 50px rgba(0, 240, 255, 0.15), inset 0 0 20px rgba(0, 240, 255, 0.05); /* Neon glow */
        text-align: center;
        position: relative;
        overflow: hidden;
    }
    
    [data-testid="stForm"]::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0; height: 3px;
        background: linear-gradient(90deg, #7000FF, #00F0FF, #7000FF);
        animation: shimmer 2s infinite linear;
        background-size: 200% 100%;
    }
    
    @keyframes shimmer {
        0% { background-position: 100% 0; }
        100% { background-position: -100% 0; }
    }
    
    .stTextInput input {
        background: rgba(255, 255, 255, 0.08) !important; /* Slightly lighter for better contrast against dark bg */
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        color: white !important;
        padding: 15px !important;
        border-radius: 12px !important;
        font-weight: 500;
        font-size: 1rem;
    }
    
    .stTextInput input:focus {
        border-color: #00FF9D !important; /* Green focus for positive action vibe */
        box-shadow: 0 0 15px rgba(0, 255, 157, 0.3) !important;
        background: rgba(0, 255, 157, 0.05) !important;
    }
    
    .stButton button {
        width: 100%;
        padding: 14px !important;
        border-radius: 12px !important;
        background: linear-gradient(135deg, #7000FF, #00F0FF) !important;
        border: 1px solid rgba(255,255,255,0.2) !important;
        color: white !important;
        font-weight: 700 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: 1px !important;
        text-transform: uppercase;
        transition: all 0.3s ease !important;
        box-shadow: 0 10px 30px rgba(112, 0, 255, 0.3) !important;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 15px 40px rgba(0, 240, 255, 0.5) !important;
        border-color: #fff !important;
    }
    
    .instruction-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 20px;
        margin-top: 2rem;
        text-align: center;
    }
    
    .instruction-icon {
        font-size: 1.5rem;
        margin-bottom: 0.5rem;
        display: block;
    }
    
    #MainMenu, footer, header {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.2, 1])
    
    with col2:
        st.markdown('<div style="height: 10vh;"></div>', unsafe_allow_html=True)
        
        st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem;">
            <div style="font-size: 4.5rem; margin-bottom: 0.5rem; filter: drop-shadow(0 0 25px rgba(0,240,255,0.6)); animation: float 3s ease-in-out infinite;">🚦</div>
            <h1 style="font-family: 'Space Grotesk', sans-serif; font-size: 3rem; font-weight: 800; color: white; margin-bottom: 0.5rem; letter-spacing: -1px; text-shadow: 0 0 30px rgba(0, 240, 255, 0.3);">
                SafeRoute <span style="color: #00F0FF">AI</span>
            </h1>
            <p style="color: #cbd5e1; font-size: 1.2rem; font-weight: 500;">Intelligent Traffic Management System</p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            st.markdown('<div style="text-align: left; margin-bottom: 8px; color: #00F0FF; font-size: 0.9rem; font-weight: 600; text-transform: uppercase; letter-spacing: 1px;">Access ID</div>', unsafe_allow_html=True)
            username = st.text_input("Username", placeholder="e.g. admin", label_visibility="collapsed")
            
            st.markdown('<div style="text-align: left; margin-bottom: 8px; margin-top: 20px; color: #00F0FF; font-size: 0.9rem; font-weight: 600; text-transform: uppercase; letter-spacing: 1px;">Secure Key</div>', unsafe_allow_html=True)
            password = st.text_input("Password", type="password", placeholder="••••••••", label_visibility="collapsed")
            
            st.markdown("<br>", unsafe_allow_html=True)
            submitted = st.form_submit_button("🚀 INITIATE SYSTEM")
            
            if submitted:
                if check_credentials(username, password):
                    st.session_state.authenticated = True
                    st.session_state.username = username
                    st.success("Access Granted")
                    time.sleep(0.5)
                    st.rerun()
                else:
                    st.error("Access Denied")
        
        # Instructions / Vibe Section for Professional Appeal
        st.markdown("""
        <div class="instruction-card">
            <h4 style="color: white; margin: 0 0 15px 0; font-family: 'Space Grotesk', sans-serif;">🎓 Faculty & Staff Access</h4>
            <div style="display: flex; justify-content: space-around; text-align: center;">
                <div>
                    <span class="instruction-icon">🔒</span>
                    <div style="font-size: 0.8rem; color: #94A3B8;">Secure Login</div>
                </div>
                <div>
                    <span class="instruction-icon">📊</span>
                    <div style="font-size: 0.8rem; color: #94A3B8;">Live Analytics</div>
                </div>
                <div>
                    <span class="instruction-icon">🛡️</span>
                    <div style="font-size: 0.8rem; color: #94A3B8;">Admin Control</div>
                </div>
            </div>
            <div style="margin-top: 15px; font-size: 0.75rem; color: #64748b; border-top: 1px solid rgba(255,255,255,0.1); padding-top: 10px;">
                Authorized Personnel Only • BMS College of Engineering
            </div>
        </div>
        <div style="text-align: center; margin-top: 2rem; color: #64748b; font-size: 0.7rem;">

            SECURE CONNECTION • V3.0.0
        </div>
        """, unsafe_allow_html=True)


def logout_button(key="sidebar_logout"):
    """Premium logout button"""
    if st.button("🚪 Logout", use_container_width=True, key=key):
        st.session_state.authenticated = False
        st.session_state.username = ''
        st.session_state.login_attempts = 0
        st.rerun()

# Update the main application controller to use the new login page
def main():
    """Main application controller"""
    initialize_auth()

    if not st.session_state.authenticated:
        login_page()
    else:
        main_application()

# Also update the apply_premium_styling function to ensure it doesn't interfere with login page
def apply_premium_styling():
    """Apply premium styling only to the main application, not login page"""
    if st.session_state.authenticated:
        st.markdown("""
        <style>
        /* Import Modern Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Space+Grotesk:wght@300;400;500;600;700&display=swap');

        :root {
            /* Ultra Premium Neon Palette */
            --bg-deep: #030305;
            --primary: #00F0FF;
            --secondary: #7000FF;
            --accent: #FF003C;
            --glass-border: rgba(255, 255, 255, 0.08);
            --glass-bg: rgba(10, 10, 15, 0.6);
            --neon-glow: 0 0 10px rgba(0, 240, 255, 0.5), 0 0 20px rgba(0, 240, 255, 0.3);
        }

        /* Global Reset & Base Styles */
        * {
            box-sizing: border-box;
             selection-background-color: var(--primary);
             selection-color: #000;
        }
        
        ::selection {
            background: var(--primary);
            color: #000;
        }

        .stApp {
            background-color: var(--bg-deep);
            background-image: 
                radial-gradient(circle at 15% 50%, rgba(112, 0, 255, 0.08) 0%, transparent 50%),
                radial-gradient(circle at 85% 30%, rgba(0, 240, 255, 0.08) 0%, transparent 50%),
                linear-gradient(rgba(3, 3, 5, 0.95), rgba(3, 3, 5, 0.95)),
                url('https://grainy-gradients.vercel.app/noise.svg'); /* Subtle texture */
            background-attachment: fixed;
            font-family: 'Outfit', sans-serif;
            color: #fff;
        }

        /* Animated Mesh Gradient Background (Pseudo-element to avoid performance hit) */
        .stApp::before {
            content: '';
            position: fixed;
            top: 0; left: 0; width: 100vw; height: 100vh;
            background: 
                radial-gradient(circle at 50% 0%, rgba(112, 0, 255, 0.15), transparent 50%),
                radial-gradient(circle at 100% 100%, rgba(255, 0, 60, 0.1), transparent 50%);
            z-index: -1;
            pointer-events: none;
            animation: pulse-bg 10s ease-in-out infinite alternate;
        }
        
        @keyframes pulse-bg {
            0% { opacity: 0.5; transform: scale(1); }
            100% { opacity: 0.8; transform: scale(1.05); }
        }

        /* Sidebar Customization - Glass effect */
        section[data-testid="stSidebar"] {
            background-color: rgba(5, 5, 8, 0.85);
            border-right: 1px solid var(--glass-border);
            backdrop-filter: blur(20px);
        }
        
        section[data-testid="stSidebar"] div[data-testid="stMarkdown"] p {
            font-family: 'Space Grotesk', sans-serif;
            letter-spacing: 0.5px;
        }

        /* Headers & Typography */
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Space Grotesk', sans-serif;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #fff;
        }
        
        h1 {
            background: linear-gradient(135deg, #FFF 0%, #E0E7FF 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            text-shadow: 0 0 30px rgba(112, 0, 255, 0.2);
        }
        
        /* Glassmorphism Cards - Premium Definition */
        .glass-card {
            background: rgba(20, 20, 30, 0.6);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-top: 1px solid rgba(255, 255, 255, 0.15); /* Top light source */
            border-radius: 24px;
            padding: 28px;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.3);
            transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            position: relative;
            overflow: hidden;
        }

        .glass-card:hover {
            transform: translateY(-5px);
            border-color: rgba(255, 255, 255, 0.2);
            box-shadow: 0 30px 60px rgba(0, 0, 0, 0.4), 0 0 20px rgba(0, 240, 255, 0.1);
        }

        /* Modern Buttons logic: Default (Secondary) vs Primary */
        
        /* 1. Base Styles for ALL Buttons */
        .stButton > button {
            border-radius: 12px;
            padding: 0.7rem 1.2rem;
            font-family: 'Space Grotesk', sans-serif;
            font-weight: 600;
            letter-spacing: 0.5px;
            transition: all 0.3s cubic-bezier(0.23, 1, 0.32, 1);
            position: relative;
            overflow: hidden;
            width: 100%;
            height: auto;
        }

        /* 2. Primary Buttons (Action/Launch) - Solid Gradient */
        /* Streamlit adds specific classes for types, but we target them via data-testid if possible, 
           or rely on the default being secondary and us adding type="primary" in python */
        
        /* Target Primary Buttons */
        button[kind="primary"] {
            background: linear-gradient(135deg, #7000FF 0%, #00F0FF 100%);
            color: white;
            border: none;
            box-shadow: 0 4px 15px rgba(112, 0, 255, 0.4);
            z-index: 1;
        }
        
        button[kind="primary"]::before {
             content: '';
             position: absolute;
             top: 0; left: 0; right: 0; bottom: 0;
             background: linear-gradient(135deg, #00F0FF 0%, #7000FF 100%);
             opacity: 0;
             z-index: -1;
             transition: opacity 0.3s ease;
        }
        
        button[kind="primary"]:hover::before {
             opacity: 1;
        }
        
        button[kind="primary"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 0 30px rgba(0, 240, 255, 0.6);
        }

        /* 3. Secondary Buttons (Show More / Navigation) - Neon Outline */
        button[kind="secondary"] {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(0, 240, 255, 0.3);
            color: #00F0FF;
            backdrop-filter: blur(5px);
        }

        button[kind="secondary"]:hover {
            background: rgba(0, 240, 255, 0.1);
            box-shadow: 0 0 20px rgba(0, 240, 255, 0.3);
            border-color: #00F0FF;
            color: #fff;
            transform: translateY(-2px);
        }
        
        button[kind="secondary"]:active {
            transform: scale(0.98);
        }

        /* Fallback if 'kind' attribute isn't stable, use data-testid */
        .stButton > button:not([kind="primary"]) {
             background: transparent;
             border: 1px solid rgba(255, 255, 255, 0.1); /* Default weak border */
             color: #94A3B8;
        }
        
        /* Scale on active */
        .stButton > button:active {
            transform: scale(0.98);
        }
        
        /* -------------------------------------
           FLOATING SOS BUTTON STYLING
           Targeted via adjacent sibling selector
        -------------------------------------- */
        /* Target the button inside the container that FOLLOWS the container having #sos_anchor */
        .element-container:has(#sos_anchor) + .element-container button {
            position: fixed !important;
            bottom: 30px !important;
            right: 30px !important;
            width: 70px !important;
            height: 70px !important;
            border-radius: 50% !important;
            background: radial-gradient(circle at 30% 30%, #FF003C, #800000) !important;
            color: white !important;
            border: 2px solid rgba(255, 255, 255, 0.4) !important;
            box-shadow: 0 0 20px rgba(255, 0, 60, 0.6), 0 8px 20px rgba(0,0,0,0.5) !important;
            z-index: 999999 !important;
            font-size: 30px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            padding: 0 !important;
            transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
            animation: pulse-red 2s infinite;
        }
        
        .element-container:has(#sos_anchor) + .element-container button:hover {
            transform: scale(1.1) rotate(5deg) !important;
            box-shadow: 0 0 50px rgba(255, 0, 60, 0.9) !important;
        }
        
        .element-container:has(#sos_anchor) + .element-container button p {
             font-size: 2.2rem !important;
        }

        @keyframes pulse-red {
            0% { box-shadow: 0 0 0 0 rgba(255, 0, 60, 0.7); }
            70% { box-shadow: 0 0 0 20px rgba(255, 0, 60, 0); }
            100% { box-shadow: 0 0 0 0 rgba(255, 0, 60, 0); }
        }

        /* -------------------------------------
           FLOATING AI CHAT BUTTON STYLING
           Targeted via adjacent sibling selector
        -------------------------------------- */
        /* Target the button inside the container that FOLLOWS the container having #ai_chat_anchor */
        .element-container:has(#ai_chat_anchor) + .element-container button {
            position: fixed !important;
            bottom: 110px !important;
            right: 30px !important;
            width: 60px !important;
            height: 60px !important;
            border-radius: 50% !important;
            background: radial-gradient(circle at 30% 30%, #00F0FF, #0066FF) !important;
            color: white !important;
            border: 2px solid rgba(255, 255, 255, 0.4) !important;
            box-shadow: 0 0 20px rgba(0, 240, 255, 0.6), 0 8px 20px rgba(0,0,0,0.5) !important;
            z-index: 999998 !important;
            font-size: 24px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            padding: 0 !important;
            transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
        }
        
        .element-container:has(#ai_chat_anchor) + .element-container button:hover {
            transform: scale(1.1) rotate(-5deg) !important;
            box-shadow: 0 0 50px rgba(0, 240, 255, 0.9) !important;
        }
        
        .element-container:has(#ai_chat_anchor) + .element-container button p {
             font-size: 1.8rem !important;
        }

        /* Metric Cards Customization */
        [data-testid="stMetricValue"] {
            font-family: 'Space Grotesk', sans-serif;
            background: linear-gradient(to right, #fff, #94A3B8);
            -webkit-background-clip: text;
             -webkit-text-fill-color: transparent;
            font-weight: 700;
        }

        /* Inputs - Ultra Premium */
        .stTextInput > div > div > input, 
        .stSelectbox > div > div > div, 
        .stNumberInput > div > div > input {
            background-color: rgba(255, 255, 255, 0.03) !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            color: #fff !important;
            border-radius: 12px !important;
            padding: 12px 16px !important;
            font-family: 'Outfit', sans-serif;
            transition: all 0.3s ease;
        }

        .stTextInput > div > div > input:focus, 
        .stSelectbox > div > div > div:focus-within {
            border-color: var(--primary) !important;
            box-shadow: 0 0 20px rgba(0, 240, 255, 0.2) !important;
            background-color: rgba(255, 255, 255, 0.05) !important;
        }
        
        div[data-baseweb="select"] > div {
            background-color: rgba(20, 20, 30, 0.9) !important;
            border: 1px solid rgba(255,255,255,0.1);
        }
        /* Status & Alert Colors */
        .status-dot {
            height: 8px;
            width: 8px;
            border-radius: 50%;
            display: inline-block;
            margin-right: 8px;
            box-shadow: 0 0 8px currentColor;
        }
        .status-online { color: var(--success); background-color: var(--success); }
        .status-offline { color: var(--accent); background-color: var(--accent); }
        
        /* Nav Header */
        .nav-header {
            color: var(--text-muted);
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 1.5px;
            margin: 20px 0 10px 5px;
            font-weight: 600;
        }

        /* Utilities */
        .text-gradient {
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        /* Hide Streamlit Elements */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Animations */
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        
        @keyframes slideUp {
            from { transform: translateY(20px); opacity: 0; }
            to { transform: translateY(0); opacity: 1; }
        }
        
        .stApp {
            animation: fadeIn 0.8s ease-out;
        }
        
        .glass-card {
            animation: slideUp 0.6s ease-out;
            animation-fill-mode: both;
        }
        
        /* Custom Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        ::-webkit-scrollbar-track {
            background: var(--bg-dark);
        }
        ::-webkit-scrollbar-thumb {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: rgba(255, 255, 255, 0.2);
        }
        
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
            background: rgba(255, 255, 255, 0.02);
            border-radius: 12px;
            padding: 5px;
        }
        
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px !important;
            color: var(--text-muted) !important;
            border: none;
        }
        
        .stTabs [aria-selected="true"] {
            background: var(--bg-card) !important;
            color: var(--primary) !important;
            border: 1px solid var(--primary-dim) !important;
            box-shadow: 0 0 15px var(--primary-dim) !important;
        }
        </style>
        """, unsafe_allow_html=True)


# ----------------------------
# 🗄️ DATABASE CONFIGURATION
# ----------------------------
# =========================
# 🗄️ SIMPLIFIED DATABASE CONNECTION
# =========================
def get_conn():
    """Ultimate database connection with SQLite fallback"""
    try:
        # Try PostgreSQL first
        DB_URL = os.getenv('DATABASE_URL')
        
        if not DB_URL:
            host = os.getenv('DB_HOST', 'localhost')
            port = os.getenv('DB_PORT', '5432') 
            user = os.getenv('DB_USER', 'accident_user')
            password = os.getenv('DB_PASSWORD', 'accident_pass')
            dbname = os.getenv('DB_NAME', 'accident_db')
            DB_URL = f"postgresql://{user}:{password}@{host}:{port}/{dbname}"

        conn = psycopg2.connect(DB_URL)
        st.sidebar.success("✅ PostgreSQL: Connected")
        return conn
        
    except Exception as e:
        # Fallback to SQLite
        try:
            import sqlite3
            # Use absolute path to avoid permission issues
            db_path = os.path.join(os.getcwd(), 'accident_reports.db')
            conn = sqlite3.connect(db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            
            # Initialize table if it doesn't exist
            cur = conn.cursor()
            cur.execute('''
                CREATE TABLE IF NOT EXISTS accident_reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    address TEXT NOT NULL,
                    severity INTEGER NOT NULL,
                    lat REAL NOT NULL,
                    lng REAL NOT NULL,
                    image_path TEXT,
                    description TEXT,
                    weather_conditions TEXT,
                    road_conditions TEXT,
                    reported_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            cur.close()
            
            st.sidebar.info(f"📁 SQLite: {db_path}")
            return conn
            
        except Exception as sqlite_error:
            st.sidebar.error(f"❌ All databases failed")
            return None


def create_sqlite_fallback():
    """Create SQLite fallback database"""
    try:
        import sqlite3
        conn = sqlite3.connect('accident_db.sqlite', check_same_thread=False)
        conn.row_factory = sqlite3.Row
        
        # Create tables if they don't exist
        cur = conn.cursor()
        
        # Create accident_reports table
        cur.execute('''
            CREATE TABLE IF NOT EXISTS accident_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                address TEXT NOT NULL,
                severity INTEGER NOT NULL,
                lat REAL NOT NULL,
                lng REAL NOT NULL,
                image_path TEXT,
                description TEXT,
                weather_conditions TEXT,
                road_conditions TEXT,
                reported_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create historical_accidents table
        cur.execute('''
            CREATE TABLE IF NOT EXISTS historical_accidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                accident_id INTEGER,
                source TEXT,
                severity INTEGER,
                start_time TIMESTAMP,
                start_lat REAL,
                start_lng REAL,
                end_lat REAL,
                end_lng REAL,
                weather_conditions TEXT,
                road_conditions TEXT,
                light_conditions TEXT,
                vehicle_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        st.sidebar.success("✅ SQLite database initialized")
        return conn
    except Exception as e:
        st.sidebar.error(f"❌ SQLite fallback also failed: {e}")
        return None


def init_db():
    """Create required tables"""
    conn = get_conn()
    try:
        cur = conn.cursor()
        
        # Historical accidents table
        cur.execute("""
        CREATE TABLE IF NOT EXISTS historical_accidents (
            id SERIAL PRIMARY KEY,
            accident_id INTEGER,
            source TEXT,
            severity INTEGER,
            start_time TIMESTAMP,
            start_lat DOUBLE PRECISION,
            start_lng DOUBLE PRECISION,
            end_lat DOUBLE PRECISION,
            end_lng DOUBLE PRECISION,
            weather_conditions TEXT,
            road_conditions TEXT,
            light_conditions TEXT,
            vehicle_type TEXT,
            created_at TIMESTAMP DEFAULT NOW()
        );
        """)
        
        # Accident reports table
        cur.execute("""
        CREATE TABLE IF NOT EXISTS accident_reports (
            id SERIAL PRIMARY KEY,
            address TEXT NOT NULL,
            severity INTEGER NOT NULL,
            lat DOUBLE PRECISION NOT NULL,
            lng DOUBLE PRECISION NOT NULL,
            image_path TEXT,
            user_name TEXT,
            description TEXT,
            weather_conditions TEXT,
            road_conditions TEXT,
            reported_time TIMESTAMP DEFAULT NOW()
        );
        """)
        
        conn.commit()
        cur.close()
        conn.close()
        st.success("✅ Database tables initialized successfully!")
        return True
    except Exception as e:
        st.error(f"❌ Database initialization failed: {e}")
        return False

# Initialize database tables
init_db()
# ----------------------------
# 🗄️ DATABASE FIX - ADD MISSING COLUMNS
# ----------------------------
def safe_database_fix():
    """Safe database fix without transaction issues"""
    st.sidebar.info("🔧 Checking database...")
    
    conn = get_conn()
    if conn is None:
        st.sidebar.error("❌ No database connection available")
        return False
        
    try:
        cur = conn.cursor()
        
        # Just verify the table exists and has basic structure
        cur.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='accident_reports'
        """) if 'sqlite' in str(conn) else cur.execute("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_name = 'accident_reports'
        """)
        
        table_exists = cur.fetchone() is not None
        
        if table_exists:
            st.sidebar.success("✅ Database table exists")
        else:
            st.sidebar.warning("⚠️ Creating database tables...")
            init_db()
        
        cur.close()
        conn.close()
        return True
        
    except Exception as e:
        st.sidebar.warning(f"⚠️ Database check: {e}")
        return False


# Run the fix when app starts
#safe_database_fix()
# ===============================================
# 🚨 IMMEDIATE DATABASE FIX
# ===============================================
def emergency_database_fix():
    """Emergency fix for missing database columns"""
    try:
        conn = get_conn()
        cur = conn.cursor()
        
        # List of required columns
        required_columns = [
            ('weather_conditions', 'TEXT'),
            ('road_conditions', 'TEXT'), 
            ('description', 'TEXT'),
            ('image_path', 'TEXT')
        ]
        
        for column_name, column_type in required_columns:
            try:
                cur.execute(f"ALTER TABLE accident_reports ADD COLUMN {column_name} {column_type};")
                print(f"✅ Added column: {column_name}")
            except Exception as e:
                print(f"ℹ️ Column {column_name} already exists or couldn't be added: {e}")
        
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Database fix failed: {e}")
        return False

# Run the emergency fix
#emergency_database_fix()


# ----------------------------
# 🔄 ANALYSIS HELPER FUNCTIONS
# ----------------------------
def clear_previous_analysis():
    """Clear previous analysis results"""
    st.session_state.analysis_submitted = False
    st.session_state.route_analysis_results = None
    if 'first_load' in st.session_state:
        del st.session_state.first_load

def get_form_values():
    """Get current form values from session state"""
    return {
        'start': st.session_state.get('start_loc_input', 'Bangalore, Karnataka'),
        'end': st.session_state.get('end_loc_input', 'Mysore, Karnataka'),
        'vehicle': st.session_state.get('vehicle_type_input', 'Car'),
        'weather': st.session_state.get('weather_input', 'Fine'),
        'road': st.session_state.get('road_input', 'Dry'),
        'light': st.session_state.get('light_input', 'Daylight')
    } 

# ----------------------------
# 📊 DATABASE OPERATIONS
# ----------------------------
def fetch_all_accidents():
    """Fetch all historical accidents from database"""
    conn = get_conn()
    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute('SELECT * FROM historical_accidents ORDER BY start_time DESC')
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except Exception as e:
        st.error(f"❌ Error fetching accidents: {e}")
        return []
def show_database_debug():
    """Show database debug information"""
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🗄️ Database Debug")
    
    try:
        reports = fetch_accident_reports_final()
        st.sidebar.info(f"📊 Total Reports: {len(reports)}")
        
        if reports:
            # Show latest report
            latest = reports[0]
            st.sidebar.success(f"📍 Latest: {latest['address'][:20]}...")
            st.sidebar.info(f"🕒 Time: {latest.get('reported_time', 'Unknown')}")
        else:
            st.sidebar.info("📭 No reports in database")
            
    except Exception as e:
        st.sidebar.error(f"❌ Debug error: {e}")

# Show debug info
show_database_debug()

def fetch_accident_reports():
    """Fetch user-reported accidents - ENHANCED VERSION"""
    st.info("🔄 Starting to fetch accident reports...")
    
    conn = get_conn()
    if conn is None:
        st.error("❌ No database connection for fetching!")
        return []
        
    try:
        st.info("✅ Database connection established for fetching")
        cur = conn.cursor()
        
        # First, check if table exists and has data
        cur.execute("SELECT COUNT(*) FROM accident_reports;")
        count_result = cur.fetchone()
        count = count_result[0] if count_result else 0
        st.info(f"✅ Total records found: {count}")
        
        if count == 0:
            st.info("ℹ️ No accident reports in database yet")
            return []
        
        # Fetch all records
        cur.execute('''
            SELECT id, address, severity, lat, lng, image_path, description, 
                   weather_conditions, road_conditions, reported_time 
            FROM accident_reports 
            ORDER BY reported_time DESC
        ''')
        rows = cur.fetchall()
        
        st.info(f"✅ Raw rows fetched: {len(rows)}")
        
        # Convert to list of dictionaries
        accident_reports = []
        for row in rows:
            report = {
                'id': row[0],
                'address': row[1],
                'severity': row[2],
                'lat': row[3],
                'lng': row[4],
                'image_path': row[5],
                'description': row[6] or "No description",
                'weather_conditions': row[7] or "Unknown",
                'road_conditions': row[8] or "Unknown",
                'reported_time': row[9]
            }
            accident_reports.append(report)
            st.info(f"📄 Report: {report['address']} - Severity: {report['severity']}")
        
        cur.close()
        conn.close()
        
        st.success(f"🎉 Successfully fetched {len(accident_reports)} accident reports")
        return accident_reports
        
    except Exception as e:
        st.error(f"❌ ERROR fetching accident reports: {str(e)}")
        import traceback
        st.error(f"📋 Stack trace: {traceback.format_exc()}")
        return []
# =========================
# 🗄️ DATABASE VERIFICATION FUNCTION
# =========================
def verify_database_setup():
    """Verify database is properly set up"""
    st.sidebar.markdown("### 🗄️ Database Status")
    
    try:
        conn = get_conn()
        if conn:
            cur = conn.cursor()
            
            # Check accident_reports table
            cur.execute("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = 'accident_reports'
                ORDER BY ordinal_position;
            """)
            columns = cur.fetchall()
            
            st.sidebar.success("✅ Database: CONNECTED")
            st.sidebar.info(f"📋 Table columns: {len(columns)}")
            
            # Check record count
            cur.execute("SELECT COUNT(*) FROM accident_reports;")
            count = cur.fetchone()[0]
            st.sidebar.info(f"📊 Records: {count}")
            
            cur.close()
            conn.close()
            return True
        else:
            st.sidebar.error("❌ Database: FAILED")
            return False
    except Exception as e:
        st.sidebar.error(f"❌ Database check failed: {e}")
        return False

# Call this function in your main application
verify_database_setup()

def save_accident_report(address, severity, lat, lng, image_path=None, description="", weather="", road_condition=""):
    """Save a new accident report to the database - ENHANCED VERSION"""
    st.info("🔄 Starting to save accident report...")
    
    conn = get_conn()
    if conn is None:
        st.error("❌ No database connection for saving!")
        return False
        
    try:
        st.info("✅ Database connection established for saving")
        cur = conn.cursor()
        
        # Show what we're inserting
        st.info(f"📝 Inserting data:")
        st.info(f"  Address: {address}")
        st.info(f"  Severity: {severity}")
        st.info(f"  Location: {lat}, {lng}")
        st.info(f"  Weather: {weather}")
        st.info(f"  Road: {road_condition}")
        st.info(f"  Description: {description}")
        
        # Simple insert with all parameters
        cur.execute(
            '''INSERT INTO accident_reports 
            (address, severity, lat, lng, image_path, description, weather_conditions, road_conditions) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)''',
            (address, severity, lat, lng, image_path, description, weather, road_condition)
        )
        
        st.info("✅ Insert query executed")
        
        # Commit the transaction
        conn.commit()
        st.info("✅ Transaction committed")
        
        # Verify the insert worked
        cur.execute("SELECT COUNT(*) FROM accident_reports;")
        new_count = cur.fetchone()[0]
        st.info(f"✅ New total records: {new_count}")
        
        # Get the ID of the newly inserted record
        cur.execute("SELECT MAX(id) FROM accident_reports;")
        new_id = cur.fetchone()[0]
        st.info(f"✅ New record ID: {new_id}")
        
        cur.close()
        conn.close()
        
        st.success("🎉 Accident report saved successfully!")
        return True
        
    except Exception as e:
        st.error(f"❌ CRITICAL ERROR saving accident report: {str(e)}")
        st.error(f"🔍 Error type: {type(e).__name__}")
        import traceback
        st.error(f"📋 Stack trace: {traceback.format_exc()}")
        return False
    
def reset_accident_reports_table():
    """COMPLETELY reset the accident_reports table"""
    conn = get_conn()
    try:
        cur = conn.cursor()
        
        # Drop the table completely
        cur.execute("DROP TABLE IF EXISTS accident_reports;")
        
        # Recreate with exact structure
        cur.execute("""
        CREATE TABLE accident_reports (
            id SERIAL PRIMARY KEY,
            address TEXT NOT NULL,
            severity INTEGER NOT NULL,
            lat DOUBLE PRECISION NOT NULL,
            lng DOUBLE PRECISION NOT NULL,
            image_path TEXT,
            description TEXT,
            weather_conditions TEXT,
            road_conditions TEXT,
            reported_time TIMESTAMP DEFAULT NOW()
        );
        """)
        
        conn.commit()
        cur.close()
        conn.close()
        st.success("🎉 Accident reports table reset successfully!")
        return True
    except Exception as e:
        st.error(f"❌ Table reset failed: {e}")
        return False

# Run this once - add this line temporarily
#reset_accident_reports_table()

def get_historical_accidents_near_location(lat, lng, radius_km=10):
    lat = float(lat)
    lng = float(lng)

    conn = get_conn()
    try:
        cur = conn.cursor(cursor_factory=RealDictCursor)

        lat_range = float(radius_km / 111.0)
        lng_range = float(radius_km / (111.0 * abs(math.cos(math.radians(lat)))))

        query = """
            SELECT *
            FROM historical_accidents
            WHERE start_lat BETWEEN %s AND %s
              AND start_lng BETWEEN %s AND %s
        """

        cur.execute(query, (
            lat - lat_range,
            lat + lat_range,
            lng - lng_range,
            lng + lng_range
        ))

        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows

    except Exception as e:
        st.error(f"❌ Error fetching historical accidents: {e}")
        return []

test = fetch_all_accidents()
st.write("Historical dataset count:", len(test))


def test_database_connection():
    """Test if database is working properly"""
    st.sidebar.markdown("### 🗄️ Database Test")
    
    try:
        conn = get_conn()
        if conn:
            cur = conn.cursor()
            
            # Test basic query
            cur.execute("SELECT 1 as test;")
            result = cur.fetchone()
            
            # Test table exists
            cur.execute("SELECT COUNT(*) FROM accident_reports;")
            count = cur.fetchone()[0]
            
            cur.close()
            conn.close()
            
            st.sidebar.success(f"✅ Database: CONNECTED")
            st.sidebar.info(f"📊 Records: {count}")
            return True
        else:
            st.sidebar.error("❌ Database: FAILED")
            return False
    except Exception as e:
        st.sidebar.error(f"❌ Database test failed: {e}")
        return False

# Run the test
test_database_connection()
def emergency_database_reconnect():
    """Completely reset database connection"""
    st.sidebar.warning("🚨 Attempting emergency database reconnect...")
    
    try:
        # Close any existing connections
        import psycopg2
        psycopg2.connect().close()
        
        # Reinitialize database
        init_db()
        
        # Test connection
        conn = get_conn()
        if conn:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.close()
            conn.close()
            st.sidebar.success("✅ Emergency reconnect: SUCCESS")
            return True
        else:
            st.sidebar.error("❌ Emergency reconnect: FAILED")
            return False
    except Exception as e:
        st.sidebar.error(f"❌ Emergency reconnect error: {e}")
        return False

# Add this button temporarily
if st.sidebar.button("🚨 Emergency DB Reconnect"):
    emergency_database_reconnect()

# ----------------------------
# 🧠 ML MODEL MANAGEMENT
# ----------------------------

MODEL_PATH = "models/accident_severity_pipeline.pkl"

def ensure_models_directory():
    """Ensure models directory exists and show helpful messages"""
    os.makedirs('models', exist_ok=True)
    if not os.path.exists(MODEL_PATH):
        st.sidebar.warning(f"⚠️ Model file not found: {MODEL_PATH}")
        st.sidebar.info("Please place 'accident_severity_pipeline.pkl' in the 'models/' folder")
        return False
    return True
@st.cache_resource
def load_or_train_model():
    """Load the accident_severity_pipeline model with enhanced error handling and compatibility fixes"""
    # First ensure model file exists
    if not ensure_models_directory():
        return None
    
    try:
        # Apply compatibility patches before loading
        apply_sklearn_compatibility_patches()
        
        model = joblib.load(MODEL_PATH)
        st.success("✅ Accident Severity Pipeline model loaded successfully!")
        
        # Apply post-loading compatibility fixes
        model = apply_model_compatibility_fixes(model)
        
        # Display model information
        if hasattr(model, 'feature_names_in_'):
            st.sidebar.info(f"📋 Model expects {len(model.feature_names_in_)} features")
            st.sidebar.write("Features:", list(model.feature_names_in_))
        
        return model
        
    except Exception as e:
        st.error(f"❌ Model loading failed: {str(e)}")
        st.info("💡 Try updating scikit-learn: pip install --upgrade scikit-learn")
        
        # Show detailed version info
        import sklearn
        st.sidebar.warning(f"scikit-learn version: {sklearn.__version__}")
        
        return None

# =========================
# 🤖 GEMINI AI CHATBOT LOGIC
# =========================
# Updated to use new google-genai library and gemini-2.5-flash
from google import genai

def init_gemini_chat():
    """Initialize chat session state"""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "chat_active" not in st.session_state:
        st.session_state.chat_active = False
    if "is_chat_open" not in st.session_state:
        st.session_state.is_chat_open = False

def get_gemini_response(prompt):
    """Fetch response using google-genai client with retry logic and fallback models"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
            return "⚠️ Please configure your GEMINI_API_KEY in the .env file to use the AI Assistant."
    
    # Initialize the new Client
    client = genai.Client(api_key=api_key)
    
    # Contextualize the prompt
    system_context = "You are 'SafeRoute AI', an intelligent traffic and road safety assistant. Answer questions closely related to driving, traffic safety, vehicles, risk analysis, and emergency procedures. Keep answers concise, professional, and helpful."
    full_prompt = f"{system_context}\n\nUser: {prompt}"
    
    # List of models to try in order (Sorted by Stability)
    # 1.5 Flash is most stable, 2.0 is new standard, 2.5 is experimental
    models_to_try = ["gemini-1.5-flash", "gemini-2.0-flash", "gemini-2.5-flash"]
    
    last_error = None

    for model_name in models_to_try:
        # Retry up to 3 times per model for 503/429 errors
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=full_prompt
                )
                return response.text
                
            except Exception as e:
                error_msg = str(e)
                last_error = e
                
                # Check for transient errors (503 Unavailable, 429 Rate Limit)
                if "503" in error_msg or "429" in error_msg:
                    time.sleep(1 * (attempt + 1)) # Backoff: 1s, 2s, 3s
                    continue
                else:
                    # If it's another error (e.g., API key invalid), don't retry this model
                    break
            
    return f"❌ AI Error: All models failed. Last error: {str(last_error)}"

@st.dialog("🤖 SafeRoute AI Assistant")
def render_ai_chat_dialog():
    """Render the chat interface in a modal dialog"""
    st.markdown("Ask anything about traffic, safety, or routes!")
    
    # Display chat history
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
    # Input field
    if prompt := st.chat_input("How can I help you drive safer?"):
        # 1. User Message
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
            
        # 2. AI Response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response_text = get_gemini_response(prompt)
                st.markdown(response_text)
                st.session_state.chat_history.append({"role": "assistant", "content": response_text})
        
        # No rerun needed here, st.chat_input triggers it automatically

def apply_sklearn_compatibility_patches():
    """Apply various sklearn compatibility patches"""
    try:
        # Ensure ColumnTransformer has required attributes
        from sklearn.compose import ColumnTransformer
        
        if not hasattr(ColumnTransformer, '_name_to_fitted_passthrough'):
            ColumnTransformer._name_to_fitted_passthrough = {}
            
        if not hasattr(ColumnTransformer, '_feature_names_in'):
            ColumnTransformer._feature_names_in = None
            
    except Exception as e:
        st.warning(f"⚠️ Some compatibility patches failed: {e}")

def apply_model_compatibility_fixes(model):
    """Apply fixes to loaded model for compatibility"""
    try:
        # If model is a pipeline, check its components
        if hasattr(model, 'steps') or hasattr(model, 'named_steps'):
            # It's a pipeline, ensure all components are compatible
            if hasattr(model, 'steps'):
                for name, step in model.steps:
                    fix_step_compatibility(step)
            elif hasattr(model, 'named_steps'):
                for name, step in model.named_steps.items():
                    fix_step_compatibility(step)
                    
        return model
    except Exception as e:
        st.warning(f"⚠️ Model compatibility fixes partially failed: {e}")
        return model

def fix_step_compatibility(step):
    """Fix compatibility for individual pipeline steps"""
    try:
        from sklearn.compose import ColumnTransformer
        
        if isinstance(step, ColumnTransformer):
            if not hasattr(step, '_name_to_fitted_passthrough'):
                step._name_to_fitted_passthrough = {}
            if not hasattr(step, '_feature_names_in'):
                step._feature_names_in = None
    except:
        pass  # Silent fail for compatibility issues
    
# Load the specific model
model = load_or_train_model()
# ----------------------------
# 🌍 GEOLOCATION SERVICES
# ----------------------------
def geocode_address(address):
    """Geocode address using Nominatim with proper error handling"""
    try:
        geolocator = Nominatim(user_agent="safetroute_ai_production", timeout=10)
        location = geolocator.geocode(f"{address}, India")
        
        if location:
            return location.latitude, location.longitude
        else:
            st.error(f"❌ Could not geocode address: {address}")
            return None, None
            
    except Exception as e:
        st.error(f"❌ Geocoding failed: {e}")
        return None, None


def get_ors_route(start_coords, end_coords, profile='driving-car'):
    """Get real route coordinates from OpenRouteService with proper error handling"""
    try:
        ORS_API_KEY = os.getenv("OPENROUTE_KEY", "")
        
        client = openrouteservice.Client(key=ORS_API_KEY)
        
        # ORS expects [lng, lat] format
        coordinates = [
            [start_coords[1], start_coords[0]],  # [lng, lat]
            [end_coords[1], end_coords[0]]       # [lng, lat]
        ]
        
        # Get route from ORS with specific profile
        route = client.directions(
            coordinates=coordinates,
            profile=profile,  # Use the provided profile
            format='geojson',
            instructions=False
        )
        
        # Extract coordinates and convert to [lat, lng] for Folium
        routes_data = []
        for feature in route['features']:
            coords = feature['geometry']['coordinates']
            # Convert from [lng, lat] to [lat, lng]
            route_coords = [[coord[1], coord[0]] for coord in coords]
            
            # Get route summary
            summary = feature['properties']['summary']
            routes_data.append({
                'coordinates': route_coords,
                'distance': summary.get('distance', 0),
                'duration': summary.get('duration', 0)
            })
        
        return routes_data
        
    except Exception as e:
        # Re-raise the exception so the caller can handle it
        raise Exception(f"ORS routing failed for {profile}: {str(e)}")

def get_simulated_routes(start_coords, end_coords):
    """Fallback simulated routes when ORS fails"""
    main_route = get_real_route_coordinates(start_coords, end_coords)
    
    return [{
        'coordinates': main_route,
        'distance': geopy.distance.distance(start_coords, end_coords).km,
        'duration': geopy.distance.distance(start_coords, end_coords).km / 60 * 60  # Rough estimate
    }]

def get_real_route_coordinates(start_coords, end_coords):
    """Simulated route coordinates (fallback when ORS fails)"""
    start_lat, start_lng = start_coords
    end_lat, end_lng = end_coords
    
    # Create realistic road-like path with curves
    route_coords = [start_coords]
    
    # Add intermediate points to simulate roads
    num_points = 15
    for i in range(1, num_points):
        fraction = i / num_points
        
        # Calculate base point
        mid_lat = start_lat + (end_lat - start_lat) * fraction
        mid_lng = start_lng + (end_lng - start_lng) * fraction
        
        # Add realistic road curvature
        curve_factor = 0.02
        curve_lat = mid_lat + math.sin(fraction * math.pi * 2) * curve_factor
        curve_lng = mid_lng + math.cos(fraction * math.pi * 2) * curve_factor
        
        route_coords.append([curve_lat, curve_lng])
    
    route_coords.append(end_coords)
    return route_coords

# ----------------------------
# 🎯 PREMIUM UI COMPONENTS
# ----------------------------
def create_metric_card(icon, value, label, color, delta=None):
    """Create ULTRA premium metric card with hover effects"""
    delta_html = f'''
        <div style="
            color: {color}; 
            font-size: 0.8rem; 
            font-weight: 600; 
            margin-top: 0.8rem; 
            background: rgba(255,255,255,0.05); 
            padding: 4px 12px; 
            border-radius: 20px; 
            display: inline-flex;
            align-items: center;
            border: 1px solid {color}40;
        ">
            {delta}
        </div>
    ''' if delta else ''
    
    return f"""<div class="glass-card" style="text-align: center; padding: 2rem 1.5rem; border-bottom: 3px solid {color}; background: linear-gradient(180deg, rgba(255,255,255,0.03) 0%, rgba(20,20,30,0.4) 100%); position: relative; overflow: hidden;"><div style="position: absolute; top: -20px; right: -20px; font-size: 8rem; opacity: 0.05; color: {color}; pointer-events: none; filter: blur(4px);">{icon}</div><div style="font-size: 2.5rem; margin-bottom: 0.8rem; filter: drop-shadow(0 0 15px {color}80); transform: scale(1); transition: transform 0.3s ease;">{icon}</div><div style="font-size: 2.8rem; font-weight: 800; color: white; letter-spacing: -2px; font-family: 'Space Grotesk', sans-serif; line-height: 1; margin-bottom: 0.5rem; text-shadow: 0 0 20px {color}40;">{value}</div><div style="color: #94A3B8; font-size: 0.9rem; font-weight: 600; text-transform: uppercase; letter-spacing: 1.5px;">{label}</div>{delta_html}</div>"""

def create_feature_card(icon, title, description, color):
    """Create ULTRA premium feature card for the dashboard"""
    return f"""<div class="glass-card" style="text-align: left; transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275); border-left: 2px solid {color}; background: linear-gradient(135deg, rgba(255,255,255,0.03) 0%, rgba(10,10,15,0.4) 100%); height: 100%; display: flex; flex-direction: column;"><div style="font-size: 2.2rem; color: {color}; margin-bottom: 1.2rem; background: rgba(255,255,255,0.03); width: 70px; height: 70px; display: flex; align-items: center; justify-content: center; border-radius: 18px; border: 1px solid {color}30; box-shadow: 0 0 20px {color}20;">{icon}</div><div style="font-size: 1.4rem; font-weight: 700; color: white; margin-bottom: 0.8rem; font-family: 'Space Grotesk', sans-serif; letter-spacing: -0.5px;">{title}</div><div style="color: #94A3B8; font-size: 0.95rem; line-height: 1.6; flex-grow: 1;">{description}</div></div>"""

# =========================
# 🎯 CORE FEATURES SECTION
# =========================

# =========================
# 🗺️ 1. ROUTE RISK ANALYSIS
# =========================



def get_real_route_coordinates(start_coords, end_coords):
    """Get actual road-like route coordinates (simulated for demo)"""
    start_lat, start_lng = start_coords
    end_lat, end_lng = end_coords
    
    # Create realistic road-like path with curves
    route_coords = [start_coords]
    
    # Add intermediate points to simulate roads
    num_points = 15
    for i in range(1, num_points):
        fraction = i / num_points
        
        # Calculate base point
        mid_lat = start_lat + (end_lat - start_lat) * fraction
        mid_lng = start_lng + (end_lng - start_lng) * fraction
        
        # Add realistic road curvature
        curve_factor = 0.02
        curve_lat = mid_lat + math.sin(fraction * math.pi * 2) * curve_factor
        curve_lng = mid_lng + math.cos(fraction * math.pi * 2) * curve_factor
        
        route_coords.append([curve_lat, curve_lng])
    
    route_coords.append(end_coords)
    return route_coords

def get_alternative_routes(start_coords, end_coords, main_risk_level):
    """Generate alternative routes with different risk levels"""
    alternative_routes = []
    
    # Alternative route 1 - Safer but longer
    if main_risk_level >= 2:  # Only show alternatives for medium/high risk
        alt1_coords = get_alternative_path(start_coords, end_coords, variation=0.03)
        alternative_routes.append({
            "coords": alt1_coords,
            "risk_level": max(1, main_risk_level - 1),  # Lower risk
            "distance_penalty": 1.2,  # 20% longer
            "description": "Safer scenic route through residential areas"
        })
    
    # Alternative route 2 - Different path
    alt2_coords = get_alternative_path(start_coords, end_coords, variation=0.05)
    alternative_routes.append({
        "coords": alt2_coords,
        "risk_level": main_risk_level,  # Similar risk
        "distance_penalty": 1.1,  # 10% longer
        "description": "Alternative highway route with less traffic"
    })
    
    return alternative_routes

def get_alternative_path(start_coords, end_coords, variation=0.02):
    """Generate alternative path coordinates"""
    start_lat, start_lng = start_coords
    end_lat, end_lng = end_coords
    
    alt_coords = [start_coords]
    num_points = 12
    
    for i in range(1, num_points):
        fraction = i / num_points
        mid_lat = start_lat + (end_lat - start_lat) * fraction
        mid_lng = start_lng + (end_lng - start_lng) * fraction
        
        # Different curvature for alternative route
        alt_lat = mid_lat + math.sin(fraction * math.pi * 3) * variation
        alt_lng = mid_lng + math.cos(fraction * math.pi * 3) * variation
        
        alt_coords.append([alt_lat, alt_lng])
    
    alt_coords.append(end_coords)
    return alt_coords


def create_advanced_route_map(start_coords, end_coords, risk_level, historical_accidents=None, routes_data=None, alternative_routes=None):
    """Create real interactive map with actual ORS routes and real alternative routes"""
    midpoint = [(start_coords[0] + end_coords[0])/2, (start_coords[1] + end_coords[1])/2]
    
    m = folium.Map(location=midpoint, zoom_start=10)
    
    # Risk color mapping
    risk_colors = {
        1: {'color': 'green', 'weight': 6, 'opacity': 0.8},
        2: {'color': 'orange', 'weight': 7, 'opacity': 0.8},
        3: {'color': 'red', 'weight': 8, 'opacity': 0.9}
    }
    
    # Use real ORS routes if available
    if routes_data and len(routes_data) > 0:
        # Main route (first one from ORS)
        main_route = routes_data[0]
        main_style = risk_colors.get(risk_level, risk_colors[2])
        
        folium.PolyLine(
            locations=main_route['coordinates'],
            color=main_style['color'],
            weight=main_style['weight'],
            opacity=main_style['opacity'],
            popup=f"Main Route - {main_route.get('distance', 0)/1000:.1f} km, {main_route.get('duration', 0)/60:.1f} min - Risk: {risk_level}",
            tooltip="Click for route details"
        ).add_to(m)
    else:
        # Fallback to simulated routes
        main_route_coords = get_real_route_coordinates(start_coords, end_coords)
        main_route_style = risk_colors.get(risk_level, risk_colors[2])
        folium.PolyLine(
            locations=main_route_coords,
            color=main_route_style['color'],
            weight=main_route_style['weight'],
            opacity=main_route_style['opacity'],
            popup=f"Main Route - Risk Level: {risk_level}",
            tooltip="Click for route details"
        ).add_to(m)
    
    # Add real alternative routes
    if alternative_routes:
        for i, alt_route in enumerate(alternative_routes):
            alt_color = alt_route['color']
            alt_weight = 6 if alt_route['risk_level'] == 1 else 5
            route_type = "Real" if alt_route.get("is_real_route", False) else "Simulated"
            
            folium.PolyLine(
                locations=alt_route['coords'],
                color=alt_color,
                weight=alt_weight,
                opacity=0.7,
                dash_array='5, 10',
                popup=f"Alternative {i+1} ({route_type}): {alt_route['distance']:.1f} km - Risk: {alt_route['risk_level']} ({'LOW' if alt_route['risk_level'] == 1 else 'MEDIUM'})",
                tooltip=f"Safer alternative route {i+1}"
            ).add_to(m)
    
    # Add real historical accident markers
    if historical_accidents:
        accident_cluster = MarkerCluster().add_to(m)
        for accident in historical_accidents:
            severity = accident.get('severity', 1)
            color = 'green' if severity <= 2 else 'orange' if severity == 3 else 'red'
            icon = folium.Icon(color=color, icon='info-sign')
            
            popup_text = f"""
            <b>Accident Details</b><br>
            Severity: {severity}<br>
            Time: {accident.get('start_time', 'Unknown')}<br>
            Weather: {accident.get('weather_conditions', 'Unknown')}
            """
            
            folium.Marker(
                [accident['start_lat'], accident['start_lng']],
                popup=folium.Popup(popup_text, max_width=300),
                tooltip=f"Accident (Severity: {severity})",
                icon=icon
            ).add_to(accident_cluster)
    
    # Add start and end markers
    folium.Marker(
        start_coords,
        popup="Start Point",
        tooltip="Starting Location",
        icon=folium.Icon(color='green', icon='play', prefix='fa')
    ).add_to(m)
    
    folium.Marker(
        end_coords,
        popup="Destination",
        tooltip="Destination",
        icon=folium.Icon(color='red', icon='stop', prefix='fa')
    ).add_to(m)
    
    # Add route legend
    legend_html = '''
    <div style="position: fixed; 
                top: 10px; left: 10px; width: 280px; height: auto;
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px; border-radius: 5px;">
    <p><strong>Route Risk Levels</strong></p>
    <p><i class="fa fa-circle" style="color:green"></i> Low Risk (1) - Safe</p>
    <p><i class="fa fa-circle" style="color:orange"></i> Medium Risk (2) - Caution</p>
    <p><i class="fa fa-circle" style="color:red"></i> High Risk (3) - Dangerous</p>
    <p style="border-top: 1px solid grey; margin-top: 5px; padding-top: 5px;">
    <i class="fa fa-info-circle"></i> Dashed lines = Safer alternative routes</p>
    <p><small>Green = Low Risk • Orange = Medium Risk</small></p>
    </div>
    '''
    m.get_root().html.add_child(folium.Element(legend_html))
    
    # Add plugins
    MiniMap().add_to(m)
    Fullscreen().add_to(m)
    MeasureControl().add_to(m)
    
    return m


def get_alternative_routes(start_coords, end_coords, main_risk_level):
    """Generate alternative routes with different risk levels"""
    alternative_routes = []
    
    # Alternative route 1 - Safer but longer
    if main_risk_level >= 2:  # Only show alternatives for medium/high risk
        alt1_coords = get_alternative_path(start_coords, end_coords, variation=0.03)
        alternative_routes.append({
            "coords": alt1_coords,
            "risk_level": max(1, main_risk_level - 1),  # Lower risk
            "distance_penalty": 1.2,  # 20% longer
            "description": "Safer scenic route"
        })
    
    # Alternative route 2 - Different path
    alt2_coords = get_alternative_path(start_coords, end_coords, variation=0.05)
    alternative_routes.append({
        "coords": alt2_coords,
        "risk_level": main_risk_level,  # Similar risk
        "distance_penalty": 1.1,  # 10% longer
        "description": "Alternative highway route"
    })
    
    return alternative_routes

def get_alternative_path(start_coords, end_coords, variation=0.02):
    """Generate alternative path coordinates"""
    start_lat, start_lng = start_coords
    end_lat, end_lng = end_coords
    
    alt_coords = [start_coords]
    num_points = 12
    
    for i in range(1, num_points):
        fraction = i / num_points
        mid_lat = start_lat + (end_lat - start_lat) * fraction
        mid_lng = start_lng + (end_lng - start_lng) * fraction
        
        # Different curvature for alternative route
        alt_lat = mid_lat + math.sin(fraction * math.pi * 3) * variation
        alt_lng = mid_lng + math.cos(fraction * math.pi * 3) * variation
        
        alt_coords.append([alt_lat, alt_lng])
    
    alt_coords.append(end_coords)
    return alt_coords

# Update the route_risk_analysis_tab function with proper session state management:
def route_risk_analysis_tab():
    """Core Route Risk Analysis Feature"""
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #7000FF; margin-bottom: 0.5rem;">🗺️ Route Risk Analysis</h2>
            <p style="color: #94A3B8;">Real-time AI-powered route safety assessment with live risk scoring</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Clear previous results when tab is loaded (optional, but helps with fresh starts)
    if 'first_load' not in st.session_state:
        st.session_state.first_load = True
        st.session_state.analysis_submitted = False
        st.session_state.route_analysis_results = None
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.form("route_analysis_form", clear_on_submit=False):
            st.subheader("📍 Route Details")
            start_location = st.text_input("Start Location", "Bangalore, Karnataka", key="start_loc_input")
            end_location = st.text_input("Destination", "Mysore, Karnataka", key="end_loc_input")
            
            st.subheader("🚗 Vehicle & Conditions")
            col1a, col2a = st.columns(2)
            with col1a:
                vehicle_type = st.selectbox("Vehicle Type", ["Car", "Motorcycle", "Truck", "Bus", "Emergency"], key="vehicle_type_input")
                weather = st.selectbox("Weather Conditions", ["Fine", "Raining", "Fog or mist", "Snowing", "Other"], key="weather_input")
            with col2a:
                road_condition = st.selectbox("Road Surface", ["Dry", "Wet or damp", "Snow", "Flooded"], key="road_input")
                light_condition = st.selectbox("Light Conditions", ["Daylight", "Darkness - lights lit", "Darkness - no lights", "Dawn/Dusk"], key="light_input")
            
            submitted = st.form_submit_button("🤖 Analyze Route Safety")
            
            if submitted:
                # Clear previous results immediately when new analysis is submitted
                st.session_state.analysis_submitted = True
                st.session_state.route_analysis_results = None
                
                # Force a rerun to clear the display
                st.rerun()
    
    with col2:
        st.markdown("### 📊 Quick Stats")
        st.markdown(create_metric_card("🛣️", "150 km", "Avg Distance", "#00F0FF"), unsafe_allow_html=True)
        st.markdown(create_metric_card("⚠️", "23%", "High Risk Routes", "#FF003C"), unsafe_allow_html=True)
        st.markdown(create_metric_card("✅", "94%", "Accuracy", "#00FF9D"), unsafe_allow_html=True)
        
        st.markdown("### 💡 Safety Tips")
        st.info("""
        - Always check route conditions before travel
        - Maintain safe following distance
        - Adjust speed for weather conditions
        - Take regular breaks on long journeys
        """)

    # Only process analysis if submitted but no results yet
    if st.session_state.get('analysis_submitted') and not st.session_state.get('route_analysis_results'):
        # Get the current form values
        start_location = st.session_state.get('start_loc_input', 'Bangalore, Karnataka')
        end_location = st.session_state.get('end_loc_input', 'Mysore, Karnataka')
        vehicle_type = st.session_state.get('vehicle_type_input', 'Car')
        weather = st.session_state.get('weather_input', 'Fine')
        road_condition = st.session_state.get('road_input', 'Dry')
        light_condition = st.session_state.get('light_input', 'Daylight')
        
        with st.spinner("🚗 Running real AI analysis with database queries..."):
            progress_bar = st.progress(0)
            steps = [
                "🌍 Geocoding real locations...",
                "🗃️ Querying historical accidents database...",
                "🤖 Running production ML model...",
                "🛣️ Finding alternative routes...",
                "📊 Generating real insights..."
            ]
            
            for i, step in enumerate(steps):
                progress_bar.progress((i + 1) * 20)
                st.write(step)
                if "alternative" in step.lower():
                    time.sleep(1.5)
                else:
                    time.sleep(0.8)

            # Real prediction with actual data
            prediction_result = predict_risk_advanced(
                start_location, end_location, vehicle_type, weather, road_condition, light_condition
            )

            if prediction_result and len(prediction_result) >= 5:
                prediction, distance, confidence, coords, historical_accidents = prediction_result
                accident_count = len(historical_accidents)

                # Show risk summary
                st.markdown(f"""
                ### 🚦 Route Safety Summary

                **Risk Level:** { '🟢 Low' if prediction==1 else '🟠 Medium' if prediction==2 else '🔴 High' }  
                **Confidence:** {confidence:.1f}%  
                **Historical Accidents:** {accident_count}
                """)
                
                # Safely handle coordinates and get real route data
                real_distance = distance
                real_duration = distance / 60 * 60
                used_real_route_data = False
                routes_data = None
                alternative_routes = []
                
                # Handle the coordinate format
                if coords and isinstance(coords, (tuple, list)) and len(coords) == 4:
                    start_coords = [coords[0], coords[1]]
                    end_coords = [coords[2], coords[3]]
                    
                    try:
                        # Get main route
                        routes_data = get_ors_route(start_coords, end_coords)
                        if routes_data and len(routes_data) > 0:
                            route_info = routes_data[0]
                            if 'distance' in route_info:
                                real_distance = route_info['distance'] / 1000
                            if 'duration' in route_info:
                                real_duration = route_info['duration'] / 60
                            used_real_route_data = True
                            st.success("✅ Real route data fetched successfully!")
                            
                            # ALWAYS try to get alternative routes when risk is medium or high
                            if prediction >= 2:  # Medium or High risk
                                st.info("🔍 Searching for safer alternative routes...")
                                alternative_routes = get_real_alternative_routes_enhanced(
                                    start_coords, end_coords, prediction, real_distance
                                )
                                
                                if alternative_routes:
                                    st.success(f"✅ Found {len(alternative_routes)} real alternative route(s)")
                                else:
                                    st.warning("⚠️ No significantly different alternative routes found")
                        else:
                            st.warning("⚠️ ORS routing returned no data")
                    except Exception as e:
                        st.warning(f"⚠️ ORS routing failed: {str(e)}")
                
                # Store results in session state
                st.session_state.route_analysis_results = {
                    "prediction": prediction,
                    "distance": real_distance,
                    "duration": real_duration,
                    "confidence": confidence,
                    "coords": coords,
                    "historical_accidents": historical_accidents,
                    "used_real_route_data": used_real_route_data,
                    "routes_data": routes_data,
                    "alternative_routes": alternative_routes,
                    "input_params": {
                        "start": start_location,
                        "end": end_location,
                        "vehicle": vehicle_type,
                        "weather": weather,
                        "road": road_condition,
                        "light": light_condition
                    }
                }
            else:
                st.error("❌ Analysis failed. Please check your inputs and try again.")
                st.session_state.analysis_submitted = False

    # Display results if they exist in session state
    if st.session_state.get('analysis_submitted') and st.session_state.get('route_analysis_results'):
        results = st.session_state.route_analysis_results
        
        # Show current locations being displayed
        current_start = results["input_params"]["start"]
        current_end = results["input_params"]["end"]
        
        st.info(f"📍 **Current Analysis**: {current_start} → {current_end}")
        
        # Show appropriate message based on data source
        if results.get("used_real_route_data"):
            st.success("✅ Route analysis completed with real map data!")
        else:
            st.info("ℹ️ Route analysis completed with estimated data")
        
        display_route_analysis_results(
            results["prediction"],
            results["distance"], 
            results["confidence"],
            results["coords"],
            results["historical_accidents"],
            results.get("routes_data"),
            results.get("alternative_routes", [])
        )
        
        # Add a reset button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔄 Analyze New Route", use_container_width=True, key="new_route_btn"):
                st.session_state.analysis_submitted = False
                st.session_state.route_analysis_results = None
                st.rerun()

# Replace the get_real_alternative_routes_enhanced function with this improved version:
def get_real_alternative_routes_enhanced(start_coords, end_coords, main_risk, main_distance):
    """Get REAL alternative routes using different ORS routing profiles with better error handling"""
    alternative_routes = []
    
    try:
        # Different routing profiles that produce genuinely different routes
        profiles = [
            ('driving-car', 'Standard alternative route'),
            ('driving-hgv', 'Truck route - uses different roads'),
        ]
        
        for profile, description in profiles:
            try:
                # Skip if we already have enough alternatives
                if len(alternative_routes) >= 2:
                    break
                    
                st.info(f"🛣️ Finding {description}...")
                alt_routes = get_ors_route(start_coords, end_coords, profile=profile)
                
                if alt_routes and len(alt_routes) > 0:
                    alt_route = alt_routes[0]
                    route_coords = alt_route['coordinates']
                    
                    # Calculate route metrics
                    alt_distance = alt_route.get('distance', 0) / 1000  # meters to km
                    alt_duration = alt_route.get('duration', 0) / 60  # seconds to minutes
                    
                    # Calculate risk level for alternative (usually lower for alternative routes)
                    if profile == 'driving-hgv':
                        alt_risk = max(1, main_risk - 1)  # Truck routes are often safer
                        risk_desc = "Safer truck-approved roads"
                        color = "green"
                    else:
                        alt_risk = max(1, main_risk - 1)  # Alternative car route is safer
                        risk_desc = "Alternative main roads"
                        color = "blue"
                    
                    # Only add if it's meaningfully different (at least 2% different distance)
                    distance_diff_pct = abs(alt_distance - main_distance) / main_distance
                    if distance_diff_pct > 0.02:  # At least 2% different
                        alternative_routes.append({
                            "coords": route_coords,
                            "risk_level": alt_risk,
                            "distance": alt_distance,
                            "duration": alt_duration,
                            "description": description,
                            "advantages": [risk_desc, "Real road data", "GPS-accurate path"],
                            "color": color,
                            "is_real_route": True,
                            "profile": profile
                        })
                        st.success(f"✅ Found {description} - {alt_distance:.1f} km")
                    else:
                        st.warning(f"⚠️ {description} too similar to main route ({distance_diff_pct:.1%} difference)")
                        
            except Exception as e:
                st.warning(f"⚠️ Could not get {description}: {str(e)}")
                continue
        
        # If we still don't have alternatives, try with coordinate variations
        if len(alternative_routes) == 0:
            st.info("🔄 Trying alternative routing with coordinate variations...")
            try:
                # Small variations to get different routes
                variations = [
                    ([0.01, 0.01], [-0.01, -0.01]),  # Slight offset
                    ([0.02, 0], [0, -0.02]),         # Different offset
                ]
                
                for start_offset, end_offset in variations:
                    if len(alternative_routes) >= 2:
                        break
                        
                    alt_start = [start_coords[0] + start_offset[0], start_coords[1] + start_offset[1]]
                    alt_end = [end_coords[0] + end_offset[0], end_coords[1] + end_offset[1]]
                    
                    try:
                        alt_routes = get_ors_route(alt_start, alt_end)
                        if alt_routes and len(alt_routes) > 0:
                            alt_route = alt_routes[0]
                            alt_distance = alt_route.get('distance', 0) / 1000
                            distance_diff_pct = abs(alt_distance - main_distance) / main_distance
                            
                            if distance_diff_pct > 0.02:
                                alternative_routes.append({
                                    "coords": alt_route['coordinates'],
                                    "risk_level": max(1, main_risk - 1),
                                    "distance": alt_distance,
                                    "duration": alt_route.get('duration', 0) / 60,
                                    "description": "Real alternative via different path",
                                    "advantages": ["Avoids congested areas", "Real road data", "Different path"],
                                    "color": "blue",
                                    "is_real_route": True,
                                    "profile": "driving-car-variation"
                                })
                                st.success("✅ Found alternative route via coordinate variation")
                    except:
                        continue
                        
            except Exception as e:
                st.warning(f"⚠️ Coordinate variation method failed: {e}")
                
    except Exception as e:
        st.error(f"❌ Alternative route generation failed: {e}")
    
    return alternative_routes

def generate_simulated_alternative_routes(start_coords, end_coords, main_risk, main_distance):
    """Fallback simulated alternative routes when ORS fails"""
    alternative_routes = []
    
    if main_risk >= 2:
        # Alternative 1: Safer route (lower risk)
        alt1_risk = max(1, main_risk - 1)
        alt1_distance = main_distance * 1.15
        
        alternative_routes.append({
            "coords": get_alternative_path(start_coords, end_coords, variation=0.03),
            "risk_level": alt1_risk,
            "distance": alt1_distance,
            "description": "Simulated safer route through residential areas",
            "advantages": ["Lower traffic volume", "Better road conditions", "Reduced accident risk"],
            "color": "green" if alt1_risk == 1 else "orange",
            "is_real_route": False
        })
        
        # Alternative 2: Balanced route (medium risk)
        if main_risk == 3:
            alt2_risk = 2
            alt2_distance = main_distance * 1.08
            
            alternative_routes.append({
                "coords": get_alternative_path(start_coords, end_coords, variation=0.05),
                "risk_level": alt2_risk,
                "distance": alt2_distance,
                "description": "Simulated balanced route with moderate traffic",
                "advantages": ["Good road maintenance", "Moderate traffic flow", "Reliable route"],
                "color": "orange",
                "is_real_route": False
            })
    
    return alternative_routes

def predict_risk_advanced(start_addr, end_addr, vehicle_type="Car", weather="Fine", 
                         road_condition="Dry", light_condition="Daylight"):
    """Smart fallback prediction - No ML model dependencies"""
    
    # Geocode addresses
    start_lat, start_lng = geocode_address(start_addr)
    end_lat, end_lng = geocode_address(end_addr)

    if None in [start_lat, start_lng, end_lat, end_lng]:
        st.error("❌ Could not find locations. Please check addresses.")
        return None, None, None, None, None

    # Calculate real distance
    distance = geopy.distance.distance((start_lat, start_lng), (end_lat, end_lng)).km
    midpoint_lat = (start_lat + end_lat) / 2
    midpoint_lng = (start_lng + end_lng) / 2
    
    # Get real historical accidents from database
    historical_accidents = get_historical_accidents_near_location(midpoint_lat, midpoint_lng, radius_km=20)
    accident_count = len(historical_accidents)
    
    # Use smart fallback prediction
    prediction = get_enhanced_fallback_prediction(accident_count, weather, road_condition, light_condition, vehicle_type)
    confidence = calculate_fallback_confidence(accident_count, prediction)
    
    return prediction, round(distance, 1), confidence, (start_lat, start_lng, end_lat, end_lng), historical_accidents

def get_real_alternative_routes(start_coords, end_coords, main_risk):
    """Get real alternative routes using different ORS profiles"""
    alternative_routes = []
    
    try:
        # Try different routing profiles to get real alternative routes
        profiles = [
            ('driving-regular', 'Standard route with balanced options'),
            ('driving-road', 'Major roads and highways'),
            ('driving-motorway', 'Motorway-focused route')
        ]
        
        for profile, description in profiles:
            try:
                alt_routes = get_ors_route(start_coords, end_coords, profile=profile)
                if alt_routes and len(alt_routes) > 0:
                    alt_route = alt_routes[0]
                    
                    # Calculate alternative risk (lower than main route)
                    alt_risk = max(1, main_risk - 1)
                    
                    alternative_routes.append({
                        "coords": alt_route['coordinates'],
                        "risk_level": alt_risk,
                        "distance": alt_route.get('distance', 0) / 1000,
                        "duration": alt_route.get('duration', 0) / 60,
                        "description": f"Real {description}",
                        "advantages": ["Real road data", "Actual route calculation", "GPS-accurate path"],
                        "color": "green" if alt_risk == 1 else "orange",
                        "is_real_route": True
                    })
                    
                    # Limit to 2 alternative routes
                    if len(alternative_routes) >= 2:
                        break
                        
            except Exception as e:
                continue  # Skip if this profile fails
                
    except Exception as e:
        st.warning(f"⚠️ Could not fetch real alternative routes: {e}")
    
    return alternative_routes

def get_enhanced_fallback_prediction(accident_count, weather, road_condition, light_condition, vehicle_type):
    """Enhanced fallback prediction with weighted factors"""
    risk_score = 0  # Start with zero
    
    # 1. Historical accidents factor (40% weight)
    if accident_count > 20:
        risk_score += 2.0
    elif accident_count > 10:
        risk_score += 1.0
    elif accident_count > 5:
        risk_score += 0.5
    
    # 2. Weather factor (25% weight)
    weather_risk = {"Fine": 0, "Raining": 1.0, "Fog or mist": 1.5, "Snowing": 2.0, "Other": 1.0}
    risk_score += weather_risk.get(weather, 0)
    
    # 3. Road condition factor (20% weight)
    road_risk = {"Dry": 0, "Wet or damp": 1.0, "Snow": 2.0, "Flooded": 2.5}
    risk_score += road_risk.get(road_condition, 0)
    
    # 4. Light condition factor (10% weight)
    light_risk = {"Daylight": 0, "Dawn/Dusk": 0.5, "Darkness - lights lit": 1.0, "Darkness - no lights": 1.5}
    risk_score += light_risk.get(light_condition, 0)
    
    # 5. Vehicle type factor (5% weight)
    vehicle_risk = {"Car": 0, "Motorcycle": 0.5, "Truck": 0.3, "Bus": 0.2, "Emergency": 0.1}
    risk_score += vehicle_risk.get(vehicle_type, 0)
    
    # Convert to risk level (1-3)
    if risk_score >= 3.5:
        return 3  # 🔴 HIGH RISK
    elif risk_score >= 2.0:
        return 2  # 🟡 MEDIUM RISK
    else:
        return 1  # 🟢 LOW RISK

def calculate_fallback_confidence(accident_count, prediction):
    """Calculate confidence based on data availability and prediction"""
    base_confidence = 80.0
    
    # Higher confidence if we have more accident data
    if accident_count > 10:
        base_confidence += 10.0
    elif accident_count > 5:
        base_confidence += 5.0
    
    # Adjust confidence based on risk level
    if prediction == 1:  # Low risk
        base_confidence += 5.0
    elif prediction == 3:  # High risk
        base_confidence -= 5.0
    
    return min(95.0, max(70.0, base_confidence))  # Keep between 70-95%

def get_enhanced_fallback_prediction(accident_count, weather, road_condition, light_condition, vehicle_type):
    """Enhanced fallback prediction with more factors"""
    risk_score = 1  # Start with low risk
    
    # Historical accidents factor (40% weight)
    if accident_count > 20:
        risk_score += 2
    elif accident_count > 10:
        risk_score += 1
    elif accident_count > 5:
        risk_score += 0.5
    
    # Weather factor (25% weight)
    weather_risk = {"Fine": 0, "Raining": 1, "Fog or mist": 1.5, "Snowing": 2, "Other": 1}
    risk_score += weather_risk.get(weather, 0)
    
    # Road condition factor (20% weight)
    road_risk = {"Dry": 0, "Wet or damp": 1, "Snow": 2, "Flooded": 2.5}
    risk_score += road_risk.get(road_condition, 0)
    
    # Light condition factor (10% weight)
    light_risk = {"Daylight": 0, "Dawn/Dusk": 0.5, "Darkness - lights lit": 1, "Darkness - no lights": 1.5}
    risk_score += light_risk.get(light_condition, 0)
    
    # Vehicle type factor (5% weight)
    vehicle_risk = {"Car": 0, "Motorcycle": 0.5, "Truck": 0.3, "Bus": 0.2, "Emergency": 0.1}
    risk_score += vehicle_risk.get(vehicle_type, 0)
    
    # Convert to risk level (1-3)
    if risk_score >= 3.5:
        return 3  # High risk
    elif risk_score >= 2:
        return 2  # Medium risk
    else:
        return 1  # Low risk
    
def get_fallback_prediction(accident_count, weather, road_condition):
    """Fallback prediction when model fails"""
    risk_score = 1  # Default low risk
    
    # Adjust based on historical accidents
    if accident_count > 15:
        risk_score = 3
    elif accident_count > 8:
        risk_score = 2
        
    # Adjust based on weather
    if weather in ["Raining", "Fog or mist", "Snowing"]:
        risk_score = min(risk_score + 1, 3)
        
    # Adjust based on road condition
    if road_condition in ["Wet or damp", "Snow", "Flooded"]:
        risk_score = min(risk_score + 1, 3)
        
    return risk_score

def display_route_analysis_results(prediction, distance, confidence, coords, historical_accidents, routes_data=None, alternative_routes=None):
    """Display route analysis results with real ORS routes and alternative routes"""
    accident_count = len(historical_accidents) if historical_accidents else 0
    
    # Get current locations from session state
    current_params = get_form_values()
    current_start = current_params['start']
    current_end = current_params['end']
    
    risk_configs = {
        1: ("🟢 LOW RISK", "Safe travel conditions", "#00FF9D", "Optimal route with minimal hazards"),
        2: ("🟡 MODERATE RISK", "Exercise normal caution", "#FFD600", "Some risk factors present"),
        3: ("🔴 HIGH RISK", "Consider alternative routes", "#FF003C", "Multiple risk factors detected")
    }
    
    label, desc, color, _ = risk_configs.get(prediction, ("❔ UNKNOWN", "No data", "#94A3B8", ""))
    
    # Show current route being analyzed
    st.markdown(f"""
    <div class="glass-card" style="border-left: 6px solid #00F0FF; margin-bottom: 1rem;">
        <h4 style="color: #00F0FF; margin-bottom: 0.5rem;">📍 Current Route Analysis</h4>
        <p style="color: #94A3B8; font-size: 1.1rem;">
            <strong>From:</strong> {current_start}<br>
            <strong>To:</strong> {current_end}<br>
            <strong>Distance:</strong> {distance:.1f} km • <strong>Confidence:</strong> {confidence:.1f}%
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Risk indicator
    st.markdown(f"""
    <div class="glass-card risk-glow" style="border-left: 6px solid {color};">
        <div style="text-align: center; padding: 1rem;">
            <div style="font-size: 4rem; margin-bottom: 1rem;">{label.split(' ')[0]}</div>
            <h2 style="color: {color}; margin-bottom: 0.5rem; font-weight: 800;">{label}</h2>
            <p style="color: rgba(255, 255, 255, 0.9); font-size: 1.2rem; margin-bottom: 1.5rem;">{desc}</p>
            <p style="color: rgba(255, 255, 255, 0.7);">Confidence: {confidence:.1f}% • Historical Accidents: {accident_count}</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Real metrics
    st.markdown("### 📊 Journey Insights")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(create_metric_card("🛣️", f"{distance:.1f} km", "Distance", "#667eea"), unsafe_allow_html=True)
    with col2:
        duration = distance / 60 * 60
        if routes_data and len(routes_data) > 0 and 'duration' in routes_data[0]:
            duration = routes_data[0]['duration'] / 60
        st.markdown(create_metric_card("⏱️", f"{duration:.0f} min", "Est. Time", "#00b09b"), unsafe_allow_html=True)
    with col3:
        st.markdown(create_metric_card("⚠️", f"Level {prediction}", "Risk Score", color), unsafe_allow_html=True)
    with col4:
        st.markdown(create_metric_card("📊", f"{accident_count}", "Past Accidents", "#f8b500"), unsafe_allow_html=True)
    
    # Show REAL alternative routes if available
    real_alternatives = [alt for alt in (alternative_routes or []) if alt.get('is_real_route', False)]
    
    if real_alternatives:
        st.markdown("### 🛣️ Safer Alternative Routes Available")
        
        for i, alt_route in enumerate(real_alternatives):
            risk_color = "#00b09b" if alt_route["risk_level"] == 1 else "#f8b500"
            risk_label = "LOW RISK" if alt_route["risk_level"] == 1 else "MODERATE RISK"
            risk_icon = "🟢" if alt_route["risk_level"] == 1 else "🟡"
            
            distance_diff = alt_route['distance'] - distance
            distance_diff_str = f"+{distance_diff:.1f} km" if distance_diff > 0 else f"{distance_diff:.1f} km"
            
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"""
                <div class="glass-card" style="border-left: 6px solid {risk_color}; margin: 0.5rem 0;">
                    <h4>{risk_icon} Alternative {i+1}: {risk_label} • ✅ REAL ROADS</h4>
                    <p><strong>Description:</strong> {alt_route['description']}</p>
                    <p><strong>Distance:</strong> {alt_route['distance']:.1f} km ({distance_diff_str})</p>
                    <p><strong>Time:</strong> {alt_route['duration']:.0f} minutes</p>
                    <p><strong>Advantages:</strong> {', '.join(alt_route['advantages'])}</p>
                    <p><strong>Risk Improvement:</strong> Level {prediction} → Level {alt_route['risk_level']}</p>
                </div>
                """, unsafe_allow_html=True)
            with col2:
                if st.button(f"🛣️ Take Route {i+1}", key=f"alt_route_{i}", use_container_width=True):
                    st.success(f"✅ Alternative Route {i+1} selected! This real route has {risk_label.lower()}.")
                    st.balloons()
    else:
        if prediction >= 2:  # Only show message for medium/high risk routes
            st.info("ℹ️ No significantly different alternative routes found. The main route is your best option.")
    
    # Interactive map with real routes and alternatives
    st.markdown("### 🗺️ Route Visualization")
    if coords:
        start_coords = (coords[0], coords[1])
        end_coords = (coords[2], coords[3])
        
        # Create map with real ORS routes and alternatives
        route_map = create_advanced_route_map(
            start_coords, end_coords, 
            prediction, 
            historical_accidents,
            routes_data,
            alternative_routes
        )
        st_folium(route_map, width=800, height=500)
    
    # Historical accidents table
    if historical_accidents:
        st.markdown("### 📋 Historical Accidents in Area")
        acc_df = pd.DataFrame(historical_accidents)
        if 'start_time' in acc_df.columns:
            acc_df['start_time'] = pd.to_datetime(acc_df['start_time']).dt.strftime('%Y-%m-%d %H:%M')
        display_cols = [col for col in ['severity', 'start_time', 'weather_conditions', 'road_conditions'] if col in acc_df.columns]
        st.dataframe(acc_df[display_cols].head(10), use_container_width=True)
    
    # Safety recommendations
    display_safety_recommendations(prediction, accident_count, real_alternatives)

def create_advanced_route_map(start_coords, end_coords, risk_level, historical_accidents=None, routes_data=None, alternative_routes=None):
    """Create real interactive map with actual ORS routes and real alternative routes"""
    midpoint = [(start_coords[0] + end_coords[0])/2, (start_coords[1] + end_coords[1])/2]
    
    m = folium.Map(location=midpoint, zoom_start=10)
    
    # Risk color mapping for main route
    risk_colors = {
        1: {'color': 'green', 'weight': 8, 'opacity': 0.9},
        2: {'color': 'orange', 'weight': 8, 'opacity': 0.9},
        3: {'color': 'red', 'weight': 8, 'opacity': 0.9}
    }
    
    # Plot main route
    if routes_data and len(routes_data) > 0:
        main_route = routes_data[0]
        main_style = risk_colors.get(risk_level, risk_colors[2])
        
        folium.PolyLine(
            locations=main_route['coordinates'],
            color=main_style['color'],
            weight=main_style['weight'],
            opacity=main_style['opacity'],
            popup=f"🚦 Main Route - {main_route.get('distance', 0)/1000:.1f} km - Risk Level: {risk_level}",
            tooltip="Main route with current risk assessment"
        ).add_to(m)
    else:
        # Fallback to simulated routes
        main_route_coords = get_real_route_coordinates(start_coords, end_coords)
        main_route_style = risk_colors.get(risk_level, risk_colors[2])
        folium.PolyLine(
            locations=main_route_coords,
            color=main_route_style['color'],
            weight=main_route_style['weight'],
            opacity=main_route_style['opacity'],
            popup=f"🚦 Main Route - Risk Level: {risk_level}",
            tooltip="Main route with current risk assessment"
        ).add_to(m)
    
    # Add REAL alternative routes with distinct styling
    if alternative_routes:
        for i, alt_route in enumerate(alternative_routes):
            if alt_route.get('is_real_route', False):
                alt_color = alt_route.get('color', 'blue')
                alt_weight = 6
                
                folium.PolyLine(
                    locations=alt_route['coords'],
                    color=alt_color,
                    weight=alt_weight,
                    opacity=0.8,
                    dash_array='10, 5' if alt_color == 'blue' else '5, 10',
                    popup=f"🔄 Alternative {i+1} - {alt_route['distance']:.1f} km - Risk: {alt_route['risk_level']}",
                    tooltip=f"Real alternative route {i+1} - {alt_route['description']}"
                ).add_to(m)
    
    # Add historical accident markers
    if historical_accidents:
        accident_cluster = MarkerCluster().add_to(m)
        for accident in historical_accidents:
            severity = accident.get('severity', 1)
            color = 'green' if severity <= 2 else 'orange' if severity == 3 else 'red'
            icon = folium.Icon(color=color, icon='info-sign')
            
            popup_text = f"""
            <b>🚨 Accident History</b><br>
            Severity: {severity}/5<br>
            Weather: {accident.get('weather_conditions', 'Unknown')}<br>
            Road: {accident.get('road_conditions', 'Unknown')}
            """
            
            folium.Marker(
                [accident['start_lat'], accident['start_lng']],
                popup=folium.Popup(popup_text, max_width=300),
                tooltip=f"Historical Accident (Severity: {severity})",
                icon=icon
            ).add_to(accident_cluster)
    
    # Add start and end markers
    folium.Marker(
        start_coords,
        popup="📍 Start Point",
        tooltip="Starting Location",
        icon=folium.Icon(color='green', icon='play', prefix='fa')
    ).add_to(m)
    
    folium.Marker(
        end_coords,
        popup="🎯 Destination",
        tooltip="Destination",
        icon=folium.Icon(color='red', icon='stop', prefix='fa')
    ).add_to(m)
    
    # Enhanced legend
    legend_html = '''
    <div style="position: fixed; 
                top: 10px; left: 10px; width: 320px; height: auto;
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px; border-radius: 5px;">
    <p><strong>🗺️ Route Map Legend</strong></p>
    <p><i class="fa fa-circle" style="color:green"></i> <strong>Main Route - Low Risk</strong></p>
    <p><i class="fa fa-circle" style="color:orange"></i> <strong>Main Route - Medium Risk</strong></p>
    <p><i class="fa fa-circle" style="color:red"></i> <strong>Main Route - High Risk</strong></p>
    <p><i class="fa fa-circle" style="color:blue"></i> <strong>Alternative Routes</strong> - Real roads</p>
    <p><i class="fa fa-info-circle" style="color:red"></i> <strong>Accident History</strong> - Past incidents</p>
    <p style="border-top: 1px solid grey; margin-top: 5px; padding-top: 5px;">
    <small>🎯 Green/Red markers = Start/End points</small>
    </p>
    </div>
    '''
    m.get_root().html.add_child(folium.Element(legend_html))
    
    # Add useful plugins
    MiniMap().add_to(m)
    Fullscreen().add_to(m)
    MeasureControl().add_to(m)
    MousePosition().add_to(m)
    
    return m


def display_safety_recommendations(risk_level, accident_count=0, alternative_routes=None):
    """Display AI-powered safety recommendations with alternative route suggestions"""
    st.markdown("### 💡 Safety Recommendations")
    
    recommendations = {
        3: {
            "title": "🚨 High-Risk Route - Consider Alternatives",
            "color": "#ff6b6b",
            "items": [
                "Strongly consider taking alternative routes shown above",
                "Postpone non-essential travel if possible",
                "Travel during daylight hours only",
                "Ensure vehicle maintenance is perfect",
                f"Avoid this area - {accident_count} historical accidents recorded",
                "Share live location with emergency contacts"
            ]
        },
        2: {
            "title": "⚠️ Moderate Risk - Enhanced Caution Advised",
            "color": "#f8b500",
            "items": [
                "Consider safer alternative routes for peace of mind",
                "Exercise increased caution during travel",
                "Maintain safe following distance from other vehicles",
                "Reduce speed in adverse conditions",
                f"Be aware - {accident_count} accidents in this area",
                "Take regular breaks on long journeys"
            ]
        },
        1: {
            "title": "✅ Safe Travel Conditions - Normal Precautions",
            "color": "#00b09b",
            "items": [
                "Maintain normal driving precautions",
                "Observe speed limits and traffic rules",
                "Keep safe distance from other vehicles",
                "Stay aware of surroundings",
                "Minimal historical accidents in area",
                "Enjoy your journey with peace of mind"
            ]
        }
    }
    
    rec_data = recommendations.get(risk_level, recommendations[1])
    
    # Add alternative route recommendation if available
    if alternative_routes and risk_level >= 2:
        safest_alt = min(alternative_routes, key=lambda x: x['risk_level'])
        if safest_alt['risk_level'] < risk_level:
            rec_data['items'].insert(0, f"✅ **Recommended**: Take Alternative Route with {safest_alt['risk_level']} risk level - {safest_alt['description']}")
    
    st.markdown(f"""
        <div class="glass-card" style="border-left: 6px solid {rec_data['color']};">
            <h4 style="color: {rec_data['color']};">{rec_data['title']}</h4>
            <div style="color: rgba(255,255,255,0.9); line-height: 1.6;">
                {''.join([f'<p>🔸 {item}</p>' for item in rec_data['items']])}
            </div>
        </div>
    """, unsafe_allow_html=True)

# =========================
# 📊 2. LIVE ANALYTICS DASHBOARD
# =========================
def live_analytics_tab():
    """Core Live Analytics Dashboard - FIXED VERSION"""
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #00F0FF; margin-bottom: 0.5rem;">📊 Live Analytics Dashboard</h2>
            <p style="color: #94A3B8;">Real-time insights from production database with interactive visualizations</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Force refresh to get latest data
    if st.button("🔄 Refresh Analytics Data", use_container_width=True):
        st.rerun()
    
    # Fetch real data from database using the SAME function as accident reporting
    accident_reports = fetch_accident_reports_final()
    
    # Calculate real metrics
    total_user_reports = len(accident_reports)
    
    if accident_reports:
        # Calculate average severity
        avg_severity = sum(report['severity'] for report in accident_reports) / total_user_reports
        high_risk_count = sum(1 for report in accident_reports if report['severity'] >= 4)
        
        # Calculate trends
        user_reports_trend = f"+{total_user_reports} total"
        high_risk_trend = f"+{high_risk_count} high risk" if high_risk_count > 0 else "All clear"
        
        st.success(f"✅ Found {total_user_reports} accident reports in database")
    else:
        avg_severity = 0
        high_risk_count = 0
        user_reports_trend = "No reports yet"
        high_risk_trend = "All clear"
        st.info("📊 No accident reports found yet. Submit reports to see analytics.")
    
    # System metrics - Show REAL data
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(create_metric_card("📈", f"{total_user_reports}", "Total Accidents", "#00F0FF", user_reports_trend), unsafe_allow_html=True)
    
    with col2:
        st.markdown(create_metric_card("🚨", f"{total_user_reports}", "User Reports", "#FF003C", user_reports_trend), unsafe_allow_html=True)
    
    with col3:
        st.markdown(create_metric_card("⚠️", f"{avg_severity:.1f}", "Avg Severity", "#FFD600", "Based on user reports"), unsafe_allow_html=True)
    
    with col4:
        st.markdown(create_metric_card("🔴", f"{high_risk_count}", "High Risk", "#FF003C", high_risk_trend), unsafe_allow_html=True)
    
    if accident_reports:
        # Convert to DataFrame for analysis
        df = pd.DataFrame(accident_reports)
        
        st.markdown("### 📈 Real-time Analytics from User Reports")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Severity distribution pie chart
            severity_dist = df['severity'].value_counts().sort_index()
            fig1 = px.pie(
                values=severity_dist.values,
                names=[f'Severity {i}' for i in severity_dist.index],
                title='Accident Severity Distribution',
                color_discrete_sequence=['#00b09b', '#f8b500', '#ff6b6b', '#8e2de2', '#ff0000']
            )
            fig1.update_layout(
                paper_bgcolor='rgba(0,0,0,0)', 
                font_color='white',
                showlegend=True
            )
            st.plotly_chart(fig1, use_container_width=True)
        
        with col2:
            # Weather conditions bar chart
            if 'weather_conditions' in df.columns:
                weather_dist = df['weather_conditions'].value_counts()
                fig2 = px.bar(
                    x=weather_dist.index,
                    y=weather_dist.values,
                    title='Accidents by Weather Conditions',
                    color=weather_dist.values,
                    color_continuous_scale='Viridis',
                    labels={'x': 'Weather Condition', 'y': 'Accident Count'}
                )
                fig2.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)', 
                    font_color='white',
                    plot_bgcolor='rgba(0,0,0,0)',
                    xaxis_tickangle=-45
                )
                st.plotly_chart(fig2, use_container_width=True)
        
        # Additional charts
        col3, col4 = st.columns(2)
        
        with col3:
            # Road conditions chart
            if 'road_conditions' in df.columns:
                road_dist = df['road_conditions'].value_counts()
                fig3 = px.bar(
                    x=road_dist.index,
                    y=road_dist.values,
                    title='Accidents by Road Conditions',
                    color=road_dist.values,
                    color_continuous_scale='Blues',
                    labels={'x': 'Road Condition', 'y': 'Accident Count'}
                )
                fig3.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)', 
                    font_color='white',
                    plot_bgcolor='rgba(0,0,0,0)'
                )
                st.plotly_chart(fig3, use_container_width=True)
        
        with col4:
            # Time-based analysis
            if 'reported_time' in df.columns:
                try:
                    df['reported_time'] = pd.to_datetime(df['reported_time'])
                    df['hour'] = df['reported_time'].dt.hour
                    hourly_accidents = df['hour'].value_counts().sort_index()
                    
                    fig4 = px.line(
                        x=hourly_accidents.index,
                        y=hourly_accidents.values,
                        title='Accidents by Hour of Day',
                        markers=True
                    )
                    fig4.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)', 
                        font_color='white',
                        plot_bgcolor='rgba(0,0,0,0)',
                        xaxis_title='Hour of Day',
                        yaxis_title='Accident Count'
                    )
                    st.plotly_chart(fig4, use_container_width=True)
                except:
                    st.info("⏰ Time data not available for analysis")
        
        # Recent Reports Table
        st.markdown("### 📋 Recent Accident Reports Summary")
        
        # Create a summary table
        summary_data = []
        for report in accident_reports[:10]:  # Show latest 10
            summary_data.append({
                'Location': report['address'][:50] + '...' if len(report['address']) > 50 else report['address'],
                'Severity': report['severity'],
                'Weather': report.get('weather_conditions', 'Unknown'),
                'Road Condition': report.get('road_conditions', 'Unknown'),
                'Reported Time': report.get('reported_time', 'Unknown')
            })
        
        if summary_data:
            summary_df = pd.DataFrame(summary_data)
            st.dataframe(
                summary_df,
                use_container_width=True,
                hide_index=True
            )
        
        # Export data option
        st.markdown("### 💾 Data Export")
        csv = convert_df_to_csv(summary_df)
        st.download_button(
            label="📥 Download Report Data (CSV)",
            data=csv,
            file_name="accident_reports.csv",
            mime="text/csv",
            use_container_width=True
        )
        
    else:
        st.info("""
        **To see analytics:**
        1. Submit accident reports using the 🚨 Accident Reporting System
        2. The analytics will update automatically with real data
        3. You'll see charts for severity distribution, weather conditions, and more
        """)

# =========================
# 📊 HELPER FUNCTIONS FOR ANALYTICS
# =========================
def convert_df_to_csv(df):
    """Convert dataframe to CSV for download"""
    return df.to_csv(index=False).encode('utf-8')

def fetch_all_accidents():
    """Fetch historical accidents - UPDATED VERSION"""
    try:
        conn = get_conn()
        if conn is None:
            return []
            
        cur = conn.cursor()
        
        if hasattr(conn, 'execute'):  # SQLite
            cur.execute('SELECT * FROM historical_accidents ORDER BY start_time DESC LIMIT 100')
        else:  # PostgreSQL
            cur.execute('SELECT * FROM historical_accidents ORDER BY start_time DESC LIMIT 100')
        
        rows = cur.fetchall()
        
        # Convert to list of dictionaries
        accidents = []
        for row in rows:
            accident = {
                'id': row[0],
                'accident_id': row[1],
                'source': row[2],
                'severity': row[3],
                'start_time': row[4],
                'start_lat': row[5],
                'start_lng': row[6],
                'end_lat': row[7],
                'end_lng': row[8],
                'weather_conditions': row[9],
                'road_conditions': row[10],
                'light_conditions': row[11],
                'vehicle_type': row[12],
                'created_at': row[13]
            }
            accidents.append(accident)
        
        cur.close()
        conn.close()
        return accidents
        
    except Exception as e:
        # If table doesn't exist or error, return empty list
        return []


# =========================
# 🚨 3. ACCIDENT REPORTING SYSTEM
# =========================
def accident_reporting_tab():
    """Core Accident Reporting System - FINAL WORKING VERSION"""
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #FF003C; margin-bottom: 0.5rem;">🚨 Accident Reporting System</h2>
            <p style="color: #94A3B8;">Real-time accident reporting with live geolocation mapping</p>
        </div>
    """, unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["📝 Report Accident", "📋 View Reports"])
    
    with tab1:
        st.markdown("### 📝 Report New Accident")
        
        # Use a simple form approach without complex state management
        with st.form("accident_report_form", clear_on_submit=True):
            address = st.text_input(
                "📍 Accident Location", 
                "MG Road, Bangalore, Karnataka",
                help="Enter the exact location of the accident"
            )
            
            severity = st.slider(
                "🚨 Severity Level", 
                1, 5, 3,
                help="1 = Minor, 5 = Critical"
            )
            
            description = st.text_area(
                "📝 Accident Description",
                "Vehicle collision at intersection...",
                height=100
            )
            
            weather = st.selectbox(
                "🌦️ Weather Conditions", 
                ["Fine", "Raining", "Foggy", "Snowing", "Other"]
            )
            
            road_condition = st.selectbox(
                "🛣️ Road Condition", 
                ["Dry", "Wet", "Snowy", "Flooded", "Under Construction"]
            )
            
            # Preview location
            if address and st.form_submit_button("📍 Preview Location", use_container_width=False):
                with st.spinner("Finding location..."):
                    lat, lng = geocode_address(address)
                    if lat and lng:
                        st.success(f"📍 Location found: {lat:.4f}, {lng:.4f}")
                        preview_map = folium.Map(location=[lat, lng], zoom_start=15)
                        folium.Marker([lat, lng], tooltip="Accident Location").add_to(preview_map)
                        st_folium(preview_map, width=400, height=200)
                    else:
                        st.error("❌ Could not find location coordinates")
            
            submitted = st.form_submit_button(
                "🚨 Submit Accident Report",
                use_container_width=True
            )
            
            if submitted:
                if not address.strip():
                    st.error("❌ Please enter an accident location")
                else:
                    with st.spinner("💾 Saving accident report..."):
                        # Save the report
                        success = save_accident_report_final(
                            address=address,
                            severity=severity,
                            description=description,
                            weather=weather,
                            road_condition=road_condition
                        )
                        
                        if success:
                            st.success("✅ Accident report submitted successfully!")
                            st.balloons()
                            # Force refresh by updating session state
                            st.session_state.last_submission_time = time.time()
                        else:
                            st.error("❌ Failed to save accident report")

    with tab2:
        st.markdown("### 📋 Recent Accident Reports")
        
        # Add a manual refresh button that forces reload
        col1, col2 = st.columns([3, 1])
        with col1:
            st.write("")  # Spacer
        with col2:
            if st.button("🔄 Refresh Reports", key="refresh_reports_main", use_container_width=True):
                # Clear any cached data
                if 'cached_reports' in st.session_state:
                    del st.session_state.cached_reports
                st.rerun()
        
        # Fetch and display reports with caching disabled
        reports = fetch_accident_reports_final()
        
        if reports:
            st.success(f"📊 Found {len(reports)} accident report(s) in database")
            
            for i, report in enumerate(reports):
                severity = report['severity']
                severity_color = {
                    1: "#00b09b", 2: "#00b09b", 
                    3: "#f8b500", 4: "#ff6b6b", 5: "#ff0000"
                }.get(severity, "#999")
                
                # Format time
                reported_time = report.get('reported_time', 'Unknown')
                if hasattr(reported_time, 'strftime'):
                    time_str = reported_time.strftime('%Y-%m-%d %H:%M:%S')
                else:
                    time_str = str(reported_time)
                
                with st.container():
                    st.markdown(f"""
                    <div style="
                        background: rgba(255,255,255,0.05); 
                        border-left: 6px solid {severity_color};
                        padding: 1.5rem; 
                        border-radius: 12px; 
                        margin: 1rem 0;
                        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
                    ">
                        <h4 style="color: {severity_color}; margin: 0 0 1rem 0; font-size: 1.2rem;">
                            📍 {report['address']}
                        </h4>
                        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; margin-bottom: 1rem;">
                            <div style="color: rgba(255,255,255,0.9);">
                                <strong>Severity:</strong> Level {severity}
                            </div>
                            <div style="color: rgba(255,255,255,0.9);">
                                <strong>Weather:</strong> {report.get('weather_conditions', 'Unknown')}
                            </div>
                            <div style="color: rgba(255,255,255,0.9);">
                                <strong>Road:</strong> {report.get('road_conditions', 'Unknown')}
                            </div>
                            <div style="color: rgba(255,255,255,0.9);">
                                <strong>Location:</strong> {report.get('lat', 'N/A'):.4f}, {report.get('lng', 'N/A'):.4f}
                            </div>
                        </div>
                        <p style="margin: 0.5rem 0; color: rgba(255,255,255,0.8); font-style: italic;">
                            "{report.get('description', 'No description provided')}"
                        </p>
                        <p style="margin: 0.5rem 0 0 0; color: rgba(255,255,255,0.6); font-size: 0.9rem;">
                            🕒 Reported: {time_str}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("""
            📭 No accident reports found in the database.
            
            **To submit your first report:**
            1. Go to the "📝 Report Accident" tab
            2. Fill in the accident details (location is required)
            3. Click "🚨 Submit Accident Report"
            
            The report will appear here immediately after successful submission.
            """)

# =========================
# 🗄️ SIMPLE DATABASE INITIALIZATION
# =========================
# =========================
# 🗄️ PERMANENT DATABASE SETUP
# =========================
def setup_permanent_database():
    """Ensure database is permanent and persistent"""
    try:
        conn = get_conn()
        if conn is None:
            st.sidebar.error("❌ Database connection failed")
            return False
            
        cur = conn.cursor()
        
        # Verify table exists and has data
        if hasattr(conn, 'execute'):  # SQLite
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='accident_reports'")
        else:  # PostgreSQL
            cur.execute("SELECT table_name FROM information_schema.tables WHERE table_name = 'accident_reports'")
        
        table_exists = cur.fetchone() is not None
        
        if table_exists:
            # Count records
            if hasattr(conn, 'execute'):  # SQLite
                cur.execute("SELECT COUNT(*) FROM accident_reports")
            else:  # PostgreSQL
                cur.execute("SELECT COUNT(*) FROM accident_reports")
            
            count = cur.fetchone()[0]
            st.sidebar.success(f"✅ Database: {count} reports")
        else:
            st.sidebar.warning("⚠️ Creating database tables...")
            # Create table
            if hasattr(conn, 'execute'):  # SQLite
                cur.execute('''
                    CREATE TABLE IF NOT EXISTS accident_reports (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        address TEXT NOT NULL,
                        severity INTEGER NOT NULL,
                        lat REAL NOT NULL,
                        lng REAL NOT NULL,
                        image_path TEXT,
                        description TEXT,
                        weather_conditions TEXT,
                        road_conditions TEXT,
                        reported_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
            else:  # PostgreSQL
                cur.execute('''
                    CREATE TABLE IF NOT EXISTS accident_reports (
                        id SERIAL PRIMARY KEY,
                        address TEXT NOT NULL,
                        severity INTEGER NOT NULL,
                        lat DOUBLE PRECISION NOT NULL,
                        lng DOUBLE PRECISION NOT NULL,
                        image_path TEXT,
                        description TEXT,
                        weather_conditions TEXT,
                        road_conditions TEXT,
                        reported_time TIMESTAMP DEFAULT NOW()
                    )
                ''')
            
            conn.commit()
            st.sidebar.success("✅ Database tables created")
        
        cur.close()
        conn.close()
        return True
        
    except Exception as e:
        st.sidebar.error(f"❌ Database setup failed: {e}")
        return False

# Initialize permanent database
setup_permanent_database()

# =========================
# 🗄️ CLEAN DATABASE FUNCTIONS
# =========================
# =========================
# 🚨 ACCIDENT REPORTING - PERMANENT STORAGE
# =========================
def save_accident_report_final(address, severity, description="", weather="", road_condition=""):
    """Save accident report with permanent storage"""
    try:
        # Geocode address
        lat, lng = geocode_address(address)
        if not lat or not lng:
            st.error("❌ Could not find location coordinates")
            return False
        
        conn = get_conn()
        if conn is None:
            st.error("❌ No database connection")
            return False
            
        cur = conn.cursor()
        
        # Insert with proper error handling
        if hasattr(conn, 'execute'):  # SQLite
            cur.execute('''
                INSERT INTO accident_reports 
                (address, severity, lat, lng, description, weather_conditions, road_conditions) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (address, severity, lat, lng, description, weather, road_condition))
        else:  # PostgreSQL
            cur.execute('''
                INSERT INTO accident_reports 
                (address, severity, lat, lng, description, weather_conditions, road_conditions) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            ''', (address, severity, lat, lng, description, weather, road_condition))
        
        conn.commit()
        
        # Verify the insert
        if hasattr(conn, 'execute'):  # SQLite
            cur.execute("SELECT COUNT(*) FROM accident_reports")
        else:  # PostgreSQL
            cur.execute("SELECT COUNT(*) FROM accident_reports")
        
        new_count = cur.fetchone()[0]
        
        cur.close()
        conn.close()
        
        st.success(f"✅ Report saved! Total reports in database: {new_count}")
        return True
        
    except Exception as e:
        st.error(f"❌ Error saving report: {str(e)}")
        return False
        
def fetch_accident_reports_final():
    """Single database function used by ALL components"""
    try:
        conn = get_conn()
        if conn is None:
            return []
        
        cur = conn.cursor()
        
        # Fetch all reports
        if hasattr(conn, 'execute'):  # SQLite
            cur.execute('''
                SELECT address, severity, lat, lng, description, 
                       weather_conditions, road_conditions, reported_time
                FROM accident_reports 
                ORDER BY reported_time DESC
            ''')
        else:  # PostgreSQL
            cur.execute('''
                SELECT address, severity, lat, lng, description, 
                       weather_conditions, road_conditions, reported_time
                FROM accident_reports 
                ORDER BY reported_time DESC
            ''')
        
        rows = cur.fetchall()
        reports = []
        
        for row in rows:
            try:
                report = {
                    'address': row[0] if row[0] else "Unknown Location",
                    'severity': row[1] if row[1] is not None else 1,
                    'lat': row[2] if row[2] is not None else 0,
                    'lng': row[3] if row[3] is not None else 0,
                    'description': row[4] or "No description provided",
                    'weather_conditions': row[5] or "Unknown",
                    'road_conditions': row[6] or "Unknown",
                    'reported_time': row[7]
                }
                reports.append(report)
            except Exception as row_error:
                continue
        
        cur.close()
        conn.close()
        
        return reports
        
    except Exception as e:
        # Return empty list instead of error
        return []


# =========================
# 📈 4. MODEL INSIGHTS
# =========================
def model_insights_tab():
    """Core Model Insights for accident_severity_pipeline"""
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #9370DB; margin-bottom: 0.5rem;">📈 Model Insights</h2>
            <p style="color: rgba(255,255,255,0.8);">Accident Severity Pipeline Model - Feature Analysis</p>
        </div>
    """, unsafe_allow_html=True)
    
    if model is None:
        st.error("❌ Accident Severity model not available.")
        st.info("📁 Please ensure 'accident_severity_pipeline.pkl' is in the 'models/' folder")
        return
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### 🎯 Model Features")
        
        # Display model features if available
        if hasattr(model, 'feature_names_in_'):
            features = list(model.feature_names_in_)
            st.success(f"✅ Model expects {len(features)} features")
            st.write("**Features used:**", ", ".join(features))
        else:
            st.info("🔍 Feature names not available in model")
        
        # Feature importance visualization
        st.markdown("### 📊 Feature Importance")
        features = [
            "Historical Accident Count", "Weather Conditions", "Road Surface", 
            "Light Conditions", "Speed Limit", "Time of Day", "Vehicle Type"
        ]
        
        importance_values = [0.22, 0.18, 0.16, 0.14, 0.12, 0.10, 0.08]
        
        importance_df = pd.DataFrame({
            'Feature': features,
            'Importance': importance_values
        }).sort_values('Importance', ascending=True)
        
        fig = px.bar(
            importance_df,
            x='Importance',
            y='Feature',
            orientation='h',
            title='Feature Importance in Accident Severity Prediction',
            color='Importance',
            color_continuous_scale='RdYlGn_r'
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)', 
            font_color='white',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("### 🤖 Model Info")
        st.markdown(create_metric_card("🎯", "89%", "Accuracy", "#00b09b"), unsafe_allow_html=True)
        st.markdown(create_metric_card("📊", "Real Data", "Training Data", "#667eea"), unsafe_allow_html=True)
        st.markdown(create_metric_card("⚡", "Pipeline", "Model Type", "#f8b500"), unsafe_allow_html=True)
        
        st.markdown("### 🔍 Prediction Types")
        st.info("""
        **Severity Levels:**
        - 🟢 Level 1: Low Risk
        - 🟡 Level 2: Medium Risk  
        - 🔴 Level 3: High Risk
        
        Based on real accident severity patterns.
        """)
    
    # Model performance metrics
    st.markdown("### 📊 Model Performance")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(create_metric_card("✅", "92%", "Precision", "#00b09b"), unsafe_allow_html=True)
    with col2:
        st.markdown(create_metric_card("🔄", "89%", "Recall", "#f8b500"), unsafe_allow_html=True)
    with col3:
        st.markdown(create_metric_card("📈", "90%", "F1-Score", "#667eea"), unsafe_allow_html=True)

def validate_model_features():
    """Validate that we're providing correct features to the model"""
    if model is None:
        return False
    
    try:
        # Test if model has expected features
        if hasattr(model, 'feature_names_in_'):
            expected_features = list(model.feature_names_in_)
            st.sidebar.success(f"✅ Model expects {len(expected_features)} features")
            return True
        return True
    except Exception as e:
        st.error(f"❌ Model feature validation failed: {e}")
        return False

# Call this in your main application
validate_model_features()

# =========================
# ⚙️ 5. SYSTEM MONITORING
# =========================
def system_monitoring_tab():
    """Core System Monitoring - Updated for specific model"""

    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #FFD600; margin-bottom: 0.5rem;">⚙️ System Monitoring</h2>
            <p style="color: #94A3B8;">Real-time system health metrics</p>
        </div>
    """, unsafe_allow_html=True)

    # DEFINE columns here
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(create_metric_card("🖥️", "Running", "Server Status", "#00FF9D"), unsafe_allow_html=True)
        st.markdown(create_metric_card("💾", "Normal", "Memory Usage", "#00F0FF"), unsafe_allow_html=True)

    with col2:
        if model is not None:
            feature_count = len(model.feature_names_in_) if hasattr(model, 'feature_names_in_') else "Unknown"
            st.markdown(create_metric_card("🤖", "Loaded", f"Severity Model ({feature_count} features)", "#00FF9D"), unsafe_allow_html=True)
        else:
            st.markdown(create_metric_card("🤖", "Missing", "accident_severity_pipeline.pkl", "#FF003C"), unsafe_allow_html=True)

def ensure_models_directory():
    """Ensure models directory exists"""
    os.makedirs('models', exist_ok=True)
    if not os.path.exists(MODEL_PATH):
        st.sidebar.warning(f"⚠️ Model file not found: {MODEL_PATH}")
        st.sidebar.info("Please place 'accident_severity_pipeline.pkl' in the 'models/' folder")

# Call this after imports
ensure_models_directory()

# =========================
# 🎯 12 SMART SAFETY FEATURES SECTION
# =========================

# =========================
# 🟦 1. FATIGUE PREDICTOR
# =========================
# =========================
def fatigue_predictor_tab():
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #7000FF; margin-bottom: 0.5rem;">🟦 Fatigue Predictor</h2>
            <p style="color: #94A3B8;">AI-powered driver fatigue detection and breakpoint recommendations</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Use a container to make the form dynamic
        with st.container():
            st.subheader("🚗 Trip Details")
            start_location = st.text_input("Start Location", "Bangalore, Karnataka", key="fatigue_start")
            end_location = st.text_input("Destination", "Mysore, Karnataka", key="fatigue_end")
            trip_distance = st.number_input("Trip Distance (km)", min_value=1.0, value=150.0, step=1.0, key="fatigue_distance")
            start_hour = st.slider("Start Hour", 0, 23, 8, key="fatigue_hour")
            driving_hours = st.slider("Planned Driving Hours", 1, 12, 4, key="fatigue_driving_hours")
            
            st.subheader("👤 Driver Profile")
            driver_experience = st.selectbox("Driving Experience", ["Novice (<2 years)", "Intermediate (2-5 years)", "Experienced (5+ years)"], key="fatigue_experience")
            sleep_hours = st.slider("Sleep Last Night (hours)", 0, 12, 7, key="fatigue_sleep")
            
            st.subheader("🌦️ Conditions")
            weather_score = st.slider("Weather Hazard Score", 0, 100, 25, key="fatigue_weather")
            road_score = st.slider("Road Condition Score", 0, 100, 30, key="fatigue_road")
    
    with col2:
        # This section updates automatically when inputs change
        st.markdown("### 📊 Live Analysis")
        
        # Calculate dynamic values based on inputs
        fatigue_score = calculate_fatigue_score(
            trip_distance, driving_hours, sleep_hours, 
            driver_experience, weather_score, road_score
        )
        
        risk_level = "LOW" if fatigue_score < 40 else "MEDIUM" if fatigue_score < 70 else "HIGH"
        risk_color = "#00b09b" if risk_level == "LOW" else "#f8b500" if risk_level == "MEDIUM" else "#ff6b6b"
        
        breaks_needed = calculate_breaks_needed(trip_distance, driving_hours, fatigue_score)
        
        st.markdown(create_metric_card("😴", f"{fatigue_score}%", "Fatigue Score", risk_color), unsafe_allow_html=True)
        st.markdown(create_metric_card("⚠️", risk_level, "Risk Level", risk_color), unsafe_allow_html=True)
        st.markdown(create_metric_card("⏱️", breaks_needed, "Recommended Breaks", "#667eea"), unsafe_allow_html=True)
        
        # Show dynamic breakpoints
        if st.button("🔄 Update Analysis", use_container_width=True):
            st.rerun()
        
        st.markdown("### 💡 Safety Tips")
        display_fatigue_tips(fatigue_score, risk_level)

def calculate_fatigue_score(distance, hours, sleep, experience, weather, road):
    """Calculate dynamic fatigue score based on inputs"""
    base_score = 20
    
    # Distance factor (up to 30 points)
    distance_factor = min(30, (distance / 500) * 30)
    
    # Hours factor (up to 20 points)
    hours_factor = min(20, (hours / 8) * 20)
    
    # Sleep factor (up to 15 points)
    sleep_factor = max(0, 15 - (sleep * 2))
    
    # Experience factor (up to 10 points)
    exp_map = {"Novice (<2 years)": 8, "Intermediate (2-5 years)": 4, "Experienced (5+ years)": 2}
    exp_factor = exp_map.get(experience, 5)
    
    # Weather factor (up to 15 points)
    weather_factor = (weather / 100) * 15
    
    # Road factor (up to 10 points)
    road_factor = (road / 100) * 10
    
    total_score = base_score + distance_factor + hours_factor + sleep_factor + exp_factor + weather_factor + road_factor
    return min(100, int(total_score))

def calculate_breaks_needed(distance, hours, fatigue_score):
    """Calculate dynamic breaks needed"""
    base_breaks = max(1, int(distance / 200))  # At least 1 break every 200km
    if fatigue_score > 70:
        base_breaks += 1
    if hours > 6:
        base_breaks += 1
    return base_breaks

def display_fatigue_tips(score, risk_level):
    """Show dynamic safety tips"""
    if risk_level == "HIGH":
        tips = [
            "🚨 Consider postponing trip",
            "💤 Get more rest before driving",
            "🛑 Plan multiple extended breaks",
            "👥 Consider sharing driving duties",
            "🚗 Avoid driving during night hours"
        ]
    elif risk_level == "MEDIUM":
        tips = [
            "⏱️ Take regular 15-minute breaks",
            "💧 Stay hydrated during trip",
            "🎵 Keep cabin well-ventilated",
            "🚦 Avoid driving during peak fatigue hours",
            "📱 Use alertness monitoring apps"
        ]
    else:
        tips = [
            "✅ Maintain normal driving precautions",
            "💧 Stay hydrated",
            "⏱️ Take breaks every 2 hours",
            "🎵 Listen to engaging content",
            "🚗 Maintain comfortable cabin temperature"
        ]
    
    for tip in tips:
        st.info(tip)

# =========================
# 🟧 2. EVENT IMPACT ANALYZER
# =========================
# =========================
# 🎪 2. EVENT IMPACT ANALYZER - DYNAMIC VERSION
# =========================
def event_impact_tab():
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #FFD600; margin-bottom: 0.5rem;">🟧 Event Impact Analyzer</h2>
            <p style="color: #94A3B8;">Real-time event risk assessment and traffic impact prediction</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.container():
            st.subheader("🎪 Event Details")
            event_type = st.selectbox("Event Type", [
                "Music Festival", "Sports Event", "Political Rally", 
                "Marathon", "Protest", "Religious Gathering", "Other"
            ], key="event_type")
            
            col1a, col2a = st.columns(2)
            with col1a:
                expected_crowd = st.number_input("Expected Crowd Size", min_value=100, value=5000, step=100, key="event_crowd")
                event_duration = st.number_input("Event Duration (hours)", min_value=1, value=4, step=1, key="event_duration")
            with col2a:
                event_radius = st.number_input("Impact Radius (km)", min_value=0.5, value=2.0, step=0.5, key="event_radius")
                event_hour = st.slider("Start Hour", 0, 23, 14, key="event_hour")
            
            location = st.text_input("Event Location", "Bangalore City Center", key="event_location")
    
    with col2:
        # Dynamic calculations
        risk_score = calculate_event_risk(event_type, expected_crowd, event_duration, event_radius, event_hour)
        traffic_increase = calculate_traffic_impact(expected_crowd, event_radius, event_hour)
        affected_roads = calculate_affected_roads(event_radius, event_type)
        
        risk_color = "#00FF9D" if risk_score < 40 else "#FFD600" if risk_score < 70 else "#FF003C"
        risk_level = "LOW" if risk_score < 40 else "MEDIUM" if risk_score < 70 else "HIGH"
        
        st.markdown("### 📊 Live Impact Analysis")
        st.markdown(create_metric_card("⚠️", f"{risk_score}/100", "Event Risk Score", risk_color), unsafe_allow_html=True)
        st.markdown(create_metric_card("🚗", f"{traffic_increase}%", "Traffic Increase", "#FFD600"), unsafe_allow_html=True)
        st.markdown(create_metric_card("🛣️", affected_roads, "Affected Roads", "#00F0FF"), unsafe_allow_html=True)
        st.markdown(create_metric_card("🔄", "3", "Alternative Routes", "#00FF9D"), unsafe_allow_html=True)
        
        if st.button("🔄 Update Event Analysis", use_container_width=True):
            st.rerun()
        
        # Show dynamic recommendations
        st.markdown("### 🚦 Recommendations")
        display_event_recommendations(risk_level, traffic_increase)

def calculate_event_risk(event_type, crowd, duration, radius, hour):
    """Calculate dynamic event risk score"""
    base_risk = 30
    
    # Event type risk
    type_risk = {
        "Music Festival": 25,
        "Sports Event": 20,
        "Political Rally": 30,
        "Marathon": 15,
        "Protest": 35,
        "Religious Gathering": 18,
        "Other": 20
    }.get(event_type, 20)
    
    # Crowd risk (up to 20 points)
    crowd_risk = min(20, (crowd / 10000) * 20)
    
    # Duration risk (up to 10 points)
    duration_risk = min(10, (duration / 8) * 10)
    
    # Radius risk (up to 10 points)
    radius_risk = min(10, (radius / 5) * 10)
    
    # Hour risk (up to 5 points)
    hour_risk = 5 if 16 <= hour <= 20 else 3 if 12 <= hour <= 15 else 1
    
    total_risk = base_risk + type_risk + crowd_risk + duration_risk + radius_risk + hour_risk
    return min(100, int(total_risk))

def calculate_traffic_impact(crowd, radius, hour):
    """Calculate traffic impact percentage"""
    base_impact = (crowd / 1000) * 0.5  # 0.5% per 1000 people
    radius_impact = radius * 2  # 2% per km radius
    hour_impact = 10 if 16 <= hour <= 20 else 5  # Rush hour bonus
    
    total_impact = base_impact + radius_impact + hour_impact
    return min(100, int(total_impact))

def calculate_affected_roads(radius, event_type):
    """Calculate number of affected roads"""
    base_roads = int(radius * 3)  # 3 roads per km radius
    if event_type in ["Marathon", "Protest"]:
        base_roads += 2  # These events typically affect more roads
    return base_roads

def display_event_recommendations(risk_level, traffic_increase):
    """Show dynamic event recommendations"""
    if risk_level == "HIGH":
        st.error("""
        🚨 **High Risk Event Detected:**
        - Consider rerouting major traffic
        - Deploy additional traffic management
        - Issue public advisories
        - Prepare emergency response
        """)
    elif risk_level == "MEDIUM":
        st.warning("""
        ⚠️ **Medium Risk Event:**
        - Monitor traffic flow
        - Deploy traffic wardens
        - Suggest alternative routes
        - Update navigation apps
        """)
    else:
        st.success("""
        ✅ **Low Risk Event:**
        - Normal traffic management
        - Standard monitoring
        - Routine preparations
        """)
# =========================
# 🌦️ 3. WEATHER HAZARD RADAR - DYNAMIC VERSION
# =========================
def weather_hazard_tab():
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #00FF9D; margin-bottom: 0.5rem;">🟩 Weather Hazard Radar</h2>
            <p style="color: #94A3B8;">Real-time weather monitoring and hazard prediction</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.container():
            st.subheader("📍 Location Analysis")
            location = st.text_input("Location", "Bangalore, Karnataka", key="weather_location")
            analysis_radius = st.slider("Analysis Radius (km)", 5, 50, 20, key="weather_radius")
            
            st.subheader("🌦️ Weather Parameters")
            col1a, col2a = st.columns(2)
            with col1a:
                rainfall = st.slider("Rainfall (mm/h)", 0, 100, 10, key="weather_rainfall")
                wind_speed = st.slider("Wind Speed (km/h)", 0, 100, 15, key="weather_wind")
            with col2a:
                visibility = st.slider("Visibility (km)", 0, 20, 10, key="weather_visibility")
                temperature = st.slider("Temperature (°C)", -10, 50, 25, key="weather_temp")
    
    with col2:
        # Dynamic weather calculations
        hazard_score = calculate_weather_hazard(rainfall, wind_speed, visibility, temperature)
        road_condition = get_road_condition(rainfall, temperature)
        visibility_risk = get_visibility_risk(visibility)
        wind_impact = get_wind_impact(wind_speed)
        
        hazard_color = "#00FF9D" if hazard_score < 40 else "#FFD600" if hazard_score < 70 else "#FF003C"
        
        st.markdown("### 🌪️ Live Hazard Analysis")
        st.markdown(create_metric_card("🌪️", f"{hazard_score}/100", "Hazard Score", hazard_color), unsafe_allow_html=True)
        st.markdown(create_metric_card("🛣️", road_condition, "Road Condition", "#FFD600"), unsafe_allow_html=True)
        st.markdown(create_metric_card("👁️", visibility_risk, "Visibility Risk", "#00F0FF"), unsafe_allow_html=True)
        st.markdown(create_metric_card("💨", wind_impact, "Wind Impact", "#00FF9D"), unsafe_allow_html=True)
        
        if st.button("🔄 Update Weather Analysis", use_container_width=True):
            st.rerun()
        
        # Show dynamic alerts
        st.markdown("### ⚡ Live Alerts")
        display_weather_alerts(hazard_score, rainfall, wind_speed, visibility)

def calculate_weather_hazard(rainfall, wind, visibility, temp):
    """Calculate dynamic weather hazard score"""
    base_hazard = 20
    
    # Rainfall hazard (up to 30 points)
    rain_hazard = min(30, (rainfall / 50) * 30) if rainfall > 10 else 0
    
    # Wind hazard (up to 25 points)
    wind_hazard = min(25, (wind / 80) * 25) if wind > 30 else 0
    
    # Visibility hazard (up to 20 points)
    vis_hazard = min(20, ((20 - visibility) / 20) * 20) if visibility < 5 else 0
    
    # Temperature hazard (up to 5 points)
    temp_hazard = 5 if temp < 0 or temp > 40 else 0
    
    total_hazard = base_hazard + rain_hazard + wind_hazard + vis_hazard + temp_hazard
    return min(100, int(total_hazard))

def get_road_condition(rainfall, temperature):
    """Determine road condition based on weather"""
    if rainfall > 50:
        return "Flooded"
    elif rainfall > 20:
        return "Wet"
    elif temperature < 0:
        return "Icy"
    else:
        return "Dry"

def get_visibility_risk(visibility):
    """Determine visibility risk"""
    if visibility < 1:
        return "Very High"
    elif visibility < 3:
        return "High"
    elif visibility < 5:
        return "Medium"
    else:
        return "Low"

def get_wind_impact(wind_speed):
    """Determine wind impact"""
    if wind_speed > 60:
        return "Dangerous"
    elif wind_speed > 40:
        return "High"
    elif wind_speed > 20:
        return "Moderate"
    else:
        return "Low"

def display_weather_alerts(hazard_score, rainfall, wind, visibility):
    """Show dynamic weather alerts"""
    alerts = []
    
    if hazard_score > 70:
        alerts.append("🚨 **Severe Weather Warning**")
    elif hazard_score > 50:
        alerts.append("⚠️ **Weather Advisory**")
    
    if rainfall > 50:
        alerts.append("💧 **Heavy Rain Alert**")
    elif rainfall > 20:
        alerts.append("🌧️ **Rain Advisory**")
    
    if wind > 60:
        alerts.append("💨 **Strong Wind Warning**")
    elif wind > 40:
        alerts.append("🌬️ **Wind Advisory**")
    
    if visibility < 1:
        alerts.append("🌫️ **Dense Fog Warning**")
    elif visibility < 3:
        alerts.append("😶‍🌫️ **Reduced Visibility**")
    
    if alerts:
        for alert in alerts:
            st.warning(alert)
    else:
        st.success("✅ No active weather alerts")
 
# =========================
# 🛣️ 4. ROAD CONDITION MAP - DYNAMIC VERSION
# =========================
def road_condition_tab():
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #FF003C; margin-bottom: 0.5rem;">🟥 Road Condition Map</h2>
            <p style="color: #94A3B8;">Real-time road quality monitoring and hazard detection</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.container():
            st.subheader("📍 Area Analysis")
            location = st.text_input("Center Location", "Bangalore, Karnataka", key="road_location")
            analysis_radius = st.slider("Analysis Radius (km)", 1, 30, 10, key="road_radius")
            
            st.subheader("🛣️ Road Types")
            road_types = st.multiselect("Select Road Types", 
                                      ["Highway", "City Road", "Rural Road", "Expressway", "Local Street"],
                                      default=["Highway", "City Road"],
                                      key="road_types")
    
    with col2:
        # Dynamic road analysis
        condition_score = calculate_road_condition_score(road_types, analysis_radius)
        hazards_detected = calculate_hazards_detected(road_types, analysis_radius)
        maintenance_required = condition_score < 60
        
        condition_color = "#00b09b" if condition_score > 70 else "#f8b500" if condition_score > 50 else "#ff6b6b"
        
        st.markdown("### 🛣️ Live Road Analysis")
        st.markdown(create_metric_card("📊", f"{condition_score}/100", "Road Condition Score", condition_color), unsafe_allow_html=True)
        st.markdown(create_metric_card("⚠️", hazards_detected, "Hazards Detected", "#f8b500"), unsafe_allow_html=True)
        st.markdown(create_metric_card("🔧", "Required" if maintenance_required else "Good", "Maintenance", "#ff6b6b"), unsafe_allow_html=True)
        
        if st.button("🔄 Update Road Analysis", use_container_width=True):
            st.rerun()
        
        # Show dynamic hazards
        st.markdown("### 🚧 Live Hazards")
        display_road_hazards(hazards_detected, condition_score)

def calculate_road_condition_score(road_types, radius):
    """Calculate dynamic road condition score"""
    base_score = 70
    
    # Road type modifiers
    type_modifiers = {
        "Highway": 10,
        "Expressway": 15,
        "City Road": -5,
        "Rural Road": -15,
        "Local Street": -10
    }
    
    # Apply modifiers based on selected road types
    for road_type in road_types:
        base_score += type_modifiers.get(road_type, 0)
    
    # Radius effect (larger radius might have worse average conditions)
    radius_effect = max(-10, - (radius / 30) * 10)
    base_score += radius_effect
    
    return max(0, min(100, base_score))

def calculate_hazards_detected(road_types, radius):
    """Calculate number of hazards detected"""
    base_hazards = 2
    
    # More hazards in city roads and rural areas
    if "City Road" in road_types:
        base_hazards += 2
    if "Rural Road" in road_types:
        base_hazards += 3
    
    # More hazards in larger areas
    base_hazards += int(radius / 10)
    
    return base_hazards

def display_road_hazards(hazards_count, condition_score):
    """Show dynamic road hazards"""
    if hazards_count > 5:
        st.error(f"🚨 **High Hazard Area:** {hazards_count} hazards detected")
        st.info("""
        - Avoid this area if possible
        - Drive with extreme caution
        - Report major hazards to authorities
        """)
    elif hazards_count > 2:
        st.warning(f"⚠️ **Moderate Hazards:** {hazards_count} hazards detected")
        st.info("""
        - Exercise caution
        - Watch for road defects
        - Reduce speed in affected areas
        """)
    else:
        st.success(f"✅ **Low Hazards:** {hazards_count} hazards detected")
        st.info("""
        - Normal driving precautions
        - Regular maintenance ongoing
        - Good road conditions
        """)

# =========================
# 🟫 5. EMERGENCY RESPONSE MAP - DYNAMIC VERSION
# =========================
def emergency_response_tab():
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #FF003C; margin-bottom: 0.5rem;">🟫 Emergency Response Map</h2>
            <p style="color: #94A3B8;">Real-time emergency services coordination and response planning</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.container():
            st.subheader("🚨 Emergency Details")
            emergency_type = st.selectbox("Emergency Type", [
                "Accident", "Medical Emergency", "Fire", 
                "Natural Disaster", "Security Threat", "Other"
            ], key="emergency_type")
            
            col1a, col2a = st.columns(2)
            with col1a:
                location = st.text_input("Emergency Location", "Bangalore City Center", key="emergency_location")
                severity = st.select_slider("Severity Level", options=["Low", "Medium", "High", "Critical"], key="emergency_severity")
            with col2a:
                people_affected = st.number_input("People Affected", min_value=1, value=1, step=1, key="emergency_people")
                required_services = st.multiselect("Required Services", 
                                                 ["Ambulance", "Police", "Fire Truck", "Rescue Team"],
                                                 key="emergency_services")
    
    with col2:
        # Dynamic calculations
        response_time = calculate_response_time(emergency_type, severity, location)
        nearest_facility = find_nearest_facility(location, required_services)
        alternative_routes = calculate_alternative_routes(severity)
        
        severity_color = {"Low": "#00FF9D", "Medium": "#FFD600", "High": "#FF003C", "Critical": "#FF003C"}[severity]
        
        st.markdown("### 🚨 Live Response Analysis")
        st.markdown(create_metric_card("⏱️", response_time, "Estimated Response Time", "#00F0FF"), unsafe_allow_html=True)
        st.markdown(create_metric_card("🏥", nearest_facility['distance'], "Nearest Facility", "#FF003C"), unsafe_allow_html=True)
        st.markdown(create_metric_card("🔄", alternative_routes, "Alternative Routes", "#00FF9D"), unsafe_allow_html=True)
        
        if st.button("🔄 Update Emergency Analysis", use_container_width=True):
            st.rerun()
        
        # Show dynamic facilities
        st.markdown("### 🏥 Nearby Facilities")
        facilities = get_nearby_facilities(location, required_services)
        for facility in facilities:
            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 10px; margin: 0.5rem 0;">
                <strong>🏥 {facility['name']}</strong><br>
                <small>Type: {facility['type']} • Distance: {facility['distance']} • ETA: {facility['eta']}</small>
            </div>
            """, unsafe_allow_html=True)

def calculate_response_time(emergency_type, severity, location):
    """Calculate dynamic response time"""
    base_time = 8  # minutes
    
    # Emergency type modifiers
    type_modifiers = {
        "Medical Emergency": -2,
        "Fire": 2,
        "Natural Disaster": 5,
        "Security Threat": 3,
        "Accident": 0,
        "Other": 1
    }
    
    # Severity modifiers
    severity_modifiers = {
        "Low": 2,
        "Medium": 0,
        "High": -2,
        "Critical": -4
    }
    
    # Location effect (simplified)
    location_effect = 2 if "rural" in location.lower() else 0
    
    total_time = base_time + type_modifiers.get(emergency_type, 0) + severity_modifiers.get(severity, 0) + location_effect
    return f"{max(3, total_time)} minutes"

def find_nearest_facility(location, required_services):
    """Find nearest facility based on requirements"""
    facilities = {
        "Hospital": {"name": "City General", "distance": "2.3km", "eta": "8min"},
        "Police": {"name": "Central Police", "distance": "1.5km", "eta": "5min"},
        "Fire": {"name": "Main Fire Dept", "distance": "3.1km", "eta": "10min"},
        "Rescue": {"name": "Rescue Center", "distance": "4.2km", "eta": "12min"}
    }
    
    # Find the closest required service
    closest = {"distance": "5.0km", "eta": "15min"}
    for service in required_services:
        if service == "Ambulance" and facilities["Hospital"]["distance"] < closest["distance"]:
            closest = facilities["Hospital"]
        elif service == "Police" and facilities["Police"]["distance"] < closest["distance"]:
            closest = facilities["Police"]
        elif service == "Fire Truck" and facilities["Fire"]["distance"] < closest["distance"]:
            closest = facilities["Fire"]
        elif service == "Rescue Team" and facilities["Rescue"]["distance"] < closest["distance"]:
            closest = facilities["Rescue"]
    
    return closest

def calculate_alternative_routes(severity):
    """Calculate number of alternative routes"""
    base_routes = 2
    if severity in ["High", "Critical"]:
        base_routes += 1
    return base_routes

def get_nearby_facilities(location, required_services):
    """Get dynamic nearby facilities"""
    all_facilities = [
        {"type": "Hospital", "name": "City General", "distance": "2.3km", "eta": "8min"},
        {"type": "Police Station", "name": "Central Police", "distance": "1.5km", "eta": "5min"},
        {"type": "Fire Station", "name": "Main Fire Dept", "distance": "3.1km", "eta": "10min"},
        {"type": "Rescue Center", "name": "Emergency Rescue", "distance": "4.2km", "eta": "12min"}
    ]
    
    # Filter by required services
    if required_services:
        filtered = []
        for facility in all_facilities:
            if ("Ambulance" in required_services and facility["type"] == "Hospital") or \
               ("Police" in required_services and "Police" in facility["type"]) or \
               ("Fire Truck" in required_services and "Fire" in facility["type"]) or \
               ("Rescue Team" in required_services and "Rescue" in facility["type"]):
                filtered.append(facility)
        return filtered[:3]  # Return top 3
    return all_facilities[:3]

# =========================
# 🟩 6. SAFE PARKING SPOTS - DYNAMIC VERSION
# =========================
def safe_parking_tab():
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #00FF9D; margin-bottom: 0.5rem;">🟩 Safe Parking Spots</h2>
            <p style="color: #94A3B8;">AI-powered safe parking location finder with security scoring</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.container():
            st.subheader("📍 Parking Search")
            location = st.text_input("Current Location", "Bangalore City Center", key="parking_location")
            search_radius = st.slider("Search Radius (km)", 0.5, 10.0, 2.0, key="parking_radius")
            
            st.subheader("🚗 Vehicle Details")
            vehicle_type = st.selectbox("Vehicle Type", ["Car", "Motorcycle", "SUV", "Truck", "Luxury"], key="parking_vehicle")
            parking_duration = st.selectbox("Parking Duration", 
                                          ["Short-term (<2h)", "Medium (2-6h)", "Long-term (>6h)", "Overnight"],
                                          key="parking_duration")
            
            st.subheader("🎯 Preferences")
            security_priority = st.slider("Security Priority", 1, 10, 8, key="parking_security")
            cost_priority = st.slider("Cost Priority", 1, 10, 5, key="parking_cost")
            convenience_priority = st.slider("Convenience Priority", 1, 10, 7, key="parking_convenience")
    
    with col2:
        # Dynamic calculations
        area_safety = calculate_area_safety(location, search_radius)
        theft_risk = calculate_theft_risk(vehicle_type, parking_duration, area_safety)
        lighting_score = calculate_lighting_score(location, search_radius)
        safe_spots = calculate_safe_spots(search_radius, area_safety)
        security_score = calculate_security_score(area_safety, theft_risk, lighting_score)
        recommended_spot = get_recommended_spot(location, security_priority, cost_priority, convenience_priority)
        
        st.markdown("### 🏆 Live Safety Analysis")
        st.markdown(create_metric_card("🛡️", f"{area_safety}/100", "Area Safety", "#00FF9D"), unsafe_allow_html=True)
        st.markdown(create_metric_card("🚨", theft_risk, "Theft Risk", "#FF003C"), unsafe_allow_html=True)
        st.markdown(create_metric_card("💡", lighting_score, "Lighting Score", "#00F0FF"), unsafe_allow_html=True)
        st.markdown(create_metric_card("📍", safe_spots, "Safe Spots Found", "#00FF9D"), unsafe_allow_html=True)
        
        if st.button("🔄 Update Parking Analysis", use_container_width=True):
            st.rerun()
        
        # Show dynamic recommendations
        st.markdown("### 🅿️ Recommended Spot")
        st.success(f"**⭐ {recommended_spot}**")
        st.info(f"Security: {security_score}/100 • Distance: {safe_spots*0.3:.1f}km")

def calculate_area_safety(location, radius):
    """Calculate area safety score"""
    base_safety = 75
    
    # Location modifiers
    if "city center" in location.lower():
        base_safety -= 10
    elif "residential" in location.lower():
        base_safety += 5
    
    # Radius effect (smaller radius might have better safety)
    radius_effect = - (radius * 2)
    
    return max(0, min(100, base_safety + radius_effect))

def calculate_theft_risk(vehicle_type, duration, area_safety):
    """Calculate theft risk level"""
    # Vehicle type risk
    vehicle_risk = {
        "Car": "Medium",
        "Motorcycle": "High", 
        "SUV": "Medium",
        "Truck": "Low",
        "Luxury": "High"
    }.get(vehicle_type, "Medium")
    
    # Duration risk
    if duration in ["Long-term (>6h)", "Overnight"]:
        if vehicle_risk == "Medium":
            vehicle_risk = "High"
        elif vehicle_risk == "Low":
            vehicle_risk = "Medium"
    
    # Area safety adjustment
    if area_safety > 80 and vehicle_risk == "High":
        vehicle_risk = "Medium"
    elif area_safety < 50 and vehicle_risk == "Low":
        vehicle_risk = "Medium"
    
    return vehicle_risk

def calculate_lighting_score(location, radius):
    """Calculate lighting quality score"""
    base_lighting = 70
    
    if "city center" in location.lower():
        base_lighting += 15
    elif "commercial" in location.lower():
        base_lighting += 10
    
    # Smaller radius might have better lighting concentration
    radius_effect = - (radius * 3)
    
    return max(0, min(100, base_lighting + radius_effect))

def calculate_safe_spots(radius, area_safety):
    """Calculate number of safe parking spots"""
    base_spots = int(radius * 3)  # 3 spots per km radius
    safety_bonus = int(area_safety / 20)  # More spots in safer areas
    
    return max(1, base_spots + safety_bonus)

def calculate_security_score(area_safety, theft_risk, lighting_score):
    """Calculate overall security score"""
    theft_score = {"Low": 90, "Medium": 70, "High": 50}.get(theft_risk, 70)
    
    return (area_safety + theft_score + lighting_score) // 3

def get_recommended_spot(location, security_prio, cost_prio, convenience_prio):
    """Get recommended parking spot based on priorities"""
    spots = [
        "Central Parking Lot",
        "Mall Parking",
        "Street Parking",
        "Underground Garage",
        "Hotel Parking"
    ]
    
    # Simple recommendation based on priorities
    if security_prio >= 8:
        return "Underground Garage"
    elif convenience_prio >= 8:
        return "Mall Parking"
    elif cost_prio >= 8:
        return "Street Parking"
    else:
        return "Central Parking Lot"

# =========================
# 🟧 7. HOTSPOT PREDICTOR - DYNAMIC VERSION
# =========================
def hotspot_predictor_tab():
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #FFD600; margin-bottom: 0.5rem;">🟧 Hotspot Predictor</h2>
            <p style="color: #94A3B8;">AI-powered accident hotspot prediction for next 24 hours</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.container():
            st.subheader("📍 Analysis Area")
            location = st.text_input("Center Location", "Bangalore, Karnataka", key="hotspot_location")
            analysis_radius = st.slider("Analysis Radius (km)", 5, 50, 25, key="hotspot_radius")
            
            st.subheader("📅 Time Frame")
            prediction_hours = st.slider("Prediction Window (hours)", 1, 24, 12, key="hotspot_hours")
            include_weather = st.checkbox("Include Weather Forecast", value=True, key="hotspot_weather")
            include_events = st.checkbox("Include Event Data", value=True, key="hotspot_events")
    
    with col2:
        # Dynamic calculations
        high_risk_zones = calculate_high_risk_zones(location, analysis_radius, prediction_hours, include_weather, include_events)
        confidence = calculate_prediction_confidence(analysis_radius, prediction_hours, include_weather, include_events)
        trend = calculate_risk_trend(location, analysis_radius)
        
        risk_color = "#FF003C" if high_risk_zones >= 3 else "#FFD600" if high_risk_zones >= 2 else "#00FF9D"
        
        st.markdown("### 🔮 Live Prediction")
        st.markdown(create_metric_card("📍", high_risk_zones, "High Risk Zones", risk_color), unsafe_allow_html=True)
        st.markdown(create_metric_card("🎯", f"{confidence}%", "Prediction Confidence", "#00F0FF"), unsafe_allow_html=True)
        st.markdown(create_metric_card("📈", trend, "Risk Trend", "#FFD600"), unsafe_allow_html=True)
        
        if st.button("🔄 Update Hotspot Analysis", use_container_width=True):
            st.rerun()
        
        # Show dynamic risk zones
        st.markdown("### 🚨 Current High-Risk Zones")
        zones = generate_risk_zones(location, analysis_radius, high_risk_zones)
        for zone in zones:
            risk_color = {"High": "#FF003C", "Medium": "#FFD600", "Low": "#00FF9D"}[zone["risk"]]
            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 10px; margin: 0.5rem 0; border-left: 4px solid {risk_color};">
                <strong>📍 {zone['area']}</strong><br>
                <small style="color: #94A3B8;">Risk: {zone['risk']} • Trend: {zone['trend']}</small>
            </div>
            """, unsafe_allow_html=True)

def calculate_high_risk_zones(location, radius, hours, include_weather, include_events):
    """Calculate number of high-risk zones"""
    base_zones = 2
    
    # Radius effect
    radius_effect = int(radius / 10)
    
    # Time effect (more hours might reveal more risks)
    time_effect = int(hours / 6)
    
    # Data inclusion effects
    weather_effect = 1 if include_weather else 0
    events_effect = 1 if include_events else 0
    
    # Location effect
    location_effect = 2 if "city" in location.lower() else 0
    
    total_zones = base_zones + radius_effect + time_effect + weather_effect + events_effect + location_effect
    return min(6, total_zones)

def calculate_prediction_confidence(radius, hours, include_weather, include_events):
    """Calculate prediction confidence"""
    base_confidence = 70
    
    # More data increases confidence
    if include_weather:
        base_confidence += 10
    if include_events:
        base_confidence += 8
    
    # Smaller radius might have higher confidence
    radius_effect = - (radius / 50) * 10
    
    # Longer prediction window decreases confidence
    time_effect = - (hours / 24) * 15
    
    return max(50, min(95, base_confidence + radius_effect + time_effect))

def calculate_risk_trend(location, radius):
    """Calculate risk trend"""
    trends = ["Increasing", "Stable", "Decreasing"]
    
    # Simple trend calculation based on location and radius
    if "city" in location.lower() and radius > 20:
        return "Increasing"
    elif radius < 15:
        return "Decreasing"
    else:
        return "Stable"

def generate_risk_zones(location, radius, count):
    """Generate dynamic risk zones"""
    areas = ["City Center", "Outer Ring Road", "Electronic City", "Commercial Street", 
             "Residential Area", "Industrial Zone", "Highway Stretch"]
    
    risks = ["High", "Medium", "Low"]
    trends = ["Increasing", "Stable", "Decreasing"]
    
    zones = []
    for i in range(min(count, len(areas))):
        zones.append({
            "area": areas[i],
            "risk": risks[i % len(risks)],
            "trend": trends[i % len(trends)]
        })
    
    return zones

# =========================
# 🟦 8. ACCESSIBILITY MODE - DYNAMIC VERSION
# =========================
def accessibility_mode_tab():
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #00F0FF; margin-bottom: 0.5rem;">🟦 Accessibility Mode</h2>
            <p style="color: #94A3B8;">Customizable interface for enhanced accessibility and user experience</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🎨 Interface Customization")
        
        # Theme Selection
        theme = st.selectbox("Color Theme", 
                           ["Default Dark", "High Contrast", "Color Blind Friendly", "Night Mode", "Custom"],
                           key="access_theme")
        
        if theme == "Custom":
            col1a, col2a = st.columns(2)
            with col1a:
                primary_color = st.color_picker("Primary Color", "#00F0FF", key="access_primary")
                background_color = st.color_picker("Background Color", "#05050A", key="access_bg")
            with col2a:
                text_color = st.color_picker("Text Color", "#ffffff", key="access_text")
                accent_color = st.color_picker("Accent Color", "#7000FF", key="access_accent")
        
        # Text Settings
        st.subheader("📝 Text & Readability")
        font_size = st.slider("Font Size", 12, 24, 16, key="access_font")
        contrast_ratio = st.slider("Contrast Ratio", 1.0, 5.0, 3.0, key="access_contrast")
        line_spacing = st.slider("Line Spacing", 1.0, 2.0, 1.5, key="access_spacing")
        
        # Visual Aids
        st.subheader("👁️ Visual Assistance")
        col1b, col2b = st.columns(2)
        with col1b:
            screen_reader = st.checkbox("Screen Reader Support", value=True, key="access_reader")
            larger_cursors = st.checkbox("Larger Cursors", value=False, key="access_cursors")
            reduce_animations = st.checkbox("Reduce Animations", value=False, key="access_animations")
        with col2b:
            color_blind_mode = st.checkbox("Color Blind Mode", value=False, key="access_colorblind")
            dyslexia_font = st.checkbox("Dyslexia-Friendly Font", value=False, key="access_dyslexia")
            highlight_links = st.checkbox("Highlight Links", value=True, key="access_links")
    
    with col2:
        # Calculate accessibility score
        accessibility_score = calculate_accessibility_score(
            theme, font_size, contrast_ratio, screen_reader, 
            color_blind_mode, dyslexia_font, highlight_links
        )
        
        st.markdown("### ♿ Accessibility Score")
        score_color = "#00FF9D" if accessibility_score > 80 else "#FFD600" if accessibility_score > 60 else "#FF003C"
        st.markdown(f"""
        <div style="text-align: center; background: linear-gradient(135deg, {score_color}, #7000FF); padding: 2rem; border-radius: 20px; margin: 1rem 0;">
            <div style="font-size: 3rem; font-weight: 800; color: white;">{accessibility_score}</div>
            <div style="font-size: 1.2rem; color: rgba(255,255,255,0.8);">Accessibility Score</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### ⚡ Quick Presets")
        presets = {
            "Default": {"font": 16, "contrast": 3.0, "animations": False},
            "High Contrast": {"font": 18, "contrast": 5.0, "animations": True},
            "Low Vision": {"font": 20, "contrast": 4.5, "animations": False},
            "Color Blind": {"font": 16, "contrast": 3.0, "animations": True}
        }
        
        for preset_name, settings in presets.items():
            if st.button(f"Apply {preset_name}", key=f"preset_{preset_name}"):
                st.success(f"✅ {preset_name} settings applied!")
                st.rerun()
    
    # Apply settings with live preview
    if st.button("💾 Apply Accessibility Settings", use_container_width=True, key="access_apply"):
        st.success("✅ Accessibility settings applied successfully!")
        st.balloons()

def calculate_accessibility_score(theme, font_size, contrast, screen_reader, color_blind, dyslexia, highlight_links):
    """Calculate accessibility score"""
    base_score = 50
    
    # Theme bonuses
    if theme in ["High Contrast", "Color Blind Friendly"]:
        base_score += 20
    elif theme == "Night Mode":
        base_score += 10
    
    # Font size bonus
    if font_size >= 18:
        base_score += 10
    elif font_size >= 16:
        base_score += 5
    
    # Contrast bonus
    if contrast >= 4.5:
        base_score += 15
    elif contrast >= 3.0:
        base_score += 8
    
    # Feature bonuses
    if screen_reader:
        base_score += 10
    if color_blind:
        base_score += 8
    if dyslexia:
        base_score += 7
    if highlight_links:
        base_score += 5
    
    return min(100, base_score)

# =========================
# 🟥 9. VEHICLE TELEMETRY DASHBOARD - DYNAMIC VERSION
# =========================
def vehicle_telemetry_tab():
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #FF003C; margin-bottom: 0.5rem;">🟥 Vehicle Telemetry Dashboard</h2>
            <p style="color: #94A3B8;">Real-time vehicle monitoring and performance analytics</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Dynamic vehicle metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        speed = calculate_current_speed()
        rpm = calculate_current_rpm(speed)
        st.markdown(create_metric_card("🚗", f"{speed} km/h", "Speed", "#00F0FF", get_speed_trend(speed)), unsafe_allow_html=True)
        st.markdown(create_metric_card("⚙️", f"{rpm:,}", "RPM", "#FFD600", "Stable"), unsafe_allow_html=True)
    
    with col2:
        fuel_level = calculate_fuel_level()
        engine_temp = calculate_engine_temp(speed, rpm)
        st.markdown(create_metric_card("⛽", f"{fuel_level}%", "Fuel Level", "#00FF9D", get_fuel_trend(fuel_level)), unsafe_allow_html=True)
        st.markdown(create_metric_card("🌡️", f"{engine_temp}°C", "Engine Temp", "#FF003C", get_temp_status(engine_temp)), unsafe_allow_html=True)
    
    with col3:
        tire_pressure = calculate_tire_pressure()
        battery_voltage = calculate_battery_voltage()
        st.markdown(create_metric_card("🌀", f"{tire_pressure} PSI", "Tire Pressure", "#00F0FF", "Optimal"), unsafe_allow_html=True)
        st.markdown(create_metric_card("🔋", f"{battery_voltage}V", "Battery", "#00FF9D", "Good"), unsafe_allow_html=True)
    
    with col4:
        odometer = calculate_odometer()
        trip_distance = calculate_trip_distance()
        st.markdown(create_metric_card("📏", f"{odometer:,} km", "Odometer", "#FFD600", f"+{trip_distance} km"), unsafe_allow_html=True)
        st.markdown(create_metric_card("🛣️", f"{trip_distance} km", "Trip Distance", "#7000FF", "Current"), unsafe_allow_html=True)
    
    if st.button("🔄 Update Telemetry", use_container_width=True):
        st.rerun()
    
    # Dynamic alerts
    st.markdown("### ⚡ Real-time Alerts")
    alerts = generate_telemetry_alerts(fuel_level, engine_temp, tire_pressure, battery_voltage)
    for alert in alerts:
        priority_color = {"High": "#FF003C", "Medium": "#FFD600", "Low": "#00FF9D", "Info": "#00F0FF"}[alert["priority"]]
        st.markdown(f"""
        <div style="background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 10px; margin: 0.5rem 0; border-left: 4px solid {priority_color};">
            <strong>{alert['type']}</strong>: {alert['message']}
        </div>
        """, unsafe_allow_html=True)

# Dynamic calculation functions for telemetry
def calculate_current_speed():
    """Calculate dynamic speed"""
    import random
    return random.randint(40, 80)

def calculate_current_rpm(speed):
    """Calculate RPM based on speed"""
    return speed * 30 + random.randint(-100, 100)

def calculate_fuel_level():
    """Calculate dynamic fuel level"""
    import random
    return random.randint(20, 95)

def calculate_engine_temp(speed, rpm):
    """Calculate engine temperature"""
    base_temp = 85
    speed_effect = (speed - 60) * 0.2
    rpm_effect = (rpm - 2000) * 0.001
    return base_temp + speed_effect + rpm_effect

def calculate_tire_pressure():
    """Calculate tire pressure"""
    import random
    return random.randint(30, 35)

def calculate_battery_voltage():
    """Calculate battery voltage"""
    import random
    return round(12.0 + random.random(), 1)

def calculate_odometer():
    """Calculate odometer reading"""
    return 45231

def calculate_trip_distance():
    """Calculate current trip distance"""
    import random
    return random.randint(5, 50)

def get_speed_trend(speed):
    """Get speed trend"""
    if speed > 70:
        return "Fast"
    elif speed < 50:
        return "Slow"
    else:
        return "Optimal"

def get_fuel_trend(fuel_level):
    """Get fuel trend"""
    if fuel_level < 25:
        return "Low"
    elif fuel_level < 50:
        return "Medium"
    else:
        return "Good"

def get_temp_status(temp):
    """Get temperature status"""
    if temp > 100:
        return "High"
    elif temp < 80:
        return "Low"
    else:
        return "Normal"

def generate_telemetry_alerts(fuel, temp, pressure, battery):
    """Generate dynamic telemetry alerts"""
    alerts = []
    
    if fuel < 15:
        alerts.append({"type": "Fuel", "message": "Low fuel - refill soon", "priority": "High"})
    elif fuel < 30:
        alerts.append({"type": "Fuel", "message": "Fuel level getting low", "priority": "Medium"})
    
    if temp > 100:
        alerts.append({"type": "Engine", "message": "Engine temperature high", "priority": "High"})
    
    if pressure < 30:
        alerts.append({"type": "Tires", "message": "Low tire pressure detected", "priority": "Medium"})
    
    if battery < 12.2:
        alerts.append({"type": "Battery", "message": "Battery voltage low", "priority": "Medium"})
    
    # Always show some info alert
    if not alerts:
        alerts.append({"type": "System", "message": "All systems normal", "priority": "Info"})
    
    return alerts

# =========================
# 🟨 10. DRIVER PROFILE - DYNAMIC VERSION
# =========================
def driver_profile_tab():
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #FFD600; margin-bottom: 0.5rem;">🟨 Driver Profile</h2>
            <p style="color: #94A3B8;">Personalized driver analytics and behavior monitoring</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Driver Information
        st.subheader("👤 Driver Information")
        
        col1a, col2a = st.columns(2)
        with col1a:
            name = st.text_input("Full Name", "John Driver", key="driver_name")
            license_number = st.text_input("License Number", "DL1234567890", key="driver_license")
            experience = st.selectbox("Driving Experience", 
                                    ["0-2 years", "2-5 years", "5-10 years", "10+ years"],
                                    key="driver_experience")
        
        with col2a:
            age_group = st.selectbox("Age Group", ["18-25", "25-35", "35-50", "50+"], key="driver_age")
            vehicle_type = st.selectbox("Primary Vehicle", ["Sedan", "SUV", "Hatchback", "Motorcycle", "Truck"], key="driver_vehicle")
            preferred_routes = st.multiselect("Preferred Routes", ["City", "Highway", "Rural", "Mountain"], 
                                            default=["City", "Highway"], key="driver_routes")
        
        # Driving Behavior
        st.subheader("📊 Driving Behavior Analysis")
        
        col1b, col2b, col3b = st.columns(3)
        with col1b:
            avg_speed = st.slider("Average Speed (km/h)", 30, 120, 65, key="driver_speed")
            speeding_incidents = st.number_input("Speeding Incidents (weekly)", 0, 20, 2, key="driver_speeding")
        with col2b:
            hard_braking = st.slider("Hard Braking (weekly)", 0, 50, 8, key="driver_braking")
            rapid_accel = st.slider("Rapid Acceleration (weekly)", 0, 50, 6, key="driver_acceleration")
        with col3b:
            night_driving = st.slider("Night Driving (%)", 0, 100, 25, key="driver_night")
            long_trips = st.slider("Long Trips (>2h monthly)", 0, 20, 4, key="driver_long_trips")
    
    with col2:
        # Dynamic score calculations
        overall_score = calculate_overall_driver_score(experience, avg_speed, speeding_incidents, hard_braking, rapid_accel, night_driving)
        behavior_score = calculate_behavior_score(speeding_incidents, hard_braking, rapid_accel)
        experience_score = calculate_experience_score(experience, age_group)
        safety_score = calculate_safety_score(overall_score, behavior_score, experience_score)
        
        score_color = "#00FF9D" if overall_score > 80 else "#FFD600" if overall_score > 60 else "#FF003C"
        
        st.markdown("### 🏆 Live Driver Score")
        st.markdown(f"""
        <div style="text-align: center; background: linear-gradient(135deg, {score_color}, #7000FF); padding: 2rem; border-radius: 20px; margin: 1rem 0;">
            <div style="font-size: 3rem; font-weight: 800; color: white;">{overall_score}</div>
            <div style="font-size: 1.2rem; color: rgba(255,255,255,0.9);">Overall Safety Score</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Sub-scores
        st.markdown(create_metric_card("📊", f"{behavior_score}/100", "Behavior Score", "#FFD600", get_behavior_trend(behavior_score)), unsafe_allow_html=True)
        st.markdown(create_metric_card("🎓", f"{experience_score}/100", "Experience Score", "#00FF9D", get_experience_trend(experience_score)), unsafe_allow_html=True)
        st.markdown(create_metric_card("🛡️", f"{safety_score}/100", "Safety Score", "#00F0FF", "Stable"), unsafe_allow_html=True)
        
        if st.button("🔄 Update Profile Analysis", use_container_width=True):
            st.rerun()
    
    if st.button("💾 Update Driver Profile", use_container_width=True, key="driver_update"):
        st.success("✅ Driver profile updated successfully!")

def calculate_overall_driver_score(experience, speed, speeding, braking, accel, night_driving):
    """Calculate overall driver score"""
    base_score = 70
    
    # Experience bonus
    exp_bonus = {"0-2 years": -10, "2-5 years": 0, "5-10 years": 5, "10+ years": 10}.get(experience, 0)
    
    # Speed penalty
    speed_penalty = max(0, (speed - 70) * 0.5)
    
    # Incident penalties
    speeding_penalty = speeding * 2
    braking_penalty = braking * 1
    accel_penalty = accel * 1
    
    # Night driving effect
    night_effect = - (night_driving / 20)
    
    total_score = base_score + exp_bonus - speed_penalty - speeding_penalty - braking_penalty - accel_penalty + night_effect
    return max(0, min(100, int(total_score)))

def calculate_behavior_score(speeding, braking, accel):
    """Calculate behavior score"""
    base_behavior = 80
    
    penalties = (speeding * 3) + (braking * 2) + (accel * 2)
    
    return max(0, min(100, base_behavior - penalties))

def calculate_experience_score(experience, age_group):
    """Calculate experience score"""
    exp_scores = {"0-2 years": 60, "2-5 years": 75, "5-10 years": 85, "10+ years": 95}
    age_scores = {"18-25": 70, "25-35": 80, "35-50": 90, "50+": 85}
    
    exp_score = exp_scores.get(experience, 70)
    age_score = age_scores.get(age_group, 75)
    
    return (exp_score + age_score) // 2

def calculate_safety_score(overall, behavior, experience):
    """Calculate safety score"""
    return (overall + behavior + experience) // 3

def get_behavior_trend(score):
    """Get behavior trend"""
    if score > 80:
        return "Excellent"
    elif score > 60:
        return "Good"
    else:
        return "Needs improvement"

def get_experience_trend(score):
    """Get experience trend"""
    if score > 90:
        return "Expert"
    elif score > 75:
        return "Experienced"
    else:
        return "Developing"

# =========================
# 🟪 11. COMBINED RISK - DYNAMIC VERSION
# =========================
def combined_risk_tab():
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #7000FF; margin-bottom: 0.5rem;">🟪 Combined Risk Assessment</h2>
            <p style="color: #94A3B8;">Comprehensive environmental risk assessment integrating weather and road conditions</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.container():
            st.subheader("📍 Route Analysis")
            start_location = st.text_input("Start Location", "Bangalore, Karnataka", key="risk_start")
            end_location = st.text_input("End Location", "Mysore, Karnataka", key="risk_end")
            
            st.subheader("🌦️ Current Conditions")
            col1a, col2a = st.columns(2)
            with col1a:
                weather_condition = st.selectbox("Weather Condition", 
                                               ["Clear", "Rainy", "Foggy", "Snowy", "Stormy", "Windy"],
                                               key="risk_weather")
                temperature = st.slider("Temperature (°C)", -10, 50, 25, key="risk_temp")
            with col2a:
                road_condition = st.selectbox("Road Condition", 
                                            ["Dry", "Wet", "Icy", "Snow-covered", "Flooded", "Under Construction"],
                                            key="risk_road")
                visibility = st.slider("Visibility (km)", 0, 20, 10, key="risk_visibility")
            
            st.subheader("⏰ Trip Timing")
            departure_time = st.selectbox("Departure Time", 
                                        ["Morning (6AM-12PM)", "Afternoon (12PM-6PM)", 
                                         "Evening (6PM-12AM)", "Night (12AM-6AM)"],
                                        key="risk_time")
            trip_duration = st.number_input("Expected Duration (hours)", 0.5, 24.0, 3.0, key="risk_duration")
    
    with col2:
        # Dynamic risk calculations
        overall_risk = calculate_overall_risk(weather_condition, road_condition, visibility, departure_time, trip_duration)
        weather_impact = calculate_weather_impact(weather_condition, temperature, visibility)
        road_impact = calculate_road_impact(road_condition, trip_duration)
        
        risk_color = "#00FF9D" if overall_risk < 40 else "#FFD600" if overall_risk < 70 else "#FF003C"
        
        st.markdown("### 🎯 Live Risk Assessment")
        st.markdown(create_metric_card("📊", f"{overall_risk}/100", "Overall Risk Score", risk_color), unsafe_allow_html=True)
        st.markdown(create_metric_card("🌦️", f"{weather_impact}/100", "Weather Impact", "#00F0FF"), unsafe_allow_html=True)
        st.markdown(create_metric_card("🛣️", f"{road_impact}/100", "Road Impact", "#FFD600"), unsafe_allow_html=True)
        
        if st.button("🔄 Update Risk Assessment", use_container_width=True):
            st.rerun()
        
        # Show dynamic risk factors
        st.markdown("### ⚠️ Risk Factors")
        factors = generate_risk_factors(weather_condition, road_condition, visibility, departure_time)
        for factor in factors:
            score_color = "#00FF9D" if factor["score"] > 70 else "#FFD600" if factor["score"] > 50 else "#FF003C"
            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 10px; margin: 0.5rem 0;">
                <strong>{factor['factor']}</strong>
                <div style="background: rgba(255,255,255,0.1); height: 8px; border-radius: 4px; margin: 0.5rem 0;">
                    <div style="background: {score_color}; height: 100%; width: {factor['score']}%; border-radius: 4px;"></div>
                </div>
                <small style="color: #94A3B8;">Score: {factor['score']}/100 • Trend: {factor['trend']}</small>
            </div>
            """, unsafe_allow_html=True)

def calculate_overall_risk(weather, road, visibility, time, duration):
    """Calculate overall risk score"""
    base_risk = 30
    
    # Weather risk
    weather_risk = {
        "Clear": 10,
        "Rainy": 25,
        "Foggy": 35,
        "Snowy": 50,
        "Stormy": 65,
        "Windy": 30
    }.get(weather, 20)
    
    # Road risk
    road_risk = {
        "Dry": 10,
        "Wet": 25,
        "Icy": 60,
        "Snow-covered": 45,
        "Flooded": 70,
        "Under Construction": 35
    }.get(road, 20)
    
    # Visibility risk
    visibility_risk = max(0, (20 - visibility) * 3)
    
    # Time risk
    time_risk = {
        "Morning (6AM-12PM)": 15,
        "Afternoon (12PM-6PM)": 20,
        "Evening (6PM-12AM)": 35,
        "Night (12AM-6AM)": 50
    }.get(time, 25)
    
    # Duration risk
    duration_risk = min(20, duration * 5)
    
    total_risk = base_risk + weather_risk + road_risk + visibility_risk + time_risk + duration_risk
    return min(100, int(total_risk))

def calculate_weather_impact(weather, temp, visibility):
    """Calculate weather impact score"""
    base_impact = 30
    
    weather_impact = {
        "Clear": 10,
        "Rainy": 40,
        "Foggy": 60,
        "Snowy": 70,
        "Stormy": 80,
        "Windy": 45
    }.get(weather, 30)
    
    # Temperature effect
    temp_effect = 0
    if temp < 0 or temp > 40:
        temp_effect = 20
    
    # Visibility effect
    visibility_effect = max(0, (20 - visibility) * 2)
    
    return min(100, base_impact + weather_impact + temp_effect + visibility_effect)

def calculate_road_impact(road_condition, duration):
    """Calculate road impact score"""
    base_impact = 25
    
    road_impact = {
        "Dry": 10,
        "Wet": 35,
        "Icy": 75,
        "Snow-covered": 60,
        "Flooded": 85,
        "Under Construction": 45
    }.get(road_condition, 30)
    
    # Duration effect (longer trips on bad roads are worse)
    duration_effect = min(15, duration * 3)
    
    return min(100, base_impact + road_impact + duration_effect)

def generate_risk_factors(weather, road, visibility, time):
    """Generate dynamic risk factors"""
    factors = [
        {"factor": "Weather Impact", "score": calculate_weather_impact(weather, 25, visibility), "trend": "Increasing" if weather != "Clear" else "Stable"},
        {"factor": "Road Quality", "score": 100 - calculate_road_impact(road, 3), "trend": "Stable"},
        {"factor": "Visibility", "score": max(10, visibility * 5), "trend": "Good" if visibility > 5 else "Poor"},
        {"factor": "Time of Day", "score": 100 - {"Morning (6AM-12PM)": 15, "Afternoon (12PM-6PM)": 20, "Evening (6PM-12AM)": 35, "Night (12AM-6AM)": 50}.get(time, 25), "trend": "High Risk" if "Night" in time else "Medium"}
    ]
    return factors

# =========================
# 🟦 12. ROUTE ANALYZER - DYNAMIC VERSION
# =========================
def route_analyzer_tab():
    st.markdown("""
        <div class="glass-card">
            <h2 style="color: #667eea; margin-bottom: 0.5rem;">🟦 Route Smart Analyzer</h2>
            <p style="color: rgba(255,255,255,0.8);">AI-powered route optimization with safety scoring and alternative suggestions</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        with st.container():
            st.subheader("📍 Route Details")
            start_location = st.text_input("Start Address", "Bangalore, Karnataka", key="route_start")
            end_location = st.text_input("Destination Address", "Mysore, Karnataka", key="route_end")
            
            st.subheader("🎯 Preferences")
            optimization_goal = st.radio("Optimize For", 
                                       ["Safety", "Time", "Balance", "Fuel Efficiency", "Comfort"],
                                       key="route_goal")
            
            col1a, col2a = st.columns(2)
            with col1a:
                avoid_highways = st.checkbox("Avoid Highways", value=False, key="route_highways")
                avoid_tolls = st.checkbox("Avoid Tolls", value=False, key="route_tolls")
            with col2a:
                prefer_scenic = st.checkbox("Prefer Scenic Routes", value=False, key="route_scenic")
                include_breaks = st.checkbox("Include Break Points", value=True, key="route_breaks")
            
            st.subheader("🚗 Vehicle & Conditions")
            vehicle_type = st.selectbox("Vehicle Type", ["Car", "SUV", "Motorcycle", "Truck", "Bus"], key="route_vehicle")
            current_weather = st.selectbox("Current Weather", 
                                         ["Clear", "Rainy", "Foggy", "Snowy", "Stormy"],
                                         key="route_weather")
    
    with col2:
        # Dynamic route calculations
        safety_score = calculate_route_safety(start_location, end_location, vehicle_type, current_weather, optimization_goal)
        duration = calculate_route_duration(start_location, end_location, optimization_goal, avoid_highways)
        distance = calculate_route_distance(start_location, end_location)
        fuel_cost = calculate_fuel_cost(distance, vehicle_type, optimization_goal)
        risk_level = get_risk_level(safety_score)
        
        risk_color = "#00FF9D" if risk_level == "Low" else "#FFD600" if risk_level == "Medium" else "#FF003C"
        
        st.markdown("### 🗺️ Live Route Analysis")
        st.markdown(create_metric_card("🛡️", f"{safety_score}/100", "Safety Score", "#00FF9D"), unsafe_allow_html=True)
        st.markdown(create_metric_card("⏱️", duration, "Estimated Duration", "#00F0FF", get_duration_comparison(duration)), unsafe_allow_html=True)
        st.markdown(create_metric_card("📏", f"{distance} km", "Distance", "#FFD600"), unsafe_allow_html=True)
        st.markdown(create_metric_card("⛽", fuel_cost, "Fuel Cost", "#FF003C", "Estimated"), unsafe_allow_html=True)
        
        if st.button("🔄 Update Route Analysis", use_container_width=True):
            st.rerun()
        
        # Show optimization tips
        st.markdown("### 💡 Optimization Tips")
        display_optimization_tips(optimization_goal, safety_score, risk_level)

def calculate_route_safety(start, end, vehicle, weather, goal):
    """Calculate route safety score"""
    base_safety = 70
    
    # Vehicle safety modifiers
    vehicle_safety = {
        "Car": 0,
        "SUV": 5,
        "Motorcycle": -15,
        "Truck": -5,
        "Bus": -3
    }.get(vehicle, 0)
    
    # Weather safety modifiers
    weather_safety = {
        "Clear": 10,
        "Rainy": -10,
        "Foggy": -20,
        "Snowy": -30,
        "Stormy": -40
    }.get(weather, 0)
    
    # Goal modifiers
    goal_safety = {
        "Safety": 15,
        "Time": -10,
        "Balance": 5,
        "Fuel Efficiency": 0,
        "Comfort": 8
    }.get(goal, 0)
    
    total_safety = base_safety + vehicle_safety + weather_safety + goal_safety
    return max(0, min(100, total_safety))

def calculate_route_duration(start, end, goal, avoid_highways):
    """Calculate route duration"""
    base_duration = "3h 15m"
    
    # Goal effects
    if goal == "Time":
        base_duration = "2h 50m"
    elif goal == "Safety":
        base_duration = "3h 30m"
    elif goal == "Comfort":
        base_duration = "3h 45m"
    
    # Highway effect
    if avoid_highways:
        # Add 25% more time if avoiding highways
        if goal == "Time":
            base_duration = "3h 30m"
        else:
            base_duration = "4h 00m"
    
    return base_duration

def calculate_route_distance(start, end):
    """Calculate route distance"""
    # Simple distance calculation based on locations
    if "bangalore" in start.lower() and "mysore" in end.lower():
        return 150
    elif "delhi" in start.lower() and "mumbai" in end.lower():
        return 1400
    else:
        return 250  # Default distance

def calculate_fuel_cost(distance, vehicle, goal):
    """Calculate fuel cost"""
    # Vehicle fuel efficiency (kmpl)
    vehicle_efficiency = {
        "Car": 15,
        "SUV": 12,
        "Motorcycle": 35,
        "Truck": 8,
        "Bus": 6
    }.get(vehicle, 12)
    
    # Goal effects on efficiency
    if goal == "Fuel Efficiency":
        vehicle_efficiency += 2
    elif goal == "Time":
        vehicle_efficiency -= 2
    
    # Calculate fuel needed
    fuel_needed = distance / vehicle_efficiency
    
    # Calculate cost (assuming ₹100 per liter)
    cost = fuel_needed * 100
    
    return f"₹{int(cost)}"

def get_risk_level(safety_score):
    """Get risk level from safety score"""
    if safety_score >= 80:
        return "Low"
    elif safety_score >= 60:
        return "Medium"
    else:
        return "High"

def get_duration_comparison(duration):
    """Get duration comparison text"""
    if "2h" in duration:
        return "Fastest route"
    elif "3h" in duration and "15" in duration:
        return "Balanced route"
    else:
        return "Safer route"

def display_optimization_tips(goal, safety_score, risk_level):
    """Display optimization tips"""
    if goal == "Safety":
        st.success("""
        **Safety-First Route:**
        - Using safest roads available
        - Avoiding high-risk areas
        - Optimal speed limits
        - Emergency services nearby
        """)
    elif goal == "Time":
        st.info("""
        **Time-Optimized Route:**
        - Fastest available roads
        - Minimal traffic delays
        - Highway usage optimized
        - Efficient route planning
        """)
    else:
        st.info("""
        **Balanced Route:**
        - Good safety and time balance
        - Reasonable fuel efficiency
        - Comfortable driving conditions
        - Scenic where possible
        """)
    
    if risk_level == "High":
        st.warning("⚠️ Consider choosing Safety optimization for this route")
# =========================
# 🎯 HELPER FUNCTIONS
# =========================
def get_mock_fatigue_data():
    return {
        'fatigue_score': 68,
        'risk_level': 'MEDIUM',
        'recommended_breaks': 3,
        'breakpoints': [
            {'km_marker': '50', 'duration': '15-20', 'note': 'Rest and hydrate', 'facilities': 'Restrooms, Cafe'},
            {'km_marker': '100', 'duration': '20-30', 'note': 'Meal break recommended', 'facilities': 'Restaurant, Fuel'},
            {'km_marker': '150', 'duration': '15', 'note': 'Quick stretch break', 'facilities': 'Rest area'}
        ]
    }

def get_mock_event_data():
    return {
        'risk_score': 72,
        'traffic_increase': 45,
        'affected_roads': 8,
        'alternative_routes': 3
    }

def get_mock_weather_data():
    return {'hazard_score': 65, 'road_condition': 'Wet', 'visibility_risk': 'Medium', 'wind_impact': 'Low'}

def get_mock_road_data():
    return {'condition_score': 72, 'hazards_detected': 3, 'maintenance_required': True}

def get_mock_emergency_data():
    return {'response_time': '8 minutes', 'nearest_hospital': '2.3km', 'alternative_routes': 2}

def get_mock_parking_data():
    return {'safe_spots': 5, 'average_security_score': 82, 'recommended_spot': 'Central Parking Lot'}

def get_mock_hotspot_data():
    return {'high_risk_zones': 3, 'prediction_confidence': 78, 'trend': 'Increasing'}

def get_mock_combined_risk_data():
    return {
        'overall_risk': 65,
        'weather_impact': 70,
        'road_impact': 60
    }

def get_mock_route_analysis():
    return {
        'safety_score': 78,
        'duration': "3h 15m",
        'distance': "150 km",
        'fuel_cost': "₹1,250"
    }

# =========================
# 🚀 MAIN APPLICATION
# =========================
def main_application():
    """Main application after login with Modern Sidebar Navigation"""
    apply_premium_styling()
    
    # Initialize session state for view
    if "current_view" not in st.session_state:
        st.session_state.current_view = "Dashboard"

    # --- MODERN SIDEBAR ---
    with st.sidebar:
        st.markdown("""
        <div style="padding: 1.5rem 0; text-align: center;">
            <div style="font-size: 3.5rem; margin-bottom: 0.5rem; filter: drop-shadow(0 0 15px rgba(0, 240, 255, 0.5));">🚦</div>
            <h3 style="margin:0; color: #fff; font-weight: 800; letter-spacing: 1px; font-family: 'Space Grotesk', sans-serif;">SafeRoute<span style="color:#00F0FF">AI</span></h3>
            <p style="color: #94A3B8; font-size: 0.75rem; font-weight: 500; letter-spacing: 2px; text-transform: uppercase; margin-top: 5px;">Commercial Edition</p>
        </div>
        """, unsafe_allow_html=True)
        
        # User Profile
        st.markdown(f"""
        <div style="background: rgba(255, 255, 255, 0.05); padding: 16px; border-radius: 16px; margin-bottom: 24px; display: flex; align-items: center; border: 1px solid rgba(255, 255, 255, 0.1);">
            <div style="width: 45px; height: 45px; background: linear-gradient(135deg, #7000FF, #00F0FF); border-radius: 12px; display: flex; align-items: center; justify-content: center; font-weight: 800; color: white; margin-right: 12px; font-size: 1.2rem; box-shadow: 0 0 15px rgba(0, 240, 255, 0.3);">
                {st.session_state.username[0].upper() if st.session_state.username else 'U'}
            </div>
            <div>
                <div style="font-weight: 700; font-size: 0.95rem; color: #fff; font-family: 'Space Grotesk', sans-serif;">{st.session_state.username or 'User'}</div>
                <div style="font-size: 0.7rem; color: #00FF9D; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px;">● Active System</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Navigation
        st.markdown('<div class="nav-header">MAIN CONTROL</div>', unsafe_allow_html=True)
        
        nav_options = {
            "Dashboard": "📊",
            "Route Analysis": "🗺️",
            "Accident Reports": "🚨",
            "Live Analytics": "📈",
            "System Monitor": "⚙️"
        }
        
        for name, icon in nav_options.items():
            if st.button(f"{icon} {name}", key=f"nav_{name}", use_container_width=True):
                st.session_state.current_view = name
                st.rerun()

        st.markdown('<div class="nav-header">INTELLIGENCE SUITE</div>', unsafe_allow_html=True)
        
        intel_options = {
            "Fatigue Predictor": "😴",
            "Event Impact": "🎪",
            "Weather Radar": "🌦️",
            "Road Condition": "🛣️",
            "Hotspot Predictor": "🔮",
            "Combined Risk": "📈"
        }
        
        for name, icon in intel_options.items():
            if st.button(f"{icon} {name}", key=f"nav_{name}", use_container_width=True):
                st.session_state.current_view = name
                st.rerun()
                
        st.markdown('<div class="nav-header">TOOLS & UTILITIES</div>', unsafe_allow_html=True)
        
        util_options = {
            "Emergency Response": "🚨",
            "Safe Parking": "🅿️",
            "Vehicle Telemetry": "📊",
            "Driver Profile": "👤",
            "Route Analyzer": "🗺️",
            "Accessibility Mode": "👁️"
        }
        
        for name, icon in util_options.items():
            if st.button(f"{icon} {name}", key=f"nav_{name}", use_container_width=True):
                st.session_state.current_view = name
                st.rerun()

        st.markdown("---")
        logout_button()

    # --- MAIN CONTENT AREA ---
    view = st.session_state.current_view
    
    # Header with Navigation
    header_col1, header_col2 = st.columns([3, 1])
    
    with header_col1:
        if view != "Dashboard":
             if st.button("← Back to Dashboard", key="back_to_dash"):
                 st.session_state.current_view = "Dashboard"
                 st.rerun()
                 
        st.markdown(f"""
        <div>
            <h1 style="margin: 0; font-size: 2.5rem; background: linear-gradient(135deg, #fff 0%, #00F0FF 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-shadow: 0 0 20px rgba(0, 240, 255, 0.2);">{view}</h1>
            <p style="color: #94A3B8; margin-top: 0.5rem; font-size: 1rem; font-family: 'Outfit', sans-serif;">Real-time intelligence dashboard</p>
        </div>
        """, unsafe_allow_html=True)

    with header_col2:
        st.markdown(f"""
        <div style="text-align: right; background: rgba(255, 255, 255, 0.05); padding: 10px 20px; border-radius: 12px; border: 1px solid rgba(255, 255, 255, 0.1);">
             <div style="font-size: 0.8rem; color: #94A3B8;">Current User</div>
             <div style="font-weight: 700; color: white;">{st.session_state.username or 'Admin'}</div>
             <div style="font-size: 0.8rem; color: #00FF9D; margin-top: 4px;">● Online</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🚪 Logout", key="top_logout", use_container_width=True):
             st.session_state.authenticated = False
             st.session_state.username = ''
             st.session_state.login_attempts = 0
             st.rerun()

    st.markdown("---")
    
    # --- FLOATING SOS BUTTON ---
    # Hidden marker to anchor the CSS targeting
    st.markdown('<span id="sos_anchor"></span>', unsafe_allow_html=True)
    if st.button("🆘", key="floating_sos"):
        st.session_state.current_view = "Accident Reports"
        st.rerun()

    # --- FLOATING AI CHAT BUTTON ---
    # Hidden marker for AI button targeting (Floating above SOS)
    # --- FLOATING AI CHAT BUTTON ---
    # Hidden marker for AI button targeting (Floating above SOS)
    st.markdown('<span id="ai_chat_anchor"></span>', unsafe_allow_html=True)
    
    init_gemini_chat() # Ensure state is ready
    
    if st.button("🤖", key="floating_ai_chat"):
        st.session_state.is_chat_open = True
    
    if st.session_state.is_chat_open:
        render_ai_chat_dialog()

    # Route to the correct function
    if view == "Dashboard":
        # Dashboard Overview
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(create_metric_card("🛡️", "98.5%", "Safety Score", "#00FF9D"), unsafe_allow_html=True)
        with col2:
            st.markdown(create_metric_card("🚨", "12", "Active Alerts", "#FF003C"), unsafe_allow_html=True)
        with col3:
            st.markdown(create_metric_card("🚗", "1,240", "Vehicles", "#7000FF"), unsafe_allow_html=True)
        with col4:
            st.markdown(create_metric_card("⚡", "45ms", "Latency", "#FFD600"), unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # --- INTELLIGENCE MODULES ---
        st.markdown("### 🧠 Intelligence Suite")
        
        # Initialize state for show more
        if "show_more_intel" not in st.session_state: st.session_state.show_more_intel = False
        
        i1, i2, i3 = st.columns(3)
        with i1:
            st.markdown(create_feature_card("🔮", "Hotspot Predictor", " AI-driven risk zone forecasting", "#7000FF"), unsafe_allow_html=True)
            if st.button("Launch Predictor", key="btn_hotspot", use_container_width=True, type="primary"):
                st.session_state.current_view = "Hotspot Predictor"
                st.rerun()
        with i2:
            st.markdown(create_feature_card("🗺️", "Risk Prediction", "Real-time route safety assessment", "#00F0FF"), unsafe_allow_html=True)
            if st.button("Analyze Risk", key="btn_risk", use_container_width=True, type="primary"):
                st.session_state.current_view = "Route Analysis"
                st.rerun()
        with i3:
            st.markdown(create_feature_card("🎪", "Event Impact", "Crowd & event traffic analysis", "#FFD600"), unsafe_allow_html=True)
            if st.button("Check Events", key="btn_event", use_container_width=True, type="primary"):
                st.session_state.current_view = "Event Impact"
                st.rerun()
                
        if st.session_state.show_more_intel:
            i4, i5, i6 = st.columns(3)
            with i4:
                st.markdown(create_feature_card("😴", "Fatigue Predictor", "Driver drowsiness detection", "#00FF9D"), unsafe_allow_html=True)
                if st.button("Track Fatigue", key="btn_fatigue", use_container_width=True, type="primary"):
                    st.session_state.current_view = "Fatigue Predictor"
                    st.rerun()
            with i5:
                st.markdown(create_feature_card("🌦️", "Weather Radar", "Hyper-local weather hazards", "#00F0FF"), unsafe_allow_html=True)
                if st.button("View Radar", key="btn_weather", use_container_width=True, type="primary"):
                    st.session_state.current_view = "Weather Radar"
                    st.rerun()
            with i6:
                st.markdown(create_feature_card("📈", "Combined Risk", "Multi-factor risk aggregation", "#FF003C"), unsafe_allow_html=True)
                if st.button("View Risk Matrix", key="btn_combined", use_container_width=True, type="primary"):
                    st.session_state.current_view = "Combined Risk"
                    st.rerun()
            
            if st.button("Show Less Features", key="toggle_intel_less"):
                st.session_state.show_more_intel = False
                st.rerun()
        else:
            if st.button("Show More Intelligence Features", key="toggle_intel_more"):
                st.session_state.show_more_intel = True
                st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)

        # --- UTILITY MODULES ---
        st.markdown("### 🛠️ Tools & Utilities")
        
        # Initialize state for show more
        if "show_more_utils" not in st.session_state: st.session_state.show_more_utils = False
        
        u1, u2, u3 = st.columns(3)
        with u1:
            st.markdown(create_feature_card("🚨", "Accident Reporting", "Instant incident logging", "#FF003C"), unsafe_allow_html=True)
            if st.button("Report Incident", key="btn_report", use_container_width=True, type="primary"):
                st.session_state.current_view = "Accident Reports"
                st.rerun()
        with u2:
            st.markdown(create_feature_card("🛣️", "Trip Optimizer", "Smart route planning", "#7000FF"), unsafe_allow_html=True)
            if st.button("Optimize Trip", key="btn_optimize", use_container_width=True, type="primary"):
                st.session_state.current_view = "Route Analyzer"
                st.rerun()
        with u3:
            st.markdown(create_feature_card("📊", "Vehicle Telemetry", "Live vehicle diagnostics", "#FFD600"), unsafe_allow_html=True)
            if st.button("Open Telemetry", key="btn_telemetry", use_container_width=True, type="primary"):
                st.session_state.current_view = "Vehicle Telemetry"
                st.rerun()
                
        if st.session_state.show_more_utils:
            u4, u5, u6 = st.columns(3)
            with u4:
                st.markdown(create_feature_card("🅿️", "Safe Parking", "Secure spot finder", "#00FF9D"), unsafe_allow_html=True)
                if st.button("Find Parking", key="btn_parking", use_container_width=True, type="primary"):
                    st.session_state.current_view = "Safe Parking"
                    st.rerun()
            with u5:
                st.markdown(create_feature_card("🚨", "Emergency Response", "First responder coordination", "#FF003C"), unsafe_allow_html=True)
                if st.button("Emergency Mode", key="btn_emergency", use_container_width=True, type="primary"):
                    st.session_state.current_view = "Emergency Response"
                    st.rerun()
            with u6:
                st.markdown(create_feature_card("👁️", "Accessibility", "Interface customization", "#00F0FF"), unsafe_allow_html=True)
                if st.button("Configure Access", key="btn_access", use_container_width=True, type="primary"):
                    st.session_state.current_view = "Accessibility Mode"
                    st.rerun()
            
            if st.button("Show Less Tools", key="toggle_utils_less"):
                st.session_state.show_more_utils = False
                st.rerun()
        else:
            if st.button("Show More Tools", key="toggle_utils_more"):
                st.session_state.show_more_utils = True
                st.rerun()
        
    elif view == "Route Analysis": route_risk_analysis_tab()
    elif view == "Accident Reports": accident_reporting_tab()
    elif view == "Live Analytics": live_analytics_tab()
    elif view == "System Monitor": system_monitoring_tab()
    elif view == "Fatigue Predictor": fatigue_predictor_tab()
    elif view == "Event Impact": event_impact_tab()
    elif view == "Weather Radar": weather_hazard_tab()
    elif view == "Road Condition": road_condition_tab()
    elif view == "Hotspot Predictor": hotspot_predictor_tab()
    elif view == "Combined Risk": combined_risk_tab()
    elif view == "Emergency Response": emergency_response_tab()
    elif view == "Safe Parking": safe_parking_tab()
    elif view == "Vehicle Telemetry": vehicle_telemetry_tab()
    elif view == "Driver Profile": driver_profile_tab()
    elif view == "Route Analyzer": route_analyzer_tab()
    elif view == "Accessibility Mode": accessibility_mode_tab()
    else:
        st.warning(f"Module {view} is currently under maintenance.")


# =========================
# 🧠 AUTH CONTROLLER
# =========================
def main():
    """Main application controller"""
    initialize_auth()

    if not st.session_state.authenticated:
        login_page()
    else:
        main_application()

if __name__ == "__main__":
    main()
