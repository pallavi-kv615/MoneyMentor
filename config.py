import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Gemini API configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Application settings
APP_NAME = "MoneyMentor"
APP_VERSION = "1.0.0"

# Database configuration
DATABASE_PATH = "database/moneymentor.db"

# Currency
CURRENCY = "₹"