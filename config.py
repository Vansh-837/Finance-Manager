# config.py
from sqlalchemy import create_engine

import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load .env variables
load_dotenv()
DATABASE_URL = os.getenv("DB_URL")
engine = create_engine(DATABASE_URL)


class Settings:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL_NAME = "models/gemini-2.0-flash"

settings = Settings()

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)

# Export ready-to-use model
gemini_model = genai.GenerativeModel(model_name=settings.GEMINI_MODEL_NAME)
