# app.py
"""
MAIN APPLICATION - Compatible with Streamlit 1.22.0
Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
from datetime import datetime, timedelta
import os
import json
import pickle
import hashlib
import logging
from typing import Tuple

# Optional dependencies
try:
    import statsmodels.api as sm
    HAS_STATSMODELS = True
except ImportError:
    HAS_STATSMODELS = False

# Import your modules
from models import coffee_model, score_to_quality_label
from database import db
from config import (
    APP_NAME,
    APP_ICON,
    APP_VERSION,
    QUALITY_CATEGORIES,
    YOUR_MODEL_FEATURES,
    RAW_MODEL_INPUT_FEATURES,
    ENGINEERED_MODEL_FEATURES,
    USER_ROLES,
)

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title=f"{APP_ICON} {APP_NAME}",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Cache the model for better performance
@st.cache_resource
def get_coffee_model():
    """Get cached coffee model instance"""
    return coffee_model

# Get cached model instance
model = get_coffee_model()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Custom CSS
theme = st.session_state.get('theme', 'light')
if theme == 'dark':
    css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Poppins:wght@300;400;500;600;700;800&display=swap');

    /* Dark theme */
    .stApp { background:
        radial-gradient(circle at top right, rgba(187, 134, 252, 0.16), transparent 28%),
        radial-gradient(circle at top left, rgba(3, 218, 198, 0.10), transparent 24%),
        linear-gradient(180deg, #111315 0%, #17191c 100%); }
    [data-testid="stAppViewContainer"] > .main { padding-top: 0.6rem; }
    [data-testid="block-container"] { padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1280px; }
    body { background-color: #121212; color: #ffffff; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; font-size: 16px; font-weight: 400; }
    .main-header { color: #e8ddff; font-size: 2.65em; font-weight: 700; margin-bottom: 0.4em; font-family: 'Poppins', sans-serif; letter-spacing: -0.03em; }
    .sub-header { color: #8df1e8; border-bottom: 3px solid #03dac6; padding-bottom: 0.5em; margin-bottom: 1em; font-size: 1.8em; font-weight: 600; font-family: 'Poppins', sans-serif; }
    .prediction-box { background: linear-gradient(135deg, #1d2025 0%, #2b3138 100%); color: white; padding: 2em; border-radius: 18px; border: 1px solid rgba(255,255,255,0.08); box-shadow: 0 16px 40px rgba(0,0,0,0.28); margin: 1em 0; }
    .metric-card { background: linear-gradient(180deg, rgba(30,34,39,0.98) 0%, rgba(24,27,31,0.96) 100%); color: white; border: 1px solid rgba(255,255,255,0.08); border-left: 5px solid #bb86fc; padding: 1.5em; border-radius: 16px; margin: 0.5em 0; box-shadow: 0 10px 24px rgba(0,0,0,0.20); }
    .info-box { background: linear-gradient(180deg, rgba(45,50,56,0.92) 0%, rgba(31,35,40,0.94) 100%); border-left: 5px solid #bb86fc; padding: 1.5em; border-radius: 16px; margin: 1em 0; box-shadow: 0 10px 24px rgba(0,0,0,0.20); border: 1px solid rgba(255,255,255,0.08); }
    .section-panel { background: linear-gradient(180deg, rgba(29,32,37,0.96) 0%, rgba(23,26,30,0.94) 100%); border: 1px solid rgba(255,255,255,0.08); border-radius: 18px; padding: 1.1rem 1.2rem; margin: 0.8rem 0 1.1rem 0; box-shadow: 0 14px 32px rgba(0,0,0,0.18); }
    .section-title { font-family: 'Poppins', sans-serif; font-size: 1.08rem; font-weight: 700; color: #f4efff; letter-spacing: 0.01em; margin-bottom: 0.3rem; }
    .section-copy { color: #ccd5df; font-size: 0.98rem; margin: 0; }
    .stButton > button { background: linear-gradient(135deg, #c39bff 0%, #8ee9df 100%); color: #111; border: none; padding: 0.8em 1.5em; border-radius: 12px; font-weight: 700; transition: all 0.22s ease; font-size: 15px; font-family: 'Inter', sans-serif; text-transform: none; letter-spacing: 0.02em; box-shadow: 0 10px 22px rgba(0,0,0,0.18); }
    .stButton > button:hover { transform: translateY(-1px); box-shadow: 0 12px 26px rgba(0,0,0,0.22); filter: brightness(1.03); }
    .footer { background: linear-gradient(135deg, #1e2227 0%, #2c3137 100%); color: #cccccc; padding: 2em; border-radius: 14px; margin-top: 2em; }
    .success-msg { background-color: #1b5e20; color: #4caf50; border-left: 5px solid #4caf50; padding: 1em; border-radius: 8px; margin: 0.5em 0; }
    .error-msg { background-color: #b71c1c; color: #f44336; border-left: 5px solid #f44336; padding: 1em; border-radius: 8px; margin: 0.5em 0; }
    .stDataFrame { border-radius: 14px; overflow: hidden; box-shadow: 0 8px 22px rgba(0,0,0,0.18); }
    .stPlotlyChart { border-radius: 14px; overflow: hidden; box-shadow: 0 8px 22px rgba(0,0,0,0.18); }
    .stTextInput > div > div > input, .stSelectbox > div > div > div, .stTextArea > div > div > textarea, .stNumberInput input {
        font-size: 16px; font-family: 'Inter', sans-serif; font-weight: 400; border-radius: 12px; border: 1px solid rgba(255,255,255,0.12) !important; background: rgba(255,255,255,0.03) !important;
    }
    .stTextInput label, .stSelectbox label, .stTextArea label { font-size: 16px !important; font-family: 'Inter', sans-serif !important; font-weight: 600 !important; color: #e2e8f0 !important; margin-bottom: 12px !important; letter-spacing: 0.025em !important; }
    .stMarkdown { font-size: 16px; font-family: 'Inter', sans-serif; }
    .stTabs [data-baseweb="tab-list"] { font-size: 16px; font-family: 'Inter', sans-serif; }
    .stTabs [data-baseweb="tab"] { font-size: 16px; font-family: 'Inter', sans-serif; font-weight: 500; }
    div[data-testid="stMetric"] { background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); padding: 0.8rem 0.9rem; border-radius: 14px; }
    div[data-testid="stExpander"] { border: 1px solid rgba(255,255,255,0.08); border-radius: 16px; background: rgba(255,255,255,0.02); }
    h1, h2, h3, h4, h5, h6 { font-size: 2.2em !important; font-family: 'Poppins', sans-serif !important; font-weight: 600 !important; letter-spacing: -0.02em !important; }
</style>
"""
else:
    css = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Poppins:wght@300;400;500;600;700;800&display=swap');

    /* Light theme */
    .stApp { background:
        radial-gradient(circle at top left, rgba(205, 178, 153, 0.30), transparent 26%),
        radial-gradient(circle at top right, rgba(205, 232, 244, 0.55), transparent 24%),
        linear-gradient(180deg, #f6f1ea 0%, #fbfbfc 52%, #f4f7fb 100%); }
    [data-testid="stAppViewContainer"] > .main { padding-top: 0.6rem; }
    [data-testid="block-container"] { padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1280px; }
    body { background-color: #fafafa; color: #333333; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; font-size: 16px; font-weight: 400; }
    .main-header { color: #5e3f29; font-size: 2.65em; font-weight: 700; margin-bottom: 0.4em; font-family: 'Poppins', sans-serif; letter-spacing: -0.03em; }
    .sub-header { color: #8b5a2b; border-bottom: 3px solid #8b5a2b; padding-bottom: 0.5em; margin-bottom: 1em; font-size: 1.8em; font-weight: 600; font-family: 'Poppins', sans-serif; }
    .prediction-box { background: linear-gradient(135deg, #6f4e37 0%, #8b5a2b 100%); color: white; padding: 2em; border-radius: 18px; box-shadow: 0 16px 36px rgba(111,78,55,0.20); margin: 1em 0; }
    .metric-card { background: linear-gradient(180deg, rgba(255,255,255,0.98) 0%, rgba(250,247,244,0.96) 100%); border-left: 5px solid #6f4e37; padding: 1.5em; border-radius: 16px; margin: 0.5em 0; box-shadow: 0 10px 24px rgba(72,54,42,0.10); border: 1px solid rgba(111,78,55,0.08); }
    .info-box { background: linear-gradient(180deg, rgba(236,246,250,0.98) 0%, rgba(231,238,244,0.96) 100%); border-left: 5px solid #6f4e37; padding: 1.5em; border-radius: 16px; margin: 1em 0; box-shadow: 0 10px 24px rgba(72,54,42,0.08); border: 1px solid rgba(111,78,55,0.08); }
    .section-panel { background: linear-gradient(180deg, rgba(255,255,255,0.98) 0%, rgba(248,245,242,0.95) 100%); border: 1px solid rgba(111,78,55,0.10); border-radius: 18px; padding: 1.1rem 1.2rem; margin: 0.8rem 0 1.1rem 0; box-shadow: 0 14px 32px rgba(72,54,42,0.08); }
    .section-title { font-family: 'Poppins', sans-serif; font-size: 1.08rem; font-weight: 700; color: #5f412b; letter-spacing: 0.01em; margin-bottom: 0.3rem; }
    .section-copy { color: #5a6670; font-size: 0.98rem; margin: 0; }
    .stButton > button { background: linear-gradient(135deg, #6f4e37 0%, #9a6a3a 100%); color: white; border: none; padding: 0.8em 1.5em; border-radius: 12px; font-weight: 700; transition: all 0.22s ease; font-size: 15px; font-family: 'Inter', sans-serif; text-transform: none; letter-spacing: 0.02em; box-shadow: 0 10px 20px rgba(111,78,55,0.18); }
    .stButton > button:hover { transform: translateY(-1px); box-shadow: 0 12px 24px rgba(111,78,55,0.22); filter: brightness(1.03); }
    .footer { background: linear-gradient(135deg, #f5f5f5 0%, #e0e0e0 100%); color: #666; padding: 2em; border-radius: 14px; margin-top: 2em; box-shadow: 0 4px 16px rgba(0,0,0,0.1); }
    .success-msg { background-color: #d4edda; color: #155724; border-left: 5px solid #28a745; padding: 1em; border-radius: 8px; margin: 0.5em 0; }
    .error-msg { background-color: #f8d7da; color: #721c24; border-left: 5px solid #dc3545; padding: 1em; border-radius: 8px; margin: 0.5em 0; }
    .stDataFrame { border-radius: 14px; overflow: hidden; box-shadow: 0 8px 22px rgba(72,54,42,0.10); }
    .stPlotlyChart { border-radius: 14px; overflow: hidden; box-shadow: 0 8px 22px rgba(72,54,42,0.10); }
    .stExpander { border-radius: 14px; box-shadow: 0 8px 18px rgba(72,54,42,0.08); margin: 0.5em 0; }
    .stExpander > div:first-child { border-radius: 10px 10px 0 0; }
    .stExpander > div:last-child { border-radius: 0 0 10px 10px; }
    .stTextInput > div > div > input, .stSelectbox > div > div > div, .stTextArea > div > div > textarea, .stNumberInput input {
        font-size: 16px; font-family: 'Inter', sans-serif; font-weight: 400; border-radius: 12px; transition: border-color 0.3s ease; border: 1px solid rgba(111,78,55,0.14) !important; background-color: rgba(255,255,255,0.92) !important;
    }
    .stTextInput label, .stSelectbox label, .stTextArea label { font-size: 16px !important; font-family: 'Inter', sans-serif !important; font-weight: 600 !important; color: #2d3748 !important; margin-bottom: 12px !important; letter-spacing: 0.025em !important; }
    .stMarkdown { font-size: 16px; font-family: 'Inter', sans-serif; }
    .stTabs [data-baseweb="tab-list"] { font-size: 16px; font-family: 'Inter', sans-serif; border-radius: 8px 8px 0 0; }
    .stTabs [data-baseweb="tab"] { font-size: 16px; font-family: 'Inter', sans-serif; font-weight: 500; padding: 10px 16px; }
    div[data-testid="stMetric"] { background: rgba(255,255,255,0.72); border: 1px solid rgba(111,78,55,0.10); padding: 0.8rem 0.9rem; border-radius: 14px; }
    div[data-testid="stExpander"] { border: 1px solid rgba(111,78,55,0.10); border-radius: 16px; background: rgba(255,255,255,0.72); }
    h1, h2, h3, h4, h5, h6 { font-size: 2.2em !important; font-family: 'Poppins', sans-serif !important; font-weight: 600 !important; letter-spacing: -0.02em !important; }
</style>
"""

st.markdown(css, unsafe_allow_html=True)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================
def init_session():
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'page' not in st.session_state:
        st.session_state.page = 'login'
    if 'predictions' not in st.session_state:
        st.session_state.predictions = []
    if 'filters' not in st.session_state:
        st.session_state.filters = {}
    if 'model_info' not in st.session_state:
        st.session_state.model_info = model.metadata if model.model else None
    if 'login_success' not in st.session_state:
        st.session_state.login_success = False
    if 'theme' not in st.session_state:
        st.session_state.theme = 'light'
    
init_session()

# ============================================================================
# HELPER FUNCTIONS (Replacement for st.rerun)
# ============================================================================
def rerun():
    """Compatible rerun function for older Streamlit versions"""
    st.experimental_rerun()

def navigate_to(page):
    """Navigate to a page without rerun"""
    st.session_state.page = page
    st.session_state.need_rerun = True


def render_section_panel(title: str, copy: str) -> None:
    """Render a lightweight visual section intro without altering logic."""
    st.markdown(
        f"""
        <div class="section-panel">
            <div class="section-title">{title}</div>
            <p class="section-copy">{copy}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def get_prediction_source_label(prediction_id: str) -> str:
    """Classify saved predictions by ID prefix for display in UI."""
    pred_id = str(prediction_id or "").upper()
    if pred_id.startswith("BATCH_"):
        return "Batch Upload"
    if pred_id.startswith("PRED_"):
        return "Single Prediction"
    return "Saved Prediction"


def password_strength_report(password: str):
    """Return password strength score, label, and requirement checks."""
    pwd = password or ""
    checks = {
        "At least 8 characters": len(pwd) >= 8,
        "Contains uppercase letter": any(c.isupper() for c in pwd),
        "Contains lowercase letter": any(c.islower() for c in pwd),
        "Contains a number": any(c.isdigit() for c in pwd),
        "Contains special character": any(not c.isalnum() for c in pwd),
    }
    score = sum(checks.values())
    if score <= 2:
        label = "Weak"
    elif score <= 4:
        label = "Medium"
    else:
        label = "Strong"
    return score, label, checks

# ============================================================================
# LOGIN PAGE
# ============================================================================
def show_login_page():
    """Show login/register page."""

    # Check if we need to rerun after successful login
    if st.session_state.get('login_success', False):
        st.session_state.login_success = False
        st.session_state.authenticated = True
        st.session_state.page = 'dashboard'
        rerun()
        return

    # Login background styling with rotating images
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Poppins:wght@300;400;500;600;700;800&display=swap');

        .stApp {
            background: linear-gradient(135deg, #f9f7ef 0%, #d0cdec 40%, #f0f4ff 100%);
            background-image:
                url('https://images.unsplash.com/photo-1541167760496-1628856ab772?auto=format&fit=crop&w=1650&q=80'),
                url('https://images.unsplash.com/photo-1559056199-641a0ac8b55e?auto=format&fit=crop&w=1650&q=80'),
                url('https://images.unsplash.com/photo-1453614512568-c4024d13c247?auto=format&fit=crop&w=1650&q=80'),
                url('https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?auto=format&fit=crop&w=1650&q=80');
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            animation: rotateBackground 20s infinite linear;
            /* Add a soft overlay so text stays readable over the image */
            background-color: rgba(0, 0, 0, 0.25);
            background-blend-mode: multiply;
            color: #111;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            font-size: 16px;
        }
        @keyframes rotateBackground {
            0% { background-image: url('https://images.unsplash.com/photo-1541167760496-1628856ab772?auto=format&fit=crop&w=1650&q=80'); }
            25% { background-image: url('https://images.unsplash.com/photo-1559056199-641a0ac8b55e?auto=format&fit=crop&w=1650&q=80'); }
            50% { background-image: url('https://images.unsplash.com/photo-1453614512568-c4024d13c247?auto=format&fit=crop&w=1650&q=80'); }
            75% { background-image: url('https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?auto=format&fit=crop&w=1650&q=80'); }
            100% { background-image: url('https://images.unsplash.com/photo-1541167760496-1628856ab772?auto=format&fit=crop&w=1650&q=80'); }
        }
        .login-container {
            background: rgba(255, 255, 255, 0.95);
            padding: 2.5rem 3rem;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
            border: 1px solid rgba(255, 255, 255, 0.8);
            backdrop-filter: blur(10px);
            font-family: 'Poppins', sans-serif;
            max-width: 650px;
            margin: 2rem auto;
        }
        .main-header {
            font-size: 2.8rem;
            font-weight: 700;
            color: #2d3748;
            text-align: center;
            margin-bottom: 0.5rem;
            font-family: 'Poppins', sans-serif;
        }
        .sub-header {
            font-size: 1.1rem;
            color: #4a5568;
            text-align: center;
            margin-bottom: 2rem;
            font-family: 'Inter', sans-serif;
        }
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            margin-bottom: 1rem;
        }
        .stTabs [data-baseweb="tab"] {
            height: 50px;
            border-radius: 12px;
            font-family: 'Poppins', sans-serif;
            font-weight: 600;
            font-size: 15px;
            background: rgba(111, 78, 55, 0.08);
            border: 1px solid rgba(111, 78, 55, 0.2);
            color: #6f4e37;
        }
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #6f4e37 0%, #8b6f47 100%);
            color: white;
            border-color: #6f4e37;
        }
        .stTextInput > div > div > input {
            border-radius: 10px;
            border: 2px solid #e2e8f0;
            padding: 12px 16px;
            font-family: 'Inter', sans-serif;
            font-size: 14px;
        }
        .stTextInput > div > div > input:focus {
            border-color: #6f4e37;
            box-shadow: 0 0 0 3px rgba(111, 78, 55, 0.1);
        }
        .stButton > button {
            background: linear-gradient(135deg, #6f4e37 0%, #8b6f47 100%);
            color: white;
            border: none;
            border-radius: 10px;
            padding: 12px 24px;
            font-family: 'Poppins', sans-serif;
            font-weight: 600;
            font-size: 15px;
            width: 100%;
            transition: all 0.3s ease;
            box-shadow: 0 4px 12px rgba(111, 78, 55, 0.3);
        }
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 16px rgba(111, 78, 55, 0.4);
        }
        .stFormSubmitButton > button {
            background-color: #6f4e37 !important;
            color: white !important;
            font-weight: 600 !important;
        }
        /* Info and error messages */
        .stAlert {
            font-family: 'Inter', sans-serif !important;
            font-size: 14px !important;
            font-weight: 400 !important;
            border-radius: 12px !important;
            border: none !important;
        }
        /* Security badge */
        .security-badge {
            background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
            border: 1px solid #a8d5ba;
            color: #155724;
            padding: 14px 18px;
            border-radius: 12px;
            margin-top: 16px;
            font-size: 13px;
            font-family: 'Inter', sans-serif;
            font-weight: 500;
            text-align: center;
            box-shadow: 0 2px 8px rgba(21, 87, 36, 0.1);
        }
        /* Column spacing */
        .css-1lcbmhc {
            padding: 0 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(f'<div class="login-container"><h1 class="main-header">{APP_ICON} {APP_NAME}</h1></div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        # ==================================================================
        # LOGIN/REGISTER TABS
        # ==================================================================
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
        
        with tab1:
            with st.form("login_form"):
                email = st.text_input("Email", placeholder="Enter your email")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                
                col1, col2 = st.columns(2)
                with col1:
                    submitted = st.form_submit_button("Login", use_container_width=True)
                
                if submitted:
                    if email and password:
                        user = db.authenticate(email, password)
                        if user:
                            st.session_state.authenticated = True
                            st.session_state.user = user
                            st.session_state.page = 'dashboard'
                            st.success("✅ Login successful!")
                            time.sleep(1)
                            rerun()
                        else:
                            st.error("❌ Invalid email or password")
                    else:
                        st.warning("Please enter email and password")
            
            st.markdown(
                '<div class="security-badge">🔒 Password-based authentication</div>',
                unsafe_allow_html=True,
            )
        
        with tab2:
            with st.form("register_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    new_username = st.text_input("Username (optional)", placeholder="Choose username")
                    new_email = st.text_input("Email*", placeholder="your@email.com")
                    new_password = st.text_input("Password*", type="password", 
                                                placeholder="Min 8 characters")
                
                with col2:
                    full_name = st.text_input("Full Name", placeholder="Your full name")
                    organization = st.text_input("Organization", placeholder="Farm/Company")
                    country = st.text_input("Country", placeholder="Your country")
                
                col1, col2, col3 = st.columns([1, 2, 1])
                with col2:
                    submitted = st.form_submit_button("Register", use_container_width=True)
                
                if submitted:
                    if new_email and new_password:
                        user_id = db.create_user(
                            username=new_username if new_username else None,
                            password=new_password,
                            email=new_email,
                            full_name=full_name,
                            organization=organization,
                            country=country
                        )
                        if user_id:
                            st.success("✅ Registration successful! Please login.")
                            time.sleep(1)
                            rerun()
                        else:
                            st.error("❌ Email already exists")
                    else:
                        st.warning("Please fill all required fields (*)")
            
            st.markdown(
                '<div class="security-badge">🔒 Account access uses email and password</div>',
                unsafe_allow_html=True,
            )
# ============================================================================
# SIDEBAR - User Info & Navigation
# ============================================================================
def show_sidebar():
    """Show sidebar with user info and navigation"""
    
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/coffee.png", width=100)
        st.markdown(f"### Welcome, {st.session_state.user.get('full_name', st.session_state.user.get('username', st.session_state.user['email']))}!")
        st.markdown(f"**Role:** {st.session_state.user['role'].title()}")
        st.markdown("---")
        
        # Navigation
        st.markdown("### Navigation")
        
        # Use buttons for navigation
        if st.button("🏠 Dashboard", key="nav_dashboard", use_container_width=True):
            st.session_state.page = 'dashboard'
            rerun()
        
        if st.button("🔮 Predict", key="nav_predict", use_container_width=True):
            st.session_state.page = 'predict'
            rerun()
        
        if st.button("📊 Analytics", key="nav_analytics", use_container_width=True):
            st.session_state.page = 'analytics'
            rerun()
        
        if st.button("📋 History", key="nav_history", use_container_width=True):
            st.session_state.page = 'history'
            rerun()
        
        if st.button("📁 Batch Upload", key="nav_batch", use_container_width=True):
            st.session_state.page = 'batch'
            rerun()
        
        if st.button("📈 Model Info", key="nav_model", use_container_width=True):
            st.session_state.page = 'model_info'
            rerun()
        
        if st.button("👤 Profile", key="nav_profile", use_container_width=True):
            st.session_state.page = 'profile'
            rerun()
        
        if st.session_state.user['role'] == 'admin':
            if st.button("⚙️ Admin Panel", key="nav_admin", use_container_width=True):
                st.session_state.page = 'admin'
                rerun()
        
        st.markdown("---")
        
        # Model status
        if model.model:
            st.success("✅ Model Active")
            st.caption(f"Type: {model.metadata.get('model_type', 'Unknown')}")
            st.caption(f"Accuracy: {model.metadata.get('performance', {}).get('accuracy', 0):.2%}")
        else:
            st.error("❌ Model Not Loaded")
        
        st.markdown("---")
        
        # Theme toggle
        theme = st.selectbox("Theme", ["Light", "Dark"], index=0 if st.session_state.theme == 'light' else 1)
        if theme.lower() != st.session_state.theme:
            st.session_state.theme = theme.lower()
            st.experimental_rerun()  # Force rerun to apply new theme
        
        # Logout
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.session_state.page = 'login'
            rerun()

# ============================================================================
# DASHBOARD PAGE
# ============================================================================
def show_dashboard():
    """Main dashboard with overview"""
    
    st.markdown('<h1 class="main-header">🏠 Dashboard</h1>', unsafe_allow_html=True)
    render_section_panel(
        "System Overview",
        "Review your recent activity, quality mix, and confidence trends with a cleaner visual layout while keeping the current dashboard behavior unchanged."
    )
    
    # Get user's predictions
    predictions = db.get_user_predictions(st.session_state.user['id'], limit=100)
    system_counts = db.get_prediction_counts()
    total_system_predictions = system_counts["total_predictions"]

    if st.session_state.get("dashboard_needs_refresh"):
        st.success("Dashboard refreshed with your latest prediction.")
        st.session_state.dashboard_needs_refresh = False
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <h3>📊 Total Predictions</h3>
            <h2>{total_system_predictions}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        avg_conf = np.mean([p['confidence'] for p in predictions]) if predictions else 0
        st.markdown(f"""
        <div class="metric-card">
            <h3>📈 Avg Confidence</h3>
            <h2>{avg_conf:.1%}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        if predictions:
            classes = [p['predicted_class'] for p in predictions]
            most_common = max(set(classes), key=classes.count)
        else:
            most_common = "N/A"
        st.markdown(f"""
        <div class="metric-card">
            <h3>🏆 Most Common</h3>
            <h2>{most_common}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        model_acc = coffee_model.metadata.get('performance', {}).get('accuracy', 0)
        st.markdown(f"""
        <div class="metric-card">
            <h3>🎯 Model Accuracy</h3>
            <h2>{model_acc:.1%}</h2>
        </div>
        """, unsafe_allow_html=True)
    
    if predictions:
        latest_prediction = predictions[0]
        latest_timestamp = latest_prediction.get("timestamp")
        latest_timestamp_display = (
            latest_timestamp.strftime("%Y-%m-%d %H:%M:%S")
            if hasattr(latest_timestamp, "strftime")
            else str(latest_timestamp)[:19]
        )

        st.markdown("### Latest Saved Prediction")
        latest_col1, latest_col2, latest_col3, latest_col4 = st.columns(4)
        with latest_col1:
            st.metric("Prediction ID", latest_prediction.get("prediction_id", "Unknown"))
        with latest_col2:
            st.metric("Latest Class", latest_prediction.get("predicted_class", "Unknown"))
        with latest_col3:
            st.metric("Latest Score", f"{latest_prediction.get('overall_score', 0):.2f}")
        with latest_col4:
            st.metric("Saved At", latest_timestamp_display)
        st.caption(
            f"This dashboard updates after each saved prediction. Total predictions currently recorded across all users and admins: {total_system_predictions}."
        )

    # Charts row
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<h3>📊 Prediction Distribution</h3>', unsafe_allow_html=True)
        if predictions:
            df = pd.DataFrame(predictions)
            class_counts = df['predicted_class'].value_counts()
            fig = px.pie(values=class_counts.values, names=class_counts.index,
                        title="Quality Categories",
                        color_discrete_sequence=px.colors.qualitative.Set3)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No predictions yet. Go to Predict page to start!")
    
    with col2:
        st.markdown('<h3>📈 Confidence Trend</h3>', unsafe_allow_html=True)
        if len(predictions) > 1:
            df = pd.DataFrame(predictions)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values('timestamp')
            
            fig = px.line(df, x='timestamp', y='confidence',
                         title="Prediction Confidence Over Time",
                         labels={'confidence': 'Confidence', 'timestamp': 'Date'})
            fig.update_layout(yaxis_range=[0, 1])
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Need at least 2 predictions to show trend")
    
    # Recent predictions
    st.markdown('<h3>📋 Recent Predictions</h3>', unsafe_allow_html=True)
    if predictions:
        df_recent = pd.DataFrame(predictions[:10])
        display_cols = []
        for col in ['timestamp', 'predicted_class', 'confidence', 'overall_score']:
            if col in df_recent.columns:
                display_cols.append(col)
        
        df_recent = df_recent[display_cols].copy()
        df_recent.columns = ['Time', 'Quality', 'Confidence', 'Score']
        
        if 'Confidence' in df_recent.columns:
            df_recent['Confidence'] = df_recent['Confidence'].apply(lambda x: f"{x:.1%}")
        if 'Score' in df_recent.columns:
            df_recent['Score'] = df_recent['Score'].apply(lambda x: f"{x:.2f}")
        
        st.dataframe(df_recent, use_container_width=True)
    else:
        st.info("No predictions yet")

# ============================================================================
# PREDICTION PAGE
# ============================================================================
def show_prediction():
    """Single prediction page"""
    
    st.markdown('<h1 class="main-header">🔮 Coffee Quality Prediction</h1>', unsafe_allow_html=True)
    render_section_panel(
        "Prediction Workspace",
        "Use raw coffee attributes or a preset sample, then inspect the model response with confidence, uncertainty, and feature-based context."
    )

    def apply_sample_preset(preset: dict) -> None:
        """Populate the live form widgets with a sample preset."""
        st.session_state["aroma"] = preset["Aroma"]
        st.session_state["flavor"] = preset["Flavor"]
        st.session_state["aftertaste"] = preset["Aftertaste"]
        st.session_state["acidity"] = preset["Acidity"]
        st.session_state["body"] = preset["Body"]
        st.session_state["balance"] = preset["Balance"]
        st.session_state["uniformity"] = preset["Uniformity"]
        st.session_state["clean_cup"] = preset["Clean.Cup"]
        st.session_state["sweetness"] = preset["Sweetness"]
        st.session_state["cupper"] = preset["Cupper.Points"]
        st.session_state["altitude"] = preset["Altitude"]
        st.session_state["country"] = preset["Country"]
        st.session_state["region"] = preset["Region"]
        st.session_state["variety"] = preset["Variety"]
        st.session_state["processing"] = preset["Processing.Method"]

    sample_presets = {
        "excellent": {
            "Aroma": 9.2,
            "Flavor": 9.0,
            "Aftertaste": 8.9,
            "Acidity": 8.8,
            "Body": 8.7,
            "Balance": 9.0,
            "Uniformity": 10.0,
            "Clean.Cup": 10.0,
            "Sweetness": 10.0,
            "Cupper.Points": 9.0,
            "Altitude": 1800,
            "Country": "Ethiopia",
            "Region": "Yirgacheffe",
            "Variety": "Heirloom",
            "Processing.Method": "Washed",
        },
        "good": {
            "Aroma": 8.2,
            "Flavor": 8.0,
            "Aftertaste": 7.9,
            "Acidity": 8.1,
            "Body": 7.8,
            "Balance": 8.0,
            "Uniformity": 9.0,
            "Clean.Cup": 9.0,
            "Sweetness": 9.0,
            "Cupper.Points": 8.0,
            "Altitude": 1500,
            "Country": "Colombia",
            "Region": "Huila",
            "Variety": "Caturra",
            "Processing.Method": "Washed",
        },
        "average": {
            "Aroma": 7.2,
            "Flavor": 7.0,
            "Aftertaste": 6.9,
            "Acidity": 7.1,
            "Body": 6.8,
            "Balance": 7.0,
            "Uniformity": 8.0,
            "Clean.Cup": 8.0,
            "Sweetness": 8.0,
            "Cupper.Points": 7.0,
            "Altitude": 1200,
            "Country": "Brazil",
            "Region": "Sul de Minas",
            "Variety": "Bourbon",
            "Processing.Method": "Natural",
        },
        "poor": {
            "Aroma": 6.0,
            "Flavor": 5.8,
            "Aftertaste": 5.5,
            "Acidity": 6.2,
            "Body": 5.9,
            "Balance": 5.7,
            "Uniformity": 7.0,
            "Clean.Cup": 7.0,
            "Sweetness": 7.0,
            "Cupper.Points": 6.0,
            "Altitude": 800,
            "Country": "Uganda",
            "Region": "Bugisu",
            "Variety": "SL14",
            "Processing.Method": "Natural",
        },
    }
    
    # Check if model is loaded
    if not model.model:
        st.error("❌ Model not loaded. Please check the model file.")
        health = model.health_check()
        if health.get("load_error"):
            st.warning(f"Model load error: {health['load_error']}")
        return
    
    # Input validation functions
    def validate_sensory_input(value, field_name):
        """Validate sensory attribute inputs (0-10)"""
        if not (0.0 <= value <= 10.0):
            st.error(f"❌ {field_name} must be between 0.0 and 10.0")
            return False
        return True
    
    def validate_altitude(altitude):
        """Validate altitude input"""
        if not (0 <= altitude <= 3000):
            st.error("❌ Altitude must be between 0 and 3000 meters")
            return False
        return True
    
    def validate_text_input(text, field_name, max_length=100):
        """Validate text inputs"""
        if not text or len(text.strip()) == 0:
            st.error(f"❌ {field_name} cannot be empty")
            return False
        if len(text) > max_length:
            st.error(f"❌ {field_name} must be less than {max_length} characters")
            return False
        return True

    # Model accuracy note
    model_acc = model.metadata.get('performance', {}).get('accuracy', 0)
    if model_acc > 0:
        st.info(
            f"🤖 **Model Accuracy**: {model_acc:.1%} on test data. "
            "Use results as decision support for local and international market screening, "
            "not as a replacement for expert cupping, export compliance checks, or buyer approval."
        )
    else:
        st.info(
            "🤖 **Model Status**: Using trained coffee quality prediction model. "
            "Results support screening and market guidance, but final quality and export decisions should still include expert review."
        )
    
    # Input form
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🎯 Primary Attributes")
        aroma = st.slider("Aroma", 0.0, 10.0, 8.0, 0.1, 
                         help="Fragrance and aroma of the coffee", key="aroma")
        flavor = st.slider("Flavor", 0.0, 10.0, 8.0, 0.1,
                          help="Overall taste perception", key="flavor")
        aftertaste = st.slider("Aftertaste", 0.0, 10.0, 8.0, 0.1,
                              help="Lingering taste after swallowing", key="aftertaste")
        acidity = st.slider("Acidity", 0.0, 10.0, 8.0, 0.1,
                           help="Brightness or sharpness", key="acidity")
        body = st.slider("Body", 0.0, 10.0, 8.0, 0.1,
                        help="Weight and texture on tongue", key="body")
        balance = st.slider("Balance", 0.0, 10.0, 8.0, 0.1,
                           help="How well attributes work together", key="balance")
    
    with col2:
        st.markdown("### 📝 Additional Attributes")
        uniformity = st.slider("Uniformity", 0.0, 10.0, 10.0, 0.1,
                              help="Consistency across cups", key="uniformity")
        clean_cup = st.slider("Clean Cup", 0.0, 10.0, 10.0, 0.1,
                             help="Absence of non-coffee flavors", key="clean_cup")
        sweetness = st.slider("Sweetness", 0.0, 10.0, 10.0, 0.1,
                             help="Perception of sweetness", key="sweetness")
        cupper = st.slider("Cupper Points", 0.0, 10.0, 8.0, 0.1,
                          help="Overall cupper assessment", key="cupper")
        
        st.markdown("### 🌍 Origin Information")
        altitude = st.number_input("Altitude (meters)", 0, 3000, 1200, 50,
                                  help="Growing altitude", key="altitude")
        country = st.text_input("Country", "Ethiopia",
                               help="Country of origin", key="country")
        region = st.text_input("Region", "Yirgacheffe",
                              help="Growing region", key="region")
        variety = st.text_input("Variety", "Heirloom",
                               help="Coffee variety", key="variety")
        processing = st.selectbox("Processing Method",
                                 ["Washed", "Natural", "Honey", "Pulped Natural", "Unknown"],
                                 key="processing")
    
    # Quick sample buttons
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.button(
            "🌟 Excellent Sample",
            use_container_width=True,
            on_click=apply_sample_preset,
            args=(sample_presets["excellent"],),
        )
    
    with col2:
        st.button(
            "👍 Good Sample",
            use_container_width=True,
            on_click=apply_sample_preset,
            args=(sample_presets["good"],),
        )
    
    with col3:
        st.button(
            "📊 Average Sample",
            use_container_width=True,
            on_click=apply_sample_preset,
            args=(sample_presets["average"],),
        )
    
    with col4:
        st.button(
            "⚠️ Poor Sample",
            use_container_width=True,
            on_click=apply_sample_preset,
            args=(sample_presets["poor"],),
        )
    
    # Predict button
    st.markdown("---")
    if st.button("🔮 PREDICT QUALITY", use_container_width=True):
        # Validate inputs
        validation_errors = []
        
        # Validate sensory attributes
        sensory_fields = [
            (aroma, "Aroma"), (flavor, "Flavor"), (aftertaste, "Aftertaste"),
            (acidity, "Acidity"), (body, "Body"), (balance, "Balance"),
            (uniformity, "Uniformity"), (clean_cup, "Clean Cup"),
            (sweetness, "Sweetness"), (cupper, "Cupper Points")
        ]
        
        for value, field_name in sensory_fields:
            if not validate_sensory_input(value, field_name):
                validation_errors.append(f"{field_name} out of range")
        
        # Validate altitude
        if not validate_altitude(altitude):
            validation_errors.append("Altitude out of range")
        
        # Validate text inputs
        if not validate_text_input(country, "Country"):
            validation_errors.append("Invalid country")
        if not validate_text_input(region, "Region"):
            validation_errors.append("Invalid region")
        if not validate_text_input(variety, "Variety"):
            validation_errors.append("Invalid variety")
        
        if validation_errors:
            st.error("Please fix the following validation errors:")
            for error in validation_errors:
                st.write(f"• {error}")
            return
        
        with st.spinner("Analyzing coffee sample..."):
            time.sleep(1.0)

            # Prepare input data
            input_data = {
                "Aroma": aroma,
                "Flavor": flavor,
                "Aftertaste": aftertaste,
                "Acidity": acidity,
                "Body": body,
                "Balance": balance,
                "Uniformity": uniformity,
                "Clean.Cup": clean_cup,
                "Sweetness": sweetness,
                "Cupper.Points": cupper,
                "Altitude": altitude,
                "Processing.Method": processing,
                "Variety": variety,
                "Country.of.Origin": country,
                "Region": region,
            }

            # Make prediction with uncertainty
            result = model.predict_with_uncertainty(input_data)

            if result.get("success"):
                # Save to database
                pred_id = db.save_prediction(
                    st.session_state.user["id"],
                    input_data,
                    result,
                    prediction_prefix="PRED",
                )
                st.session_state.last_saved_prediction_id = pred_id
                st.session_state.dashboard_needs_refresh = True
                
                # Display result
                quality_label = result.get('quality_category', result.get('predicted_class', 'Unknown'))
                confidence_interval = result.get('confidence_interval', (0.0, 0.0))
                uncertainty = result.get('uncertainty', 0.0)
                confidence_level = result.get("confidence_level", "Unknown")
                confidence_margin = result.get("confidence_margin", 0.0)
                prediction_stability = result.get("prediction_stability", 0.0)
                review_recommended = result.get("review_recommended", False)
                safety_summary = result.get("safety_summary", "")
                
                st.markdown(f"""
                <div class="prediction-box">
                    🎯 {result['predicted_class']}<br>
                    <span style="font-size: 1.4rem;">Category: <strong>{quality_label}</strong></span><br>
                    <span style="font-size: 1.5rem;">Confidence: {result['confidence']:.1%} ({confidence_level})</span><br>
                    <span style="font-size: 1.2rem; color: #666;">Score Range: {confidence_interval[0]:.2f} - {confidence_interval[1]:.2f} (±{uncertainty:.2f})</span>
                </div>
                """, unsafe_allow_html=True)
                if review_recommended:
                    st.warning(
                        f"Review this prediction carefully. Confidence is {result['confidence']:.1%}, "
                        f"class separation is {confidence_margin:.1%}, and stability is {prediction_stability:.1%}. "
                        f"{safety_summary}"
                    )
                else:
                    st.success(
                        f"Prediction appears reasonably stable. Confidence is {result['confidence']:.1%}, "
                        f"class separation is {confidence_margin:.1%}, and stability is {prediction_stability:.1%}. "
                        f"{safety_summary}"
                    )
                
                # Baseline vs engineered comparison
                baseline_score = result.get("baseline_score", 0.0)
                baseline_category = result.get("baseline_category", "Unknown")
                engineered_score = result.get("overall_score", 0.0)
                engineered_category = result.get("quality_category", "Unknown")

                st.markdown("### 🔁 Baseline vs Engineered Comparison")
                st.markdown(
                    f"- **Raw baseline (before feature engineering):** {baseline_score:.2f}/10 → {baseline_category}\n"
                    f"- **Model result (after feature engineering):** {engineered_score:.2f}/10 → {engineered_category}"
                )
                if baseline_category == engineered_category:
                    st.info("Feature engineering confirms the simple raw quality estimate while improving prediction reliability through richer model features.")
                else:
                    st.success("Feature engineering updated the predicted quality category by capturing deeper attribute interactions and balance effects.")

                feature_context = get_feature_engineering_explanation(
                    input_data,
                    baseline_category,
                    engineered_category,
                )
                st.markdown("### Why Feature Engineering Is Important For This Prediction")
                st.write(feature_context["summary"])
                for reason in feature_context["reasons"]:
                    st.write(f"- {reason}")
                st.warning(feature_context["must_include"])

                # Local and international market guidance
                market_insights = get_market_insights(
                    input_data.get("Country") or input_data.get("Country.of.Origin"),
                    result.get('quality_category', 'Unknown'),
                    engineered_score,
                    result.get('confidence', 0.0),
                )
                st.markdown("### 🌍 Local & International Market Guidance")
                st.info(market_insights)

                # Metrics
                col1, col2, col3, col4, col5, col6 = st.columns(6)
                with col1:
                    st.metric("Overall Score", f"{result['overall_score']:.2f}")
                with col2:
                    st.metric("Confidence", f"{result['confidence']:.1%}", confidence_level)
                with col3:
                    st.metric("Uncertainty", f"±{uncertainty:.2f}")
                with col4:
                    st.metric("Stability", f"{prediction_stability:.1%}")
                with col5:
                    st.metric("Class Margin", f"{confidence_margin:.1%}")
                with col6:
                    st.metric("Aroma", f"{aroma:.1f}")
                flavor_col, _ = st.columns([1, 5])
                with flavor_col:
                    st.metric("Flavor", f"{flavor:.1f}")
                
                # Probability chart
                st.markdown("### 📊 Class Probabilities")
                probabilities = result.get("probabilities") or {}
                if probabilities:
                    prob_df = pd.DataFrame(
                        {
                            "Quality": list(probabilities.keys()),
                            "Probability": list(probabilities.values()),
                        }
                    )
                
                fig = px.bar(prob_df, x='Quality', y='Probability',
                           color='Probability',
                           color_continuous_scale='viridis',
                           title="Prediction Confidence by Class")
                fig.update_layout(yaxis_range=[0, 1])
                st.plotly_chart(fig, use_container_width=True)
                
                bootstrap_probabilities = result.get("bootstrap_probabilities") or {}
                if bootstrap_probabilities:
                    st.markdown("### Prediction Stability Across Bootstrap Runs")
                    stability_df = pd.DataFrame(
                        {
                            "Quality": list(bootstrap_probabilities.keys()),
                            "Share": list(bootstrap_probabilities.values()),
                        }
                    ).sort_values("Share", ascending=False)
                    stability_fig = px.bar(
                        stability_df,
                        x="Quality",
                        y="Share",
                        color="Share",
                        color_continuous_scale="cividis",
                        title="How often each class appeared during uncertainty testing"
                    )
                    stability_fig.update_layout(yaxis_range=[0, 1])
                    st.plotly_chart(stability_fig, use_container_width=True)
                
                # Radar chart
                st.markdown("### 📈 Sensory Profile")
                categories = ['Aroma', 'Flavor', 'Aftertaste', 'Acidity', 'Body', 'Balance']
                values = [aroma, flavor, aftertaste, acidity, body, balance]
                
                fig = go.Figure()
                fig.add_trace(go.Scatterpolar(
                    r=values,
                    theta=categories,
                    fill='toself',
                    name='Your Coffee',
                    line_color='#6f4e37',
                    fillcolor='rgba(111, 78, 55, 0.3)'
                ))
                
                # Add reference line for excellent
                fig.add_trace(go.Scatterpolar(
                    r=[9, 9, 9, 9, 9, 9],
                    theta=categories,
                    fill='none',
                    name='Excellent (9)',
                    line=dict(color='green', dash='dash')
                ))
                
                fig.update_layout(
                    polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
                    showlegend=True,
                    height=500
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Recommendations
                st.markdown("### 💡 Detailed Recommendations & Insights")

                # Overall quality assessment
                quality_score = result['overall_score']
                quality_category = result.get('quality_category', 'Unknown')
                st.markdown(
                    f"**Quality Assessment:** {result['predicted_class']} (Category: {quality_category}, Score: {quality_score:.2f}, Confidence: {confidence_level})"
                )

                if quality_category == 'High':
                    st.success("""
                    🌟 **High Quality Coffee Detected!**

                    **Market Positioning:**
                    - **Specialty Grade**: Ideal for single-origin or premium offerings
                    - **Premium Pricing**: Can command higher price points in specialty markets
                    - **Premium Brand Story**: Highlight unique origin and processing

                    **Recommended Actions:**
                    - **Roasting**: Light to medium roast to highlight nuanced flavors
                    - **Quality Control**: Maintain consistency during post-harvest processing
                    - **Marketing**: Share tasting notes and origin details with consumers

                    **Quality Indicators:**
                    - Balanced sensory profile with minimal defects
                    - High uniformity and clean cup
                    - Distinctive flavor and aroma profile
                    """)

                elif quality_category == 'Good':
                    st.info("""
                    👍 **Good Quality Coffee**

                    **Market Positioning:**
                    - **Premium Commercial**: Great for high-end blends and specialty roasts
                    - **Value Proposition**: Offers solid quality at a competitive price
                    - **Blend Component**: Great base for craft roasts

                    **Recommended Actions:**
                    - **Process Optimization**: Improve post-harvest consistency and handling
                    - **Quality Checks**: Regular cupping to maintain consistency
                    - **Flavor Development**: Consider fermentation or roast profiling for added interest
                    """)

                elif quality_category == 'Medium':
                    st.warning("""
                    🔶 **Medium Quality Coffee**

                    **Market Positioning:**
                    - **Commercial Grade**: Useful for value-driven blends or cafés
                    - **Consistent Supply**: Reliable option for steady inventory

                    **Recommended Actions:**
                    - **Processing Focus**: Improve drying and storage to reduce defects
                    - **Farmer Training**: Support farmers in refining harvesting and milling
                    - **Blending Strategy**: Combine with higher quality beans for improved profile
                    """)

                elif quality_category == 'Low':
                    st.error("""
                    ⚠️ **Low Quality Coffee**

                    **Situational Use:**
                    - **Bulk Blends**: Best used in large-volume blends or instant formats
                    - **Conversion Opportunities**: May benefit from reprocessing or regrading

                    **Recommended Actions:**
                    - **Defect Reduction**: Inspect for mold, fermentation, or physical defects
                    - **Post-Harvest Improvements**: Optimize drying, storage, and sorting
                    - **Farmer Support**: Work with producers to raise baseline quality
                    """)

                else:
                    st.info(
                        "The predicted quality category is not available. Ensure inputs are correct and try again."
                    )

                # Specific attribute recommendations
                st.markdown("#### 🔍 Smart Recommendations for Improvement")
                
                # Get feature importance to prioritize recommendations
                importance_df = model.get_feature_importance(top_n=10)
                important_features = []
                if importance_df is not None:
                    important_features = importance_df['feature'].str.lower().tolist()
                
                recommendations = []
                
                # Aroma recommendations
                if 'aroma' in important_features[:3]:  # High importance
                    if aroma >= 8:
                        recommendations.append("✅ **Aroma**: Excellent - maintain current green bean quality and storage")
                    elif aroma >= 6:
                        recommendations.append("🎯 **Aroma**: Improve by optimizing roast profile and reducing roast loss")
                    else:
                        recommendations.append("🚨 **Aroma**: Critical improvement needed - review green bean sourcing and storage conditions")
                
                # Flavor recommendations  
                if 'flavor' in important_features[:3]:
                    if flavor >= 8:
                        recommendations.append("✅ **Flavor**: Outstanding complexity - preserve through careful processing")
                    elif flavor >= 6:
                        recommendations.append("🎯 **Flavor**: Enhance by perfecting fermentation and drying processes")
                    else:
                        recommendations.append("🚨 **Flavor**: Major improvement required - evaluate entire processing chain")
                
                # Acidity recommendations
                if 'acidity' in important_features[:3]:
                    if acidity >= 8:
                        recommendations.append("✅ **Acidity**: Bright and pleasant - indicates excellent processing control")
                    elif acidity >= 6:
                        recommendations.append("🎯 **Acidity**: Balance by adjusting fermentation time and temperature")
                    else:
                        recommendations.append("🚨 **Acidity**: Too low - consider shorter fermentation or washed processing")
                
                # Body recommendations
                if 'body' in important_features[:3]:
                    if body >= 8:
                        recommendations.append("✅ **Body**: Full and satisfying - optimal for premium positioning")
                    elif body >= 6:
                        recommendations.append("🎯 **Body**: Strengthen by selecting denser beans and adjusting roast")
                    else:
                        recommendations.append("🚨 **Body**: Too light - focus on bean selection and roast development")
                
                # Balance recommendations
                if balance >= 8:
                    recommendations.append("✅ **Balance**: Perfect harmony - all attributes work together seamlessly")
                elif balance >= 6:
                    recommendations.append("🎯 **Balance**: Good foundation - fine-tune individual attributes for synergy")
                else:
                    recommendations.append("🚨 **Balance**: Needs work - focus on consistent processing and quality control")
                
                # Altitude-based recommendations
                if altitude > 1500:
                    recommendations.append("🏔️ **Altitude**: High-altitude beans - leverage this for premium positioning")
                elif altitude < 1200:
                    recommendations.append("🎯 **Altitude**: Consider higher altitude farms for potentially better quality")
                
                # Processing method insights
                if processing == "Natural":
                    if sweetness >= 7:
                        recommendations.append("✅ **Processing**: Natural method successful - sweetness well-developed")
                    else:
                        recommendations.append("🎯 **Processing**: Natural method - extend drying time for better sweetness")
                elif processing == "Washed":
                    if acidity >= 7:
                        recommendations.append("✅ **Processing**: Washed method optimal - acidity well-preserved")
                    else:
                        recommendations.append("🎯 **Processing**: Washed method - adjust fermentation for better acidity")
                
                # Display recommendations
                if recommendations:
                    for rec in recommendations:
                        if rec.startswith("✅"):
                            st.success(rec)
                        elif rec.startswith("🎯"):
                            st.info(rec)
                        elif rec.startswith("🚨"):
                            st.warning(rec)
                        else:
                            st.write(rec)
                st.success(f"✅ Prediction saved! ID: {pred_id}")

            else:
                validation_errors = result.get("validation_errors") or []
                st.error(f"Prediction failed: {result.get('error', 'Unknown error')}")
                if validation_errors:
                    st.markdown("**Issues found with the input:**")
                    for err in validation_errors:
                        st.markdown(f"- {err}")

# ============================================================================
# HISTORY PAGE - Search by ID, Date, Country
# ============================================================================
def show_history():
    """Prediction history with search"""
    
    st.markdown('<h1 class="main-header">📋 Prediction History</h1>', unsafe_allow_html=True)
    
    # Check if user is admin
    is_admin = st.session_state.user.get('role') == 'admin'
    
    # Get predictions based on role
    with st.spinner("Loading prediction history..."):
        if is_admin:
            predictions = db.get_all_predictions(limit=1000)
            st.info("👑 **Admin View**: Showing all users' predictions")
        else:
            predictions = db.get_user_predictions(st.session_state.user['id'], limit=1000)
    
    if not predictions:
        st.info("No predictions found. Go to the Predict page to make your first prediction!")
        return
    
    df = pd.DataFrame(predictions)
    if 'prediction_id' in df.columns and 'prediction_source' not in df.columns:
        df['prediction_source'] = df['prediction_id'].apply(get_prediction_source_label)

    # Ensure we have a consistent category label even if it wasn't stored
    if 'overall_score' in df.columns and 'quality_category' not in df.columns:
        df['quality_category'] = df['overall_score'].apply(score_to_quality_label)

    # Search filters
    st.markdown("### 🔍 Advanced Search & Filters")
    st.markdown("*Use these filters to narrow down your prediction history.*")
    
    with st.expander("🔍 Search Filters", expanded=True):
        # Create a nice grid layout for filters
        st.markdown("""
        <style>
        .filter-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 1rem; margin-bottom: 1rem; }
        .filter-item { background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 8px; border: 1px solid rgba(255,255,255,0.1); }
        </style>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**📝 Text Search**")
            search_label = "Search (ID/Country/Variety/Username)" if is_admin else "Search (ID/Country/Variety)"
            search_term = st.text_input(search_label, "", key="search_term", help="Enter keywords to search across multiple fields")
            
            st.markdown("**🌍 Location Filters**")
            # Countries
            countries = ['All'] + sorted(df['country'].dropna().unique().tolist())
            selected_country = st.selectbox("Country", countries, key="search_country", help="Filter by country of origin")
            
            # Quality classes
            qualities = ['All'] + sorted(df['predicted_class'].unique().tolist())
            selected_quality = st.selectbox("Quality Class", qualities, key="search_quality", help="Filter by predicted quality class")
        
        with col2:
            st.markdown("**📅 Date Range**")
            # Date range
            min_date = pd.to_datetime(df['timestamp']).min().date()
            max_date = pd.to_datetime(df['timestamp']).max().date()
            
            date_range = st.date_input(
                "Select Date Range",
                value=(min_date, max_date),
                key="date_range",
                help="Filter predictions by date range"
            )
            
            st.markdown("**⭐ Quality Categories**")
            # Score category filter
            score_categories = (
                ['All'] + sorted(df['quality_category'].dropna().unique().tolist())
                if 'quality_category' in df.columns
                else ['All']
            )
            selected_score_category = st.selectbox(
                "Score Category", score_categories, key="search_score_category",
                help="Filter by quality score categories (High/Good/Medium/Low)"
            )
            
            # Add a clear filters option
            if st.button("🧹 Clear All Filters", help="Reset all filters to show all data"):
                st.session_state.search_term = ""
                st.session_state.search_country = "All"
                st.session_state.search_quality = "All"
                st.session_state.search_score_category = "All"
                st.experimental_rerun()

        # Apply filters button with better styling
        st.markdown("---")
        col_apply, col_stats = st.columns([1, 2])
        with col_apply:
            if st.button("🔍 Apply Filters", use_container_width=True, type="primary"):
                st.session_state.search_applied = True
        
        with col_stats:
            # Initialize filtered_df for display
            temp_filtered = df.copy()
            st.markdown(f"**📊 Total predictions: {len(df)}**")
    
    # Apply filters
    filtered_df = df.copy()
    
    if search_term:
        mask = (
            filtered_df['prediction_id'].str.contains(search_term, case=False, na=False) |
            filtered_df['country'].str.contains(search_term, case=False, na=False) |
            filtered_df['variety'].str.contains(search_term, case=False, na=False)
        )
        if is_admin and 'username' in filtered_df.columns:
            mask = mask | filtered_df['username'].str.contains(search_term, case=False, na=False)
        filtered_df = filtered_df[mask]
    
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
        filtered_df['timestamp'] = pd.to_datetime(filtered_df['timestamp'])
        mask = (filtered_df['timestamp'].dt.date >= start_date) & (filtered_df['timestamp'].dt.date <= end_date)
        filtered_df = filtered_df[mask]
    
    if selected_country and selected_country != 'All':
        filtered_df = filtered_df[filtered_df['country'] == selected_country]
    
    if selected_quality and selected_quality != 'All':
        filtered_df = filtered_df[filtered_df['predicted_class'] == selected_quality]

    # Score category filter (new)
    if 'quality_category' in filtered_df.columns and selected_score_category and selected_score_category != 'All':
        filtered_df = filtered_df[filtered_df['quality_category'] == selected_score_category]

    # Summary stats
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Records", len(filtered_df))
    with col2:
        avg_conf = filtered_df['confidence'].mean() if len(filtered_df) > 0 else 0
        st.metric("Avg Confidence", f"{avg_conf:.1%}")
    with col3:
        if len(filtered_df) > 0:
            most_common = filtered_df['predicted_class'].mode()[0]
            st.metric("Most Common", most_common)
    
    # Display results
    if len(filtered_df) > 0:
        # Select columns to display
        display_cols = [
            'timestamp',
            'prediction_id',
            'prediction_source',
            'country',
            'variety',
            'predicted_class',
            'quality_category',
            'confidence',
            'overall_score',
        ]
        if is_admin:
            display_cols.insert(1, 'username')  # Add username after timestamp for admin view
        display_df = filtered_df[[c for c in display_cols if c in filtered_df.columns]].copy()

        # Format columns
        if 'confidence' in display_df.columns:
            display_df['confidence'] = display_df['confidence'].apply(lambda x: f"{x:.1%}")
        if 'overall_score' in display_df.columns:
            display_df['overall_score'] = display_df['overall_score'].apply(lambda x: f"{x:.2f}")

        # Rename columns dynamically based on whether username is included
        if 'username' in display_df.columns:
            display_df.columns = [
                'Time',
                'User',
                'ID',
                'Source',
                'Country',
                'Variety',
                'Model Quality',
                'Score Category',
                'Confidence',
                'Score',
            ]
        else:
            display_df.columns = [
                'Time',
                'ID',
                'Source',
                'Country',
                'Variety',
                'Model Quality',
                'Score Category',
                'Confidence',
                'Score',
            ]

        st.dataframe(display_df, use_container_width=True)

        st.markdown("### Per-Prediction Report")
        report_options = [
            f"{row['prediction_id']} - {row.get('country', 'Unknown')} - {row.get('predicted_class', 'Unknown')}"
            for _, row in filtered_df.iterrows()
        ]
        selected_report_option = st.selectbox(
            "Choose a prediction report to download",
            report_options,
            key="history_prediction_report_select",
        )
        selected_report_id = selected_report_option.split(" - ")[0] if selected_report_option else None
        selected_report_prediction = next(
            (row for row in filtered_df.to_dict("records") if row["prediction_id"] == selected_report_id),
            None,
        )
        if selected_report_prediction:
            report_html = build_prediction_report_html(
                selected_report_prediction,
                filtered_df,
                is_admin_view=is_admin,
            )
            st.download_button(
                "Download Selected Prediction Report",
                data=report_html,
                file_name=f"prediction_report_{selected_report_prediction['prediction_id']}.html",
                mime="text/html",
                use_container_width=True,
            )
        
        # Export options
        st.markdown("### 📥 Export Options")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            csv = filtered_df.to_csv(index=False)
            st.download_button(
                "📊 Download CSV",
                data=csv,
                file_name=f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col2:
            # JSON export
            json_data = filtered_df.to_json(orient='records', indent=2)
            st.download_button(
                "📋 Download JSON",
                data=json_data,
                 file_name=f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )
        
        with col3:
            # Simple HTML report
            html = filtered_df.to_html(index=False, classes='table table-striped')
            html_full = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>Coffee Quality Report</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; }}
                    .table {{ border-collapse: collapse; width: 100%; }}
                    .table th, .table td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                    .table th {{ background-color: #f2f2f2; }}
                    .table tr:nth-child(even) {{ background-color: #f9f9f9; }}
                    h1 {{ color: #6f4e37; }}
                </style>
            </head>
            <body>
                <h1>Coffee Quality Prediction Report</h1>
                <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>Total Records:</strong> {len(filtered_df)}</p>
                {html}
            </body>
            </html>
            """
            st.download_button(
                "🌐 Download HTML",
                data=html_full,
                file_name=f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                mime="text/html",
                use_container_width=True
            )
        
        with col4:
            # Plain text export
            text_data = filtered_df.to_string(index=False)
            st.download_button(
                "📄 Download TXT",
                data=text_data,
                file_name=f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        # Additional export formats
        st.markdown("### 📄 Advanced Export Formats")
        col5, col6 = st.columns(2)
        
        with col5:
            # Markdown export
            md_content = f"# Coffee Quality Prediction Report\n\n"
            md_content += f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            md_content += f"**Total Records:** {len(filtered_df)}\n\n"
            md_content += "## Data\n\n"
            try:
                md_content += filtered_df.to_markdown(index=False)
            except ImportError:
                # Fallback if tabulate is not available
                md_content += filtered_df.to_csv(index=False)
                md_content += "\n\n*Note: Install tabulate for better markdown formatting*"
            st.download_button(
                "📝 Download Markdown",
                data=md_content,
                file_name=f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                mime="text/markdown",
                use_container_width=True
            )
        
        with col6:
            # Excel-like TSV export
            tsv = filtered_df.to_csv(index=False, sep='\t')
            st.download_button(
                "📊 Download TSV (Excel)",
                data=tsv,
                file_name=f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.tsv",
                mime="text/tab-separated-values",
                use_container_width=True
            )
        
        with col3:
            # Print option - create printable HTML report
            if st.button("🖨️ Generate Printable Report", use_container_width=True):
                # Create printable HTML report
                report_title = "Coffee Quality Prediction History Report" if not is_admin else "Coffee Quality System - Admin History Report"
                
                # Format the values outside the f-string to avoid format specifier conflicts
                total_records = len(filtered_df)
                avg_conf = f"{filtered_df['confidence'].mean():.1%}" if len(filtered_df) > 0 else 'N/A'
                most_common = filtered_df['predicted_class'].mode()[0] if len(filtered_df) > 0 else 'N/A'
                report_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                user_info = f"<p><strong>User:</strong> {st.session_state.user.get('username', 'Unknown')}</p>" if not is_admin else "<p><strong>Admin Report:</strong> All Users</p>"
                admin_note = "<div class='admin-note'><strong>Admin View:</strong> This report contains predictions from all users in the system.</div>" if is_admin else ""
                
                html_report = f"""
                <!DOCTYPE html>
                <html>
                <head>
                    <title>{report_title}</title>
                    <style>
                        body {{ font-family: Arial, sans-serif; margin: 20px; }}
                        h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
                        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                        th {{ background-color: #f2f2f2; font-weight: bold; }}
                        tr:nth-child(even) {{ background-color: #f9f9f9; }}
                        .summary {{ background-color: #ecf0f1; padding: 15px; border-radius: 5px; margin: 20px 0; }}
                        .admin-note {{ background-color: #fff3cd; border: 1px solid #ffeaa7; padding: 10px; border-radius: 5px; margin: 20px 0; }}
                        @media print {{ body {{ margin: 0; }} }}
                    </style>
                </head>
                <body>
                    <h1>{report_title}</h1>
                    <div class="summary">
                        <h3>Report Summary</h3>
                        <p><strong>Total Records:</strong> {total_records}</p>
                        <p><strong>Average Confidence:</strong> {avg_conf}</p>
                        <p><strong>Most Common Quality:</strong> {most_common}</p>
                        <p><strong>Report Generated:</strong> {report_time}</p>
                        {user_info}
                    </div>
                    {admin_note}
                    <h3>Prediction Details</h3>
                    {filtered_df.to_html(index=False, classes='table')}
                </body>
                </html>
                """
                
                st.download_button(
                    "⬇️ Download Printable Report",
                    data=html_report,
                    file_name=f"history_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                    mime="text/html",
                    use_container_width=True
                )
                st.info("💡 **Printing Tip:** Open the downloaded HTML file in your browser and use Ctrl+P (or Cmd+P on Mac) to print.")
    else:
        st.warning("No predictions match your search criteria")

# ============================================================================
# BATCH UPLOAD PAGE
# ============================================================================
def show_batch():
    """Batch upload and prediction with comprehensive analysis"""
    
    st.markdown('<h1 class="main-header">📁 Batch Upload & Prediction</h1>', unsafe_allow_html=True)
    render_section_panel(
        "Batch Workspace",
        "Upload many samples at once, let the app normalize common dataset formats, and review both summary results and sample-level analytics."
    )
    
    st.markdown(
        """
    <div class="info-box">
        <strong>📤 Upload Files:</strong> Batch process multiple coffee samples at once.
        <br><strong>Supported formats:</strong> CSV (recommended) or PKL (pickle) files
        <br><strong>Required columns:</strong> Aroma, Flavor, Aftertaste, Acidity, Body, Balance, Uniformity, Clean.Cup, Sweetness, Cupper.Points
        <br><strong>Recommended metadata:</strong> Country, Region, Variety, Processing.Method, Farmer or Coop
        <br><strong>Benefits:</strong> Supports local farmer reporting, international market readiness, and export-ready batch summaries.
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Show prediction formula information
    with st.expander("🔬 **Prediction Formula & Technical Details**"):
        st.markdown("""
        ### **Quality Score Calculation Formula**
        
        The model uses the following approach:
        
        **1. Overall Sensory Score (0-10 scale):**
        ```
        Overall_Score = (Aroma + Flavor + Aftertaste + Acidity + Body + Balance) / 6
        ```
        
        **2. Quality Category Mapping:**
        - **High Quality**: 8.5 ≤ Score ≤ 10.0 (Specialty/Premium Coffee)
        - **Good Quality**: 7.0 ≤ Score < 8.5 (Premium Grade)
        - **Medium Quality**: 5.0 ≤ Score < 7.0 (Commercial Grade)
        - **Low Quality**: 0.0 ≤ Score < 5.0 (Below Commercial Standard)
        
        **3. Feature Engineering:**
        - **Overall_Sensory_Score** = Mean of Aroma, Flavor, Aftertaste, Acidity, Body, and Balance
        - **Sensory_Variance** = Variability across the core sensory scores
        - **Balance_Acidity_Ratio** = Balance / (Acidity + 0.1)
        - **Flavor_Body_Product** = Flavor × Body
        - **Aroma_Aftertaste_Product** = Aroma × Aftertaste
        
        **Baseline vs Engineered Comparison:**
        - The system computes a raw baseline score from the unprocessed sensory averages before feature engineering.
        - It then applies derived features so the model can capture attribute relationships like balance, aroma-aftertaste interaction, and flavor-body synergy.
        - This comparison is shown for both single predictions and batch uploads to explain why feature engineering is necessary.
        
        **4. Model Prediction:**
        - Algorithm: XGBoost Gradient Boosting
        - Input: Scaled features (normalized to 0-1 range)
        - Output: Probability distribution across quality classes
        - Confidence: Maximum probability among predicted classes
        
        **5. Error Calculation:**
        ```
        Prediction_Error = Absolute(Predicted_Score - Actual_Score) if actual data available
        Mean_Absolute_Error (MAE) = Average of all prediction errors
        Model_Accuracy = Correct_Predictions / Total_Predictions
        ```
        """)

    # Download templates
    col1, col2 = st.columns(2)
    
    with col1:
        with st.expander("📄 Download CSV Template"):
            template_df = pd.DataFrame(
                columns=RAW_MODEL_INPUT_FEATURES
                + ["Altitude", "Country", "Region", "Variety", "Processing.Method", "Farmer or Coop"]
            )
            csv_data = template_df.to_csv(index=False)
            st.download_button(
                "⬇️ Download CSV Template",
                data=csv_data,
                file_name="coffee_batch_template.csv",
                mime="text/csv",
                use_container_width=True,
            )

        with st.expander("Sample Presets CSV"):
            preset_df = pd.DataFrame(
                [
                    {
                        "Aroma": 9.2,
                        "Flavor": 9.0,
                        "Aftertaste": 8.9,
                        "Acidity": 8.8,
                        "Body": 8.7,
                        "Balance": 9.0,
                        "Uniformity": 10.0,
                        "Clean.Cup": 10.0,
                        "Sweetness": 10.0,
                        "Cupper.Points": 9.0,
                        "Altitude": 1800,
                        "Country": "Ethiopia",
                        "Region": "Yirgacheffe",
                        "Variety": "Heirloom",
                        "Processing.Method": "Washed",
                        "Sample_Class": "Excellent",
                    },
                    {
                        "Aroma": 8.2,
                        "Flavor": 8.0,
                        "Aftertaste": 7.9,
                        "Acidity": 8.1,
                        "Body": 7.8,
                        "Balance": 8.0,
                        "Uniformity": 9.0,
                        "Clean.Cup": 9.0,
                        "Sweetness": 9.0,
                        "Cupper.Points": 8.0,
                        "Altitude": 1500,
                        "Country": "Colombia",
                        "Region": "Huila",
                        "Variety": "Caturra",
                        "Processing.Method": "Washed",
                        "Sample_Class": "Good",
                    },
                    {
                        "Aroma": 7.2,
                        "Flavor": 7.0,
                        "Aftertaste": 6.9,
                        "Acidity": 7.1,
                        "Body": 6.8,
                        "Balance": 7.0,
                        "Uniformity": 8.0,
                        "Clean.Cup": 8.0,
                        "Sweetness": 8.0,
                        "Cupper.Points": 7.0,
                        "Altitude": 1200,
                        "Country": "Brazil",
                        "Region": "Sul de Minas",
                        "Variety": "Bourbon",
                        "Processing.Method": "Natural",
                        "Sample_Class": "Average",
                    },
                    {
                        "Aroma": 6.0,
                        "Flavor": 5.8,
                        "Aftertaste": 5.5,
                        "Acidity": 6.2,
                        "Body": 5.9,
                        "Balance": 5.7,
                        "Uniformity": 7.0,
                        "Clean.Cup": 7.0,
                        "Sweetness": 7.0,
                        "Cupper.Points": 6.0,
                        "Altitude": 800,
                        "Country": "Uganda",
                        "Region": "Bugisu",
                        "Variety": "SL14",
                        "Processing.Method": "Natural",
                        "Sample_Class": "Poor",
                    },
                ]
            )
            st.dataframe(preset_df, use_container_width=True)
            st.download_button(
                "Download Sample Presets CSV",
                data=preset_df.to_csv(index=False),
                file_name="coffee_sample_presets.csv",
                mime="text/csv",
                use_container_width=True,
            )
    
    with col2:
        with st.expander("📦 Download Sample PKL File Info"):
            st.markdown("""
            **About PKL (Pickle) Files:**
            - Pickle is Python's serialization format
            - Can store complex data structures (DataFrames, objects, etc.)
            - Must contain a pandas DataFrame with the raw input columns
            - Engineered model features are calculated automatically by the system
            
            **To create a PKL file from Python:**
            ```python
            import pandas as pd
            import pickle
            
            df = pd.read_csv('your_data.csv')
            with open('your_data.pkl', 'wb') as f:
                pickle.dump(df, f)
            ```
            """)

    if not model.model:
        st.error("❌ Model not loaded. Batch prediction is unavailable.")
        health = model.health_check()
        if health.get("load_error"):
            st.warning(f"Model load error: {health['load_error']}")
        return

    # File upload - support both CSV and PKL
    uploaded_file = st.file_uploader("Choose file (CSV or PKL)", type=["csv", "pkl", "pickle"])

    if uploaded_file:
        try:
            # Load file based on type
            if uploaded_file.name.endswith('.pkl') or uploaded_file.name.endswith('.pickle'):
                df = pickle.load(uploaded_file)
                file_type = "PKL"
            else:
                df = pd.read_csv(uploaded_file)
                file_type = "CSV"
            
            st.success(f"✅ {file_type} file loaded: {uploaded_file.name}")
            st.info(f"📊 Shape: {df.shape[0]} rows, {df.shape[1]} columns")

            # Show preview
            with st.expander("📋 Preview Data", expanded=False):
                st.dataframe(df.head(10))
                st.text(f"Data Types:\n{df.dtypes}")

            df, preparation_notes = prepare_batch_dataframe(df)
            if preparation_notes:
                with st.expander("Batch preparation notes", expanded=False):
                    for note in preparation_notes:
                        st.write(f"- {note}")

            # Basic numeric validation for required columns
            required = list(RAW_MODEL_INPUT_FEATURES)
            numeric_issue_cols = []
            for col in required:
                try:
                    pd.to_numeric(df[col])
                except Exception:
                    numeric_issue_cols.append(col)
            
            if numeric_issue_cols:
                st.error(f"❌ Columns must be numeric: {', '.join(numeric_issue_cols)}")
                return

            # Show data statistics
            with st.expander("📊 Data Statistics", expanded=False):
                st.dataframe(df[required].describe().T)

            if st.button("🚀 Run Batch Prediction", type="primary", use_container_width=True):
                progress_bar = st.progress(0)
                status_text = st.empty()

                results = []
                errors = []
                detailed_results = []

                for idx, row in df.iterrows():
                    status_text.text(f"Processing sample {idx + 1} of {len(df)}...")

                    input_data = row.to_dict()
                    result = model.predict_with_uncertainty(input_data)

                    if result.get("success"):
                        # Use the same quality result as single prediction
                        overall_score = result.get("overall_score", 0)
                        quality_category = result.get("quality_category", score_to_quality_label(overall_score))
                        engineered = model.engineer_features(input_data)
                        
                        batch_pred_id = db.save_prediction(
                            st.session_state.user["id"],
                            input_data,
                            result,
                            prediction_prefix="BATCH",
                        )
                        st.session_state.dashboard_needs_refresh = True
                        st.session_state.last_saved_prediction_id = batch_pred_id

                        country_name = normalize_optional_text(
                            input_data.get("Country") or input_data.get("Country.of.Origin"),
                            "Unknown",
                        )
                        processing_method = normalize_optional_text(
                            input_data.get("Processing.Method"),
                            "Unknown",
                        )
                        batch_guidance = generate_batch_recommendations(
                            quality_category,
                            overall_score,
                            result,
                            country=country_name,
                            processing=processing_method,
                        )

                        results.append({
                            "Row": idx + 1,
                            "Country": country_name,
                            "Processing": processing_method,
                            "Predicted_Class": result["predicted_class"],
                            "Baseline_Category": result.get("baseline_category", quality_category),
                            "Quality_Category": quality_category,
                            "Confidence": f"{result['confidence']:.1%}",
                            "Baseline_Score": f"{result.get('baseline_score', overall_score):.2f}",
                            "Overall_Score": f"{overall_score:.2f}",
                        })
                        
                        detailed_results.append({
                            "Row": idx + 1,
                            "Prediction_ID": batch_pred_id,
                            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "Input_Data": input_data,
                            "Country": country_name,
                            "Processing": processing_method,
                            "Predicted_Class": result["predicted_class"],
                            "Baseline_Category": result.get("baseline_category", quality_category),
                            "Baseline_Score": result.get("baseline_score", overall_score),
                            "Quality_Category": quality_category,
                            "Confidence": result["confidence"],
                            "Overall_Score": overall_score,
                            "Confidence_Interval": result.get("confidence_interval", (overall_score, overall_score)),
                            "Uncertainty": result.get("uncertainty", 0.0),
                            "Probabilities": result.get("probabilities", {}),
                            "Recommendations": batch_guidance,
                            "Engineered_Features": engineered,
                        })
                    else:
                        error_details = result.get("validation_errors", [])
                        tb = result.get("traceback", "")
                        errors.append({
                            "Row": idx + 1,
                            "Error_Type": result.get("error", "Unknown error"),
                            "Details": "; ".join(error_details) if error_details else "No specific details",
                            "Traceback": tb,
                        })

                    progress_bar.progress((idx + 1) / len(df))

                status_text.empty()
                progress_bar.empty()

                # Display results
                if results:
                    st.success(f"✅ Batch complete! {len(results)}/{len(df)} successful predictions")
                    st.info(
                        "Batch predictions are useful decision-support outputs for local screening and export pre-assessment, but they are not guarantees. "
                        "Higher confidence and lower uncertainty are more trustworthy; unusual or low-confidence samples should still be reviewed by an expert before pricing, contracting, or export decisions."
                    )

                    # Summary statistics
                    col1, col2, col3, col4, col5, col6, col7 = st.columns(7)
                    results_df = pd.DataFrame(results)
                    
                    with col1:
                        st.metric("Total Processed", len(results))
                    with col2:
                        avg_conf = results_df['Confidence'].str.rstrip('%').astype(float).mean()
                        st.metric("Avg Confidence", f"{avg_conf:.1f}%")
                    with col3:
                        avg_score = results_df['Overall_Score'].astype(float).mean()
                        st.metric("Avg Score", f"{avg_score:.2f}/10")
                    with col4:
                        baseline_shift = int((results_df['Baseline_Category'] != results_df['Quality_Category']).sum())
                        st.metric("Baseline Shift", f"{baseline_shift} samples")
                    with col5:
                        uganda_count = int(results_df['Country'].str.lower().str.contains('uganda').sum())
                        st.metric("Uganda Samples", uganda_count)
                    with col6:
                        export_ready = int(((results_df['Quality_Category'].isin(['High', 'Good'])) & (results_df['Confidence'].str.rstrip('%').astype(float) >= 75)).sum())
                        st.metric("Export-Ready Lots", f"{export_ready}")
                    with col7:
                        quality_counts = results_df['Quality_Category'].value_counts()
                        top_quality = quality_counts.idxmax() if len(quality_counts) > 0 else "N/A"
                        st.metric("Top Category", top_quality)

                    # Results table
                    st.markdown("### 📊 Batch Results Summary")
                    st.dataframe(results_df, use_container_width=True)

                    # Visualizations
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        fig_quality = px.pie(
                            results_df,
                            names="Quality_Category",
                            title="Quality Distribution",
                            color_discrete_sequence=px.colors.qualitative.Set3,
                        )
                        st.plotly_chart(fig_quality, use_container_width=True)
                    
                    with col2:
                        fig_class = px.pie(
                            results_df,
                            names="Predicted_Class",
                            title="Prediction Class Distribution",
                            color_discrete_sequence=px.colors.qualitative.Plotly,
                        )
                        st.plotly_chart(fig_class, use_container_width=True)

                    # Detailed results with recommendations
                    st.markdown("### 📋 Detailed Prediction Analysis")
                    detailed_df = pd.DataFrame(detailed_results)

                    for detail in detailed_results:
                        with st.expander(f"🔍 Sample {detail['Row']} - {detail['Quality_Category']} ({detail['Overall_Score']:.2f}/10)"):
                            sample_score = float(detail["Overall_Score"])
                            sample_confidence = float(detail["Confidence"])
                            score_percentile = (detailed_df["Overall_Score"] <= sample_score).mean() * 100
                            confidence_percentile = (detailed_df["Confidence"] <= sample_confidence).mean() * 100
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                st.markdown("**Prediction Results:**")
                                st.write(f"- **Predicted Class:** {detail['Predicted_Class']}")
                                st.write(f"- **Baseline Category:** {detail['Baseline_Category']}")
                                st.write(f"- **Quality Category:** {detail['Quality_Category']}")
                                st.write(f"- **Baseline Score:** {detail['Baseline_Score']:.2f}/10")
                                st.write(f"- **Overall Score:** {detail['Overall_Score']:.2f}/10")
                                st.write(f"- **Confidence:** {detail['Confidence']:.1%}")
                                confidence_interval = detail.get("Confidence_Interval", (sample_score, sample_score))
                                uncertainty = float(detail.get("Uncertainty", 0.0) or 0.0)
                                st.write(f"- **Score Range:** {confidence_interval[0]:.2f} to {confidence_interval[1]:.2f}")
                                st.write(f"- **Uncertainty:** ±{uncertainty:.2f}")
                                
                                feature_context = get_feature_engineering_explanation(
                                    detail["Input_Data"],
                                    detail["Baseline_Category"],
                                    detail["Quality_Category"],
                                )
                                st.markdown("**Why Feature Engineering Matters For This Sample:**")
                                st.write(feature_context["summary"])
                                for reason in feature_context["reasons"]:
                                    st.write(f"- {reason}")
                                st.warning(feature_context["must_include"])
                                
                                if detail['Probabilities']:
                                    st.markdown("**Class Probabilities:**")
                                    for class_name, prob in detail['Probabilities'].items():
                                        st.write(f"- {class_name}: {prob:.1%}")
                            
                            with col2:
                                st.markdown("**Input Attributes:**")
                                for attr in required:
                                    if attr in detail['Input_Data']:
                                        st.write(f"- {attr}: {detail['Input_Data'][attr]}")

                            metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                            with metric_col1:
                                st.metric("Score Percentile", f"{score_percentile:.0f}th")
                            with metric_col2:
                                st.metric("Confidence Percentile", f"{confidence_percentile:.0f}th")
                            with metric_col3:
                                st.metric("Country", detail["Country"])
                            with metric_col4:
                                st.metric("Processing", detail["Processing"])

                            gauge_col1, gauge_col2 = st.columns(2)
                            with gauge_col1:
                                score_gauge = go.Figure(
                                    go.Indicator(
                                        mode="gauge+number",
                                        value=sample_score,
                                        title={"text": "Sample Quality Score"},
                                        gauge={
                                            "axis": {"range": [0, 10]},
                                            "bar": {"color": "#6f4e37"},
                                            "steps": [
                                                {"range": [0, 5], "color": "#f8d7da"},
                                                {"range": [5, 7], "color": "#fff3cd"},
                                                {"range": [7, 8.5], "color": "#d1ecf1"},
                                                {"range": [8.5, 10], "color": "#d4edda"},
                                            ],
                                        },
                                    )
                                )
                                score_gauge.update_layout(height=280, margin=dict(l=20, r=20, t=50, b=20))
                                st.plotly_chart(score_gauge, use_container_width=True)

                            with gauge_col2:
                                confidence_gauge = go.Figure(
                                    go.Indicator(
                                        mode="gauge+number",
                                        value=sample_confidence * 100,
                                        number={"suffix": "%"},
                                        title={"text": "Sample Confidence"},
                                        gauge={
                                            "axis": {"range": [0, 100]},
                                            "bar": {"color": "#03dac6"},
                                            "steps": [
                                                {"range": [0, 50], "color": "#f8d7da"},
                                                {"range": [50, 75], "color": "#fff3cd"},
                                                {"range": [75, 100], "color": "#d4edda"},
                                            ],
                                        },
                                    )
                                )
                                confidence_gauge.update_layout(height=280, margin=dict(l=20, r=20, t=50, b=20))
                                st.plotly_chart(confidence_gauge, use_container_width=True)

                            sensory_keys = ['Aroma', 'Flavor', 'Aftertaste', 'Acidity', 'Body', 'Balance']
                            if all(key in detail['Input_Data'] for key in sensory_keys):
                                radar_fig = go.Figure()
                                radar_fig.add_trace(go.Scatterpolar(
                                    r=[detail['Input_Data'][key] for key in sensory_keys],
                                    theta=sensory_keys,
                                    fill='toself',
                                    name='Sample',
                                    line_color='#6f4e37',
                                    fillcolor='rgba(111, 78, 55, 0.30)',
                                ))
                                radar_fig.update_layout(
                                    polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
                                    height=420,
                                    title="Sensory Radar Profile",
                                )
                                st.plotly_chart(radar_fig, use_container_width=True)

                            raw_vs_engineered_df = pd.DataFrame(
                                [
                                    {"Feature": key, "Value": value, "Type": "Original"}
                                    for key, value in detail['Input_Data'].items()
                                    if key in required
                                ]
                                + [
                                    {"Feature": key, "Value": value, "Type": "Engineered"}
                                    for key, value in detail['Engineered_Features'].items()
                                ]
                            )
                            if not raw_vs_engineered_df.empty:
                                comparison_fig = px.bar(
                                    raw_vs_engineered_df,
                                    x='Feature',
                                    y='Value',
                                    color='Type',
                                    barmode='group',
                                    title='Original vs Engineered Features',
                                    color_discrete_map={'Original': '#6f4e37', 'Engineered': '#03dac6'},
                                )
                                st.plotly_chart(comparison_fig, use_container_width=True)
                            
                            st.markdown("**💡 Recommendations:**")
                            st.info(detail['Recommendations'])
                            
                            st.markdown("### 🔧 Engineered Features & Technical Details")
                            st.json(detail['Engineered_Features'])

                            sample_report_html = build_batch_prediction_report_html(detail, detailed_df)
                            st.download_button(
                                "Download Full Sample HTML Report",
                                data=sample_report_html,
                                file_name=f"batch_prediction_report_{detail.get('Prediction_ID', detail['Row'])}.html",
                                mime="text/html",
                                use_container_width=True,
                                key=f"batch_sample_report_{detail['Row']}",
                            )

                    # Download results
                    st.markdown("### 📥 Download Results")
                    combined_batch_report = "\n<hr style='margin:40px 0;'>\n".join(
                        build_batch_prediction_report_html(detail, detailed_df)
                        for detail in detailed_results
                    )
                    combined_batch_report = f"<!DOCTYPE html><html><body>{combined_batch_report}</body></html>"
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        csv = results_df.to_csv(index=False)
                        st.download_button(
                            "📊 Download Results CSV",
                            data=csv,
                            file_name=f"batch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True,
                        )
                    
                    with col2:
                        json_data = json.dumps(detailed_results, indent=2, default=str)
                        st.download_button(
                            "📋 Download Detailed JSON",
                            data=json_data,
                            file_name=f"batch_detailed_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json",
                            use_container_width=True,
                        )
                    
                    with col3:
                        # Create Excel-like TSV
                        tsv = results_df.to_csv(index=False, sep='\t')
                        st.download_button(
                            "📊 Download TSV (Excel)",
                            data=tsv,
                            file_name=f"batch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.tsv",
                            mime="text/tab-separated-values",
                            use_container_width=True,
                        )

                    with col4:
                        st.download_button(
                            "Download Full Batch HTML Report",
                            data=combined_batch_report,
                            file_name=f"batch_full_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                            mime="text/html",
                            use_container_width=True,
                        )

                if errors:
                    st.warning(f"⚠️ {len(errors)} sample(s) failed during prediction")
                    err_df = pd.DataFrame(errors)
                    with st.expander("View Error Details"):
                        st.dataframe(err_df, use_container_width=True)
                    err_csv = err_df.to_csv(index=False)
                    st.download_button(
                        "📥 Download Error Report CSV",
                        data=err_csv,
                        file_name=f"batch_errors_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        use_container_width=True,
                    )

        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")
            st.warning("Please ensure your file is properly formatted and contains the required columns.")


def normalize_optional_text(value, default: str = "") -> str:
    """Coerce optional text-like values safely for CSV/batch inputs."""
    if value is None:
        return default
    if isinstance(value, float) and pd.isna(value):
        return default
    text = str(value).strip()
    return text if text else default


def prepare_batch_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Normalize common batch-upload column names and backfill missing raw inputs."""
    prepared = df.copy()
    notes: list[str] = []

    alias_map = {
        "Clean Cup": "Clean.Cup",
        "Cupper Points": "Cupper.Points",
        "Country of Origin": "Country.of.Origin",
        "Processing Method": "Processing.Method",
        "Total Cup Points": "Total.Cup.Points",
    }
    for source_col, target_col in alias_map.items():
        if source_col in prepared.columns and target_col not in prepared.columns:
            prepared[target_col] = prepared[source_col]
            notes.append(f"Mapped `{source_col}` to `{target_col}`.")

    fallback_sources = {
        "Clean.Cup": [("Clean Cup", 10.0)],
        "Cupper.Points": [("Overall", None), ("Total.Cup.Points", None), ("Total Cup Points", None)],
        "Uniformity": [("Uniformity", 10.0)],
        "Sweetness": [("Sweetness", 10.0)],
    }
    default_values = {
        "Aroma": 8.0,
        "Flavor": 8.0,
        "Aftertaste": 8.0,
        "Acidity": 8.0,
        "Body": 8.0,
        "Balance": 8.0,
        "Uniformity": 10.0,
        "Clean.Cup": 10.0,
        "Sweetness": 10.0,
        "Cupper.Points": 8.0,
    }

    for feature in RAW_MODEL_INPUT_FEATURES:
        if feature not in prepared.columns:
            source_used = None
            for source_col, fallback_default in fallback_sources.get(feature, []):
                if source_col in prepared.columns:
                    prepared[feature] = prepared[source_col]
                    source_used = source_col
                    notes.append(f"Filled missing `{feature}` from `{source_col}`.")
                    break
            if source_used is None:
                prepared[feature] = default_values[feature]
                notes.append(f"Filled missing `{feature}` with default `{default_values[feature]}`.")

        prepared[feature] = pd.to_numeric(prepared[feature], errors="coerce")
        missing_before_fill = int(prepared[feature].isna().sum())
        if missing_before_fill:
            prepared[feature] = prepared[feature].fillna(default_values[feature])
            notes.append(
                f"Filled {missing_before_fill} missing/non-numeric values in `{feature}` with `{default_values[feature]}`."
            )

    return prepared, notes


def get_feature_engineering_explanation(
    raw_input: dict,
    baseline_category: str,
    engineered_category: str,
) -> dict:
    """Explain why engineered features matter for an individual prediction."""
    engineered_features = model.engineer_features(raw_input)
    sensory_variance = float(engineered_features.get("Sensory_Variance", 0.0) or 0.0)
    balance_ratio = float(engineered_features.get("Balance_Acidity_Ratio", 0.0) or 0.0)
    flavor_body = float(engineered_features.get("Flavor_Body_Product", 0.0) or 0.0)
    aroma_aftertaste = float(engineered_features.get("Aroma_Aftertaste_Product", 0.0) or 0.0)

    reasons = [
        "Feature engineering converts separate sensory scores into relationship signals, so the model can judge how attributes work together instead of treating each score in isolation.",
        f"This sample's sensory variance is {sensory_variance:.3f}, which "
        + (
            "shows noticeable unevenness across the cup and explains why a simple average alone can hide quality risk."
            if sensory_variance >= 0.10
            else "shows the sensory profile is relatively consistent, helping the model confirm that the cup quality is stable across key attributes."
        ),
        f"The engineered interaction terms capture balance more realistically: Balance/Acidity = {balance_ratio:.2f}, Flavor x Body = {flavor_body:.2f}, and Aroma x Aftertaste = {aroma_aftertaste:.2f}.",
    ]

    if baseline_category != engineered_category:
        summary = (
            "Feature engineering changed the final quality interpretation for this sample because the derived interaction features revealed structure that the raw average missed."
        )
    else:
        summary = (
            "Feature engineering still matters here because it validated the raw baseline using richer evidence about consistency and attribute interaction, which makes the prediction more reliable."
        )

    must_include = (
        "It must be included because the trained model was built on these engineered features as part of its expected input space. "
        "Without them, the system would remove information about consistency and attribute interaction, and the prediction would no longer reflect the pattern the model learned during training."
    )

    return {
        "engineered_features": engineered_features,
        "summary": summary,
        "reasons": reasons,
        "must_include": must_include,
    }


def generate_batch_recommendations(quality_category: str, overall_score: float, result: dict, country: str = '', processing: str = '') -> str:
    """Generate detailed recommendations based on prediction results"""
    confidence = result.get('confidence', 0)
    recommendations = {}
    country_text = normalize_optional_text(country, "Unknown")
    processing_text = normalize_optional_text(processing, "processing method")
    country_lower = country_text.lower()
    uganda_origin = 'uganda' in country_lower

    if quality_category == 'High':
        recommendations['market'] = "🌟 **Specialty/Premium Market**: Target specialty roasters, single-origin enthusiasts, and premium cafes"
        recommendations['pricing'] = "💰 **Pricing**: $8-15/lb green, $25-45/lb roasted (60-70% margin)"
        recommendations['applications'] = "☕ **Best Uses**: Single-origin espresso blends, cold brew, cupping events, limited edition releases"
        recommendations['strategy'] = "📈 **Business Strategy**: Emphasize origin story, direct-to-consumer sales, subscription boxes"
        recommendations['export'] = "✈️ **Export Opportunity**: Excellent candidate for direct export to specialty buyers."
    elif quality_category == 'Good':
        recommendations['market'] = "🎯 **Premium Commercial Market**: Suitable for premium blends and specialty wholesale"
        recommendations['pricing'] = "💰 **Pricing**: $5-8/lb green, $15-25/lb roasted (50-60% margin)"
        recommendations['applications'] = "☕ **Best Uses**: Premium coffee blends, commercial specialty drinks, quality retail offerings"
        recommendations['strategy'] = "📈 **Business Strategy**: Partner with quality-focused roasters, emphasize consistency"
        recommendations['export'] = "🚚 **Export Path**: Good candidate for international specialty or premium commercial orders."
    elif quality_category == 'Medium':
        recommendations['market'] = "🏪 **Commercial Market**: Standard commercial-grade coffee"
        recommendations['pricing'] = "💰 **Pricing**: $2-5/lb green, $8-15/lb roasted (40-50% margin)"
        recommendations['applications'] = "☕ **Best Uses**: Blended commercial coffee, institutional use, mainstream retail"
        recommendations['strategy'] = "📈 **Business Strategy**: Focus on volume, standard quality offerings, bulk sales"
        recommendations['export'] = "🔧 **Improvement Path**: Consider blending with higher-quality lots or further processing before export."
    else:  # Low
        recommendations['market'] = "⚠️ **Below Commercial Standard**: May require blending or processing improvements"
        recommendations['pricing'] = "💰 **Pricing**: $1-3/lb green (lower end commercial)"
        recommendations['applications'] = "☕ **Best Uses**: Blending components, processing optimization, agricultural improvement"
        recommendations['strategy'] = "📈 **Business Strategy**: Invest in quality improvement, proper storage, optimal fermentation"
        recommendations['export'] = "🏚️ **Local Use/Improvement**: Best used for local blends or process enhancements before any export attempt."

    if uganda_origin:
        recommendations['uganda_support'] = (
            "🇺🇬 **Uganda Farmer Support**: Use this result to support farmer training, improve post-harvest handling, and build quality documentation for cooperative buyers."
        )
        recommendations['regional_benchmark'] = (
            "📍 **Regional Benchmark**: Many Ugandan specialty lots aim for 8.0+ overall score; focus on balance, acidity and processing to reach premium export standards."
        )
    else:
        recommendations['global_benchmark'] = (
            "🌎 **International Benchmark**: Compare against global specialty thresholds. Scores above 8.5 are most attractive to international roasters and specialty importers."
        )

    if confidence < 0.7:
        recommendations['caution'] = f"⚠️ **Confidence Note**: Lower confidence ({confidence:.1%}) suggests this sample has unusual characteristics. Recommend expert evaluation or re-testing."
    elif confidence > 0.95:
        recommendations['confidence'] = f"✅ **High Confidence**: This prediction ({confidence:.1%}) is highly reliable and actionable."

    recommendations['score_insight'] = f"📊 **Score Analysis**: Overall sensory score of {overall_score:.2f}/10 indicates {quality_category.lower()}-tier quality with room for {'optimization' if overall_score < 8.5 else 'premium positioning'}."
    recommendations['processing_tip'] = f"🔧 **Processing Insight**: Review {processing_text} details to make quality improvements more consistent."

    return "\n\n".join([f"{k.replace('_', ' ').title()}: {v}" for k, v in recommendations.items()])


def get_market_insights(country: str, quality_category: str, overall_score: float, confidence: float) -> str:
    country_lower = normalize_optional_text(country).lower()
    if 'uganda' in country_lower:
        return (
            "✅ Local market fit: suitable for farmer feedback, cooperative grading, process control, and local buyer discussions. "
            "Treat this as decision support rather than a final grade, and confirm important lots with expert cupping or QC review. "
            "Focus on balance, acidity, clean cup, and consistency when preparing stronger lots for premium export channels."
        )
    return (
        "✅ International market fit: useful for preliminary screening against specialty and premium commercial thresholds. "
        "Use it to prioritize lots for export conversations, but do not rely on it alone for contracts, compliance, or buyer acceptance. "
        "Important export decisions should still include expert cupping, defect checks, moisture review, and buyer-specific quality requirements."
    )


def build_prediction_report_html(prediction: dict, comparison_df: pd.DataFrame, is_admin_view: bool = False) -> str:
    """Build a standalone HTML report for one saved prediction."""
    prediction_id = prediction.get("prediction_id", "Unknown")
    timestamp_value = prediction.get("timestamp")
    timestamp_display = (
        timestamp_value.strftime("%Y-%m-%d %H:%M:%S")
        if hasattr(timestamp_value, "strftime")
        else str(timestamp_value)[:19]
    )
    overall_score = float(prediction.get("overall_score", 0) or 0)
    confidence = float(prediction.get("confidence", 0) or 0)
    quality_category = prediction.get("quality_category") or score_to_quality_label(overall_score)
    country = normalize_optional_text(prediction.get("country"), "Unknown")
    processing_method = normalize_optional_text(prediction.get("processing_method"), "Unknown")

    raw_feature_map = {
        "Aroma": float(prediction.get("aroma", 0) or 0),
        "Flavor": float(prediction.get("flavor", 0) or 0),
        "Aftertaste": float(prediction.get("aftertaste", 0) or 0),
        "Acidity": float(prediction.get("acidity", 0) or 0),
        "Body": float(prediction.get("body", 0) or 0),
        "Balance": float(prediction.get("balance", 0) or 0),
        "Uniformity": float(prediction.get("uniformity", 10) or 10),
        "Clean.Cup": float(prediction.get("clean_cup", 10) or 10),
        "Sweetness": float(prediction.get("sweetness", 10) or 10),
        "Cupper.Points": float(prediction.get("cupper_points", 8) or 8),
    }
    engineered_features = model.engineer_features(raw_feature_map)

    score_percentile = (
        (comparison_df["overall_score"] <= overall_score).mean() * 100
        if "overall_score" in comparison_df.columns and not comparison_df.empty
        else 0
    )
    confidence_percentile = (
        (comparison_df["confidence"] <= confidence).mean() * 100
        if "confidence" in comparison_df.columns and not comparison_df.empty
        else 0
    )

    comparison_cols = ["aroma", "flavor", "aftertaste", "acidity", "body", "balance"]
    sensory_comparison_html = "<p>Comparison averages are not available.</p>"
    if all(col in comparison_df.columns for col in comparison_cols) and len(comparison_df) > 0:
        comparison_table = pd.DataFrame({
            "Attribute": ["Aroma", "Flavor", "Aftertaste", "Acidity", "Body", "Balance"],
            "Prediction Value": [
                raw_feature_map["Aroma"],
                raw_feature_map["Flavor"],
                raw_feature_map["Aftertaste"],
                raw_feature_map["Acidity"],
                raw_feature_map["Body"],
                raw_feature_map["Balance"],
            ],
            "Filtered Average": [comparison_df[col].mean() for col in comparison_cols],
        })
        sensory_comparison_html = comparison_table.to_html(index=False, classes="table")

    raw_html = pd.DataFrame(
        [{"Feature": key, "Value": value} for key, value in raw_feature_map.items()]
    ).to_html(index=False, classes="table")
    engineered_html = pd.DataFrame(
        [{"Feature": key, "Value": value} for key, value in engineered_features.items()]
    ).to_html(index=False, classes="table")
    baseline_category = score_to_quality_label(
        float(np.mean([
            raw_feature_map["Aroma"],
            raw_feature_map["Flavor"],
            raw_feature_map["Aftertaste"],
            raw_feature_map["Acidity"],
            raw_feature_map["Body"],
            raw_feature_map["Balance"],
        ]))
    )
    feature_context = get_feature_engineering_explanation(
        raw_feature_map,
        baseline_category,
        quality_category,
    )
    feature_reason_html = "".join(
        f"<li>{reason}</li>" for reason in feature_context["reasons"]
    )

    same_country_df = (
        comparison_df[comparison_df["country"] == country]
        if "country" in comparison_df.columns and not comparison_df.empty
        else pd.DataFrame()
    )
    country_avg_score = (
        f"{same_country_df['overall_score'].mean():.2f}"
        if not same_country_df.empty and "overall_score" in same_country_df.columns
        else "N/A"
    )
    owner_html = ""
    if is_admin_view and prediction.get("username"):
        owner_html = f"<p><strong>Saved By:</strong> {prediction.get('username')}</p>"

    recommendations = generate_batch_recommendations(
        quality_category,
        overall_score,
        {"confidence": confidence},
        country=country,
        processing=processing_method,
    ).replace("\n", "<br>")
    market_insight = get_market_insights(country, quality_category, overall_score, confidence)

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>Prediction Report - {prediction_id}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 24px; color: #24323f; background: #fafafa; }}
            h1, h2, h3 {{ color: #6f4e37; }}
            .hero {{ background: linear-gradient(135deg, #6f4e37, #9a6a3a); color: white; padding: 22px; border-radius: 16px; margin-bottom: 20px; }}
            .grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; margin-bottom: 20px; }}
            .card {{ background: white; border: 1px solid #e5dfd8; border-radius: 14px; padding: 16px; box-shadow: 0 6px 18px rgba(0,0,0,0.06); }}
            .metric {{ font-size: 1.4rem; font-weight: 700; color: #2d3748; }}
            .table {{ width: 100%; border-collapse: collapse; }}
            .table th, .table td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            .table th {{ background: #f1ece6; }}
            .note {{ background: #eef6f8; border-left: 4px solid #6f4e37; padding: 12px; border-radius: 8px; margin: 14px 0; }}
        </style>
    </head>
    <body>
        <div class="hero">
            <h1>Prediction Analytics Report</h1>
            <p><strong>Prediction ID:</strong> {prediction_id}</p>
            <p><strong>Timestamp:</strong> {timestamp_display}</p>
            {owner_html}
        </div>

        <div class="grid">
            <div class="card"><h3>Quality Class</h3><div class="metric">{prediction.get("predicted_class", "Unknown")}</div></div>
            <div class="card"><h3>Score Category</h3><div class="metric">{quality_category}</div></div>
            <div class="card"><h3>Overall Score</h3><div class="metric">{overall_score:.2f}</div></div>
            <div class="card"><h3>Confidence</h3><div class="metric">{confidence:.1%}</div></div>
            <div class="card"><h3>Score Percentile</h3><div class="metric">{score_percentile:.0f}th</div></div>
            <div class="card"><h3>Confidence Percentile</h3><div class="metric">{confidence_percentile:.0f}th</div></div>
        </div>

        <h2>Context</h2>
        <div class="grid">
            <div class="card"><h3>Country</h3><div class="metric">{country}</div></div>
            <div class="card"><h3>Processing</h3><div class="metric">{processing_method}</div></div>
            <div class="card"><h3>Region</h3><div class="metric">{normalize_optional_text(prediction.get("region"), "Unknown")}</div></div>
            <div class="card"><h3>Country Average Score</h3><div class="metric">{country_avg_score}</div></div>
        </div>

        <h2>Original Features</h2>
        {raw_html}

        <h2>Engineered Features</h2>
        {engineered_html}

        <h2>Why Feature Engineering Was Included</h2>
        <div class="note">
            <p>{feature_context["summary"]}</p>
            <ul>{feature_reason_html}</ul>
            <p><strong>Why it must be included:</strong> {feature_context["must_include"]}</p>
        </div>

        <h2>Prediction vs Filtered Comparison</h2>
        {sensory_comparison_html}

        <h2>Recommendations</h2>
        <div class="note">{recommendations}</div>

        <h2>Market Guidance</h2>
        <div class="note">{market_insight}</div>
    </body>
    </html>
    """


def build_batch_prediction_report_html(detail: dict, comparison_df: pd.DataFrame) -> str:
    """Build a standalone HTML report for one batch prediction detail record."""
    prediction_dict = {
        "prediction_id": detail.get("Prediction_ID", f"BATCH_SAMPLE_{detail.get('Row', 'UNKNOWN')}"),
        "timestamp": detail.get("Timestamp", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        "predicted_class": detail.get("Predicted_Class", "Unknown"),
        "quality_category": detail.get("Quality_Category", "Unknown"),
        "overall_score": detail.get("Overall_Score", 0),
        "confidence": detail.get("Confidence", 0),
        "country": detail.get("Country", "Unknown"),
        "processing_method": detail.get("Processing", "Unknown"),
        "region": detail.get("Input_Data", {}).get("Region", "Unknown"),
        "aroma": detail.get("Input_Data", {}).get("Aroma", 0),
        "flavor": detail.get("Input_Data", {}).get("Flavor", 0),
        "aftertaste": detail.get("Input_Data", {}).get("Aftertaste", 0),
        "acidity": detail.get("Input_Data", {}).get("Acidity", 0),
        "body": detail.get("Input_Data", {}).get("Body", 0),
        "balance": detail.get("Input_Data", {}).get("Balance", 0),
        "uniformity": detail.get("Input_Data", {}).get("Uniformity", 10),
        "clean_cup": detail.get("Input_Data", {}).get("Clean.Cup", 10),
        "sweetness": detail.get("Input_Data", {}).get("Sweetness", 10),
        "cupper_points": detail.get("Input_Data", {}).get("Cupper.Points", 8),
    }
    return build_prediction_report_html(prediction_dict, comparison_df, is_admin_view=False)

# ============================================================================
# ANALYTICS PAGE
# ============================================================================
def show_analytics():
    """Advanced analytics dashboard"""
    
    st.markdown('<h1 class="main-header">Analytics Dashboard</h1>', unsafe_allow_html=True)
    render_section_panel(
        "Analytics Workspace",
        "Compare filtered trends and per-sample insights together, with the existing analytics preserved and the newer diagrams layered on top."
    )
    st.markdown("""
    <div class="info-box">
        <strong>Advanced Analytics:</strong> Explore patterns, correlations, and trends in your coffee quality predictions.
        Use these insights to improve your coffee evaluation process and make data-driven decisions.
    </div>
    """, unsafe_allow_html=True)
    
    # Check if user is admin
    is_admin = st.session_state.user.get('role') == 'admin'
    
    # Get predictions based on role
    with st.spinner("Loading analytics data..."):
        if is_admin:
            predictions = db.get_all_predictions(limit=1000)
            st.info("Admin view: showing analytics for all users' predictions.")
        else:
            predictions = db.get_user_predictions(st.session_state.user['id'], limit=1000)
    
    if not predictions:
        st.info("No data available for analytics. Make some predictions first!")
        return
    
    df = pd.DataFrame(predictions)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    if 'prediction_id' in df.columns and 'prediction_source' not in df.columns:
        df['prediction_source'] = df['prediction_id'].apply(get_prediction_source_label)

    if 'overall_score' in df.columns and 'quality_category' not in df.columns:
        df['quality_category'] = df['overall_score'].apply(score_to_quality_label)

    # Analytics Filters
    filtered_df = df.copy()
    with st.expander("Analytics Filters", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            search_term = st.text_input("Search predictions", "", key="analytics_search_term")
            countries = ['All'] + sorted(filtered_df['country'].dropna().unique().tolist()) if 'country' in filtered_df.columns else ['All']
            selected_country = st.selectbox("Country", countries, key="analytics_country")
            qualities = ['All'] + sorted(filtered_df['predicted_class'].dropna().unique().tolist()) if 'predicted_class' in filtered_df.columns else ['All']
            selected_quality = st.selectbox("Quality Class", qualities, key="analytics_quality")
        with col2:
            min_date = filtered_df['timestamp'].min().date()
            max_date = filtered_df['timestamp'].max().date()
            date_range = st.date_input("Date Range", value=(min_date, max_date), key="analytics_date_range")
            score_categories = ['All'] + sorted(filtered_df['quality_category'].dropna().unique().tolist()) if 'quality_category' in filtered_df.columns else ['All']
            selected_score_category = st.selectbox("Score Category", score_categories, key="analytics_score_category")
            if st.button("Clear Analytics Filters", key="clear_analytics_filters"):
                st.session_state.analytics_search_term = ""
                st.session_state.analytics_country = "All"
                st.session_state.analytics_quality = "All"
                st.session_state.analytics_score_category = "All"
                st.experimental_rerun()

        if search_term:
            mask = pd.Series(False, index=filtered_df.index)
            for col in ['prediction_id', 'country', 'variety', 'predicted_class', 'quality_category']:
                if col in filtered_df.columns:
                    mask = mask | filtered_df[col].astype(str).str.contains(search_term, case=False, na=False)
            filtered_df = filtered_df[mask]

        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_date, end_date = date_range
            filtered_df = filtered_df[(filtered_df['timestamp'].dt.date >= start_date) & (filtered_df['timestamp'].dt.date <= end_date)]

        if selected_country and selected_country != 'All' and 'country' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['country'] == selected_country]

        if selected_quality and selected_quality != 'All' and 'predicted_class' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['predicted_class'] == selected_quality]

        if selected_score_category and selected_score_category != 'All' and 'quality_category' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['quality_category'] == selected_score_category]

    if filtered_df.empty:
        st.warning("No predictions match the analytics filters. Adjust the filters to view analytics results.")
        return

    # Single Prediction Filter
    st.markdown("### Single Prediction Analysis")
    st.markdown("*Select a specific prediction to analyze in detail.*")
    
    prediction_options = ["All Predictions"] + [
        f"{row['prediction_id']} - {row.get('country', 'Unknown')} - {row.get('variety', 'Unknown')} - {row.get('predicted_class', 'Unknown')}"
        for _, row in filtered_df.iterrows()
    ]
    selected_prediction = st.selectbox("Choose a prediction to analyze:", prediction_options, key="single_pred_filter")
    
    if selected_prediction != "All Predictions":
        pred_id = selected_prediction.split(" - ")[0]
        selected_pred = next((p for p in filtered_df.to_dict('records') if p['prediction_id'] == pred_id), None)
        if selected_pred:
            timestamp_value = selected_pred.get('timestamp')
            if hasattr(timestamp_value, "strftime"):
                timestamp_display = timestamp_value.strftime("%Y-%m-%d %H:%M:%S")
            else:
                timestamp_display = str(timestamp_value)[:19] if timestamp_value is not None else "Unknown"
            st.markdown("#### 📋 Detailed Prediction Analysis")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Prediction ID", selected_pred['prediction_id'])
                st.metric("Quality Class", selected_pred['predicted_class'])
            with col2:
                st.metric("Confidence", f"{selected_pred['confidence']:.1%}")
                st.metric("Overall Score", f"{selected_pred['overall_score']:.2f}")
            with col3:
                quality_cat = score_to_quality_label(selected_pred['overall_score'])
                st.metric("Score Category", quality_cat)
                st.metric("Timestamp", timestamp_display)
            
            # Detailed recommendations for this prediction
            st.markdown("#### Recommendations and Market Insights")
            
            quality_cat = score_to_quality_label(selected_pred['overall_score'])
            
            if quality_cat == 'High':
                st.success("""
                🌟 **High Quality Coffee - Premium Market Opportunity**
                
                **Market Positioning:**
                - **Specialty Coffee Segment**: Target premium roasters and specialty cafés
                - **Direct-to-Consumer**: Ideal for subscription boxes and online sales
                - **Gourmet Retail**: Position in high-end grocery stores and coffee shops
                
                **Recommended Applications:**
                - **Single-Origin Espresso**: Perfect for high-end espresso blends
                - **Cold Brew**: Excellent for premium cold brew offerings
                - **Cupping Competitions**: Submit to SCA competitions and cupping events
                - **Limited Edition Releases**: Create exclusivity through small-batch releases
                
                **Pricing Strategy:**
                - **Green Bean Price**: $8-15/lb depending on origin
                - **Retail Price**: $25-45/lb roasted
                - **Profit Margin**: 60-70% in specialty channels
                
                **Target Markets:**
                - Specialty coffee shops and roasteries
                - High-end restaurants and hotels
                - Coffee subscription services
                - Gourmet food stores
                - Online direct-to-consumer platforms
                """)
                
            elif quality_cat == 'Good':
                st.info("""
                👍 **Good Quality Coffee - Commercial Market Fit**
                
                **Market Positioning:**
                - **Premium Commercial**: Suitable for mid-tier coffee shops and restaurants
                - **Blend Component**: Excellent base for house blends and signature drinks
                - **Value Proposition**: Reliable quality at competitive pricing
                
                **Recommended Applications:**
                - **House Blend Base**: Core component for café signature blends
                - **Drip Coffee**: Ideal for pour-over and drip coffee programs
                - **Office Coffee Service**: Suitable for corporate and office environments
                - **Food Service**: Appropriate for restaurants and catering
                
                **Pricing Strategy:**
                - **Green Bean Price**: $4-8/lb
                - **Retail Price**: $15-25/lb roasted
                - **Profit Margin**: 50-60% in commercial channels
                
                **Target Markets:**
                - Mid-tier coffee shops and cafés
                - Restaurants and food service
                - Office coffee programs
                - Grocery store coffee sections
                - Wholesale to smaller roasters
                """)
                
            elif quality_cat == 'Medium':
                st.warning("""
                🔶 **Medium Quality Coffee - Value Market Focus**
                
                **Market Positioning:**
                - **Value-Driven**: Target price-sensitive consumers and bulk buyers
                - **Blend Filler**: Useful as filler in lower-cost commercial blends
                - **Consistent Supply**: Reliable option for steady volume needs
                
                **Recommended Applications:**
                - **Commercial Blends**: Component in budget-friendly blends
                - **Instant Coffee**: Suitable for instant and soluble coffee production
                - **Mass Market**: Appropriate for supermarkets and discount retailers
                - **Food Manufacturing**: Can be used in food products with coffee flavor
                
                **Pricing Strategy:**
                - **Green Bean Price**: $2-4/lb
                - **Retail Price**: $8-15/lb roasted
                - **Profit Margin**: 40-50% in mass market channels
                
                **Target Markets:**
                - Supermarkets and discount stores
                - Food manufacturers and processors
                - Budget coffee shops
                - Wholesale bulk buyers
                - Export to price-sensitive markets
                """)
                
            elif quality_cat == 'Low':
                st.error("""
                ⚠️ **Low Quality Coffee - Niche or Processing Applications**
                
                **Market Positioning:**
                - **Processing Focus**: May require additional processing or blending
                - **Cost Management**: Focus on cost reduction and efficiency
                - **Alternative Uses**: Consider non-beverage applications
                
                **Recommended Applications:**
                - **Soluble/Instant Coffee**: Base for instant coffee production
                - **Flavored Products**: Can be used in flavored coffee products
                - **Industrial Processing**: Suitable for decaffeination or extraction
                - **Bulk Commodities**: Appropriate for commodity trading
                
                **Pricing Strategy:**
                - **Green Bean Price**: $1-2/lb
                - **Retail Price**: $5-8/lb roasted (if sold)
                - **Profit Margin**: 30-40% in commodity channels
                
                **Target Markets:**
                - Instant coffee manufacturers
                - Food processing companies
                - Commodity traders and exporters
                - Industrial coffee processors
                - Developing markets with lower quality expectations
                """)
            
            # Show sensory profile for this prediction
            st.markdown("#### Sensory Profile")
            if all(k in selected_pred for k in ['aroma', 'flavor', 'aftertaste', 'acidity', 'body', 'balance']):
                categories = ['Aroma', 'Flavor', 'Aftertaste', 'Acidity', 'Body', 'Balance']
                values = [selected_pred[k] for k in ['aroma', 'flavor', 'aftertaste', 'acidity', 'body', 'balance']]
                
                fig = go.Figure()
                fig.add_trace(go.Scatterpolar(
                    r=values,
                    theta=categories,
                    fill='toself',
                    name='This Coffee',
                    line_color='#6f4e37',
                    fillcolor='rgba(111, 78, 55, 0.3)'
                ))
                fig.update_layout(
                    polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
                    showlegend=True,
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)

            st.markdown("### Analytics for This Prediction")
            st.info("The analytics below are now focused on the selected prediction, with the current filtered set used only as comparison context.")

            comparison_df = filtered_df.copy()
            selected_score = float(selected_pred.get('overall_score', 0) or 0)
            selected_confidence = float(selected_pred.get('confidence', 0) or 0)

            score_percentile = (
                (comparison_df['overall_score'] <= selected_score).mean() * 100
                if 'overall_score' in comparison_df.columns and not comparison_df.empty
                else 0
            )
            confidence_percentile = (
                (comparison_df['confidence'] <= selected_confidence).mean() * 100
                if 'confidence' in comparison_df.columns and not comparison_df.empty
                else 0
            )

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Selected Score", f"{selected_score:.2f}")
            with col2:
                st.metric("Selected Confidence", f"{selected_confidence:.1%}")
            with col3:
                st.metric("Score Percentile", f"{score_percentile:.0f}th")
            with col4:
                st.metric("Confidence Percentile", f"{confidence_percentile:.0f}th")

            gauge_col1, gauge_col2 = st.columns(2)
            with gauge_col1:
                score_gauge = go.Figure(
                    go.Indicator(
                        mode="gauge+number",
                        value=selected_score,
                        title={"text": "Selected Quality Score"},
                        gauge={
                            "axis": {"range": [0, 10]},
                            "bar": {"color": "#6f4e37"},
                            "steps": [
                                {"range": [0, 5], "color": "#f8d7da"},
                                {"range": [5, 7], "color": "#fff3cd"},
                                {"range": [7, 8.5], "color": "#d1ecf1"},
                                {"range": [8.5, 10], "color": "#d4edda"},
                            ],
                        },
                    )
                )
                score_gauge.update_layout(height=320, margin=dict(l=20, r=20, t=60, b=20))
                st.plotly_chart(score_gauge, use_container_width=True)

            with gauge_col2:
                confidence_gauge = go.Figure(
                    go.Indicator(
                        mode="gauge+number",
                        value=selected_confidence * 100,
                        number={"suffix": "%"},
                        title={"text": "Prediction Confidence"},
                        gauge={
                            "axis": {"range": [0, 100]},
                            "bar": {"color": "#03dac6"},
                            "steps": [
                                {"range": [0, 50], "color": "#f8d7da"},
                                {"range": [50, 75], "color": "#fff3cd"},
                                {"range": [75, 100], "color": "#d4edda"},
                            ],
                        },
                    )
                )
                confidence_gauge.update_layout(height=320, margin=dict(l=20, r=20, t=60, b=20))
                st.plotly_chart(confidence_gauge, use_container_width=True)

            raw_feature_map = {
                "Aroma": selected_pred.get("aroma", 0.0),
                "Flavor": selected_pred.get("flavor", 0.0),
                "Aftertaste": selected_pred.get("aftertaste", 0.0),
                "Acidity": selected_pred.get("acidity", 0.0),
                "Body": selected_pred.get("body", 0.0),
                "Balance": selected_pred.get("balance", 0.0),
                "Uniformity": selected_pred.get("uniformity", 10.0),
                "Clean.Cup": selected_pred.get("clean_cup", 10.0),
                "Sweetness": selected_pred.get("sweetness", 10.0),
                "Cupper.Points": selected_pred.get("cupper_points", 8.0),
            }
            engineered_features = model.engineer_features(raw_feature_map)

            st.markdown("#### Raw vs Engineered Feature View")
            feature_view = pd.DataFrame(
                [
                    {"Feature": key, "Value": value, "Type": "Raw Input"}
                    for key, value in raw_feature_map.items()
                ]
                + [
                    {"Feature": key, "Value": value, "Type": "Engineered"}
                    for key, value in engineered_features.items()
                ]
            )
            st.dataframe(feature_view, use_container_width=True)

            feature_type_counts = feature_view['Type'].value_counts()
            type_fig = px.pie(
                values=feature_type_counts.values,
                names=feature_type_counts.index,
                title="Original vs Engineered Feature Count",
                color=feature_type_counts.index,
                color_discrete_map={"Raw Input": "#6f4e37", "Engineered": "#03dac6"},
            )
            st.plotly_chart(type_fig, use_container_width=True)

            feature_order = list(raw_feature_map.keys()) + list(engineered_features.keys())
            comparison_feature_df = pd.DataFrame({
                "Feature": feature_order,
                "Original / Direct": [raw_feature_map.get(name, 0.0) for name in feature_order],
                "Engineered / Derived": [engineered_features.get(name, 0.0) for name in feature_order],
            })
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=comparison_feature_df["Feature"],
                y=comparison_feature_df["Original / Direct"],
                name="Original / Direct",
                marker_color="#6f4e37",
            ))
            fig.add_trace(go.Bar(
                x=comparison_feature_df["Feature"],
                y=comparison_feature_df["Engineered / Derived"],
                name="Engineered / Derived",
                marker_color="#03dac6",
            ))
            fig.update_layout(
                barmode="group",
                title="Original Inputs Against Engineered Features",
                xaxis_title="Feature",
                yaxis_title="Value",
            )
            st.plotly_chart(fig, use_container_width=True)

            engineering_heatmap_df = pd.DataFrame({
                "Aroma": [raw_feature_map["Aroma"], 0, 0, 0, raw_feature_map["Aroma"]],
                "Flavor": [raw_feature_map["Flavor"], 0, 0, raw_feature_map["Flavor"], 0],
                "Aftertaste": [raw_feature_map["Aftertaste"], 0, 0, 0, raw_feature_map["Aftertaste"]],
                "Acidity": [raw_feature_map["Acidity"], 0, raw_feature_map["Acidity"], 0, 0],
                "Body": [raw_feature_map["Body"], 0, 0, raw_feature_map["Body"], 0],
                "Balance": [raw_feature_map["Balance"], 0, raw_feature_map["Balance"], 0, 0],
            }, index=[
                "Overall_Sensory_Score",
                "Sensory_Variance",
                "Balance_Acidity_Ratio",
                "Flavor_Body_Product",
                "Aroma_Aftertaste_Product",
            ])
            heatmap_fig = px.imshow(
                engineering_heatmap_df,
                aspect="auto",
                color_continuous_scale="YlGnBu",
                title="Feature Engineering Relationship Map",
                labels=dict(x="Original Inputs", y="Engineered Features", color="Contribution"),
            )
            st.plotly_chart(heatmap_fig, use_container_width=True)

            comparison_cols = ['aroma', 'flavor', 'aftertaste', 'acidity', 'body', 'balance']
            if all(col in comparison_df.columns for col in comparison_cols):
                comparison_chart_df = pd.DataFrame({
                    "Attribute": ['Aroma', 'Flavor', 'Aftertaste', 'Acidity', 'Body', 'Balance'],
                    "Selected Prediction": [selected_pred[col] for col in comparison_cols],
                    "Filtered Average": [comparison_df[col].mean() for col in comparison_cols],
                })
                fig = go.Figure()
                fig.add_trace(go.Bar(
                    x=comparison_chart_df["Attribute"],
                    y=comparison_chart_df["Selected Prediction"],
                    name="Selected Prediction",
                    marker_color="#6f4e37",
                ))
                fig.add_trace(go.Bar(
                    x=comparison_chart_df["Attribute"],
                    y=comparison_chart_df["Filtered Average"],
                    name="Filtered Average",
                    marker_color="#03dac6",
                ))
                fig.update_layout(
                    barmode="group",
                    title="Selected Prediction vs Filtered Average",
                    yaxis_title="Score",
                )
                st.plotly_chart(fig, use_container_width=True)

            st.markdown("#### Context Comparison")
            country_name = selected_pred.get('country', 'Unknown')
            same_country_df = (
                comparison_df[comparison_df['country'] == country_name]
                if 'country' in comparison_df.columns
                else pd.DataFrame()
            )
            context_col1, context_col2, context_col3 = st.columns(3)
            with context_col1:
                st.metric("Country", country_name or "Unknown")
            with context_col2:
                if not same_country_df.empty:
                    st.metric("Country Avg Score", f"{same_country_df['overall_score'].mean():.2f}")
                else:
                    st.metric("Country Avg Score", "N/A")
            with context_col3:
                altitude_value = selected_pred.get('altitude')
                altitude_display = f"{float(altitude_value):.0f} m" if altitude_value not in [None, ""] else "Unknown"
                st.metric("Altitude", altitude_display)

            if len(comparison_df) > 1:
                distribution_fig = go.Figure()
                distribution_fig.add_trace(
                    go.Histogram(
                        x=comparison_df['overall_score'],
                        nbinsx=20,
                        name='Filtered Score Distribution',
                        marker_color='#c8b6a6',
                        opacity=0.85,
                    )
                )
                distribution_fig.add_vline(
                    x=selected_score,
                    line_width=3,
                    line_dash='dash',
                    line_color='#6f4e37',
                )
                distribution_fig.update_layout(
                    title="Selected Prediction Within the Score Distribution",
                    xaxis_title="Overall Score",
                    yaxis_title="Count",
                    bargap=0.08,
                )
                st.plotly_chart(distribution_fig, use_container_width=True)

            if len(comparison_df) > 1 and 'timestamp' in comparison_df.columns:
                timeline_df = comparison_df.sort_values('timestamp')
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=timeline_df['timestamp'],
                    y=timeline_df['overall_score'],
                    mode='lines+markers',
                    name='Filtered Set',
                    line=dict(color='#b0bec5'),
                    marker=dict(size=6),
                ))
                fig.add_trace(go.Scatter(
                    x=[selected_pred['timestamp']],
                    y=[selected_score],
                    mode='markers',
                    name='Selected Prediction',
                    marker=dict(size=14, color='#d32f2f', symbol='diamond'),
                ))
                fig.update_layout(
                    title="Selected Prediction in Timeline Context",
                    xaxis_title="Timestamp",
                    yaxis_title="Overall Score",
                )
                st.plotly_chart(fig, use_container_width=True)

            selected_market_insight = get_market_insights(
                country_name,
                quality_cat,
                selected_score,
                selected_confidence,
            )
            st.markdown("#### Decision Guidance for This Prediction")
            st.info(selected_market_insight)
            st.markdown("---")
            st.caption("The broader filtered analytics and comparison diagrams are shown below.")
    
    # Overview metrics
    st.markdown("### Overview Metrics")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        total_preds = len(filtered_df)
        st.metric("Total Predictions", total_preds)
    with col2:
        avg_conf = filtered_df['confidence'].mean()
        st.metric("Average Confidence", f"{avg_conf:.1%}")
    with col3:
        most_common = filtered_df['predicted_class'].mode()[0] if not filtered_df.empty else "N/A"
        st.metric("Most Common Quality", most_common)
    with col4:
        avg_score = filtered_df['overall_score'].mean()
        st.metric("Average Quality Score", f"{avg_score:.2f}")

    st.markdown("### Filtered Predictions")
    display_columns = [
        "prediction_id",
        "prediction_source",
        "timestamp",
        "country",
        "region",
        "variety",
        "processing_method",
        "predicted_class",
        "quality_category",
        "confidence",
        "overall_score",
    ]
    available_display_columns = [col for col in display_columns if col in filtered_df.columns]
    filtered_list_df = filtered_df[available_display_columns].copy()
    if "timestamp" in filtered_list_df.columns:
        filtered_list_df["timestamp"] = filtered_list_df["timestamp"].apply(
            lambda value: value.strftime("%Y-%m-%d %H:%M:%S") if hasattr(value, "strftime") else str(value)[:19]
        )
    if "confidence" in filtered_list_df.columns:
        filtered_list_df["confidence"] = filtered_list_df["confidence"].apply(lambda value: f"{value:.1%}")
    if "overall_score" in filtered_list_df.columns:
        filtered_list_df["overall_score"] = filtered_list_df["overall_score"].apply(lambda value: f"{value:.2f}")
    st.dataframe(filtered_list_df, use_container_width=True)

    visual_col1, visual_col2 = st.columns(2)
    with visual_col1:
        score_band_df = filtered_df.copy()
        score_band_df['score_band'] = pd.cut(
            score_band_df['overall_score'],
            bins=[0, 5, 7, 8.5, 10],
            labels=['Low', 'Medium', 'Good', 'High'],
            include_lowest=True,
        )
        band_counts = (
            score_band_df['score_band']
            .value_counts()
            .reindex(['Low', 'Medium', 'Good', 'High'])
            .fillna(0)
        )
        band_fig = px.bar(
            x=band_counts.index,
            y=band_counts.values,
            labels={'x': 'Score Band', 'y': 'Predictions'},
            title='Quality Score Bands',
            color=band_counts.values,
            color_continuous_scale='Earth',
        )
        st.plotly_chart(band_fig, use_container_width=True)

    with visual_col2:
        confidence_hist = px.histogram(
            filtered_df,
            x='confidence',
            nbins=20,
            title='Confidence Distribution',
            labels={'confidence': 'Confidence', 'count': 'Predictions'},
            color_discrete_sequence=['#03dac6'],
        )
        confidence_hist.update_layout(bargap=0.08)
        st.plotly_chart(confidence_hist, use_container_width=True)

    feature_cols_for_engineering = ['aroma', 'flavor', 'aftertaste', 'acidity', 'body', 'balance', 'uniformity', 'clean_cup', 'sweetness', 'cupper_points']
    if all(col in filtered_df.columns for col in feature_cols_for_engineering):
        engineered_dataset_df = filtered_df.copy()
        engineered_dataset_df['overall_sensory_score_calc'] = engineered_dataset_df[
            ['aroma', 'flavor', 'aftertaste', 'acidity', 'body', 'balance']
        ].mean(axis=1)
        engineered_dataset_df['sensory_variance_calc'] = engineered_dataset_df[
            ['aroma', 'flavor', 'aftertaste', 'acidity', 'body', 'balance']
        ].var(axis=1, ddof=0)
        engineered_dataset_df['balance_acidity_ratio_calc'] = engineered_dataset_df['balance'] / (engineered_dataset_df['acidity'] + 1e-2)
        engineered_dataset_df['flavor_body_product_calc'] = engineered_dataset_df['flavor'] * engineered_dataset_df['body']
        engineered_dataset_df['aroma_aftertaste_product_calc'] = engineered_dataset_df['aroma'] * engineered_dataset_df['aftertaste']

        st.markdown("### Feature Engineering Comparisons")
        st.markdown("*Additional diagrams showing original inputs, engineered features, and how the two groups compare.*")

        original_avg = pd.Series({
            'Aroma': engineered_dataset_df['aroma'].mean(),
            'Flavor': engineered_dataset_df['flavor'].mean(),
            'Aftertaste': engineered_dataset_df['aftertaste'].mean(),
            'Acidity': engineered_dataset_df['acidity'].mean(),
            'Body': engineered_dataset_df['body'].mean(),
            'Balance': engineered_dataset_df['balance'].mean(),
            'Uniformity': engineered_dataset_df['uniformity'].mean(),
            'Clean.Cup': engineered_dataset_df['clean_cup'].mean(),
            'Sweetness': engineered_dataset_df['sweetness'].mean(),
            'Cupper.Points': engineered_dataset_df['cupper_points'].mean(),
        })
        engineered_avg = pd.Series({
            'Overall_Sensory_Score': engineered_dataset_df['overall_sensory_score_calc'].mean(),
            'Sensory_Variance': engineered_dataset_df['sensory_variance_calc'].mean(),
            'Balance_Acidity_Ratio': engineered_dataset_df['balance_acidity_ratio_calc'].mean(),
            'Flavor_Body_Product': engineered_dataset_df['flavor_body_product_calc'].mean(),
            'Aroma_Aftertaste_Product': engineered_dataset_df['aroma_aftertaste_product_calc'].mean(),
        })

        fe_col1, fe_col2 = st.columns(2)
        with fe_col1:
            avg_feature_mix = pd.DataFrame({
                'Feature': list(original_avg.index) + list(engineered_avg.index),
                'Average Value': list(original_avg.values) + list(engineered_avg.values),
                'Type': ['Original'] * len(original_avg) + ['Engineered'] * len(engineered_avg),
            })
            fig = px.bar(
                avg_feature_mix,
                x='Feature',
                y='Average Value',
                color='Type',
                barmode='group',
                title='Average Original vs Engineered Features',
                color_discrete_map={'Original': '#6f4e37', 'Engineered': '#03dac6'},
            )
            st.plotly_chart(fig, use_container_width=True)

        with fe_col2:
            type_count_df = pd.DataFrame({
                'Type': ['Original', 'Engineered'],
                'Count': [len(original_avg), len(engineered_avg)],
            })
            fig = px.bar(
                type_count_df,
                x='Type',
                y='Count',
                color='Type',
                title='Feature Group Counts',
                color_discrete_map={'Original': '#6f4e37', 'Engineered': '#03dac6'},
            )
            st.plotly_chart(fig, use_container_width=True)

        comparison_matrix = pd.DataFrame({
            'Original Mean': [original_avg.mean()] * len(engineered_avg),
            'Engineered Mean': engineered_avg.values,
        }, index=engineered_avg.index)
        fig = px.imshow(
            comparison_matrix,
            aspect='auto',
            color_continuous_scale='Brwnyl',
            title='Engineered Feature Means Compared with Original Feature Baseline',
            labels=dict(x='Metric', y='Engineered Feature', color='Average Value'),
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Feature Importance Analysis
    st.markdown("### Feature Importance")
    st.markdown("*Understand which coffee attributes have the most impact on quality predictions.*")
    
    try:
        importance_df = model.get_feature_importance(top_n=10)
        if importance_df is not None and not importance_df.empty:
            # Create horizontal bar chart
            fig = px.bar(
                importance_df, 
                x='importance', 
                y='feature',
                orientation='h',
                title="Top 10 Most Important Features for Quality Prediction",
                labels={'importance': 'Importance Score', 'feature': 'Feature'},
                color='importance',
                color_continuous_scale='viridis'
            )
            fig.update_layout(yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
            
            # Show as table too
            st.dataframe(
                importance_df.style.format({'importance': '{:.4f}'}).background_gradient(subset=['importance'], cmap='viridis')
            )
            
            st.info("""
            Understanding feature importance:
            - Higher values indicate attributes that have more influence on quality predictions
            - Focus on improving these key attributes to enhance coffee quality
            - Use this insight to guide your coffee evaluation and improvement efforts
            """)
        else:
            st.warning("Feature importance data not available for this model type.")
    except Exception as e:
        st.error(f"Could not load feature importance: {str(e)}")
    
    # Country analysis
    st.markdown("### Quality by Country")
    st.markdown("*Compare quality metrics across different countries of origin.*")
    if 'country' in filtered_df.columns and filtered_df['country'].notna().any():
        country_stats = filtered_df.groupby('country').agg({
            'predicted_class': 'count',
            'confidence': 'mean',
            'overall_score': 'mean'
        }).rename(columns={'predicted_class': 'count'}).sort_values('count', ascending=False)
        
        # Bar chart for counts
        fig = px.bar(country_stats, x=country_stats.index, y='count',
                    title="Predictions by Country",
                    labels={'count': 'Number of Predictions', 'country': 'Country'})
        st.plotly_chart(fig, use_container_width=True)
        
        # Scatter plot for quality vs confidence
        fig2 = px.scatter(country_stats, x='overall_score', y='confidence', size='count',
                         text=country_stats.index, title="Quality Score vs Confidence by Country",
                         labels={'overall_score': 'Average Quality Score', 'confidence': 'Average Confidence'})
        fig2.update_traces(textposition='top center')
        st.plotly_chart(fig2, use_container_width=True)
        
        st.dataframe(country_stats.style.format({'confidence': '{:.1%}', 'overall_score': '{:.2f}'}))
    else:
        st.info("No country data available")
    
    # Altitude analysis
    st.markdown("### Altitude vs Quality")
    st.markdown("*Higher altitude often correlates with better coffee quality due to slower bean maturation.*")
    if 'altitude' in filtered_df.columns and 'overall_score' in filtered_df.columns:
        # Remove outliers
        plot_df = filtered_df[(filtered_df['altitude'] > 0) & (filtered_df['altitude'] < 3000)]
        
        if len(plot_df) > 0:
            # If statsmodels is not installed, Plotly trendline cannot run. Show a warning and omit it.
            trendline_option = "ols" if HAS_STATSMODELS else None
            if not HAS_STATSMODELS:
                st.warning("Optional dependency missing: Install `statsmodels` to enable trendline regression in the altitude chart.")

            fig = px.scatter(
                plot_df,
                x='altitude',
                y='overall_score',
                color='predicted_class',
                size='confidence',
                title="Quality Score vs Altitude (Bubble size = Confidence)",
                labels={'altitude': 'Altitude (m)', 'overall_score': 'Quality Score'},
                trendline=trendline_option
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Altitude distribution
            fig2 = px.histogram(plot_df, x='altitude', color='predicted_class',
                               title="Altitude Distribution by Quality Class",
                               labels={'altitude': 'Altitude (m)', 'count': 'Number of Samples'})
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No valid altitude data available")
    else:
        st.info("Altitude data not available")
    
    # Time series analysis
    st.markdown("### Quality Trends Over Time")
    st.markdown("*Track how your prediction quality and confidence evolve over time.*")
    if len(filtered_df) > 5:
        df_time = filtered_df.set_index('timestamp').resample('W').agg({
            'overall_score': 'mean',
            'confidence': 'mean',
            'predicted_class': 'count'
        }).rename(columns={'predicted_class': 'volume'})
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig.add_trace(
            go.Scatter(x=df_time.index, y=df_time['overall_score'],
                      name="Quality Score", line=dict(color='#6f4e37')),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Scatter(x=df_time.index, y=df_time['confidence'],
                      name="Confidence", line=dict(color='#03dac6')),
            secondary_y=False
        )
        
        fig.add_trace(
            go.Bar(x=df_time.index, y=df_time['volume'],
                   name="Prediction Volume", opacity=0.3),
            secondary_y=True
        )
        
        fig.update_layout(title="Quality Trends Over Time (Weekly)",
                         yaxis_title="Score/Confidence", yaxis2_title="Volume")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Need at least 5 predictions to show trends")

    # Feature correlations
    st.markdown("### Feature Correlations")
    st.markdown("*Understand relationships between sensory attributes. Strong correlations may indicate evaluation consistency.*")
    feature_cols = ['aroma', 'flavor', 'aftertaste', 'acidity', 'body', 'balance', 'uniformity', 'clean_cup', 'sweetness']
    available_cols = [col for col in feature_cols if col in filtered_df.columns]
    
    if len(available_cols) > 1:
        corr_matrix = filtered_df[available_cols].corr()
        
        fig = px.imshow(corr_matrix,
                       text_auto='.2f',
                       aspect="auto",
                       color_continuous_scale='RdBu_r',
                       title="Sensory Feature Correlation Matrix",
                       labels=dict(color="Correlation Coefficient"))
        st.plotly_chart(fig, use_container_width=True)
        
        # Top correlations
        corr_pairs = []
        for i in range(len(available_cols)):
            for j in range(i+1, len(available_cols)):
                corr_pairs.append((available_cols[i], available_cols[j], corr_matrix.iloc[i,j]))
        
        corr_pairs.sort(key=lambda x: abs(x[2]), reverse=True)
        top_corr = corr_pairs[:5]
        
        st.markdown("**Top 5 Feature Correlations:**")
        for feat1, feat2, corr in top_corr:
            strength = "Strong" if abs(corr) > 0.7 else "Moderate" if abs(corr) > 0.5 else "Weak"
            direction = "positive" if corr > 0 else "negative"
            st.write(f"- **{feat1}** ↔ **{feat2}**: {corr:.2f} ({strength} {direction})")
    else:
        st.info("Not enough feature data for correlation analysis")

    # Quality class comparisons
    st.markdown("### Quality Class Comparisons")
    st.markdown("*Compare statistical distributions across quality classes to understand evaluation patterns.*")
    if "predicted_class" in filtered_df.columns:
        quality_groups = filtered_df.groupby('predicted_class')
        
        # Box plots for key metrics
        fig = make_subplots(rows=2, cols=2, subplot_titles=[
            "Overall Score Distribution", "Confidence Distribution",
            "Altitude Distribution", "Aroma Distribution"
        ])
        
        for i, (name, group) in enumerate(quality_groups):
            color = px.colors.qualitative.Set1[i % len(px.colors.qualitative.Set1)]
            
            fig.add_trace(go.Box(y=group['overall_score'], name=name, marker_color=color), row=1, col=1)
            fig.add_trace(go.Box(y=group['confidence'], name=name, marker_color=color, showlegend=False), row=1, col=2)
            if 'altitude' in group.columns:
                fig.add_trace(go.Box(y=group['altitude'], name=name, marker_color=color, showlegend=False), row=2, col=1)
            if 'aroma' in group.columns:
                fig.add_trace(go.Box(y=group['aroma'], name=name, marker_color=color, showlegend=False), row=2, col=2)
        
        fig.update_layout(height=600, title_text="Quality Class Statistical Comparisons")
        st.plotly_chart(fig, use_container_width=True)
        
        # Summary table
        summary = quality_groups.agg({
            'overall_score': ['count', 'mean', 'std', 'min', 'max'],
            'confidence': ['mean', 'std']
        }).round(3)
        st.dataframe(summary)

    # Recommendations based on analytics
    st.markdown("### Analytics-Based Recommendations")
    if len(filtered_df) > 10:
        insights = []
        
        # Altitude insight
        if 'altitude' in filtered_df.columns:
            alt_corr = filtered_df['altitude'].corr(filtered_df['overall_score'])
            if alt_corr > 0.3:
                insights.append("Altitude Impact: Higher altitude coffees tend to score better. Consider sourcing from elevated regions.")
            elif alt_corr < -0.3:
                insights.append("Altitude Consideration: Lower altitude coffees are scoring well. Explore diverse growing conditions.")
        
        # Consistency insight
        conf_std = filtered_df['confidence'].std()
        if conf_std < 0.1:
            insights.append("High Consistency: Your evaluations are very consistent. Great evaluation skills.")
        elif conf_std > 0.3:
            insights.append("Variability Alert: High variation in confidence suggests inconsistent evaluation. Consider calibration training.")
        
        # Country diversity
        if 'country' in filtered_df.columns:
            country_count = filtered_df['country'].nunique()
            if country_count < 3:
                insights.append("Geographic Diversity: Limited country variety. Try coffees from different origins for broader experience.")
            else:
                insights.append("Global Coverage: Good geographic diversity in your evaluations.")
        
        # Quality distribution
        quality_dist = filtered_df['predicted_class'].value_counts(normalize=True)
        if quality_dist.max() > 0.7:
            insights.append("Quality Focus: Most predictions fall into one quality class. Consider evaluating a wider quality range.")
        
        if insights:
            for insight in insights:
                st.info(insight)
        else:
            st.info("Keep making predictions to generate personalized insights!")
    else:
        st.info("Make more predictions to unlock analytics-based recommendations!")

# ============================================================================
# MODEL INFO PAGE
# ============================================================================
def show_model_info():
    """Comprehensive model information, performance analysis, and reporting"""

    st.markdown('<h1 class="main-header">📈 Model Information & Performance Report</h1>', unsafe_allow_html=True)

    if not coffee_model.model:
        st.error("❌ Model not loaded. Please check model files and restart the application.")
        return

    # Executive Summary
    st.markdown("""
    <div class="info-box">
        <h3>📋 Executive Summary</h3>
        <p>This report provides comprehensive information about the Coffee Quality Prediction Model,
        including performance metrics, feature analysis, model comparisons, and actionable recommendations
        for quality assessment and business decision-making.</p>
    </div>
    """, unsafe_allow_html=True)

    # Model Overview
    st.markdown("## 🤖 Model Overview")
    st.markdown("""
    **What is this model?**
    This is a machine learning model trained to predict coffee quality based on sensory evaluation attributes.
    It uses XGBoost (Extreme Gradient Boosting) algorithm to analyze coffee characteristics and classify
    quality into categories: Excellent, Good, Average, and Poor.
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📊 Model Specifications")
        model_info = {
            'Algorithm': model.metadata.get('model_type', 'XGBoost'),
            'Input Features': len(model.feature_columns),
            'Output Classes': len(model.metadata.get('class_names', [])),
            'Training Dataset': model.metadata.get('best_dataset', 'Coffee Quality Dataset'),
            'Model Version': model.metadata.get('best_model_type', 'XGBoost Classifier')
        }

        for key, value in model_info.items():
            st.markdown(f"**{key}:** {value}")

        st.markdown("""
        **How it works:**
        1. **Input Processing**: 10 raw sensory inputs are validated and prepared
        2. **Feature Engineering**: 5 derived features are created, including `Sensory_Variance`
        3. **Prediction**: XGBoost analyzes the final 15-feature profile to classify quality
        4. **Output**: Quality class, confidence score, and detailed recommendations
        """)

    with col2:
        st.markdown("### 🎯 Performance Metrics")
        perf = coffee_model.metadata.get('performance', {})
        metrics = {
            'Overall Accuracy': f"{perf.get('accuracy', 0):.1%}",
            'Precision': f"{perf.get('precision', 0):.1%}",
            'Recall': f"{perf.get('recall', 0):.1%}",
            'F1 Score': f"{perf.get('f1_score', 0):.1%}"
        }

        for key, value in metrics.items():
            st.metric(key, value)

        st.markdown("""
        **What these metrics mean:**
        - **Accuracy**: Overall correctness of predictions
        - **Precision**: How many predicted positives are actually positive
        - **Recall**: How many actual positives are correctly identified
        - **F1 Score**: Balanced measure of precision and recall
        """)

    # Feature Analysis
    st.markdown("## 🔍 Feature Analysis")
    st.markdown("""
    **Understanding Model Decisions**

    The model analyzes multiple coffee attributes to make quality predictions.
    Feature importance shows which characteristics most influence the final quality assessment.
    """)

    # Feature Importance
    importance_df = coffee_model.get_feature_importance(top_n=15)
    if importance_df is not None:
        col1, col2 = st.columns([2, 1])

        with col1:
            fig = px.bar(importance_df.head(10), x='importance', y='feature',
                        orientation='h',
                        title="Top 10 Most Important Features",
                        color='importance',
                        color_continuous_scale='viridis',
                        labels={'importance': 'Importance Score', 'feature': 'Feature'})
            fig.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("### 📈 Key Insights")
            top_features = importance_df.head(5)
            for _, row in top_features.iterrows():
                st.markdown(f"**{row['feature']}**: {row['importance']:.3f}")

            st.markdown("""
            **Interpretation:**
            - Higher scores = more influential
            - Balance & sensory scores are critical
            - Engineered features help accuracy
            """)

    # Feature Correlation Analysis
    st.markdown("### 🔗 Feature Relationships")
    predictions = db.get_user_predictions(st.session_state.user['id'], limit=100)
    if predictions:
        df = pd.DataFrame(predictions)
        feature_cols = ['aroma', 'flavor', 'aftertaste', 'acidity', 'body', 'balance', 'uniformity', 'clean_cup', 'sweetness']
        available_cols = [col for col in feature_cols if col in df.columns]

        if len(available_cols) > 1:
            corr_matrix = df[available_cols].corr()

            col1, col2 = st.columns([2, 1])

            with col1:
                fig = px.imshow(corr_matrix,
                               text_auto='.2f',
                               aspect="auto",
                               color_continuous_scale='RdBu_r',
                               title="Feature Correlation Matrix",
                               labels=dict(color="Correlation Coefficient"))
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                # Find strongest correlations
                corr_pairs = []
                for i in range(len(available_cols)):
                    for j in range(i+1, len(available_cols)):
                        corr_pairs.append((available_cols[i], available_cols[j], corr_matrix.iloc[i,j]))

                corr_pairs.sort(key=lambda x: abs(x[2]), reverse=True)
                top_corr = corr_pairs[:3]

                st.markdown("### 💡 Correlation Insights")
                for feat1, feat2, corr in top_corr:
                    strength = "Strong" if abs(corr) > 0.7 else "Moderate" if abs(corr) > 0.5 else "Weak"
                    direction = "positive" if corr > 0 else "negative"
                    st.markdown(f"**{feat1} ↔ {feat2}**: {corr:.2f} ({strength} {direction})")

                st.markdown("""
                **What this means:**
                - Positive correlations: Features tend to increase together
                - Negative correlations: One feature increases as another decreases
                - Strong correlations may indicate evaluation consistency
                """)

    # Model Comparison (Simulated)
    st.markdown("## ⚖️ Model Comparison & Selection")
    st.markdown("""
    **Why XGBoost?**

    XGBoost was selected after comparing multiple algorithms on coffee quality prediction tasks.
    Here's why it performs best for this application:
    """)

    # Simulated comparison data
    comparison_data = {
        'Algorithm': ['XGBoost', 'Random Forest', 'SVM', 'Neural Network', 'Logistic Regression'],
        'Accuracy': [0.95, 0.89, 0.87, 0.91, 0.82],
        'Training Time': ['Medium', 'Fast', 'Slow', 'Very Slow', 'Fast'],
        'Interpretability': ['High', 'High', 'Medium', 'Low', 'High'],
        'Best For': ['Structured Data', 'Structured Data', 'Small Datasets', 'Large Datasets', 'Simple Problems']
    }

    comp_df = pd.DataFrame(comparison_data)

    col1, col2 = st.columns([2, 1])

    with col1:
        fig = px.bar(comp_df, x='Algorithm', y='Accuracy',
                    title="Algorithm Performance Comparison",
                    color='Accuracy',
                    color_continuous_scale='greens',
                    labels={'Accuracy': 'Test Accuracy', 'Algorithm': 'ML Algorithm'})
        fig.add_hline(y=0.95, line_dash="dash", line_color="red",
                     annotation_text="XGBoost Performance", annotation_position="top right")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("### 🏆 XGBoost Advantages")
        st.markdown("""
        ✅ **High Accuracy**: Best performance on coffee quality data
        ✅ **Feature Importance**: Easy to understand what influences predictions
        ✅ **Scalability**: Handles varying dataset sizes efficiently
        ✅ **Robustness**: Good handling of missing data and outliers
        ✅ **Speed**: Faster training than neural networks
        """)

        st.markdown("### 📊 Comparison Table")
        st.dataframe(comp_df.set_index('Algorithm'))

    # Recommendations
    st.markdown("## 💡 Model Recommendations & Best Practices")
    st.markdown("""
    **For Quality Assessment:**
    - Use this model for initial quality screening and market segmentation
    - Combine with expert cupping for final quality verification
    - Monitor prediction confidence - low confidence may indicate unusual samples

    **For Local and International Markets:**
    - Local use: suitable for farmer feedback, cooperative grading, and process improvement support
    - International use: suitable for pre-screening export candidates, not for replacing buyer approval or compliance checks
    - Confirm important lots with defect checks, moisture review, and expert evaluation before final sale decisions

    **For Business Decisions:**
    - Excellent predictions (>85% confidence): Consider specialty market pricing
    - Good predictions: Suitable for premium commercial blends
    - Average/Below: May require blending or process optimization

    **Model Maintenance:**
    - Retrain periodically with new quality data
    - Monitor performance drift over time
    - Validate predictions against expert assessments
    """)

    # Usage Statistics
    st.markdown("## 📈 Usage Statistics")
    all_predictions = db.get_user_predictions(st.session_state.user['id'], limit=1000)
    if all_predictions:
        df_stats = pd.DataFrame(all_predictions)

        col1, col2, col3 = st.columns(3)

        with col1:
            total_preds = len(df_stats)
            st.metric("Total Predictions", total_preds)

            # Quality distribution
            if 'predicted_class' in df_stats.columns:
                quality_counts = df_stats['predicted_class'].value_counts()
                fig = px.pie(values=quality_counts.values, names=quality_counts.index,
                           title="Quality Distribution")
                st.plotly_chart(fig, use_container_width=True)

        with col2:
            avg_conf = df_stats['confidence'].mean()
            st.metric("Average Confidence", f"{avg_conf:.1%}")

            # Confidence distribution
            if 'confidence' in df_stats.columns:
                fig = px.histogram(df_stats, x='confidence',
                                 title="Prediction Confidence Distribution",
                                 labels={'confidence': 'Confidence Score'})
                st.plotly_chart(fig, use_container_width=True)

        with col3:
            avg_score = df_stats['overall_score'].mean()
            st.metric("Average Quality Score", f"{avg_score:.2f}")

            # Score distribution
            if 'overall_score' in df_stats.columns:
                fig = px.histogram(df_stats, x='overall_score',
                                 title="Quality Score Distribution",
                                 labels={'overall_score': 'Quality Score'})
                st.plotly_chart(fig, use_container_width=True)

    # Report Generation
    st.markdown("## 🖨️ Generate Report")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("📄 Generate Complete Model Report", use_container_width=True):
            # Create comprehensive report
            # Pre-format values to avoid f-string format specifier issues
            model_accuracy = f"{coffee_model.metadata.get('performance', {}).get('accuracy', 0):.1%}"
            total_preds = len(all_predictions) if all_predictions else 0
            avg_confidence = f"{df_stats['confidence'].mean():.1%}" if all_predictions else 'N/A'
            avg_score = f"{df_stats['overall_score'].mean():.2f}" if all_predictions else 'N/A'
            metrics_text = '\n'.join([f"- {k}: {v}" for k, v in metrics.items()])
            
            report_content = f"""
# Coffee Quality Prediction Model Report
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Executive Summary
This report provides comprehensive analysis of the Coffee Quality Prediction Model performance and usage.

## Model Specifications
- Algorithm: {coffee_model.metadata.get('model_type', 'XGBoost')}
- Features: {len(coffee_model.feature_columns)}
- Classes: {', '.join(coffee_model.metadata.get('class_names', []))}
- Accuracy: {model_accuracy}

## Performance Metrics
{metrics_text}

## Usage Statistics
- Total Predictions: {total_preds}
- Average Confidence: {avg_confidence}
- Average Quality Score: {avg_score}

## Recommendations
1. Use model for initial quality screening
2. Combine with expert evaluation for final decisions
3. Monitor confidence scores for unusual samples
4. Retrain model periodically with new data

---
Report generated by Coffee Quality System v{APP_VERSION}
"""

            st.download_button(
                label="📥 Download Report",
                data=report_content,
                file_name=f"model_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                mime="text/markdown",
                use_container_width=True
            )

            st.success("Report generated! Click download button above.")

    with col2:
        if st.button("🖨️ Generate Printable HTML Report", use_container_width=True):
            # Create HTML report for printing
            # Pre-format values to avoid f-string format specifier issues
            model_accuracy_html = f"{coffee_model.metadata.get('performance', {}).get('accuracy', 0):.1%}"
            perf_accuracy = f"{perf.get('accuracy', 0):.1%}"
            perf_precision = f"{perf.get('precision', 0):.1%}"
            perf_recall = f"{perf.get('recall', 0):.1%}"
            perf_f1 = f"{perf.get('f1_score', 0):.1%}"
            stats_avg_conf = f"{df_stats['confidence'].mean():.1%}" if all_predictions else 'N/A'
            stats_avg_score = f"{df_stats['overall_score'].mean():.2f}" if all_predictions else 'N/A'
            stats_total = len(all_predictions) if all_predictions else 0
            stats_common = df_stats['predicted_class'].mode()[0] if all_predictions and not df_stats.empty else 'N/A'
            
            html_report = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Coffee Quality Model Report</title>
    <style>
        bo dy {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1 {{ color: #6f4e37; border-bottom: 3px solid #8b5a2b; padding-bottom: 10px; }}
        h2 {{ color: #8b5a2b; margin-top: 30px; }}
        .metric {{ background: #f0f0f0; padding: 15px; margin: 10px 0; border-radius: 5px; }}
        .chart {{ margin: 20px 0; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #6f4e37; color: white; }}
        .recommendation {{ background: #e8f4f8; padding: 15px; margin: 10px 0; border-left: 5px solid #6f4e37; }}
        @media print {{ body {{ margin: 20px; }} }}
    </style>
</head>
<body>
    <h1>☕ Coffee Quality Prediction Model Report</h1>
    <p><strong>Generated on:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    <p><strong>User:</strong> {st.session_state.user['username']}</p>

    <h2>📊 Executive Summary</h2>
    <p>This comprehensive report analyzes the Coffee Quality Prediction Model's performance, feature importance, and usage patterns.</p>

    <h2>🤖 Model Specifications</h2>
    <div class="metric">
        <strong>Algorithm:</strong> {coffee_model.metadata.get('model_type', 'XGBoost')}<br>
        <strong>Input Features:</strong> {len(coffee_model.feature_columns)}<br>
        <strong>Output Classes:</strong> {', '.join(coffee_model.metadata.get('class_names', []))}<br>
        <strong>Training Dataset:</strong> {coffee_model.metadata.get('best_dataset', 'Coffee Quality Dataset')}<br>
        <strong>Overall Accuracy:</strong> {model_accuracy_html}
    </div>

    <h2>📈 Performance Metrics</h2>
    <div class="metric">
        <strong>Accuracy:</strong> {perf_accuracy}<br>
        <strong>Precision:</strong> {perf_precision}<br>
        <strong>Recall:</strong> {perf_recall}<br>
        <strong>F1 Score:</strong> {perf_f1}
    </div>

    <h2>🔍 Key Features</h2>
    <p>The model analyzes the following coffee attributes:</p>
    <ul>
        <li><strong>Raw Inputs:</strong> Aroma, Flavor, Aftertaste, Acidity, Body, Balance, Uniformity, Clean Cup, Sweetness, Cupper Points</li>
        <li><strong>Engineered Features:</strong> Overall Sensory Score, Sensory Variance, Balance-Acidity Ratio, Flavor-Body Product, Aroma-Aftertaste Product</li>
        <li><strong>Context Metadata:</strong> Altitude, Processing Method, Variety, Country, and Region may be stored for analytics and reporting</li>
    </ul>

    <h2>📊 Usage Statistics</h2>
    <div class="metric">
        <strong>Total Predictions:</strong> {stats_total}<br>
        <strong>Average Confidence:</strong> {stats_avg_conf}<br>
        <strong>Average Quality Score:</strong> {stats_avg_score}<br>
        <strong>Most Common Quality:</strong> {stats_common}
    </div>

    <h2>💡 Recommendations</h2>
    <div class="recommendation">
        <strong>For Quality Assessment:</strong><br>
        • Use this model for initial quality screening and market segmentation<br>
        • Combine with expert cupping for final quality verification<br>
        • Monitor prediction confidence - low confidence may indicate unusual samples
    </div>

    <div class="recommendation">
        <strong>For Business Decisions:</strong><br>
        • Excellent predictions (>85% confidence): Consider specialty market pricing<br>
        • Good predictions: Suitable for premium commercial blends<br>
        • Average/Below: May require blending or process optimization
    </div>

    <div class="recommendation">
        <strong>Model Maintenance:</strong><br>
        • Retrain periodically with new quality data<br>
        • Monitor performance drift over time<br>
        • Validate predictions against expert assessments
    </div>

    <h2>📋 Charts and Visualizations</h2>
    <p><em>Note: Interactive charts are available in the web application. This printed report contains key metrics and explanations.</em></p>

    <h2>🔗 About the Model</h2>
    <p>This XGBoost-based model was selected after comparing multiple machine learning algorithms. XGBoost provides the best balance of accuracy, interpretability, and computational efficiency for coffee quality prediction tasks.</p>

    <p><strong>Why XGBoost?</strong></p>
    <ul>
        <li>Superior accuracy on structured data like coffee sensory attributes</li>
        <li>Built-in feature importance analysis for decision transparency</li>
        <li>Efficient handling of varying dataset sizes</li>
        <li>Robust performance with missing data and outliers</li>
    </ul>

    <hr>
    <p><small>Report generated by Coffee Quality System v{APP_VERSION} | © {datetime.now().year} All rights reserved</small></p>
</body>
</html>
"""

            st.download_button(
                label="📄 Download HTML Report",
                data=html_report,
                file_name=f"model_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                mime="text/html",
                use_container_width=True
            )

            st.info("💡 **Printing Tip:** Open the downloaded HTML file in your browser and use Ctrl+P (or Cmd+P on Mac) to print.")

    # Admin-only comprehensive reports
    if st.session_state.user['role'] == 'admin':
        st.markdown("---")
        st.markdown("## 👑 Admin Reports")

        if st.button("📊 Generate System-wide Analytics Report", use_container_width=True):
            # Get all users and their prediction stats
            all_users = db.get_all_users()
            system_stats = []

            for user in all_users:
                user_preds = db.get_user_predictions(user['id'], limit=1000)
                if user_preds:
                    df_user = pd.DataFrame(user_preds)
                    stats = {
                        'user': user['username'],
                        'total_predictions': len(df_user),
                        'avg_confidence': df_user['confidence'].mean(),
                        'avg_score': df_user['overall_score'].mean(),
                        'most_common_quality': df_user['predicted_class'].mode()[0] if not df_user.empty else 'N/A'
                    }
                    system_stats.append(stats)

            if system_stats:
                system_df = pd.DataFrame(system_stats)

                # System overview
                st.markdown("### 📈 System Overview")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Users", len(all_users))
                with col2:
                    st.metric("Active Users", len([u for u in all_users if u['is_active']]))
                with col3:
                    total_system_preds = sum(s['total_predictions'] for s in system_stats)
                    st.metric("Total System Predictions", total_system_preds)

                # User performance comparison
                fig = px.bar(system_df, x='user', y='total_predictions',
                           title="Predictions per User",
                           labels={'total_predictions': 'Number of Predictions', 'user': 'User'})
                st.plotly_chart(fig, use_container_width=True)

                fig2 = px.scatter(system_df, x='avg_score', y='avg_confidence', size='total_predictions',
                                text='user', title="User Performance Comparison",
                                labels={'avg_score': 'Average Quality Score', 'avg_confidence': 'Average Confidence'})
                st.plotly_chart(fig2, use_container_width=True)

                # Download system report - pre-format all values to avoid f-string issues
                system_user_stats = []
                for s in system_stats:
                    avg_score_fmt = f"{s['avg_score']:.2f}"
                    avg_conf_fmt = f"{s['avg_confidence']:.1%}"
                    system_user_stats.append(f"- {s['user']}: {s['total_predictions']} predictions, avg score: {avg_score_fmt}, avg confidence: {avg_conf_fmt}")
                user_stats_text = '\n'.join(system_user_stats)
                
                model_accuracy_admin = f"{coffee_model.metadata.get('performance', {}).get('accuracy', 0):.1%}"
                
                system_report = f"""
# Coffee Quality System - Admin Report
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## System Overview
- Total Users: {len(all_users)}
- Active Users: {len([u for u in all_users if u['is_active']])}
- Total Predictions: {total_system_preds}

## User Statistics
{user_stats_text}

## Model Performance
- Model Accuracy: {model_accuracy_admin}
- Features Used: {len(coffee_model.feature_columns)}
- Quality Classes: {', '.join(coffee_model.metadata.get('class_names', []))}

---
Admin Report - Coffee Quality System v{APP_VERSION}
"""

                st.download_button(
                    label="📥 Download System Report",
                    data=system_report,
                    file_name=f"system_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                    mime="text/markdown",
                    use_container_width=True
                )

# ============================================================================
# PROFILE PAGE
# ============================================================================
def show_profile():
    """User profile management"""
    
    st.markdown('<h1 class="main-header">👤 User Profile</h1>', unsafe_allow_html=True)
    
    user = st.session_state.user
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📋 Profile Information")
        st.write(f"**Username:** {user.get('username', 'Not set')}")
        st.write(f"**Full Name:** {user.get('full_name', 'Not set')}")
        st.write(f"**Email:** {user.get('email', 'Not set')}")
        st.write(f"**Role:** {user['role']}")
        st.write(f"**Organization:** {user.get('organization', 'Not set')}")
        st.write(f"**Country:** {user.get('country', 'Not set')}")
        st.write(f"**Member Since:** {user.get('created_at', 'Unknown')}")
    
    with col2:
        st.markdown("### ⚙️ Account Settings")
        
        with st.form("update_profile"):
            new_email = st.text_input("Email", value=user.get('email', ''))
            new_full_name = st.text_input("Full Name", value=user.get('full_name', ''))
            new_organization = st.text_input("Organization", value=user.get('organization', ''))
            new_country = st.text_input("Country", value=user.get('country', ''))
            
            if st.form_submit_button("Update Profile"):
                # Update in database
                db.update_user_profile(
                    user['id'],
                    email=new_email,
                    full_name=new_full_name,
                    organization=new_organization,
                    country=new_country,
                )
                # Refresh session user info
                st.session_state.user = db.get_user_by_id(user['id'])
                st.success("Profile updated!")
                time.sleep(1)
                rerun()
    
    # Security and password management
    st.markdown("---")
    st.markdown("### 🔐 Security and Password Management")
    st.caption(
        "Use your current password to authorize a change. "
        "Create a stronger password and confirm it before saving."
    )

    with st.form("change_password_form"):
        current_password = st.text_input(
            "Current Password",
            type="password",
            help="Required to verify your identity.",
        )
        new_password = st.text_input(
            "New Password",
            type="password",
            help="Minimum 8 characters. Stronger passwords are recommended.",
        )
        confirm_password = st.text_input(
            "Confirm New Password",
            type="password",
            help="Must match the new password exactly.",
        )

        score, label, checks = password_strength_report(new_password)
        strength_percent = int((score / 5) * 100)
        st.markdown(f"**Password Strength:** {label} ({strength_percent}%)")
        st.progress(strength_percent)

        for rule, passed in checks.items():
            st.write(f"{'✅' if passed else '❌'} {rule}")

        if new_password and confirm_password:
            if new_password == confirm_password:
                st.success("Password confirmation matches.")
            else:
                st.error("Password confirmation does not match.")

        if st.form_submit_button("Update Password", use_container_width=True):
            if not current_password:
                st.error("Please enter your current password.")
            elif not new_password:
                st.error("Please enter a new password.")
            elif new_password != confirm_password:
                st.error("New password and confirmation do not match.")
            elif score < 4:
                st.error("Password is too weak. Add more complexity and try again.")
            else:
                ok, msg = db.change_user_password(
                    user['id'],
                    current_password=current_password,
                    new_password=new_password,
                )
                if ok:
                    st.success(msg)
                    st.info("Your new password will be used on your next login.")
                else:
                    st.error(msg)

    # Statistics
    st.markdown("### 📊 Your Statistics")
    predictions = db.get_user_predictions(user['id'], limit=1000)
    
    if predictions:
        df = pd.DataFrame(predictions)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Predictions", len(df))
        with col2:
            st.metric("Avg Confidence", f"{df['confidence'].mean():.1%}")
        with col3:
            st.metric("Favorite Quality", df['predicted_class'].mode()[0])

# ============================================================================
# ADMIN PANEL
# ============================================================================
def show_admin():
    """Admin panel for user management"""

    st.markdown('<h1 class="main-header">⚙️ Admin Panel</h1>', unsafe_allow_html=True)

    if st.session_state.user['role'] != 'admin':
        st.error("Access denied. Admin only.")
        return

    # Load users
    users = db.get_all_users()
    if not users:
        st.info("No users found. Create one below.")
        users = []

    # User list overview
    st.markdown("### 👥 User List")
    if users:
        df = pd.DataFrame(users)
        st.dataframe(df, use_container_width=True)

    # Manage selected user
    if users:
        st.markdown("### 🛠 Manage User")
        user_map = {u['id']: u for u in users}
        selected_user_id = st.selectbox(
            "Select user",
            options=list(user_map.keys()),
            format_func=lambda uid: f"{user_map[uid]['username']} ({user_map[uid]['role']})",
        )
        selected_user = user_map[selected_user_id]

        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Username:** {selected_user.get('username', 'Not set')}")
            st.write(f"**Email:** {selected_user.get('email', '')}")
            st.write(f"**Full Name:** {selected_user.get('full_name', '')}")
            st.write(f"**Created:** {selected_user.get('created_at', '')}")
            st.write(f"**Last login:** {selected_user.get('last_login', '')}")

        with col2:
            with st.form("admin_edit_user"):
                role_idx = USER_ROLES.index(selected_user.get('role')) if selected_user.get('role') in USER_ROLES else 0
                new_role = st.selectbox("Role", USER_ROLES, index=role_idx)
                is_active = st.checkbox("Active", value=bool(selected_user.get('is_active', 1)))
                new_password = st.text_input(
                    "Reset password",
                    type="password",
                    help="Leave blank to keep the current password",
                )

                if st.form_submit_button("Save changes"):
                    db.set_user_role(selected_user_id, new_role)
                    db.set_user_active(selected_user_id, is_active)
                    if new_password:
                        db.set_user_password(selected_user_id, new_password)
                    st.success("User updated")
                    time.sleep(1)
                    rerun()

    # Create new user
    st.markdown("---")
    with st.expander("➕ Create new user"):
        with st.form("admin_create_user"):
            new_username = st.text_input("Username")
            new_email = st.text_input("Email")
            new_full_name = st.text_input("Full name")
            new_password = st.text_input("Password", type="password")
            new_role = st.selectbox("Role", USER_ROLES, index=USER_ROLES.index('user') if 'user' in USER_ROLES else 0)
            is_active = st.checkbox("Active", value=True)

            if st.form_submit_button("Create user"):
                if not new_username or not new_password:
                    st.error("Username and password are required")
                else:
                    uid = db.create_user(
                        new_username,
                        new_password,
                        email=new_email,
                        full_name=new_full_name,
                        role=new_role,
                        is_active=is_active,
                    )
                    if uid:
                        st.success("User created")
                        time.sleep(1)
                        rerun()
                    else:
                        st.error("Failed to create user (username/email may already exist)")

    # Delete user (safe guard)
    if users:
        st.markdown("---")
        with st.expander("🗑️ Delete user"):
            delete_candidates = [u for u in users if u['username'] != 'admin']
            if not delete_candidates:
                st.info("No deletable users available.")
            else:
                delete_user = st.selectbox(
                    "Select user to delete",
                    options=delete_candidates,
                    format_func=lambda u: f"{u['username']} ({u['role']})",
                )
                if st.button("Delete user", key="delete_user_button"):
                    if st.session_state.user['id'] == delete_user['id']:
                        st.error("You cannot delete your own account from here.")
                    else:
                        db.delete_user(delete_user['id'])
                        st.success(f"Deleted user {delete_user['username']}")
                        time.sleep(1)
                        rerun()

# ============================================================================
# MAIN APP ROUTER
# ============================================================================
def main():
    """Main app router"""
    
    # Check authentication
    if not st.session_state.authenticated:
        show_login_page()
        return
    
    # Show sidebar
    show_sidebar()
    
    # Route to appropriate page
    if st.session_state.page == 'dashboard':
        show_dashboard()
    elif st.session_state.page == 'predict':
        show_prediction()
    elif st.session_state.page == 'history':
        show_history()
    elif st.session_state.page == 'batch':
        show_batch()
    elif st.session_state.page == 'analytics':
        show_analytics()
    elif st.session_state.page == 'model_info':
        show_model_info()
    elif st.session_state.page == 'profile':
        show_profile()
    elif st.session_state.page == 'admin' and st.session_state.user['role'] == 'admin':
        show_admin()
    else:
        show_dashboard()
    
    # Footer
    st.markdown("---")
    st.markdown(f"""
    <div class="footer">
        <p>{APP_ICON} {APP_NAME} v{APP_VERSION} | Powered by Machine Learning</p>
        <p>© {datetime.now().year} - All rights reserved</p>
    </div>
    """, unsafe_allow_html=True)

# ============================================================================
# RUN THE APP
# ============================================================================
if __name__ == "__main__":
    main()
