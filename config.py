import os
from dotenv import load_dotenv
import streamlit as st

# Load local environment variables
load_dotenv()

# Gemini API configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Support Streamlit Cloud Secrets
try:
    cloud_key = st.secrets.get("GEMINI_API_KEY")
    if cloud_key:
        GEMINI_API_KEY = cloud_key
except (FileNotFoundError, KeyError):
    pass

if GEMINI_API_KEY:
    GEMINI_API_KEY = GEMINI_API_KEY.strip()

# Application settings
APP_NAME = "MoneyMentor"
APP_VERSION = "1.0.0"

# Database configuration
DATABASE_PATH = "database/moneymentor.db"

# Currency
CURRENCY = "\u20B9"